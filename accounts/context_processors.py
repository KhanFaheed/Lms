from django.conf import settings


def site_branding(request):
    """Expose site branding variables to all templates."""
    return {
        "site_name": getattr(settings, "SITE_NAME", "LMS"),
        "debug": settings.DEBUG,
    }
