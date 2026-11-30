"""Envoie les rapports du jour aux patrons (à lancer avec cron si vous n'utilisez pas le planificateur interne).
Exemple cron (21h) : 0 21 * * *  cd /app && python scripts/send_daily_reports.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import db  # noqa: E402
from app.services import scheduler  # noqa: E402

if __name__ == "__main__":
    db.init_db()
    print("reports sent:", scheduler.send_reports(force=True))
