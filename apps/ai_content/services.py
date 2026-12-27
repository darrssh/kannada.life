"""
AI Writer service.

Hard rules (kannada.life.md §12.3):
- Ground every draft in the article's SourceReference rows. No sources -> refusal to draft facts.
- NEVER publish. Output always lands as DRAFT for human review, per language.
- If no LLM key is configured, produce a clearly-marked template draft from the
  topic + sources so the workflow is usable end-to-end offline.
"""

import json
import urllib.request

from django.conf import settings


def _call_llm(system, user):
    key = getattr(settings, "LLM_API_KEY", "")
    if not key:
        return None
    payload = json.dumps(
        {
            "model": settings.LLM_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.3,
        }
    ).encode()
    req = urllib.request.Request(
        f"{settings.LLM_BASE_URL}/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - trusted configured endpoint
        data = json.loads(resp.read().decode())
    return data["choices"][0]["message"]["content"]


SYSTEM = (
    "You write for kannada.life, a Kannada-first government-information site. "
    "Write simple, spoken Kannada (or the requested language). Use ONLY the facts in the provided sources. "
    "Never invent dates, amounts, eligibility, notifications or statistics. If a fact is missing, write "
    "'ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಖಚಿತಪಡಿಸಿ' style placeholder instead of guessing. "
    "Return JSON only: {\"title\": str, \"summary\": str, \"body_html\": str, \"faqs\": [{\"q\":str,\"a\":str}]}"
)


def generate_draft(article, language="kn", topic_hint=""):
    sources = list(article.sources.all())
    source_lines = "\n".join(f"- {s.publisher}: {s.url} (notification: {s.notification_no or '-'})" for s in sources)
    topic = topic_hint or article.topic
    user = f"Topic: {topic}\nLanguage: {language}\nOfficial sources:\n{source_lines or '(none provided)'}"
    raw = None
    provider = "template"
    model = "template-v1"
    try:
        raw = _call_llm(SYSTEM, user)
        if raw:
            provider = "llm"
            model = settings.LLM_MODEL
    except Exception as exc:  # fall back to template, record the error on the job
        raw = None
        provider = f"template (llm error: {exc})"

    if raw:
        try:
            parsed = json.loads(raw)
            return {
                "provider": provider,
                "model": model,
                "title": parsed.get("title", topic),
                "summary": parsed.get("summary", ""),
                "body": parsed.get("body_html", ""),
                "faqs": parsed.get("faqs", []),
                "prompt_refs": [s.url for s in sources],
                "needs_source_review": len(sources) == 0,
            }
        except Exception:
            pass

    # Template fallback: honest skeleton a human editor completes from the sources.
    body = (
        f"<p>[AI TEMPLATE DRAFT — EDITOR MUST COMPLETE FROM SOURCES BEFORE REVIEW]</p>"
        f"<p>Topic: {topic}</p>"
        f"<h2>ಆಧಾರ</h2><ul>" + "".join(f"<li><a href='{s.url}'>{s.publisher}</a></li>" for s in sources) + "</ul>"
        "<p>ಸಂಪಾದಕರು: ಮೂಲಗಳಿಂದ ಹಂತಗಳನ್ನು ಬರೆಯಿರಿ. ಯಾವುದೇ ದಿನಾಂಕ/ಮೊತ್ತ/ಅರ್ಹತೆಯನ್ನು ಮೂಲವಿಲ್ಲದೆ ಬರೆಯಬೇಡಿ.</p>"
    )
    return {
        "provider": provider,
        "model": model,
        "title": topic,
        "summary": "",
        "body": body,
        "faqs": [],
        "prompt_refs": [s.url for s in sources],
        "needs_source_review": len(sources) == 0,
    }
