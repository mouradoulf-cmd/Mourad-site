"""Rapport quotidien : messages reçus, réservations captées, questions les plus fréquentes."""
from __future__ import annotations

from datetime import date

from .. import db

INTENT_LABELS = {
    "th": {"hours": "เวลาเปิด-ปิด", "address": "ที่อยู่/แผนที่", "phone": "เบอร์โทร", "menu": "เมนู", "price": "ราคา",
           "item": "ถามเมนู/ราคาจาน", "faq": "คำถามทั่วไป", "booking": "จองโต๊ะ", "promo": "โปรโมชั่น",
           "greeting": "ทักทาย", "thanks": "ขอบคุณ", "ai": "คำถามอื่น (AI)", "unknown": "ตอบไม่ได้", "human": "ขอคุยกับพนักงาน"},
    "en": {"hours": "Opening hours", "address": "Address / map", "phone": "Phone", "menu": "Menu", "price": "Prices",
           "item": "Dish questions", "faq": "General FAQ", "booking": "Booking", "promo": "Promotions",
           "greeting": "Greetings", "thanks": "Thanks", "ai": "Other (AI)", "unknown": "Unanswered", "human": "Wants a human"},
}
SKIP = {"greeting", "thanks", "follow", "optin", "optout", "media"}


def _label(intent: str, lang: str) -> str:
    base = intent.split("_")[0] if intent.startswith("booking") else intent
    return INTENT_LABELS.get(lang, INTENT_LABELS["en"]).get(base, base)


def build_report(client_id: int, day: date, lang: str = "en") -> dict:
    d = day.isoformat()
    inc = db.row("SELECT COUNT(*) n, COUNT(DISTINCT customer_id) u FROM messages WHERE client_id=? AND local_date=? AND direction='in'",
                 (client_id, d)) or {"n": 0, "u": 0}
    unhandled = db.rows("SELECT text FROM messages WHERE client_id=? AND local_date=? AND direction='in' AND handled=0 ORDER BY id",
                        (client_id, d))
    topics = db.rows("SELECT intent, COUNT(*) n FROM messages WHERE client_id=? AND local_date=? AND direction='in' "
                     "AND intent<>'' GROUP BY intent ORDER BY n DESC", (client_id, d))
    topics = [{"intent": r["intent"], "label": _label(r["intent"], lang), "count": r["n"]}
              for r in topics if r["intent"].split("_")[0] not in SKIP]
    merged: dict[str, int] = {}
    for tp in topics:                                # regroupe booking_* en un seul sujet
        merged[tp["label"]] = merged.get(tp["label"], 0) + tp["count"]
    top = sorted(merged.items(), key=lambda kv: -kv[1])[:5]
    new_c = db.row("SELECT COUNT(*) n FROM customers WHERE client_id=? AND substr(first_seen,1,10)=?", (client_id, d))["n"]
    optin = db.row("SELECT COUNT(*) n FROM customers WHERE client_id=? AND promo_consent=1", (client_id,))["n"]
    res = db.rows("SELECT name, party_size, rdate, rtime, phone, status FROM reservations WHERE client_id=? AND local_date=? ORDER BY id",
                  (client_id, d))
    return {"date": d, "messages_in": inc["n"], "unique_customers": inc["u"], "new_customers": new_c,
            "optin_total": optin, "reservations": res, "top_questions": top,
            "unanswered": [u["text"] for u in unhandled][:10]}


def format_report(report: dict, business_name: str, lang: str = "en") -> str:
    th = lang == "th"
    L = [f"📊 {business_name} — {report['date']}"]
    L.append(("ข้อความเข้า" if th else "Messages received") + f": {report['messages_in']} "
             f"({report['unique_customers']} " + ("ลูกค้า" if th else "customers") + ")")
    L.append(("ลูกค้าใหม่" if th else "New customers") + f": {report['new_customers']}  ·  "
             + ("รับโปรโมชั่นรวม" if th else "Promo opt-ins (total)") + f": {report['optin_total']}")
    L.append(("การจอง" if th else "Reservations") + f": {len(report['reservations'])}")
    for r in report["reservations"]:
        L.append(f"  • {r['name']} · {r['party_size']} · {r['rdate']} {r['rtime']} · {r['phone']}")
    if report["top_questions"]:
        L.append("❓ " + ("คำถามที่พบบ่อย" if th else "Most asked"))
        for label, n in report["top_questions"]:
            L.append(f"  {n}× {label}")
    if report["unanswered"]:
        L.append("⚠ " + ("ที่บอทตอบไม่ได้ (ควรเพิ่มใน FAQ)" if th else "Unanswered (add them to your FAQ)"))
        for u in report["unanswered"][:5]:
            L.append(f"  - {u[:80]}")
    return "\n".join(L)
