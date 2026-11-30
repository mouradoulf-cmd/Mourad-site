"""Tests du moteur de réponses (via le service, avec base temporaire)."""
import pytest

from app import db
from app.channels.console import ConsoleChannel
from app.engine import nlp
from app.engine.base import Business, Context
from app.engine.rules_engine import RulesEngine
from app.services import conversation, reports
from tests.conftest import at


def ask(client, text, now, user="U1"):
    return conversation.handle_text(client, user, text, ConsoleChannel(), now=now)


def test_nlp_basics():
    assert nlp.detect_lang("ร้านเปิดกี่โมง", "en") == "th"
    assert nlp.detect_lang("what time do you open", "th") == "en"
    assert nlp.parse_time("2 ทุ่ม") == "20:00"
    assert nlp.parse_time("7pm") == "19:00"
    assert nlp.parse_party_size("4 คน", allow_bare=False) == 4
    assert nlp.parse_phone("โทร 081-234-5678") == "0812345678"


def test_hours_open_and_closed(demo):
    c, _ = demo
    assert "ปิดอยู่" in ask(c, "ร้านเปิดกี่โมง", at(8, day=8), "A")          # mardi 8h : fermé
    open_reply = ask(c, "what are your opening hours?", at(12, day=8), "B")  # mardi midi : ouvert
    assert "open" in open_reply.lower() and "22:00" in open_reply
    assert "Closed" in open_reply or "ปิด" in open_reply                      # le lundi est listé fermé


def test_price_thai_and_english(demo):
    c, _ = demo
    assert "180" in ask(c, "ต้มยำกุ้งราคาเท่าไหร่", at(12), "A")
    assert "120" in ask(c, "how much is the pad thai?", at(12), "B")


def test_never_invents_prices(demo):
    c, _ = demo
    reply = ask(c, "ราคาพิซซ่าเท่าไหร่", at(12), "A")
    assert "พิซซ่า" not in reply or "฿" not in reply.split("พิซซ่า")[0]
    assert "70" in reply or "ไม่พบ" in reply or "ขออภัย" in reply   # propose le vrai menu ou s'excuse


def test_faq_match(demo):
    c, _ = demo
    assert "10 คัน" in ask(c, "มีที่จอดรถไหม", at(12), "A")
    assert "Wi-Fi" in ask(c, "do you have wifi", at(12), "B")


def test_address_and_phone(demo):
    c, _ = demo
    assert "Koh Samui" in ask(c, "where are you located?", at(12), "A")
    assert "081-234-5678" in ask(c, "เบอร์โทรร้าน", at(12), "B")


def test_unknown_goes_to_unhandled(demo):
    c, _ = demo
    ask(c, "xqzv blorp wibble", at(12), "A")
    rows = db.rows("SELECT handled FROM messages WHERE direction='in'")
    assert rows and rows[-1]["handled"] == 0


def test_full_booking_flow_creates_reservation(demo):
    c, _ = demo
    ch = ConsoleChannel(names={"U1": "Khun Somsri"})
    for text in ["อยากจองโต๊ะ", "พรุ่งนี้ 2 ทุ่ม 4 คน", "ยืนยัน"]:
        out = conversation.handle_text(c, "U1", text, ch, now=at(12, day=8))
    assert "รับจองแล้ว" in out
    r = db.rows("SELECT * FROM reservations")
    assert len(r) == 1 and r[0]["party_size"] == 4 and r[0]["rdate"] == "2026-12-09" and r[0]["rtime"] == "20:00"


def test_booking_rejects_closed_day_and_past(demo):
    c, _ = demo
    # 2026-12-14 est un lundi : fermé
    ask(c, "book a table", at(12, day=8), "A")
    out = ask(c, "14/12 at 7pm for 2", at(12, day=8), "A")
    assert "closed" in out.lower() or "ปิด" in out
    assert db.rows("SELECT * FROM reservations") == []


def test_booking_side_question_keeps_flow(demo):
    c, _ = demo
    ask(c, "I'd like to book", at(12), "A")
    out = ask(c, "what is your address?", at(12), "A")
    assert "Koh Samui" in out and "booking" in out.lower()


def test_big_party_hands_off(demo):
    c, _ = demo
    ask(c, "book a table", at(12), "A")
    out = ask(c, "tomorrow 7pm for 50 people", at(12), "A")
    assert db.rows("SELECT * FROM reservations") == []      # pas de réservation automatique
    assert out and ("team" in out.lower() or "ทีมงาน" in out)


def test_promo_optin_and_stop(demo):
    c, _ = demo
    ask(c, "hello", at(12), "A")
    ask(c, "menu please", at(12), "A")
    ask(c, "yes please", at(12), "A")
    cust = db.row("SELECT * FROM customers WHERE line_user_id='A'")
    assert cust["promo_consent"] in (1, 0)
    ask(c, "รับโปร", at(12), "A")
    assert db.row("SELECT promo_consent FROM customers WHERE line_user_id='A'")["promo_consent"] == 1
    ask(c, "STOP", at(12), "A")
    assert db.row("SELECT promo_consent FROM customers WHERE line_user_id='A'")["promo_consent"] == -1


def test_human_handoff_notifies_owner(demo):
    c, key = demo
    ch = ConsoleChannel()
    conversation.handle_text(c, "OWNER", f"/owner {key}", ch, now=at(12))
    c2 = db.row("SELECT * FROM clients WHERE id=?", (c["id"],))
    assert c2["owner_line_user_id"] == "OWNER"
    conversation.handle_text(c2, "U1", "I want to talk to a person", ch, now=at(12))
    assert any(dest == "push:OWNER" for dest, _ in ch.sent)


def test_wrong_owner_key(demo):
    c, _ = demo
    out = conversation.handle_text(c, "X", "/owner lk_wrong", ConsoleChannel(), now=at(12))
    assert "Invalid" in out or "ไม่ถูกต้อง" in out
    assert db.row("SELECT owner_line_user_id o FROM clients")["o"] == ""


def test_daily_report_counts(demo):
    c, _ = demo
    ask(c, "ต้มยำกุ้งราคาเท่าไหร่", at(12), "A")
    ask(c, "wifi?", at(12), "B")
    rep = reports.build_report(c["id"], at(12).date(), "en")
    assert rep["messages_in"] == 2 and rep["unique_customers"] == 2 and rep["new_customers"] == 2


def test_llm_answer_with_unknown_price_is_rejected():
    from app.engine.llm import sanitize
    b = Business(name="x")
    assert sanitize("It costs 999 baht", b) is None
    assert sanitize("UNKNOWN", b) is None
    assert sanitize("We are happy to help!", b) == "We are happy to help!"


def test_llm_fallback_used_when_rules_fail(demo):
    c, _ = demo

    class Fake:
        def generate(self, system, user):
            return "Our chef can adapt most dishes. 😊"

    conversation.set_engine(RulesEngine(Fake()))
    assert "chef" in ask(c, "can your chef adapt a dish for my allergy", at(12), "A")
    conversation.set_engine(None)
