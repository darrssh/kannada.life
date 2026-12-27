"""
Daily research + analytics pipeline (kannada.life.md §10.3 / §19).

Runs once a day (Celery beat / `manage.py daily_research`):
 1. First-party traffic summary for the report date (PageView/SearchLog).
 2. Internal-search mining: repeated zero-result queries -> TopicIdea queue.
 3. Translation gaps: most-viewed KN articles without EN/HI -> TopicIdea.
 4. Jobs expiring soon / overdue reviews -> TopicIdea + report counts.
 5. Official-source watch: unreachable SourceReference URLs -> alert ideas.
 6. Google Search Console import (only if GSC_ACCESS_TOKEN + SITE_URL set):
    high-impression queries with no matching published page -> TopicIdea.
 7. Google Analytics 4 import (only if GA_ACCESS_TOKEN + GA_MEASUREMENT_ID set):
    top pages are recorded in the report details.

It NEVER publishes anything. It prepares the morning research queue for a
human editor — approval in the Studio is still required for every article.
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import timedelta

from django.conf import settings
from django.db.models import Count
from django.utils import timezone

from apps.editorial.models import TopicIdea

from .models import (
    ArticleTranslation,
    DailyReport,
    PageView,
    SearchLog,
    SearchPerformance,
    SourceReference,
    Status,
)


def _idea(title, source, demand, notes=""):
    title = title.strip()[:255]
    if not title:
        return None
    # Dedupe open ideas: skip if a similar open idea already exists.
    key = title.lower()[:40]
    if TopicIdea.objects.filter(status__in=["idea", "research"], title__icontains=key).exists():
        return None
    return TopicIdea.objects.create(title=title, source=source, demand=max(1, min(10, int(demand))), notes=notes)


def _check_sources(limit=60):
    """HEAD-ish GET of official source URLs. Returns list of failure dicts."""
    failures = []
    urls = list(SourceReference.objects.values_list("url", "publisher").distinct()[:limit])
    for url, publisher in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kannada.life-source-watch/1.0"}, method="GET")
            with urllib.request.urlopen(req, timeout=8) as resp:  # noqa: S310 - official URLs stored by editors
                if resp.status >= 400:
                    failures.append({"url": url, "publisher": publisher, "error": f"HTTP {resp.status}"})
        except Exception as exc:
            failures.append({"url": url, "publisher": publisher, "error": str(exc)[:200]})
    return failures


def _import_gsc(report_date):
    """Search Console searchAnalytics import. Returns (rows_imported, error_or_None)."""
    token = os.environ.get("GSC_ACCESS_TOKEN", "")
    site = settings.SITE_URL
    if not token:
        return 0, "GSC_ACCESS_TOKEN not set (skipped)"
    start = report_date - timedelta(days=7)
    payload = json.dumps(
        {"startDate": start.isoformat(), "endDate": report_date.isoformat(), "dimensions": ["query", "page"], "rowLimit": 1000}
    ).encode()
    req = urllib.request.Request(
        f"https://searchconsole.googleapis.com/webmasters/v3/sites/{urllib.parse.quote(site, safe='')}/searchAnalytics/query",
        data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
            data = json.loads(resp.read().decode())
    except Exception as exc:
        return 0, str(exc)[:300]
    rows = data.get("rows", [])
    for r in rows:
        keys = r.get("keys", [])
        SearchPerformance.objects.update_or_create(
            date=report_date,
            query=keys[0] if len(keys) > 0 else "",
            page=keys[1] if len(keys) > 1 else "",
            defaults={"clicks": r.get("clicks", 0), "impressions": r.get("impressions", 0), "ctr": r.get("ctr", 0), "position": r.get("position", 0)},
        )
    return len(rows), None


def _import_ga4(report_date):
    """GA4 Data API top-pages import. Returns (top_pages_list, error_or_None)."""
    token = os.environ.get("GA_ACCESS_TOKEN", "")
    prop = os.environ.get("GA_PROPERTY_ID", "")
    if not token or not prop:
        return [], "GA_ACCESS_TOKEN/GA_PROPERTY_ID not set (skipped)"
    payload = json.dumps(
        {
            "dateRanges": [{"startDate": (report_date - timedelta(days=7)).isoformat(), "endDate": report_date.isoformat()}],
            "dimensions": [{"name": "pagePath"}],
            "metrics": [{"name": "screenPageViews"}],
            "limit": 20,
        }
    ).encode()
    req = urllib.request.Request(
        f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}/runReport",
        data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
            data = json.loads(resp.read().decode())
    except Exception as exc:
        return [], str(exc)[:300]
    out = []
    for row in data.get("rows", []):
        dims = row.get("dimensionValues", [])
        mets = row.get("metricValues", [])
        out.append({"page": dims[0]["value"] if dims else "", "views": int(mets[0]["value"]) if mets else 0})
    return out, None


def run_daily_research(report_date=None, check_sources=True, import_external=True):
    report_date = report_date or timezone.localdate()
    day_start = timezone.make_aware(timezone.datetime.combine(report_date, timezone.datetime.min.time()))
    day_end = day_start + timedelta(days=1)
    week_ago = report_date - timedelta(days=7)

    views_qs = PageView.objects.filter(created_at__gte=day_start, created_at__lt=day_end)
    pageviews = views_qs.count()
    unique_visitors = views_qs.values("visitor_hash").distinct().count()
    top_paths = list(views_qs.values("path").annotate(n=Count("id")).order_by("-n")[:10])
    top_articles = list(
        views_qs.exclude(article_slug="").values("article_slug").annotate(n=Count("id")).order_by("-n")[:10]
    )

    searches = SearchLog.objects.filter(created_at__date__gte=week_ago)
    total_searches = searches.count()
    zero_searches = searches.filter(results_count=0)
    zero_counter = Counter(s.query.strip().lower() for s in zero_searches if s.query.strip())

    new_ideas = 0
    # 1) Zero-result internal searches -> new article topics
    for q, count in zero_counter.most_common(20):
        if count < 1:
            continue
        if _idea(f"Write guide: {q}", TopicIdea.Source.INTERNAL, demand=count * 2, notes=f"{count} zero-result internal searches in last 7 days."):
            new_ideas += 1

    # 2) Most-viewed KN articles missing EN translation -> translation ideas
    for row in top_articles:
        slug = row["article_slug"]
        kn = ArticleTranslation.objects.filter(slug=slug, language="kn", status=Status.PUBLISHED).first()
        if not kn:
            continue
        for lang in ("en", "hi"):
            if not kn.article.translations.filter(language=lang, status=Status.PUBLISHED).exists():
                if _idea(f"{lang.upper()} translation: {kn.title}", TopicIdea.Source.INTERNAL, demand=5, notes=f"Top viewed ({row['n']} views today), no published {lang.upper()} version."):
                    new_ideas += 1

    # 3) Jobs expiring within 7 days need verification prompts
    soon = ArticleTranslation.objects.filter(
        article__is_job=True, status=Status.PUBLISHED, job_last_date__gte=report_date, job_last_date__lte=report_date + timedelta(days=7)
    )
    for t in soon:
        if _idea(f"Verify/update job before deadline {t.job_last_date}: {t.title}", TopicIdea.Source.OFFICIAL, demand=8, notes=f"Job last date {t.job_last_date}."):
            new_ideas += 1

    # 4) Overdue reviews count (flag_outdated command flips status weekly)
    overdue_reviews = ArticleTranslation.objects.filter(status=Status.PUBLISHED, next_review_at__lt=report_date).count()

    # 5) Official source watch
    source_failures = _check_sources() if check_sources else []
    for f in source_failures:
        if _idea(f"Official source unreachable: {f['publisher']}", TopicIdea.Source.OFFICIAL, demand=7, notes=f"{f['url']} — {f['error']}"):
            new_ideas += 1

    # 6+7) Google imports (skipped gracefully without tokens)
    gsc_rows, gsc_error = (0, "skipped by flag") if not import_external else _import_gsc(report_date)
    if gsc_rows:
        for row in SearchPerformance.objects.filter(date=report_date, impressions__gte=20).order_by("-impressions")[:30]:
            q = row.query.strip()
            if q and not ArticleTranslation.objects.filter(status=Status.PUBLISHED, title__icontains=q.split()[0]).exists():
                if _idea(f"GSC opportunity: {q}", TopicIdea.Source.GSC, demand=9, notes=f"{row.impressions} impressions, {row.clicks} clicks, avg pos {row.position:.1f} (last 7d)."):
                    new_ideas += 1
    ga_top, ga_error = ([], "skipped by flag") if not import_external else _import_ga4(report_date)

    details = {
        "top_paths": top_paths,
        "top_articles": top_articles,
        "top_zero_result_queries": zero_counter.most_common(10),
        "jobs_expiring_7d": soon.count(),
        "overdue_reviews": overdue_reviews,
        "source_failures": source_failures,
        "gsc_rows_imported": gsc_rows,
        "gsc_error": gsc_error,
        "ga_top_pages": ga_top,
        "ga_error": ga_error,
    }
    report, _ = DailyReport.objects.update_or_create(
        report_date=report_date,
        defaults={
            "pageviews": pageviews,
            "unique_visitors": unique_visitors,
            "internal_searches": total_searches,
            "zero_result_searches": zero_searches.count(),
            "new_topic_ideas": new_ideas,
            "details": details,
        },
    )
    return report
