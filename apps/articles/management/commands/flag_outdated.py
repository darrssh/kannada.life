from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.articles.models import ArticleTranslation, AuditLog, Status


class Command(BaseCommand):
    help = "Flag PUBLISHED translations past next_review_at as UPDATE_REQUIRED. Run weekly."

    def handle(self, *args, **options):
        today = timezone.localdate()
        overdue = ArticleTranslation.objects.filter(status=Status.PUBLISHED, next_review_at__lt=today)
        count = 0
        for t in overdue:
            t.status = Status.UPDATE_REQUIRED
            t.save(update_fields=["status", "updated_at"])
            AuditLog.objects.create(action="translation.flag_outdated", object_repr=str(t))
            count += 1
        self.stdout.write(f"Flagged {count} outdated translation(s).")
