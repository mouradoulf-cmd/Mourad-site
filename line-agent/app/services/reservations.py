"""Messages envoyés AU CLIENT à propos d'une réservation : rappel la veille, confirmation, annulation par le patron."""
from __future__ import annotations

import logging
from datetime import date

from .. import db
from ..engine import knowledge as K
from ..engine.base import Business
from ..engine.replies import t
from . import queue

log = logging.getLogger("line_agent.reservations")
KEYS = {"reminder": "reminder", "confirmed": "notify_confirmed", "cancelled": "notify_cancelled"}


def notify_customer(reservation_id: int, kind: str) -> bool:
    """Pousse un message LINE au client de la réservation. Renvoie True si envoyé (False = pas de client / échec)."""
    r = db.row("SELECT * FROM reservations WHERE id=?", (reservation_id,))
    if not r or not r["customer_id"]:
        return False
    client = db.row("SELECT * FROM clients WHERE id=?", (r["client_id"],))
    cust = db.row("SELECT * FROM customers WHERE id=?", (r["customer_id"],))
    if not client or not cust or cust["blocked"]:
        return False
    lang = cust["lang"] or client["default_lang"]
    b = Business(name=client["name"], particle=client["particle"] or "ค่ะ")
    text = t(KEYS[kind], lang, b, date=K.fmt_date(date.fromisoformat(r["rdate"]), lang), time=r["rtime"],
             party=r["party_size"])
    ok = queue.channel_factory(client).push(cust["line_user_id"], text)
    if not ok:
        log.warning("customer notification failed", extra={"client": client["slug"], "kind": kind})
    return ok
