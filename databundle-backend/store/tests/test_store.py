import hashlib
import hmac
import json
import time
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from store.models import Bundle, Network, Order

PAYSTACK = "store.services.paystack."
INIT = {"authorization_url": "https://checkout.paystack.com/x", "access_code": "x"}


def success(amount=1250, currency="GHS"):
    return {"status": "success", "amount": amount, "currency": currency}


@override_settings(PAYSTACK_SECRET_KEY="sk_test_k", PAYSTACK_WEBHOOK_SECRET="whsec_s",
                   ARKESEL_API_KEY="", ADMIN_SMS_PHONES=[])  # tests must never send real SMS
class StoreTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.network = Network.objects.create(code="mtn", name="MTN")
        self.bundle = Bundle.objects.create(network=self.network, data_mb=2048,
                                            price=Decimal("12.50"), cost_price=Decimal("10.00"))

    def checkout(self, **extra):
        data = {"bundle": self.bundle.pk, "phone": "+233 24 123 4567", **extra}
        with patch(PAYSTACK + "initialize", return_value=INIT):
            return self.client.post("/api/checkout/", data, format="json")

    def order(self):
        self.assertEqual(self.checkout().status_code, 201)
        return Order.objects.latest("id")

    def webhook(self, order, secret="whsec_s", age=0, legacy=False, verified=None):
        body = json.dumps({"event": "charge.success", "data": {"reference": order.reference}}).encode()
        if legacy:
            headers = {"HTTP_X_PAYSTACK_SIGNATURE": hmac.new(b"sk_test_k", body, hashlib.sha512).hexdigest()}
        else:
            t = str(int(time.time()) - age)
            sig = hmac.new(secret.encode(), t.encode() + b"." + body, hashlib.sha512).hexdigest()
            headers = {"HTTP_PAYSTACK_SIGNATURE": f"t={t},v1=whk_1:{sig}"}
        with patch(PAYSTACK + "verify", return_value=verified or success()):
            return self.client.post("/api/webhooks/paystack/", body,
                                    content_type="application/json", **headers)

    def test_price_comes_from_database_and_is_snapshotted(self):
        response = self.checkout(amount="0.01", price="0.01")
        self.assertEqual(response.data["amount"], "12.50")
        self.bundle.price = 20
        self.bundle.save()
        order = Order.objects.get()
        self.assertEqual((order.amount, order.phone), (Decimal("12.50"), "0241234567"))

    def test_public_list_hides_cost_and_inactive(self):
        Bundle.objects.create(network=self.network, data_mb=1024, price=6, is_active=False)
        data = self.client.get("/api/bundles/?network=mtn").data
        self.assertEqual(len(data), 1)
        self.assertNotIn("cost_price", data[0])

    def test_bad_phone_and_network_mismatch(self):
        self.assertEqual(self.checkout(phone="12345").status_code, 400)
        self.assertEqual(self.checkout(phone="0201234567").status_code, 400)
        self.assertEqual(self.checkout(phone="0201234567", confirm_network=True).status_code, 201)

    def test_signed_webhooks_mark_paid(self):
        for legacy in (False, True):
            order = self.order()
            self.assertEqual(self.webhook(order, legacy=legacy).status_code, 200)
            order.refresh_from_db()
            self.assertEqual(order.status, "paid")

    def test_forged_or_stale_webhook_rejected(self):
        order = self.order()
        self.assertEqual(self.webhook(order, secret="wrong").status_code, 401)
        self.assertEqual(self.webhook(order, age=600).status_code, 401)
        order.refresh_from_db()
        self.assertEqual(order.status, "pending")

    def test_wrong_amount_or_currency_goes_to_review(self):
        for verified in (success(amount=100), success(currency="NGN")):
            order = self.order()
            self.webhook(order, verified=verified)
            order.refresh_from_db()
            self.assertEqual(order.status, "review")

    def test_repeat_webhooks_deliver_once(self):
        order = self.order()
        with patch("store.services.fulfilment.ManualBackend.deliver", return_value="delivered") as deliver:
            self.webhook(order)
            self.webhook(order)
        deliver.assert_called_once()

    def test_supplier_error_goes_to_review(self):
        order = self.order()
        with patch("store.services.fulfilment.ManualBackend.deliver", side_effect=RuntimeError), \
                self.assertLogs("store.services.orders", "ERROR"):
            self.assertEqual(self.webhook(order).status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, "review")

    def test_status_masks_phone(self):
        order = self.order()
        self.assertEqual(self.client.get(f"/api/orders/{order.reference}/").data["phone"], "024****567")

    def test_admin_api_is_staff_only(self):
        url = f"/api/admin/bundles/{self.bundle.pk}/"
        self.assertEqual(self.client.patch(url, {"price": "1.00"}).status_code, 401)
        self.client.force_authenticate(User.objects.create_user("u", password="x"))
        self.assertEqual(self.client.patch(url, {"price": "1.00"}).status_code, 403)
        self.client.force_authenticate(User.objects.create_user("s", password="x", is_staff=True))
        self.assertEqual(self.client.patch(url, {"price": "14.00"}).status_code, 200)

    def test_admin_delivery_and_dashboard(self):
        order = self.order()
        self.client.force_authenticate(User.objects.create_user("s", password="x", is_staff=True))
        url = f"/api/admin/orders/{order.reference}/mark-delivered/"
        self.assertEqual(self.client.post(url).status_code, 409)  # unpaid
        self.webhook(order)
        self.assertEqual(self.client.post(url).data["status"], "delivered")
        self.assertEqual(self.client.get("/api/admin/stats/").data["all_time"]["profit"], Decimal("2.50"))
        self.client.force_login(User.objects.create_superuser("root", password="x"))
        for path in ("/admin/", "/admin/store/bundle/", "/admin/store/order/",
                     "/admin/store/network/", "/admin/auth/user/", "/admin/auth/user/add/",
                     f"/admin/auth/user/{User.objects.first().pk}/password/",
                     "/admin/auth/group/add/", "/admin/authtoken/tokenproxy/add/",
                     f"/admin/store/order/{order.pk}/change/"):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    @override_settings(ARKESEL_API_KEY="k", ADMIN_SMS_PHONES=["0241112222"], ARKESEL_SANDBOX=False)
    def test_admin_gets_one_sms_per_paid_order(self):
        order = self.order()
        with patch("store.services.sms.requests.post") as post:
            post.return_value.ok = True
            post.return_value.json.return_value = {"status": "success"}
            self.webhook(order)
            self.webhook(order)
        post.assert_called_once()
        sent = post.call_args.kwargs["json"]
        self.assertEqual(sent["recipients"], ["233241112222"])
        self.assertIn(order.reference, sent["message"])

    @override_settings(ARKESEL_API_KEY="k", ADMIN_SMS_PHONES=["0241112222"])
    def test_sms_failure_does_not_affect_order(self):
        order = self.order()
        with patch("store.services.sms.requests.post", side_effect=OSError), \
                self.assertLogs("store.services.sms", "ERROR"):
            self.assertEqual(self.webhook(order).status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, "paid")
