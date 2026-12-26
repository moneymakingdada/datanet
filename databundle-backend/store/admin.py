from django.contrib import admin, messages
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group, User
from rest_framework.authtoken.admin import TokenAdmin
from rest_framework.authtoken.models import TokenProxy
from unfold.admin import ModelAdmin
from unfold.decorators import action, display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import Bundle, Network, Order
from .services import orders


@admin.register(Network)
class NetworkAdmin(ModelAdmin):
    list_display = ["name", "code", "is_active"]
    list_editable = ["is_active"]


@admin.register(Bundle)
class BundleAdmin(ModelAdmin):
    list_display = ["bundle_name", "price", "cost_price", "is_active"]
    list_editable = ["price", "cost_price", "is_active"]  # edit prices straight from the list
    list_filter = ["network", "is_active"]
    list_select_related = ["network"]

    @display(description="Bundle")
    def bundle_name(self, obj):
        return str(obj)


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ["reference", "phone", "description", "amount", "status_badge", "created_at"]
    list_filter = ["status", "bundle__network", "created_at"]
    search_fields = ["reference", "phone", "email"]
    readonly_fields = ["reference", "bundle", "description", "amount", "cost", "phone", "email",
                       "status", "created_at", "paid_at", "delivered_at"]
    actions = ["mark_delivered", "mark_refunded"]
    actions_submit_line = ["deliver_this_order"]  # button at the bottom of an order's page

    @action(description="Mark as delivered", permissions=["change"])
    def deliver_this_order(self, request, obj):
        if orders.mark_delivered(Order.objects.filter(pk=obj.pk)):
            obj.refresh_from_db()  # so the page save doesn't put the old status back
            self.message_user(request, "Order marked as delivered.")
        else:
            self.message_user(request, f"Not changed: order is '{obj.get_status_display()}'.", messages.WARNING)

    @display(description="Status", ordering="status", label={
        "pending": "info", "paid": "warning", "processing": "info", "delivered": "success",
        "failed": "danger", "review": "danger",
    })
    def status_badge(self, obj):
        return obj.status, obj.get_status_display()

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Mark as delivered", permissions=["change"])
    def mark_delivered(self, request, queryset):
        self.message_user(request, f"{orders.mark_delivered(queryset)} order(s) marked delivered.")

    @admin.action(description="Mark as refunded (refund in Paystack first)", permissions=["change"])
    def mark_refunded(self, request, queryset):
        self.message_user(request, f"{orders.mark_refunded(queryset)} order(s) marked refunded.")


# Restyle the built-in admins so every page matches.
admin.site.unregister(User)
admin.site.unregister(Group)
admin.site.unregister(TokenProxy)


@admin.register(User)
class UnfoldUserAdmin(UserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class UnfoldGroupAdmin(GroupAdmin, ModelAdmin):
    pass


@admin.register(TokenProxy)
class UnfoldTokenAdmin(TokenAdmin, ModelAdmin):
    pass