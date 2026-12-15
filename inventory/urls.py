
from django.urls import path
from . import views

app_name = "inventory"

urlpatterns = [
    path("", views.inventory_dashboard, name="dashboard"),
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_create, name="product_create"),
    path(
        "products/<int:product_id>/edit/",
        views.product_edit,
        name="product_edit",
    ),
    path("warehouses/", views.warehouse_list, name="warehouse_list"),
path("warehouses/add/", views.warehouse_create, name="warehouse_create"),
path("stock/", views.stock_list, name="stock_list"),
path("stock/movement/add/", views.stock_movement_create, name="stock_movement_create"),
]
