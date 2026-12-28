# kannada.life — Visitor Growth & Daily Karnataka News Plan

> Goal: visitors every day from Google Search + news freshness + returning subscribers.
> Rule: **Karnataka public-service news only** (schemes, jobs, education, weather/civic, farming, banking/digital) — every item rewritten in our words, linked to the official/publisher source, and attached to its evergreen guide. No copied articles, no crime/politics sensationalism.

## 1. How visitors actually arrive (priority order)

| Channel | Share target | How we win it |
|---|---|---|
| **Google Search (evergreen guides)** | ~60% | 20→100 guides answering "status / how to apply / last date" queries in Kannada + transliteration; daily-research queue picks topics from real queries |
| **Google Discover + News freshness** | ~20% | Dated updates on trending Karnataka topics (instalment released, exam notification, rain alert) pushed same-day; topical clusters around schemes/jobs |
| **Returning subscribers** | ~10% | Email alerts + deadline reminders; topic follows ("follow Gruha Lakshmi") |
| **WhatsApp sharing** | ~7% | Share-friendly checklists; WhatsApp Channel posts (approved text only) for big updates |
| **Shorts/Reels pointers** | ~3% | 30-sec "what changed + link in bio" clips for top 1–2 updates/week (phase 2) |

## 2. Daily Karnataka News System (built)

```
Every 6 hours: collector fetches 8 RSS topic feeds (Google News queries + PIB)
   → filters: Karnataka relevance · last 7 days · no old/evergreen spam · no crime/sensational · dedupe
   → Studio News Queue (pending, with matched guide guessed)
Editor (10–15 min, twice daily):
   → edits summary in own words → picks/confirms guide → Approve
Published update appears: /kn/news/<slug>/  +  banner on its guide  +  sitemap
Subscriber digest (daily batch): new updates + closing deadlines → email
```

**Timing rhythm (IST):** collector at 00/06/12/18h · editor sweep **8 a.m.** (overnight news) + **5 p.m.** (evening deadlines/announcements) · urgent items (exam dates, payment alerts, weather warnings) approved immediately when seen.

**Editor filter — approve only if ALL true:**
1. Karnataka public-service impact (money, job, exam, admission, weather/civic, farming, banking safety)
2. Traceable to an official source (or publisher reports one — link goes in the update)
3. It changes a date, amount, eligibility, or action for our readers — and links to a guide that explains the full process
Reject: pure politics, crime/courts, celebrity, old evergreen job ads, unverified WhatsApp claims.

**Update format (template):**
`Date · Headline (what changed, factual) · 3-line summary (who is affected, what to do) · Official link · Full guide → · Subscribe CTA`
Daily hub: `/kn/news/` reverse-chronological; updates older than 90 days merge into the guide.

## 3. Visitor-Growth Operating Loop (weekly)

| Day | Action |
|---|---|
| Daily | News sweeps (above) · approve 2–5 updates · reply to breaking scheme/job changes same day |
| Daily (auto) | `daily_research`: pageviews, zero-result searches, source failures, expiring jobs → TopicIdeas |
| Mon | Pick 3 topics from DailyReport + zero-result searches → draft (AI) → review |
| Wed | Publish 2 guides + EN/HI translations of top performers |
| Fri | Weekly digest email: top updates + deadlines closing next week |
| Monthly | Outdated sweep (`flag_outdated`), refresh top-10 pages for CTR, seasonal calendar pre-publish (CET, scholarships, instalments, results) |

## 4. Content Pillars Ranked by Visitor Potential

1. **Scheme status/instalment** (Gruha Lakshmi, PM-KISAN) — repeats every cycle, highest repeat visits
2. **Jobs & exams** (KPSC, KEA, Police, PDO) — deadline-driven, alert subscriptions convert best
3. **Education** (SSP, CET, results) — seasonal spikes, parent audience
4. **Certificates/services** (ration card, caste/income) — steady evergreen search
5. **Weather/agriculture advisories** — daily-habit content, district pages later (phase 2: district hubs)
6. **Banking/digital safety** (UPI, Aadhaar) — trust-building, shareable

## 5. Distribution Checklist (per approved news item)

- [ ] Update published + linked from guide + in sitemap (auto)
- [ ] Topic followers emailed in next digest (immediate for deadlines)
- [ ] WhatsApp Channel post (big items): 2-line summary + kannada.life link
- [ ] X/Twitter post: same text + link (phase 2 automation, manual till then)
- [ ] If guide facts changed → editor updates guide + bumps "last verified"

## 6. Metrics (review weekly in Studio Daily Report)

| Metric | Healthy direction |
|---|---|
| Search clicks/impressions (GSC) | Growing MoM; CTR falling on a page → retitle |
| News → guide click-through | ≥30% of update views click the guide |
| Subscriber adds per 1,000 visitors | Rising; deadline-reminder signups are gold |
| Returning visitor share | Rising = habit forming |
| Zero-result searches | Each one becomes a guide within 2 weeks |
| Indexed / published | ≥95% within 14 days |

## 7. 30–60–90 Day Milestones (targets, not guarantees)

- **30 days:** daily news habit running; 20 guides verified; EN/HI top-10 published; GSC submitting sitemap; first subscriber digest weekly
- **60 days:** 50 guides; jobs board with live notifications (structured dates); WhatsApp Channel live; Discover traffic appears on fresh updates
- **90 days:** 100 guides; district weather/advisory pages if data supports; AdSense optimized by pillar RPM; Shorts pointers for top updates

## 8. Safety & Quality Guardrails

- Headline/excerpt + link only from sources; our summary is original writing; no publisher images
- Every update shows source + date; corrections logged with dated notes
- No ads on thin/search pages; AdSense policy first (revocation kills the business)
- Never publish_private data, rumours, or forwarded claims without official confirmation

## 9. Commands

```powershell
python manage.py collect_news      # fetch Karnataka news -> Studio queue
python manage.py daily_research    # traffic + topic research report
python manage.py export_static     # rebuild GitHub Pages frontend after publishing
python manage.py apply_news_approvals   # content/news_approvals.json -> UpdatePosts (idempotent)
python manage.py export_news_queue      # pending queue -> content/news_queue.json
# Studio: /studio/news/  (approve edits) · /studio/ (daily report)
```

## 10. Daily automation (GitHub Actions, added 28 Dec 2026)

`.github/workflows/daily-news.yml` runs at **08:00 + 17:00 IST** (and on pushes
to content/templates/static/apps): rebuilds the DB from
`content/published_fixture.json`, applies `content/news_approvals.json`,
runs `collect_news` → commits `content/news_queue.json`, exports
`static_site/` and pushes it (which triggers the Pages deploy — never add
`[skip ci]`). **Nothing auto-publishes:** approve by editing
`content/news_approvals.json` (guide slug + rewritten summary + source URL),
commit, and the workflow publishes within minutes. Regenerate the fixture
after Studio edits: dump `articles.Category/Author/Article/ArticleTranslation/
SourceReference/UpdatePost` with natural foreign keys (stub user `admin`
must exist before `loaddata`).

**Subscribe (static frontend):** forms POST to FormSubmit
(`SUBSCRIBE_FORM_ENDPOINT`, default `https://formsubmit.co/ajax/<CONTACT_EMAIL>`)
with a classic no-JS fallback — the old `api.kannada.life` endpoint does not
exist in DNS. **One-time owner step:** submit the live form once and click the
activation email sent to the `news@kannada.life` inbox; submissions then land
in that inbox as the subscriber list. Override the env var to switch to
Formspree/Web3Forms later without code changes.
