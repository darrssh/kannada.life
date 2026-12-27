from django.conf import settings

from .i18n import LANGS, LANG_NAMES, ui
from .models import Category


def site_context(request):
    lang = getattr(request, "lang", "kn") or "kn"
    parts = [p for p in request.path.split("/") if p]
    rest = parts[1:] if parts and parts[0] in LANGS else parts
    path_without_lang = "/" + "/".join(rest) + ("/" if rest else "")
    return {
        "ui": ui(lang),
        "lang": lang,
        "langs": LANGS,
        "lang_names": LANG_NAMES,
        "nav_categories": list(Category.objects.all()[:10]),
        "adsense_publisher_id": settings.ADSENSE_PUBLISHER_ID,
        "adsense_slot_id": getattr(settings, "ADSENSE_SLOT_ID", ""),
        "public_backend_url": getattr(settings, "PUBLIC_BACKEND_URL", ""),
        "ga_measurement_id": settings.GA_MEASUREMENT_ID,
        "gsc_verification": settings.GSC_VERIFICATION,
        "site_url": settings.SITE_URL,
        "contact_email": settings.CONTACT_EMAIL,
        "path_without_lang": path_without_lang,
    }
