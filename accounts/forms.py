from allauth.account.forms import LoginForm, SignupForm
from allauth.socialaccount.forms import SignupForm as SocialSignupForm
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import User


class CustomLoginForm(LoginForm):
    """Custom login form using email instead of username."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_class = (
            "w-full px-4 py-3 rounded-xl border border-line bg-paper text-ink placeholder-ink-400 "
            "focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 transition-all duration-200 text-sm"
        )
        self.fields['login'].label = _('Email Address')
        self.fields['login'].widget.attrs.update({
            'type': 'email',
            'placeholder': _('name@example.com'),
            'autocomplete': 'email',
            'class': input_class,
        })
        self.fields['password'].widget.attrs.update({
            'placeholder': _('••••••••'),
            'autocomplete': 'current-password',
            'class': input_class,
        })
        self.fields['remember'].label = _('Remember Me')
        self.fields['remember'].widget.attrs.update({
            'class': 'h-4 w-4 rounded border-line text-brand-600 focus:ring-brand-500 focus:ring-offset-0 transition-colors cursor-pointer',
        })


class CustomSignupForm(SignupForm):
    """Custom signup form with additional fields (public signup is for students only)."""
    
    first_name = forms.CharField(
        max_length=150,
        label=_('First Name'),
        widget=forms.TextInput(attrs={
            'placeholder': _('John'),
            'autocomplete': 'given-name',
        }),
    )
    last_name = forms.CharField(
        max_length=150,
        label=_('Last Name'),
        widget=forms.TextInput(attrs={
            'placeholder': _('Doe'),
            'autocomplete': 'family-name',
        }),
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_class = (
            "w-full px-4 py-3 rounded-xl border border-line bg-paper text-ink placeholder-ink-400 "
            "focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 transition-all duration-200 text-sm"
        )
        self.fields['first_name'].widget.attrs.update({
            'class': input_class,
        })
        self.fields['last_name'].widget.attrs.update({
            'class': input_class,
        })
        self.fields['email'].label = _('Email Address')
        self.fields['email'].widget.attrs.update({
            'type': 'email',
            'placeholder': _('name@example.com'),
            'autocomplete': 'email',
            'class': input_class,
        })
        self.fields['password1'].label = _('Password')
        self.fields['password1'].widget.attrs.update({
            'placeholder': _('••••••••'),
            'autocomplete': 'new-password',
            'class': input_class,
        })
        self.fields['password2'].label = _('Confirm Password')
        self.fields['password2'].widget.attrs.update({
            'placeholder': _('••••••••'),
            'autocomplete': 'new-password',
            'class': input_class,
        })
        self.field_order = ['first_name', 'last_name', 'email', 'password1', 'password2']
    
    def save(self, request):
        user = super().save(request)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.is_staff = False
        user.save()
        from accounts.roles import assign_student_group

        assign_student_group(user)
        return user


class CustomSocialSignupForm(SocialSignupForm):
    """Custom social signup form for additional info after OAuth."""
    
    first_name = forms.CharField(
        max_length=150,
        label=_('First Name'),
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': _('First Name'),
            'autocomplete': 'given-name',
        }),
    )
    last_name = forms.CharField(
        max_length=150,
        label=_('Last Name'),
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': _('Last Name'),
            'autocomplete': 'family-name',
        }),
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_class = (
            "w-full px-4 py-3 rounded-xl border border-line bg-paper text-ink placeholder-ink-400 "
            "focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 "
            "transition-all duration-200 text-sm"
        )
        for name in ('first_name', 'last_name', 'email'):
            if name in self.fields:
                self.fields[name].widget.attrs.update({'class': input_class})
        self.field_order = ['first_name', 'last_name', 'email']

    def save(self, request):
        user = super().save(request)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.is_staff = False
        user.save()
        from accounts.roles import assign_student_group

        assign_student_group(user)
        return user


class UserProfileForm(forms.ModelForm):
    """Form for updating user profile."""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'bio', 'avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': _('First Name'),
                'autocomplete': 'given-name',
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': _('Last Name'),
                'autocomplete': 'family-name',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': _('Email Address'),
                'autocomplete': 'email',
            }),
            'phone_number': forms.TextInput(attrs={
                'placeholder': _('Phone Number'),
                'autocomplete': 'tel',
            }),
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': _('Tell us about yourself...'),
            }),
            'avatar': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
            }),
        }
        labels = {
            'first_name': _('First Name'),
            'last_name': _('Last Name'),
            'email': _('Email Address'),
            'phone_number': _('Phone Number'),
            'bio': _('Bio'),
            'avatar': _('Profile Picture'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_class = (
            "w-full px-4 py-3 rounded-xl border border-line bg-paper text-ink placeholder-ink-400 "
            "focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 "
            "transition-all duration-200 text-sm"
        )
        for name, field in self.fields.items():
            if name == 'avatar':
                field.widget.attrs['class'] = (
                    "block w-full text-sm text-ink-600 file:mr-4 file:py-2 file:px-4 "
                    "file:rounded-xl file:border-0 file:text-sm file:font-semibold "
                    "file:bg-brand-50 file:text-brand-700 hover:file:bg-brand-100 "
                    "cursor-pointer"
                )
            elif name == 'bio':
                field.widget.attrs['class'] = input_class
            else:
                field.widget.attrs['class'] = input_class

        if self.instance and self.instance.pk and self.instance.socialaccount_set.exists():
            self.fields['email'].widget.attrs['readonly'] = True
            self.fields['email'].help_text = _('Email cannot be changed for social accounts.')

    def clean_email(self):
        email = self.cleaned_data['email']
        if self.instance and self.instance.pk and self.instance.socialaccount_set.exists():
            # readonly widget is not a security boundary — reject POST changes
            if email.casefold() != (self.instance.email or '').casefold():
                raise forms.ValidationError(
                    _('Email cannot be changed for social accounts.')
                )
            return self.instance.email
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise forms.ValidationError(_('This email address is already in use.'))
        return email
