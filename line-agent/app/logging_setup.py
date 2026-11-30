"""Journaux structurés : une ligne JSON par événement dans logs/app.log (rotation 5 × 2 Mo) + console.

On ne journalise JAMAIS le texte des messages des clients (données personnelles) : seulement client, intention,
langue, réponse automatique oui/non et durée. Les erreurs gardent leur trace complète (exc_info).
"""
from __future__ import annotations

import json
import logging
import os
import sys
from logging.handlers import RotatingFileHandler

_STD = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {"message", "asctime", "taskName"}
_configured = False


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data = {"ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"), "level": record.levelname,
                "logger": record.name, "msg": record.getMessage()}
        data.update({k: v for k, v in record.__dict__.items() if k not in _STD})
        if record.exc_info:
            data["exc"] = self.formatException(record.exc_info)
        return json.dumps(data, ensure_ascii=False, default=str)


def setup(log_dir: str, level: int = logging.INFO) -> None:
    """Idempotent. Si le dossier n'est pas inscriptible, on garde seulement la console (jamais de crash)."""
    global _configured
    if _configured:
        return
    root = logging.getLogger()
    root.setLevel(level)
    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root.addHandler(console)
    try:
        os.makedirs(log_dir, exist_ok=True)
        fh = RotatingFileHandler(os.path.join(log_dir, "app.log"), maxBytes=2_000_000, backupCount=5, encoding="utf-8")
        fh.setFormatter(JsonFormatter())
        root.addHandler(fh)
    except OSError as exc:
        root.warning("file logging disabled: %s", exc)
    _configured = True
