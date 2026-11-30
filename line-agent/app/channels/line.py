"""Canal LINE Messaging API (réponses, push, profil) + lecture des événements du webhook.

Points de l'API utilisés (documentation officielle : developers.line.biz/en/reference/messaging-api) :
  POST https://api.line.me/v2/bot/message/reply   {replyToken, messages:[{type:"text",text}]}
  POST https://api.line.me/v2/bot/message/push    {to, messages:[...]}
  GET  https://api.line.me/v2/bot/profile/{userId}
Authentification : en-tête « Authorization: Bearer <channel access token> ».
Limites connues : 5 messages max par appel, 5000 caractères max par message texte. Les erreurs réseau ne
lèvent jamais d'exception : on renvoie False et on journalise (le webhook doit toujours répondre 200).
⚠ Le quota de messages « push » dépend du plan du compte officiel : à vérifier chez LINE (voir README).
"""
from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request

log = logging.getLogger("line_agent.line")
API = "https://api.line.me/v2/bot"
MAX_TEXT = 4900


def _split(text: str) -> list[str]:
    """Découpe un long texte en messages < 5000 caractères (coupe sur les sauts de ligne)."""
    text = text.strip() or "…"
    parts: list[str] = []
    while len(text) > MAX_TEXT:
        cut = text.rfind("\n", 0, MAX_TEXT)
        cut = cut if cut > 1000 else MAX_TEXT
        parts.append(text[:cut].strip())
        text = text[cut:].strip()
    parts.append(text)
    return parts[:5]


class LineChannel:
    def __init__(self, access_token: str, timeout: int = 8):
        self.token, self.timeout = access_token, timeout

    def _call(self, method: str, path: str, payload: dict | None = None) -> dict | None:
        if not self.token:
            log.warning("LINE access token missing: message not sent")
            return None
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(f"{API}{path}", data=data, method=method, headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8") or "{}"
                return json.loads(body)
        except urllib.error.HTTPError as exc:
            log.warning("LINE API %s %s -> HTTP %s %s", method, path, exc.code, exc.read()[:200])
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            log.warning("LINE API %s %s failed: %s", method, path, exc)
        return None

    def reply(self, reply_token: str, text: str) -> bool:
        msgs = [{"type": "text", "text": p} for p in _split(text)]
        return self._call("POST", "/message/reply", {"replyToken": reply_token, "messages": msgs}) is not None

    def push(self, user_id: str, text: str) -> bool:
        msgs = [{"type": "text", "text": p} for p in _split(text)]
        return self._call("POST", "/message/push", {"to": user_id, "messages": msgs}) is not None

    def profile(self, user_id: str) -> dict:
        return self._call("GET", f"/profile/{user_id}") or {}


def parse_events(payload: dict) -> list[dict]:
    """Normalise les événements du webhook en dicts simples.

    Renvoie [{type: 'message'|'follow'|'unfollow', user_id, reply_token, text, event_id, kind}], où kind vaut
    'text' ou le type de média (image, sticker...). Les événements sans userId (groupes anonymes) sont ignorés.
    """
    out: list[dict] = []
    for ev in payload.get("events") or []:
        if not isinstance(ev, dict):
            continue
        src = ev.get("source") or {}
        uid = src.get("userId")
        etype = ev.get("type")
        if not uid or etype not in ("message", "follow", "unfollow"):
            continue
        item = {"type": etype, "user_id": uid, "reply_token": ev.get("replyToken", ""),
                "event_id": ev.get("webhookEventId", ""), "text": "", "kind": ""}
        if etype == "message":
            msg = ev.get("message") or {}
            item["kind"] = msg.get("type", "")
            item["text"] = msg.get("text", "") if msg.get("type") == "text" else ""
        out.append(item)
    return out
