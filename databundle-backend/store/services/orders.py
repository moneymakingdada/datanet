import logging

from django.db import transaction
from django.utils import timezone

from ..models import Order
from . import fulfilment, paystack, sms

logger = logging.getLogger(__name__)
UNPAID = (Order.Status.PENDING, Order.Status.FAILED)


def confirm_payment(reference):
    """Ask Paystack what really happened and update the order. Safe to repeat.

    Used by the webhook, the verify endpoint and the reconcile command, so a
    webhook body is never trusted on its own.
    """
    order = Order.objects.get(reference=reference)
    if order.status not in UNPAID:
        return order

    data = paystack.verify(reference)

    newly_paid = False
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status not in UNPAID:  # another request got there first
            return order
        if data.get("status") == "success":
            # requested_amount excludes any fees Paystack passes on to the customer.
            paid = data.get("requested_amount") or data.get("amount")
            if data.get("currency") != "GHS" or paid != order.amount_pesewas:
                order.status = Order.Status.REVIEW
                order.note = f"Payment mismatch: got {data.get('currency')} {paid} pesewas."
            else:
                order.status = Order.Status.PAID
                newly_paid = True
            order.paid_at = timezone.now()
        elif data.get("status") == "failed":
            order.status = Order.Status.FAILED
        order.save()

    # Only the request that flipped the order to paid gets here: no double delivery.
    if newly_paid:
        deliver(order)
    # Once per order: only when this call moved it out of unpaid with money received.
    if order.status not in UNPAID:
        sms.notify_admin(order)
    return order


def deliver(order):
    try:
        result = fulfilment.get_backend().deliver(order)
    except Exception:
        # The supplier may or may not have sent it, so a human checks; never auto-retry.
        logger.exception("Delivery failed for %s", order.reference)
        order.status = Order.Status.REVIEW
        order.note = "Delivery call failed. Check with the supplier before resending."
    else:
        order.status = result
        if result == Order.Status.DELIVERED:
            order.delivered_at = timezone.now()
    order.save(update_fields=["status", "note", "delivered_at"])


def mark_delivered(queryset):
    ready = (Order.Status.PAID, Order.Status.PROCESSING, Order.Status.REVIEW)
    return queryset.filter(status__in=ready).update(
        status=Order.Status.DELIVERED, delivered_at=timezone.now())


def mark_refunded(queryset):
    paid = (Order.Status.PAID, Order.Status.PROCESSING, Order.Status.REVIEW, Order.Status.DELIVERED)
    return queryset.filter(status__in=paid).update(status=Order.Status.REFUNDED)


def sales_stats():
    from django.db.models import Count, DecimalField, F, Sum, Value
    from django.db.models.functions import Coalesce

    sold = Order.objects.filter(status__in=(Order.Status.PAID, Order.Status.PROCESSING,
                                            Order.Status.DELIVERED))
    money = DecimalField(max_digits=12, decimal_places=2)
    zero = Value(0, output_field=money)

    def totals(qs):
        return qs.aggregate(
            orders=Count("id"),
            revenue=Coalesce(Sum("amount"), zero, output_field=money),
            profit=Coalesce(Sum(F("amount") - F("cost")), zero, output_field=money),
        )

    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return {
        "today": totals(sold.filter(paid_at__gte=start)),
        "all_time": totals(sold),
        "awaiting_delivery": Order.objects.filter(status=Order.Status.PAID).count(),
        "needs_review": Order.objects.filter(status=Order.Status.REVIEW).count(),
    }
