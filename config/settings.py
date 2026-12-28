import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Minimal .env loader (no extra dependency): KEY=VALUE lines, existing env wins.
_env_file = BASE_DIR / ".env"
if _env_file.exists():
    for _line in _env_file.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))


def env(name, default=""):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return env(name, str(default)).lower() in {"1", "true", "yes", "on"}


SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-change-in-production-kannada-life")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",") if h.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "rest_framework",
    "apps.articles",
    "apps.editorial",
    "apps.subscriptions",
    "apps.ai_content",
]

MIDDLEWARE = [
    "apps.articles.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.articles.middleware.LanguagePrefixMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.articles.context.site_context",
            ],
        },
    },
]

# SQLite for local dev; set DATABASE_URL=postgres://... in production (handled by deployment layer / psycopg as needed)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
if env("DATABASE_URL", "").startswith("postgres"):
    import urllib.parse as _u

    _p = _u.urlparse(env("DATABASE_URL"))
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _p.path.lstrip("/"),
            "USER": _p.username or "",
            "PASSWORD": _p.password or "",
            "HOST": _p.hostname or "",
            "PORT": str(_p.port or 5432),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "kn"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/studio/login/"
LOGIN_REDIRECT_URL = "/studio/"
LOGOUT_REDIRECT_URL = "/kn/"

# --- kannada.life product config (set in .env, never hardcode real values) ---
SITE_URL = env("SITE_URL", "https://kannada.life").rstrip("/")
ADSENSE_PUBLISHER_ID = env("ADSENSE_PUBLISHER_ID", "")  # e.g. pub-XXXXXXXXXXXXXXXX
ADSENSE_SLOT_ID = env("ADSENSE_SLOT_ID", "")  # optional in-article ad unit slot; Auto Ads applies if blank
GA_MEASUREMENT_ID = env("GA_MEASUREMENT_ID", "")  # e.g. G-XXXXXXXXXX
GSC_VERIFICATION = env("GSC_VERIFICATION", "")
CONTACT_EMAIL = env("CONTACT_EMAIL", "news@kannada.life")
EMAIL_BACKEND = env("DJANGO_EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", CONTACT_EMAIL)
# SMTP (e.g. Gmail: host smtp.gmail.com, port 587, user = the Gmail address,
# password = a Google *App Password* — a normal account password will be rejected)
EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = int(env("EMAIL_PORT", "587") or 587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
SERVER_EMAIL = env("SERVER_EMAIL", DEFAULT_FROM_EMAIL)

# Static frontend (GitHub Pages) calling this backend cross-origin
CORS_ALLOWED_ORIGINS = [o.strip() for o in env("CORS_ALLOWED_ORIGINS", "https://kannada.life").split(",") if o.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in env("CSRF_TRUSTED_ORIGINS", "https://kannada.life,https://api.kannada.life").split(",") if o.strip()]
# Public base URL of this backend as seen by the static frontend (for form posts)
PUBLIC_BACKEND_URL = env("PUBLIC_BACKEND_URL", "https://api.kannada.life").rstrip("/")
# Free-form subscribe endpoint for the static (GitHub Pages) frontend.
# Default: FormSubmit AJAX to CONTACT_EMAIL — submissions land in that inbox
# (first submission triggers a one-time activation email to click).
# Override with SUBSCRIBE_FORM_ENDPOINT (e.g. a Formspree/Web3Forms URL) later.
SUBSCRIBE_FORM_ENDPOINT = env(
    "SUBSCRIBE_FORM_ENDPOINT", f"https://formsubmit.co/ajax/{CONTACT_EMAIL}"
).rstrip("/")
# Path prefix of the static export ("" at domain apex; "/kannada.life" on <user>.github.io/<repo>/)
STATIC_BASE_PATH = env("STATIC_BASE_PATH", "").rstrip("/")

# LLM (OpenAI-compatible) — optional. Without a key, AI Writer falls back to a
# clearly-marked template draft. It NEVER auto-publishes either way (apps/ai_content).
LLM_API_KEY = env("LLM_API_KEY", "") or env("OPENAI_API_KEY", "")
LLM_BASE_URL = env("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
LLM_MODEL = env("LLM_MODEL", "gpt-4o-mini")

CELERY_BROKER_URL = env("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_BROKER_URL", CELERY_BROKER_URL)
CELERY_BEAT_SCHEDULE = {
    "publish-due-hourly": {
        "task": "apps.articles.tasks.publish_due_task",
        "schedule": 3600.0,
    },
    "flag-outdated-weekly": {
        "task": "apps.articles.tasks.flag_outdated_task",
        "schedule": 604800.0,
    },
    "daily-research": {
        "task": "apps.articles.tasks.daily_research_task",
        "schedule": 86400.0,
    },
    "collect-karnataka-news": {
        "task": "apps.articles.tasks.collect_news_task",
        "schedule": 21600.0,  # every 6 hours; editor approves from the Studio queue
    },
}

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
