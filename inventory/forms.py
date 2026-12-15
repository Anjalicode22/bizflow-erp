
from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "sku",
            "name",
            "category",
            "description",
            "unit",
            "unit_price",
            "reorder_level",
            "is_active",
        ]

        widgets = {
            "sku": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. PROD-001",
            }),
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter product name",
            }),
            "category": forms.Select(attrs={
                "class": "form-select",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
            }),
            "unit": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "pcs, kg, box, etc.",
            }),
            "unit_price": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0",
            }),
            "reorder_level": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }
