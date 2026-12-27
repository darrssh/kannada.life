# kannada.life — implementation

Multilingual (Kannada-first) publishing platform: government schemes, services, jobs, education
and digital how-to guides — with human-reviewed, AI-assisted editorial workflow.
Product plan: [`kannada.life.md`](./kannada.life.md).

## Surfaces

| Surface | URL | Stack |
|---|---|---|
| Public site (SEO, server-rendered) | `/kn/…` `/en/…` `/hi/…` | Django templates + custom CSS |
| Editorial Studio (staff) | `/studio/` | Django views (functional) + React app in `dashboard/` (API-driven queue view) |
| REST API | `/api/` | DRF (published-only for anon; staff see queues) |
| Django admin | `/admin/` | Django |

## Quick start (Windows / local)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --admin-user admin --admin-password admin12345
python manage.py runserver
```

- Site: <http://localhost:8000/kn/>
- Studio: <http://localhost:8000/studio/login/> — user `admin` / `admin12345` (**change in production**)
- React dashboard (optional): `cd dashboard && npm install && npm run dev` → <http://localhost:5173> (proxies `/api` + `/studio` to Django)

Tests:

```powershell
python manage.py test
```

## Docker (production-shaped)

```bash
cp .env.example .env   # fill DB/secret/Google/LLM values; set DJANGO_DEBUG=False
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_demo --admin-user admin --admin-password <strong-password>
```

Services: `web` (gunicorn), `worker`/`beat` (Celery: hourly `publish_due`, weekly `flag_outdated`),
`db` (Postgres 16), `redis`. Point `deployment/nginx/kannada.life.conf` at it, front with Cloudflare + TLS.

## Configuration (`.env`, see `.env.example`)

`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `SITE_URL`, `DATABASE_URL`, `CELERY_BROKER_URL`,
`ADSENSE_PUBLISHER_ID`, `GA_MEASUREMENT_ID`, `GSC_VERIFICATION`, `CONTACT_EMAIL`,
`LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL` (optional — without a key the AI Writer
falls back to a template draft; it **never** auto-publishes either way).

## Content & workflow invariants

- One `Article` = shared topic; each language is an `ArticleTranslation` with its **own status/approval**.
- Approval is **per-language**; approving KN never publishes EN/HI.
- Government categories can't be approved without ≥1 `SourceReference` (official URL).
- AI output always lands as `DRAFT`; publishing requires APPROVED + human click (or schedule via `publish_due`).
- Jobs carry structured dates; expired jobs disappear from public lists automatically.
- **Daily research & analytics** (`python manage.py daily_research`, Celery beat daily):
  first-party PageView/SearchLog summaries → `DailyReport` (shown in Studio) + auto TopicIdeas from
  zero-result searches, missing EN/HI translations for top-viewed guides, expiring jobs, and official-source
  failures. GSC/GA4 import runs only when `GSC_ACCESS_TOKEN` / `GA_ACCESS_TOKEN`+`GA_PROPERTY_ID` are set.
  It prepares the research queue — it never publishes, and traffic grows only as approved content gets indexed.
- News = dated `UpdatePost`s linked to evergreen guides (no scraped news).
- Subscriptions: double opt-in only, one-click unsubscribe, topic follows per article.

## Routes (public)

`/<lang>/` home · `/<lang>/jobs/` · `/<lang>/news/` + `/<lang>/news/<slug>/` ·
`/<lang>/<category-slug>/` category hubs · `/<lang>/<article-slug>/` guides ·
`/<lang>/search/?q=` (noindex) · `/<lang>/subscribe/` POST, `…/confirm/<token>/`, `…/unsubscribe/<token>/` ·
`/sitemap.xml` · `/robots.txt` · `/ads.txt` · `/<lang>/rss/` ·
trust pages: `about contact privacy-policy terms disclaimer editorial-policy help`.

## Seed content

`seed_demo` seeds 9 categories, the first 20 Kannada guides from the plan (§18.1) with official
sources and structured steps/documents/FAQs (published), EN/HI **draft** translations for the top
topics (review queue), and one news update. Idempotent — re-run safely. Edit/re-verify via Studio before relying on facts.

## Project layout

```
config/            settings, urls, celery
apps/articles/     models, public views, feeds, seed/publish/outdated commands, templates helpers
apps/editorial/    Studio views/forms, TopicIdea queue, DRF API
apps/subscriptions/ double opt-in subscriptions + topic follows
apps/ai_content/   AIJob + grounded draft service (LLM or template fallback, never publishes)
templates/         public/ + studio/
static/            css/js (checklist persistence progressive enhancement)
dashboard/         React + Vite Editorial Studio frontend (builds to dist/)
deployment/        Dockerfile, nginx conf, deploy script
docker-compose.yml web + celery worker/beat + postgres + redis
```
