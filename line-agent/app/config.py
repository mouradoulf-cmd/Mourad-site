"""Configuration : lit les variables d'environnement (et un fichier .env facultatif).

Aucune dépendance externe : le .env est lu à la main (lignes CLE=valeur).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    """Charge un fichier .env simple sans écraser les variables déjà définies."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    db_path: str
    super_admin_key: str
    public_base_url: str
    llm_provider: str      # none | ollama | groq | together | huggingface | openai_compat
    llm_model: str
    llm_base_url: str
    llm_api_key: str
    llm_timeout: int
    daily_report_hour: int  # heure locale du rapport quotidien, -1 = désactivé
    rate_limit_per_min: int
    default_timezone: str
    llm2_provider: str = "none"    # 2e modèle de repli (même format que le 1er)
    llm2_model: str = ""
    llm2_base_url: str = ""
    llm2_api_key: str = ""
    reminder_hour: int = 10        # heure locale du rappel « demain vous avez réservé », -1 = désactivé
    retention_days: int = 365      # purge des messages plus vieux (0 = jamais)
    log_dir: str = "logs"          # fichier logs/app.log (rotation)
    worker: bool = True            # file d'attente en arrière-plan (False dans les tests)


def load_settings() -> Settings:
    """Construit les réglages ; appelée au démarrage et dans les tests."""
    root = Path(__file__).resolve().parent.parent
    _load_dotenv(root / ".env")
    return Settings(
        db_path=os.environ.get("DB_PATH", str(root / "data" / "line_agent.db")),
        super_admin_key=os.environ.get("SUPER_ADMIN_KEY", ""),
        public_base_url=os.environ.get("PUBLIC_BASE_URL", "http://localhost:8000").rstrip("/"),
        llm_provider=os.environ.get("LLM_PROVIDER", "none").strip().lower(),
        llm_model=os.environ.get("LLM_MODEL", ""),
        llm_base_url=os.environ.get("LLM_BASE_URL", ""),
        llm_api_key=os.environ.get("LLM_API_KEY", ""),
        llm_timeout=_int("LLM_TIMEOUT", 8),
        daily_report_hour=_int("DAILY_REPORT_HOUR", 21),
        rate_limit_per_min=_int("RATE_LIMIT_PER_MIN", 20),
        default_timezone=os.environ.get("TIMEZONE", "Asia/Bangkok"),
        llm2_provider=os.environ.get("LLM2_PROVIDER", "none").strip().lower(),
        llm2_model=os.environ.get("LLM2_MODEL", ""),
        llm2_base_url=os.environ.get("LLM2_BASE_URL", ""),
        llm2_api_key=os.environ.get("LLM2_API_KEY", ""),
        reminder_hour=_int("REMINDER_HOUR", 10),
        retention_days=_int("RETENTION_DAYS", 365),
        log_dir=os.environ.get("LOG_DIR", str(root / "logs")),
        worker=os.environ.get("WORKER", "1") not in ("0", "false", "no"),
    )


settings = load_settings()
