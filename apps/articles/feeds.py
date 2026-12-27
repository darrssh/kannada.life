from django.contrib.syndication.views import Feed
from django.utils.feedgenerator import Rss201rev2Feed

from .models import ArticleTranslation, Status


class LanguageFeed(Feed):
    feed_type = Rss201rev2Feed
    title = "kannada.life"
    link = "/kn/"
    description = "Government schemes, jobs, scholarships and services — in simple Kannada, English and Hindi."

    def get_object(self, request, *args, **kwargs):
        return getattr(request, "lang", "kn")

    def items(self, obj):
        lang = obj if obj in ("kn", "en", "hi") else "kn"
        return ArticleTranslation.objects.filter(language=lang, status=Status.PUBLISHED).order_by("-published_at")[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.summary or item.meta_description

    def item_link(self, item):
        return item.get_absolute_url()

    def item_pubdate(self, item):
        return item.published_at or item.updated_at
