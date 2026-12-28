"""Write pending NewsItems to content/news_queue.json for the daily review.

Used by the GitHub Actions daily job: the bot commits this file, and the
editor approves items by copying/rewriting them into
content/news_approvals.json (then apply_news_approvals + export_static
publish them). Nothing auto-publishes.

Usage: python manage.py export_news_queue [--file content/news_queue.json] [--limit 40]
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from apps.articles.models import NewsItem


class Command(BaseCommand):
    help = "Export pending news queue to JSON for editorial review."

    def add_arguments(self, parser):
        parser.add_argument("--file", default="content/news_queue.json")
        parser.add_argument("--limit", type=int, default=40)

    def handle(self, *args, **options):
        items = NewsItem.objects.filter(status=NewsItem.Status.PENDING).order_by("-fetched_at")[: options["limit"]]
        data = []
        for n in items:
            data.append(
                {
                    "id": n.id,
                    "title": n.title,
                    "source_name": n.source_name,
                    "source_url": n.source_url,
                    "excerpt": n.excerpt,
                    "pillar_slug": n.pillar_slug,
                    "matched_guide_slug": n.matched_translation.slug if n.matched_translation else None,
                    "source_published_at": n.source_published_at.isoformat() if n.source_published_at else None,
                    "fetched_at": n.fetched_at.isoformat() if n.fetched_at else None,
                }
            )
        path = Path(options["file"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Wrote {len(data)} pending items to {path}"))
