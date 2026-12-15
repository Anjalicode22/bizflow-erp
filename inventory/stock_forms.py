
from django import forms
from .models import StockMovement


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = [
            "product",
            "warehouse",
            "movement_type",
            "quantity",
            "reference",
            "notes",
        ]

        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "warehouse": forms.Select(attrs={"class": "form-select"}),
            "movement_type": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
            }),
            "reference": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. PO-001 or ISSUE-001",
            }),
            "notes": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = (
            self.fields["product"].queryset.filter(is_active=True)
        )
        self.fields["warehouse"].queryset = (
            self.fields["warehouse"].queryset.filter(is_active=True)
        )
