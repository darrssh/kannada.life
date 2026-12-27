import hashlib

from django.conf import settings
from django.utils import timezone

from .i18n import LANGS


class CorsMiddleware:
    """Minimal CORS for the static GitHub Pages frontend -> this backend.
    Only origins in settings.CORS_ALLOWED_ORIGINS are allowed (no wildcard)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        origin = request.META.get("HTTP_ORIGIN", "")
        allowed = origin in getattr(settings, "CORS_ALLOWED_ORIGINS", [])
        if request.method == "OPTIONS" and allowed:
            from django.http import HttpResponse

            resp = HttpResponse(status=204)
        else:
            resp = self.get_response(request)
        if allowed:
            resp["Access-Control-Allow-Origin"] = origin
            resp["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            resp["Access-Control-Allow-Headers"] = "Content-Type, X-CSRFToken"
            resp["Access-Control-Allow-Credentials"] = "true"
            resp["Vary"] = "Origin"
        return resp


class LanguagePrefixMiddleware:
    """Sets request.lang from the /<lang>/ URL prefix (default kn) and records
    first-party PageViews for public GET page responses."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        parts = [p for p in request.path.split("/") if p]
        request.lang = parts[0] if parts and parts[0] in LANGS else "kn"
        response = self.get_response(request)
        self._record_pageview(request, response)
        return response

    def _record_pageview(self, request, response):
        try:
            if request.method != "GET" or response.status_code != 200:
                return
            path = request.path
            if not any(path.startswith(f"/{l}/") for l in LANGS):
                return
            if any(x in path for x in ("/rss/", "/subscribe/", "/search/")):
                return
            from .models import PageView

            day = timezone.localdate().isoformat()
            raw = f"{request.META.get('REMOTE_ADDR','')}|{request.META.get('HTTP_USER_AGENT','')}|{day}|{settings.SECRET_KEY}"
            slug = ""
            segs = [p for p in path.split("/") if p]
            if len(segs) >= 2 and segs[1] not in {"jobs", "news", "help", "about", "contact"}:
                slug = segs[1]
            PageView.objects.create(
                language=request.lang,
                path=path[:300],
                article_slug=slug,
                referrer=request.META.get("HTTP_REFERER", "")[:300],
                visitor_hash=hashlib.sha256(raw.encode()).hexdigest()[:64],
            )
        except Exception:
            pass  # analytics must never break a page response
