"""Karnataka news sources for the daily collector.

Strategy: Google News topic RSS (queries tuned to our content pillars) +
PIB official RSS. We store headline + excerpt + source link only, and an
editor rewrites + approves before anything publishes (see NEWS-GROWTH-PLAN.md).
"""

import urllib.parse


def gnews(query):
    return "https://news.google.com/rss/search?q=" + urllib.parse.quote(query) + "&hl=en-IN&gl=IN&ceid=IN:en"


FEEDS = [
    {"name": "Google News — Karnataka govt", "url": gnews("Karnataka government scheme OR notification OR instalment"), "pillar": "schemes"},
    {"name": "Google News — Gruha Lakshmi", "url": gnews("Gruha Lakshmi Karnataka"), "pillar": "schemes"},
    {"name": "Google News — Jobs", "url": gnews("KPSC OR KEA OR Karnataka Police recruitment notification"), "pillar": "jobs"},
    {"name": "Google News — Education", "url": gnews("Karnataka scholarship OR KCET OR SSLC OR PUC result"), "pillar": "education"},
    {"name": "Google News — Weather/Civic", "url": gnews("Karnataka rain IMD alert OR Bengaluru weather OR metro"), "pillar": "news"},
    {"name": "Google News — Agriculture", "url": gnews("Karnataka farmer OR PM-KISAN instalment OR crop compensation"), "pillar": "agriculture"},
    {"name": "Google News — Banking/Digital", "url": gnews("Karnataka bank OR UPI OR Aadhaar notification"), "pillar": "banking"},
    {"name": "PIB (official)", "url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Reg=3", "pillar": "schemes"},
]

# Pillar guess by keyword (title + excerpt, lowercased)
PILLAR_KEYWORDS = {
    "schemes": ["scheme", "yojana", "gruha lakshmi", "instalment", "beneficiary", "pension", "ration"],
    "jobs": ["kpsc", "kea", "recruitment", "notification", "police constable", "pdo", "exam", "vacancy", "hiring", "apply online"],
    "education": ["scholarship", "cet", "sslc", "puc", "result", "admission", "counselling", "ssp", "nsp"],
    "agriculture": ["pm-kisan", "farmer", "crop", "rainfall compensation", "agriculture"],
    "banking": ["upi", "aadhaar", "bank", "payment failed", "digilocker"],
    "technology": ["whatsapp", "pdf", "online apply", "portal"],
    "health": ["ayushman", "hospital", "health scheme"],
    "services": ["seva sindhu", "certificate", "ration card"],
}

# Article match by keyword -> guide slug (published KN translation preferred)
ARTICLE_KEYWORDS = {
    "gruha-lakshmi-status": ["gruha lakshmi", "gruhalakshmi"],
    "pm-kisan-status": ["pm-kisan", "pm kisan"],
    "seva-sindhu-apply": ["seva sindhu"],
    "new-ration-card": ["ration card"],
    "ration-card-name-correction": ["ration card"],
    "caste-income-certificate": ["caste certificate", "income certificate"],
    "aadhaar-mobile-update": ["aadhaar"],
    "aadhaar-pdf-download": ["aadhaar"],
    "kpsc-apply": ["kpsc"],
    "karnataka-police-recruitment": ["police recruitment", "police constable", "ksfes", "fire fighter"],
    "karnataka-pdo-recruitment": ["pdo"],
    "ssp-scholarship-apply": ["scholarship", "ssp"],
    "scholarship-renewal": ["scholarship renewal"],
    "kea-cet-counselling": ["kcet", "cet counselling", "kea cet"],
    "upi-payment-failed": ["upi"],
    "digilocker-guide": ["digilocker"],
}

# Relevance gate: Karnataka connection required
KARNATAKA_WORDS = [
    "karnataka", "bengaluru", "bangalore", "mysuru", "mysore", "hubballi", "dharwad", "mangaluru",
    "belagavi", "kalaburagi", "davanagere", "ballari", "tumakuru", "shivamogga", "raichur", "bidar",
]

# Hard editorial exclusions (crime/sensational — not our public-service mission, AdSense risk)
EXCLUDE_WORDS = ["murder", "suicide", "rape", "arrested for", "blast kills", "sex scandal"]
