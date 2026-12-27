from django.db import models

from apps.articles.models import ArticleTranslation, Lang


class AIJob(models.Model):
    class Kind(models.TextChoices):
        DRAFT = "draft", "Article draft"
        TRANSLATION = "translation", "Translation"
        SEO = "seo", "SEO/meta suggestions"

    translation = models.OneToOneField(
        ArticleTranslation, on_delete=models.CASCADE, related_name="ai_job", null=True, blank=True
    )
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.DRAFT)
    language = models.CharField(max_length=2, choices=Lang.choices, default="kn")
    provider = models.CharField(max_length=80, blank=True)
    model = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=20, default="pending")
    prompt_refs = models.JSONField(default=list, blank=True, help_text="Source URLs the draft was grounded in.")
    output = models.JSONField(default=dict, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.kind} [{self.language}] {self.status}"
