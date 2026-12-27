from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api import ArticleViewSet, CategoryViewSet, TranslationViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="api-categories")
router.register("translations", TranslationViewSet, basename="api-translations")
router.register("articles", ArticleViewSet, basename="api-articles")

urlpatterns = [path("", include(router.urls))]
