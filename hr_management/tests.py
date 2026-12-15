
from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import Department, Designation, Employee

User = get_user_model()


class EmployeeModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="hr_test_user",
            first_name="Test",
            last_name="Employee",
            password="TestPassword123!",
        )

        self.department = Department.objects.create(
            name="Human Resources",
        )

        self.designation = Designation.objects.create(
            title="HR Executive",
        )

        self.employee = Employee.objects.create(
            employee_id="EMP-TEST-001",
            user=self.user,
            department=self.department,
            designation=self.designation,
            phone="9876543210",
            date_of_joining=date(2026, 1, 1),
            salary=30000,
        )

    def test_employee_is_created(self):
        self.assertEqual(Employee.objects.count(), 1)
        self.assertEqual(self.employee.employee_id, "EMP-TEST-001")

    def test_employee_string_representation(self):
        self.assertEqual(
            str(self.employee),
            "EMP-TEST-001 - Test Employee",
        )

    def test_employee_department_relationship(self):
        self.assertEqual(
            self.employee.department.name,
            "Human Resources",
        )

    def test_employee_designation_relationship(self):
        self.assertEqual(
            self.employee.designation.title,
            "HR Executive",
        )

    def test_employee_is_active_by_default(self):
        self.assertTrue(self.employee.is_active)


class EmployeePermissionTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="hr_permission_user",
            password="TestPassword123!",
        )

        self.permission = Permission.objects.get(
            content_type__app_label="hr_management",
            codename="view_employee",
        )

    def test_user_without_permission_gets_forbidden_response(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("hr_management:employee_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_user_with_permission_can_access_employee_list(self):
        self.user.user_permissions.add(self.permission)
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("hr_management:employee_list")
        )

        self.assertEqual(response.status_code, 200)
