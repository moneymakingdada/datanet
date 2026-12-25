import secrets
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Network(models.Model):
    code = models.SlugField(unique=True, help_text="mtn, telecel or airteltigo")
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Bundle(models.Model):
    network = models.ForeignKey(Network, on_delete=models.PROTECT, related_name="bundles")
    data_mb = models.PositiveIntegerField("Data (MB)", help_text="1024 = 1GB")
    validity = models.CharField(max_length=40, default="Non-expiry")
    price = models.DecimalField("Selling price (GHS)", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(Decimal("0.10"))])
    cost_price = models.DecimalField("Cost price (GHS)", max_digits=10, decimal_places=2, default=0,
                                     validators=[MinValueValidator(Decimal("0"))])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["network__name", "data_mb"]
        constraints = [
            models.UniqueConstraint(fields=["network", "data_mb", "validity"], name="unique_bundle"),
        ]

    @property
    def size_label(self):
        if self.data_mb >= 1024:
            return f"{self.data_mb / 1024:g}GB"
        return f"{self.data_mb}MB"

    def __str__(self):
        return f"{self.network} {self.size_label} ({self.validity})"


def new_reference():
    return "DN-" + secrets.token_hex(10).upper()


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Awaiting payment"
        PAID = "paid", "Paid, awaiting delivery"
        PROCESSING = "processing", "Sent to supplier"
        DELIVERED = "delivered", "Delivered"
        FAILED = "failed", "Payment failed"
        REVIEW = "review", "Needs review"
        REFUNDED = "refunded", "Refunded"

    reference = models.CharField(max_length=40, unique=True, default=new_reference, editable=False)
    bundle = models.ForeignKey(Bundle, on_delete=models.PROTECT, related_name="orders")
    # Snapshots: later price edits must not rewrite history.
    description = models.CharField(max_length=120)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    phone = models.CharField("Recipient", max_length=10, db_index=True)
    email = models.EmailField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def amount_pesewas(self):
        return int(self.amount * 100)

    def __str__(self):
        return self.reference
