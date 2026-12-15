
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction

from .models import Department, Designation, Employee

User = get_user_model()


class EmployeeCreateForm(forms.Form):
    employee_id = forms.CharField(max_length=20)
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)

    email = forms.EmailField()

    password = forms.CharField(
        widget=forms.PasswordInput,
        min_length=8,
    )

    department = forms.ModelChoiceField(
        queryset=Department.objects.all()
    )

    designation = forms.ModelChoiceField(
        queryset=Designation.objects.all()
    )

    role = forms.ModelChoiceField(
        queryset=Group.objects.filter(
            name__in=[
                "HR",
                "Inventory Staff",
                "Sales Staff",
                "Management",
            ]
        ).order_by("name")
    )

    phone = forms.CharField(
        max_length=15,
        required=False,
    )

    date_of_joining = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"})
    )

    salary = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
        initial=0,
    )

    def clean_employee_id(self):
        employee_id = self.cleaned_data["employee_id"].strip()

        if Employee.objects.filter(
            employee_id=employee_id
        ).exists():
            raise forms.ValidationError(
                "This employee ID already exists."
            )

        return employee_id

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if User.objects.filter(
            username__iexact=username
        ).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        if User.objects.filter(
            email__iexact=email
        ).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email

    @transaction.atomic
    def save(self):
        if not self.is_valid():
            raise ValueError(
                "Cannot save an employee with invalid form data."
            )

        data = self.cleaned_data

        user = User.objects.create_user(
            username=data["username"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            email=data["email"],
            password=data["password"],
        )

        user.groups.add(data["role"])

        employee = Employee.objects.create(
            employee_id=data["employee_id"],
            user=user,
            department=data["department"],
            designation=data["designation"],
            phone=data["phone"],
            date_of_joining=data["date_of_joining"],
            salary=data["salary"],
        )

        return employee


class EmployeeUpdateForm(forms.Form):
    employee_id = forms.CharField(max_length=20)

    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)

    email = forms.EmailField()

    department = forms.ModelChoiceField(
        queryset=Department.objects.all()
    )

    designation = forms.ModelChoiceField(
        queryset=Designation.objects.all()
    )

    phone = forms.CharField(
        max_length=15,
        required=False,
    )

    date_of_joining = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"})
    )

    salary = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
    )

    is_active = forms.BooleanField(
        required=False,
        initial=True,
    )

    def __init__(self, *args, employee, **kwargs):
        self.employee = employee
        super().__init__(*args, **kwargs)

    def clean_employee_id(self):
        employee_id = self.cleaned_data["employee_id"].strip()

        duplicate = Employee.objects.filter(
            employee_id=employee_id
        ).exclude(
            pk=self.employee.pk
        ).exists()

        if duplicate:
            raise forms.ValidationError(
                "This employee ID already exists."
            )

        return employee_id

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        duplicate = User.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.employee.user.pk
        ).exists()

        if duplicate:
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email

    @transaction.atomic
    def save(self):
        if not self.is_valid():
            raise ValueError(
                "Cannot update an employee with invalid form data."
            )

        data = self.cleaned_data

        employee = self.employee
        user = employee.user

        employee.employee_id = data["employee_id"]
        employee.department = data["department"]
        employee.designation = data["designation"]
        employee.phone = data["phone"]
        employee.date_of_joining = data["date_of_joining"]
        employee.salary = data["salary"]
        employee.is_active = data["is_active"]
        employee.save()

        user.first_name = data["first_name"]
        user.last_name = data["last_name"]
        user.email = data["email"]
        user.save()

        return employee
