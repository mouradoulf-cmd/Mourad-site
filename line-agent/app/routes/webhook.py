"""Webhook LINE : un URL par commerce → /webhook/{slug}.

1. vérifie la taille et la signature X-Line-Signature (secret du commerce) ;
2. range les événements dans la file durable (anti-doublon inclus) ;
3. répond 200 IMMÉDIATEMENT (LINE réessaie sinon). Le traitement se fait en arrière-plan (services/queue.py).
La vérification du webhook dans la console LINE envoie `events: []` : on répond 200 sans rien faire.
Si le worker est désactivé (WORKER=0, tests), le traitement se fait dans la requête mais hors boucle asyncio.
"""
from __future__ import annotations

import json
import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from .. import db
from ..channels.line import parse_events
from ..security import verify_line_signature
from ..services import queue

router = APIRouter()
log = logging.getLogger("line_agent.webhook")
MAX_BODY = 1_000_000          # 1 Mo : un webhook LINE normal fait quelques Ko


def process_payload(client: dict, payload: dict) -> int:
    """Range les événements d'un payload dans la file, puis (si pas de worker) les traite. Renvoie le nombre de nouveaux."""
    added = queue.enqueue(client["id"], parse_events(payload))
    if added and not queue.running():
        queue.process_all()
    return added


@router.post("/webhook/{slug}")
async def line_webhook(slug: str, request: Request):
    client = db.get_client_by_slug(slug)
    if not client:
        raise HTTPException(404, "unknown client")
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_BODY:
        raise HTTPException(413, "payload too large")
    body = await request.body()
    if len(body) > MAX_BODY:
        raise HTTPException(413, "payload too large")
    if not verify_line_signature(body, request.headers.get("x-line-signature"), client["line_channel_secret"]):
        raise HTTPException(403, "bad signature")
    try:
        payload = json.loads(body.decode("utf-8") or "{}")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
    except ValueError:
        return {"ok": True}
    try:
        await run_in_threadpool(process_payload, client, payload)
    except Exception:
        log.exception("webhook processing error", extra={"client": slug})   # LINE doit recevoir 200 quoi qu'il arrive
    return {"ok": True}
