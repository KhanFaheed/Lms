from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.utils.translation import gettext_lazy as _

from accounts.roles import GROUP_ADMINS, GROUP_INSTRUCTORS, GROUP_STUDENTS


class GroupRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Require membership in one of ``allowed_groups`` (or superuser)."""

    allowed_groups = ()
    permission_denied_message = _("You do not have permission to access this page.")
    permission_denied_url = "accounts:dashboard_redirect"

    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True
        return any(user.in_group(name) for name in self.allowed_groups)

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        messages.error(self.request, self.permission_denied_message)
        return redirect(self.permission_denied_url)


# Backwards-compatible aliases
RoleRequiredMixin = GroupRequiredMixin


class StudentRequiredMixin(GroupRequiredMixin):
    allowed_groups = (GROUP_STUDENTS,)


class InstructorRequiredMixin(GroupRequiredMixin):
    allowed_groups = (GROUP_INSTRUCTORS, GROUP_ADMINS)


class AdminRoleRequiredMixin(GroupRequiredMixin):
    allowed_groups = (GROUP_ADMINS,)
