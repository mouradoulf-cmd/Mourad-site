"""Fixtures : base SQLite temporaire par test, client démo, horloge fixe (lundi 7 déc. 2026 = jour de fermeture)."""
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["LLM_PROVIDER"] = "none"
os.environ["SUPER_ADMIN_KEY"] = "super-test-key"
os.environ["DAILY_REPORT_HOUR"] = "-1"
os.environ["WORKER"] = "0"                       # pas de threads d'arrière-plan : les tests pilotent la file eux-mêmes
os.environ["LOG_DIR"] = __import__("tempfile").mkdtemp()   # jamais de logs/ dans le dépôt pendant les tests

from app import config, db  # noqa: E402

TZ = ZoneInfo("Asia/Bangkok")


def make_settings(path: str, **over) -> config.Settings:
    base = dict(db_path=path, super_admin_key="super-test-key", public_base_url="http://test", llm_provider="none",
                llm_model="", llm_base_url="", llm_api_key="", llm_timeout=1, daily_report_hour=-1,
                rate_limit_per_min=1000, default_timezone="Asia/Bangkok", reminder_hour=10, retention_days=365,
                log_dir="", worker=False)
    base.update(over)
    return config.Settings(**base)


@pytest.fixture()
def demo(tmp_path, monkeypatch):
    """Base vide + restaurant démo (secret LINE = 'demo-secret'). Renvoie (fiche client, clé admin)."""
    monkeypatch.setattr(config, "settings", make_settings(str(tmp_path / "t.db")))
    from app.security import auth_limiter
    from app.services import conversation, queue
    conversation.set_engine(None)
    conversation.reset_runtime_state()
    auth_limiter._fails.clear()
    sent = []
    monkeypatch.setattr(queue, "channel_factory", lambda client: RecordingChannel(sent))
    db.init_db()
    from app.seed import seed_demo
    client, key = seed_demo(line_secret="demo-secret")
    client["_sent"] = sent
    return client, key


class RecordingChannel:
    """Canal factice : garde tout ce qui est envoyé (reply/push) dans une liste partagée."""

    def __init__(self, sink, fail_reply=False, fail_push=False):
        self.sink, self.fail_reply, self.fail_push = sink, fail_reply, fail_push

    def reply(self, token, text):
        if self.fail_reply:
            return False
        self.sink.append(("reply", token, text))
        return True

    def push(self, user_id, text):
        if self.fail_push:
            return False
        self.sink.append(("push", user_id, text))
        return True

    def profile(self, user_id):
        return {}


def at(h: int, m: int = 0, day: int = 8) -> datetime:
    """Décembre 2026 : 7 = lundi (fermé), 8 = mardi, 12 = samedi."""
    return datetime(2026, 12, day, h, m, tzinfo=TZ)
