from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Custom user account for BizFlow ERP."""

    def __str__(self):
        return self.username