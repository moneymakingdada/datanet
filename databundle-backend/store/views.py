import json

from rest_framework import generics, mixins, status, viewsets
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import Bundle, Network, Order
from .serializers import (AdminBundleSerializer, AdminOrderSerializer, CheckoutSerializer,
                          NetworkSerializer, PublicBundleSerializer, PublicOrderSerializer)
from .services import orders, paystack


class Public:
    authentication_classes = []
    permission_classes = [AllowAny]


class NetworkList(Public, generics.ListAPIView):
    queryset = Network.objects.filter(is_active=True)
    serializer_class = NetworkSerializer
    pagination_class = None


class BundleList(Public, generics.ListAPIView):
    serializer_class = PublicBundleSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Bundle.objects.filter(is_active=True, network__is_active=True).select_related("network")
        network = self.request.query_params.get("network")
        return qs.filter(network__code=network) if network else qs


class Checkout(Public, APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "checkout"

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        bundle = data["bundle"]
        order = Order.objects.create(
            bundle=bundle, description=str(bundle), amount=bundle.price, cost=bundle.cost_price,
            phone=data["phone"], email=data.get("email", ""))
        try:
            payment = paystack.initialize(order)
        except paystack.PaystackError:
            order.status = Order.Status.FAILED
            order.note = "Could not start payment."
            order.save(update_fields=["status", "note"])
            return Response({"detail": "Payment service unavailable. Try again."},
                            status=status.HTTP_502_BAD_GATEWAY)
        return Response({
            "reference": order.reference,
            "amount": str(order.amount),
            "authorization_url": payment["authorization_url"],
            "access_code": payment["access_code"],
        }, status=status.HTTP_201_CREATED)


class OrderStatus(Public, generics.RetrieveAPIView):
    queryset = Order.objects.all()
    serializer_class = PublicOrderSerializer
    lookup_field = "reference"
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "lookup"


class VerifyOrder(Public, APIView):
    """Called by the callback page in case the webhook is slow or missed."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "lookup"

    def post(self, request, reference):
        order = generics.get_object_or_404(Order, reference=reference)
        try:
            order = orders.confirm_payment(order.reference)
        except paystack.PaystackError:
            pass  # report what we know; webhook or reconcile will catch up
        return Response(PublicOrderSerializer(order).data)


class PaystackWebhook(Public, APIView):
    def post(self, request):
        body = request.body  # raw bytes, read before any parsing
        if not paystack.valid_signature(body, request.headers):
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        try:
            event = json.loads(body)
            name, reference = event["event"], event["data"]["reference"]
        except (ValueError, KeyError, TypeError):
            return Response(status=status.HTTP_200_OK)
        if name == "charge.success" and Order.objects.filter(reference=reference).exists():
            try:
                orders.confirm_payment(reference)
            except paystack.PaystackError:
                return Response(status=status.HTTP_503_SERVICE_UNAVAILABLE)  # Paystack retries
        return Response(status=status.HTTP_200_OK)


class AdminLogin(ObtainAuthToken):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        if not user.is_staff:
            return Response({"detail": "Staff only."}, status=status.HTTP_403_FORBIDDEN)
        return super().post(request, *args, **kwargs)


class AdminBundleViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
                         mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """No delete: deactivate with is_active=false so order history survives."""

    queryset = Bundle.objects.select_related("network")
    serializer_class = AdminBundleSerializer


class AdminOrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AdminOrderSerializer
    lookup_field = "reference"

    def get_queryset(self):
        qs = Order.objects.all()
        for field in ("status", "phone"):
            if value := self.request.query_params.get(field):
                qs = qs.filter(**{field: value})
        return qs

    def _change(self, operation):
        order = self.get_object()
        if not operation(Order.objects.filter(pk=order.pk)):
            return Response({"detail": f"Not allowed while order is {order.status}."},
                            status=status.HTTP_409_CONFLICT)
        order.refresh_from_db()
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"], url_path="mark-delivered")
    def mark_delivered(self, request, reference=None):
        return self._change(orders.mark_delivered)

    @action(detail=True, methods=["post"], url_path="mark-refunded")
    def mark_refunded(self, request, reference=None):
        return self._change(orders.mark_refunded)


class AdminStats(APIView):
    def get(self, request):
        return Response(orders.sales_stats())
