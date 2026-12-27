from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import include, path, re_path

from apps.articles.views import ads_txt_view, news_sitemap_view, robots_view, sitemap_view, track_view
from apps.subscriptions.views import api_subscribe

LANG = r"(?P<lang>kn|en|hi)"

urlpatterns = [
    path("", lambda r: HttpResponseRedirect("/kn/")),
    path("health", lambda r: JsonResponse({"status": "ok", "service": "kannada.life"}), name="health"),
    path("health/", lambda r: JsonResponse({"status": "ok", "service": "kannada.life"})),
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap_view, name="sitemap"),
    path("news-sitemap.xml", news_sitemap_view, name="news-sitemap"),
    path("robots.txt", robots_view, name="robots"),
    path("ads.txt", ads_txt_view, name="ads-txt"),
    # Editorial Studio (staff only)
    path("studio/login/", auth_views.LoginView.as_view(template_name="studio/login.html"), name="studio-login"),
    path("studio/logout/", auth_views.LogoutView.as_view(next_page="/kn/"), name="studio-logout"),
    path("studio/", include("apps.editorial.urls")),
    # JSON subscribe for static (GitHub Pages) frontend -> this backend
    path("api/subscribe/", api_subscribe, name="api-subscribe"),
    path("api/track/", track_view, name="api-track"),
    # REST API (React dashboard talks here; public read endpoints are published-only)
    path("api/", include("apps.editorial.api_urls")),
    # Subscription confirm/unsubscribe/done under /<lang>/subscribe/...
    # (must precede the articles include, which would claim "subscribe" as a slug)
    re_path(rf"^{LANG}/subscribe/", include("apps.subscriptions.urls")),
    # Public multilingual site: /kn/… /en/… /hi/…
    re_path(rf"^{LANG}/", include("apps.articles.urls")),
]
