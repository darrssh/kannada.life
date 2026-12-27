from django.contrib import admin

from .models import Subscriber, TopicFollow


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ["email", "language", "is_active", "created_at"]
    list_filter = ["language", "is_active"]
    readonly_fields = ["confirm_token", "unsubscribe_token"]


admin.site.register(TopicFollow)
