from django.conf import settings


def site_branding(request):
    """Site name/logo text for every template (edit the values in settings.py)."""
    return {
        'site_name': getattr(settings, 'SITE_NAME', 'SoulCare Counselling'),
        'site_short_name': getattr(settings, 'SITE_SHORT_NAME', 'SC'),
        'site_tagline': getattr(settings, 'SITE_TAGLINE', 'Soul Care Counsellors'),
    }
