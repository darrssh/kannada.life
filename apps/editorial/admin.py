from django.contrib import admin

from .models import TopicIdea


@admin.register(TopicIdea)
class TopicIdeaAdmin(admin.ModelAdmin):
    list_display = ["title", "source", "demand", "repeatable", "score", "status"]
    list_filter = ["source", "status"]
