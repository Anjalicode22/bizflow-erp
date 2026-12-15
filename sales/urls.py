
from django.urls import path
from . import views

app_name = "sales"

urlpatterns = [
    # Customer management
    path("customers/", views.customer_list, name="customer_list"),
    path("customers/add/", views.customer_create, name="customer_create"),
    path(
        "customers/<int:customer_id>/edit/",
        views.customer_edit,
        name="customer_edit",
    ),

    # Sales order management
    path("orders/", views.order_list, name="order_list"),
    path("orders/create/", views.order_create, name="order_create"),
    path(
        "orders/<int:order_id>/",
        views.order_detail,
        name="order_detail",
    ),
    path(
        "orders/<int:order_id>/transition/<str:new_status>/",
        views.order_transition,
        name="order_transition",
    ),
    path(
        "orders/<int:order_id>/assign-warehouses/",
        views.order_assign_warehouses,
        name="order_assign_warehouses",
    ),
    path(
    "orders/<int:order_id>/invoice/create/",
    views.invoice_create,
    name="invoice_create",
),

path(
    "invoices/",
    views.invoice_list,
    name="invoice_list",
),

path(
    "invoices/<int:invoice_id>/",
    views.invoice_detail,
    name="invoice_detail",
),
]
