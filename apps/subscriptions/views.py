import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Subscriber
from .services import subscribe as subscribe_service


@csrf_exempt
@require_POST
def api_subscribe(request):
    """JSON subscribe endpoint for the static GitHub Pages frontend.
    POST /api/subscribe/  {"email": "...", "language": "kn", "topic_slug": "..."}
    CSRF-exempt by design (cross-origin static form) but strictly validated:
    email format enforced by the service, double opt-in still applies."""
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"errors": {"body": "invalid json"}}, status=400)
    email = (data.get("email") or "").strip()
    if "@" not in email or "." not in email.split("@")[-1]:
        return JsonResponse({"errors": {"email": "invalid email"}}, status=400)
    result = subscribe_service(
        email=email,
        language=(data.get("language") or "kn")[:2],
        topic_slug=(data.get("topic_slug") or "")[:160],
    )
    return JsonResponse({"ok": result.get("ok", False), "already_subscribed": bool(result.get("already"))})


def confirm(request, lang, token):
    sub = get_object_or_404(Subscriber, confirm_token=token)
    sub.confirm()
    return redirect("subscribe-done", lang=lang)


def unsubscribe(request, lang, token):
    sub = get_object_or_404(Subscriber, unsubscribe_token=token)
    sub.is_active = False
    sub.save(update_fields=["is_active", "updated_at"])
    return redirect("subscribe-done", lang=lang)


def done(request, lang):
    return JsonResponse({"detail": "ok"})
