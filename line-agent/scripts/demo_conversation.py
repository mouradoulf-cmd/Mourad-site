"""Démo : simule une conversation LINE avec une cliente fictive (aucun compte LINE ni Internet requis).

  python scripts/demo_conversation.py
Utilise une base temporaire et un canal « console ». Les heures sont fixées pour que le résultat soit reproductible.
"""
import os
import sys
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "demo.db")
os.environ.setdefault("LLM_PROVIDER", "none")

from app import config, db  # noqa: E402
from app.channels.console import ConsoleChannel  # noqa: E402
from app.seed import seed_demo  # noqa: E402
from app.services import conversation, reports  # noqa: E402

TZ = ZoneInfo("Asia/Bangkok")
SCRIPT = [  # (jour/heure fictifs du message, texte du client)
    ((2026, 12, 7, 9, 30), "สวัสดีค่ะ"),                      # lundi 9h30 : fermé
    ((2026, 12, 7, 9, 31), "ร้านเปิดกี่โมงคะ"),
    ((2026, 12, 7, 9, 32), "Do you have Pad Thai? how much?"),
    ((2026, 12, 7, 9, 33), "ต้มยำกุ้งราคาเท่าไหร่"),
    ((2026, 12, 7, 9, 34), "มีที่จอดรถไหม"),
    ((2026, 12, 7, 9, 35), "อยากจองโต๊ะ"),
    ((2026, 12, 7, 9, 36), "พรุ่งนี้ 2 ทุ่ม 4 คน"),
    ((2026, 12, 7, 9, 37), "คุณสมศรี 0812345678"),
    ((2026, 12, 7, 9, 38), "ใช่"),
    ((2026, 12, 7, 9, 39), "ขอบคุณค่ะ"),
    ((2026, 12, 7, 9, 40), "can I speak to a person?"),
]


def main() -> None:
    db.init_db()
    client, key = seed_demo()
    chan = ConsoleChannel(names={"U_demo_customer": "Khun Somsri"})
    print(f"=== LINE Agent demo — {client['name']} (admin key: {key}) ===\n")
    for ts, text in SCRIPT:
        now = datetime(*ts, tzinfo=TZ)
        reply = conversation.handle_text(client, "U_demo_customer", text, chan, now=now)
        print(f"👤 {text}\n🤖 {reply}\n")
    rep = reports.build_report(client["id"], datetime(2026, 12, 7, tzinfo=TZ).date(), "en")
    print("=== Daily report ===\n" + reports.format_report(rep, client["name"], "en"))


if __name__ == "__main__":
    main()
