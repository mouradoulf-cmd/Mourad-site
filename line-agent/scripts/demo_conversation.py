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

from app import db  # noqa: E402
from app.channels.console import ConsoleChannel  # noqa: E402
from app.seed import seed_demo  # noqa: E402
from app.services import conversation, reports  # noqa: E402

TZ = ZoneInfo("Asia/Bangkok")
SCRIPT = [  # (jour/heure fictifs du message, texte du client) — lundi 7 déc. 2026, 21h : le restaurant est FERMÉ le lundi
    ((2026, 12, 7, 21, 30), "สวัสดีค่ะ"),
    ((2026, 12, 7, 21, 31), "พรุ่งนี้ร้านเปิดกี่โมงคะ"),
    ((2026, 12, 7, 21, 32), "ผัดไทยกี่บาท"),                     # nom partiel, comme dans la vraie vie
    ((2026, 12, 7, 21, 33), "Do you have vegetarian food?"),     # FAQ en anglais
    ((2026, 12, 7, 21, 34), "มีเมนูแนะนำไหม"),
    ((2026, 12, 7, 21, 35), "อยากจองโต๊ะ"),
    ((2026, 12, 7, 21, 36), "พรุ่งนี้ 2 ทุ่ม 4 คน"),
    ((2026, 12, 7, 21, 37), "ยืนยัน"),
    ((2026, 12, 7, 21, 38), "👍"),
    ((2026, 12, 7, 21, 39), "ขอยกเลิกการจอง"),
    ((2026, 12, 7, 21, 40), "ยืนยัน"),
    ((2026, 12, 7, 21, 41), "I want to speak to a person about a birthday party"),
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
