
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from hr_management.models import Employee
from sales.models import SalesOrder

from .forms import ProductForm
from .models import Category, Product, StockMovement, Warehouse
from .stock_forms import StockMovementForm
from .warehouse_forms import WarehouseForm

@login_required
def main_dashboard(request):
    user = request.user

    context = {
        "can_view_hr": user.has_perm("hr_management.view_employee"),
        "can_view_inventory": user.has_perm("inventory.view_product"),
        "can_view_sales": user.has_perm("sales.view_salesorder"),
        "total_employees": 0,
        "active_employees": 0,
        "total_products": 0,
        "total_categories": 0,
        "total_warehouses": 0,
        "total_stock_in": 0,
        "total_stock_out": 0,
        "low_stock_products": [],
        "low_stock_count": 0,
        "total_orders": 0,
        "pending_orders": 0,
        "shipped_orders": 0,
        "invoiced_orders": 0,
        "sales_total": 0,
        "recent_orders": [],
        "recent_movements": [],
    }

    if context["can_view_hr"]:
        context["total_employees"] = Employee.objects.count()
        context["active_employees"] = Employee.objects.filter(
            is_active=True
        ).count()

    if context["can_view_inventory"]:
        active_products = Product.objects.filter(is_active=True)
        context["total_products"] = active_products.count()

        if user.has_perm("inventory.view_category"):
            context["total_categories"] = Category.objects.count()

        if user.has_perm("inventory.view_warehouse"):
            context["total_warehouses"] = Warehouse.objects.filter(
                is_active=True
            ).count()

        if user.has_perm("inventory.view_stockmovement"):
            movements = StockMovement.objects.all()

            context["total_stock_in"] = movements.filter(
                movement_type=StockMovement.MovementType.STOCK_IN
            ).count()
            context["total_stock_out"] = movements.filter(
                movement_type=StockMovement.MovementType.STOCK_OUT
            ).count()
            context["recent_movements"] = (
                movements.select_related("product", "warehouse")
                .order_by("-movement_date")[:5]
            )

    if context["can_view_sales"]:
        orders = SalesOrder.objects.all()
        context["total_orders"] = orders.count()
        context["pending_orders"] = orders.filter(
            status__in=[
                SalesOrder.Status.DRAFT,
                SalesOrder.Status.CONFIRMED,
            ]
        ).count()
        context["shipped_orders"] = orders.filter(
            status=SalesOrder.Status.SHIPPED
        ).count()
        context["invoiced_orders"] = orders.filter(
            status=SalesOrder.Status.INVOICED
        ).count()
        completed_orders = orders.filter(
            status__in=[
                SalesOrder.Status.SHIPPED,
                SalesOrder.Status.INVOICED,
            ]
        )
        context["sales_total"] = sum(
            (order.total_amount for order in completed_orders),
            start=0,
        )
        context["recent_orders"] = (
            orders.select_related("customer")
            .order_by("-created_at")[:5]
        )

    return render(request, "inventory/dashboard.html", context)


@login_required
@permission_required("inventory.view_product", raise_exception=True)
def inventory_dashboard(request):
    user = request.user

    # Initialize dashboard values.
    context = {
        "total_employees": 0,
        "active_employees": 0,
        "total_products": 0,
        "total_categories": 0,
        "total_warehouses": 0,
        "total_stock_in": 0,
        "total_stock_out": 0,
        "low_stock_products": [],
        "low_stock_count": 0,
        "total_orders": 0,
        "pending_orders": 0,
        "shipped_orders": 0,
        "invoiced_orders": 0,
        "sales_total": 0,
        "recent_orders": [],
        "recent_movements": [],
        "can_view_hr": user.has_perm("hr_management.view_employee"),
        "can_view_inventory": user.has_perm("inventory.view_product"),
        "can_view_sales": user.has_perm("sales.view_salesorder"),
    }

    # HR statistics are visible only with employee-view permission.
    if context["can_view_hr"]:
        context["total_employees"] = Employee.objects.count()
        context["active_employees"] = Employee.objects.filter(
            is_active=True
        ).count()

    # Inventory statistics.
    if context["can_view_inventory"]:
        active_products = Product.objects.filter(is_active=True)

        context["total_products"] = active_products.count()

        if user.has_perm("inventory.view_category"):
            context["total_categories"] = Category.objects.count()

        if user.has_perm("inventory.view_warehouse"):
            context["total_warehouses"] = Warehouse.objects.filter(
                is_active=True
            ).count()

        if user.has_perm("inventory.view_stockmovement"):
            movements = StockMovement.objects.all()

            context["total_stock_in"] = movements.filter(
                movement_type=StockMovement.MovementType.STOCK_IN
            ).count()

            context["total_stock_out"] = movements.filter(
                movement_type=StockMovement.MovementType.STOCK_OUT
            ).count()

            context["recent_movements"] = (
                movements.select_related("product", "warehouse")
                .order_by("-movement_date")[:5]
            )

            low_stock_products = []

            for product in active_products:
                stock_in = movements.filter(
                    product=product,
                    movement_type=StockMovement.MovementType.STOCK_IN,
                ).aggregate(total=Sum("quantity"))["total"] or 0

                stock_out = movements.filter(
                    product=product,
                    movement_type=StockMovement.MovementType.STOCK_OUT,
                ).aggregate(total=Sum("quantity"))["total"] or 0

                available_stock = stock_in - stock_out

                if available_stock <= product.reorder_level:
                    low_stock_products.append({
                        "product": product,
                        "available_stock": available_stock,
                    })

            context["low_stock_products"] = low_stock_products
            context["low_stock_count"] = len(low_stock_products)

    # Sales statistics are visible only with sales-order view permission.
    if context["can_view_sales"]:
        orders = SalesOrder.objects.all()

        context["total_orders"] = orders.count()

        context["pending_orders"] = orders.filter(
            status__in=[
                SalesOrder.Status.DRAFT,
                SalesOrder.Status.CONFIRMED,
            ]
        ).count()

        context["shipped_orders"] = orders.filter(
            status=SalesOrder.Status.SHIPPED
        ).count()

        context["invoiced_orders"] = orders.filter(
            status=SalesOrder.Status.INVOICED
        ).count()

        completed_orders = orders.filter(
            status__in=[
                SalesOrder.Status.SHIPPED,
                SalesOrder.Status.INVOICED,
            ]
        )

        context["sales_total"] = sum(
            (order.total_amount for order in completed_orders),
            start=0,
        )

        context["recent_orders"] = (
            orders.select_related("customer")
            .order_by("-created_at")[:5]
        )

    return render(request, "inventory/dashboard.html", context)


@login_required
@permission_required("inventory.view_product", raise_exception=True)
def product_list(request):
    products = Product.objects.select_related("category").all()

    search_query = request.GET.get("q", "").strip()

    if search_query:
        products = products.filter(
            Q(sku__icontains=search_query)
            | Q(name__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    return render(request, "inventory/product_list.html", {
        "products": products,
        "search_query": search_query,
    })


@login_required
@permission_required("inventory.add_product", raise_exception=True)
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Product created successfully.")
            return redirect("inventory:product_list")
    else:
        form = ProductForm()

    return render(request, "inventory/product_form.html", {
        "form": form,
        "page_title": "Add Product",
    })


@login_required
@permission_required("inventory.change_product", raise_exception=True)
def product_edit(request, product_id):
    product = get_object_or_404(Product, pk=product_id)

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully.")
            return redirect("inventory:product_list")
    else:
        form = ProductForm(instance=product)

    return render(request, "inventory/product_form.html", {
        "form": form,
        "page_title": "Edit Product",
    })


@login_required
@permission_required("inventory.view_warehouse", raise_exception=True)
def warehouse_list(request):
    warehouses = Warehouse.objects.all()

    return render(request, "inventory/warehouse_list.html", {
        "warehouses": warehouses,
    })


@login_required
@permission_required("inventory.add_warehouse", raise_exception=True)
def warehouse_create(request):
    if request.method == "POST":
        form = WarehouseForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Warehouse created successfully.")
            return redirect("inventory:warehouse_list")
    else:
        form = WarehouseForm()

    return render(request, "inventory/warehouse_form.html", {
        "form": form,
        "page_title": "Add Warehouse",
    })


def get_stock_balance(product, warehouse=None):
    movements = StockMovement.objects.filter(product=product)

    if warehouse is not None:
        movements = movements.filter(warehouse=warehouse)

    stock_in = movements.filter(
        movement_type=StockMovement.MovementType.STOCK_IN
    ).aggregate(total=Sum("quantity"))["total"] or 0

    stock_out = movements.filter(
        movement_type=StockMovement.MovementType.STOCK_OUT
    ).aggregate(total=Sum("quantity"))["total"] or 0

    return stock_in - stock_out


@login_required
@permission_required("inventory.add_stockmovement", raise_exception=True)
def stock_movement_create(request):
    if request.method == "POST":
        form = StockMovementForm(request.POST)

        if form.is_valid():
            movement = form.save(commit=False)

            with transaction.atomic():
                product = Product.objects.select_for_update().get(
                    pk=movement.product_id
                )

                if (
                    movement.movement_type
                    == StockMovement.MovementType.STOCK_OUT
                ):
                    current_stock = get_stock_balance(
                        product,
                        movement.warehouse,
                    )

                    if movement.quantity > current_stock:
                        form.add_error(
                            "quantity",
                            f"Only {current_stock} units are available "
                            "in this warehouse.",
                        )
                    else:
                        movement.save()
                        messages.success(
                            request,
                            "Stock-out recorded successfully.",
                        )
                        return redirect("inventory:stock_list")
                else:
                    movement.save()
                    messages.success(
                        request,
                        "Stock-in recorded successfully.",
                    )
                    return redirect("inventory:stock_list")

    else:
        form = StockMovementForm()

    return render(request, "inventory/stock_movement_form.html", {
        "form": form,
        "page_title": "Record Stock Movement",
    })


@login_required
@permission_required(
    ("inventory.view_product", "inventory.view_stockmovement"),
    raise_exception=True,
)
def stock_list(request):
    movements = StockMovement.objects.select_related(
        "product", "warehouse"
    )

    products = Product.objects.filter(
        is_active=True
    ).select_related("category")

    warehouses = Warehouse.objects.filter(is_active=True)
    stock_rows = []

    for product in products:
        for warehouse in warehouses:
            balance = get_stock_balance(product, warehouse)

            stock_rows.append({
                "product": product,
                "warehouse": warehouse,
                "balance": balance,
                "is_low_stock": balance <= product.reorder_level,
            })

    recent_movements = movements.order_by("-movement_date")[:20]

    return render(request, "inventory/stock_list.html", {
        "stock_rows": stock_rows,
        "recent_movements": recent_movements,
    })
