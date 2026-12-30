"""Karnataka news sources for the daily collector.

Strategy: Google News topic RSS (queries tuned to our content pillars) +
PIB official RSS. We store headline + excerpt + source link only, and an
editor rewrites + approves before anything publishes (see NEWS-GROWTH-PLAN.md).
"""

import urllib.parse


def gnews(query):
    return "https://news.google.com/rss/search?q=" + urllib.parse.quote(query) + "&hl=en-IN&gl=IN&ceid=IN:en"


FEEDS = [
    # Kannada outlets with working RSS (verified 2026-12-30): TV9 Kannada WordPress
    # feed (60 items) and Asianet Kannada RSS (latest-first; relevance filter
    # drops sports/cinema/crime). Prajavani/Vijay Karnataka/Kannada Prabha/
    # Daijiworld/News18 Kannada RSS endpoints returned 404/non-XML — not used.
    {"name": "TV9 Kannada", "url": "https://tv9kannada.com/feed/", "pillar": "news"},
    {"name": "Asianet Kannada", "url": "https://kannada.asianetnews.com/rss", "pillar": "news"},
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
    "jobs": ["kpsc", "kea", "ksp", "ksrp", "recruitment", "notification", "police constable", "pdo", "exam", "vacancy", "hiring", "apply online"],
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
    "karnataka-police-recruitment": ["police recruitment", "police constable", "ksfes", "fire fighter", "ksp pst", "ksrp"],
    "karnataka-pdo-recruitment": ["pdo"],
    "ssp-scholarship-apply": ["scholarship", "ssp"],
    "scholarship-renewal": ["scholarship renewal"],
    "kea-cet-counselling": ["kcet", "cet counselling", "kea cet", "ugcet"],
    "upi-payment-failed": ["upi"],
    "digilocker-guide": ["digilocker"],
}

# Relevance gate: Karnataka connection required
KARNATAKA_WORDS = [
    "karnataka", "bengaluru", "bangalore", "mysuru", "mysore", "hubballi", "dharwad", "mangaluru",
    "belagavi", "kalaburagi", "davanagere", "ballari", "tumakuru", "shivamogga", "raichur", "bidar",
    # Karnataka-specific institutions/schemes whose headlines often omit the word
    # "Karnataka" (KEA/KSP/KPSC exam stories were being dropped, 28 Dec audit).
    "kea", "ksp", "ksrp", "kpsc", "ksfes", "cetonline", "seva sindhu",
    "gruha lakshmi", "gruhalakshmi", "pm-kisan", "pm kisan", "ssp scholarship",
]

# Hard editorial exclusions (crime/sensational — not our public-service mission, AdSense risk)
EXCLUDE_WORDS = ["murder", "suicide", "rape", "arrested for", "blast kills", "sex scandal"]

# Other-state police/exam boards that match our guide keywords but are NOT
# Karnataka (TNUSRB/AP Police items slipped in via guide-match on 28 Dec).
EXCLUDE_STATE_WORDS = [
    "tnusrab", "tnusrb", "ap police", "andhra pradesh police", "tamil nadu police",
    "telangana police", "kerala police", "maharashtra police", "odisha police",
    "manipur police", "manipur recruitment", "chhattisgarh police", "cg police",
    "bihar police", "rajasthan police", "gujarat police", "haryana police",
    "punjab police", "assam police",
]
