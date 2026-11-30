"""Modèles de langage GRATUITS, utilisés seulement en secours quand les règles ne comprennent pas.

Deux familles :
  - Ollama (local, gratuit, open source)  : POST {base}/api/chat
  - API compatible OpenAI (Groq, Together AI, Hugging Face, OpenRouter...) : POST {base}/chat/completions

⚠ Incertitude documentée : les URL, les noms de modèles et les quotas des offres gratuites changent.
Les valeurs par défaut ci-dessous sont des points de départ ; vérifiez la page de chaque fournisseur et
fixez LLM_MODEL / LLM_BASE_URL dans .env. Si l'appel échoue, le moteur retombe sur la réponse de repli
(jamais d'erreur visible pour le client).
"""
from __future__ import annotations

import json
import logging
import re
import urllib.error
import urllib.request
from typing import Protocol

from .base import Business
from .knowledge import price_text

log = logging.getLogger("line_agent.llm")

# fournisseur → (base_url, modèle par défaut — à vérifier chez le fournisseur)
PRESETS: dict[str, tuple[str, str]] = {
    "ollama": ("http://localhost:11434", "qwen2.5:3b"),
    "groq": ("https://api.groq.com/openai/v1", "llama-3.1-8b-instant"),
    "together": ("https://api.together.xyz/v1", "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free"),
    "huggingface": ("https://router.huggingface.co/v1", "meta-llama/Llama-3.1-8B-Instruct"),
    "openai_compat": ("", ""),
}

SYSTEM_TEMPLATE = (
    "You are the LINE chat assistant of a small business in Thailand. Answer the customer in the SAME language "
    "as their message (Thai or English), politely, in at most 3 short sentences, with at most one emoji.\n"
    "Use ONLY the facts below. Never invent prices, hours, dishes, promotions, or policies. If the answer is not "
    "in the facts, reply exactly: UNKNOWN\n\nFACTS:\n{facts}"
)


class LlmClient(Protocol):
    def generate(self, system: str, user: str) -> str | None: ...


def _post_json(url: str, payload: dict, headers: dict, timeout: int) -> dict | None:
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        log.warning("LLM call failed: %s", exc)
        return None


class OllamaClient:
    def __init__(self, base_url: str, model: str, timeout: int = 8):
        self.base, self.model, self.timeout = base_url.rstrip("/"), model, timeout

    def generate(self, system: str, user: str) -> str | None:
        data = _post_json(f"{self.base}/api/chat", {
            "model": self.model, "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "options": {"temperature": 0.2, "num_predict": 220},
        }, {}, self.timeout)
        try:
            return (data or {})["message"]["content"]
        except (KeyError, TypeError):
            return None


class OpenAICompatClient:
    def __init__(self, base_url: str, model: str, api_key: str, timeout: int = 8):
        self.base, self.model, self.key, self.timeout = base_url.rstrip("/"), model, api_key, timeout

    def generate(self, system: str, user: str) -> str | None:
        headers = {"Authorization": f"Bearer {self.key}"} if self.key else {}
        data = _post_json(f"{self.base}/chat/completions", {
            "model": self.model, "temperature": 0.2, "max_tokens": 220,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }, headers, self.timeout)
        try:
            return (data or {})["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            return None


def build_client(provider: str, model: str = "", base_url: str = "", api_key: str = "", timeout: int = 8
                 ) -> LlmClient | None:
    """Construit le client demandé ; None si 'none' ou configuration incomplète."""
    provider = (provider or "none").lower()
    if provider in ("", "none", "off"):
        return None
    base_default, model_default = PRESETS.get(provider, ("", ""))
    base, mdl = base_url or base_default, model or model_default
    if not base or not mdl:
        log.warning("LLM_PROVIDER=%s but base URL or model missing: LLM disabled", provider)
        return None
    if provider == "ollama":
        return OllamaClient(base, mdl, timeout)
    if not api_key:
        log.warning("LLM_PROVIDER=%s needs LLM_API_KEY: LLM disabled", provider)
        return None
    return OpenAICompatClient(base, mdl, api_key, timeout)


_PRICE_RE = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(?:฿|บาท|baht|thb)", re.I)


def sanitize(answer: str | None, b: Business) -> str | None:
    """Rejette les réponses vides, 'UNKNOWN', ou contenant un prix qui n'est pas dans le menu."""
    if not answer:
        return None
    ans = answer.strip()
    if not ans or ans.upper().startswith("UNKNOWN") or len(ans) > 900:
        return None
    known = {price_text(it.price).replace("฿", "") for it in b.menu if it.price is not None}
    known |= {str(int(it.price)) for it in b.menu if it.price is not None and float(it.price).is_integer()}
    faq_text = " ".join(f.answer for f in b.faqs)
    for m in _PRICE_RE.finditer(ans):
        num = m.group(1).replace(",", "")
        if num not in known and num not in faq_text.replace(",", ""):
            log.info("LLM answer rejected: unknown price %s", num)
            return None
    return ans
