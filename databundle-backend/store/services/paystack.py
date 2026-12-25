import hashlib
import hmac
import time

import requests
from django.conf import settings

BASE_URL = "https://api.paystack.co"


class PaystackError(Exception):
    pass


def _request(method, path, **kwargs):
    try:
        response = requests.request(
            method, BASE_URL + path, timeout=20,
            headers={"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}, **kwargs)
        body = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise PaystackError("Could not reach Paystack.") from exc
    if not response.ok or not body.get("status"):
        raise PaystackError(body.get("message", "Paystack rejected the request."))
    return body["data"]


def initialize(order):
    payload = {
        "email": order.email or f"{order.phone}@{settings.PLACEHOLDER_EMAIL_DOMAIN}",
        "amount": order.amount_pesewas,
        "currency": "GHS",
        "reference": order.reference,
        "channels": ["mobile_money", "card"],
        "metadata": {"recipient": order.phone, "bundle": order.description},
    }
    if settings.PAYSTACK_CALLBACK_URL:
        payload["callback_url"] = settings.PAYSTACK_CALLBACK_URL
    return _request("POST", "/transaction/initialize", json=payload)


def verify(reference):
    return _request("GET", f"/transaction/verify/{reference}")


def _same(a, b):
    return hmac.compare_digest(a.encode(), b.encode())


def valid_signature(body: bytes, headers) -> bool:
    """Accept Paystack-Signature (current) or X-Paystack-Signature (legacy)."""
    current = headers.get("Paystack-Signature")
    secret = settings.PAYSTACK_WEBHOOK_SECRET
    if current and secret:
        pairs = [p.strip().split("=", 1) for p in current.split(",") if "=" in p]
        timestamp = next((v for k, v in pairs if k == "t"), "")
        if not (timestamp.isascii() and timestamp.isdigit()) or abs(time.time() - int(timestamp)) > 300:
            return False
        expected = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha512).hexdigest()
        return any(_same(v.rsplit(":", 1)[-1], expected) for k, v in pairs if k == "v1")

    legacy = headers.get("X-Paystack-Signature")
    if legacy and settings.PAYSTACK_SECRET_KEY:
        expected = hmac.new(settings.PAYSTACK_SECRET_KEY.encode(), body, hashlib.sha512).hexdigest()
        return _same(legacy, expected)
    return False
