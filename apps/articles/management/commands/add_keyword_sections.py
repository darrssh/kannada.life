"""Append a natural keyword-variants section to each KN guide (SEO pass 2).

Each paragraph weaves the phrases people actually search — Kannada script,
transliteration and English — into helpful prose (no stuffing lists).
Idempotent via <!-- kw-v1 --> marker.
"""
from django.core.management.base import BaseCommand

from apps.articles.models import ArticleTranslation, Status

SECTIONS = {
    "gruha-lakshmi-status": "ಜನರು ಈ ಮಾಹಿತಿಯನ್ನು ಗೃಹಲಕ್ಷ್ಮಿ ಸ್ಟೇಟಸ್ ಚೆಕ್, Gruha Lakshmi payment status, ಗೃಹಲಕ್ಷ್ಮಿ ಹಣ ಬಂದಿದೆಯೇ, ಗೃಹಲಕ್ಷ್ಮಿ 2000 ರೂಪಾಯಿ ಸ್ಥಿತಿ ಮತ್ತು Gruha Lakshmi application status ಎಂಬ ಹೆಸರುಗಳಲ್ಲಿಯೂ ಹುಡುಕುತ್ತಾರೆ. ನೀವು ಯಾವ ಹೆಸರಿನಲ್ಲಿ ಹುಡುಕಿದರೂ, ಉತ್ತರ ಒಂದೇ: ನಿಮ್ಮ ಅರ್ಜಿ ಸಂಖ್ಯೆಯೊಂದಿಗೆ ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸುವುದೇ ಸರಿಯಾದ ಮಾರ್ಗ. ಹಣ ಜಮಾ ಆಗದಿದ್ದರೆ ಅದರ ಕಾರಣವನ್ನು ಓದಿ ಸರಿಪಡಿಸುವುದು ಮುಖ್ಯ.",
    "seva-sindhu-apply": "ಸೇವಾ ಸಿಂಧು ಅರ್ಜಿ, Seva Sindhu online apply, ಸೇವಾ ಸಿಂಧು ಲಾಗಿನ್ ಮತ್ತು Seva Sindhu application tracking ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಉತ್ತರ ನೀಡುತ್ತದೆ. ಒಮ್ಮೆ ಖಾತೆ ತೆರೆದರೆ ಪ್ರಮಾಣಪತ್ರಗಳಿಂದ ಹಿಡಿದು ಇಲಾಖಾ ಸೇವೆಗಳವರೆಗೆ ಅನೇಕ ಸೇವೆಗಳಿಗೆ ಅದೇ ಖಾತೆ ಬಳಸಬಹುದು. ಅರ್ಜಿ ಸಂಖ್ಯೆಯನ್ನು ಉಳಿಸಿಕೊಂಡರೆ ಯಾವಾಗ ಬೇಕಾದರೂ ಸ್ಥಿತಿ ನೋಡಬಹುದು.",
    "new-ration-card": "ಹೊಸ ರೇಷನ್ ಕಾರ್ಡ್ ಅರ್ಜಿ, new ration card apply Karnataka, ರೇಷನ್ ಕಾರ್ಡ್‌ಗೆ ಅರ್ಜಿ ಹೇಗೆ ಮತ್ತು ration card eligibility ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಉಪಯುಕ್ತ. ಕುಟುಂಬದ ಎಲ್ಲಾ ಸದಸ್ಯರ ವಿವರಗಳನ್ನು ಸರಿಯಾಗಿ ನೀಡುವುದೇ ಅರ್ಜಿ ವೇಗವಾಗಿ ಮುನ್ನಡೆಯುವ ದಾರಿ.",
    "ration-card-name-correction": "ರೇಷನ್ ಕಾರ್ಡ್ ಹೆಸರು ತಿದ್ದುಪಡಿ, ration card name correction, ರೇಷನ್ ಕಾರ್ಡ್‌ನಲ್ಲಿ ತಪ್ಪು ಹೆಸರು ಸರಿಪಡಿಸುವುದು ಹೇಗೆ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಇದು ಉತ್ತರ. ಆಧಾರ್‌ನಲ್ಲಿರುವ ಹೆಸರಿನ ಕಾಗುಣಿತವನ್ನೇ ಬಳಸುವುದು ತಿದ್ದುಪಡಿ ತಿರಸ್ಕಾರವನ್ನು ತಪ್ಪಿಸುತ್ತದೆ.",
    "caste-income-certificate": "ಜಾತಿ ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ, caste income certificate apply, ಜಾತಿ ಪ್ರಮಾಣಪತ್ರ ಹೇಗೆ ಪಡೆಯುವುದು ಮತ್ತು income certificate Karnataka ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಎರಡೂ ಪ್ರಮಾಣಪತ್ರಗಳಿಗೆ ಬೇಕಾದ ದಾಖಲೆಗಳು ಬೇರೆ ಬೇರೆ ಇರಬಹುದು ಎಂಬುದನ್ನು ಗಮನಿಸಿ.",
    "pm-kisan-status": "PM-KISAN ಸ್ಟೇಟಸ್, PM Kisan payment status check, ಪಿಎಂ ಕಿಸಾನ್ ಹಣ ಬಂತಾ ಮತ್ತು PM-KISAN e-KYC ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಉತ್ತರಿಸುತ್ತದೆ. ಕಂತು ಬಾರದಿದ್ದರೆ ಊಹೆ ಮಾಡದೆ ಸ್ಥಿತಿ ಪುಟದ ಕಾರಣವನ್ನು ಓದಿ ಅದನ್ನು ಸರಿಪಡಿಸಿ.",
    "aadhaar-mobile-update": "ಆಧಾರ್ ಮೊಬೈಲ್ ನಂಬರ್ ಅಪ್‌ಡೇಟ್, Aadhaar mobile number update online ಮತ್ತು ಆಧಾರ್‌ಗೆ ಮೊಬೈಲ್ ಲಿಂಕ್ ಮಾಡುವುದು ಹೇಗೆ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಇದು ಉಪಯುಕ್ತ. OTP ಗೆ ಸರಿಯಾದ ಸಂಖ್ಯೆ ಇರುವುದು ಎಲ್ಲಾ ಆನ್‌ಲೈನ್ ಸೇವೆಗಳಿಗೂ ಆಧಾರ.",
    "karnataka-govt-job-notifications": "ಕರ್ನಾಟಕ ಸರ್ಕಾರಿ ಉದ್ಯೋಗಗಳು, Karnataka govt jobs 2026, KPSC KEA ನೇಮಕಾತಿ ಮತ್ತು ಹೊಸ ಸರ್ಕಾರಿ ನೋಟಿಫಿಕೇಶನ್ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಅಧಿಕೃತ ಮೂಲಗಳ ಪಟ್ಟಿಯನ್ನು ನೀಡುತ್ತದೆ. ವಾಟ್ಸಾಪ್ ಫಾರ್ವರ್ಡ್‌ಗಳನ್ನು ನಂಬದೆ ಅಧಿಕೃತ PDF ಓದಿ.",
    "kpsc-apply": "KPSC ಅರ್ಜಿ, KPSC apply online, KPSC ಪರೀಕ್ಷೆ ಅರ್ಹತೆ ಮತ್ತು KPSC application last date ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಕೊನೆಯ ದಿನಾಂಕ ಮತ್ತು ಶುಲ್ಕ ಪ್ರತಿ ಅಧಿಸೂಚನೆಯಲ್ಲಿ ಬದಲಾಗುವುದರಿಂದ ಅಧಿಸೂಚನೆಯನ್ನೇ ನೋಡಿ.",
    "karnataka-pdo-recruitment": "PDO ನೇಮಕಾತಿ, Karnataka PDO recruitment 2026, ಪಂಚಾಯತ್ ಅಭಿವೃದ್ಧಿ ಅಧಿಕಾರಿ ಅರ್ಹತೆ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಇದು ಉತ್ತರಿಸುತ್ತದೆ. ಪ್ರಸ್ತುತ ಅಧಿಸೂಚನೆ ಇದೆಯೇ ಎಂಬುದನ್ನು ಅಧಿಕೃತ ಮಂಡಳಿಯ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲೇ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
    "karnataka-police-recruitment": "ಕರ್ನಾಟಕ ಪೊಲೀಸ್ ನೇಮಕಾತಿ, Karnataka police constable recruitment, PSI ಕಾನ್ಸ್‌ಟೇಬಲ್ ಅರ್ಹತೆ ಮತ್ತು ದೈಹಿಕ ಮಾನದಂಡ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಉಪಯುಕ್ತ. ಮಾನದಂಡಗಳು ಅಧಿಸೂಚನೆಯಲ್ಲಿಯೇ ಇರುತ್ತವೆ.",
    "ssp-scholarship-apply": "SSP ವಿದ್ಯಾರ್ಥಿವೇತನ, SSP scholarship apply online, SSP renewal ಮತ್ತು ವಿದ್ಯಾರ್ಥಿವೇತನ ಕೊನೆಯ ದಿನಾಂಕ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಕಾಲೇಜು ದೃಢೀಕರಣ ಹಂತವನ್ನು ಮರೆಯಬೇಡಿ.",
    "scholarship-renewal": "ವಿದ್ಯಾರ್ಥಿವೇತನ ರಿನ್ಯೂ, scholarship renewal SSP, SSP correction ಮತ್ತು NSP renewal ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಇದು ಉತ್ತರಿಸುತ್ತದೆ. ತಿದ್ದುಪಡಿ ಸಂದೇಶ ಬಂದರೆ ಅವಧಿಯೊಳಗೆ ದಾಖಲೆ ಸಲ್ಲಿಸುವುದು ಅತಿ ಮುಖ್ಯ.",
    "kea-cet-counselling": "KCET ಕೌನ್ಸೆಲಿಂಗ್, KEA CET counselling dates, CET ಆಯ್ಕೆ ಭರ್ತಿ ಮತ್ತು ಸೀಟ್ ಹಂಚಿಕೆ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಉಪಯುಕ್ತ. ವೇಳಾಪಟ್ಟಿ ಪ್ರತಿ ವರ್ಷ ಬದಲಾಗುವುದರಿಂದ KEA ಅಧಿಸೂಚನೆಯನ್ನೇ ನೋಡಿ.",
    "compress-pdf-mobile": "PDF ಸೈಜ್ ಕಡಿಮೆ ಮಾಡುವುದು, PDF compress online mobile, PDF ಗಾತ್ರ ಕಡಿಮೆ ಮಾಡುವ ಆ್ಯಪ್ ಮತ್ತು document size reduce ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಸೂಕ್ಷ್ಮ ದಾಖಲೆಗಳನ್ನು ಅಪರಿಚಿತ ಸೈಟ್‌ಗೆ ಕಳುಹಿಸುವ ಅಪಾಯವನ್ನು ಗಮನಿಸಿ.",
    "excel-to-pdf": "Excel ಅನ್ನು PDF ಆಗಿ ಪರಿವರ್ತಿಸುವುದು, Excel to PDF converter ಮತ್ತು Excel sheet PDF ಮಾಡುವುದು ಹೇಗೆ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಇದು ಉತ್ತರಿಸುತ್ತದೆ. ಉಳಿಸುವ ಮೊದಲು Print Preview ನೋಡಿದರೆ ಕಾಲಮ್ ಕಟ್ ಆಗುವುದನ್ನು ತಪ್ಪಿಸಬಹುದು.",
    "aadhaar-pdf-download": "ಆಧಾರ್ ಕಾರ್ಡ್ PDF ಡೌನ್‌ಲೋಡ್, Aadhaar PDF download myAadhaar ಮತ್ತು ಆಧಾರ್ OTP ಡೌನ್‌ಲೋಡ್ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಉಪಯುಕ್ತ. OTP ಅನ್ನು ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
    "digilocker-guide": "DigiLocker ಹೇಗೆ ಬಳಸುವುದು, DigiLocker account ಮತ್ತು ಮೊಬೈಲ್‌ನಲ್ಲಿ ದಾಖಲೆಗಳು ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಅಧಿಕೃತ ಡಿಜಿಟಲ್ ದಾಖಲೆಗಳನ್ನು ಒಂದೇ ಕಡೆ ಸುರಕ್ಷಿತವಾಗಿ ಇಡಲು ಇದು ಉತ್ತಮ ಮಾರ್ಗ.",
    "whatsapp-safety": "WhatsApp ಸುರಕ್ಷತೆ, WhatsApp ಖಾತೆ ಹ್ಯಾಕ್ ತಡೆಯುವುದು, two-step verification ಮತ್ತು OTP ಮೋಸ ಎಚ್ಚರಿಕೆ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಇದು ಉಪಯುಕ್ತ. ಯಾವುದೇ OTP ಅನ್ನು ಹಂಚಿಕೊಳ್ಳದಿರುವುದೇ ಮೊದಲ ರಕ್ಷಣೆ.",
    "upi-payment-failed": "UPI ಪೇಮೆಂಟ್ ಫೇಲ್, UPI payment failed money deducted, UPI ಹಣ ಹಿಂತಿರುಗುವುದು ಮತ್ತು UPI complaint ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಮಾರ್ಗದರ್ಶಿ ಉತ್ತರಿಸುತ್ತದೆ. ಮತ್ತೆ ಪಾವತಿಸುವ ಮೊದಲು ವಹಿವಾಟು ಸ್ಥಿತಿಯನ್ನು ಖಚಿತಪಡಿಸಿ.",
    "karnataka-pu-lecturer-recruitment-2026": "PU Lecturer ನೇಮಕಾತಿ 2026, Karnataka PU lecturer recruitment last date ಮತ್ತು PU lecturer apply online ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಕೊನೆಯ ದಿನಾಂಕ ಮತ್ತು ಹುದ್ದೆಗಳ ಸಂಖ್ಯೆಯನ್ನು ಅಧಿಕೃತ ಅಧಿಸೂಚನೆಯಲ್ಲಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
    "karnataka-student-free-bus-pass": "ಉಚಿತ ವಿದ್ಯಾರ್ಥಿ ಬಸ್ ಪಾಸ್, free student bus pass Karnataka ಮತ್ತು ವಿದ್ಯಾರ್ಥಿ ಬಸ್ ಪಾಸ್ ಅರ್ಜಿ ಎಂಬ ಹುಡುಕಾಟಗಳಿಗೆ ಈ ಪುಟ ಉಪಯುಕ್ತ. ನಿಮ್ಮ ಶಾಲೆ/ಕಾಲೇಜಿನ ಮೂಲಕ ಅರ್ಹತೆ ಮತ್ತು ಪ್ರಕ್ರಿಯೆಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
}


class Command(BaseCommand):
    help = "Append natural keyword-variant sections to KN guides (SEO pass 2). Idempotent."

    def handle(self, *args, **options):
        updated = 0
        for slug, paragraph in SECTIONS.items():
            t = ArticleTranslation.objects.filter(language="kn", slug=slug, status=Status.PUBLISHED).first()
            if not t:
                self.stdout.write(f"missing: {slug}")
                continue
            if "<!-- kw-v1 -->" in t.body:
                continue
            t.body += (
                "\n<!-- kw-v1 -->\n<h2>ಇನ್ನಷ್ಟು ಸಹಾಯಕ ಮಾಹಿತಿ</h2>\n"
                f"<p>{paragraph}</p>"
            )
            t.save(update_fields=["body", "updated_at"])
            updated += 1
        self.stdout.write(self.style.SUCCESS(f"Keyword sections added to {updated} guides."))
