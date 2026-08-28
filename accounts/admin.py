from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for User model with email as username."""

    list_display = (
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'is_active',
        'group_list',
        'created_at',
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'phone_number')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone_number', 'avatar', 'bio')}),
        (_('Roles & Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'description': _(
                'Groups are roles. Seeded defaults: Admins, Instructors, Employees, Students. '
                'Create more Groups under Authentication and Authorization → Groups.'
            ),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name'),
        }),
        (_('Staff access'), {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'groups', 'user_permissions'),
            'description': _(
                'Set is_staff for Django admin login. Assign one or more Groups (roles) '
                'and optional direct permissions.'
            ),
        }),
    )

    filter_horizontal = ('groups', 'user_permissions')

    @admin.display(description=_('Groups'))
    def group_list(self, obj):
        return ', '.join(obj.groups.values_list('name', flat=True)) or '—'
