
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse

from .models import Department, Designation, Employee


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description")
    search_fields = ("name",)


@admin.register(Designation)
class DesignationAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "description")
    search_fields = ("title",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "user",
        "department",
        "designation",
        "phone",
        "date_of_joining",
        "salary",
        "is_active",
    )

    list_filter = ("department", "designation", "is_active")

    search_fields = (
        "employee_id",
        "user__username",
        "user__first_name",
        "user__last_name",
    )

    list_editable = ("is_active",)
    ordering = ("employee_id",)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        return super().formfield_for_foreignkey(
            db_field, request, **kwargs
        )
