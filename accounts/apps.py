from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
    verbose_name = _('User Accounts')

    def ready(self):
        import accounts.signals  # noqa
        from django.db.models.signals import post_migrate

        post_migrate.connect(ensure_default_site, sender=self)
        post_migrate.connect(ensure_role_groups_on_migrate, sender=self)


def ensure_default_site(sender, **kwargs):
    """Keep django.contrib.sites in sync with SITE_NAME / SITE_DOMAIN."""
    from django.conf import settings
    from django.contrib.sites.models import Site

    domain = getattr(settings, 'SITE_DOMAIN', None)
    name = getattr(settings, 'SITE_NAME', None)
    if not domain or not name:
        return

    Site.objects.update_or_create(
        id=settings.SITE_ID,
        defaults={'domain': domain, 'name': name},
    )


def ensure_role_groups_on_migrate(sender, **kwargs):
    """Idempotently seed default LMS Groups after accounts migrations."""
    from accounts.roles import ensure_default_role_groups

    ensure_default_role_groups(reset=False)
