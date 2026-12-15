# Create your tests here.

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from inventory.models import Category, Product, StockMovement, Warehouse

from .models import Customer, Invoice, SalesOrder, SalesOrderItem

User = get_user_model()


class SalesWorkflowTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="sales_test_user",
            password="TestPassword123!",
        )
        permissions = Permission.objects.filter(
    content_type__app_label="sales",
    codename__in=[
        "change_salesorder",
        "add_invoice",
        "view_invoice",
    ],
)
        
        self.user.user_permissions.add(*permissions)

        self.client.force_login(self.user)

        self.customer = Customer.objects.create(
            name="Test Customer",
            email="customer@example.com",
        )

        self.category = Category.objects.create(
            name="Test Electronics",
        )

        self.warehouse = Warehouse.objects.create(
            name="Test Central Warehouse",
            location="Chhatrapati Sambhajinagar",
        )

        self.product = Product.objects.create(
            sku="SALE-TEST-001",
            name="Test Laptop",
            category=self.category,
            unit_price=25000,
            reorder_level=5,
        )

        self.order = SalesOrder.objects.create(
            customer=self.customer,
            created_by=self.user,
        )

        self.item = SalesOrderItem.objects.create(
            order=self.order,
            warehouse=self.warehouse,
            product=self.product,
            quantity=2,
            unit_price=25000,
        )

    def add_stock(self, quantity):
        StockMovement.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=quantity,
        )

    def transition_order(self, new_status):
        return self.client.post(
            reverse(
                "sales:order_transition",
                args=[self.order.id, new_status],
            )
        )

    def test_order_number_is_generated(self):
        self.assertTrue(self.order.order_number.startswith("SO-"))

    def test_order_total_amount(self):
        self.assertEqual(self.order.total_amount, 50000)

    def test_draft_order_can_be_confirmed(self):
        response = self.transition_order("CONFIRMED")

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.status,
            SalesOrder.Status.CONFIRMED,
        )
        self.assertEqual(response.status_code, 302)

    def test_confirmed_order_can_be_shipped(self):
        self.add_stock(10)

        self.transition_order("CONFIRMED")
        response = self.transition_order("SHIPPED")

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.status,
            SalesOrder.Status.SHIPPED,
        )

        self.assertEqual(
            StockMovement.objects.filter(
                reference=self.order.order_number,
                movement_type=StockMovement.MovementType.STOCK_OUT,
            ).count(),
            1,
        )

        self.assertEqual(response.status_code, 302)

    def test_insufficient_stock_prevents_shipping(self):
        self.add_stock(1)

        self.transition_order("CONFIRMED")
        self.transition_order("SHIPPED")

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.status,
            SalesOrder.Status.CONFIRMED,
        )

        self.assertFalse(
            StockMovement.objects.filter(
                reference=self.order.order_number,
                movement_type=StockMovement.MovementType.STOCK_OUT,
            ).exists()
        )

    def test_invoice_cannot_be_created_before_shipping(self):
        response = self.client.post(
            reverse(
                "sales:invoice_create",
                args=[self.order.id],
            )
        )

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.status,
            SalesOrder.Status.DRAFT,
        )
        self.assertFalse(Invoice.objects.exists())
        self.assertEqual(response.status_code, 302)

    def test_invoice_is_created_for_shipped_order(self):
        self.add_stock(10)

        self.transition_order("CONFIRMED")
        self.transition_order("SHIPPED")

        response = self.client.post(
            reverse(
                "sales:invoice_create",
                args=[self.order.id],
            )
        )

        self.order.refresh_from_db()

        invoice = Invoice.objects.get(order=self.order)

        self.assertEqual(
            self.order.status,
            SalesOrder.Status.INVOICED,
        )

        self.assertTrue(invoice.invoice_number.startswith("INV-"))
        self.assertEqual(invoice.total_amount, 50000)

        self.assertRedirects(
            response,
            reverse(
                "sales:invoice_detail",
                args=[invoice.id],
            ),
        )
