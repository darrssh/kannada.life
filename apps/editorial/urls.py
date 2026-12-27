from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="studio-dashboard"),
    path("news/", views.news_queue, name="studio-news"),
    path("news/<int:item_id>/action/", views.news_action, name="studio-news-action"),
    path("articles/new/", views.article_create, name="studio-article-new"),
    path("articles/<int:pk>/", views.article_detail, name="studio-article"),
    path("articles/<int:pk>/edit/", views.article_edit, name="studio-article-edit"),
    path("articles/<int:pk>/translations/", views.translation_create, name="studio-translation-new"),
    path("articles/<int:pk>/sources/", views.source_create, name="studio-source-new"),
    path("articles/<int:pk>/ai/", views.ai_generate, name="studio-ai-generate"),
    path("translations/<int:translation_id>/edit/", views.translation_edit, name="studio-translation-edit"),
    path("translations/<int:translation_id>/review/", views.review_action, name="studio-review"),
    path("translations/<int:translation_id>/revisions/", views.revision_list, name="studio-revisions"),
    path("translations/<int:translation_id>/snapshot/", views.snapshot_revision, name="studio-snapshot"),
]
