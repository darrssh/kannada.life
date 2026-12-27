from django.contrib import admin

from .models import AIJob


@admin.register(AIJob)
class AIJobAdmin(admin.ModelAdmin):
    list_display = ["kind", "language", "provider", "model", "status", "created_at"]
    readonly_fields = ["output", "prompt_refs", "error"]
