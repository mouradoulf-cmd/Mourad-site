"""File d'attente DURABLE des événements LINE (table `inbox`).

Pourquoi : le webhook doit répondre 200 à LINE en quelques millisecondes ; le traitement (base, éventuel modèle IA)
se fait ensuite en arrière-plan, sans jamais bloquer le serveur, sans perdre un message si le serveur redémarre,
et sans traiter deux fois le même événement (UNIQUE client_id + webhookEventId).

Garanties :
  - un même client est servi dans l'ordre de ses messages (jamais deux en parallèle) ;
  - réponse par `reply`; si LINE la refuse (jeton expiré/déjà utilisé) on retombe sur `push` ;
  - 3 tentatives, puis statut `dead` (visible dans les journaux) ;
  - au démarrage, les événements restés « processing » (crash) repartent en « pending ».
"""
from __future__ import annotations

import json
import logging
import threading
from datetime import datetime, timedelta
from typing import Iterable

from .. import config, db
from ..channels.line import LineChannel
from . import conversation

log = logging.getLogger("line_agent.queue")
MAX_ATTEMPTS = 3
_wake = threading.Event()
_stop = threading.Event()
_threads: list[threading.Thread] = []


def channel_factory(client: dict):
    """Canal à utiliser pour un commerce (remplaçable dans les tests : `queue.channel_factory = ...`)."""
    return LineChannel(client["line_access_token"])


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def enqueue(client_id: int, events: Iterable[dict]) -> int:
    """Enregistre les événements ; renvoie combien étaient nouveaux (les doublons sont ignorés)."""
    added = 0
    with db.get_conn() as conn:
        for ev in events:
            cur = conn.execute(
                "INSERT OR IGNORE INTO inbox(client_id,event_id,user_id,payload_json,created_at) VALUES(?,?,?,?,?)",
                (client_id, ev.get("event_id") or None, ev["user_id"], json.dumps(ev, ensure_ascii=False), _now()))
            added += cur.rowcount
    if added:
        _wake.set()
    return added


def recover() -> int:
    """Remet en file les événements interrompus par un arrêt brutal."""
    return db.execute_rowcount("UPDATE inbox SET status='pending' WHERE status='processing'")


def _claim() -> dict | None:
    """Prend le plus ancien événement dont le client n'est pas déjà en cours de traitement."""
    with db.get_conn() as conn:
        conn.execute("BEGIN IMMEDIATE")
        r = conn.execute(
            "SELECT * FROM inbox i WHERE status='pending' AND (next_at='' OR next_at<=?) AND NOT EXISTS ("
            " SELECT 1 FROM inbox p WHERE p.status='processing' AND p.client_id=i.client_id AND p.user_id=i.user_id)"
            " ORDER BY id LIMIT 1", (_now(),)).fetchone()
        if not r:
            return None
        conn.execute("UPDATE inbox SET status='processing', attempts=attempts+1 WHERE id=?", (r["id"],))
        return dict(r)


def _finish(row_id: int, status: str, error: str = "", retry_in: int = 0) -> None:
    next_at = (datetime.now() + timedelta(seconds=retry_in)).isoformat(timespec="seconds") if retry_in else ""
    db.execute("UPDATE inbox SET status=?, error=?, processed_at=?, next_at=? WHERE id=?",
               (status, error[:300], _now(), next_at, row_id))


def _process(row: dict) -> None:
    client = db.row("SELECT * FROM clients WHERE id=?", (row["client_id"],))
    if not client:
        return _finish(row["id"], "done", "client deleted")
    ev = json.loads(row["payload_json"])
    channel = channel_factory(client)
    uid, token = ev["user_id"], ev.get("reply_token", "")
    text = row["reply_text"]
    if not text:                                           # première tentative : on calcule la réponse
        if ev["type"] == "unfollow":
            conversation.handle_unfollow(client, uid)
            return _finish(row["id"], "done")
        if ev["type"] == "follow":
            text = conversation.handle_follow(client, uid, channel)
        elif conversation.rate_limited(client["id"], uid):
            return _finish(row["id"], "done", "rate limited")
        else:
            text = conversation.handle_text(client, uid, ev.get("text", ""), channel)
        db.execute("UPDATE inbox SET reply_text=? WHERE id=?", (text, row["id"]))
    sent = bool(token) and channel.reply(token, text)
    if not sent:                                           # jeton expiré / absent : repli par push
        sent = channel.push(uid, text)
        if sent:
            log.info("reply token refused, sent by push", extra={"client": client["slug"]})
    if not sent:
        raise RuntimeError("LINE send failed")
    _finish(row["id"], "done")


def process_next() -> bool:
    """Traite un événement. Renvoie False s'il n'y en a plus."""
    row = _claim()
    if not row:
        return False
    try:
        _process(row)
    except Exception as exc:
        dead = row["attempts"] + 1 >= MAX_ATTEMPTS
        log.error("event failed (%s)", "dead" if dead else "will retry", exc_info=True, extra={"inbox_id": row["id"]})
        # reprise avec délai croissant (5 s puis 20 s) : inutile de marteler LINE en cas de panne
        _finish(row["id"], "dead" if dead else "pending", f"{type(exc).__name__}: {exc}", retry_in=5 * 4 ** row["attempts"])
    return True


def process_all(limit: int = 1000) -> int:
    n = 0
    while n < limit and process_next():
        n += 1
    return n


def stats() -> dict:
    rows = db.rows("SELECT status, COUNT(*) n FROM inbox GROUP BY status")
    return {r["status"]: r["n"] for r in rows}


def purge(days: int = 7) -> int:
    cutoff = (datetime.now() - timedelta(days=days)).isoformat(timespec="seconds")
    return db.execute_rowcount("DELETE FROM inbox WHERE status IN ('done','dead') AND created_at<?", (cutoff,))


# ------------------------------------------------------------------ travailleurs d'arrière-plan
def _loop() -> None:
    while not _stop.is_set():
        try:
            if process_all(50) == 0:
                _wake.wait(1.0)
                _wake.clear()
        except Exception:
            log.exception("worker loop error")
            _stop.wait(1.0)


def start(workers: int = 3) -> None:
    if _threads or not config.settings.worker:
        return
    _stop.clear()
    recover()
    for i in range(workers):
        th = threading.Thread(target=_loop, name=f"inbox-worker-{i}", daemon=True)
        th.start()
        _threads.append(th)
    _wake.set()


def stop() -> None:
    _stop.set()
    _wake.set()
    for th in _threads:
        th.join(timeout=3)
    _threads.clear()


def running() -> bool:
    return bool(_threads)
