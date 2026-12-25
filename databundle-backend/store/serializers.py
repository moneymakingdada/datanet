from rest_framework import serializers

from .models import Bundle, Network, Order
from .phones import matches_network, normalize_phone


class NetworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Network
        fields = ["id", "code", "name"]


class PublicBundleSerializer(serializers.ModelSerializer):
    network = serializers.CharField(source="network.code")
    size = serializers.CharField(source="size_label")

    class Meta:
        model = Bundle
        fields = ["id", "network", "size", "data_mb", "validity", "price"]  # never cost_price


class CheckoutSerializer(serializers.Serializer):
    """The client picks a bundle; the price always comes from the database."""

    bundle = serializers.PrimaryKeyRelatedField(
        queryset=Bundle.objects.filter(is_active=True, network__is_active=True).select_related("network"))
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField(required=False, allow_blank=True)
    confirm_network = serializers.BooleanField(default=False)

    def validate_phone(self, value):
        try:
            return normalize_phone(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))

    def validate(self, attrs):
        network = attrs["bundle"].network
        if not attrs["confirm_network"] and not matches_network(attrs["phone"], network.code):
            raise serializers.ValidationError({"confirm_network": (
                f"{attrs['phone']} does not look like a {network.name} number. "
                "Send confirm_network=true if it is correct.")})
        return attrs


class PublicOrderSerializer(serializers.ModelSerializer):
    phone = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ["reference", "description", "amount", "phone", "status", "created_at", "delivered_at"]

    def get_phone(self, order):
        return f"{order.phone[:3]}****{order.phone[-3:]}"


class AdminBundleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bundle
        fields = ["id", "network", "data_mb", "validity", "price", "cost_price", "is_active"]


class AdminOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = "__all__"
