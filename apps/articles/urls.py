from django.urls import path

from . import views
from .feeds import LanguageFeed

urlpatterns = [
    path("", views.lang_home, name="home"),
    path("jobs/", views.jobs_view, name="jobs"),
    path("news/", views.news_view, name="news"),
    path("news/<slug:slug>/", views.update_view, name="update-detail"),
    path("search/", views.search_view, name="search"),
    path("subscribe/", views.subscribe_view, name="subscribe"),
    path("rss/", LanguageFeed(), name="rss"),
    # Static trust/help pages
    path("about/", lambda r, lang: views.static_view(r, lang, "about"), name="about"),
    path("contact/", lambda r, lang: views.static_view(r, lang, "contact"), name="contact"),
    path("privacy-policy/", lambda r, lang: views.static_view(r, lang, "privacy-policy"), name="privacy"),
    path("terms/", lambda r, lang: views.static_view(r, lang, "terms"), name="terms"),
    path("disclaimer/", lambda r, lang: views.static_view(r, lang, "disclaimer"), name="disclaimer"),
    path("editorial-policy/", lambda r, lang: views.static_view(r, lang, "editorial-policy"), name="editorial-policy"),
    path("help/", lambda r, lang: views.static_view(r, lang, "help"), name="help"),
    # Category slug OR article slug (disambiguated in view; seeds keep them disjoint)
    path("<slug:slug>/", views.slug_dispatch, name="slug"),
]
