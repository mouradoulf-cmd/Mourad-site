"""Rapport quotidien : messages, taux de réponse automatique, messages hors horaires, réservations, questions fréquentes."""
from __future__ import annotations

from datetime import date

from .. import db

INTENT_LABELS = {
    "th": {"hours": "เวลาเปิด-ปิด", "address": "ที่อยู่/แผนที่", "phone": "เบอร์โทร", "menu": "เมนู", "price": "ราคา",
           "item": "ถามเมนู/ราคาจาน", "faq": "คำถามทั่วไป", "booking": "จองโต๊ะ", "promo": "โปรโมชั่น",
           "ai": "คำถามอื่น (AI)", "unknown": "ตอบไม่ได้", "human": "ขอคุยกับพนักงาน", "recommend": "ขอเมนูแนะนำ",
           "cheapest": "ถามเมนูราคาถูก", "cancel": "ยกเลิกการจอง"},
    "en": {"hours": "Opening hours", "address": "Address / map", "phone": "Phone", "menu": "Menu", "price": "Prices",
           "item": "Dish questions", "faq": "General FAQ", "booking": "Booking", "promo": "Promotions",
           "ai": "Other (AI)", "unknown": "Unanswered", "human": "Wants a human", "recommend": "Recommendations",
           "cheapest": "Cheap options", "cancel": "Cancellations"},
}
SKIP = {"greeting", "thanks", "follow", "optin", "optout", "media", "ack"}


def _label(intent: str, lang: str) -> str:
    base = intent.split("_")[0]                      # booking_done, booking_cancelled… → booking
    return INTENT_LABELS.get(lang, INTENT_LABELS["en"]).get(base, base)


def build_report(client_id: int, day: date, lang: str = "en") -> dict:
    d = day.isoformat()
    inc = db.row("SELECT COUNT(*) n, COUNT(DISTINCT customer_id) u, COALESCE(SUM(handled),0) ok, COALESCE(SUM(after_hours),0) ah, "
                 "COALESCE(SUM(CASE WHEN after_hours=1 AND handled=1 THEN 1 ELSE 0 END),0) ah_ok, COALESCE(AVG(ms),0) avg_ms "
                 "FROM messages WHERE client_id=? AND local_date=? AND direction='in'", (client_id, d))
    total, handled = inc["n"], inc["ok"]
    unhandled = db.rows("SELECT text FROM messages WHERE client_id=? AND local_date=? AND direction='in' AND handled=0 ORDER BY id",
                        (client_id, d))
    topics = db.rows("SELECT intent, COUNT(*) n FROM messages WHERE client_id=? AND local_date=? AND direction='in' "
                     "AND intent<>'' GROUP BY intent ORDER BY n DESC", (client_id, d))
    merged: dict[str, int] = {}
    for r in topics:
        if r["intent"].split("_")[0] in SKIP:
            continue
        label = _label(r["intent"], lang)
        merged[label] = merged.get(label, 0) + r["n"]
    top = sorted(merged.items(), key=lambda kv: -kv[1])[:5]
    peak = db.row("SELECT substr(created_at,12,2) h, COUNT(*) n FROM messages WHERE client_id=? AND local_date=? AND direction='in' "
                  "GROUP BY h ORDER BY n DESC, h LIMIT 1", (client_id, d))
    new_c = db.row("SELECT COUNT(*) n FROM customers WHERE client_id=? AND substr(first_seen,1,10)=?", (client_id, d))["n"]
    optin = db.row("SELECT COUNT(*) n FROM customers WHERE client_id=? AND promo_consent=1 AND blocked=0", (client_id,))["n"]
    res = db.rows("SELECT name, party_size, rdate, rtime, phone, status FROM reservations WHERE client_id=? AND local_date=? "
                  "AND status<>'cancelled' ORDER BY id", (client_id, d))
    return {"date": d, "messages_in": total, "unique_customers": inc["u"], "new_customers": new_c,
            "auto_answered": handled, "auto_rate": round(100 * handled / total) if total else 100,
            "after_hours": inc["ah"], "after_hours_answered": inc["ah_ok"], "avg_ms": int(inc["avg_ms"]),
            "peak_hour": int(peak["h"]) if peak and peak["h"] else None,
            "optin_total": optin, "reservations": res, "covers": sum(r["party_size"] for r in res),
            "top_questions": top, "unanswered": [u["text"] for u in unhandled][:10]}


def format_report(report: dict, business_name: str, lang: str = "en") -> str:
    th = lang == "th"
    L = [f"📊 {'สรุปประจำวัน' if th else 'Daily summary'} — {business_name} ({report['date']})"]
    n = report["messages_in"]
    if n == 0:
        L.append("💬 " + ("วันนี้ยังไม่มีข้อความเข้า" if th else "No messages today."))
    else:
        L.append("💬 " + (f"ข้อความเข้า {n} ข้อความ จากลูกค้า {report['unique_customers']} คน"
                         if th else f"{n} messages from {report['unique_customers']} customers"))
        L.append("🤖 " + (f"ตอบอัตโนมัติ {report['auto_rate']}% ({report['auto_answered']}/{n})"
                         if th else f"Answered automatically: {report['auto_rate']}% ({report['auto_answered']}/{n})"))
        if report["after_hours"]:
            L.append("🌙 " + (f"นอกเวลาทำการ {report['after_hours']} ข้อความ — ตอบให้แล้ว {report['after_hours_answered']}"
                             if th else f"After closing time: {report['after_hours']} messages — {report['after_hours_answered']} answered"))
    L.append("📅 " + (f"การจอง {len(report['reservations'])} โต๊ะ ({report['covers']} ท่าน)"
                     if th else f"Bookings: {len(report['reservations'])} ({report['covers']} guests)"))
    for r in report["reservations"]:
        L.append(f"   • {r['name']} · {r['party_size']} · {r['rdate']} {r['rtime']} · {r['phone']}")
    L.append("👥 " + (f"ลูกค้าใหม่ {report['new_customers']} คน · รับโปรโมชั่นรวม {report['optin_total']} คน"
                     if th else f"New customers: {report['new_customers']} · Promo opt-ins (total): {report['optin_total']}"))
    if report["top_questions"]:
        L.append("❓ " + ("คำถามที่พบบ่อย" if th else "Most asked"))
        for label, c in report["top_questions"]:
            L.append(f"   {c}× {label}")
    if report["peak_hour"] is not None:
        L.append("⏰ " + (f"ช่วงที่ทักมากสุด {report['peak_hour']:02d}:00–{report['peak_hour'] + 1:02d}:00"
                         if th else f"Busiest hour: {report['peak_hour']:02d}:00"))
    if report["unanswered"]:
        L.append("⚠ " + ("ที่บอทตอบไม่ได้ (ควรเพิ่มในหน้า “คำตอบ”)" if th else "Unanswered (add them to your Answers)"))
        for u in report["unanswered"][:5]:
            L.append(f"   - {u[:80]}")
    return "\n".join(L)
