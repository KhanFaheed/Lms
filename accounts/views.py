from allauth.account.views import ConfirmEmailView as AllauthConfirmEmailView
from allauth.account.views import (
    PasswordResetFromKeyView as AllauthPasswordResetFromKeyView,
)
from allauth.socialaccount.helpers import complete_social_login
from allauth.socialaccount.models import SocialLogin
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView, UpdateView, RedirectView

from .forms import UserProfileForm, CustomSocialSignupForm

User = get_user_model()


def sanitize_auth_key(key: str) -> str:
    """Strip quoted-printable soft-wrap and paste artifacts from auth keys."""
    return (
        (key or "")
        .replace("=", "")
        .replace(" ", "")
        .replace("\n", "")
        .replace("\r", "")
        .replace("%3D", "")
        .replace("%3d", "")
        .replace("%20", "")
    )


class ConfirmEmailView(AllauthConfirmEmailView):
    """Confirm email; sanitize console/QP copy artifacts from confirmation keys."""

    def dispatch(self, request, *args, **kwargs):
        raw = kwargs.get("key", "")
        cleaned = sanitize_auth_key(raw)
        if cleaned != raw:
            kwargs = {**kwargs, "key": cleaned}
        self.kwargs = kwargs
        return super().dispatch(request, *args, **kwargs)

    def get_object(self, queryset=None):
        key = sanitize_auth_key(self.kwargs["key"])
        self.kwargs["key"] = key
        from allauth.account.models import get_emailconfirmation_model

        emailconfirmation = get_emailconfirmation_model().from_key(key)
        if not emailconfirmation:
            raise Http404()
        return emailconfirmation


class PasswordResetFromKeyView(AllauthPasswordResetFromKeyView):
    """Password reset from email link; sanitize QP soft-wrap artifacts in the key."""

    def dispatch(self, request, uidb36, key, **kwargs):
        key = sanitize_auth_key(key)
        self.kwargs = {**kwargs, "uidb36": uidb36, "key": key}
        return super().dispatch(request, uidb36, key, **kwargs)


class DashboardRedirectView(LoginRequiredMixin, RedirectView):
    """Redirect based on Group membership (roles)."""

    permanent = False

    def get_redirect_url(self, *args, **kwargs):
        user = self.request.user
        # Django admin requires is_staff; group alone is not enough.
        if user.is_superuser or (user.is_staff and user.is_admin_role):
            return reverse('admin:index')
        if user.is_instructor:
            try:
                return reverse('instructor:dashboard')
            except Exception:
                return reverse('accounts:profile')
        if user.is_staff and user.is_employee:
            return reverse('admin:index')
        if user.is_student or not user.is_staff:
            try:
                return reverse('student:dashboard')
            except Exception:
                return reverse('accounts:profile')
        return reverse('accounts:profile')


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'account/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = 'account/profile_edit.html'
    success_url = reverse_lazy('accounts:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, _('Profile updated successfully.'))
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, _('Please correct the errors below.'))
        return super().form_invalid(form)


class SocialSignupView(TemplateView):
    template_name = 'account/social_signup.html'

    def dispatch(self, request, *args, **kwargs):
        sociallogin = self._get_sociallogin(request)
        if sociallogin is None:
            messages.error(request, _('Social signup session expired. Please try again.'))
            return redirect('account_login')
        return super().dispatch(request, *args, **kwargs)

    def _get_sociallogin(self, request):
        data = request.session.get('socialaccount_sociallogin')
        if not data:
            return None
        try:
            return SocialLogin.deserialize(data)
        except Exception:
            return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = kwargs.get('form') or CustomSocialSignupForm(
            sociallogin=self._get_sociallogin(self.request)
        )
        return context

    def post(self, request, *args, **kwargs):
        sociallogin = self._get_sociallogin(request)
        form = CustomSocialSignupForm(request.POST, sociallogin=sociallogin)
        if form.is_valid():
            user = form.save(request)
            sociallogin.user = user
            return complete_social_login(request, sociallogin)
        return self.render_to_response(self.get_context_data(form=form))


class CustomEmailVerificationSentView(TemplateView):
    template_name = 'account/email_verification_sent.html'


class EmailVerifiedView(TemplateView):
    template_name = 'account/email_verified.html'
