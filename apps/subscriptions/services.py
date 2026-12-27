"""Subscription service: double opt-in only. No mail is sent to unconfirmed addresses."""

from django.core.mail import send_mail
from django.conf import settings

from .models import Subscriber, TopicFollow, make_token


def subscribe(email, language="kn", topic_slug=""):
    email = (email or "").strip().lower()
    if not email:
        return {"ok": False}
    sub, created = Subscriber.objects.get_or_create(email=email, defaults={"language": language or "kn"})
    if sub.is_active:
        if topic_slug:
            TopicFollow.objects.get_or_create(subscriber=sub, topic_slug=topic_slug)
        return {"ok": True, "already": True, "token": ""}
    if not sub.confirm_token:
        sub.confirm_token = make_token()
        sub.save(update_fields=["confirm_token", "updated_at"])
    if topic_slug:
        TopicFollow.objects.get_or_create(subscriber=sub, topic_slug=topic_slug)
    confirm_path = f"/{sub.language}/subscribe/confirm/{sub.confirm_token}/"
    try:
        send_mail(
            "Confirm your kannada.life subscription",
            f"Confirm subscriptions and alerts: {settings.SITE_URL}{confirm_path}\n"
            f"Unsubscribe anytime: {settings.SITE_URL}/{sub.language}/subscribe/unsubscribe/{sub.unsubscribe_token}/\n",
            settings.DEFAULT_FROM_EMAIL,
            [sub.email],
            fail_silently=True,
        )
    except Exception:
        pass
    return {"ok": True, "token": confirm_path}
