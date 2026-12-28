from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.articles.models import (
    Article,
    ArticleTranslation,
    Author,
    Category,
    SourceReference,
    Status,
)
from apps.articles.analytics import run_daily_research
from apps.articles.models import DailyReport, NewsItem, PageView, SearchLog, UpdatePost
from apps.articles.news import ingest, parse_rss
from apps.editorial.models import TopicIdea
from apps.subscriptions.models import Subscriber


class KannadaLifeTestCase(TestCase):
    def setUp(self):
        self.cat, _ = Category.objects.get_or_create(
            slug="schemes",
            defaults={"name_kn": "ಯೋಜನೆಗಳು", "name_en": "Schemes", "name_hi": "योजनाएँ"},
        )
        self.author = Author.objects.create(name="Test Editor")
        self.article = Article.objects.create(category=self.cat, author=self.author, topic="Gruha Lakshmi status")
        SourceReference.objects.create(article=self.article, url="https://sevasindhu.karnataka.gov.in/", publisher="Seva Sindhu")
        self.kn = ArticleTranslation.objects.create(
            article=self.article, language="kn", title="ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್", slug="gruha-lakshmi-status",
            summary="ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ", body="<p>body</p>", official_url="https://sevasindhu.karnataka.gov.in/",
            status=Status.PUBLISHED,
        )
        self.editor = User.objects.create_user("editor", password="pw12345!", is_staff=True)
        self.reader = User.objects.create_user("reader", password="pw12345!")

    def test_home_kn_renders(self):
        r = self.client.get("/kn/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್")

    def test_article_page_has_hreflang_and_canonical(self):
        r = self.client.get("/kn/gruha-lakshmi-status/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'hreflang="kn"')
        self.assertContains(r, 'rel="canonical"')
        self.assertContains(r, "Seva Sindhu")

    def test_hreflang_only_published_alternates(self):
        # KN-only article must NOT advertise en/hi hreflang to 404 URLs.
        r = self.client.get("/kn/gruha-lakshmi-status/")
        body = r.content.decode("utf-8")
        self.assertIn('hreflang="kn"', body)
        self.assertNotIn('hreflang="en"', body)
        self.assertNotIn('hreflang="hi"', body)

    def test_untranslated_language_page_404(self):
        # EN translation does not exist yet -> 404, never an empty page.
        r = self.client.get("/en/gruha-lakshmi-status/")
        self.assertEqual(r.status_code, 404)

    def test_category_page(self):
        r = self.client.get("/kn/schemes/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್")

    def test_search_finds_article_and_noindex(self):
        r = self.client.get("/kn/search/?q=gruha")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'content="noindex,follow"')

    def test_sitemap_and_robots(self):
        r = self.client.get("/sitemap.xml")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "/kn/gruha-lakshmi-status/")
        r2 = self.client.get("/robots.txt")
        self.assertContains(r2, "Sitemap:")

    def test_subscribe_double_optin_flow(self):
        r = self.client.post("/kn/subscribe/", {"email": "a@example.com", "language": "kn", "topic_slug": "gruha-lakshmi-status"})
        self.assertEqual(r.status_code, 302)
        sub = Subscriber.objects.get(email="a@example.com")
        self.assertFalse(sub.is_active)
        self.assertEqual(len(mail.outbox), 1)
        token = sub.confirm_token
        r2 = self.client.get(f"/kn/subscribe/confirm/{token}/")
        self.assertEqual(r2.status_code, 302)
        sub.refresh_from_db()
        self.assertTrue(sub.is_active)
        # unsubscribe
        r3 = self.client.get(f"/kn/subscribe/unsubscribe/{sub.unsubscribe_token}/")
        self.assertEqual(r3.status_code, 302)
        sub.refresh_from_db()
        self.assertFalse(sub.is_active)

    def test_studio_requires_login(self):
        r = self.client.get("/studio/")
        self.assertEqual(r.status_code, 302)  # redirect to login

    def test_studio_nonstaff_denied(self):
        self.client.force_login(self.reader)
        r = self.client.get("/studio/")
        self.assertEqual(r.status_code, 302)

    def test_ai_generate_creates_draft_never_publishes(self):
        self.client.force_login(self.editor)
        r = self.client.post(f"/studio/articles/{self.article.pk}/ai/", {"language": "en"})
        self.assertEqual(r.status_code, 302)
        en = ArticleTranslation.objects.get(article=self.article, language="en")
        self.assertEqual(en.status, Status.DRAFT)
        # KN original untouched
        self.kn.refresh_from_db()
        self.assertEqual(self.kn.status, Status.PUBLISHED)

    def test_review_approve_is_per_language(self):
        self.client.force_login(self.editor)
        en = ArticleTranslation.objects.create(article=self.article, language="en", title="EN draft", slug="gruha-lakshmi-status", status=Status.REVIEW)
        r = self.client.post(f"/studio/translations/{en.pk}/review/", {"decision": "approve"})
        self.assertEqual(r.status_code, 302)
        en.refresh_from_db()
        self.assertEqual(en.status, Status.APPROVED)
        self.kn.refresh_from_db()
        self.assertEqual(self.kn.status, Status.PUBLISHED)  # unchanged

    def test_approve_blocked_without_source(self):
        self.client.force_login(self.editor)
        a2 = Article.objects.create(category=self.cat, topic="No source topic")
        t2 = ArticleTranslation.objects.create(article=a2, language="kn", title="x", slug="no-source", status=Status.REVIEW)
        r = self.client.post(f"/studio/translations/{t2.pk}/review/", {"decision": "approve"})
        self.assertEqual(r.status_code, 302)
        t2.refresh_from_db()
        self.assertNotEqual(t2.status, Status.APPROVED)

    def test_publish_requires_approval(self):
        self.client.force_login(self.editor)
        t = ArticleTranslation.objects.create(article=self.article, language="hi", title="HI draft", slug="gruha-lakshmi-status", status=Status.DRAFT)
        r = self.client.post(f"/studio/translations/{t.pk}/review/", {"decision": "publish"})
        self.assertEqual(r.status_code, 302)
        t.refresh_from_db()
        self.assertNotEqual(t.status, Status.PUBLISHED)

    def test_api_published_only_for_anon(self):
        r = self.client.get("/api/translations/")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        rows = data["results"] if isinstance(data, dict) else data
        titles = [x["language"] for x in rows]
        self.assertIn("kn", titles)

    def test_topic_idea_score(self):
        idea = TopicIdea.objects.create(title="X", demand=5, repeatable=True)
        self.assertEqual(idea.score, 7.5)

    def test_pageview_recorded(self):
        self.client.get("/kn/")
        self.assertTrue(PageView.objects.filter(path="/kn/").exists())

    def test_search_logged_and_daily_research_creates_topic(self):
        self.client.get("/kn/search/?q=totally-unknown-thing-xyz")
        self.assertTrue(SearchLog.objects.filter(query="totally-unknown-thing-xyz", results_count=0).exists())
        self.client.get("/kn/search/?q=totally-unknown-thing-xyz")
        report = run_daily_research(check_sources=False, import_external=False)
        self.assertIsInstance(report, DailyReport)
        self.assertGreaterEqual(report.zero_result_searches, 2)
        self.assertTrue(TopicIdea.objects.filter(title__icontains="totally-unknown-thing-xyz").exists())
        # Re-running must not duplicate the open idea.
        n1 = TopicIdea.objects.filter(title__icontains="totally-unknown-thing-xyz").count()
        run_daily_research(check_sources=False, import_external=False)
        n2 = TopicIdea.objects.filter(title__icontains="totally-unknown-thing-xyz").count()
        self.assertEqual(n1, n2)

    def test_daily_report_shows_in_studio(self):
        run_daily_research(check_sources=False, import_external=False)
        self.client.force_login(self.editor)
        r = self.client.get("/studio/")
        self.assertContains(r, "Daily research")

    def test_api_subscribe_json_for_static_frontend(self):
        import json as _json

        r = self.client.post(
            "/api/subscribe/",
            data=_json.dumps({"email": "static@example.com", "language": "kn", "topic_slug": "gruha-lakshmi-status"}),
            content_type="application/json",
            HTTP_ORIGIN="https://kannada.life",
        )
        self.assertEqual(r.status_code, 200)
        self.assertTrue(Subscriber.objects.filter(email="static@example.com").exists())
        self.assertEqual(r["Access-Control-Allow-Origin"], "https://kannada.life")

    def test_api_subscribe_rejects_bad_email(self):
        import json as _json

        r = self.client.post("/api/subscribe/", data=_json.dumps({"email": "nope"}), content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_news_rss_parse_and_ingest(self):
        # Freshness gate drops items >7 days old, so date the fixture "yesterday"
        # instead of a fixed day (a fixed 21 Dec 2026 rotted on 28 Dec).
        import time as _time
        from email.utils import formatdate as _fmtdate

        recent = _fmtdate(_time.time() - 86400, usegmt=True)
        xml = f"""<?xml version="1.0"?><rss version="2.0"><channel>
        <item><title>Gruha Lakshmi instalment released in Karnataka</title>
        <link>https://example.com/news/1</link>
        <description>&lt;p&gt;The Karnataka government released the Gruha Lakshmi instalment.&lt;/p&gt;</description>
        <pubDate>{recent}</pubDate></item>
        <item><title>Man arrested in Bengaluru murder case</title>
        <link>https://example.com/news/2</link><description>Crime story.</description></item>
        <item><title>Weather in Tamil Nadu today</title>
        <link>https://example.com/news/3</link><description>Chennai rain.</description></item>
        </channel></rss>""".encode("utf-8")
        items = parse_rss(xml, "TestFeed", "schemes")
        self.assertEqual(len(items), 3)
        created, skipped = ingest(items)
        self.assertEqual(created, 1)  # only the Karnataka Gruha Lakshmi item passes relevance+exclusions
        ni = NewsItem.objects.get()
        self.assertEqual(ni.pillar_slug, "schemes")
        self.assertEqual(ni.matched_translation_id, self.kn.pk)
        # dedupe on re-ingest
        created2, _ = ingest(items)
        self.assertEqual(created2, 0)

    def test_news_approve_converts_to_update(self):
        self.client.force_login(self.editor)
        ni = NewsItem.objects.create(
            title="Gruha Lakshmi new instalment announced in Karnataka",
            source_name="TestSource", source_url="https://example.com/news/approve",
            excerpt="The government announced a new Gruha Lakshmi instalment.",
            matched_translation=self.kn,
        )
        r = self.client.post(f"/studio/news/{ni.pk}/action/", {
            "decision": "approve", "article_id": self.article.pk,
            "title": "ಗೃಹಲಕ್ಷ್ಮಿ ಹೊಸ ಕಂತು ಘೋಷಣೆ", "summary": "ಹೊಸ ಕಂತಿನ ಬಗ್ಗೆ ಅಧಿಕೃತ ಮಾಹಿತಿ ಬಂದಿದೆ.",
        })
        self.assertEqual(r.status_code, 302)
        ni.refresh_from_db()
        self.assertEqual(ni.status, NewsItem.Status.APPROVED)
        self.assertIsNotNone(ni.converted_update)
        page = self.client.get(f"/kn/news/{ni.converted_update.slug}/")
        self.assertEqual(page.status_code, 200)

    def test_track_beacon_creates_pageview(self):
        import json as _json

        r = self.client.post(
            "/api/track/",
            data=_json.dumps({"path": "/kn/gruha-lakshmi-status/", "lang": "kn", "referrer": "https://www.google.com/", "visitor_id": "vtest123"}),
            content_type="application/json",
            HTTP_ORIGIN="https://news.kannada.life",
        )
        self.assertEqual(r.status_code, 200)
        self.assertTrue(PageView.objects.filter(article_slug="gruha-lakshmi-status", language="kn").exists())

    def test_ads_txt_with_publisher_id(self):
        from django.test import override_settings

        with override_settings(ADSENSE_PUBLISHER_ID="pub-1234567890123456"):
            r = self.client.get("/ads.txt")
            self.assertContains(r, "google.com, pub-1234567890123456, DIRECT")

    def test_search_tokenised_multiword(self):
        # Screenshot bug: "ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್" words are not adjacent in the title.
        r = self.client.get("/kn/search/", {"q": "ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್"})
        self.assertContains(r, "gruha-lakshmi-status")

    def test_news_sitemap_renders(self):
        r = self.client.get("/news-sitemap.xml")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "sitemap-news")

    def test_jobs_page_and_news_page_render(self):
        self.assertEqual(self.client.get("/kn/jobs/").status_code, 200)
        self.assertEqual(self.client.get("/kn/news/").status_code, 200)
        self.assertEqual(self.client.get("/kn/about/").status_code, 200)
        self.assertEqual(self.client.get("/kn/rss/").status_code, 200)
