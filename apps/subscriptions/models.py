import secrets

from django.db import models
from django.utils import timezone


def make_token():
    return secrets.token_urlsafe(32)


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    language = models.CharField(max_length=2, default="kn")
    is_active = models.BooleanField(default=False, help_text="True only after double opt-in confirmation.")
    confirm_token = models.CharField(max_length=64, default=make_token)
    unsubscribe_token = models.CharField(max_length=64, default=make_token, unique=True)
    consent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email

    def confirm(self):
        self.is_active = True
        self.consent_at = self.consent_at or timezone.now()
        self.confirm_token = ""
        self.save(update_fields=["is_active", "consent_at", "confirm_token", "updated_at"])


class TopicFollow(models.Model):
    """A subscriber following a topic (article slug or category slug)."""

    subscriber = models.ForeignKey(Subscriber, on_delete=models.CASCADE, related_name="topics")
    topic_slug = models.CharField(max_length=160, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["subscriber", "topic_slug"], name="uniq_follow")]

    def __str__(self):
        return f"{self.subscriber.email} → {self.topic_slug}"
