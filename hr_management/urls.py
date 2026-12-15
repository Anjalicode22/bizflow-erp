
from django.urls import path
from . import views

app_name = "hr_management"

urlpatterns = [
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/add/", views.employee_create, name="employee_create"),
    path(
        "employees/<int:employee_id>/",
        views.employee_detail,
        name="employee_detail",
    ),
    path(
        "employees/<int:employee_id>/edit/",
        views.employee_edit,
        name="employee_edit",
    ),
]
