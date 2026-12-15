
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission


class Command(BaseCommand):
    help = "Configure role-based permissions for BizFlow ERP"

    # Format: app_label -> model_name -> allowed actions
    ROLE_PERMISSIONS = {
        "Admin": {
            "hr_management": {
                "department": ["add", "change", "delete", "view"],
                "designation": ["add", "change", "delete", "view"],
                "employee": ["add", "change", "delete", "view"],
            },
            "inventory": {
                "category": ["add", "change", "delete", "view"],
                "product": ["add", "change", "delete", "view"],
                "warehouse": ["add", "change", "delete", "view"],
                "stockmovement": ["add", "change", "delete", "view"],
            },
            "sales": {
                "customer": ["add", "change", "delete", "view"],
                "salesorder": ["add", "change", "delete", "view"],
                "salesorderitem": ["add", "change", "delete", "view"],
                "invoice": ["add", "change", "delete", "view"],
            },
        },

        "HR": {
            "hr_management": {
                "department": ["add", "change", "view"],
                "designation": ["add", "change", "view"],
                "employee": ["add", "change", "view"],
            },
        },

        "Inventory Staff": {
            "inventory": {
                "category": ["add", "change", "view"],
                "product": ["add", "change", "view"],
                "warehouse": ["add", "change", "view"],
                "stockmovement": ["add", "view"],
            },
        },

        "Sales Staff": {
            "sales": {
                "customer": ["add", "change", "view"],
                "salesorder": ["add", "change", "view"],
                "salesorderitem": ["add", "change", "view"],
                "invoice": ["add", "view"],
            },
        },

        "Management": {
            "hr_management": {
                "department": ["view"],
                "designation": ["view"],
                "employee": ["view"],
            },
            "inventory": {
                "category": ["view"],
                "product": ["view"],
                "warehouse": ["view"],
                "stockmovement": ["view"],
            },
            "sales": {
                "customer": ["view"],
                "salesorder": ["view"],
                "salesorderitem": ["view"],
                "invoice": ["view"],
            },
        },
    }

    def handle(self, *args, **options):
        missing_permissions = []

        for role_name, app_permissions in self.ROLE_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=role_name)
            permission_ids = []

            for app_label, models_permissions in app_permissions.items():
                for model_name, actions in models_permissions.items():
                    for action in actions:
                        codename = f"{action}_{model_name}"

                        permission = Permission.objects.filter(
                            content_type__app_label=app_label,
                            content_type__model=model_name,
                            codename=codename,
                        ).first()

                        if permission:
                            permission_ids.append(permission.id)
                        else:
                            missing_permissions.append(
                                f"{app_label}.{codename}"
                            )

            # Replace permissions with the defined role permissions.
            group.permissions.set(permission_ids)

            self.stdout.write(
                self.style.SUCCESS(
                    f"{role_name}: {len(permission_ids)} permissions assigned"
                )
            )

        if missing_permissions:
            self.stderr.write(
                self.style.WARNING(
                    "\nPermissions not found. Check model names and migrations:"
                )
            )
            for codename in missing_permissions:
                self.stderr.write(f"  - {codename}")

        self.stdout.write(
            self.style.SUCCESS("\nBizFlow ERP role setup completed.")
        )
