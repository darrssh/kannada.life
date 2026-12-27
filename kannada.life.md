# kannada.life — Complete Product Plan

> **Product:** kannada.life — a multilingual (Kannada-first) publishing platform for Karnataka government information, jobs, education, and digital how-to guides, built for high-intent search visitors.
> **Principle:** Automate the work, never automate trust. Human-reviewed, accurate information is the moat.
> **Status:** Planning blueprint — v1.0. Build order and open decisions in §17–§18.
> **Companion product:** DataFix (`datafix.kannada.life`) — independent product, cross-promoted only where relevant (§11).

---

## Table of Contents

1. [Vision, Positioning & Goals](#1-vision-positioning--goals)
2. [Target Visitors — Who We Serve](#2-target-visitors--who-we-serve)
3. [Visitor Intent Map — What People Come For](#3-visitor-intent-map--what-people-come-for)
4. [Product Scope — Everything the Product Contains](#4-product-scope--everything-the-product-contains)
5. [Information Architecture & Sitemap](#5-information-architecture--sitemap)
6. [Public Website — Page Anatomy](#6-public-website--page-anatomy)
7. [Content Strategy — Pillars, Types & Taxonomy](#7-content-strategy--pillars-types--taxonomy)
8. [News & Updates System](#8-news--updates-system)
9. [Subscription & Alerts (Subscribers)](#9-subscription--alerts-subscribers)
10. [Search — Internal Search, Google & Topic Discovery](#10-search--internal-search-google--topic-discovery)
11. [Multilingual Strategy (KN / EN / HI)](#11-multilingual-strategy-kn--en--hi)
12. [Editorial Studio — AI-Assisted Publishing Workflow](#12-editorial-studio--ai-assisted-publishing-workflow)
13. [Trust, Accuracy & Legal Compliance](#13-trust-accuracy--legal-compliance)
14. [Monetisation](#14-monetisation)
15. [Growth Loops & Visitor Acquisition](#15-growth-loops--visitor-acquisition)
16. [Technical Architecture & Data Model](#16-technical-architecture--data-model)
17. [Roadmap: MVP → V1 → V2 → V3](#17-roadmap-mvp--v1--v2--v3)
18. [Launch Plan & First Content Batch](#18-launch-plan--first-content-batch)
19. [Metrics, KPIs & Dashboards](#19-metrics-kpis--dashboards)
20. [Security, Deployment & Operations](#20-security-deployment--operations)
21. [Risks & Mitigations](#21-risks--mitigations)
22. [Open Decisions (Blockers Before Build)](#22-open-decisions-blockers-before-build)

---

## 1. Vision, Positioning & Goals

### 1.1 One-line vision

**The most trusted, easiest-to-follow Kannada website for getting things done with the government — schemes, certificates, jobs, scholarships, and everyday digital tasks — in Kannada first, with English and Hindi for everyone else.**

### 1.2 Problem

- Karnataka's ~65M+ Kannada speakers (plus Kannadiga diaspora) search Google in Kannada, transliterated Kannada ("Gruha Lakshmi status"), and English for government tasks.
- Official portals (Seva Sindhu, SSP, KEA, KPSC, ahara.karnataka.gov.in…) are functional but hard to navigate, often English-only, and silent on *how* to complete a task step-by-step.
- Most existing Kannada content is thin, copy-pasted, outdated, or ad-heavy with no source verification. Scheme dates, eligibility, and amounts change frequently — stale pages actively mislead citizens.
- There is no single trusted home that (a) explains in plain Kannada, (b) links/cites the official source for every fact, (c) shows when it was last verified, and (d) alerts subscribers when something changes.

### 1.3 Positioning

| Dimension | kannada.life | Typical competitor |
|---|---|---|
| Language | Kannada-first, native-quality EN/HI | English-only or auto-translated Kannada |
| Trust | Official source cited per fact, "last verified" date, reviewer named | No sources, no dates |
| Format | Step-by-step guides + checklists + FAQ + official links | Wall of text |
| Currency | Weekly outdated-content sweeps, UPDATE_REQUIRED state | Published once, stale forever |
| Monetisation | Non-intrusive AdSense (§14) | Pop-ups, forced redirects, fake download buttons |

### 1.4 Goals (12-month horizon)

| Goal | Target |
|---|---|
| Indexed, useful pages | 500+ (across languages, only genuinely published translations) |
| Organic search clicks | Steady month-on-month growth; measured via Search Console (§19) |
| Subscribers (alerts/newsletter) | Core retention asset — target set after MVP baseline |
| Returning-visitor share | Growing — repeat visits for status checks, job alerts, updates |
| Trust signals | 100% of govt articles carry source + verified date + reviewer |
| Revenue | AdSense Page RPM covering hosting + content costs, then profit |

### 1.5 North Star Metric

**Weekly Task Completions** — visitors who read a guide *and* take the next action (click official link, download checklist, subscribe to an alert, or return for a status update). Proxy metrics in §19. This prevents optimising for raw pageviews with thin content.

### 1.6 Non-goals (v1)

- No user-generated content, comments, or community forum (moderation/liability cost; revisit in V3).
- No scraped/republished news wire — news = dated, sourced *updates* to our own guides (§8).
- No application submission on behalf of users (we guide and link out; never collect Aadhaar/financial documents).
- No separate apps (iOS/Android) in v1 — mobile web / PWA-lite only.
- DataFix is **not** merged into this product (§11/§14).

---

## 2. Target Visitors — Who We Serve

| # | Persona | Who they are | Top tasks | Language | Device / context |
|---|---|---|---|---|---|
| P1 | Scheme beneficiary (often women, 30–55) | Gruha Lakshmi, widow/ladli pension, Shakti, Annabhagya users | Check payment status, fix rejected application, know next instalment date | Kannada (spoken style) | Mobile, low-end Android, intermittent data |
| P2 | Job seeker (18–30) | Students & graduates across Karnataka | KPSC/KEA/Police/PDO notifications, eligibility, apply dates, exam pattern | Kannada + English mix | Mobile-first, checks daily near deadlines |
| P3 | Student / parent | SSLC, PUC, CET, scholarship applicants | SSP/NSP scholarship, CET counselling, fee reimbursement | Kannada | Mobile; parent often searches on child's behalf |
| P4 | Farmer / rural family | PM-KISAN, crop compensation, land records seekers | Instalment status, e-KYC, PMFBY updates | Kannada, simple vocabulary | Mobile, voice-search heavy |
| P5 | Common citizen | Anyone needing a certificate/service | Ration card, caste/income cert, Seva Sindhu application, Aadhaar updates | Kannada | Mobile, one-time task, needs clarity fast |
| P6 | Kannadiga diaspora / non-Kannada resident | In Bengaluru, other states, abroad | Same tasks, English explanatory layer | English (some Hindi) | Desktop + mobile |
| P7 | Hindi-speaking resident of Karnataka | Migrant workers, North-Indian residents in-state | Scheme/job basics in Hindi | Hindi | Mobile |
| P8 | Returning subscriber | Subscribed for job/scheme alerts | "Any new notification?", "Is my scholarship renewed?" | KN/EN/HI by preference | Push/email/WhatsApp click → site |

### Design implications (non-negotiable)

1. **Mobile-first, low-bandwidth:** pages must load fast on 3G/low-end Android (targets §19/§16). Small images, lazy loading, minimal JS on public pages.
2. **Plain spoken Kannada:** simple sentences, local terms (e.g., "ಅರ್ಜಿ", "ಪಾವತಿ ಸ್ಥಿತಿ"), step numbers, screenshots with Kannada captions. Avoid literary/formal Kannada.
3. **Search-query-shaped titles:** match how people actually type — Kannada script *and* transliteration variants covered in body/FAQ (§10).
4. **Answers above the fold:** 2–3 line direct answer ("who can apply, where, last date") before the long guide.
5. **Accessible:** large tap targets, readable font size for older users, works with screen readers/broken images.

---

## 3. Visitor Intent Map — What People Come For

Every page maps to one primary intent. Intent decides format, CTA, and success metric.

| Intent cluster | Example queries | Page format | Primary CTA | Success signal |
|---|---|---|---|---|
| **Status check (transactional)** | "Gruha Lakshmi status", "PM-KISAN ಹಣ ಬಂತಾ" | Guide + official status link + "check now" box | Click official portal | Outbound click; return visits |
| **How-to / apply** | "ಹೊಸ ರೇಷನ್ ಕಾರ್ಡ್‌ಗೆ ಅರ್ಜಿ ಹೇಗೆ" | Step-by-step guide, documents checklist, fees, timeline | Checklist download / subscribe | Scroll depth, checklist action, alert signup |
| **Eligibility** | "ನಾನು ಈ ಯೋಜನೆಗೆ ಅರ್ಹನಾ?" | Eligibility table + self-check quiz (§6.4) | Eligibility check | Quiz completion |
| **Jobs / notifications** | "KPSC new notification 2026" | Notification article: dates, posts, eligibility, apply link | Job-alert subscription | Subscriber conversion |
| **Education / scholarship** | "SSP scholarship renew" | Deadline-led guide | Deadline alert subscription | Subscriber conversion |
| **News / update** | "Gruha Lakshmi 15th instalment date" | Dated update post linked to evergreen guide (§8) | Read full guide; follow topic | Return visit |
| **Troubleshooting** | "UPI payment failed money deducted" | Fix-it guide with ordered steps | Related guide chain | Internal-link clicks |
| **Navigational** | "Seva Sindhu official site" | Guide that ranks + correct official outbound link | Official link | Click-out (we *want* this) |

**Key insight:** We win by completing the task, not trapping the visitor. A correct outbound click to the official portal is a success event, not a bounce failure.

---

## 4. Product Scope — Everything the Product Contains

The product has **four surfaces** sharing one backend:

```
┌──────────────────────────────────────────────────────────────────┐
│  1. PUBLIC WEBSITE  kannada.life/{kn,en,hi}/…                     │
│     Guides · Jobs · News/Updates · Categories · Search · Tools   │
├──────────────────────────────────────────────────────────────────┤
│  2. SUBSCRIBER SYSTEM  (alerts, newsletter, topic follows)       │
│     Email · Web Push · WhatsApp Channel (opt-in) · RSS           │
├──────────────────────────────────────────────────────────────────┤
│  3. EDITORIAL STUDIO  (private, React dashboard, §12)            │
│     Research → AI draft → Translation → Review → Approve → Publish│
├──────────────────────────────────────────────────────────────────┤
│  4. GROWTH & REVENUE LAYER                                       │
│     SEO engine · Search Console/GA4 import · AdSense · Affiliate │
└──────────────────────────────────────────────────────────────────┘
        Shared: Django backend · PostgreSQL · Celery/Redis · S3 media
```

### 4.1 Public website features

- Multilingual homepages (KN default root behaviour §11) with search-first hero.
- Article/guide pages (server-rendered, SEO-complete, §6).
- Category hubs (§5) with curated ordering, not just date order.
- Jobs board section with structured notification cards (dates, posts, qualification, apply link) + filters (qualification, department, last-date).
- News/Updates hub (§8) — dated, sourced update posts linked to evergreen guides.
- Internal search (§10), related-content rails, breadcrumbs, FAQ accordions.
- Interactive on-page tools (§6.4): eligibility self-checks, document checklists (printable), deadline countdowns.
- Subscription forms: job alerts, scheme alerts, newsletter — per language (§9).
- Static trust pages: About, Contact, Editorial Policy, Privacy Policy, Terms, Disclaimer, Corrections Policy.
- RSS feeds per language/category; sitemap (§16).

### 4.2 Subscriber system features

- Preference centre: topics (jobs/schemes/education/tech), language, channel (email/push), district (phase 2).
- Double opt-in, one-click unsubscribe, frequency caps (no spam — trust asset).
- Transactional driver: deadline reminders (e.g., "KPSC application closes in 2 days") — the highest-value notification we send.

### 4.3 Editorial Studio features (§12)

Topic research queue, source collector, AI writer, translation workbench (KN↔EN↔HI side-by-side), review queue with per-language approval, scheduler/calendar, SEO manager, performance dashboard, audit log.

### 4.4 Growth & revenue features

- Search Console + GA4 data import → "what to publish/update next" recommendations.
- AdSense integration + `ads.txt` (§14), affiliate link management with disclosure.
- Internal-link suggestions (AI-assisted, human-approved).

---

## 5. Information Architecture & Sitemap

```
kannada.life/
├── /                     → language-aware entry (no forced redirect; §11)
├── /kn/  /en/  /hi/      → language homepages
│
├── ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು        /kn/schemes/          Government schemes
├── ಸರ್ಕಾರಿ ಸೇವೆಗಳು        /kn/services/         Certificates & Seva Sindhu services
├── ಉದ್ಯೋಗಗಳು              /kn/jobs/             Jobs & recruitment notifications
├── ಶಿಕ್ಷಣ                 /kn/education/        Scholarships, CET, admissions
├── ರೈತರಿಗೆ                /kn/agriculture/      Farmer schemes & updates
├── ಮಹಿಳೆ ಮತ್ತು ಮಕ್ಕಳು      /kn/women-child/      Women & child welfare
├── ಬ್ಯಾಂಕಿಂಗ್ ಮತ್ತು ಹಣಕಾಸು  /kn/banking/          Banking, UPI, payments
├── ಆರೋಗ್ಯ                 /kn/health/           Health schemes & services
├── ತಂತ್ರಜ್ಞಾನ             /kn/technology/       Digital how-tos (PDF, DigiLocker…)
├── ಸುದ್ದಿ ಮತ್ತು ಅಪ್‌ಡೇಟ್‌ಗಳು /kn/news/            News & updates (§8)
├── ಸಹಾಯ                   /kn/help/             Help/FAQ hub
│
├── [article]             /kn/gruha-lakshmi-status/
├── [job notification]    /kn/kpsc-notification-2026/
├── [news update]         /kn/news/gruha-lakshmi-instalment-15-date/
│
├── /kn/about/  /kn/contact/  /kn/privacy-policy/
├── /kn/terms/  /kn/disclaimer/  /kn/editorial-policy/
│
├── /search/  (noindex)   /subscribe/   /unsubscribe/
└── /sitemap.xml  /robots.txt  /rss.xml
```

**URL rules**

- One domain, language subdirectories `/kn/`, `/en/`, `/hi/` — distinct URLs per language (§11).
- **Same transliterated slug across languages** for a translated article (e.g. `/kn/gruha-lakshmi-status/`, `/en/gruha-lakshmi-status/`) — stable, shareable, simple hreflang pairing.
- Slugs are ASCII kebab-case, keyword-bearing, ≤ 60 chars. Never rename a published slug — redirect 301 if ever unavoidable.
- Categories use the same slug pattern in all languages.

### Homepage anatomy (per language)

1. **Header:** logo, category nav, language switcher (KN/EN/HI), search icon.
2. **Hero:** one-line promise in-language + **big search box** ("ಯೋಜನೆ, ಉದ್ಯೋಗ ಅಥವಾ ಸೇವೆ ಹುಡುಕಿ…") + popular-search chips.
3. **Urgent strip:** live deadlines (job last-dates, scholarship renewals) — max 3, dated.
4. **Popular guides:** scheme/status cards people search most this week.
5. **Latest updates:** newest news/update posts (§8) with date + source.
6. **Jobs this week:** notification cards with last-date badges.
7. **Categories grid:** browse by life-task (P1–P5 above).
8. **Alert signup band:** "ಯಾವುದೇ ಹೊಸ ಅಧಿಸೂಚನೆ ತಪ್ಪಿಸಬೇಡಿ" — email/phone opt-in per language.
9. **Trust band:** "ಪ್ರತಿ ಮಾಹಿತಿಗೂ ಅಧಿಕೃತ ಮೂಲ • ಕೊನೆಯ ಪರಿಶೀಲನೆ ದಿನಾಂಕ" + links to policies.
10. **Footer:** categories, policies, language links, copyright.

---

## 6. Public Website — Page Anatomy

### 6.1 Article page (the core unit — every guide follows this)

```
[ Breadcrumb: Home › Schemes › Gruha Lakshmi ]
[ H1: ಗೃಹಲಕ್ಷ್ಮಿ ಯೋಜನೆ ಸ್ಟೇಟಸ್ ಪರಿಶೀಲಿಸುವ ವಿಧಾನ ]
[ Direct answer box: who · where to check · official link · updated date ]
[ Byline: Author · Reviewed by · Last verified: 12 Nov 2026 · Next review ]
[ Job/aid bar (if applicable): Last date + Apply on official site → ]
[ ───────── AdSense (in-content, compliant placement) ───────── ]
[ Table of contents (sticky on desktop) ]
[ Body: intro answer → steps (numbered, screenshots) → eligibility table
        → documents needed → fees/timeline → common errors & fixes → FAQ ]
[ Sources box: official links with publisher + checked date ]
[ Related guides / next task ]
[ Alert signup: "ಗೃಹಲಕ್ಷ್ಮಿ ಅಪ್‌ಡೇಟ್‌ಗಳನ್ನು ಪಡೆಯಿರಿ" ]
[ Disclaimer + corrections note ]
```

### 6.2 Mandatory elements per article (§13 checklist enforced in CMS)

Direct-answer box · numbered steps · documents checklist · fees & timeline · official source links · FAQ (3–6 Qs) · last-verified date · reviewer · disclaimer. **An article cannot be approved with an empty source list.**

### 6.3 Job notification page anatomy

Post title + department · total posts · qualification · age limit · salary scale (if official) · important dates table (apply start/end, exam) · how to apply (official link button) · document list for application · alert signup ("deadline reminder"). Expired notifications auto-move to an "Expired" state and are noindexed/deprioritised after a grace period — dead job pages destroy trust and AdSense quality.

### 6.4 Interactive tools on pages (V1, client-side, disclaimed)

- **Eligibility self-check:** 3–6 yes/no questions → "likely eligible / check official criteria" (never a definitive ruling).
- **Document checklist:** tick-off list, printable/shareable summary.
- **Deadline countdown:** days remaining to apply (computed from stored dates).
- These run client-side with no personal data collected or stored. Every tool carries: "This is guidance only — confirm on the official portal."

### 6.5 News/update page anatomy (§8)

Date-stamped headline · 3-line summary · what changed · link to full evergreen guide · official source. Short by design; the guide is the depth.

### 6.6 Required SEO elements (enforced by template, §16)

Unique title/meta per language · one H1 · self-canonical · hreflang (kn/en/hi + x-default where sensible, only to *published* translations) · Open Graph/Twitter cards · Article + Breadcrumb JSON-LD · descriptive image alt text · internal links · visible "last updated".

---

## 7. Content Strategy — Pillars, Types & Taxonomy

### 7.1 Content pillars (categories)

| Pillar | Covers | Primary source of truth |
|---|---|---|
| Government schemes | Gruha Lakshmi, Shakti, Annabhagya, pensions, housing, Ladli Lakshmi-type state schemes | Dept. websites, GOs |
| Govt services | Ration card (new/correction), caste/income cert, Seva Sindhu, birth/death cert, Aadhaar services | Seva Sindhu, Ahara, UIDAI |
| Jobs | KPSC, KEA, Police, PDO, SSC, banking exams, Karnataka recruitment boards | Official notifications (PDF) |
| Education | SSP/NSP scholarships, CET counselling, admissions, fee reimbursement | SSP, NSP, KEA |
| Agriculture | PM-KISAN, e-KYC, crop insurance, compensation | PM-KISAN portal, agri dept |
| Women & child | Mother/child schemes, anganwadi, maternity benefits | WCD dept |
| Banking & finance | UPI failures, account basics, RBI-redressal how-tos | RBI, NPCI, banks |
| Health | Ayushman (PM-JAY), state health schemes, hospital empanelment | NHA, state health dept |
| Technology | PDF compress/convert, DigiLocker, WhatsApp safety, Android how-tos | Product docs, hands-on testing |
| News & updates | Dated developments on any of the above (§8) | Official releases only |

### 7.2 Content types

1. **Evergreen guides** — how-to/apply/status-check. The traffic backbone. Reviewed on a schedule (§13).
2. **Status trackers** — guide variant focused on "check your status/payment" with official link front and centre.
3. **Job notifications** — time-bound; structured dates; auto-expire.
4. **News/update posts** — short, dated, linked to the parent guide (§8).
5. **Listicles/comparisons** — e.g., "All Karnataka schemes for women in 2026" (hub content, carefully sourced). Use sparingly; every claim cited.
6. **FAQ blocks** — embedded in guides (structured data eligible), not standalone thin pages.
7. **Tool pages** — checklist/eligibility (§6.4) embedded in guides, not separate thin pages.

### 7.3 Taxonomy rules

- Every article: 1 primary category + up to 2 tags (tags are internal organisation, not indexable archives in v1).
- Every article links: 3–5 related guides (same pillar → adjacent pillar), 1 parent category, 1 related job/update if applicable.
- Empty/thin category archives are noindexed until they hold ≥ 3 useful articles.

### 7.4 Topic pipeline — "what to publish next" scoring

Editorial Studio scores candidate topics weekly from:

| Signal | Source |
|---|---|
| Search Console queries with impressions but no page / low CTR | GSC import (§10) |
| Official announcements (new GO, notification, portal change) | Source watch (§12) |
| Evergreen repeat intent (every instalment cycle, every scholarship season) | Editorial calendar |
| Trending queries | Google Trends (manual review) |
| Seasonal calendar | §18.2 (CET, scholarship renewal, instalment months) |

Score = demand × repeatability × source-clarity ÷ effort. Human editor picks; AI only proposes.

---

## 8. News & Updates System

**What "news" means here:** Not a newspaper. Not scraped headlines. Short, dated, official-source-backed **updates** that (a) inform subscribers fast, and (b) keep evergreen guides current.

### 8.1 How it works

```
Official development (GO / notification / instalment date / portal notice)
        │
        ▼
Update post created (date, headline, 3-line summary, official source)
        │
        ├──► Linked FROM the evergreen guide ( "Latest update: …" box )
        ├──► Linked TO the guide ( "Full guide →" )
        ├──► Pushed to topic subscribers (§9) — same day for deadlines
        └──► Guide flagged for editor review (facts may have changed)
```

### 8.2 Rules

- Every update cites the official source + date. No source, no publish.
- Updates never replace the guide — they point to it. The guide is edited and its "last verified" date bumped when facts change.
- Headline style: factual + dated ("ಗೃಹಲಕ್ಷ್ಮಿ 15ನೇ ಕಂತು: ಜಿಲ್ಲಾವಾರು ಪಾವತಿ ಪ್ರಾರಂಭ — ಅಧಿಕೃತ ಮಾಹಿತಿ"), never clickbait. AdSense + trust both punish this.
- Update posts are indexable (they carry real queries) but thin update *duplicates* are consolidated into the guide after 60–90 days (merge + redirect) to avoid bloat.
- Corrections to updates are logged visibly (§13).

### 8.3 News hub page

Reverse-chronological per language, filterable by pillar, each card showing date + pillar + one-line summary + link to full guide. Subscribers can follow a *topic* (e.g., "Gruha Lakshmi") rather than the whole hub.

---

## 9. Subscription & Alerts (Subscribers)

Subscriptions convert one-time search visitors into returning visitors — the retention engine and the highest-LTV audience for both traffic and revenue.

### 9.1 Subscription products

| Product | Trigger | Channel(s) | Frequency cap |
|---|---|---|---|
| Job alerts | New matching notification (qualification/department) | Email, Push, WhatsApp* | Max 1/day digest |
| Scheme alerts | Instalment/update on followed scheme (e.g., Gruha Lakshmi) | Email, Push | Only on real updates |
| Deadline reminders | Favourite job cycle / scholarship closes in ≤ 3 days | Email, Push, WhatsApp* | 2 per deadline |
| Weekly digest newsletter | Friday roundup: top updates + closing deadlines, per language | Email | 1/week |
| Topic follows | Any article "Follow updates" (§8) | Email/Push | On update only |

\* WhatsApp only via opt-in compliant channel (WhatsApp Business API / Channels); never scraped lists. Phase 2 if API cost/compliance not ready — email + push first.

### 9.2 Rules (trust-critical)

- Double opt-in; stored consent (timestamp, language, topics).
- One-click unsubscribe; preference centre to change topics/language — never force re-subscribe.
- No selling/sharing subscriber data. DPDP Act 2023 compliance (§13): purpose-limited, minimised, deletable on request.
- Every alert links to the guide/update on kannada.life (traffic loop) and names the official source.

### 9.3 Conversion surfaces

Article end ("ಯೋಜನೆಯ ಅಪ್‌ಡೇಟ್ ಪಡೆಯಿರಿ"), job pages ("ಅರ್ಜಿ ಕೊನೆಯ ದಿನಾಂಕದ ಮುನ್ನ ಎಚ್ಚರಿಕೆ"), homepage band, deadline countdowns. Forms: language preselected to page language; single field (email) MVP, phone optional phase 2.

---

## 10. Search — Internal Search, Google & Topic Discovery

### 10.1 Internal search (on-site)

- Search box in header + homepage hero; results page `/kn/search/?q=…` (**noindex, follow**).
- MVP: PostgreSQL full-text (Kannada + English tokenisation) over titles/body/FAQ. Phase 2: Meilisearch/Typesense if corpus or latency demands.
- **Search synonyms/transliteration:** map common romanised queries ("gruha lakshmi status", "ration card correction") to Kannada-script content and vice versa — our audience mixes scripts constantly.
- Zero-result page suggests popular guides + category browse (never a dead end).
- Log internal queries → feeds topic pipeline (§7.4). Zero-result queries are gold: they are tomorrow's articles.

### 10.2 Google/Bing discovery (where most traffic comes from)

- Server-rendered HTML, correct sitemaps, Search Console verification (§16).
- Titles/meta shaped to real queries: Kannada script primary; transliteration variants naturally in body/FAQ ("Gruha Lakshmi status check ಮಾಡುವುದು ಹೇಗೆ").
- FAQ + Article + Breadcrumb schema; images with descriptive alt (image-search traffic is real for certificate/document guides).
- Internal linking: every new guide links to/from ≥ 3 related pages within the same week of publishing.

### 10.3 Content discovery loop (weekly, automated data, human decisions)

```
Search Console queries ──► Editorial Studio "Opportunities" queue
Internal search logs   ──►   (impressions, zero-result, low-CTR pages)
Official source watch  ──►   scored backlog (§7.4) ──► editor picks topic
        ▲                                                        │
        └────────── performance review (§19) ◄── publish ────────┘
```

### 10.4 Performance targets for discovery

| Metric | Target |
|---|---|
| Pages indexed / published (quality pages) | ≥ 95% within 14 days of publish |
| Duplicate canonicals / missing hreflang (complete translations) | 0 |
| Broken internal links | 0 (weekly automated check) |
| Zero-result internal searches | Trending down; each becomes a topic |
| Mobile Lighthouse / LCP / INP / CLS | 90+ / ≤2.5s / ≤200ms / ≤0.1 |

(Treated as engineering targets, not ranking guarantees.)

---

## 11. Multilingual Strategy (KN / EN / HI)

Adopted from the technical blueprint, with additions:

- **URLs:** `kannada.life/kn/…`, `/en/…`, `/hi/…`; same slug per translation set. Root `/` shows a language-neutral entry/chooser or the Kannada homepage without a forced geo/IP redirect (Google guidance: no auto-redirect by assumed language). `<html lang>` correct per version; reciprocal hreflang to *published* versions only.
- **Not literal translation:** each version has its own title, meta, structure tweaks, and local terminology, and its **own approval** (§12). An unapproved translation simply doesn't exist publicly — no thin/empty language pages.
- **Rollout order:** Kannada originals first (our core audience + differentiation). English second (diaspora + Bengaluru; also de-risks AdSense review), Hindi third (scale). Expand per-language only after quality checks pass a sample review.
- **Terminology glossary:** shared EN↔KN↔HI glossary (scheme names, department names, document names) in Editorial Studio so translations stay consistent. Scheme proper nouns stay in common usage form (e.g., "ಗೃಹಲಕ್ಷ್ಮಿ / Gruha Lakshmi").
- **Reviewer competence:** a translation is approved only by someone competent in that language; MT/AI drafts are inputs, never auto-published (§12/§13).

---

## 12. Editorial Studio — AI-Assisted Publishing Workflow

Private React dashboard (Django REST API backend) used by the editorial team. Pipeline:

```
Topic Research → Source Collection → Fact Extraction → AI Draft (KN)
→ Translation (EN/HI) → SEO Prep → Human Review (per language)
→ Approve → Schedule → Publish (Celery) → Monitor & Update
```

### 12.1 Dashboard modules

| Module | Purpose |
|---|---|
| Dashboard | Publishing overview, deadlines today, UPDATE_REQUIRED queue |
| Topic Research | GSC/internal-search opportunities, official-announcement watch (§7.4) |
| Sources | SourceURL registry per article: publisher, URL, published/checked dates, GO number |
| AI Writer | Generate structured draft (title options, intro answer, steps, tables, FAQ) from *extracted facts + sources only* |
| Translations | KN/EN/HI side-by-side workbench, glossary-aware |
| Review Queue | Per-language approve / request-changes with comments; reviewer identity logged |
| Scheduler | Calendar; Celery publishes at set time; sitemap/cache invalidation on publish |
| SEO Manager | Meta/hreflang/canonical/schema checks, internal-link suggestions, broken-link report |
| Performance | Indexed %, GSC clicks/impressions, subscribers, RPM per article (§19) |

### 12.2 Editorial states

`IDEA → RESEARCH → DRAFT → TRANSLATION → REVIEW → REVISION → APPROVED → SCHEDULED → PUBLISHED`, plus `UPDATE_REQUIRED` (post-publish staleness flag) and `EXPIRED` (jobs). **Approval is per-language.** Audit log on every transition.

### 12.3 AI rules (enforced in system prompts + UI gates)

- Never invent notifications, dates, amounts, eligibility, or statistics. Drafts must attach a source to every factual claim; uncited claims are flagged and block "ready for review".
- Official sources outrank blogs/social; AI may not rewrite a competitor's article as "original".
- No fabricated authors, credentials, or personal experience. Byline = real assigned author; reviewer named separately.
- Sensitive categories (government benefits, finance, health, legal) **never auto-publish** — human approval per language, always.
- Preserve all revisions (ArticleRevision); diff view for reviewers.
- Interchangeable LLM provider behind an internal interface (no lock-in).

### 12.4 Automation schedule

| Task | Automation |
|---|---|
| Topic suggestions | Daily (GSC import + source watch) |
| Source collection / fact extraction | On demand + on source-change alerts |
| Draft / translation generation | On demand (translation after KN draft approval) |
| SEO checks, internal-link suggestions | Automatic on save |
| Broken-link & outdated-content sweeps | Weekly |
| Sitemap regeneration | On publish |
| GSC/GA performance import | Daily |
| **Actual publishing** | **Human approval required — no exceptions** |

---

## 13. Trust, Accuracy & Legal Compliance

This is the product's core risk surface. Rules:

### 13.1 Source & verification standard

- Every government factual article: ≥ 1 official source URL stored (publisher, URL, source date, checked date, GO/notification no. where applicable), author + reviewer, next-review date.
- Review cadence: jobs — at deadline; schemes/status — monthly or on source change; evergreen tech — quarterly. Overdue → `UPDATE_REQUIRED`, demoted from homepage rails until re-verified.
- Visible corrections: edits that change facts add a "Updated DD MMM YYYY: …" note. No silent fact changes.

### 13.2 Mandatory disclaimers (template-enforced)

- "kannada.life is an independent information website and is not affiliated with the Government of Karnataka or Government of India. Always confirm on the official portal."
- Eligibility tools (§6.4): guidance only, not a determination.
- Dates/amounts subject to change; official notification prevails.

### 13.3 Legal/privacy

- **DPDP Act 2023 (India):** lawful consent for subscriptions, data minimisation (email + topics/language only), access/deletion on request, no sale of data, breach readiness.
- **Copyright:** original writing only; screenshots minimal/fair-use with captions; no republication of news-agency text/photos. Credit official content appropriately.
- **AdSense policy:** original useful content, clear navigation, no ads on login/thin/dashboard pages, no misleading placement (§14).
- **No sensitive collection:** never ask for Aadhaar, bank, or document uploads anywhere (forms abuse + liability).

---

## 14. Monetisation

### 14.1 Google AdSense (primary, v1)

- Add kannada.life as a site in the **existing** AdSense account; complete verification + site review. Separate site entry for `datafix.kannada.life` (approval does not transfer).
- `ads.txt` maintained; publisher ID via env/config, never hardcoded per page.
- Placements (template-managed, mobile-safe): in-content after intro answer, mid-article, end-of-article before related guides. Never adjacent to download/apply buttons in a misleading way; never on dashboard, login, search-result, or thin pages.
- Enable Auto Ads post-approval with exclusions for tools/search pages. Monitor policy centre weekly; RPM by pillar/language in dashboard (§19).

### 14.2 Other revenue (phase 2+, only where it doesn't hurt trust)

- **Affiliate (disclosed):** books/courses for KPSC/CET aspirants, DigiLocker-adjacent services — only genuinely useful, clearly labelled, never on govt-status pages (conflict optics).
- **DataFix cross-promotion:** contextual links from tech guides (PDF tools etc.) to `datafix.kannada.life` tools where the task genuinely matches (§4 companion note). Independent branding, independent AdSense site, no forced interlinking.

### 14.3 What we will NOT do

No pop-ups/redirects, no fake download buttons, no paid placement of government links, no sale of subscriber data, no advertorials posing as guides.

---

## 15. Growth Loops & Visitor Acquisition

| Loop | Mechanism |
|---|---|
| **Search loop** | Guide ranks → GSC data → improve/update guide + publish adjacent topics → more internal links → stronger pillar hubs (§10) |
| **Update loop** | Official change → update post → subscriber push → return visit → guide re-verified → freshness signal (§8) |
| **Deadline loop** | Job/scholarship page → deadline-reminder signup → reminder visit → related guide clicks → more subscriptions (§9) |
| **Share loop** | Checklist/eligibility tools are screenshot/share-friendly (WhatsApp forwards in families/villages are a primary discovery channel for P1/P4) — share buttons use native share API, no dark patterns |
| **Seasonal loop** | Editorial calendar (§18.2): instalment cycles, CET, scholarship renewal, exam seasons — pages pre-published *before* peak queries |
| **Language loop** | KN guide proves demand (GSC) → EN/HI version captures adjacent audience → hreflang cluster strengthens all versions |

**Channels ranked by expected ROI:** (1) Google Search, (2) return/subscriber visits, (3) WhatsApp sharing & channels (opt-in), (4) YouTube Shorts/Reels pointers to guides (phase 2, only if capacity — pointer content, not a second product), (5) Pinterest/images (minor), (6) paid ads (only for subscriber acquisition tests post-PMF, with strict CAC ceiling vs AdSense LTV).

---

## 16. Technical Architecture & Data Model

*(Consolidates the provided blueprint; unchanged in its core recommendation.)*

**Recommendation:** Django owns content, workflow, users, API. Server-rendered public pages for SEO; React only for the private Editorial Studio.

### 16.1 Stack

| Component | Choice | Purpose |
|---|---|---|
| Backend / API | Django 6.x + DRF | Content, workflow, auth, API |
| Public frontend | Django templates + Tailwind CSS | SEO-friendly server-rendered pages |
| Dashboard | React + Vite | Editorial Studio |
| Database | PostgreSQL | Articles, translations, users, revisions |
| Background tasks | Celery + Redis | Scheduling, imports, sweeps |
| Editor | TipTap or CKEditor | Rich text (HTML sanitised on save; no raw AI HTML execution) |
| Media | S3-compatible storage | Images/thumbnails |
| Serving | Nginx + Gunicorn, Cloudflare CDN | HTTPS, caching, protection |
| Analytics | GA4 + Search Console API | Traffic & search data |
| Internal search | Postgres FTS (MVP) → Meilisearch (phase 2) | §10.1 |

### 16.2 Project structure (from blueprint)

```
kannada-life/
├── backend/            config/, apps/ (accounts, articles, translations,
│                       categories, authors, editorial, ai_content, seo,
│                       media_library, analytics, advertisements,
│                       notifications/subscriptions), templates/, static/
├── dashboard/          React + Vite (components, pages, editor, research…)
├── deployment/         nginx/, docker/, scripts/
├── requirements/  .env.example  README.md
```

### 16.3 Core models

| Model | Key fields |
|---|---|
| Article | topic identity, category, author, status, primary pillar |
| ArticleTranslation | article FK, language (kn/en/hi), title, slug, meta, body, **own status/approval** |
| ArticleRevision | translation FK, snapshot, author, change note |
| Category / Tag | names per language, slug |
| Author | name, bio, credentials (real only) |
| SourceReference | article FK, URL, publisher, published date, checked date, GO no. |
| EditorialReview | translation FK, reviewer, decision, feedback, per-language |
| SEOData | meta title/desc, canonical, OG (generated + overridable) |
| MediaAsset | file, alt text per language, attribution |
| JobPosting (structured) | department, posts, qualification, dates, official apply URL, expiry |
| UpdatePost | date, headline, summary, source, FK to parent Article |
| Subscriber / Subscription | email, language, topics, channels, consent timestamps, status |
| PublishingSchedule | translation FK, publish_at |
| AIJob | task type, provider/model, input refs, output, status, cost |
| AuditLog | actor, action, object, timestamp |

**Key design decision:** an Article holds the shared identity; each language is a separate ArticleTranslation with its own slug/meta/body/approval. Jobs carry structured date fields (not just body text) so countdowns, expiry, filters, and deadline alerts compute correctly.

### 16.4 Technical SEO implementation

Dynamic XML sitemaps (articles, jobs-active, updates, categories-with-content; sitemap index) · robots.txt · canonicals · hreflang · Article/Breadcrumb/FAQ JSON-LD · RSS per language/pillar · 404/redirect hygiene · image optimisation (resize/WebP/lazy) · Search Console domain verification · `Last-Modified` correctness.

---

## 17. Roadmap: MVP → V1 → V2 → V3

| Phase | Scope | Exit criteria |
|---|---|---|
| **Phase 0 — Audit (before any build)** | Inspect current kannada.life + datafix.kannada.life frontend/backend/hosting/DNS/SSL; confirm GA/Search Console/AdSense state (§22) | Written audit; go/no-go on stack assumptions; no overwrite of live site without plan |
| **M1 — Foundations (Wk 1)** | Django backend, Postgres, auth + roles (Owner/Editor/Writer/Reviewer), Article/Translation models, Docker/deploy skeleton | Local + staging deploy; login + 2FA works |
| **M2 — Public MVP (Wk 2)** | Templates: home, category, article, job page; Tailwind; articles in KN; internal search v1; sitemap/robots | 20 KN articles (§18) live on staging, Lighthouse targets met |
| **M3 — Multilingual + SEO (Wk 3)** | EN/HI templates, hreflang/canonical/schema, RSS, GSC verification, first EN/HI batches (§18) | Translation pairing verified; no thin language pages indexed |
| **M4 — Editorial Studio + AI (Wk 4)** | React dashboard, review queue (per-language), AI writer w/ source-gating, scheduler, Celery publishing, audit log | AI cannot publish without approval (tested); schedule publish works |
| **M5 — Subscriptions + News (Wk 5)** | Updates system (§8), email subscriptions + preference centre, deadline reminders, newsletter v1 | Double opt-in + unsubscribe end-to-end tested |
| **M6 — Monetisation & Launch (Wk 5–6)** | AdSense site verification/review, ads.txt, placements; GA4; hardening, backups, security review | AdSense ready; Definition of Done (§17.1) |
| **V1 (post-launch)** | Eligibility/checklist tools (§6.4), jobs filters, GSC-driven topic queue automation, EN/HI to parity on top-50 KN pages | Tools live on top guides; queue drives weekly publishing |
| **V2** | Meilisearch if needed, WhatsApp alerts (compliant API), push notifications, district preferences, affiliate (disclosed) | Retention metrics trending up (§19) |
| **V3** | PWA install, YouTube pointer content, comments with moderation (only if community demand proven), expanded Hindi/English originals (not only translations) | Reassessed against metrics |

### 17.1 Definition of Done (launch)

- [ ] Homepages + article pages server-rendered in KN (+ EN/HI where published), mobile targets met
- [ ] Translation relationships + hreflang correct; unapproved translations not public
- [ ] Editors can research → draft → translate → review → approve → schedule → publish, with audit log
- [ ] AI cannot publish; factual claims source-gated
- [ ] Sitemaps auto-update; GSC verified; GA4 firing
- [ ] AdSense verification submitted; ads.txt correct; no policy-violating placements
- [ ] Subscription double opt-in/unsubscribe/deletion works; DPDP basics in place
- [ ] Backups restore-tested; security checklist (§20) passed
- [ ] First 20 KN articles (§18) published, sourced, reviewed; EN/HI first batch in flight

---

## 18. Launch Plan & First Content Batch

### 18.1 First 20 articles (from blueprint; publish KN first, then reviewed EN/HI)

**Batch 1 — Government information:** ① ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್ ② Seva Sindhu application ③ New ration card ④ Ration-card name correction ⑤ Caste & income certificate ⑥ PM-KISAN status ⑦ Aadhaar mobile-number update

**Batch 2 — Jobs & education:** ⑧ Karnataka govt job notifications — where to look ⑨ KPSC application ⑩ PDO recruitment ⑪ Police recruitment ⑫ SSP scholarship application ⑬ Scholarship renewal ⑭ KEA CET counselling

**Batch 3 — Technology & digital services:** ⑮ Compress PDF on mobile ⑯ Excel → PDF ⑰ Aadhaar PDF download ⑱ DigiLocker ⑲ WhatsApp account safety ⑳ UPI payment failed — what to do

Batch 2 of content (next 20, immediately after launch, by §7.4 scoring): Gruha Lakshmi eligibility/KYC correction, Shakti bus pass, Annabhagya/rice quantity updates, widow pension status, land records (Bhoomi) basics, PM-KISAN e-KYC, SSC/banking exam calendars, SSLC/PUC results & next steps, NSP renewal, Ayushman card application, PAN correction, voter ID services.

**Translation pacing:** 20 KN → 10 EN + 10 HI (top demand) → parity on top-50 after quality sample review. Never ship 60 pages day one.

### 18.2 Seasonal editorial calendar (pre-plan topics each quarter)

| Window | Recurring demand |
|---|---|
| Monthly | Gruha Lakshmi / PM-KISAN instalment & status cycles |
| Jan–Mar | SSLC/PUC exams & results; scholarship renewals |
| Apr–Jun | CET counselling; admissions; summer job notifications |
| Year-round | Seva Sindhu services, ration-card corrections, certificates |

### 18.3 Launch checklist (public)

DNS/SSL final · GSC domain property + sitemap submitted · GA4 with consent handling · AdSense site submitted · robots/sitemap live · 404 page on-brand with search · About/Editorial/Privacy/Terms/Disclaimer pages in KN/EN/HI · contact email monitored · backup verified.

---

## 19. Metrics, KPIs & Dashboards

**Weekly editorial review (30 min):** opportunities queue, UPDATE_REQUIRED list, deadline risks.
**Monthly growth review:** full funnel below.

| Metric | Source | What it tells us / action |
|---|---|---|
| Published & indexed articles | CMS + GSC | Production vs discovery gap → fix sitemap/internal links |
| Search impressions / clicks / CTR / avg position | GSC | Keyword wins & decaying pages → update or retitle |
| Internal zero-result searches | On-site logs | New topic backlog (§10) |
| Weekly Task Completions (North Star) | Outbound official clicks + checklist actions + signups (§1.5) | Are we actually helping? |
| Page views by pillar/language | GA4 | Where demand concentrates |
| New / returning visitors | GA4 | Retention health |
| Subscribers by topic/language; alert CTR; unsubscribe rate | Subscriber system | List quality; unsubscribe > threshold = alert relevance problem |
| Page RPM, earnings by pillar/language | AdSense | Monetisation mix; thin pillars get content investment or deprioritised |
| UPDATE_REQUIRED ageing; broken links | CMS sweeps | Trust operations (§13) |
| Mobile performance (field LCP/INP/CLS) | GA4/CrUX | §10.4 targets |

**Guardrail metrics:** AdSense policy warnings (must be 0), correction turnaround, % govt articles with in-date verification (target 100%).

---

## 20. Security, Deployment & Operations

```
Internet → Cloudflare → Nginx (HTTPS) → Django (Gunicorn) public + API
                                      → React Studio (auth-gated)
              PostgreSQL · Redis · Celery workers · S3 media · LLM API (env secrets)
```

- **Auth:** Django + DRF/JWT for dashboard; roles Owner/Editor/Writer/Reviewer; mandatory 2FA for admins; secure cookies, CSRF on.
- **Secrets:** all keys in env/secret manager; DB/API rate-limited; AI-generated HTML sanitised (no script execution); upload validation on media.
- **Environments:** dev / staging / prod separated; staging mirrors prod config.
- **Backups:** automated DB + media backups, **restore tested** before launch and quarterly.
- **Ops cadence:** weekly broken-link + outdated sweeps (automated, editor-reviewed); monthly security/dependency updates; uptime monitoring.
- **Scale path:** single-server Django+Gunicorn+Postgres is sufficient for v1; no Kubernetes/microservices until traffic proves need.

---

## 21. Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Stale/wrong govt information | Trust collapse, user harm | §13 source+review-date+UPDATE_REQUIRED system; never publish unsourced facts |
| AI hallucination in drafts/translations | Wrong dates/eligibility | Source-gated generation, per-language human approval, revision history (§12.3) |
| AdSense rejection/policy strike | Revenue loss | Original content bar, compliant placements, policy-centre monitoring (§14) |
| Thin auto-translated pages | SEO + quality penalty | Publish only reviewed translations; staged EN/HI rollout (§11) |
| Deadline/job pages lingering expired | Trust + indexing harm | Structured expiry + auto-deprioritise (§6.3, §16.3) |
| Subscriber spam complaints | Deliverability + DPDP risk | Double opt-in, caps, one-click unsubscribe (§9.2) |
| Overwriting live site/datafix during rebuild | Outage/data loss | Phase 0 audit first (§17/§22); staging-first; backups |
| Single-editor bottleneck | Publishing stalls | Roles + review queues; AI drafts cut drafting time, not review |

---

## 22. Open Decisions (Blockers Before Build)

Resolve in Phase 0 audit — do not assume:

1. **Current kannada.life state:** live frontend? CMS? hosting? traffic? Any existing articles worth migrating?
2. **datafix.kannada.life state:** stack, traffic, AdSense site status (affects cross-promo plan only; product stays independent).
3. **Infrastructure:** domain registrar/DNS access, server/VPS or cloud choice, budget for hosting + S3 + LLM API.
4. **Google accounts:** existing GA4 property? Search Console domain property? AdSense account + pub ID + any prior policy issues?
5. **People:** who is KN author, KN reviewer, EN reviewer, HI reviewer? Names/credentials for bylines must be real (§12.3).
6. **LLM provider + budget:** which API, monthly cap, data-retention terms acceptable for source material?
7. **Alert channels v1:** email-only at launch OK? WhatsApp Business API appetite/cost? Push (PWA) in scope for V1?
8. **Legal:** who owns Privacy/Terms/Disclaimer sign-off; grievance/contact email for DPDP?

---

## Appendix A — Editorial Policy (public summary, publish on site)

kannada.life publishes original, human-reviewed guidance in Kannada, English, and Hindi. Every government-related claim is linked to its official source with a visible last-verified date. AI tools assist research and drafting; a named human editor reviews and approves every published version, per language. We correct errors promptly via dated update notes. We are independent and not affiliated with any government body; always confirm details on official portals.

## Appendix B — Glossary (seed, maintain in Studio)

Scheme/department/document names in KN script + common romanisation + EN + HI (e.g., ಗೃಹಲಕ್ಷ್ಮಿ ಯೋಜನೆ / Gruha Lakshmi Yojane / गृहलक्ष्मी योजना) — governs AI translations and glossary-aware workbench (§11).

---

*End of plan. Next step: Phase 0 audit (§22), then M1.*
