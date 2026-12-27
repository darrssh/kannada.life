import json

from django.conf import settings
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.subscriptions.forms import SubscribeForm
from apps.subscriptions.services import subscribe

from .i18n import SYNONYMS, ui
from .models import ArticleTranslation, Category, SearchLog, Status, UpdatePost

POPULAR_SEARCHES = ["ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್", "ರೇಷನ್ ಕಾರ್ಡ್", "ಸೇವಾ ಸಿಂಧು", "PM-KISAN ಸ್ಟೇಟಸ್", "ವಿದ್ಯಾರ್ಥಿವೇತನ"]
STATIC_PAGES = {
    "about": ("about", "About kannada.life"),
    "contact": ("contact", "Contact"),
    "privacy-policy": ("privacy", "Privacy Policy"),
    "terms": ("terms", "Terms of Use"),
    "disclaimer": ("disclaimer", "Disclaimer"),
    "editorial-policy": ("editorial", "Editorial Policy"),
    "help": ("help", "Help / FAQ"),
}


def lang_home(request, lang):
    translations = ArticleTranslation.objects.filter(status=Status.PUBLISHED, language=lang).select_related("article", "article__category")
    popular = list(translations.order_by("-published_at")[:8])
    jobs = list(translations.filter(article__is_job=True).order_by("job_last_date")[:6])
    updates = list(UpdatePost.objects.filter(language=lang, is_published=True).order_by("-published_at")[:5])
    return render(
        request,
        "public/home.html",
        {
            "popular": popular,
            "jobs": jobs,
            "updates": updates,
            "searches": POPULAR_SEARCHES,
            "subscribe_form": SubscribeForm(initial={"language": lang}),
            "meta_title": f"kannada.life — {ui(lang)['tagline']}",
            "meta_description": ui(lang)["hero_sub"],
        },
    )


def slug_dispatch(request, lang, slug):
    """Route /<lang>/<slug>/ to a category hub or an article (slugs are disjoint by design)."""
    if Category.objects.filter(slug=slug).exists():
        return category_view(request, lang, slug)
    return article_view(request, lang, slug)


def category_view(request, lang, slug):
    category = get_object_or_404(Category, slug=slug)
    items = (
        ArticleTranslation.objects.filter(
            status=Status.PUBLISHED, language=lang, article__category=category
        )
        .select_related("article")
        .order_by("-published_at")
    )
    return render(
        request,
        "public/category.html",
        {
            "category": category,
            "items": list(items),
            "meta_title": f"{category.name(lang)} — kannada.life",
            "meta_description": category.name(lang),
            "subscribe_form": SubscribeForm(initial={"language": lang}),
        },
    )


def article_view(request, lang, slug):
    t = (
        ArticleTranslation.objects.filter(language=lang, slug=slug)
        .select_related("article__category", "article__author", "reviewed_by")
        .first()
    )
    if t is None or not t.is_live:
        # If this translation exists in another language and is live, the user
        # can use the language switcher; never serve a draft/untranslated page.
        raise Http404("Article not found in this language")
    alternates = t.alternates()
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": t.title,
        "datePublished": t.published_at.isoformat() if t.published_at else "",
        "dateModified": (t.published_at or t.updated_at).isoformat() if (t.published_at or t.updated_at) else "",
        "image": [f"{settings.SITE_URL}/static/images/og-default.png"],
        "author": {"@type": "Person", "name": t.article.author.name if t.article.author else "kannada.life"},
        "publisher": {"@type": "Organization", "name": "kannada.life", "logo": {"@type": "ImageObject", "url": f"{settings.SITE_URL}/static/images/favicon.png"}},
        "inLanguage": lang,
    }
    breadcrumb_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "kannada.life", "item": f"{settings.SITE_URL}/{lang}/"},
            {
                "@type": "ListItem",
                "position": 2,
                "name": t.article.category.name(lang),
                "item": f"{settings.SITE_URL}/{lang}/{t.article.category.slug}/",
            },
            {"@type": "ListItem", "position": 3, "name": t.title, "item": f"{settings.SITE_URL}/{lang}/{t.slug}/"},
        ],
    }
    faq_schema = None
    if t.faqs:
        faq_schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f.get("q", ""), "acceptedAnswer": {"@type": "Answer", "text": f.get("a", "")}}
                for f in t.faqs
                if f.get("q")
            ],
        }
    return render(
        request,
        "public/article.html",
        {
            "t": t,
            "alternates": alternates,
            "hreflang_urls": [
                (x.language, f"{settings.SITE_URL}/{x.language}/{x.slug}/") for x in [t] + list(alternates)
            ],
            "lang_switcher": [
                (lc, f"/{lc}/{next((x.slug for x in [t] + list(alternates) if x.language == lc), '')}/" if any(x.language == lc for x in [t] + list(alternates)) else f"/{lc}/")
                for lc in ("kn", "en", "hi")
            ],
            "related": list(t.related()),
            "sources": list(t.article.sources.all()),
            "updates": list(t.article.updates.filter(language=lang, is_published=True).order_by("-published_at")[:3]),
            "meta_title": t.meta_title or t.title,
            "meta_description": t.meta_description or t.summary,
            "schema_json": json.dumps(schema, ensure_ascii=False),
            "breadcrumb_json": json.dumps(breadcrumb_schema, ensure_ascii=False),
            "faq_schema_json": json.dumps(faq_schema, ensure_ascii=False) if faq_schema else None,
            "subscribe_form": SubscribeForm(initial={"language": lang, "topic_slug": t.slug}),
        },
    )


def jobs_view(request, lang):
    today = timezone.localdate()
    qs = (
        ArticleTranslation.objects.filter(status=Status.PUBLISHED, language=lang, article__is_job=True)
        .select_related("article")
        .order_by("job_last_date")
    )
    qualification = request.GET.get("qualification", "").strip()
    if qualification:
        qs = qs.filter(job_qualification__icontains=qualification)
    items = [t for t in qs if not (t.job_last_date and t.job_last_date < today)]
    return render(
        request,
        "public/jobs.html",
        {"items": items, "qualification": qualification, "meta_title": f"{ui(lang)['jobs']} — kannada.life"},
    )


def news_view(request, lang):
    updates = UpdatePost.objects.filter(language=lang, is_published=True).order_by("-published_at")
    return render(
        request,
        "public/news.html",
        {"updates": list(updates[:50]), "meta_title": f"{ui(lang)['news']} — kannada.life"},
    )


def update_view(request, lang, slug):
    post = get_object_or_404(UpdatePost, language=lang, slug=slug, is_published=True)
    guide = post.article.translation(lang)
    return render(
        request,
        "public/update.html",
        {
            "post": post,
            "guide": guide,
            "meta_title": post.title,
            "meta_description": post.summary,
            "hreflang_urls": [(lang, f"{settings.SITE_URL}/{lang}/news/{post.slug}/")],
            "lang_switcher": [(lc, f"/{lc}/news/{post.slug}/" if lc == lang else f"/{lc}/") for lc in ("kn", "en", "hi")],
        },
    )


def search_view(request, lang):
    q = request.GET.get("q", "").strip()
    results = []
    if q:
        # Tokenised AND search: every query token must match somewhere
        # (title/body/summary/slug), with transliteration synonyms per token.
        # Fixes multi-word queries like "ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್" whose words are
        # not adjacent in the article title.
        tokens = [t for t in q.split() if t.strip()]
        query = None
        for tok in tokens:
            g = Q(title__icontains=tok) | Q(body__icontains=tok) | Q(summary__icontains=tok) | Q(slug__icontains=tok.replace(" ", "-"))
            for en, kn in SYNONYMS.items():
                if tok.lower() in en:
                    g |= Q(title__icontains=kn) | Q(body__icontains=kn) | Q(summary__icontains=kn)
            query = g if query is None else (query & g)
        query = query or Q()
        results = list(
            ArticleTranslation.objects.filter(query, status=Status.PUBLISHED, language=lang)
            .select_related("article__category")
            .order_by("-published_at")[:30]
        )
        SearchLog.objects.create(language=lang, query=q[:200], results_count=len(results))
    return render(
        request,
        "public/search.html",
        {"q": q, "results": results, "meta_title": f"{ui(lang)['search']} — kannada.life", "robots_noindex": True},
    )


def static_view(request, lang, slug):
    key, _title = STATIC_PAGES[slug]
    return render(
        request,
        "public/static.html",
        {"page_key": key, "page_title": _title, "meta_title": f"{_title} — kannada.life"},
    )


@csrf_exempt
@require_POST
def track_view(request):
    """First-party pageview beacon from the static (GitHub Pages) frontend.
    POST /api/track/ {path, lang, referrer, visitor_id} — creates a PageView
    so live-site traffic shows up in daily_research even without GA4."""
    import hashlib
    import re

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False}, status=400)
    path = str(data.get("path") or "")[:300]
    lang = str(data.get("lang") or "kn")[:2]
    if lang not in ("kn", "en", "hi") or not path.startswith("/"):
        return JsonResponse({"ok": False}, status=400)
    vid = re.sub(r"[^A-Za-z0-9_-]", "", str(data.get("visitor_id") or ""))[:64] or "anon"
    from django.utils import timezone as _tz

    from .models import PageView

    raw = f"{vid}|{_tz.localdate().isoformat()}|{settings.SECRET_KEY}"
    slug = ""
    segs = [p for p in path.split("/") if p]
    # Strip possible subpath prefix (/kannada.life/kn/...) when extracting slug
    if segs and segs[0] not in ("kn", "en", "hi"):
        segs = segs[1:]
    if len(segs) >= 2 and segs[1] not in {"jobs", "news", "help", "about", "contact"}:
        slug = segs[1]
    PageView.objects.create(
        language=lang, path=path, article_slug=slug,
        referrer=str(data.get("referrer") or "")[:300],
        visitor_hash=hashlib.sha256(raw.encode()).hexdigest()[:64],
    )
    return JsonResponse({"ok": True})


@require_POST
def subscribe_view(request, lang):
    form = SubscribeForm(request.POST)
    if form.is_valid():
        result = subscribe(
            email=form.cleaned_data["email"],
            language=form.cleaned_data["language"] or lang,
            topic_slug=form.cleaned_data.get("topic_slug", ""),
        )
        if result.get("token"):
            return redirect("subscribe-done", lang=lang)
        return JsonResponse({"detail": "Already subscribed"}, status=200)
    return JsonResponse({"errors": form.errors}, status=400)


def sitemap_view(request):
    from django.conf import settings as djsettings

    base = djsettings.SITE_URL
    entries = []  # (url, lastmod_date_or_None)

    def add(url, dt=None):
        entries.append((url, dt.date().isoformat() if dt else None))

    for lang in ("kn", "en", "hi"):
        add(f"{base}/{lang}/")
        add(f"{base}/{lang}/jobs/")
        add(f"{base}/{lang}/news/")
        for c in Category.objects.all():
            add(f"{base}/{lang}/{c.slug}/")
        for t in ArticleTranslation.objects.filter(status=Status.PUBLISHED, language=lang):
            if t.is_live:
                add(f"{base}/{lang}/{t.slug}/", t.last_verified_at or t.published_at or t.updated_at)
        for u in UpdatePost.objects.filter(language=lang, is_published=True):
            add(f"{base}/{lang}/news/{u.slug}/", u.published_at)
    lines = []
    for url, lm in entries:
        lines.append(f"  <url><loc>{url}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(lines) + "\n</urlset>\n"
    return HttpResponse(xml, content_type="application/xml")


def news_sitemap_view(request):
    """Google News sitemap for recent updates (submit separately in Search Console)."""
    from datetime import timedelta

    from django.conf import settings as djsettings
    from django.utils import timezone as _tz

    base = djsettings.SITE_URL
    since = _tz.now() - timedelta(days=7)
    items = UpdatePost.objects.filter(is_published=True, published_at__gte=since).order_by("-published_at")[:100]
    body_lines = []
    for u in items:
        loc = f"{base}/{u.language}/news/{u.slug}/"
        pub = u.published_at.isoformat()
        body_lines.append(
            "  <url>\n"
            f"    <loc>{loc}</loc>\n"
            "    <news:news>\n"
            "      <news:publication><news:name>kannada.life</news:name>"
            f"<news:language>{u.language}</news:language></news:publication>\n"
            f"      <news:publication_date>{pub}</news:publication_date>\n"
            f"      <news:title>{u.title}</news:title>\n"
            "    </news:news>\n"
            "  </url>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
        + "\n".join(body_lines)
        + "\n</urlset>\n"
    )
    return HttpResponse(xml, content_type="application/xml")


def robots_view(request):
    from django.conf import settings as djsettings

    text = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /studio/\n"
        "Disallow: /admin/\n"
        "Disallow: */search/\n\n"
        f"Sitemap: {djsettings.SITE_URL}/sitemap.xml\n"
        f"Sitemap: {djsettings.SITE_URL}/news-sitemap.xml\n"
    )
    return HttpResponse(text, content_type="text/plain")


def ads_txt_view(request):
    from django.conf import settings as djsettings

    pub = (djsettings.ADSENSE_PUBLISHER_ID or "").removeprefix("pub-")
    if not pub:
        return HttpResponse("", content_type="text/plain")
    return HttpResponse(f"google.com, pub-{pub}, DIRECT, f08c47fec0942fa0\n", content_type="text/plain")
