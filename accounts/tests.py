from django.test import TestCase, Client, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from django.core.management import call_command

from accounts.forms import CustomSignupForm, UserProfileForm
from accounts.adapters import CustomAccountAdapter, CustomSocialAccountAdapter
from accounts.mixins import InstructorRequiredMixin, AdminRoleRequiredMixin
from accounts.decorators import student_required, instructor_required
from accounts.roles import (
    GROUP_ADMINS,
    GROUP_EMPLOYEES,
    GROUP_INSTRUCTORS,
    GROUP_STUDENTS,
    SEEDED_GROUP_NAMES,
    add_user_to_group,
    ensure_default_role_groups,
)

User = get_user_model()


class UserModelTest(TestCase):
    def setUp(self):
        ensure_default_role_groups()

    def test_create_user_success(self):
        user = User.objects.create_user(
            email="student@example.com",
            password="securepassword123",
            first_name="John",
            last_name="Doe",
        )
        self.assertEqual(user.email, "student@example.com")
        self.assertTrue(user.check_password("securepassword123"))
        self.assertFalse(user.is_staff)
        self.assertTrue(user.is_student)
        self.assertFalse(user.is_superuser)

    def test_create_user_email_normalized(self):
        user = User.objects.create_user(
            email="TEST@EXAMPLE.COM",
            password="securepassword123",
        )
        self.assertEqual(user.email, "TEST@example.com")

    def test_create_user_no_email_raises(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="securepassword123")

    def test_create_superuser_success(self):
        admin_user = User.objects.create_superuser(
            email="admin@example.com",
            password="adminpassword123",
        )
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)
        self.assertTrue(admin_user.is_admin_role)
        self.assertTrue(admin_user.in_group(GROUP_ADMINS))

    def test_create_superuser_invalid_staff_or_superuser(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                email="admin2@example.com",
                password="adminpassword123",
                is_staff=False,
            )
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                email="admin3@example.com",
                password="adminpassword123",
                is_superuser=False,
            )

    def test_group_properties(self):
        student = User.objects.create_user(email="s@example.com")
        instructor = User.objects.create_user(email="i@example.com", is_staff=True)
        add_user_to_group(instructor, GROUP_INSTRUCTORS)
        admin = User.objects.create_user(email="a@example.com", is_staff=True)
        add_user_to_group(admin, GROUP_ADMINS)

        self.assertTrue(student.is_student)
        self.assertFalse(student.is_instructor)
        self.assertFalse(student.is_admin_role)

        self.assertTrue(instructor.is_instructor)
        self.assertFalse(instructor.is_admin_role)

        self.assertTrue(admin.is_admin_role)
        self.assertFalse(admin.is_instructor)

    def test_name_and_str_methods(self):
        user = User.objects.create_user(
            email="john@example.com",
            first_name="John",
            last_name="Doe",
        )
        self.assertEqual(user.get_full_name(), "John Doe")
        self.assertEqual(user.get_short_name(), "John")
        self.assertEqual(str(user), "John Doe")

        user_no_name = User.objects.create_user(email="noname@example.com")
        self.assertEqual(str(user_no_name), "noname@example.com")


class UserSignalsTest(TestCase):
    def setUp(self):
        ensure_default_role_groups()

    def test_new_user_gets_students_group(self):
        student = User.objects.create_user(email="student@example.com")
        self.assertFalse(student.is_staff)
        self.assertTrue(student.groups.filter(name=GROUP_STUDENTS).exists())

    def test_staff_create_skips_auto_students(self):
        staff = User.objects.create_user(
            email="staff@example.com",
            is_staff=True,
        )
        self.assertFalse(staff.groups.filter(name=GROUP_STUDENTS).exists())

    def test_multi_group_staff_preserved(self):
        custom, _ = Group.objects.get_or_create(name="Support Desk")
        user = User.objects.create_user(
            email="multi@example.com",
            is_staff=True,
        )
        add_user_to_group(user, GROUP_INSTRUCTORS)
        user.groups.add(custom, Group.objects.get(name=GROUP_EMPLOYEES))
        user.save()
        user.refresh_from_db()
        names = set(user.groups.values_list("name", flat=True))
        self.assertIn(GROUP_INSTRUCTORS, names)
        self.assertIn(GROUP_EMPLOYEES, names)
        self.assertIn("Support Desk", names)
        self.assertTrue(user.is_staff)


class AccountViewsTest(TestCase):
    def setUp(self):
        ensure_default_role_groups()
        self.client = Client()
        self.student = User.objects.create_user(
            email="student@example.com",
            password="password123",
        )
        self.instructor = User.objects.create_user(
            email="instructor@example.com",
            password="password123",
            is_staff=True,
        )
        add_user_to_group(self.instructor, GROUP_INSTRUCTORS)
        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="password123",
        )

    def test_dashboard_redirect_view(self):
        url = reverse("accounts:dashboard_redirect")

        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

        self.client.login(email="student@example.com", password="password123")
        response = self.client.get(url)
        try:
            expected = reverse("student:dashboard")
        except Exception:
            expected = reverse("accounts:profile")
        self.assertRedirects(response, expected)

        self.client.login(email="instructor@example.com", password="password123")
        response = self.client.get(url)
        try:
            expected = reverse("instructor:dashboard")
        except Exception:
            expected = reverse("accounts:profile")
        self.assertRedirects(response, expected)

        self.client.login(email="admin@example.com", password="password123")
        response = self.client.get(url)
        self.assertRedirects(response, reverse("admin:index"))

    def test_profile_view_requires_login(self):
        url = reverse("accounts:profile")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

    def test_profile_view_authenticated(self):
        self.client.login(email="student@example.com", password="password123")
        url = reverse("accounts:profile")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "account/profile.html")

    def test_profile_update_view(self):
        self.client.login(email="student@example.com", password="password123")
        url = reverse("accounts:profile_edit")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        post_data = {
            "first_name": "UpdatedJohn",
            "last_name": "UpdatedDoe",
            "email": "student@example.com",
            "phone_number": "1234567890",
            "bio": "New bio text",
        }
        response = self.client.post(url, post_data)
        self.assertRedirects(response, reverse("accounts:profile"))
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "UpdatedJohn")


class AccountFormsTest(TestCase):
    def setUp(self):
        ensure_default_role_groups()
        self.client = Client()

    def test_user_profile_form_valid(self):
        user = User.objects.create_user(email="user@example.com", password="password123")
        form = UserProfileForm(
            data={
                "first_name": "Alice",
                "last_name": "Smith",
                "email": "user@example.com",
                "phone_number": "9876543210",
                "bio": "Hello world",
            },
            instance=user,
        )
        self.assertTrue(form.is_valid())

    def test_user_profile_form_duplicate_email(self):
        User.objects.create_user(email="existing@example.com", password="password123")
        user = User.objects.create_user(email="user@example.com", password="password123")
        form = UserProfileForm(
            data={"first_name": "Alice", "last_name": "Smith", "email": "existing@example.com"},
            instance=user,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_custom_signup_form_assigns_students_group(self):
        form_data = {
            "first_name": "Bob",
            "last_name": "Builder",
            "email": "bob@example.com",
            "password1": "ComplexPassword123!",
            "password2": "ComplexPassword123!",
        }
        form = CustomSignupForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        request = RequestFactory().post("/accounts/signup/", form_data)
        request.session = self.client.session
        user = form.save(request=request)
        self.assertTrue(user.is_student)
        self.assertFalse(user.is_staff)


class AccountAdaptersTest(TestCase):
    def test_custom_account_adapter(self):
        adapter = CustomAccountAdapter()
        self.assertTrue(adapter.is_open_for_signup(None))
        self.assertEqual(adapter.get_login_redirect_url(None), "/accounts/dashboard/")
        self.assertEqual(adapter.get_logout_redirect_url(None), "/")

    def test_custom_social_account_adapter(self):
        adapter = CustomSocialAccountAdapter()
        self.assertTrue(adapter.is_open_for_signup(None, None))
        self.assertEqual(
            adapter.get_connect_redirect_url(None, None),
            "/accounts/profile/",
        )


class SetupRolesCommandTest(TestCase):
    def test_setup_roles_execution(self):
        call_command("setup_roles")
        for name in SEEDED_GROUP_NAMES:
            self.assertTrue(Group.objects.filter(name=name).exists())

    def test_ensure_default_role_groups_idempotent(self):
        ensure_default_role_groups()
        ensure_default_role_groups()
        self.assertEqual(
            Group.objects.filter(name__in=SEEDED_GROUP_NAMES).count(),
            4,
        )


class RoleAccessHelpersTest(TestCase):
    def test_mixin_allowed_groups(self):
        self.assertEqual(
            InstructorRequiredMixin.allowed_groups,
            (GROUP_INSTRUCTORS, GROUP_ADMINS),
        )
        self.assertEqual(AdminRoleRequiredMixin.allowed_groups, (GROUP_ADMINS,))

    def test_decorators_are_callable(self):
        @student_required
        def student_view(request):
            return "ok"

        @instructor_required
        def instructor_view(request):
            return "ok"

        self.assertTrue(callable(student_view))
        self.assertTrue(callable(instructor_view))


class EdgeCaseAccountsTest(TestCase):
    def setUp(self):
        ensure_default_role_groups()
        self.client = Client()

    def test_assign_student_group_recreates_missing_group(self):
        Group.objects.filter(name=GROUP_STUDENTS).delete()
        user = User.objects.create_user(email="recreate@example.com", password="password123")
        self.assertTrue(Group.objects.filter(name=GROUP_STUDENTS).exists())
        self.assertTrue(user.groups.filter(name=GROUP_STUDENTS).exists())

    def test_dashboard_admins_group_without_staff_skips_admin(self):
        user = User.objects.create_user(
            email="admins-nostaff@example.com",
            password="password123",
            is_staff=False,
        )
        add_user_to_group(user, GROUP_ADMINS)
        self.client.login(email="admins-nostaff@example.com", password="password123")
        response = self.client.get(reverse("accounts:dashboard_redirect"))
        self.assertNotEqual(response.url, reverse("admin:index"))

    def test_dashboard_employee_staff_goes_to_admin(self):
        user = User.objects.create_user(
            email="employee@example.com",
            password="password123",
            is_staff=True,
        )
        add_user_to_group(user, GROUP_EMPLOYEES)
        self.client.login(email="employee@example.com", password="password123")
        response = self.client.get(reverse("accounts:dashboard_redirect"))
        self.assertRedirects(response, reverse("admin:index"))

    def test_profile_form_blocks_social_email_change(self):
        user = User.objects.create_user(
            email="social@example.com",
            password="password123",
        )
        # Mimic linked Google account without hitting OAuth
        from allauth.socialaccount.models import SocialAccount

        SocialAccount.objects.create(
            user=user,
            provider="google",
            uid="google-uid-1",
            extra_data={"email": "social@example.com"},
        )
        form = UserProfileForm(
            data={
                "first_name": "Soc",
                "last_name": "User",
                "email": "hijacked@example.com",
                "phone_number": "",
                "bio": "",
            },
            instance=user,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)