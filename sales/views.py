from collections import defaultdict

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.db.models import Q, Sum
from django.forms import formset_factory
from django.shortcuts import get_object_or_404, redirect, render

from inventory.models import Product, StockMovement, Warehouse

from .forms import CustomerForm
from .models import Customer, Invoice, SalesOrder, SalesOrderItem
from .order_forms import SalesOrderForm, SalesOrderItemForm


@login_required
@permission_required("sales.view_customer", raise_exception=True)
def customer_list(request):
    
    search_query = request.GET.get("q", "").strip()

    customers = Customer.objects.all()

    if search_query:
        customers = customers.filter(
            Q(name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(phone__icontains=search_query)
        )

    return render(
        request,
        "sales/customer_list.html",
        {
            "customers": customers,
            "search_query": search_query,
        },
    )


@login_required
@permission_required("sales.add_customer", raise_exception=True)
def customer_create(request):
    if request.method == "POST":
        form = CustomerForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Customer created successfully.")
            return redirect("sales:customer_list")
    else:
        form = CustomerForm()

    return render(
        request,
        "sales/customer_form.html",
        {
            "form": form,
            "page_title": "Add Customer",
        },
    )


@login_required
@permission_required("sales.change_customer", raise_exception=True)
def customer_edit(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)

    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)

        if form.is_valid():
            form.save()
            messages.success(request, "Customer updated successfully.")
            return redirect("sales:customer_list")
    else:
        form = CustomerForm(instance=customer)

    return render(
        request,
        "sales/customer_form.html",
        {
            "form": form,
            "page_title": "Edit Customer",
        },
    )


@login_required
@permission_required("sales.add_salesorder", raise_exception=True)
def order_create(request):
    ItemFormSet = formset_factory(
        SalesOrderItemForm,
        extra=1,
        min_num=1,
        validate_min=True,
        max_num=20,
        validate_max=True,
    )

    if request.method == "POST":
        form = SalesOrderForm(request.POST)
        formset = ItemFormSet(request.POST, prefix="items")

        if form.is_valid() and formset.is_valid():
            valid_items = [
                item_form.cleaned_data
                for item_form in formset
                if item_form.cleaned_data
            ]

            if not valid_items:
                messages.error(
                    request,
                    "Add at least one product to the order.",
                )
            else:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.created_by = request.user
                    order.save()

                    for item_data in valid_items:
                        SalesOrderItem.objects.create(
                            order=order,
                            warehouse=item_data["warehouse"],
                            product=item_data["product"],
                            quantity=item_data["quantity"],
                            unit_price=item_data["unit_price"],
                        )

                messages.success(
                    request,
                    f"Sales order {order.order_number} created successfully.",
                )
                return redirect("sales:order_list")
    else:
        form = SalesOrderForm()
        formset = ItemFormSet(prefix="items")

    return render(
        request,
        "sales/order_form.html",
        {
            "form": form,
            "formset": formset,
            "page_title": "Create Sales Order",
        },
    )



@login_required
@permission_required("sales.view_salesorder", raise_exception=True)
def order_list(request):
    search_query = request.GET.get("q", "").strip()
    selected_status = request.GET.get("status", "").strip()

    orders = (
        SalesOrder.objects.select_related("customer", "created_by")
        .prefetch_related("items__product")
    )

    if search_query:
        orders = orders.filter(
            Q(order_number__icontains=search_query)
            | Q(customer__name__icontains=search_query)
        )

    valid_statuses = {choice[0] for choice in SalesOrder.Status.choices}

    if selected_status in valid_statuses:
        orders = orders.filter(status=selected_status)
    else:
        selected_status = ""

    return render(
        request,
        "sales/order_list.html",
        {
            "orders": orders,
            "search_query": search_query,
            "selected_status": selected_status,
            "status_choices": SalesOrder.Status.choices,
        },
    )



def get_order_stock_balance(product, warehouse):
    movements = StockMovement.objects.filter(
        product=product,
        warehouse=warehouse,
    )

    stock_in = (
        movements.filter(
            movement_type=StockMovement.MovementType.STOCK_IN
        ).aggregate(total=Sum("quantity"))["total"]
        or 0
    )

    stock_out = (
        movements.filter(
            movement_type=StockMovement.MovementType.STOCK_OUT
        ).aggregate(total=Sum("quantity"))["total"]
        or 0
    )

    return stock_in - stock_out


@login_required
@permission_required("sales.view_salesorder", raise_exception=True)
def order_detail(request, order_id):
    order = get_object_or_404(
        SalesOrder.objects.select_related("customer", "created_by"),
        pk=order_id,
    )

    items = order.items.select_related("product", "warehouse").all()

    return render(
        request,
        "sales/order_detail.html",
        {
            "order": order,
            "items": items,
        },
    )


@login_required
@permission_required("sales.change_salesorder", raise_exception=True)
def order_assign_warehouses(request, order_id):
    if request.method == "POST":
        with transaction.atomic():
            order = get_object_or_404(
                SalesOrder.objects.select_for_update(),
                pk=order_id,
            )

            if order.status not in (
                SalesOrder.Status.DRAFT,
                SalesOrder.Status.CONFIRMED,
            ):
                messages.error(
                    request,
                    "Warehouses cannot be changed after an order is shipped.",
                )
                return redirect("sales:order_detail", order_id=order.id)

            items = list(order.items.select_for_update().all())

            if not items:
                messages.error(request, "This order has no items.")
                return redirect("sales:order_detail", order_id=order.id)

            assignments = []

            for item in items:
                warehouse_id = request.POST.get(
                    f"warehouse_{item.id}",
                    "",
                )

                if not warehouse_id.isdigit():
                    messages.error(
                        request,
                        "Please select a warehouse for every order item.",
                    )
                    return redirect(
                        "sales:order_assign_warehouses",
                        order_id=order.id,
                    )

                warehouse = Warehouse.objects.filter(
                    pk=int(warehouse_id),
                    is_active=True,
                ).first()

                if warehouse is None:
                    messages.error(
                        request,
                        "One of the selected warehouses is invalid or inactive.",
                    )
                    return redirect(
                        "sales:order_assign_warehouses",
                        order_id=order.id,
                    )

                assignments.append((item, warehouse))

            for item, warehouse in assignments:
                item.warehouse = warehouse
                item.save(update_fields=["warehouse"])

        messages.success(
            request,
            "Warehouses assigned successfully. You can now retry shipping.",
        )
        return redirect("sales:order_detail", order_id=order.id)

    order = get_object_or_404(
        SalesOrder.objects.select_related("customer"),
        pk=order_id,
    )

    if order.status not in (
        SalesOrder.Status.DRAFT,
        SalesOrder.Status.CONFIRMED,
    ):
        messages.error(
            request,
            "Warehouses cannot be changed after an order is shipped.",
        )
        return redirect("sales:order_detail", order_id=order.id)

    items = order.items.select_related("product", "warehouse").all()
    warehouses = Warehouse.objects.filter(is_active=True)

    return render(
        request,
        "sales/order_assign_warehouse.html",
        {
            "order": order,
            "items": items,
            "warehouses": warehouses,
        },
    )


@login_required
@permission_required("sales.change_salesorder", raise_exception=True)
def order_transition(request, order_id, new_status):
    if request.method != "POST":
        return redirect("sales:order_detail", order_id=order_id)

    allowed_transitions = {
        SalesOrder.Status.DRAFT: SalesOrder.Status.CONFIRMED,
        SalesOrder.Status.CONFIRMED: SalesOrder.Status.SHIPPED,
    }

    with transaction.atomic():
        order = get_object_or_404(
            SalesOrder.objects.select_for_update(),
            pk=order_id,
        )

        expected_status = allowed_transitions.get(order.status)

        if new_status != expected_status:
            messages.error(
                request,
                "This order cannot move to that status.",
            )
            return redirect("sales:order_detail", order_id=order.id)

        if new_status == SalesOrder.Status.SHIPPED:
            items = list(
                order.items.select_related("product", "warehouse").all()
            )

            if not items:
                messages.error(
                    request,
                    "An empty order cannot be shipped.",
                )
                return redirect("sales:order_detail", order_id=order.id)

            if any(item.warehouse_id is None for item in items):
                messages.error(
                    request,
                    "A warehouse is missing from an order item. "
                    "Assign a warehouse before shipping.",
                )
                return redirect("sales:order_detail", order_id=order.id)

            # Combine quantities for each product and warehouse.
            requested = defaultdict(int)

            for item in items:
                requested[(item.product_id, item.warehouse_id)] += (
                    item.quantity
                )

            # Lock products in a consistent order.
            product_ids = sorted(
                {item.product_id for item in items}
            )

            locked_products = {
                product.id: product
                for product in (
                    Product.objects.select_for_update()
                    .filter(id__in=product_ids)
                    .order_by("id")
                )
            }

            # Check stock before recording any stock-out movements.
            for (product_id, warehouse_id), quantity in requested.items():
                product = locked_products[product_id]
                warehouse = Warehouse.objects.get(pk=warehouse_id)

                available = get_order_stock_balance(product, warehouse)

                if quantity > available:
                    messages.error(
                        request,
                        f"Insufficient stock for {product.name} in "
                        f"{warehouse.name}. Available: {available}; "
                        f"required: {quantity}.",
                    )
                    return redirect(
                        "sales:order_detail",
                        order_id=order.id,
                    )

            # Record stock-out movements after all checks pass.
            for item in items:
                StockMovement.objects.create(
                    product=item.product,
                    warehouse=item.warehouse,
                    movement_type=StockMovement.MovementType.STOCK_OUT,
                    quantity=item.quantity,
                    reference=order.order_number,
                    notes=(
                        f"Stock issued for sales order "
                        f"{order.order_number}"
                    ),
                )

        order.status = new_status
        order.save(update_fields=["status", "updated_at"])

    messages.success(
        request,
        f"Order {order.order_number} updated to "
        f"{order.get_status_display()}.",
    )

    return redirect("sales:order_detail", order_id=order.id)


@login_required
@permission_required("sales.add_invoice", raise_exception=True)
def invoice_create(request, order_id):
    if request.method != "POST":
        return redirect("sales:order_detail", order_id=order_id)

    with transaction.atomic():
        order = get_object_or_404(
            SalesOrder.objects.select_for_update().select_related("customer"),
            pk=order_id,
        )

        if order.status != SalesOrder.Status.SHIPPED:
            messages.error(
                request,
                "An invoice can only be generated for a shipped order.",
            )
            return redirect("sales:order_detail", order_id=order.id)

        if not order.items.exists():
            messages.error(
                request,
                "An invoice cannot be generated for an empty order.",
            )
            return redirect("sales:order_detail", order_id=order.id)

        invoice, created = Invoice.objects.get_or_create(order=order)

        if created:
            order.status = SalesOrder.Status.INVOICED
            order.save(update_fields=["status", "updated_at"])

            messages.success(
                request,
                f"Invoice {invoice.invoice_number} created successfully.",
            )
        else:
            messages.info(
                request,
                f"Invoice {invoice.invoice_number} already exists.",
            )

    return redirect("sales:invoice_detail", invoice_id=invoice.id)


@login_required
@permission_required("sales.view_invoice", raise_exception=True)
def invoice_list(request):
    search_query = request.GET.get("q", "").strip()

    invoices = Invoice.objects.select_related(
        "order__customer",
    ).all()

    if search_query:
        invoices = invoices.filter(
            Q(invoice_number__icontains=search_query)
            | Q(order__order_number__icontains=search_query)
            | Q(order__customer__name__icontains=search_query)
        )

    return render(
        request,
        "sales/invoice_list.html",
        {
            "invoices": invoices,
            "search_query": search_query,
        },
    )

@login_required
@permission_required("sales.view_invoice", raise_exception=True)
def invoice_detail(request, invoice_id):
    invoice = get_object_or_404(
        Invoice.objects.select_related("order__customer"),
        pk=invoice_id,
    )

    items = invoice.order.items.select_related(
        "product",
        "warehouse",
    ).all()

    return render(
        request,
        "sales/invoice_detail.html",
        {
            "invoice": invoice,
            "order": invoice.order,
            "customer": invoice.order.customer,
            "items": items,
        },
    )
