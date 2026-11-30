"""Planificateur minimal : envoie le rapport du jour au patron (LINE push) à l'heure choisie.

Un fil d'arrière-plan vérifie chaque minute. L'anti-doublon est en mémoire : après un redémarrage dans la
même heure, un rapport pourrait être renvoyé une fois (acceptable). Alternative sans fil : cron + scripts/send_daily_reports.py.
"""
from __future__ import annotations

import logging
import threading
import time

from .. import config, db
from ..channels.line import LineChannel
from . import conversation, reports

log = logging.getLogger("line_agent.scheduler")
_sent: set[tuple[int, str]] = set()
_stop = threading.Event()


def send_reports(force: bool = False, channel_factory=None) -> int:
    """Envoie le rapport aux patrons dont c'est l'heure (ou tous si force). Renvoie le nombre envoyé."""
    sent = 0
    hour_cfg = config.settings.daily_report_hour
    for client in db.rows("SELECT * FROM clients WHERE notify_owner=1 AND owner_line_user_id<>''"):
        now = conversation.local_now(client)
        key = (client["id"], now.date().isoformat())
        if not force and (hour_cfg < 0 or now.hour != hour_cfg or key in _sent):
            continue
        rep = reports.build_report(client["id"], now.date(), client["default_lang"])
        text = reports.format_report(rep, client["name"], client["default_lang"])
        ch = channel_factory(client) if channel_factory else LineChannel(client["line_access_token"])
        if ch.push(client["owner_line_user_id"], text):
            _sent.add(key)
            sent += 1
    return sent


def _loop() -> None:
    while not _stop.wait(60):
        try:
            send_reports()
        except Exception:
            log.exception("daily report loop error")


def start() -> None:
    if config.settings.daily_report_hour < 0:
        return
    threading.Thread(target=_loop, name="daily-reports", daemon=True).start()


def stop() -> None:
    _stop.set()
