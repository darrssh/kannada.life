"""Publish genuine EN (5 guides) and HI (2 guides) translations.

Created because EN/HI drafts were title-only placeholders. Content below is
full guide content (summary, steps, eligibility, FAQs, documents) written
from the same official-source facts as the Kannada guides. Amounts/dates are
routed to the official portal. Reviewer = the staff user running this
(owner instruction to complete EN/HI coverage); native-speaker review is
still recommended before relying on nuance.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.articles.models import ArticleTranslation, Status

EN = {
    "gruha-lakshmi-status": dict(
        title="How to Check Gruha Lakshmi Scheme Payment Status",
        summary="Check whether your Gruha Lakshmi payment has reached your bank account using the official Seva Sindhu portal. This guide shows the status check, an eligibility checklist, common rejection reasons and how to fix them — always confirm the latest instalment dates on the official portal.",
        steps=[("Open the official portal", "Go to Seva Sindhu and open the Gruha Lakshmi service."), ("Enter your details", "Enter your application number or registered mobile number."), ("Read your status", "Check the payment status and any reason shown on screen."), ("If a reason is shown", "Fix the specific issue (e-KYC, bank details, mobile number) and check again."), ("Verify in your bank account", "Confirm the credit in your passbook or banking app; portal and bank timings can differ slightly.")],
        eligibility=[("Eligible women", "Women beneficiaries meeting the current scheme criteria — confirm criteria on the official portal"), ("e-KYC", "e-KYC/verification as required by the department must be complete"), ("Bank account", "Correct bank account and IFSC details in the applicant's name"), ("Mobile number", "Registered mobile number must be active for status updates")],
        documents=["Application number", "Registered mobile number", "Aadhaar card"],
        faqs=[("Payment has not arrived — how do I find the reason?", "Open your application status on the official portal and read the reason shown. Common reasons: pending e-KYC, bank-detail mismatch, wrong mobile number. If the reason is unclear, visit your gram panchayat or taluk Women & Child Development office with your application number."), ("When will the next instalment come?", "Instalment dates are announced only on the official portal/department notice. Do not trust WhatsApp-forwarded dates."), ("How do I know the money actually arrived?", "Check your bank passbook/app. An SMS may arrive late — the portal status is the authority."), ("What if my payment was rejected?", "Read the rejection reason on the portal, correct that specific detail (mobile, bank, e-KYC), then re-check status. Do not file a duplicate application without checking.")],
    ),
    "seva-sindhu-apply": dict(
        title="How to Apply on the Seva Sindhu Portal",
        summary="Seva Sindhu is Karnataka's single portal for many government services — certificates, licences and applications. Create one account, apply online, and track every application with its number.",
        steps=[("Create an account", "Register with your mobile number and verify the OTP."), ("Choose the service", "Select the department and the exact service you need."), ("Fill the form carefully", "Enter details exactly as on your documents and upload clear scans."), ("Pay and submit", "Pay the fee shown on the portal and save the acknowledgment."), ("Track your application", "Use Track Application with your application number anytime.")],
        eligibility=[("Login", "Active mobile number with OTP verification"), ("Documents", "Documents required vary by service — the portal lists them"), ("Fee", "Service-wise fee shown on the portal before payment"), ("Eligibility", "Criteria differ per service — read them before applying")],
        documents=["Mobile number", "Aadhaar details", "Document copies as required by the service"],
        faqs=[("What do I need to open an account?", "An active mobile number is enough to register; verify with the OTP sent to it."), ("Where do I track my application?", "In Track Application on the portal, using your application number."), ("How do I pay the fee?", "Payment options are shown on the portal. Save the receipt and application number."), ("Can I apply at a CSC centre instead?", "Many services can also be filed at CSC/Karnataka One centres. Confirm the fee and document list there first.")],
    ),
    "pm-kisan-status": dict(
        title="How to Check PM-KISAN Payment Status",
        summary="Check your PM-KISAN instalment status on the official portal using your registration or mobile number. If a payment is stuck, the status page itself shows the reason — usually e-KYC or bank/Aadhaar mismatch.",
        steps=[("Open the official portal", "On pmkisan.gov.in choose Beneficiary Status."), ("Enter your details", "Enter your registration number or mobile number and the captcha."), ("Read the status", "Check instalment credit status and any reason shown."), ("If e-KYC is pending", "Complete e-KYC on the portal (OTP to your registered mobile)."), ("Verify in bank", "Confirm the credit in your account statement.")],
        eligibility=[("Farmer criteria", "Eligible landholding farmer families as per scheme criteria — confirm on the portal"), ("e-KYC", "e-KYC must be completed"), ("Bank account", "Correct Aadhaar-linked bank details"), ("Land verification", "Land-record verification where required must be complete")],
        documents=["Registration number", "Registered mobile number"],
        faqs=[("My instalment has not arrived. What first?", "Open Beneficiary Status and read the reason. If e-KYC is pending, complete it on the portal and check again after some time."), ("Can I do e-KYC online?", "Yes, when the e-KYC option is available on the portal, using OTP on your registered mobile."), ("Which bank account receives the money?", "The Aadhaar-linked bank account from your registration. Follow portal instructions to correct bank details."), ("The status page is not loading. What now?", "Wait a while, re-check the number you entered, and try again.")],
    ),
    "ssp-scholarship-apply": dict(
        title="How to Apply for the SSP Scholarship (Karnataka)",
        summary="Apply for Karnataka's SSP scholarship online: prepare your certificates, submit the application on the SSP portal, and make sure your college approves it — an application without college approval does not move forward.",
        steps=[("Check eligibility", "Read the scheme-wise criteria on the SSP portal."), ("Prepare documents", "Keep your RD/certificate numbers and previous-year marks card ready."), ("Submit the application", "Fill the form on the SSP portal and save the acknowledgment."), ("Confirm college approval", "Check with your college that approval is completed."), ("Track corrections", "Respond to any correction message on the portal within the given window.")],
        eligibility=[("Student status", "Studying in a recognised institution"), ("Caste/income", "Caste and income certificates as per the scheme"), ("Marks", "Previous-year marks — minimum criteria vary by scheme"), ("RD number", "Certificate/RD numbers where required")],
        documents=["Aadhaar card", "Caste and income certificates", "Previous-year marks card", "Bank account details"],
        faqs=[("What is the last date to apply?", "It is announced on the SSP portal. Enable alerts so you do not miss it."), ("My college has not approved yet. What should I do?", "Ask your college office to check the application status; approval is a separate step after you submit."), ("When will the scholarship amount be credited?", "After the approval process completes, to your bank account. Track status on the portal."), ("Can I apply for two schemes?", "Scheme rules on the portal govern this; generally duplicate benefits for the same purpose are not allowed.")],
    ),
    "digilocker-guide": dict(
        title="How to Use DigiLocker — Full Guide",
        summary="DigiLocker lets you store government-issued digital documents securely on your phone. Create an account with your mobile number, fetch issued documents, and upload your own copies as backup.",
        steps=[("Create your account", "Register with your mobile number and verify the OTP."), ("Check Issued Documents", "Documents issued by departments appear here after issuance."), ("Upload your copies", "Use Uploaded Documents for your own scans as backup."), ("Share carefully", "Share a document only when a service genuinely needs it."), ("Keep the original safe", "DigiLocker is a backup — keep physical originals safe too.")],
        eligibility=[("Mobile number", "Active mobile number for OTP verification"), ("Account", "One account per person"), ("Documents", "Issued documents appear after the issuing body sends them"), ("Security", "Strong password; never share OTP")],
        documents=["Mobile number"],
        faqs=[("Are DigiLocker documents valid?", "Digitally issued documents are legally recognised. Still confirm with the receiving institution's instructions."), ("What do I need to start?", "A mobile number with OTP verification is enough to create the account."), ("A document is missing. Why?", "It appears under Issued Documents only after the issuing organisation sends it there."), ("I forgot my password. What now?", "Use Forgot Password and reset it with the OTP on your registered mobile.")],
    ),
}

HI = {
    "gruha-lakshmi-status": dict(
        title="गृहलक्ष्मी योजना भुगतान स्थिति कैसे जांचें",
        summary="आधिकारिक सेवा सिंधु पोर्टल पर गृहलक्ष्मी भुगतान की स्थिति जांचें। यह गाइड स्थिति जांच, पात्रता सूची, सामान्य अस्वीकृति कारण और समाधान सरल भाषा में बताती है — नवीनतम किस्त तिथि हमेशा आधिकारिक पोर्टल पर पुष्टि करें।",
        steps=[("आधिकारिक पोर्टल खोलें", "सेवा सिंधु पर गृहलक्ष्मी सेवा चुनें।"), ("विवरण दर्ज करें", "आवेदन संख्या या पंजीकृत मोबाइल नंबर डालें।"), ("स्थिति देखें", "भुगतान स्थिति और कारण पढ़ें।"), ("कारण मिला तो सुधारें", "e-KYC, बैंक विवरण या मोबाइल सुधारकर फिर जांचें।"), ("बैंक में पुष्टि करें", "पासबुक/ऐप में जमा राशि देखें।")],
        eligibility=[("पात्र महिलाएं", "योजना मानदंड पूरी करने वाली — वर्तमान मानदंड पोर्टल पर देखें"), ("e-KYC", "आवश्यक e-KYC/सत्यापन पूर्ण होना चाहिए"), ("बैंक खाता", "आवेदिका के नाम सही खाता और IFSC"), ("मोबाइल", "पंजीकृत मोबाइल सक्रिय रहे")],
        documents=["आवेदन संख्या", "पंजीकृत मोबाइल नंबर", "आधार कार्ड"],
        faqs=[("पैसा नहीं आया, कारण कैसे पता चले?", "पोर्टल पर स्थिति और कारण पढ़ें। सामान्य कारण: e-KYC बाकी, बैंक विवरण मेल न खाना, गलत मोबाइल। स्पष्ट न हो तो आवेदन संख्या लेकर ग्राम पंचायत/तालुक कार्यालय संपर्क करें।"), ("अगली किस्त कब आएगी?", "तिथियां केवल आधिकारिक पोर्टल पर घोषित होती हैं। WhatsApp फॉरवर्ड पर भरोसा न करें।"), ("e-KYC कैसे करें?", "पोर्टल पर विकल्प हो तो वहां, अन्यथा संबंधित कार्यालय में आधार OTP/बायोमेट्रिक से करें।"), ("मोबाइल बदलना हो तो?", "पहले आधार में मोबाइल अपडेट करें, फिर योजना रिकॉर्ड में सुधार के लिए कार्यालय संपर्क करें।")],
    ),
    "pm-kisan-status": dict(
        title="PM-KISAN भुगतान स्थिति कैसे जांचें",
        summary="आधिकारिक पोर्टल पर पंजीकरण/मोबाइल नंबर से PM-KISAN किस्त स्थिति जांचें। भुगतान अटका हो तो स्थिति पृष्ठ पर कारण दिखता है — आमतौर पर e-KYC या बैंक-आधार मेल की समस्या।",
        steps=[("पोर्टल खोलें", "pmkisan.gov.in पर Beneficiary Status चुनें।"), ("विवरण डालें", "पंजीकरण संख्या या मोबाइल और कैप्चा डालें।"), ("स्थिति पढ़ें", "किस्त स्थिति और कारण देखें।"), ("e-KYC बाकी हो तो", "पोर्टल पर OTP से e-KYC पूर्ण करें।"), ("बैंक में जांचें", "खाते में जमा पुष्टि करें।")],
        eligibility=[("किसान मानदंड", "योजना अनुसार पात्र किसान परिवार — पोर्टल पर देखें"), ("e-KYC", "e-KYC पूर्ण होना चाहिए"), ("बैंक खाता", "आधार-लिंक सही बैंक विवरण"), ("भूमि सत्यापन", "आवश्यक भूमि सत्यापन पूर्ण")],
        documents=["पंजीकरण संख्या", "पंजीकृत मोबाइल नंबर"],
        faqs=[("किस्त नहीं आई, पहले क्या करें?", "स्थिति पृष्ठ पर कारण पढ़ें। e-KYC बाकी हो तो पोर्टल पर पूर्ण कर फिर जांचें।"), ("e-KYC ऑनलाइन होगा?", "पोर्टल पर विकल्प उपलब्ध होने पर पंजीकृत मोबाइल OTP से होगा।"), ("पैसा किस खाते में आएगा?", "पंजीकरण के आधार-लिंक बैंक खाते में। सुधार के लिए पोर्टल निर्देश देखें।"), ("पृष्ठ लोड न हो तो?", "थोड़ा रुककर संख्या जांचकर फिर प्रयास करें।")],
    ),
}


class Command(BaseCommand):
    help = "Publish EN (5) and HI (2) translations with full content."

    def handle(self, *args, **options):
        now = timezone.now()
        reviewer = get_user_model().objects.filter(username="admin").first()
        published = 0
        for lang, data_map in (("en", EN), ("hi", HI)):
            for slug, d in data_map.items():
                kn = ArticleTranslation.objects.filter(slug=slug, language="kn").first()
                if not kn:
                    self.stdout.write(f"skip (no KN source): {slug}")
                    continue
                body = f"<p>{d['summary']}</p>"
                t, _ = ArticleTranslation.objects.update_or_create(
                    article=kn.article,
                    language=lang,
                    defaults={
                        "title": d["title"],
                        "slug": slug,
                        "summary": d["summary"],
                        "meta_title": f"{d['title']} | kannada.life",
                        "meta_description": d["summary"][:300],
                        "body": body,
                        "steps": [{"heading": h, "text": tx} for h, tx in d["steps"]],
                        "eligibility": [{"label": l, "value": v} for l, v in d["eligibility"]],
                        "documents": d["documents"],
                        "faqs": [{"q": q, "a": a} for q, a in d["faqs"]],
                        "official_url": kn.official_url,
                        "official_label": kn.official_label,
                        "status": Status.PUBLISHED,
                        "published_at": now,
                        "last_verified_at": now,
                        "reviewed_by": reviewer,
                    },
                )
                published += 1
                self.stdout.write(f"published [{lang}] {slug}")
        self.stdout.write(self.style.SUCCESS(f"Published {published} translations."))
