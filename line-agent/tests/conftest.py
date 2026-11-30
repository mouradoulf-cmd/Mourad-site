"""Fixtures : base SQLite temporaire par test, client démo, horloge fixe (lundi 7 déc. 2026 = jour de fermeture)."""
import os
import sys
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["LLM_PROVIDER"] = "none"
os.environ["SUPER_ADMIN_KEY"] = "super-test-key"
os.environ["DAILY_REPORT_HOUR"] = "-1"

from app import config, db  # noqa: E402

TZ = ZoneInfo("Asia/Bangkok")


@pytest.fixture()
def demo(tmp_path, monkeypatch):
    """Base vide + restaurant démo. Renvoie (fiche client, clé admin)."""
    path = str(tmp_path / "t.db")
    monkeypatch.setattr(config, "settings", config.Settings(
        db_path=path, super_admin_key="super-test-key", public_base_url="http://test", llm_provider="none",
        llm_model="", llm_base_url="", llm_api_key="", llm_timeout=1, daily_report_hour=-1,
        rate_limit_per_min=1000, default_timezone="Asia/Bangkok"))
    from app.services import conversation
    conversation.set_engine(None)
    conversation.reset_runtime_state()
    db.init_db()
    from app.seed import seed_demo
    client, key = seed_demo()
    return client, key


def at(h: int, m: int = 0, day: int = 8) -> datetime:
    """Décembre 2026 : 7 = lundi (fermé), 8 = mardi, 12 = samedi."""
    return datetime(2026, 12, day, h, m, tzinfo=TZ)
