from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.utils.translation import gettext_lazy as _

from accounts.roles import GROUP_ADMINS, GROUP_INSTRUCTORS, GROUP_STUDENTS


def group_required(*group_names, redirect_url="accounts:dashboard_redirect"):
    """Restrict a view to users in one of the given Groups (or superusers)."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or any(user.in_group(name) for name in group_names):
                return view_func(request, *args, **kwargs)
            messages.error(request, _("You do not have permission to access this page."))
            return redirect(redirect_url)

        return _wrapped

    return decorator


# Backwards-compatible name
role_required = group_required


def student_required(view_func):
    return group_required(GROUP_STUDENTS)(view_func)


def instructor_required(view_func):
    return group_required(GROUP_INSTRUCTORS, GROUP_ADMINS)(view_func)


def admin_role_required(view_func):
    return group_required(GROUP_ADMINS)(view_func)
