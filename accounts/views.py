
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def role_required(*allowed_roles):
    """
    Allow access only to authenticated users who belong to
    an allowed group. Superusers always have access.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            user = request.user

            if user.is_superuser:
                return view_func(request, *args, **kwargs)

            if user.groups.filter(name__in=allowed_roles).exists():
                return view_func(request, *args, **kwargs)

            messages.error(
                request,
                "You do not have permission to access this page."
            )
            raise PermissionDenied

        return wrapper

    return decorator


def permission_required_for_app(app_label, model_name, action="view"):
    """
    Require a specific Django model permission.
    Example: inventory.view_product
    """
    permission_name = f"{app_label}.{action}_{model_name}"

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            user = request.user

            if user.is_superuser or user.has_perm(permission_name):
                return view_func(request, *args, **kwargs)

            raise PermissionDenied

        return wrapper

    return decorator
