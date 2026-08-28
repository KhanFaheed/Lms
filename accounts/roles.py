"""Groups-as-roles: seed defaults and tiny membership helpers.

Admins create/edit Groups (roles) and permissions in Django admin.
``setup_roles`` / ``post_migrate`` only seed the defaults below.
"""

from __future__ import annotations

from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

# Canonical seeded group names
GROUP_ADMINS = "Admins"
GROUP_INSTRUCTORS = "Instructors"
GROUP_EMPLOYEES = "Employees"
GROUP_STUDENTS = "Students"

SEEDED_GROUP_NAMES = (
    GROUP_ADMINS,
    GROUP_INSTRUCTORS,
    GROUP_EMPLOYEES,
    GROUP_STUDENTS,
)

# Legacy names from older seeds (migrated → Admins)
LEGACY_ADMIN_GROUP = "Course Admins"

DEFAULT_GROUPS_CONFIG = {
    GROUP_ADMINS: [
        ("courses", "course", ["add", "change", "delete", "view"]),
        ("courses", "lesson", ["add", "change", "delete", "view"]),
        ("courses", "module", ["add", "change", "delete", "view"]),
        ("courses", "category", ["add", "change", "delete", "view"]),
        ("enrolments", "enrolment", ["add", "change", "delete", "view"]),
        ("tests_app", "test", ["add", "change", "delete", "view"]),
        ("tests_app", "question", ["add", "change", "delete", "view"]),
        ("tests_payments", "payment", ["view"]),
        ("accounts", "user", ["view", "change"]),
    ],
    GROUP_INSTRUCTORS: [
        ("courses", "course", ["add", "change", "delete", "view"]),
        ("courses", "lesson", ["add", "change", "delete", "view"]),
        ("courses", "module", ["add", "change", "delete", "view"]),
        ("enrolments", "enrolment", ["view"]),
        ("tests_app", "test", ["add", "change", "delete", "view"]),
        ("tests_app", "question", ["add", "change", "delete", "view"]),
    ],
    GROUP_EMPLOYEES: [
        ("courses", "course", ["view"]),
        ("courses", "lesson", ["view"]),
        ("enrolments", "enrolment", ["view", "change"]),
        ("accounts", "user", ["view"]),
        ("tests_app", "test", ["view"]),
    ],
    GROUP_STUDENTS: [
        ("courses", "course", ["view"]),
        ("courses", "lesson", ["view"]),
        ("enrolments", "enrolment", ["add", "view"]),
        ("tests_app", "test", ["view"]),
        ("tests_app", "testattempt", ["add", "view"]),
    ],
}


def ensure_default_role_groups(*, reset: bool = False) -> list[str]:
    """Create default Groups and attach seed permissions when ContentTypes exist."""
    messages: list[str] = []

    if reset:
        for name in SEEDED_GROUP_NAMES:
            deleted, _ = Group.objects.filter(name=name).delete()
            if deleted:
                messages.append(f"Deleted group: {name}")
        Group.objects.filter(name=LEGACY_ADMIN_GROUP).delete()

    # Rename legacy admin group if present
    legacy = Group.objects.filter(name=LEGACY_ADMIN_GROUP).first()
    if legacy and not Group.objects.filter(name=GROUP_ADMINS).exists():
        legacy.name = GROUP_ADMINS
        legacy.save(update_fields=["name"])
        messages.append(f"Renamed {LEGACY_ADMIN_GROUP} → {GROUP_ADMINS}")

    for group_name, permission_specs in DEFAULT_GROUPS_CONFIG.items():
        group, created = Group.objects.get_or_create(name=group_name)
        messages.append(
            f"Created group: {group_name}" if created else f"Group already exists: {group_name}"
        )

        for app_label, model_name, actions in permission_specs:
            try:
                content_type = ContentType.objects.get(
                    app_label=app_label,
                    model=model_name,
                )
            except ContentType.DoesNotExist:
                messages.append(f"Content type not found for {app_label}.{model_name}")
                continue

            for action in actions:
                codename = f"{action}_{model_name}"
                try:
                    permission = Permission.objects.get(
                        content_type=content_type,
                        codename=codename,
                    )
                except Permission.DoesNotExist:
                    messages.append(
                        f"Permission {codename} not found for {app_label}.{model_name}"
                    )
                    continue
                group.permissions.add(permission)

        messages.append(
            f"Configured group: {group_name} with {group.permissions.count()} permissions"
        )

    return messages


def get_group(name: str) -> Group | None:
    try:
        return Group.objects.get(name=name)
    except Group.DoesNotExist:
        return None


def add_user_to_group(user, group_name: str) -> None:
    """Add ``user`` to ``group_name``. Seeded groups are created if missing."""
    group = get_group(group_name)
    if group is None and group_name in SEEDED_GROUP_NAMES:
        group, _ = Group.objects.get_or_create(name=group_name)
    if group is not None:
        user.groups.add(group)


def assign_student_group(user) -> None:
    """Public signup users join Students (never forces staff)."""
    add_user_to_group(user, GROUP_STUDENTS)
