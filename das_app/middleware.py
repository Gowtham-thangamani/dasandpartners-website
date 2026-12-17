"""Send every visitor to the one canonical address, https://www.dasandpartners.com.

The site answers on http and https, with and without www (Apache + Passenger serve all
four). This middleware 301-redirects

    http://dasandpartners.com/x?y   -> https://www.dasandpartners.com/x?y
    https://dasandpartners.com/x?y  -> https://www.dasandpartners.com/x?y
    http://www.dasandpartners.com/x -> https://www.dasandpartners.com/x

keeping path and query string. Non-GET/HEAD requests get a 308 so a form POST is not
turned into a GET.

Safety:
* Only the two production host names are touched (bare + www of SITE_URL). Requests for
  localhost, the server IP, testserver etc. pass straight through.
* /.well-known/ (AutoSSL / Let's Encrypt / DCV checks) is never redirected.
* No redirect loop behind a proxy: the request counts as HTTPS when Django says so
  (Passenger sets wsgi.url_scheme from Apache's HTTPS=on) OR a proxy reports it via
  X-Forwarded-Proto: https / X-Forwarded-SSL: on. The redirect target always passes
  both checks, so it is never redirected again.
* Switches (env vars, read in settings.py): CANONICAL_REDIRECT=off disables all of it;
  FORCE_HTTPS=off keeps the host redirect but stops the http -> https upgrade.
"""
from urllib.parse import urlsplit

from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class HttpResponsePermanentRedirect308(HttpResponsePermanentRedirect):
    status_code = 308


def request_is_https(request):
    if request.is_secure():
        return True
    meta = request.META
    proto = meta.get('HTTP_X_FORWARDED_PROTO', '').split(',')[0].strip().lower()
    if proto == 'https':
        return True
    if meta.get('HTTP_X_FORWARDED_SSL', '').lower() == 'on':
        return True
    return str(meta.get('HTTPS', '')).lower() in ('on', '1')


def _request_host(request):
    """Host header without port, lower-cased. Not request.get_host(): that raises for hosts
    outside ALLOWED_HOSTS, and those are left for CommonMiddleware to reject as usual."""
    host = request.META.get('HTTP_X_FORWARDED_HOST') if getattr(settings, 'USE_X_FORWARDED_HOST', False) else None
    host = (host or request.META.get('HTTP_HOST') or request.META.get('SERVER_NAME') or '')
    host = host.split(',')[0].strip().lower()
    if host.startswith('['):
        return host
    return host.rsplit(':', 1)[0] if ':' in host else host


class CanonicalHostMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        target = self.redirect_target(request)
        if target:
            if request.method in ('GET', 'HEAD'):
                return HttpResponsePermanentRedirect(target)
            return HttpResponsePermanentRedirect308(target)
        return self.get_response(request)

    @staticmethod
    def redirect_target(request):
        if not getattr(settings, 'CANONICAL_REDIRECT', True):
            return None
        site = urlsplit(getattr(settings, 'SITE_URL', '') or '')
        canonical_host = (site.hostname or '').lower()
        scheme = site.scheme or 'https'
        if not canonical_host:
            return None
        if request.path.startswith('/.well-known/'):
            return None

        bare = canonical_host[4:] if canonical_host.startswith('www.') else canonical_host
        host = _request_host(request)
        if host not in (bare, 'www.' + bare):
            return None

        wrong_host = host != canonical_host
        force_https = scheme == 'https' and getattr(settings, 'FORCE_HTTPS', True)
        wrong_scheme = force_https and not request_is_https(request)
        if not (wrong_host or wrong_scheme):
            return None

        netloc = site.netloc.lower() if site.port else canonical_host
        return f'{scheme}://{netloc}{request.get_full_path()}'
