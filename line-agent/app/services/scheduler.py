"""Tâches périodiques (toutes les minutes) : rapport du soir au patron, rappels la veille aux clients, purge.

Chaque tâche est « réclamée » dans la table job_log (client, type, jour) AVANT l'envoi : jamais de doublon, même avec
plusieurs processus, et RATTRAPAGE si le serveur était éteint à l'heure prévue (la tâche part dès que l'heure est passée).
Si l'envoi échoue, la réclamation est retirée et la tâche sera retentée à la minute suivante.
"""
from __future__ import annotations

import logging
import threading
from datetime import datetime, timedelta

from .. import config, db
from . import conversation, queue, reports, reservations

log = logging.getLogger("line_agent.scheduler")
_stop = threading.Event()
_thread: threading.Thread | None = None


def _claim(client_id: int, kind: str, day: str) -> bool:
    return db.execute_rowcount("INSERT OR IGNORE INTO job_log(client_id,kind,day) VALUES(?,?,?)", (client_id, kind, day)) == 1


def _release(client_id: int, kind: str, day: str) -> None:
    db.execute("DELETE FROM job_log WHERE client_id=? AND kind=? AND day=?", (client_id, kind, day))


def send_reports(force: bool = False, now: datetime | None = None) -> int:
    """Rapport du jour aux patrons dont l'heure est passée (ou tous si force). Renvoie le nombre envoyé."""
    sent, hour_cfg = 0, config.settings.daily_report_hour
    for client in db.rows("SELECT * FROM clients WHERE notify_owner=1 AND owner_line_user_id<>''"):
        local = now or conversation.local_now(client)
        day = local.date().isoformat()
        if not force and (hour_cfg < 0 or local.hour < hour_cfg):
            continue
        if not force and not _claim(client["id"], "report", day):
            continue
        rep = reports.build_report(client["id"], local.date(), client["default_lang"])
        text = reports.format_report(rep, client["name"], client["default_lang"])
        if queue.channel_factory(client).push(client["owner_line_user_id"], text):
            sent += 1
        elif not force:
            _release(client["id"], "report", day)
    return sent


def send_reminders(now: datetime | None = None) -> int:
    """Rappel la veille (bookings faits au moins un jour avant, non annulés, une seule fois)."""
    sent, hour_cfg = 0, config.settings.reminder_hour
    if hour_cfg < 0:
        return 0
    for client in db.rows("SELECT * FROM clients WHERE reminders_enabled=1"):
        local = now or conversation.local_now(client)
        if local.hour < hour_cfg:
            continue
        tomorrow = (local.date() + timedelta(days=1)).isoformat()
        due = db.rows("SELECT id FROM reservations WHERE client_id=? AND rdate=? AND status<>'cancelled' "
                      "AND reminder_sent=0 AND local_date<? AND customer_id IS NOT NULL",
                      (client["id"], tomorrow, local.date().isoformat()))
        for r in due:
            if reservations.notify_customer(r["id"], "reminder"):
                sent += 1
            db.execute("UPDATE reservations SET reminder_sent=1 WHERE id=?", (r["id"],))   # on ne réessaie pas à l'infini
    return sent


def purge(now: datetime | None = None) -> int:
    """Une fois par jour : supprime les anciens messages (rétention PDPA) et l'historique de la file."""
    days = config.settings.retention_days
    today = (now or datetime.now()).date().isoformat()
    if not _claim(0, "purge", today):
        return 0
    removed = queue.purge()
    if days > 0:
        cutoff = ((now or datetime.now()).date() - timedelta(days=days)).isoformat()
        removed += db.execute_rowcount("DELETE FROM messages WHERE local_date<?", (cutoff,))
    return removed


def run_due(now: datetime | None = None) -> dict:
    return {"reports": send_reports(now=now), "reminders": send_reminders(now=now), "purged": purge(now=now)}


def _loop() -> None:
    while not _stop.wait(60):
        try:
            run_due()
        except Exception:
            log.exception("scheduler error")


def start() -> None:
    global _thread
    if _thread or not config.settings.worker:
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, name="scheduler", daemon=True)
    _thread.start()


def stop() -> None:
    global _thread
    _stop.set()
    if _thread:
        _thread.join(timeout=3)
    _thread = None
