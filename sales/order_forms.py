
from django import forms

from .models import SalesOrder, SalesOrderItem


class SalesOrderForm(forms.ModelForm):
    class Meta:
        model = SalesOrder
        fields = ["customer", "notes"]
        widgets = {
            "customer": forms.Select(attrs={
                "class": "form-select",
            }),
            "notes": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Optional order notes",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["customer"].queryset = (
            self.fields["customer"].queryset.filter(is_active=True)
        )



class SalesOrderItemForm(forms.ModelForm):
    class Meta:
        model = SalesOrderItem
        fields = ["warehouse", "product", "quantity", "unit_price"]
        widgets = {
            "warehouse": forms.Select(attrs={"class": "form-select"}),
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
            }),
            "unit_price": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0.01",
                "step": "0.01",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        from inventory.models import Product, Warehouse

        self.fields["product"].queryset = Product.objects.filter(
            is_active=True
        )
        self.fields["warehouse"].queryset = Warehouse.objects.filter(
            is_active=True
        )
