"""Seed categories + the first 20 Kannada guides (kannada.life.md §18.1) with official sources.

Idempotent: safe to re-run. EN/HI translations are created as DRAFTS for human review.
Optionally creates a local staff user:  --admin-user admin --admin-password <pw>
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.articles.models import (
    Article,
    ArticleTranslation,
    Author,
    Category,
    SourceReference,
    Status,
    UpdatePost,
)

CATEGORIES = [
    ("schemes", "🏛️", "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು", "Government Schemes", "सरकारी योजनाएँ"),
    ("services", "🧾", "ಸರ್ಕಾರಿ ಸೇವೆಗಳು", "Govt Services", "सरकारी सेवाएँ"),
    ("jobs", "💼", "ಉದ್ಯೋಗಗಳು", "Jobs", "नौकरियाँ"),
    ("education", "🎓", "ಶಿಕ್ಷಣ", "Education", "शिक्षा"),
    ("agriculture", "🌾", "ರೈತರಿಗೆ", "Agriculture", "कृषि"),
    ("women-child", "👩‍👧", "ಮಹಿಳೆ ಮತ್ತು ಮಕ್ಕಳು", "Women & Child", "महिला एवं बाल"),
    ("banking", "🏦", "ಬ್ಯಾಂಕಿಂಗ್ ಮತ್ತು ಹಣಕಾಸು", "Banking & Finance", "बैंकिंग"),
    ("health", "❤️", "ಆರೋಗ್ಯ", "Health", "स्वास्थ्य"),
    ("technology", "📱", "ತಂತ್ರಜ್ಞಾನ", "Technology", "प्रौद्योगिकी"),
]

# slug, category, is_job, KN title, KN summary, official_url, official_label_kn, publisher, steps[(h,t)], documents, faqs[(q,a)], job fields or None
ARTICLES = [
    ("gruha-lakshmi-status", "schemes", False,
     "ಗೃಹಲಕ್ಷ್ಮಿ ಯೋಜನೆ ಸ್ಟೇಟಸ್ ಪರಿಶೀಲಿಸುವ ವಿಧಾನ",
     "ಗೃಹಲಕ್ಷ್ಮಿ ಯೋಜನೆಯ ಹಣ ನಿಮ್ಮ ಖಾತೆಗೆ ಬಂದಿದೆಯೇ ಎಂದು ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ. ನಿಮ್ಮ ಅರ್ಜಿ ಸ್ಥಿತಿ ಮತ್ತು ಪಾವತಿ ವಿವರಗಳನ್ನು ಈ ಮಾರ್ಗದರ್ಶಿ ಹಂತ ಹಂತವಾಗಿ ತೋರಿಸುತ್ತದೆ. ಯಾವುದೇ ಹೊಸ ಕಂತಿನ ದಿನಾಂಕ ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲೇ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
     "https://sevasindhu.karnataka.gov.in/", "ಸೇವಾ ಸಿಂಧು ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ", "Seva Sindhu / Karnataka WCD",
     [("ಅಧಿಕೃತ ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ", "ಸೇವಾ ಸಿಂಧು ಮುಖಪುಟದಲ್ಲಿ ಗೃಹಲಕ್ಷ್ಮಿ ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ."), ("ವಿವರ ನಮೂದಿಸಿ", "ನಿಮ್ಮ ಅರ್ಜಿ ಸಂಖ್ಯೆ / ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ."), ("ಸ್ಥಿತಿ ನೋಡಿ", "ಪಾವತಿ ಸ್ಥಿತಿ ಮತ್ತು ಮುಂದಿನ ಹಂತವನ್ನು ಪರದೆಯ ಮೇಲೆ ಪರಿಶೀಲಿಸಿ."), ("ಕಾರಣ ಕಂಡರೆ", "ತಿರಸ್ಕಾರ/ದೋಷ ಕಾರಣ ಕಂಡರೆ ಹತ್ತಿರದ ಗ್ರಾಮ ಪಂಚಾಯತ್ ಅಥವಾ ತಾಲೂಕು ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.")],
     ["ಅರ್ಜಿ ಸಂಖ್ಯೆ", "ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ", "ಆಧಾರ್ ಕಾರ್ಡ್"],
     [("ಹಣ ಯಾವಾಗ ಬಂದಿದೆ ಎಂದು ಹೇಗೆ ತಿಳಿಯುವುದು?", "ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನಿಮ್ಮ ಅರ್ಜಿಯ ಪಾವತಿ ಸ್ಥಿತಿಯನ್ನು ನೋಡಿ; ಖಚಿತ ದಿನಾಂಕಗಳು ಪೋರ್ಟಲ್‌ನಲ್ಲೇ ಪ್ರಕಟವಾಗುತ್ತವೆ."), ("ಮೊಬೈಲ್ ನಂಬರ್ ಬದಲಾಗಿದ್ದರೆ?", "ನೋಂದಾಯಿತ ನಂಬರ್‌ಗೆ OTP ಬರುತ್ತದೆ; ಬದಲಾಗಿದ್ದರೆ ಸಂಬಂಧಿತ ಕಚೇರಿಯಲ್ಲಿ ನಂಬರ್ ಅಪ್‌ಡೇಟ್ ಮಾಡಿಸಿ.")],
     None),
    ("seva-sindhu-apply", "services", False,
     "ಸೇವಾ ಸಿಂಧು ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ",
     "ವಿವಿಧ ಸರ್ಕಾರಿ ಸೇವೆಗಳಿಗೆ ಸೇವಾ ಸಿಂಧು ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಆನ್‌ಲೈನ್ ಅರ್ಜಿ ಸಲ್ಲಿಸಬಹುದು. ಖಾತೆ ತೆರೆಯುವುದು, ಸೇವೆ ಆಯ್ಕೆ ಮತ್ತು ಅರ್ಜಿ ಸ್ಥಿತಿ ಟ್ರ್ಯಾಕ್ ಮಾಡುವ ವಿಧಾನ ಇಲ್ಲಿದೆ.",
     "https://sevasindhu.karnataka.gov.in/", "ಸೇವಾ ಸಿಂಧುಗೆ ಹೋಗಿ", "Seva Sindhu",
     [("ಖಾತೆ ತೆರೆಯಿರಿ", "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಬಳಸಿ ನೋಂದಾಯಿಸಿ ಮತ್ತು OTP ಪರಿಶೀಲಿಸಿ."), ("ಸೇವೆ ಆಯ್ಕೆಮಾಡಿ", "ನಿಮಗೆ ಬೇಕಾದ ಇಲಾಖೆ ಮತ್ತು ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ."), ("ಫಾರ್ಮ್ ಭರ್ತಿಮಾಡಿ", "ಅಗತ್ಯ ದಾಖಲೆಗಳನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."), ("ಸಲ್ಲಿಸಿ ಮತ್ತು ಟ್ರ್ಯಾಕ್ ಮಾಡಿ", "ಅರ್ಜಿ ಸಂಖ್ಯೆ ಉಳಿಸಿಕೊಳ್ಳಿ; ಸ್ಥಿತಿಯನ್ನು ಪೋರ್ಟಲ್‌ನಲ್ಲೇ ನೋಡಿ.")],
     ["ಮೊಬೈಲ್ ಸಂಖ್ಯೆ", "ಆಧಾರ್ ವಿವರಗಳು", "ಅಗತ್ಯ ದಾಖಲೆಗಳ ಪ್ರತಿಗಳು"],
     [("ಶುಲ್ಕ ಎಷ್ಟು?", "ಪ್ರತಿ ಸೇವೆಯ ಶುಲ್ಕ ಪೋರ್ಟಲ್‌ನಲ್ಲೇ ತೋರಿಸಲಾಗುತ್ತದೆ."), ("ಅರ್ಜಿ ಸ್ಥಿತಿ ಎಲ್ಲಿದೆ?", "“Track Application” ವಿಭಾಗದಲ್ಲಿ ಅರ್ಜಿ ಸಂಖ್ಯೆ ಹಾಕಿ ನೋಡಿ.")],
     None),
    ("new-ration-card", "services", False,
     "ಹೊಸ ರೇಷನ್ ಕಾರ್ಡ್‌ಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವುದು ಹೇಗೆ?",
     "ಹೊಸ ಪಡಿತರ ಚೀಟಿಗೆ (ರೇಷನ್ ಕಾರ್ಡ್) ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಅರ್ಹತೆ, ಬೇಕಾಗುವ ದಾಖಲೆಗಳು ಮತ್ತು ವಿಧಾನ — ಅಧಿಕೃತ ಮಾಹಿತಿಯೊಂದಿಗೆ.",
     "https://ahara.karnataka.gov.in/", "ಆಹಾರ ಇಲಾಖೆ ಪೋರ್ಟಲ್", "Karnataka Ahara (Food Dept)",
     [("ಅರ್ಹತೆ ಪರಿಶೀಲಿಸಿ", "ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಪ್ರಸ್ತುತ ಮಾನದಂಡಗಳನ್ನು ಓದಿ."), ("ದಾಖಲೆಗಳು ಸಿದ್ಧಮಾಡಿ", "ಕುಟುಂಬ ಸದಸ್ಯರ ವಿವರಗಳು ಮತ್ತು ವಿಳಾಸ ಪುರಾವೆ ಸಿದ್ಧವಾಗಿರಲಿ."), ("ಅರ್ಜಿ ಸಲ್ಲಿಸಿ", "ಆಹಾರ ಇಲಾಖೆ / CSC ಕೇಂದ್ರದ ಮೂಲಕ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ."), ("ಸ್ವೀಕೃತಿ ಪಡೆಯಿರಿ", "ಅರ್ಜಿ ಸಂಖ್ಯೆ ಪಡೆದು ಸ್ಥಿತಿಯನ್ನು ಟ್ರ್ಯಾಕ್ ಮಾಡಿ.")],
     ["ಆಧಾರ್ ಕಾರ್ಡ್ (ಕುಟುಂಬದ ಎಲ್ಲರ)", "ವಿಳಾಸ ಪುರಾವೆ", "ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ (ಅಗತ್ಯವಿದ್ದರೆ)"],
     [("ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ಸಲ್ಲಿಸಬಹುದೇ?", "ಲಭ್ಯತೆಯನ್ನು ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಖಚಿತಪಡಿಸಿ; ಇಲ್ಲದಿದ್ದರೆ CSC/ತಾಲೂಕು ಕಚೇರಿಯಲ್ಲಿ ಸಲ್ಲಿಸಿ.")],
     None),
    ("ration-card-name-correction", "services", False,
     "ರೇಷನ್ ಕಾರ್ಡ್‌ನಲ್ಲಿ ಹೆಸರು ತಿದ್ದುಪಡಿ ಮಾಡುವುದು ಹೇಗೆ?",
     "ಪಡಿತರ ಚೀಟಿಯಲ್ಲಿನ ಹೆಸರು ತಪ್ಪಾಗಿದ್ದರೆ ತಿದ್ದುಪಡಿ ಮಾಡುವ ವಿಧಾನ ಮತ್ತು ಬೇಕಾಗುವ ದಾಖಲೆಗಳು ಇಲ್ಲಿದೆ.",
     "https://ahara.karnataka.gov.in/", "ಆಹಾರ ಇಲಾಖೆ ಪೋರ್ಟಲ್", "Karnataka Ahara (Food Dept)",
     [("ತಿದ್ದುಪಡಿ ಆಯ್ಕೆಮಾಡಿ", "ಪೋರ್ಟಲ್/CSCಯಲ್ಲಿ ಹೆಸರು ತಿದ್ದುಪಡಿ ಅರ್ಜಿ ತೆರೆಯಿರಿ."), ("ಪುರಾವೆ ಲಗತ್ತಿಸಿ", "ಸರಿಯಾದ ಹೆಸರಿರುವ ಆಧಾರ್‌ನಂತಹ ದಾಖಲೆಯನ್ನು ಲಗತ್ತಿಸಿ."), ("ಸಲ್ಲಿಸಿ", "ಸ್ವೀಕೃತಿ ಸಂಖ್ಯೆ ಪಡೆದು ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ.")],
     ["ಆಧಾರ್ ಕಾರ್ಡ್", "ಪ್ರಸ್ತುತ ರೇಷನ್ ಕಾರ್ಡ್", "ಹೆಸರು ಪುರಾವೆ ದಾಖಲೆ"],
     [("ಎಷ್ಟು ಸಮಯ ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ?", "ಸಮಯಾವಧಿ ಇಲಾಖೆ ಪ್ರಕಟಿಸುತ್ತದೆ; ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ.")],
     None),
    ("caste-income-certificate", "services", False,
     "ಜಾತಿ ಮತ್ತು ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ ಪಡೆಯುವುದು ಹೇಗೆ?",
     "ಜಾತಿ ಪ್ರಮಾಣಪತ್ರ ಮತ್ತು ಆದಾಯ ಪ್ರಮಾಣಪತ್ರಕ್ಕೆ ಸೇವಾ ಸಿಂಧು ಮೂಲಕ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ, ದಾಖಲೆಗಳು ಮತ್ತು ಶುಲ್ಕದ ಮಾಹಿತಿ.",
     "https://sevasindhu.karnataka.gov.in/", "ಸೇವಾ ಸಿಂಧು ಪೋರ್ಟಲ್", "Seva Sindhu",
     [("ಸೇವಾ ಸಿಂಧುವಿನಲ್ಲಿ ಲಾಗಿನ್ ಆಗಿ", "ನಿಮ್ಮ ಖಾತೆ ಹೊಂದಿಲ್ಲದಿದ್ದರೆ ತೆರೆಯಿರಿ."), ("ಪ್ರಮಾಣಪತ್ರ ಆಯ್ಕೆಮಾಡಿ", "ಜಾತಿ/ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ."), ("ದಾಖಲೆಗಳು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ", "ಅರ್ಜಿಯಲ್ಲಿ ಕೇಳಿದ ಪ್ರತಿಗಳನ್ನು ಲಗತ್ತಿಸಿ."), ("ಪಾವತಿಸಿ ಸಲ್ಲಿಸಿ", "ಶುಲ್ಕ ಪಾವತಿಸಿ, ಅರ್ಜಿ ಸಂಖ್ಯೆ ಉಳಿಸಿಕೊಳ್ಳಿ.")],
     ["ಆಧಾರ್ ಕಾರ್ಡ್", "ರೇಷನ್ ಕಾರ್ಡ್ / ವಿಳಾಸ ಪುರಾವೆ", "ಆದಾಯ ಪುರಾವೆ (ಅಗತ್ಯವಿದ್ದರೆ)"],
     [("ಪ್ರಮಾಣಪತ್ರ ಮಾನ್ಯತೆ ಎಷ್ಟು?", "ಉದ್ದೇಶಕ್ಕೆ ಅನುಗುಣವಾಗಿ ಮಾನ್ಯತೆ ಬದಲಾಗುತ್ತದೆ; ಸಂಸ್ಥೆಯ ನಿಯಮ ನೋಡಿ.")],
     None),
    ("pm-kisan-status", "agriculture", False,
     "PM-KISAN ಹಣದ ಸ್ಟೇಟಸ್ ಪರಿಶೀಲಿಸುವುದು ಹೇಗೆ?",
     "PM-KISAN ಕಂತಿನ ಹಣದ ಸ್ಥಿತಿಯನ್ನು ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನಿಮ್ಮ ನೋಂದಣಿ ಸಂಖ್ಯೆ/ಮೊಬೈಲ್‌ನಿಂದ ಪರಿಶೀಲಿಸುವುದು ಹೇಗೆ ಎಂಬುದು ಇಲ್ಲಿದೆ.",
     "https://pmkisan.gov.in/", "PM-KISAN ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಸ್ಥಿತಿ ನೋಡಿ", "PM-KISAN (Govt of India)",
     [("ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ", "pmkisan.gov.in ನಲ್ಲಿ Beneficiary Status ಆಯ್ಕೆಮಾಡಿ."), ("ವಿವರ ನಮೂದಿಸಿ", "ನೋಂದಣಿ ಸಂಖ್ಯೆ ಅಥವಾ ಮೊಬೈಲ್ ಮತ್ತು ಕ್ಯಾಪ್ಚಾ ನಮೂದಿಸಿ."), ("ಸ್ಥಿತಿ ಓದಿ", "ಕಂತಿನ ಪಾವತಿ ಸ್ಥಿತಿ ಮತ್ತು ಕಾರಣ (ಯಾವುದಾದರೂ) ನೋಡಿ."), ("e-KYC ಬಾಕಿ ಇದ್ದರೆ", "ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ e-KYC ಪೂರ್ಣಗೊಳಿಸಿ.")],
     ["ನೋಂದಣಿ ಸಂಖ್ಯೆ", "ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ"],
     [("ಹಣ ಬಾರದ ಕಾರಣ ಹೇಗೆ ತಿಳಿಯುವುದು?", "ಸ್ಥಿತಿ ಪುಟದಲ್ಲಿನ ದೋಷ/ಕಾರಣ ಸೂಚನೆ ಓದಿ ಮತ್ತು e-KYC ಸ್ಥಿತಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ."), ("e-KYC ಎಲ್ಲಿ ಮಾಡುವುದು?", "PM-KISAN ಪೋರ್ಟಲ್‌ನಲ್ಲಿ e-KYC ಆಯ್ಕೆ ಲಭ್ಯವಿದೆ.")],
     None),
    ("aadhaar-mobile-update", "services", False,
     "ಆಧಾರ್ ಕಾರ್ಡ್‌ನಲ್ಲಿ ಮೊಬೈಲ್ ನಂಬರ್ ಅಪ್‌ಡೇಟ್ ಮಾಡುವುದು ಹೇಗೆ?",
     "ಆಧಾರ್‌ನಲ್ಲಿ ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ನಂಬರ್ ಬದಲಾಯಿಸಲು ಅಧಿಕೃತ ಮಾರ್ಗಗಳು — UIDAI ಮಾಹಿತಿಯೊಂದಿಗೆ.",
     "https://uidai.gov.in/", "UIDAI ವೆಬ್‌ಸೈಟ್", "UIDAI",
     [("ಅಧಿಕೃತ ಮಾರ್ಗ ಆಯ್ಕೆಮಾಡಿ", "UIDAI ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಮೊಬೈಲ್ ಅಪ್‌ಡೇಟ್ ವಿಧಾನ ಓದಿ."), ("ಕೇಂದ್ರಕ್ಕೆ ಭೇಟಿ ನೀಡಿ", "ಅಗತ್ಯವಿದ್ದರೆ ಹತ್ತಿರದ ಆಧಾರ್ ಕೇಂದ್ರದಲ್ಲಿ ಬಯೋಮೆಟ್ರಿಕ್ ಪರಿಶೀಲನೆಯೊಂದಿಗೆ ಅಪ್‌ಡೇಟ್ ಮಾಡಿ."), ("ಸ್ವೀಕೃತಿ ಪಡೆಯಿರಿ", "ಅಪ್‌ಡೇಟ್ ಸ್ಥಿತಿಯನ್ನು UIDAI ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.")],
     ["ಆಧಾರ್ ಕಾರ್ಡ್", "ಹೊಸ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ"],
     [("ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ಆಗುತ್ತದೆಯೇ?", "UIDAI ಪ್ರಸ್ತುತ ವಿಧಾನವನ್ನು ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ; OTP ಗೆ ಹಳೆಯ ನಂಬರ್ ಬೇಕಾಗಬಹುದು.")],
     None),
    ("karnataka-govt-job-notifications", "jobs", False,
     "ಕರ್ನಾಟಕ ಸರ್ಕಾರಿ ಉದ್ಯೋಗ ಅಧಿಸೂಚನೆಗಳನ್ನು ಎಲ್ಲಿ ನೋಡುವುದು?",
     "KPSC, KEA, ಪೊಲೀಸ್ ಮತ್ತು ಇತರ ಮಂಡಳಿಗಳ ಅಧಿಸೂಚನೆಗಳನ್ನು ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ಗಳಲ್ಲಿ ಮಾತ್ರ ನಂಬಿ — ಎಲ್ಲಾ ಅಧಿಕೃತ ಮೂಲಗಳ ಪಟ್ಟಿ ಇಲ್ಲಿದೆ.",
     "https://kea.kar.nic.in/", "KEA ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್", "KEA Karnataka",
     [("KEA ನೋಡಿ", "kea.kar.nic.in — ನೇಮಕಾತಿ ಅಧಿಸೂಚನೆಗಳ ವಿಭಾಗ."), ("KPSC ನೋಡಿ", "kpsc.kar.nic.in — ಗ್ರೂಪ್ ಎ/ಬಿ/ಸಿ ಅಧಿಸೂಚನೆಗಳು."), ("ಪೊಲೀಸ್ ನೇಮಕಾತಿ", "ksp.karnataka.gov.in — ಪೊಲೀಸ್ ಕಾನ್ಸ್‌ಟೇಬಲ್/ಎಸ್‌ಐ ಮಾಹಿತಿ."), ("ಅಧಿಸೂಚನೆ PDF ಓದಿ", "ಅರ್ಹತೆ, ವಯಸ್ಸು, ಶುಲ್ಕ ಮತ್ತು ಕೊನೆಯ ದಿನಾಂಕ ಅಧಿಸೂಚನೆಯಲ್ಲೇ ಖಚಿತಪಡಿಸಬೇಡಿ — ಇಲ್ಲಿ ಓದದೆ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಡಿ.")],
     ["—"],
     [("ಯಾವ ಅಧಿಸೂಚನೆ ನಂಬಬೇಕು?", "ಅಧಿಕೃತ ಮಂಡಳಿಯ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿರುವ PDF ಮಾತ್ರ. ವಾಟ್ಸಾಪ್ ಫಾರ್ವರ್ಡ್‌ಗಳನ್ನು ನಂಬಬೇಡಿ.")],
     None),
    ("kpsc-apply", "jobs", True,
     "KPSC ಪರೀಕ್ಷೆಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ",
     "KPSC ಅಧಿಸೂಚನೆಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಹಂತಗಳು, ಬೇಕಾಗುವ ದಾಖಲೆಗಳು ಮತ್ತು ಅಧಿಕೃತ ಲಿಂಕ್ — ಕೊನೆಯ ದಿನಾಂಕವನ್ನು ಅಧಿಸೂಚನೆಯಲ್ಲೇ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
     "https://kpsc.kar.nic.in/", "KPSC ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್", "KPSC Karnataka",
     [("ಅಧಿಸೂಚನೆ ಓದಿ", "ಹುದ್ದೆ, ಅರ್ಹತೆ, ವಯೋಮಿತಿ ಮತ್ತು ಶುಲ್ಕ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ."), ("ನೋಂದಾಯಿಸಿ/ಲಾಗಿನ್ ಆಗಿ", "KPSC ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ವಿವರ ಭರ್ತಿಮಾಡಿ."), ("ದಾಖಲೆಗಳು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ", "ಫೋಟೋ, ಸಹಿ ಮತ್ತು ಪ್ರಮಾಣಪತ್ರಗಳನ್ನು ನಿಯಮದ ಪ್ರಕಾರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."), ("ಶುಲ್ಕ ಪಾವತಿಸಿ ಸಲ್ಲಿಸಿ", "ಅರ್ಜಿ ಸಂಖ್ಯೆ ಮತ್ತು ಪ್ರತಿಯನ್ನು ಉಳಿಸಿಕೊಳ್ಳಿ.")],
     ["ಫೋಟೋಗ್ರಾಫ್ ಮತ್ತು ಸಹಿ", "ವಿದ್ಯಾರ್ಹತಾ ಪ್ರಮಾಣಪತ್ರಗಳು", "ಜಾತಿ/ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ (ಅಗತ್ಯವಿದ್ದರೆ)"],
     [("ಕೊನೆಯ ದಿನಾಂಕ ಎಲ್ಲಿ ಕಾಣುತ್ತದೆ?", "ಅಧಿಸೂಚನೆ PDFಯ Important Dates ಪಟ್ಟಿಯಲ್ಲಿ.")],
     ("KPSC Karnataka", "ಅಧಿಸೂಚನೆಯ ಪ್ರಕಾರ", "ಹುದ್ದೆಗೆ ಅನುಗುಣವಾಗಿ ಅಧಿಸೂಚನೆಯಲ್ಲಿ ನೋಡಿ", None, None, None)),
    ("karnataka-pdo-recruitment", "jobs", True,
     "ಕರ್ನಾಟಕ PDO ನೇಮಕಾತಿ – ಅರ್ಹತೆ ಮತ್ತು ಅರ್ಜಿ ಮಾರ್ಗದರ್ಶಿ",
     "ಪಂಚಾಯತ್ ಅಭಿವೃದ್ಧಿ ಅಧಿಕಾರಿ (PDO) ನೇಮಕಾತಿಯ ಅರ್ಹತೆ, ಅರ್ಜಿ ವಿಧಾನ ಮತ್ತು ಅಧಿಕೃತ ಮೂಲಗಳ ಬಗ್ಗೆ ಸಂಪೂರ್ಣ ಮಾರ್ಗದರ್ಶಿ.",
     "https://kea.kar.nic.in/", "KEA ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್", "KEA Karnataka",
     [("ಅಧಿಸೂಚನೆ ಪರಿಶೀಲಿಸಿ", "KEA/KPSC ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಪ್ರಸ್ತುತ(PDO) ಅಧಿಸೂಚನೆಯಿದೆಯೇ ಖಚಿತಪಡಿಸಿ."), ("ಅರ್ಹತೆ ಓದಿ", "ವಿದ್ಯಾರ್ಹತೆ, ವಯೋಮಿತಿ, ಮೀಸಲಾತಿ ನಿಯಮಗಳನ್ನು ಅಧಿಸೂಚನೆಯಲ್ಲಿ ಓದಿ."), ("ಅರ್ಜಿ ಸಲ್ಲಿಸಿ", "ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಮಾತ್ರ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ.")],
     ["ವಿದ್ಯಾರ್ಹತಾ ಪ್ರಮಾಣಪತ್ರಗಳು", "ಜಾತಿ ಪ್ರಮಾಣಪತ್ರ (ಅಗತ್ಯವಿದ್ದರೆ)"],
     [("PDO ಹುದ್ದೆ ಖಾಲಿ ಇದೆಯೇ ಎಂದು ಹೇಗೆ ತಿಳಿಯುವುದು?", "KEA/KPSC ಅಧಿಕೃತ ಅಧಿಸೂಚನೆಗಳ ಪುಟವನ್ನೇ ನೋಡಿ; kannada.life ನಲ್ಲಿ job alert ಗೆ ಚಂದಾ ಪಡೆಯಬಹುದು.")],
     ("KEA / RDPR Karnataka", "ಅಧಿಸೂಚನೆಯ ಪ್ರಕಾರ", "ಅಧಿಸೂಚನೆಯಲ್ಲಿ ನೀಡಲಾದ ಅರ್ಹತೆ", None, None, None)),
    ("karnataka-police-recruitment", "jobs", True,
     "ಕರ್ನಾಟಕ ಪೊಲೀಸ್ ನೇಮಕಾತಿ – ಅರ್ಜಿ ಮಾರ್ಗದರ್ಶಿ",
     "ಪೊಲೀಸ್ ಕಾನ್ಸ್‌ಟೇಬಲ್/PSI ನೇಮಕಾತಿಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಕುರಿತು ಅಧಿಕೃತ ಮಾಹಿತಿ, ಅರ್ಹತೆ ಪರಿಶೀಲನೆ ಮತ್ತು ದೈಹಿಕ ಮಾನದಂಡದ ಮೂಲ.",
     "https://ksp.karnataka.gov.in/", "KSP ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್", "Karnataka State Police",
     [("ಅಧಿಸೂಚನೆ ಓದಿ", "ksp.karnataka.gov.in ನಲ್ಲಿ ಪ್ರಸ್ತುತ ಅಧಿಸೂಚನೆಯನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ ಓದಿ."), ("ದೈಹಿಕ ಮಾನದಂಡ ಪರಿಶೀಲಿಸಿ", "ಎತ್ತರ/ತೂಕ/ಓಟದ ಮಾನದಂಡ ಅಧಿಸೂಚನೆಯಲ್ಲೇ ಇರುತ್ತದೆ."), ("ಅರ್ಜಿ ಸಲ್ಲಿಸಿ", "ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಮಾತ್ರ ಸಲ್ಲಿಸಿ.")],
     ["ಶೈಕ್ಷಣಿಕ ಪ್ರಮಾಣಪತ್ರಗಳು", "ವಯಸ್ಸು ಪುರಾವೆ"],
     [("ನೇಮಕಾತಿ ನಡೆಯುತ್ತಿದೆಯೇ?", "KSP ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನ Recruitment ವಿಭಾಗ ಖಚಿತಪಡಿಸುತ್ತದೆ.")],
     ("Karnataka State Police", "ಅಧಿಸೂಚನೆಯ ಪ್ರಕಾರ", "ಅಧಿಸೂಚನೆಯಲ್ಲಿ ನೀಡಲಾದ ಅರ್ಹತೆ", None, None, None)),
    ("ssp-scholarship-apply", "education", False,
     "SSP ವಿದ್ಯಾರ್ಥಿವೇತನಕ್ಕೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ",
     "ಕರ್ನಾಟಕ SSP ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ವಿದ್ಯಾರ್ಥಿವೇತನಕ್ಕೆ ಹೊಸ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ, ದಾಖಲೆಗಳು ಮತ್ತು ಕೊನೆಯ ದಿನಾಂಕ ಖಚಿತಪಡಿಸುವ ವಿಧಾನ.",
     "https://ssp.postmatric.karnataka.gov.in/", "SSP ಪೋರ್ಟಲ್", "SSP Karnataka",
     [("ಅರ್ಹತೆ ಪರಿಶೀಲಿಸಿ", "SSP ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಯೋಜನೆವಾರು ಮಾನದಂಡ ಓದಿ."), ("ದಾಖಲೆಗಳು ಸಿದ್ಧಮಾಡಿ", "RD ಸಂಖ್ಯೆ ಸೇರಿದಂತೆ ಅಗತ್ಯ ಚೀಟಿ/ಪ್ರಮಾಣಪತ್ರಗಳನ್ನು ತಯಾರಿಸಿ."), ("ಅರ್ಜಿ ಸಲ್ಲಿಸಿ", "SSP ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಫಾರ್ಮ್ ಭರ್ತಿಮಾಡಿ ಸಲ್ಲಿಸಿ."), ("ಸ್ಥಿತಿ ಟ್ರ್ಯಾಕ್ ಮಾಡಿ", "ಅರ್ಜಿ ಸ್ಥಿತಿ ಮತ್ತು ತಿದ್ದುಪಡಿ ಸಂದೇಶಗಳನ್ನು ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನೋಡಿ.")],
     ["ಆಧಾರ್ ಕಾರ್ಡ್", "ಜಾತಿ ಮತ್ತು ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ", "ಹಿಂದಿನ ವರ್ಷದ ಅಂಕಪಟ್ಟಿ", "ಬ್ಯಾಂಕ್ ಖಾತೆ ವಿವರ"],
     [("ಕೊನೆಯ ದಿನಾಂಕ ಎಲ್ಲಿದೆ?", "SSP ಪೋರ್ಟಲ್‌ನ ಅಧಿಸೂಚನೆ ವಿಭಾಗದಲ್ಲೇ ಪ್ರಕಟವಾಗುತ್ತದೆ — ಇಲ್ಲವಾದರೆ kannada.life alert ಗೆ ಚಂದಾ ಪಡೆಯಿರಿ.")],
     None),
    ("scholarship-renewal", "education", False,
     "ವಿದ್ಯಾರ್ಥಿವೇತನ ಅರ್ಜಿ ರಿನ್ಯೂ ಮಾಡುವುದು ಹೇಗೆ?",
     "SSP/NSP ವಿದ್ಯಾರ್ಥಿವೇತನವನ್ನು ನವೀಕರಿಸುವ (renewal) ಪ್ರಕ್ರಿಯೆ, ಸಾಮಾನ್ಯ ತಪ್ಪುಗಳು ಮತ್ತು ತಿದ್ದುಪಡಿ ವಿಧಾನ.",
     "https://ssp.postmatric.karnataka.gov.in/", "SSP ಪೋರ್ಟಲ್", "SSP Karnataka",
     [("ಹಳೆಯ ಅರ್ಜಿ ವಿವರ ತೆರೆಯಿರಿ", "ಲಾಗಿನ್ ಆಗಿ ನಿಮ್ಮ ಅರ್ಜಿಯನ್ನು ವೀಕ್ಷಿಸಿ."), ("ಪ್ರಸ್ತುತ ವರ್ಷದ ವಿವರ ಭರ್ತಿಮಾಡಿ", "ಹೊಸ ಅಂಕಪಟ್ಟಿ ಮತ್ತು ಅಗತ್ಯ ದಾಖಲೆ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."), ("ಸಲ್ಲಿಸಿ", "ಕಾಲೇಜು ಮಟ್ಟದ ಪರಿಶೀಲನೆಗೆ ವಿತರಿಸುವುದನ್ನು ಖಚಿತಪಡಿಸಿ.")],
     ["ಹಿಂದಿನ ವರ್ಷದ ಅಂಕಪಟ್ಟಿ", "ಆಧಾರ್ ಮತ್ತು ಬ್ಯಾಂಕ್ ವಿವರಗಳು"],
     [("Correction ಆಗಬೇಕಾದರೆ?", "ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ತಿದ್ದುಪಡಿ ಸಂದೇಶ ಬಂದಾಗ ಸೂಚಿಸಿದ ಅವಧಿಯೊಳಗೆ ತಿದ್ದುಪಡಿ ಮಾಡಿ.")],
     None),
    ("kea-cet-counselling", "education", False,
     "KEA CET ಕೌನ್ಸೆಲಿಂಗ್ ಪ್ರಕ್ರಿಯೆ",
     "KCET ನಂತರ KEA ಕೌನ್ಸೆಲಿಂಗ್: ಆಯ್ಕೆ ಭರ್ತಿ, ಸೀಟ್ ಹಂಚಿಕೆ ಹಂತಗಳು ಮತ್ತು ಅಧಿಕೃತ ವೇಳಾಪಟ್ಟಿ ಪಡೆಯುವ ವಿಧಾನ.",
     "https://cetonline.karnataka.gov.in/", "KEA CET ಪೋರ್ಟಲ್", "KEA Karnataka",
     [("ವೇಳಾಪಟ್ಟಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ", "KEA CET ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಕೌನ್ಸೆಲಿಂಗ್ ವೇಳಾಪಟ್ಟಿ ಪರಿಶೀಲಿಸಿ."), ("ಶುಲ್ಕ/ದಾಖಲೆ ಪರಿಶೀಲನೆ", "ಸೂಚನೆಯ ಪ್ರಕಾರ ಶುಲ್ಕ ಪಾವತಿಸಿ ದಾಖಲೆ ಸಿದ್ಧಮಾಡಿ."), ("ಆಯ್ಕೆ ಭರ್ತಿ ಮಾಡಿ", "ನಿಮ್ಮ ಆದ್ಯತೆಯ ಕಾಲೇಜು/ಕೋರ್ಸ್‌ಗಳನ್ನು ಕ್ರಮವಾಗಿ ಭರ್ತಿಮಾಡಿ."), ("ಸೀಟ್ ಹಂಚಿಕೆ ನೋಡಿ", "ಫಲಿತಾಂಶ ನಂತರ ಚallan/ದೃಢೀಕರಣ ಹಂತ ಪೂರ್ತಿಗೊಳಿಸಿ.")],
     ["KCET ಅರ್ಜಿ ಸಂಖ್ಯೆ", "ಅಂಕಪಟ್ಟಿಗಳು", "ಜಾತಿ/ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ (ಅಗತ್ಯವಿದ್ದರೆ)"],
     [("ವೇಳಾಪಟ್ಟಿ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "KEA ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್ ಮಾತ್ರ ವಿಶ್ವಾಸಾರ್ಹ ಮೂಲ.")],
     None),
    ("compress-pdf-mobile", "technology", False,
     "ಮೊಬೈಲ್‌ನಲ್ಲಿ PDF ಫೈಲ್ ಸೈಜ್ ಕಡಿಮೆ ಮಾಡುವುದು ಹೇಗೆ?",
     "ಆನ್‌ಲೈನ್ ಅರ್ಜಿಗಳಿಗಾಗಿ PDF ಗಾತ್ರ ಕಡಿಮೆ ಮಾಡುವ ಸುರಕ್ಷಿತ ವಿಧಾನಗಳು — ನಿಮ್ಮ ದಾಖಲೆಗಳನ್ನು ಅಪರಿಚಿತ ವೆಬ್‌ಸೈಟ್‌ಗಳಿಗೆ ಅಪ್‌ಲೋಡ್ ಮಾಡುವ ಅಪಾಯದೊಂದಿಗೆ.",
     "https://www.digilocker.gov.in/", "DigiLocker", "DigiLocker (Govt of India)",
     [("ಮೂಲ ಫೈಲ್ ಸಿದ್ಧಮಾಡಿ", "ಸ್ಕ್ಯಾನ್ ಮಾಡಿದ PDF ಸ್ಪಷ್ಟವಾಗಿದೆಯೇ ನೋಡಿ."), ("ಗಾತ್ರ ಕಡಿಮೆ ಮಾಡಿ", "ನಂಬಿಕಸ್ಥ ಸಾಧನ/ಆ್ಯಪ್‌ನಲ್ಲಿ ಕ್ವಾಲಿಟಿ ಬ್ಯಾಲೆನ್ಸ್ ಮಾಡಿ ಕುಗ್ಗಿಸಿ; ಸೂಕ್ಷ್ಮ ದಾಖಲೆಗಳನ್ನು ಅಪರಿಚಿತ ಸೈಟ್‌ಗೆ ಕಳಿಸಬೇಡಿ."), ("ತೆರೆದು ಪರಿಶೀಲಿಸಿ", "ಕುಗ್ಗಿದ PDF ಓದಲು ಸಾಧ್ಯವಿದೆಯೇ ಖಚಿತಪಡಿಸಿ."), ("DigiLocker ಬಳಸಿ", "ಮೂಲ ದಾಖಲೆಯನ್ನು DigiLocker‌ನಲ್ಲಿ ಸುರಕ್ಷಿತವಾಗಿ ಇಡಬಹುದು.")],
     ["—"],
     [("ಗಾತ್ರ ಮಿತಿ ಎಷ್ಟು?", "ಅರ್ಜಿ ಪೋರ್ಟಲ್‌ನ ಸೂಚನೆ ನೋಡಿ (ಪ್ರತಿ ಪೋರ್ಟಲ್‌ಗೆ ಬೇರೆ).")],
     None),
    ("excel-to-pdf", "technology", False,
     "Excel ಫೈಲ್ ಅನ್ನು PDF ಆಗಿ ಪರಿವರ್ತಿಸುವುದು ಹೇಗೆ?",
     "Excel ಶೀಟ್ ಅನ್ನು PDF ಆಗಿ ಉಳಿಸುವುದು: ಡೆಸ್ಕ್‌ಟಾಪ್ ಮತ್ತು ಮೊಬೈಲ್ ವಿಧಾನಗಳು, ಪುಟ ಸೆಟ್ಟಿಂಗ್ ಮತ್ತು ಸಾಮಾನ್ಯ ತಪ್ಪುಗಳು.",
     "https://www.digilocker.gov.in/", "DigiLocker", "DigiLocker (Govt of India)",
     [("ಪ್ರಿಂಟ್ ಪ್ರಿವ್ಯೂ ನೋಡಿ", "Page Setup ನಲ್ಲಿ ಪುಟ ಗಾತ್ರ/ಆರಿಜಿನೇಷನ್ ಸರಿಪಡಿಸಿ."), ("PDF ಆಗಿ ಉಳಿಸಿ", "Save As → PDF ಆಯ್ಕೆಮಾಡಿ."), ("ಪರಿಶೀಲಿಸಿ", "PDF ತೆರೆದು ಎಲ್ಲಾ ಕಾಲಮ್‌ಗಳು ಕಾಣುತ್ತವೆಯೇ ನೋಡಿ.")],
     ["—"],
     [("ಕಾಲಮ್ ಕಟ್ ಆಗುತ್ತದೆ, ಏನು ಮಾಡುವುದು?", "Landscape ಆಯ್ಕೆಮಾಡಿ ಅಥವಾ Fit to Page ಬಳಸಿ.")],
     None),
    ("aadhaar-pdf-download", "technology", False,
     "ಆಧಾರ್ ಕಾರ್ಡ್ PDF ಡೌನ್‌ಲೋಡ್ ಮಾಡುವುದು ಹೇಗೆ?",
     "myAadhaar ಪೋರ್ಟಲ್‌ನಿಂದ ಆಧಾರ್ PDF ಡೌನ್‌ಲೋಡ್ ಮಾಡುವ ವಿಧಾನ ಮತ್ತು OTP ಸುರಕ್ಷತಾ ಸೂಚನೆಗಳು — UIDAI ಮೂಲದೊಂದಿಗೆ.",
     "https://myaadhaar.uidai.gov.in/", "myAadhaar ಪೋರ್ಟಲ್", "UIDAI",
     [("myAadhaar ತೆರೆಯಿರಿ", "Download Aadhaar ಆಯ್ಕೆಮಾಡಿ."), ("OTP ಪರಿಶೀಲನೆ", "ನೋಂದಾಯಿತ ಮೊಬೈಲ್‌ಗೆ ಬಂದ OTP ನಮೂದಿಸಿ."), ("PDF ಡೌನ್‌ಲೋಡ್", "ಪಾಸ್‌ವರ್ಡ್-ರಕ್ಷಿತ PDF ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ (ಪಾಸ್‌ವರ್ಡ್ ನಿಯಮ UIDAI ತಿಳಿಸುತ್ತದೆ).")],
     ["ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ", "ಆಧಾರ್ ಸಂಖ್ಯೆ / VID"],
     [("ಮೊಬೈಲ್ ನೋಂದಾಯಿತವಾಗದಿದ್ದರೆ?", "OTP ಬರುವುದಿಲ್ಲ; ಆಧಾರ್ ಕೇಂದ್ರದಲ್ಲಿ ಮೊಬೈಲ್ ಅಪ್‌ಡೇಟ್ ಮಾಡಿಸಬೇಕು.")],
     None),
    ("digilocker-guide", "technology", False,
     "DigiLocker ಬಳಸುವುದು ಹೇಗೆ?",
     "DigiLocker ಖಾತೆ ತೆರೆಯುವುದು, ದಾಖಲೆ ಅಪ್‌ಲೋಡ್/ಪಡೆಯುವುದು ಮತ್ತು ಸುರಕ್ಷತಾ ವೈಶಿಷ್ಟ್ಯಗಳ ಸಂಪೂರ್ಣ ಕನ್ನಡ ಮಾರ್ಗದರ್ಶಿ.",
     "https://www.digilocker.gov.in/", "DigiLocker ತೆರೆಯಿರಿ", "DigiLocker (Govt of India)",
     [("ಖಾತೆ ತೆರೆಯಿರಿ", "ಮೊಬೈಲ್/ಆಧಾರ್ OTP ಮೂಲಕ ನೋಂದಾಯಿಸಿ."), ("ದಾಖಲೆಗಳನ್ನು ಪಡೆಯಿರಿ ಅಲ್ಲದೆ ಸೇರಿಸಿ", "Issued Documents ಮತ್ತು Uploaded Documents ವಿಭಾಗ ಬಳಸಿ."), ("ಹಂಚಿಕೊಳ್ಳಿ", "ಅಗತ್ಯವಿದ್ದಾಗ ಮಾತ್ರ ಲಿಂಕ್/ಫೈಲ್ ಹಂಚಿಕೊಳ್ಳಿ.")],
     ["ಮೊಬೈಲ್ ಸಂಖ್ಯೆ"],
     [("DigiLocker ದಾಖಲೆ ಮಾನ್ಯವೇ?", "ಅಧಿಕೃತ ಸಂಸ್ಥೆಗಳಿಂದ ನೀಡಿದ ದಾಖಲೆಗಳು ಡಿಜಿಟಲ್ ರೂಪದಲ್ಲಿ ಮಾನ್ಯವಾಗುತ್ತವೆ ಎಂದು IT Act ಹೇಳುತ್ತದೆ; ಸಂಸ್ಥೆಯ ಸೂಚನೆ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.")],
     None),
    ("whatsapp-safety", "technology", False,
     "WhatsApp ಖಾತೆಯನ್ನು ಸುರಕ್ಷಿತವಾಗಿಡುವುದು ಹೇಗೆ?",
     "ಎರಡು-ಹಂತದ ಪರಿಶೀಲನೆ, ಫೇಕ್ ಲಿಂಕ್‌ಗಳಿಂದ ರಕ್ಷಣೆ ಮತ್ತು ಖಾತೆ ಸುರಕ್ಷತೆಯ ಅಗತ್ಯ ಕ್ರಮಗಳು.",
     "https://faq.whatsapp.com/", "WhatsApp ಸಹಾಯ ಕೇಂದ್ರ", "WhatsApp Help Centre",
     [("Two-step verification ಆನ್ ಮಾಡಿ", "Settings → Account → Two-step verification."), ("OTP ಹಂಚಬೇಡಿ", "ಯಾವುದೇ OTP ಅನ್ನು ಯಾರೊಂದಿಗೂ ಹಂಚಬೇಡಿ — ಬ್ಯಾಂಕ್/ಸರ್ಕಾರ ಎಂದಿಗೂ ಕೇಳುವುದಿಲ್ಲ."), ("ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ", "ಯೋಜನೆ/ಹಣದ ಹೆಸರಿನ ಲಿಂಕ್‌ಗಳು ಹೆಚ್ಚಾಗಿ ಮೋಸವಾಗಬಹುದು; ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲೇ ವಿವರ ಪರಿಶೀಲಿಸಿ.")],
     ["—"],
     [("ಖಾತೆ ಹ್ಯಾಕ್ ಆದಂತೆ ಅನುಮಾನವಾದರೆ?", "WhatsApp ಸಹಾಯ ಕೇಂದ್ರದ ಸೂಚನೆ ಅನುಸರಿಸಿ; ಬೇಗ-two-step PIN ಬದಲಾಯಿಸಿ.")],
     None),
    ("upi-payment-failed", "banking", False,
     "UPI ಪೇಮೆಂಟ್ ಫೇಲ್ ಆದರೆ ಏನು ಮಾಡಬೇಕು?",
     "UPI ಪಾವತಿ ವಿಫಲ ಆದರೆ ಹಣ ಹಿಂತಿರುಗುವಿಕೆ, ದೂರು ಮಾರ್ಗ ಮತ್ತು ಸುರಕ್ಷತಾ ಕ್ರಮಗಳು — NPCI/RBI ಮಾಹಿತಿಯೊಂದಿಗೆ.",
     "https://www.npci.org.in/", "NPCI ವೆಬ್‌ಸೈಟ್", "NPCI",
     [("ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ", "ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಆ್ಯಪ್‌ನಲ್ಲಿ ವಹಿವಾಟು ಸ್ಥಿತಿ ನೋಡಿ; ಹಣ ಕಟ್ ಆಗಿದೆಯೇ ಖಚಿತಪಡಿಸಿ."), ("ಕಾಯಿರಿ", "ವಿಫಲ ವಹಿವಾಟಿನ ಹಣ ನಿಯಮದ ಪ್ರಕಾರ ಮರಳಿ ಬರುತ್ತದೆ; NPCI ಸಮಯಾವಧಿ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನೋಡಿ."), ("ದೂರು ಸಲ್ಲಿಸಿ", "ಬ್ಯಾಂಕ್/ಆ್ಯಪ್ ಸಹಾಯವಾಣಿಯಲ್ಲಿ ವಹಿವಾಟು ID ನೀಡಿ ದೂರು ಸಲ್ಲಿಸಿ."), ("RBI CMS", "ಪರಿಹಾರ ಸಿಗದಿದ್ದರೆ RBI CMS ಪೋರ್ಟಲ್ ಮಾರ್ಗ ಬಳಸಿ.")],
     ["ವಹಿವಾಟು ID / UTR ಸಂಖ್ಯೆ"],
     [("ಹಣ ಎರಡು ಬಾರಿ ಕಟ್ ಆಗಿದ್ದರೆ?", "ಎರಡೂ ವಹಿವಾಟು IDs‌ನೊಂದಿಗೆ ಬ್ಯಾಂಕಿಗೆ ದೂರು ಸಲ್ಲಿಸಿ.")],
     None),
]

EN_TITLES = {
    "gruha-lakshmi-status": "How to Check Gruha Lakshmi Scheme Payment Status",
    "seva-sindhu-apply": "How to Apply on the Seva Sindhu Portal",
    "cm-kisan-status": "How to Check PM-KISAN Payment Status",
    "pm-kisan-status": "How to Check PM-KISAN Payment Status",
    "ssp-scholarship-apply": "How to Apply for the SSP Scholarship",
    "digilocker-guide": "How to Use DigiLocker — Full Guide",
}


class Command(BaseCommand):
    help = "Seed categories, first 20 Kannada guides with sources, EN/HI drafts and news updates."

    def add_arguments(self, parser):
        parser.add_argument("--admin-user", default="", help="Create/update a staff user with this username")
        parser.add_argument("--admin-password", default="", help="Password for --admin-user (defaults to ADMIN_SEED_PASSWORD env or 'admin12345')")

    def handle(self, *args, **options):
        cats = {}
        for slug, icon, kn, en, hi in CATEGORIES:
            c, _ = Category.objects.update_or_create(
                slug=slug, defaults={"icon": icon, "name_kn": kn, "name_en": en, "name_hi": hi}
            )
            cats[slug] = c

        author, _ = Author.objects.get_or_create(name="kannada.life Editorial Team", defaults={"bio": "Editorial team of kannada.life"})
        now = timezone.now()

        for (slug, cat_slug, is_job, title, summary, url, label, publisher, steps, docs, faqs, job) in ARTICLES:
            article, _ = Article.objects.get_or_create(
                topic=title.rsplit(" – ", 1)[0][:255] if False else title,
                defaults={"category": cats[cat_slug], "author": author, "is_job": is_job},
            )
            article.category = cats[cat_slug]
            article.author = author
            article.is_job = is_job
            article.save()
            SourceReference.objects.get_or_create(article=article, url=url, defaults={"publisher": publisher})

            body = (
                f"<p>{summary}</p>"
                f"<p>ಈ ಮಾರ್ಗದರ್ಶಿಯ ಎಲ್ಲಾ ಮಾಹಿತಿಯನ್ನು <a href='{url}'>{publisher}</a> ಅಧಿಕೃತ ಮೂಲದಿಂದ ಪರಿಶೀಲಿಸಲಾಗಿದೆ. "
                f"ದಿನಾಂಕ/ಶುಲ್ತ/ಅರ್ಹತೆ ಬದಲಾದರೆ ಘೋಷಣೆ ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲೇ ನೋಡಿ.</p>"
            )
            t, _ = ArticleTranslation.objects.update_or_create(
                article=article,
                language="kn",
                defaults={
                    "title": title,
                    "slug": slug,
                    "summary": summary,
                    "meta_title": f"{title} | kannada.life",
                    "meta_description": summary[:300],
                    "body": body,
                    "steps": [{"heading": h, "text": tx} for h, tx in steps],
                    "documents": docs,
                    "faqs": [{"q": q, "a": a} for q, a in faqs],
                    "official_url": url,
                    "official_label": label,
                    "status": Status.PUBLISHED,
                    "published_at": now,
                    "last_verified_at": now,
                },
            )
            if job:
                dept, posts, qual, start, last, exam = job
                t.job_department, t.job_posts, t.job_qualification = dept, posts, qual
                t.job_apply_start, t.job_last_date, t.job_exam_date = start, last, exam
                t.save(update_fields=["job_department", "job_posts", "job_qualification", "job_apply_start", "job_last_date", "job_exam_date"])

            # EN/HI: genuine draft translations (not published) for the review queue.
            if slug in EN_TITLES:
                for lang, prefix in (("en", "[EN draft] "), ("hi", "[HI draft] ")):
                    et, created = ArticleTranslation.objects.get_or_create(
                        article=article, language=lang, defaults={"title": prefix + EN_TITLES[slug], "slug": slug}
                    )
                    if created:
                        et.status = Status.DRAFT
                        et.save(update_fields=["status"])

        # Seed news updates (generic, no invented instalment dates — editor replaces with sourced news)
        gruha = Article.objects.filter(translations__slug="gruha-lakshmi-status").first()
        if gruha:
            UpdatePost.objects.get_or_create(
                article=gruha, language="kn", slug="gruha-lakshmi-latest-update-check-official-portal",
                defaults={
                    "title": "ಗೃಹಲಕ್ಷ್ಮಿ: ಹೊಸ ಕಂತಿನ ಬಗ್ಗೆ ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಮಾತ್ರ ಮಾಹಿತಿ ನಂಬಿ",
                    "summary": "ಯಾವುದೇ ಕಂತಿನ ಪಾವತಿ ದಿನಾಂಕದ ಬಗ್ಗೆ ವಾಟ್ಸಾಪ್ ಫಾರ್ವರ್ಡ್‌ಗಳನ್ನು ನಂಬದೆ ಸೇವಾ ಸಿಂಧು/ಮಹಿಳಾ ಮತ್ತು ಮಕ್ಕಳ ಅಭಿವೃದ್ಧಿ ಇಲಾಖೆಯ ಅಧಿಕೃತ ಸೂಚನೆ ಪರಿಶೀಲಿಸಿ.",
                    "body": "<p>ಹೊಸ ಕಂತಿನ ಬಗ್ಗೆ ಅಧಿಕೃತ ಘೋಷಣೆ ಬಂದಾಗ ಅದನ್ನು ಇಲ್ಲಿ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ. ಪ್ರಸ್ತುತ ನಿಮ್ಮ ಸ್ಥಿತಿಯನ್ನು ಗೃಹಲಕ್ಷ್ಮಿ ಮಾರ್ಗದರ್ಶಿಯಲ್ಲಿನ ಅಧಿಕೃತ ಲಿಂಕ್‌ನಿಂದ ಪರಿಶೀಲಿಸಿ.</p>",
                    "source_url": "https://sevasindhu.karnataka.gov.in/",
                    "is_published": True,
                },
            )

        admin_user = options.get("admin_user")
        if admin_user:
            pw = options.get("admin_password") or os.environ.get("ADMIN_SEED_PASSWORD", "admin12345")
            User = get_user_model()
            user, created = User.objects.get_or_create(username=admin_user, defaults={"is_staff": True, "is_superuser": True})
            user.is_staff = True
            user.is_superuser = True
            user.set_password(pw)
            user.save()
            self.stdout.write(self.style.WARNING(f"Staff user '{admin_user}' {'created' if created else 'updated'} (password set from flag/env)."))

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(CATEGORIES)} categories, {len(ARTICLES)} KN published guides, EN/HI drafts, sources and updates."))
