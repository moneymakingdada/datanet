from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from store.models import Order
from store.services import orders, paystack


class Command(BaseCommand):
    help = "Re-check recent unpaid orders with Paystack (run every few minutes)."

    def handle(self, *args, **options):
        now = timezone.now()
        pending = Order.objects.filter(
            status=Order.Status.PENDING,
            created_at__range=(now - timedelta(days=1), now - timedelta(minutes=3)))
        for reference in pending.values_list("reference", flat=True):
            try:
                self.stdout.write(f"{reference}: {orders.confirm_payment(reference).status}")
            except paystack.PaystackError as exc:
                self.stderr.write(f"{reference}: {exc}")
