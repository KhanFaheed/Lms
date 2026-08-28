from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.contrib.auth import get_user_model
from django.shortcuts import resolve_url
from django.utils.translation import gettext_lazy as _

from accounts.roles import assign_student_group

User = get_user_model()


class CustomAccountAdapter(DefaultAccountAdapter):
    """Custom account adapter for email-based authentication."""

    def is_open_for_signup(self, request):
        return True

    def get_login_redirect_url(self, request):
        return resolve_url('accounts:dashboard_redirect')

    def get_signup_redirect_url(self, request):
        return resolve_url('accounts:dashboard_redirect')

    def get_email_verification_redirect_url(self, email_address):
        return resolve_url('accounts:email_verified')

    def get_logout_redirect_url(self, request):
        try:
            return resolve_url('home')
        except Exception:
            return '/'

    def save_user(self, request, user, form, commit=True):
        user = super().save_user(request, user, form, commit=False)
        user.first_name = form.cleaned_data.get('first_name', '')
        user.last_name = form.cleaned_data.get('last_name', '')
        user.is_staff = False
        if commit:
            user.save()
            assign_student_group(user)
        return user

    def send_mail(self, template_prefix, email, context):
        context['site_name'] = getattr(settings, 'SITE_NAME', 'LMS')
        return super().send_mail(template_prefix, email, context)


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """Custom social account adapter for Google OAuth."""

    def is_open_for_signup(self, request, sociallogin):
        return True

    def get_connect_redirect_url(self, request, socialaccount):
        return resolve_url('accounts:profile')

    def pre_social_login(self, request, sociallogin):
        """Connect an existing account when the Google email already exists."""
        if sociallogin.is_existing:
            return

        email = sociallogin.account.extra_data.get('email')
        if not email:
            return

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return
        except User.MultipleObjectsReturned:
            user = User.objects.filter(email__iexact=email).order_by('pk').first()

        sociallogin.connect(request, user)

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)

        if not user.first_name and data.get('first_name'):
            user.first_name = data.get('first_name', '')
        if not user.last_name and data.get('last_name'):
            user.last_name = data.get('last_name', '')

        return user

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)
        if not user.is_staff and not user.is_superuser:
            assign_student_group(user)
        return user

    def authentication_error(self, request, provider_id, error, exception, extra_context):
        import logging

        logger = logging.getLogger(__name__)
        logger.error('Social auth error for %s: %s - %s', provider_id, error, exception)

        from django.contrib import messages

        messages.error(request, _('Authentication failed. Please try again.'))
        return super().authentication_error(
            request, provider_id, error, exception, extra_context
        )
