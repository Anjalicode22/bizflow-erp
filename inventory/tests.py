
from django.test import TestCase

from .models import Category, Product, StockMovement, Warehouse
from .views import get_stock_balance


class StockBalanceTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Electronics",
        )

        self.warehouse = Warehouse.objects.create(
            name="Central Warehouse",
            location="Chhatrapati Sambhajinagar",
        )

        self.second_warehouse = Warehouse.objects.create(
            name="Secondary Warehouse",
            location="Pune",
        )

        self.product = Product.objects.create(
            sku="TEST-001",
            name="Test Wireless Mouse",
            category=self.category,
            unit_price=500,
            reorder_level=5,
        )

    def test_initial_stock_is_zero(self):
        balance = get_stock_balance(
            self.product,
            self.warehouse,
        )
        self.assertEqual(balance, 0)

    def test_stock_in_increases_balance(self):
        StockMovement.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=10,
        )

        balance = get_stock_balance(
            self.product,
            self.warehouse,
        )
        self.assertEqual(balance, 10)

    def test_stock_out_decreases_balance(self):
        StockMovement.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=10,
        )

        StockMovement.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            movement_type=StockMovement.MovementType.STOCK_OUT,
            quantity=3,
        )

        balance = get_stock_balance(
            self.product,
            self.warehouse,
        )
        self.assertEqual(balance, 7)

    def test_warehouse_stock_is_calculated_separately(self):
        StockMovement.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=10,
        )

        StockMovement.objects.create(
            product=self.product,
            warehouse=self.second_warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=20,
        )

        self.assertEqual(
            get_stock_balance(self.product, self.warehouse),
            10,
        )

        self.assertEqual(
            get_stock_balance(self.product, self.second_warehouse),
            20,
        )

    def test_total_stock_across_warehouses(self):
        StockMovement.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=10,
        )

        StockMovement.objects.create(
            product=self.product,
            warehouse=self.second_warehouse,
            movement_type=StockMovement.MovementType.STOCK_IN,
            quantity=20,
        )

        self.assertEqual(
            get_stock_balance(self.product),
            30,
        )
