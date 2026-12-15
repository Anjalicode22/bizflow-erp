
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EmployeeCreateForm, EmployeeUpdateForm
from .models import Employee


@login_required
@permission_required("hr_management.view_employee", raise_exception=True)
def employee_list(request):
    search_query = request.GET.get("q", "").strip()

    employees = (
        Employee.objects
        .select_related("user", "department", "designation")
        .order_by("employee_id")
    )

    if search_query:
        employees = employees.filter(
            Q(employee_id__icontains=search_query)
            | Q(user__username__icontains=search_query)
            | Q(user__first_name__icontains=search_query)
            | Q(user__last_name__icontains=search_query)
            | Q(department__name__icontains=search_query)
            | Q(designation__title__icontains=search_query)
        )

    paginator = Paginator(employees, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "search_query": search_query,
        "total_employees": Employee.objects.count(),
        "active_employees": Employee.objects.filter(is_active=True).count(),
        "inactive_employees": Employee.objects.filter(is_active=False).count(),
    }

    return render(request, "hr_management/employee_list.html", context)


@login_required
@permission_required("hr_management.add_employee", raise_exception=True)
def employee_create(request):
    if request.method == "POST":
        form = EmployeeCreateForm(request.POST)

        if form.is_valid():
            employee = form.save()
            messages.success(
                request,
                f"Employee {employee.employee_id} was created successfully.",
            )
            return redirect("hr_management:employee_list")
    else:
        form = EmployeeCreateForm()

    return render(
        request,
        "hr_management/employee_form.html",
        {"form": form},
    )


@login_required
@permission_required("hr_management.change_employee", raise_exception=True)
def employee_edit(request, employee_id):
    employee = get_object_or_404(
        Employee.objects.select_related("user", "department", "designation"),
        pk=employee_id,
    )

    initial_data = {
        "employee_id": employee.employee_id,
        "first_name": employee.user.first_name,
        "last_name": employee.user.last_name,
        "email": employee.user.email,
        "department": employee.department_id,
        "designation": employee.designation_id,
        "phone": employee.phone,
        "date_of_joining": employee.date_of_joining,
        "salary": employee.salary,
        "is_active": employee.is_active,
    }

    if request.method == "POST":
        form = EmployeeUpdateForm(request.POST, employee=employee)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                f"Employee {employee.employee_id} updated successfully.",
            )
            return redirect("hr_management:employee_list")
    else:
        form = EmployeeUpdateForm(employee=employee, initial=initial_data)

    return render(
        request,
        "hr_management/employee_form.html",
        {
            "form": form,
            "employee": employee,
            "is_edit": True,
        },
    )


@login_required
@permission_required("hr_management.view_employee", raise_exception=True)
def employee_detail(request, employee_id):
    employee = get_object_or_404(
        Employee.objects.select_related("user", "department", "designation"),
        pk=employee_id,
    )

    return render(
        request,
        "hr_management/employee_detail.html",
        {"employee": employee},
    )
