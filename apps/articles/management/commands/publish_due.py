from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.articles.models import ArticleTranslation, AuditLog, Status


class Command(BaseCommand):
    help = "Publish APPROVED/SCHEDULED translations whose publish_at has arrived. Run hourly (cron/Celery beat)."

    def handle(self, *args, **options):
        now = timezone.now()
        due = ArticleTranslation.objects.filter(
            status__in=[Status.APPROVED, Status.SCHEDULED], publish_at__isnull=False, publish_at__lte=now
        )
        count = 0
        for t in due:
            t.status = Status.PUBLISHED
            t.published_at = t.published_at or now
            t.last_verified_at = now
            t.save(update_fields=["status", "published_at", "last_verified_at", "updated_at"])
            AuditLog.objects.create(action="translation.publish_due", object_repr=str(t))
            count += 1
        self.stdout.write(f"Published {count} scheduled translation(s).")
