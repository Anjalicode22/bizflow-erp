
from django.contrib import admin
from .models import Category, Warehouse, Product, StockMovement


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "location")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "sku",
        "name",
        "category",
        "unit_price",
        "reorder_level",
        "is_active",
    )
    list_filter = ("category", "is_active")
    search_fields = ("sku", "name")
    list_select_related = ("category",)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "warehouse",
        "movement_type",
        "quantity",
        "movement_date",
    )
    list_filter = ("movement_type", "warehouse", "movement_date")
    search_fields = ("product__sku", "product__name", "reference")
    list_select_related = ("product", "warehouse")
    readonly_fields = ("movement_date",)
