from django import template

from apps.articles.models import Status

register = template.Library()


@register.simple_tag(takes_context=True)
def field_values(context, instance):
    def fmt(v):
        if v is None:
            return ""
        # datetime-local / date inputs need ISO-ish values
        try:
            return v.strftime("%Y-%m-%dT%H:%M")
        except Exception:
            pass
        try:
            return v.strftime("%Y-%m-%d")
        except Exception:
            return str(v)

    return {
        "language": instance.language,
        "title": instance.title,
        "slug": instance.slug,
        "summary": instance.summary,
        "meta_title": instance.meta_title,
        "meta_description": instance.meta_description,
        "body": instance.body,
        "official_url": instance.official_url,
        "official_label": instance.official_label,
        "status": instance.status,
        "publish_at": fmt(instance.publish_at),
        "next_review_at": fmt(instance.next_review_at),
    }


@register.simple_tag
def status_choices():
    return list(Status.choices)
