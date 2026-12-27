"""Editorial Studio — staff-only workflow: research -> draft -> translate -> review -> approve -> schedule.

Core invariant: approval and publishing are per-language and human. AI output
always enters as DRAFT (see apps/ai_content/services.py).
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from django.utils.text import slugify

from apps.articles.models import (
    Article,
    ArticleRevision,
    ArticleTranslation,
    AuditLog,
    DailyReport,
    EditorialReview,
    NewsItem,
    SourceReference,
    Status,
    UpdatePost,
)
from apps.ai_content.models import AIJob
from apps.ai_content.services import generate_draft

from .forms import ArticleForm, ReviewForm, SourceForm, TranslationForm
from .models import TopicIdea


def staff_required(view):
    return login_required(user_passes_test(lambda u: u.is_staff)(view))


def _audit(request, action, obj_repr="", meta=None):
    AuditLog.objects.create(actor=request.user if request.user.is_authenticated else None, action=action, object_repr=obj_repr, meta=meta or {})


@staff_required
def dashboard(request):
    by_status = ArticleTranslation.objects.values("status").annotate(n=Count("id"))
    context = {
        "by_status": {r["status"]: r["n"] for r in by_status},
        "review_queue": list(ArticleTranslation.objects.filter(status=Status.REVIEW).select_related("article")[:20]),
        "update_required": list(ArticleTranslation.objects.filter(status=Status.UPDATE_REQUIRED).select_related("article")[:20]),
        "recent_jobs": list(AIJob.objects.select_related("translation")[:10]),
        "ideas": list(TopicIdea.objects.order_by("-score")[:10]),
        "recent_audits": list(AuditLog.objects.all()[:10]),
        "daily_report": DailyReport.objects.order_by("-report_date").first(),
        "daily_reports": list(DailyReport.objects.order_by("-report_date")[:7]),
        "pending_news": NewsItem.objects.filter(status=NewsItem.Status.PENDING).count(),
    }
    return render(request, "studio/dashboard.html", context)


@staff_required
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save()
            _audit(request, "article.create", str(article))
            return redirect("studio-article", pk=article.pk)
    else:
        form = ArticleForm()
    return render(request, "studio/article_form.html", {"form": form, "title": "New article / topic"})


@staff_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            _audit(request, "article.edit", str(article))
            return redirect("studio-article", pk=pk)
    else:
        form = ArticleForm(instance=article)
    return render(request, "studio/article_form.html", {"form": form, "article": article, "title": article.topic})


@staff_required
def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(
        request,
        "studio/article_detail.html",
        {
            "article": article,
            "translations": list(article.translations.all()),
            "sources": list(article.sources.all()),
            "source_form": SourceForm(),
            "translation_form": TranslationForm(),
            "updates": list(article.updates.all()[:10]),
        },
    )


@staff_required
@require_POST
def translation_create(request, pk):
    article = get_object_or_404(Article, pk=pk)
    form = TranslationForm(request.POST)
    if form.is_valid():
        t = form.save(commit=False)
        t.article = article
        if t.status == Status.PUBLISHED:
            t.status = Status.DRAFT  # never publish straight from a create form
            messages.warning(request, "New translations start as DRAFT. Use Approve → Publish.")
        t.save()
        _audit(request, "translation.create", str(t))
    else:
        messages.error(request, f"Fix form errors: {form.errors.as_text()[:300]}")
    return redirect("studio-article", pk=pk)


@staff_required
@require_POST
def translation_edit(request, translation_id):
    t = get_object_or_404(ArticleTranslation, pk=translation_id)
    was_published = t.status == Status.PUBLISHED
    form = TranslationForm(request.POST, instance=t)
    if form.is_valid():
        t = form.save(commit=False)
        if was_published and t.status not in (Status.PUBLISHED, Status.UPDATE_REQUIRED):
            pass  # explicit status change by editor is allowed for published items via form
        # Snapshot revision BEFORE overwriting is handled at save time below via pre-fetch copy.
        t.save()
        _audit(request, "translation.edit", str(t))
        messages.success(request, "Saved.")
    else:
        messages.error(request, f"Fix form errors: {form.errors.as_text()[:300]}")
    return redirect("studio-article", pk=t.article_id)


@staff_required
@require_POST
def source_create(request, pk):
    article = get_object_or_404(Article, pk=pk)
    form = SourceForm(request.POST)
    if form.is_valid():
        s = form.save(commit=False)
        s.article = article
        s.save()
        _audit(request, "source.create", str(s))
    return redirect("studio-article", pk=pk)


@staff_required
@require_POST
def review_action(request, translation_id):
    """Per-language approval. Approving KN never touches EN/HI."""
    t = get_object_or_404(ArticleTranslation, pk=translation_id)
    form = ReviewForm(request.POST)
    feedback = form.cleaned_data.get("feedback", "") if form.is_valid() else ""
    decision = request.POST.get("decision", "")
    if decision == "approve":
        # Gate: govt factual articles need at least one official source.
        if t.article.category.slug in {"schemes", "services", "education", "agriculture", "women-child", "health", "banking"} and not t.article.sources.exists():
            messages.error(request, "Cannot approve: this article has no official SourceReference yet.")
            return redirect("studio-article", pk=t.article_id)
        EditorialReview.objects.create(translation=t, reviewer=request.user, decision="approved", feedback=feedback)
        t.status = Status.APPROVED
        t.reviewed_by = request.user
        t.save(update_fields=["status", "reviewed_by", "updated_at"])
        _audit(request, "review.approve", str(t))
        messages.success(request, f"Approved [{t.language}]. Schedule or publish when ready.")
    elif decision == "changes":
        EditorialReview.objects.create(translation=t, reviewer=request.user, decision="changes_requested", feedback=feedback)
        t.status = Status.REVISION
        t.save(update_fields=["status", "updated_at"])
        _audit(request, "review.changes_requested", str(t))
        messages.warning(request, "Changes requested — status set to REVISION.")
    elif decision == "publish":
        if t.status not in (Status.APPROVED, Status.SCHEDULED, Status.PUBLISHED):
            messages.error(request, "Only APPROVED translations can be published.")
            return redirect("studio-article", pk=t.article_id)
        t.status = Status.PUBLISHED
        t.published_at = t.published_at or timezone.now()
        t.last_verified_at = timezone.now()
        t.save(update_fields=["status", "published_at", "last_verified_at", "updated_at"])
        _audit(request, "translation.publish", str(t))
        messages.success(request, f"Published [{t.language}]: /{t.language}/{t.slug}/")
    return redirect("studio-article", pk=t.article_id)


@staff_required
@require_POST
def ai_generate(request, pk):
    article = get_object_or_404(Article, pk=pk)
    language = request.POST.get("language", "kn")
    result = generate_draft(article, language=language)
    t, created = ArticleTranslation.objects.get_or_create(
        article=article,
        language=language,
        defaults={"title": result["title"], "slug": (article.translations.first().slug if article.translations.exists() else "")},
    )
    if not created and t.status == Status.PUBLISHED:
        messages.error(request, "Refusing to overwrite a PUBLISHED translation with an AI draft.")
        return redirect("studio-article", pk=pk)
    t.title = result["title"] or t.title
    t.summary = result["summary"]
    t.body = result["body"]
    t.faqs = result["faqs"]
    t.status = Status.DRAFT  # AI output is always a draft. No exceptions.
    t.save()
    AIJob.objects.create(
        translation=t,
        kind=AIJob.Kind.DRAFT,
        language=language,
        provider=result["provider"],
        model=result["model"],
        status="done",
        prompt_refs=result["prompt_refs"],
        output={"needs_source_review": result["needs_source_review"]},
    )
    _audit(request, "ai.generate_draft", str(t), {"language": language, "provider": result["provider"]})
    warn = " AI flagged: no sources attached — add SourceReferences before review." if result["needs_source_review"] else ""
    messages.success(request, f"AI draft created as DRAFT [{language}].{warn}")
    return redirect("studio-article", pk=pk)


@staff_required
def news_queue(request):
    items = list(NewsItem.objects.filter(status=NewsItem.Status.PENDING).order_by("-fetched_at")[:40])
    guides = Article.objects.filter(translations__language="kn", translations__status=Status.PUBLISHED).distinct()
    return render(request, "studio/news_queue.html", {"items": items, "guides": list(guides)})


@staff_required
@require_POST
def news_action(request, item_id):
    item = get_object_or_404(NewsItem, pk=item_id)
    decision = request.POST.get("decision", "")
    if decision == "reject":
        item.status = NewsItem.Status.REJECTED
        item.save(update_fields=["status"])
        _audit(request, "news.reject", item.title[:120])
        messages.warning(request, "News item rejected.")
        return redirect("studio-news")
    if decision != "approve":
        return redirect("studio-news")
    article_id = request.POST.get("article_id") or (item.matched_translation.article_id if item.matched_translation else None)
    if not article_id:
        messages.error(request, "Pick a guide to link this update to before approving.")
        return redirect("studio-news")
    article = get_object_or_404(Article, pk=article_id)
    title = (request.POST.get("title") or item.title).strip()[:255]
    summary = (request.POST.get("summary") or item.excerpt).strip()
    base_slug = (slugify(title)[:80] or "karnataka-update")
    slug = base_slug
    n = 2
    while UpdatePost.objects.filter(language="kn", slug=slug).exists():
        slug = f"{base_slug}-{n}"
        n += 1
    update = UpdatePost.objects.create(
        article=article,
        language="kn",
        title=title,
        slug=slug,
        summary=summary,
        body=f"<p>{summary}</p><p>ಮೂಲ: <a href='{item.source_url}'>{item.source_name}</a></p>",
        source_url=item.source_url,
        is_published=True,
    )
    item.status = NewsItem.Status.APPROVED
    item.converted_update = update
    item.save(update_fields=["status", "converted_update"])
    _audit(request, "news.approve", title[:120], {"update_slug": slug})
    messages.success(request, f"News published as update: /kn/news/{slug}/ (linked from its guide)")
    return redirect("studio-news")


@staff_required
def revision_list(request, translation_id):
    t = get_object_or_404(ArticleTranslation, pk=translation_id)
    return render(request, "studio/revisions.html", {"t": t, "revisions": list(t.revisions.all())})


@staff_required
@require_POST
def snapshot_revision(request, translation_id):
    t = get_object_or_404(ArticleTranslation, pk=translation_id)
    ArticleRevision.objects.create(
        translation=t,
        snapshot={"title": t.title, "slug": t.slug, "body": t.body, "status": t.status},
        note=request.POST.get("note", ""),
        created_by=request.user,
    )
    _audit(request, "revision.snapshot", str(t))
    return redirect("studio-article", pk=t.article_id)
