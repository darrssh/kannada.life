# kannada.life — SEO Keyword Map & Indexing Playbook

Host: `https://news.kannada.life` (canonical). Languages: `/kn/` `/en/` `/hi/`.
Every row = one searchable intent. Primary keyword appears in title/H1/meta/FAQ (checked in Pass-2 audit).

| Slug | Primary keyword (KN) | Transliteration / English | Hindi | Intent |
|---|---|---|---|---|
| gruha-lakshmi-status | ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್ | Gruha Lakshmi payment status check | गृहलक्ष्मी स्थिति | Status check |
| seva-sindhu-apply | ಸೇವಾ ಸಿಂಧು ಅರ್ಜಿ | Seva Sindhu apply online / tracking | सेवा सिंधु आवेदन | How-to |
| new-ration-card | ಹೊಸ ರೇಷನ್ ಕಾರ್ಡ್ | new ration card apply Karnataka | नया राशन कार्ड | How-to |
| ration-card-name-correction | ರೇಷನ್ ಕಾರ್ಡ್ ಹೆಸರು ತಿದ್ದುಪಡಿ | ration card name correction | राशन कार्ड नाम सुधार | Correction |
| caste-income-certificate | ಜಾತಿ ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ | caste income certificate apply | जाति आय प्रमाण पत्र | How-to |
| pm-kisan-status | PM-KISAN ಸ್ಟೇಟಸ್ | PM Kisan payment status / e-KYC | PM-KISAN स्थिति | Status check |
| aadhaar-mobile-update | ಆಧಾರ್ ಮೊಬೈಲ್ ನಂಬರ್ ಅಪ್‌ಡೇಟ್ | Aadhaar mobile number update | आधार मोबाइल अपडेट | Update |
| karnataka-govt-job-notifications | ಕರ್ನಾಟಕ ಸರ್ಕಾರಿ ಉದ್ಯೋಗ | Karnataka govt jobs / notifications | कर्नाटक सरकारी नौकरी | Jobs hub |
| kpsc-apply | KPSC ಅರ್ಜಿ | KPSC apply online / last date | KPSC आवेदन | Apply |
| karnataka-pdo-recruitment | PDO ನೇಮಕಾತಿ | Karnataka PDO recruitment | PDO भर्ती | Jobs |
| karnataka-police-recruitment | ಪೊಲೀಸ್ ನೇಮಕಾತಿ | Karnataka police constable recruitment | पुलिस भर्ती | Jobs |
| karnataka-pu-lecturer-recruitment-2026 | PU Lecturer ನೇಮಕಾತಿ 2026 | PU lecturer recruitment last date | PU व्याख्याता भर्ती | Jobs (deadline) |
| ssp-scholarship-apply | SSP ವಿದ್ಯಾರ್ಥಿವೇತನ | SSP scholarship apply / last date | छात्रवृत्ति आवेदन | Apply |
| scholarship-renewal | ವಿದ್ಯಾರ್ಥಿವೇತನ ರಿನ್ಯೂ | SSP scholarship renewal / correction | छात्रवृत्ति नवीनीकरण | Renewal |
| kea-cet-counselling | KCET ಕೌನ್ಸೆಲಿಂಗ್ | KEA CET counselling dates | KCET काउंसलिंग | Process |
| compress-pdf-mobile | PDF ಸೈಜ್ ಕಡಿಮೆ | PDF compress on mobile | PDF साइज़ कम करें | Tool how-to |
| excel-to-pdf | Excel PDF ಆಗಿ | Excel to PDF converter | Excel PDF बनाएँ | Tool how-to |
| aadhaar-pdf-download | ಆಧಾರ್ PDF ಡೌನ್‌ಲೋಡ್ | Aadhaar PDF download myAadhaar | आधार PDF डाउनलोड | Download |
| digilocker-guide | DigiLocker ಬಳಸುವುದು | How to use DigiLocker | DigiLocker कैसे उपयोग करें | Guide |
| whatsapp-safety | WhatsApp ಸುರಕ್ಷತೆ | WhatsApp account safety / OTP fraud | WhatsApp सुरक्षा | Safety |
| upi-payment-failed | UPI ಪೇಮೆಂಟ್ ಫೇಲ್ | UPI payment failed money deducted | UPI भुगतान विफल | Troubleshooting |
| karnataka-student-free-bus-pass | ಉಚಿತ ವಿದ್ಯಾರ್ಥಿ ಬಸ್ ಪಾಸ್ | free student bus pass Karnataka | छात्र बस पास | Scheme info |

Plus news-update keywords (dated, Discover-targeted): PU Lecturer last date extended, KCET 2027 notification,
teacher exam postponed Feb 15 2027, free student bus pass 10.5 lakh beneficiaries, Gruha Lakshmi latest update.

## Technical checklist (Pass 1 — verified)
- [x] HTTPS live on news.kannada.life · [x] canonical self-referencing (https, news host)
- [x] hreflang only to *published* translations (fixed 2026-12-27) · [x] sitemap.xml with lastmod (29 articles + updates)
- [x] news-sitemap.xml for Google News · [x] robots.txt allows all, disallows /search/, /studio/, /admin/
- [x] Article + FAQ + BreadcrumbList + WebSite/SearchAction JSON-LD · [x] OG/Twitter image · [x] RSS per language
- [x] Internal links: every guide → category, 5 related, official source · [x] mobile-responsive, print styles

## On-page checklist (Pass 2 — verified)
- [x] Unique title/meta/H1 per page & language · [x] meta ≤160 chars (trimmed 2026-12-27)
- [x] Primary keyword in title, intro answer, steps, FAQ · [x] transliteration variants section per guide
- [x] Eligibility table on every guide · [x] 5–6 FAQs (FAQ schema) · [x] official source + verified date visible
- [ ] Content depth: guides currently ~300 counted words (+tables) — expand top 10 to 700+ with screenshots (sprint)
- [ ] Article images/screenshots (image-search traffic) — capture real portal screenshots per guide

## Indexing checklist (Pass 3 — needs account owner)
1. Search Console → Add property → **Domain/URL prefix `https://news.kannada.life`**
2. Submit `https://news.kannada.life/sitemap.xml` **and** `https://news.kannada.life/news-sitemap.xml`
3. URL Inspection → Request indexing for top 5: `/kn/gruha-lakshmi-status/`, `/kn/pm-kisan-status/`, `/kn/seva-sindhu-apply/`, `/kn/ssp-scholarship-apply/`, `/kn/news/`
4. Bing Webmaster Tools → submit same sitemap (Bing feeds ChatGPT/Copilot search)
5. Weekly: GSC Queries report → any query with impressions but no page = next article (daily_research does this automatically once GSC token is set)

## Realistic timeline (no guarantees)
New sites typically take days–weeks to be discovered/indexed after sitemap submission, and weeks–months to rank where govt portals + established Kannada sites compete. Levers that actually move ranking here: depth (screenshots, eligibility, district/status specifics), freshness (daily news updates), internal linking clusters, backlinks/shares (WhatsApp forwards in families/villages), and Search Console feedback loops.
