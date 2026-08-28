from django.urls import path, include, re_path
from allauth.account.views import (
    LoginView,
    LogoutView,
    SignupView,
    EmailVerificationSentView as AllauthEmailVerificationSentView,
    PasswordChangeView,
    PasswordSetView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetFromKeyDoneView,
)

from .views import (
    DashboardRedirectView,
    ProfileView,
    ProfileUpdateView,
    SocialSignupView,
    CustomEmailVerificationSentView,
    EmailVerifiedView,
    ConfirmEmailView,
    PasswordResetFromKeyView,
)

app_name = 'accounts'

urlpatterns = [
    path('dashboard/', DashboardRedirectView.as_view(), name='dashboard_redirect'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/edit/', ProfileUpdateView.as_view(), name='profile_edit'),
    path('social/signup/', SocialSignupView.as_view(), name='social_signup'),
    path('email/verification-sent/', CustomEmailVerificationSentView.as_view(), name='email_verification_sent'),
    path('email/verified/', EmailVerifiedView.as_view(), name='email_verified'),

    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('email/', AllauthEmailVerificationSentView.as_view(), name='email'),
    path('confirm-email/<str:key>/', ConfirmEmailView.as_view(), name='confirm_email'),

    path('password/change/', PasswordChangeView.as_view(), name='password_change'),
    path('password/set/', PasswordSetView.as_view(), name='password_set'),
    path('password/reset/', PasswordResetView.as_view(), name='password_reset'),
    path('password/reset/done/', PasswordResetDoneView.as_view(), name='password_reset_done'),
    path(
        'password/reset/key/done/',
        PasswordResetFromKeyDoneView.as_view(),
        name='password_reset_from_key_done',
    ),
    re_path(
        r'^password/reset/key/(?P<uidb36>[0-9A-Za-z]+)-(?P<key>.+)/$',
        PasswordResetFromKeyView.as_view(),
        name='password_reset_from_key',
    ),

    path('social/', include('allauth.socialaccount.urls')),
]
