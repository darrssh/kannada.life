from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Lang(models.TextChoices):
    KN = "kn", "Kannada"
    EN = "en", "English"
    HI = "hi", "Hindi"


class Status(models.TextChoices):
    IDEA = "idea", "Idea"
    RESEARCH = "research", "Research"
    DRAFT = "draft", "Draft"
    TRANSLATION = "translation", "Translation"
    REVIEW = "review", "Review"
    REVISION = "revision", "Revision requested"
    APPROVED = "approved", "Approved"
    SCHEDULED = "scheduled", "Scheduled"
    PUBLISHED = "published", "Published"
    UPDATE_REQUIRED = "update_required", "Update required"
    EXPIRED = "expired", "Expired"


class Category(models.Model):
    slug = models.SlugField(unique=True, max_length=80)
    icon = models.CharField(max_length=8, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    # names per language (categories are small; denormalised names keep templates simple)
    name_kn = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120)
    name_hi = models.CharField(max_length=120)

    class Meta:
        ordering = ["order", "slug"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name_en

    def name(self, lang):
        return getattr(self, f"name_{lang}", self.name_en)

    def get_absolute_url(self, lang="kn"):
        return reverse("slug", kwargs={"lang": lang, "slug": self.slug})


class Author(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="author_profile")
    name = models.CharField(max_length=120)
    bio = models.TextField(blank=True)
    credentials = models.CharField(max_length=255, blank=True, help_text="Real credentials only — never fabricated.")

    def __str__(self):
        return self.name


class Article(models.Model):
    """Shared identity across languages. Each language is an ArticleTranslation."""

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="articles")
    author = models.ForeignKey(Author, on_delete=models.SET_NULL, null=True, blank=True, related_name="articles")
    topic = models.CharField(max_length=255, help_text="Working topic / search intent, e.g. 'Gruha Lakshmi status check'")
    is_job = models.BooleanField(default=False, help_text="Jobs carry structured dates (JobDetails) and auto-expire.")
    tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated internal tags.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.topic

    def translation(self, lang):
        return self.translations.filter(language=lang).first()

    def published_translations(self):
        return self.translations.filter(status=Status.PUBLISHED)


class ArticleTranslation(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="translations")
    language = models.CharField(max_length=2, choices=Lang.choices)
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=120)
    summary = models.TextField(blank=True, help_text="Direct answer shown above the fold (who / where / last date).")
    meta_title = models.CharField(max_length=180, blank=True)
    meta_description = models.CharField(max_length=320, blank=True)
    body = models.TextField(blank=True, help_text="HTML body. Sanitised on save in the Studio (no raw script).")
    # Structured guide sections (rendered as checklists/tables/FAQ)
    steps = models.JSONField(default=list, blank=True, help_text='[{"heading": "...", "text": "..."}]')
    documents = models.JSONField(default=list, blank=True, help_text='["Document 1", ...]')
    eligibility = models.JSONField(default=list, blank=True, help_text='[{"label": "...", "value": "..."}]')
    faqs = models.JSONField(default=list, blank=True, help_text='[{"q": "...", "a": "..."}]')
    official_url = models.URLField(blank=True, help_text="Official portal / apply / status-check link (primary CTA).")
    official_label = models.CharField(max_length=120, blank=True)
    # Structured job fields (used when Article.is_job)
    job_department = models.CharField(max_length=255, blank=True)
    job_posts = models.CharField(max_length=120, blank=True)
    job_qualification = models.CharField(max_length=255, blank=True)
    job_apply_start = models.DateField(null=True, blank=True)
    job_last_date = models.DateField(null=True, blank=True)
    job_exam_date = models.DateField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)
    publish_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    next_review_at = models.DateField(null=True, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_translations")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["language", "slug"], name="uniq_slug_per_language"),
        ]
        ordering = ["-published_at", "-updated_at"]

    def __str__(self):
        return f"[{self.language}] {self.title}"

    def get_absolute_url(self, lang=None):
        return reverse("slug", kwargs={"lang": lang or self.language, "slug": self.slug})

    @property
    def is_live(self):
        if self.status != Status.PUBLISHED:
            return False
        if self.publish_at and self.publish_at > timezone.now():
            return False
        if self.article.is_job and self.job_last_date and self.job_last_date < timezone.now().date():
            return False
        return True

    def alternates(self):
        """Published translations of the same article (for hreflang / switcher)."""
        return list(self.article.published_translations().exclude(pk=self.pk))

    def related(self, limit=5):
        qs = ArticleTranslation.objects.filter(
            status=Status.PUBLISHED, language=self.language, article__category=self.article.category
        ).exclude(pk=self.pk)
        if self.article.is_job:
            qs = qs.filter(article__is_job=True)
        return qs.order_by("-published_at")[:limit]

    def clean(self):
        super().clean()
        # Same slug across languages for a translation set (stable URLs).
        siblings = self.article.translations.exclude(pk=self.pk) if self.article_id else []
        if siblings.exists() and not self.slug:
            self.slug = siblings.first().slug
        if not self.slug and self.title:
            self.slug = slugify(self.title)[:120]


class SourceReference(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="sources")
    url = models.URLField()
    publisher = models.CharField(max_length=255)
    source_date = models.DateField(null=True, blank=True)
    checked_at = models.DateTimeField(auto_now_add=True)
    notification_no = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ["publisher"]

    def __str__(self):
        return f"{self.publisher}: {self.url}"


class EditorialReview(models.Model):
    translation = models.ForeignKey(ArticleTranslation, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    decision = models.CharField(max_length=20, choices=[("approved", "Approved"), ("changes_requested", "Changes requested")])
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ArticleRevision(models.Model):
    translation = models.ForeignKey(ArticleTranslation, on_delete=models.CASCADE, related_name="revisions")
    snapshot = models.JSONField(default=dict)
    note = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class UpdatePost(models.Model):
    """Short, dated, sourced update linked to an evergreen guide (see kannada.life.md §8)."""

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="updates")
    language = models.CharField(max_length=2, choices=Lang.choices)
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=120)
    summary = models.TextField(blank=True)
    body = models.TextField(blank=True)
    source_url = models.URLField(blank=True)
    published_at = models.DateTimeField(default=timezone.now, db_index=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["-published_at"]
        constraints = [models.UniqueConstraint(fields=["language", "slug"], name="uniq_update_slug_per_language")]

    def __str__(self):
        return self.title

    def get_absolute_url(self, lang=None):
        return reverse("update-detail", kwargs={"lang": lang or self.language, "slug": self.slug})


class NewsItem(models.Model):
    """A collected Karnataka news story awaiting editorial approval.

    Collector stores only headline + short excerpt + source link (never the
    publisher's full text or images). An editor approves it in the Studio,
    which converts it into an UpdatePost linked to the evergreen guide.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved (converted)"
        REJECTED = "rejected", "Rejected"

    title = models.CharField(max_length=500)
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(max_length=1000, unique=True)
    excerpt = models.TextField(blank=True, help_text="Short source excerpt — editor rewrites the update summary.")
    source_published_at = models.DateTimeField(null=True, blank=True)
    pillar_slug = models.CharField(max_length=80, blank=True, db_index=True)
    matched_translation = models.ForeignKey(
        "ArticleTranslation", on_delete=models.SET_NULL, null=True, blank=True, related_name="matched_news"
    )
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    converted_update = models.ForeignKey(
        UpdatePost, on_delete=models.SET_NULL, null=True, blank=True, related_name="converted_from"
    )
    fetched_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-fetched_at"]

    def __str__(self):
        return self.title[:80]


class PageView(models.Model):
    """First-party traffic record (works with or without GA4)."""

    language = models.CharField(max_length=2, default="kn", db_index=True)
    path = models.CharField(max_length=300, db_index=True)
    article_slug = models.CharField(max_length=160, blank=True, db_index=True)
    referrer = models.CharField(max_length=300, blank=True)
    visitor_hash = models.CharField(max_length=64, db_index=True, help_text="Salted daily hash of IP+UA — not the raw IP.")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["created_at", "language"])]


class SearchLog(models.Model):
    """Internal-search queries — zero-result queries become tomorrow's topics."""

    language = models.CharField(max_length=2, default="kn", db_index=True)
    query = models.CharField(max_length=200)
    results_count = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class DailyReport(models.Model):
    report_date = models.DateField(unique=True, db_index=True)
    pageviews = models.PositiveIntegerField(default=0)
    unique_visitors = models.PositiveIntegerField(default=0)
    internal_searches = models.PositiveIntegerField(default=0)
    zero_result_searches = models.PositiveIntegerField(default=0)
    new_topic_ideas = models.PositiveIntegerField(default=0)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-report_date"]


class SearchPerformance(models.Model):
    """Rows imported from Google Search Console (daily, when configured)."""

    date = models.DateField(db_index=True)
    query = models.CharField(max_length=300, blank=True)
    page = models.CharField(max_length=300, blank=True)
    clicks = models.PositiveIntegerField(default=0)
    impressions = models.PositiveIntegerField(default=0)
    ctr = models.FloatField(default=0)
    position = models.FloatField(default=0)

    class Meta:
        ordering = ["-date", "-impressions"]
        constraints = [models.UniqueConstraint(fields=["date", "query", "page"], name="uniq_gsc_row")]


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=120)
    object_repr = models.CharField(max_length=255, blank=True)
    meta = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
