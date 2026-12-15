
from django.contrib import admin
from django.urls import include, path
from inventory import views as inventory_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("sales/", include("sales.urls")),

    # Main ERP dashboard
    path("", inventory_views.main_dashboard, name="home"),

    # HR & Employee Management
    path("", include("hr_management.urls")),

    # Inventory & Warehouse Management
    path("inventory/", include("inventory.urls")),
]
