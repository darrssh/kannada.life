from django.core.management.base import BaseCommand

from apps.articles.news import collect_news


class Command(BaseCommand):
    help = "Collect Karnataka news (RSS topic feeds) into the Studio approval queue. Never publishes directly."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=15, help="Items per feed")

    def handle(self, *args, **options):
        s = collect_news(limit_per_feed=options["limit"])
        self.stdout.write(f"feeds ok={s['feeds_ok']} failed={len(s['feeds_failed'])} created={s['created']} skipped={s['skipped']} pending_total={s['pending_total']}")
        for f in s["feeds_failed"]:
            self.stdout.write(self.style.WARNING(f"feed failed: {f['feed']}: {f['error']}"))
        self.stdout.write("Approve in Studio -> News queue (converts to an update on its guide).")
