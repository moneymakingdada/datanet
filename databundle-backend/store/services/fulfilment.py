"""How a paid order's data actually reaches the phone.

Paystack only collects money. To automate delivery, subclass Backend with your
data supplier's API and point FULFILMENT_BACKEND at it.
"""
from django.conf import settings
from django.utils.module_loading import import_string


class Backend:
    def deliver(self, order) -> str:
        """Return an Order.Status value: PAID, PROCESSING or DELIVERED.

        Use order.reference as the supplier's idempotency key.
        """
        raise NotImplementedError


class ManualBackend(Backend):
    """Leaves the order as paid; an admin sends the data and marks it delivered."""

    def deliver(self, order):
        return order.Status.PAID


def get_backend() -> Backend:
    return import_string(settings.FULFILMENT_BACKEND)()
