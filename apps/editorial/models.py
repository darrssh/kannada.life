from django.db import models


class TopicIdea(models.Model):
    """Content opportunity from GSC / internal search / official announcements (§7.4)."""

    class Source(models.TextChoices):
        GSC = "gsc", "Search Console query"
        INTERNAL = "internal", "Internal search"
        OFFICIAL = "official", "Official announcement"
        SEASONAL = "seasonal", "Seasonal calendar"
        MANUAL = "manual", "Manual"

    title = models.CharField(max_length=255)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.MANUAL)
    demand = models.PositiveSmallIntegerField(default=1, help_text="Relative demand 1-10")
    repeatable = models.BooleanField(default=True)
    score = models.FloatField(default=0)
    status = models.CharField(max_length=20, default="idea", choices=[("idea", "Idea"), ("research", "Research"), ("done", "Done"), ("dropped", "Dropped")])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.score = self.demand * (1.5 if self.repeatable else 1.0)
        super().save(*args, **kwargs)
