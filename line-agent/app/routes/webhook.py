"""Webhook LINE : un URL par commerce → /webhook/{slug}.

Vérifie la signature X-Line-Signature, répond TOUJOURS 200 (sinon LINE réessaie), traite chaque événement.
La vérification du webhook dans la console LINE envoie `events: []` : on répond 200 sans rien faire.
"""
from __future__ import annotations

import json
import logging

from fastapi import APIRouter, HTTPException, Request

from .. import db
from ..channels.line import LineChannel, parse_events
from ..security import verify_line_signature
from ..services import conversation

router = APIRouter()
log = logging.getLogger("line_agent.webhook")


def process_payload(client: dict, payload: dict, channel) -> int:
    """Traite les événements d'un payload ; renvoie le nombre de réponses envoyées. Séparé pour les tests."""
    sent = 0
    for ev in parse_events(payload):
        if conversation.already_seen(ev["event_id"]):
            continue
        uid, token = ev["user_id"], ev["reply_token"]
        if ev["type"] == "unfollow":
            conversation.handle_unfollow(client, uid)
            continue
        if ev["type"] == "follow":
            text = conversation.handle_follow(client, uid, channel)
        elif conversation.rate_limited(client["id"], uid):
            continue
        else:
            text = conversation.handle_text(client, uid, ev["text"], channel)
        if token and text:
            if channel.reply(token, text):
                sent += 1
    return sent


@router.post("/webhook/{slug}")
async def line_webhook(slug: str, request: Request):
    client = db.get_client_by_slug(slug)
    if not client:
        raise HTTPException(404, "unknown client")
    body = await request.body()
    if not verify_line_signature(body, request.headers.get("x-line-signature"), client["line_channel_secret"]):
        raise HTTPException(403, "bad signature")
    try:
        payload = json.loads(body.decode("utf-8") or "{}")
    except ValueError:
        return {"ok": True}
    try:
        process_payload(client, payload, LineChannel(client["line_access_token"]))
    except Exception:
        log.exception("webhook processing error")      # LINE doit recevoir 200 quoi qu'il arrive
    return {"ok": True}
