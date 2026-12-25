from django.urls import reverse

from .services.orders import sales_stats


def dashboard_callback(request, context):
    """Add sales figures to the admin home page."""
    if not request.user.has_perm("store.view_order"):
        return context
    stats = sales_stats()
    orders_url = reverse("admin:store_order_changelist")
    today, total = stats["today"], stats["all_time"]
    context["cards"] = [
        {"title": "Revenue today", "value": f"GHS {today['revenue']:,.2f}", "note": f"{today['orders']} order(s)"},
        {"title": "Profit today", "value": f"GHS {today['profit']:,.2f}", "note": "Before Paystack fees"},
        {"title": "Total revenue", "value": f"GHS {total['revenue']:,.2f}", "note": f"{total['orders']} order(s)"},
        {"title": "Total profit", "value": f"GHS {total['profit']:,.2f}", "note": "Before Paystack fees"},
        {"title": "Awaiting delivery", "value": stats["awaiting_delivery"], "note": "View orders",
         "url": f"{orders_url}?status__exact=paid"},
        {"title": "Needs review", "value": stats["needs_review"], "note": "View orders",
         "url": f"{orders_url}?status__exact=review"},
    ]
    return context
