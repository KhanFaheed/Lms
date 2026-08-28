from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomUserManager(BaseUserManager):
    """Custom manager where email is the unique identifier for authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_("The Email field must be set"))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(_("Superuser must have is_staff=True."))
        if extra_fields.get("is_superuser") is not True:
            raise ValueError(_("Superuser must have is_superuser=True."))

        user = self.create_user(email, password, **extra_fields)
        from accounts.roles import GROUP_ADMINS, add_user_to_group

        add_user_to_group(user, GROUP_ADMINS)
        return user


class User(AbstractUser):
    """Email-based user. Roles are Django Groups (see accounts.roles)."""

    username = None

    email = models.EmailField(_("email address"), unique=True)
    phone_number = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.get_full_name() or self.email

    def in_group(self, name: str) -> bool:
        if not self.pk:
            return False
        return self.groups.filter(name=name).exists()

    @property
    def is_instructor(self):
        from accounts.roles import GROUP_INSTRUCTORS

        return self.in_group(GROUP_INSTRUCTORS)

    @property
    def is_student(self):
        from accounts.roles import GROUP_STUDENTS

        return self.in_group(GROUP_STUDENTS)

    @property
    def is_admin_role(self):
        from accounts.roles import GROUP_ADMINS

        return self.is_superuser or self.in_group(GROUP_ADMINS)

    @property
    def is_employee(self):
        from accounts.roles import GROUP_EMPLOYEES

        return self.in_group(GROUP_EMPLOYEES)

    def get_full_name(self):
        full_name = "%s %s" % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        return self.first_name
