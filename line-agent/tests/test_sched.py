"""Tests des tâches planifiées : rapport du soir, rappels la veille, purge, migration de base, persistance."""
import os
import sys
import sqlite3
import re
import subprocess

from app import config, db
from app.channels.console import ConsoleChannel
from app.services import conversation, scheduler
from tests.conftest import at, make_settings


def book(c, user="U1", day=8, party=2):
    for text in ["book a table", "tomorrow 7pm 2 people".replace("2", str(party)), "Ann", "confirm"]:
        conversation.handle_text(c, user, text, ConsoleChannel(), now=at(12, day=day))


def link(c):
    db.execute("UPDATE clients SET owner_line_user_id='OWN' WHERE id=?", (c["id"],))


def test_audit_M7_report_sent_once_with_catch_up(demo, monkeypatch):
    c, _ = demo
    link(c)
    monkeypatch.setattr(config, "settings", make_settings(config.settings.db_path, daily_report_hour=21))
    sent = c["_sent"]
    conversation.handle_text(c, "U1", "wifi?", ConsoleChannel(), now=at(12))
    assert scheduler.send_reports(now=at(20, 59)) == 0                    # avant l'heure
    assert scheduler.send_reports(now=at(23, 40)) == 1                    # serveur éteint à 21h → rattrapage
    assert scheduler.send_reports(now=at(23, 41)) == 0                    # jamais deux fois
    pushes = [s for s in sent if s[0] == "push" and s[1] == "OWN"]
    assert len(pushes) == 1 and "📊" in pushes[0][2]
    assert scheduler.send_reports(now=at(21, 5, day=9)) == 1              # le lendemain : un nouveau rapport


def test_report_retried_when_push_fails(demo, monkeypatch):
    from app.services import queue
    from tests.conftest import RecordingChannel
    c, _ = demo
    link(c)
    monkeypatch.setattr(config, "settings", make_settings(config.settings.db_path, daily_report_hour=21))
    monkeypatch.setattr(queue, "channel_factory", lambda cl: RecordingChannel([], fail_push=True))
    assert scheduler.send_reports(now=at(22)) == 0
    monkeypatch.setattr(queue, "channel_factory", lambda cl: RecordingChannel(c["_sent"]))
    assert scheduler.send_reports(now=at(22, 1)) == 1                     # la réclamation a été retirée : on réessaie


def test_reminder_day_before_once_only_for_earlier_bookings(demo):
    c, _ = demo
    sent = c["_sent"]
    book(c, "U1", day=8)                                                  # réservé le 8 pour le 9
    assert scheduler.send_reminders(now=at(9, 59, day=8)) == 0
    assert scheduler.send_reminders(now=at(15, day=8)) == 0               # réservé AUJOURD'HUI : pas de rappel inutile
    assert scheduler.send_reminders(now=at(10, day=9 - 0)) == 0           # le 9 le rdv est « aujourd'hui », plus « demain »
    db.execute("UPDATE reservations SET local_date='2026-12-07'")         # réservé hier pour demain (le 9)
    assert scheduler.send_reminders(now=at(10, day=8)) == 1
    assert scheduler.send_reminders(now=at(11, day=8)) == 0               # une seule fois
    reminder = [s for s in sent if s[0] == "push" and s[1] == "U1"]
    assert len(reminder) == 1 and "Reminder" in reminder[0][2] or "เตือน" in reminder[0][2]


def test_reminder_skips_cancelled_blocked_and_disabled(demo):
    c, _ = demo
    book(c, "U1")
    db.execute("UPDATE reservations SET local_date='2026-12-07'")
    db.execute("UPDATE reservations SET status='cancelled'")
    assert scheduler.send_reminders(now=at(11)) == 0
    db.execute("UPDATE reservations SET status='confirmed', reminder_sent=0")
    db.execute("UPDATE clients SET reminders_enabled=0")
    assert scheduler.send_reminders(now=at(11)) == 0


def test_purge_retention(demo, monkeypatch):
    c, _ = demo
    conversation.handle_text(c, "U1", "wifi?", ConsoleChannel(), now=at(12, day=1))
    conversation.handle_text(c, "U1", "wifi?", ConsoleChannel(), now=at(12, day=8))
    monkeypatch.setattr(config, "settings", make_settings(config.settings.db_path, retention_days=3))
    assert scheduler.purge(now=at(12, day=8).replace(tzinfo=None)) >= 2
    assert {r["local_date"] for r in db.rows("SELECT local_date FROM messages")} == {"2026-12-08"}
    assert scheduler.purge(now=at(13, day=8).replace(tzinfo=None)) == 0     # une seule fois par jour


def test_audit_M15_migration_from_v1_database(tmp_path, monkeypatch):
    """Une base créée par la v1 (sans nouvelles colonnes) est migrée sans rien perdre."""
    schema = _v1_schema_text()
    path = str(tmp_path / "v1.db")
    conn = sqlite3.connect(path)
    conn.executescript(schema)
    conn.execute("INSERT INTO clients(slug,name,admin_key_hash) VALUES('old','Old shop','h')")
    conn.commit()
    conn.close()
    db.init_db(path)
    db.init_db(path)                                                      # idempotent
    with db.get_conn(path) as c:
        cols = {r["name"] for r in c.execute("PRAGMA table_info(clients)")}
        assert {"capacity", "auto_confirm", "closures_json", "pair_code"} <= cols
        assert c.execute("SELECT name, capacity, auto_confirm FROM clients").fetchone()["name"] == "Old shop"
        assert c.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION


def _v1_schema_text() -> str:
    """Schéma v1 (avant l'audit) : le schéma actuel privé des colonnes/tables ajoutées par les migrations."""
    s = db.SCHEMA
    for table, cols in db.MIGRATIONS.items():
        for name, _ in cols:
            s = re.sub(rf"^\s*{name} [^\n]*\n", "", s, flags=re.M)
    s = re.sub(r"CREATE TABLE IF NOT EXISTS (inbox|job_log).*?\);\n", "", s, flags=re.S)
    s = s.replace("CREATE INDEX IF NOT EXISTS idx_inbox_status ON inbox(status, id);\n", "")
    s = re.sub(r",\n\);", "\n);", s)
    s = re.sub(r",(\s*\n\))", r"\1", s)
    return s


def test_audit_final_restart_keeps_everything(tmp_path):
    """Redémarrage : base fichier → mêmes clients, configs, clés, menu, réservations, conversation en cours."""
    path = str(tmp_path / "persist.db")
    env = dict(os.environ, DB_PATH=path, WORKER="0", LOG_DIR=str(tmp_path / "logs"), LLM_PROVIDER="none")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    first = (
        "from app import db; db.init_db(); from app.seed import seed_demo; c,k=seed_demo(line_secret='s');"
        "from app.services import conversation as C; from app.channels.console import ConsoleChannel as X;"
        "from datetime import datetime; from zoneinfo import ZoneInfo;"
        "n=datetime(2026,12,8,12,tzinfo=ZoneInfo('Asia/Bangkok'));"
        "[C.handle_text(c,'U1',t,X(),now=n) for t in ['book a table','tomorrow 7pm 2 people','Ann','confirm','book a table']];"
        "print(k)")
    key = subprocess.check_output([sys.executable, "-c", first], cwd=root, env=env, text=True).strip().splitlines()[-1]
    second = (
        "from app import db; db.init_db();"
        "from app.security import check_key;"
        "c=db.get_client_by_slug('baan-lamai');"
        f"assert check_key('{key}', c['admin_key_hash']);"
        "assert c['capacity']==40 and c['line_channel_secret']=='s';"
        "assert db.row('select count(*) n from menu_items')['n']==9;"
        "assert db.row('select count(*) n from reservations')['n']==1;"
        "assert 'flow' in db.row('select state_json s from conv_state')['s'];"
        "print('RESTART-OK')")
    out = subprocess.check_output([sys.executable, "-c", second], cwd=root, env=env, text=True)
    assert "RESTART-OK" in out
