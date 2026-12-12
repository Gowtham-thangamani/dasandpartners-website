import re

from django.conf import settings

_GA4_RE = re.compile(r'^G-[A-Z0-9]{4,20}$')


def analytics(request):
    """Expose the GA4 measurement ID to templates, only when it is a well-formed G- ID."""
    ga4 = str(getattr(settings, 'GA4_ID', '') or '').strip().upper()
    return {'GA4_ID': ga4 if _GA4_RE.match(ga4) else ''}
