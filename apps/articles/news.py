"""Karnataka daily news collector.

Fetches RSS topic feeds, filters for Karnataka relevance, dedupes, and
queues NewsItems for human approval in the Studio. Stores headline +
short excerpt + link only — never republishes publisher full text/images.
Approval (Studio) converts an item into an UpdatePost on its guide.
"""

import html
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

from apps.articles.models import ArticleTranslation, NewsItem, Status

from .news_sources import (
    ARTICLE_KEYWORDS,
    EXCLUDE_STATE_WORDS,
    EXCLUDE_WORDS,
    FEEDS,
    KARNATAKA_WORDS,
    PILLAR_KEYWORDS,
)

UA = "Mozilla/5.0 (compatible; kannada.life-news-collector/1.0)"


def _strip_tags(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()[:400]


def parse_rss(xml_bytes, source_name, pillar_hint=""):
    """Pure parser: returns list of dicts. Testable without network."""
    root = ET.fromstring(xml_bytes)
    items = []
    for it in root.findall(".//item"):
        title = _strip_tags(it.findtext("title") or "")
        link = (it.findtext("link") or "").strip()
        if not title or not link:
            continue
        pub = None
        raw_date = it.findtext("pubDate")
        if raw_date:
            try:
                pub = parsedate_to_datetime(raw_date)
            except Exception:
                pub = None
        items.append(
            {
                "title": title[:500],
                "source_url": link[:1000],
                "excerpt": _strip_tags(it.findtext("description") or ""),
                "source_name": source_name,
                "pillar_hint": pillar_hint,
                "source_published_at": pub,
            }
        )
    return items


def guess_pillar(title, excerpt="", hint=""):
    blob = f"{title} {excerpt}".lower()
    best, best_score = hint or "", 0
    for pillar, words in PILLAR_KEYWORDS.items():
        score = sum(1 for w in words if w in blob)
        if score > best_score:
            best, best_score = pillar, score
    return best


def guess_match(title):
    blob = title.lower()
    for slug, words in ARTICLE_KEYWORDS.items():
        if any(w in blob for w in words):
            t = ArticleTranslation.objects.filter(slug=slug, language="kn", status=Status.PUBLISHED).first()
            if t:
                return t
    return None


def is_relevant(title, excerpt="", matched_guide=False):
    blob = f"{title} {excerpt}".lower()
    if any(w in blob for w in EXCLUDE_WORDS):
        return False
    if any(w in blob for w in EXCLUDE_STATE_WORDS):
        return False
    # A headline matching one of our (Karnataka-only) guides is relevant by
    # construction, even when it names only the board/scheme (KEA, KSP...).
    return matched_guide or any(w in blob for w in KARNATAKA_WORDS)


def _fresh_enough(item):
    """Drop stale evergreen/SEO pages: older than 7 days, or title year < current year."""
    from django.utils import timezone as _tz

    now = _tz.now()
    pub = item.get("source_published_at")
    if pub is not None:
        try:
            if pub.tzinfo is None:
                from django.utils import timezone as _tz2

                pub = _tz2.make_aware(pub)
            if pub < now - _tz.timedelta(days=7):
                return False
        except Exception:
            pass
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", item["title"])]
    if years and max(years) < now.year:
        return False
    return True


def ingest(items):
    """Create NewsItems from parsed dicts. Returns (created, skipped)."""
    created = skipped = 0
    existing_urls = set(NewsItem.objects.values_list("source_url", flat=True))
    seen_titles = set()
    seen_sigs = set()
    for item in items:
        url = item["source_url"]
        title_key = re.sub(r"[^a-z0-9 ]", "", item["title"].lower())[:60]
        sig = " ".join(title_key.split()[:4])
        if url in existing_urls or title_key in seen_titles or sig in seen_sigs:
            skipped += 1
            continue
        if NewsItem.objects.filter(title__iexact=item["title"]).exists():
            skipped += 1
            continue
        if not _fresh_enough(item):
            skipped += 1
            continue
        matched = guess_match(item["title"])
        if not is_relevant(item["title"], item.get("excerpt", ""), matched_guide=matched is not None):
            skipped += 1
            continue
        seen_titles.add(title_key)
        seen_sigs.add(sig)
        NewsItem.objects.create(
            title=item["title"],
            source_name=item["source_name"][:200],
            source_url=url,
            excerpt=item.get("excerpt", ""),
            source_published_at=item.get("source_published_at"),
            pillar_slug=guess_pillar(item["title"], item.get("excerpt", ""), item.get("pillar_hint", "")),
            matched_translation=matched,
        )
        created += 1
    return created, skipped


def fetch_feed(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:  # noqa: S310 - configured news feeds
        return resp.read()


def collect_news(limit_per_feed=15):
    """Fetch every feed, ingest relevant Karnataka items. Returns summary dict."""
    summary = {"feeds_ok": 0, "feeds_failed": [], "created": 0, "skipped": 0}
    for feed in FEEDS:
        try:
            xml_bytes = fetch_feed(feed["url"])
            items = parse_rss(xml_bytes, feed["name"], feed.get("pillar", ""))[:limit_per_feed]
        except Exception as exc:
            summary["feeds_failed"].append({"feed": feed["name"], "error": str(exc)[:160]})
            continue
        summary["feeds_ok"] += 1
        created, skipped = ingest(items)
        summary["created"] += created
        summary["skipped"] += skipped
    summary["pending_total"] = NewsItem.objects.filter(status=NewsItem.Status.PENDING).count()
    return summary
