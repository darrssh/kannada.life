from celery import shared_task
from django.core.management import call_command


@shared_task
def publish_due_task():
    call_command("publish_due")


@shared_task
def flag_outdated_task():
    call_command("flag_outdated")


@shared_task
def daily_research_task():
    from apps.articles.analytics import run_daily_research

    run_daily_research()


@shared_task
def collect_news_task():
    from apps.articles.news import collect_news

    collect_news()
