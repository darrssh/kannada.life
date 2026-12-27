from django.contrib import admin

from .models import (
    Article,
    ArticleRevision,
    ArticleTranslation,
    AuditLog,
    Author,
    Category,
    EditorialReview,
    SourceReference,
    UpdatePost,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["slug", "name_kn", "name_en", "name_hi", "order"]
    prepopulated_fields = {"slug": ["name_en"]}


class TranslationInline(admin.TabularInline):
    model = ArticleTranslation
    extra = 0
    fields = ["language", "title", "slug", "status", "official_url"]


class SourceInline(admin.TabularInline):
    model = SourceReference
    extra = 0


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["topic", "category", "author", "is_job", "updated_at"]
    list_filter = ["category", "is_job"]
    search_fields = ["topic"]
    inlines = [TranslationInline, SourceInline]


@admin.register(ArticleTranslation)
class ArticleTranslationAdmin(admin.ModelAdmin):
    list_display = ["title", "language", "slug", "status", "published_at", "next_review_at"]
    list_filter = ["language", "status", "article__category"]
    search_fields = ["title", "slug", "body"]
    readonly_fields = ["created_at", "updated_at"]


admin.site.register(Author)
admin.site.register(SourceReference)
admin.site.register(EditorialReview)
admin.site.register(ArticleRevision)
admin.site.register(UpdatePost)
admin.site.register(AuditLog)
