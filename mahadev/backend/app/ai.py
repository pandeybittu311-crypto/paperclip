"""Model-independent AI layer.

One interface (`ai_complete`), three providers:
  - gemini   : Google Gemini API (primary, per master architecture)
  - openai   : any OpenAI-compatible endpoint (OpenAI, Ollama, vLLM, Groq, OpenRouter)
  - local    : deterministic rule engine so the whole platform works with ZERO keys

Swap providers via AI_PROVIDER in .env - no code changes anywhere else.
"""
import json
import re
from typing import Protocol

import httpx

from .config import get_settings

settings = get_settings()

SYSTEM_BASELINE = (
    "You are an AI employee of MAHADEV AI TECHNOLOGIES, an Indian AI automation agency "
    "serving local businesses (shops, schools, restaurants, clinics, real estate, salons, "
    "manufacturers, SMEs). Be concise, practical, and business-focused. Prefer Hindi-English "
    "(Hinglish) tone when the user writes in Hindi. Always propose the next concrete action. "
    "Never promise payments, publishing or data deletion without human approval."
)


class AIProvider(Protocol):
    async def complete(self, system: str, user: str) -> str: ...


# ------------------------------------------------------------------ Gemini
class GeminiProvider:
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def complete(self, system: str, user: str) -> str:
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
               f"{self.model}:generateContent?key={self.api_key}")
        body = {
            "system_instruction": {"parts": [{"text": f"{SYSTEM_BASELINE}\n{system}"}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1024},
        }
        async with httpx.AsyncClient(timeout=45) as client:
            r = await client.post(url, json=body)
            r.raise_for_status()
            data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


# ------------------------------------------------------------------ OpenAI-compatible
class OpenAICompatProvider:
    """Works with OpenAI, Groq, OpenRouter, Ollama (http://localhost:11434/v1), vLLM..."""

    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def complete(self, system: str, user: str) -> str:
        async with httpx.AsyncClient(timeout=45) as client:
            r = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": f"{SYSTEM_BASELINE}\n{system}"},
                        {"role": "user", "content": user},
                    ],
                    "temperature": 0.4,
                },
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()


# ------------------------------------------------------------------ Local deterministic engine
class LocalProvider:
    """Rule-based fallback. Zero cost, zero keys, always available.

    Produces genuinely useful structured output for the agency's core tasks
    (lead scoring, agent replies, weekly reports, proposals) using heuristics.
    """

    KEYWORD_VALUE = {
        "restaurant": 60, "school": 65, "coaching": 65, "clinic": 70, "hospital": 70,
        "salon": 45, "real estate": 80, "builder": 80, "manufacturer": 75,
        "distributor": 70, "retail": 40, "shop": 35, "cafe": 50, "photocopy": 30,
        "gym": 45, "hotel": 70, "institute": 60,
    }
    SIGNAL_WORDS = ["website", "automation", "whatsapp", "online", "delivery", "booking",
                    "billing", "software", "crm", "digital", "grow", "customers", "leads"]

    async def complete(self, system: str, user: str) -> str:
        text = user.lower()
        # --- lead scoring intent
        if "score" in system.lower() or "lead" in system.lower() and "score" in text:
            return json.dumps(self._score_lead(user), ensure_ascii=False)
        # --- report intent
        if "report" in system.lower():
            return self._report(user)
        # --- generic structured agent reply
        return self._reply(user)

    def _score_lead(self, text: str) -> dict:
        text_l = text.lower()
        score = 40
        industry_hit = ""
        for kw, pts in self.KEYWORD_VALUE.items():
            if kw in text_l:
                score = max(score, pts)
                industry_hit = kw
                break
        for w in self.SIGNAL_WORDS:
            if w in text_l:
                score += 4
        if re.search(r"(\b9[0-9]{9}\b|@\w+\.\w+)", text_l):
            score += 10  # reachable contact
        score = min(100, score)
        tier = "hot" if score >= 75 else "warm" if score >= 55 else "cold"
        next_step = {
            "hot": "Same-day WhatsApp call + free automation audit demo book karo.",
            "warm": "WhatsApp pe case study bhejo, 2 din me follow-up call.",
            "cold": "Instagram/Google Business follow-up sequence me daalo, weekly touch.",
        }[tier]
        reason = (f"industry={industry_hit or 'generic'}; contact reachable="
                  f"{'yes' if score >= 50 else 'unknown'}; signals matched; tier={tier}.")
        return {"score": score, "tier": tier, "reasoning": reason,
                "suggested_next_step": next_step}

    def _reply(self, user: str) -> str:
        text_l = user.lower()
        if any(k in text_l for k in ["price", "kitna", "cost", "charge", "rate"]):
            return ("Hamare packages: Starter Digital Upgrade ₹2,999-₹5,999 | Business "
                    "Automation ₹7,999-₹14,999 | AI Transformation ₹19,999-₹39,999 | Monthly "
                    "maintenance ₹999 se. Aapke business ke hisaab se exact quote demo call pe "
                    "mil jayega - free audit book karein?")
        if any(g in text_l for g in ["hi", "hello", "namaste", "hey", "नमस्ते"]):
            return ("Namaste! Main MAHADEV AI TECHNOLOGIES ka AI assistant hoon. "
                    "Hum local businesses ke liye websites, WhatsApp automation, AI agents "
                    "aur billing systems banate hain. Aapke business ke baare me 2 line bataiye - "
                    "main turant automation ideas dunga.")
        if any(k in text_l for k in ["booking", "appointment", "order"]):
            return ("Booking automation possible hai: WhatsApp AI receptionist + online "
                    "appointment page + automatic reminder. Setup 5-7 din me live ho jata hai. "
                    "Kya main aapke liye free audit schedule karun?")
        return ("Samajh gaya. Suggestion: 1) WhatsApp pe auto-reply + catalogue, 2) Google "
                "Business profile optimize, 3) simple billing/inventory app. Inse mahine ke "
                "20-40 ghante manual kaam bachte hain. Kaunsa pehle chahiye?")

    def _report(self, user: str) -> str:
        return ("AI Business Manager daily report: leads follow-up queue check karo, pending "
                "approvals clear karo, aur aaj ke 3 priority: 1) naye leads ko WhatsApp pe "
                "contact karo, 2) delivery progress update karo, 3) payment reminders bhejo.")


def get_ai_provider() -> AIProvider:
    if settings.ai_provider == "gemini" and settings.gemini_api_key:
        return GeminiProvider(settings.gemini_api_key, settings.gemini_model)
    if settings.ai_provider == "openai" and settings.openai_api_key:
        return OpenAICompatProvider(settings.openai_api_key,
                                    settings.openai_base_url, settings.openai_model)
    return LocalProvider()


async def ai_complete(system: str, user: str) -> str:
    provider = get_ai_provider()
    try:
        return await provider.complete(system, user)
    except Exception as exc:  # graceful degradation - never break a business flow
        fallback = LocalProvider()
        note = f"[{settings.ai_provider} unavailable: {type(exc).__name__}; used local engine]\n"
        return note + await fallback.complete(system, user)
