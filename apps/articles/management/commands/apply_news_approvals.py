"""Apply editor-approved news updates from content/news_approvals.json.

This file is the git-committed source of truth for published updates, so the
GitHub Actions daily job (fresh DB + fixture) reproduces exactly the same
/kn/news/ pages as the local Studio database. Idempotent: re-running only
updates fields for slugs that already exist.

Usage: python manage.py apply_news_approvals [--file content/news_approvals.json]
"""
import html
import json
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.articles.models import Article, UpdatePost


def _parse_dt(value):
    if not value:
        return timezone.now()
    dt = datetime.fromisoformat(value)
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt)
    return dt


class Command(BaseCommand):
    help = "Create/update UpdatePosts from content/news_approvals.json (editor-approved)."

    def add_arguments(self, parser):
        parser.add_argument("--file", default="content/news_approvals.json")

    def handle(self, *args, **options):
        path = Path(options["file"])
        if not path.exists():
            raise CommandError(f"Approvals file not found: {path}")
        entries = json.loads(path.read_text(encoding="utf-8"))
        created = updated = skipped = 0
        for e in entries:
            lang = e.get("language", "kn")
            guide_slug = e.get("guide_slug")
            article = (
                Article.objects.filter(translations__language=lang, translations__slug=guide_slug)
                .distinct()
                .first()
            )
            if article is None:
                self.stdout.write(self.style.WARNING(f"SKIP {e.get('slug')}: guide {guide_slug}/{lang} not found"))
                skipped += 1
                continue
            summary = (e.get("summary") or "").strip()
            source_url = e.get("source_url", "")
            body = e.get("body") or (
                f"<p>{html.escape(summary)}</p>"
                + (f"<p>ಮೂಲ: <a href='{html.escape(source_url, quote=True)}'>{html.escape(source_url)}</a></p>" if source_url else "")
            )
            _obj, was_created = UpdatePost.objects.update_or_create(
                language=lang,
                slug=e["slug"],
                defaults={
                    "article": article,
                    "title": e["title"][:255],
                    "summary": summary,
                    "body": body,
                    "source_url": source_url,
                    "published_at": _parse_dt(e.get("published_at")),
                    "is_published": True,
                },
            )
            created += int(was_created)
            updated += int(not was_created)
        self.stdout.write(self.style.SUCCESS(f"Approvals applied: created={created} updated={updated} skipped={skipped}"))
