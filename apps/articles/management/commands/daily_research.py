from django.core.management.base import BaseCommand

from apps.articles.analytics import run_daily_research


class Command(BaseCommand):
    help = "Daily: traffic summary + internal-search research + source watch + GSC/GA import (if configured). Creates TopicIdeas and a DailyReport. Never publishes."

    def add_arguments(self, parser):
        parser.add_argument("--skip-sources", action="store_true", help="Skip official URL checks (offline/local).")
        parser.add_argument("--skip-external", action="store_true", help="Skip Google Search Console / GA4 imports.")

    def handle(self, *args, **options):
        report = run_daily_research(check_sources=not options["skip_sources"], import_external=not options["skip_external"])
        d = report.details
        self.stdout.write(self.style.SUCCESS(f"[{report.report_date}] pageviews={report.pageviews} unique_visitors={report.unique_visitors}"))
        self.stdout.write(f"internal searches (7d)={report.internal_searches} zero-result={report.zero_result_searches} new_topic_ideas={report.new_topic_ideas}")
        if d.get("top_zero_result_queries"):
            self.stdout.write(f"top zero-result queries: {d['top_zero_result_queries']}")
        if d.get("source_failures"):
            self.stdout.write(self.style.WARNING(f"source failures: {len(d['source_failures'])}"))
        self.stdout.write(f"GSC: rows={d.get('gsc_rows_imported')} ({d.get('gsc_error')}) | GA4: {d.get('ga_error')}")
        self.stdout.write("Review proposals in Studio -> Topic opportunities / Django admin -> TopicIdea.")
