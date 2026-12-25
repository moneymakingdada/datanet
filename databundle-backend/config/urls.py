from django.contrib import admin
from django.urls import include, path

admin.site.index_title = "Dashboard"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("store.urls")),
]
