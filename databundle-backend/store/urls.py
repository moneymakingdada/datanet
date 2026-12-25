from django.urls import include, path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("bundles", views.AdminBundleViewSet, basename="admin-bundle")
router.register("orders", views.AdminOrderViewSet, basename="admin-order")

urlpatterns = [
    path("networks/", views.NetworkList.as_view()),
    path("bundles/", views.BundleList.as_view()),
    path("checkout/", views.Checkout.as_view()),
    path("orders/<str:reference>/", views.OrderStatus.as_view()),
    path("orders/<str:reference>/verify/", views.VerifyOrder.as_view()),
    path("webhooks/paystack/", views.PaystackWebhook.as_view()),
    path("admin/login/", views.AdminLogin.as_view()),
    path("admin/stats/", views.AdminStats.as_view()),
    path("admin/", include(router.urls)),
]
