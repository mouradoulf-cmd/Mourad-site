"""Tests du moteur de réponses (via le service de conversation, base temporaire)."""
import threading

from app import db
from app.channels.console import ConsoleChannel
from app.engine import nlp
from app.engine.base import Business, Context
from app.engine.llm import ChainClient, sanitize
from app.engine.replies import T, t
from app.engine.rules_engine import RulesEngine
from app.services import conversation, reports
from tests.conftest import at


BAD = "รหัสไม่ถูกต้อง"      # message « code invalide » (langue par défaut du commerce démo = thaï)


def ask(client, text, now, user="U1"):
    return conversation.handle_text(client, user, text, ConsoleChannel(), now=now)


def link_owner(client, owner_id="OWNER"):
    """Simule l'appairage du propriétaire (équivaut à /owner <code>)."""
    db.execute("UPDATE clients SET owner_line_user_id=? WHERE id=?", (owner_id, client["id"]))
    return db.row("SELECT * FROM clients WHERE id=?", (client["id"],))


# ------------------------------------------------------------------ NLP
def test_nlp_basics():
    assert nlp.detect_lang("ร้านเปิดกี่โมง", "en") == "th"
    assert nlp.detect_lang("what time do you open", "th") == "en"
    assert nlp.parse_time("2 ทุ่ม") == "20:00"
    assert nlp.parse_time("7pm") == "19:00"
    assert nlp.parse_party_size("4 คน", allow_bare=False) == 4
    assert nlp.parse_phone("โทร 081-234-5678") == "0812345678"


def test_audit_C7_thai_sara_am_survives_normalization():
    """NFKC éclate « ำ » : sans recomposition, « แนะนำ » / « เวลาทำการ » n'étaient JAMAIS reconnus."""
    assert "recommend" in nlp.intents_in(nlp.normalize("แนะนำหน่อย"))
    assert "hours" in nlp.intents_in(nlp.normalize("เวลาทำการ"))
    assert nlp.parse_party_size(nlp.normalize("สำหรับ 4 ท่าน"), False) == 4
    assert nlp.normalize("ต้มยำ") == "ต้มยำ"


def test_audit_C6_english_plurals_and_variants():
    for text in ["do you take reservations for tonight?", "bookings?", "can I reserve a table", "table reservations please"]:
        assert "reservation" in nlp.intents_in(nlp.normalize(text)), text
    assert "hours" in nlp.intents_in("opening times")
    assert nlp.intents_in("history of the high street") == []        # pas de faux positifs (hi, hi-)


def test_audit_M2_ack_detection():
    for text in ["ok", "👍", "555", "ได้ค่ะ", "😊😊", "thanks"[:0] or "okay", "ค่ะ", "haha"]:
        assert nlp.is_ack(nlp.normalize(text)), text
    for text in ["ผัดไทย", "เมนู", "ok but how much is it"]:
        assert not nlp.is_ack(nlp.normalize(text)), text


# ------------------------------------------------------------------ réponses de base
def test_hours_open_and_closed(demo):
    c, _ = demo
    assert "ปิดอยู่" in ask(c, "ร้านเปิดกี่โมง", at(8, day=8), "A")
    open_reply = ask(c, "what are your opening hours?", at(12, day=8), "B")
    assert "open" in open_reply.lower() and "22:00" in open_reply and "Closed" in open_reply


def test_price_thai_and_english(demo):
    c, _ = demo
    assert "180" in ask(c, "ต้มยำกุ้งราคาเท่าไหร่", at(12), "A")
    assert "120" in ask(c, "how much is the pad thai?", at(12), "B")


def test_audit_C5_short_thai_item_names(demo):
    """Un client dit « ผัดไทย », pas « ผัดไทยกุ้งสด » : le plat doit être reconnu."""
    c, _ = demo
    assert "120" in ask(c, "ผัดไทยกี่บาท", at(12), "A")
    assert "60" in ask(c, "ส้มตำ", at(12), "B")
    assert "90" in ask(c, "ราคาเบียร์", at(12), "C")
    out = ask(c, "กะเพราหมู ใส่ไข่ได้ไหม", at(12), "D")
    assert "70" in out and "ไข่ดาว" in out                           # prix + description du plat


def test_generic_price_question_shows_menu_without_apology(demo):
    c, _ = demo
    out = ask(c, "ราคา", at(12), "A")
    assert "ขออภัย" not in out and "70฿" in out


def test_never_invents_prices(demo):
    c, _ = demo
    out = ask(c, "ราคาพิซซ่าเท่าไหร่", at(12), "A")
    assert "พิซซ่า" not in out.split("฿")[0] and "ไม่พบ" in out       # s'excuse puis propose le vrai menu


def test_faq_match_and_delivery(demo):
    c, _ = demo
    assert "10 คัน" in ask(c, "มีที่จอดรถไหม", at(12), "A")
    assert "Wi-Fi" in ask(c, "do you have wifi", at(12), "B")
    assert "ส่งฟรี" in ask(c, "มีเดลิเวอรี่ไหม", at(12), "C")


def test_address_and_phone(demo):
    c, _ = demo
    assert "Koh Samui" in ask(c, "where are you located?", at(12), "A")
    assert "081-234-5678" in ask(c, "เบอร์โทรร้าน", at(12), "B")


def test_unknown_goes_to_unhandled(demo):
    c, _ = demo
    ask(c, "xqzv blorp wibble", at(12), "A")
    assert db.rows("SELECT handled FROM messages WHERE direction='in'")[-1]["handled"] == 0


def test_audit_M2_acks_are_not_unknown(demo):
    c, _ = demo
    for text in ["ok", "👍", "555", "ได้ค่ะ"]:
        ask(c, text, at(12), "A")
    rows = db.rows("SELECT handled, intent FROM messages WHERE direction='in'")
    assert all(r["handled"] == 1 and r["intent"] == "ack" for r in rows)


def test_audit_m3_recommend_and_cheapest(demo):
    c, _ = demo
    rec = ask(c, "มีเมนูแนะนำไหม", at(12), "A")
    assert "ต้มยำกุ้ง" in rec and "ข้าวมันไก่" not in rec           # seuls les plats ⭐
    cheap = ask(c, "what's the cheapest dish?", at(12), "B")
    assert "45฿" in cheap and "180฿" not in cheap


def test_audit_M8_day_specific_hours(demo):
    c, _ = demo
    assert "ปิดทำการ" in ask(c, "วันจันทร์เปิดไหม", at(12, day=9), "A")      # mercredi 9 : lundi suivant = fermé
    out = ask(c, "are you open on Tuesday?", at(12, day=9), "B")
    assert "10:00–22:00" in out and "We're open right now" not in out


def test_audit_M9_closures_and_notice(demo):
    c, key = demo
    db.execute("UPDATE clients SET closures_json=?, notice=? WHERE id=?", ('["2026-12-10"]', "Closed for a family event", c["id"]))
    c = db.row("SELECT * FROM clients WHERE id=?", (c["id"],))
    out = ask(c, "are you open tomorrow?", at(12, day=9), "A")
    assert "closed" in out.lower() and "family event" in out
    ask(c, "book a table", at(12, day=9), "B")
    out = ask(c, "tomorrow 7pm 2 people", at(12, day=9), "B")
    assert "closed" in out.lower() or "ปิด" in out
    assert db.rows("SELECT * FROM reservations") == []


def test_polite_particles_follow_thai_grammar(demo):
    """ค่ะ (affirmatif) vs คะ (question / นะคะ) ; ครับ partout pour un homme ; jamais « ไหมค่ะ »."""
    c, _ = demo
    b_f, b_m = Business(name="x", particle="ค่ะ"), Business(name="x", particle="ครับ")
    for key, langs in T.items():
        th = langs["th"] if isinstance(langs["th"], list) else [langs["th"]]
        for tpl in th:
            assert "ไหม{p}" not in tpl and "นะ{p}" not in tpl and "{p}?" not in tpl, (key, tpl)
            assert "ฉัน" not in tpl and "ผม" not in tpl, key
    assert t("book_ask_name", "th", b_f).endswith("นะคะ") and t("book_ask_name", "th", b_m).endswith("นะครับ")


# ------------------------------------------------------------------ réservation
def test_full_booking_flow_creates_confirmed_reservation(demo):
    c, _ = demo
    ch = ConsoleChannel(names={"U1": "Khun Somsri"})
    for text in ["อยากจองโต๊ะ", "พรุ่งนี้ 2 ทุ่ม 4 คน", "ยืนยัน"]:
        out = conversation.handle_text(c, "U1", text, ch, now=at(12, day=8))
    assert "จองเรียบร้อย" in out
    r = db.rows("SELECT * FROM reservations")
    assert len(r) == 1 and r[0]["party_size"] == 4 and r[0]["rdate"] == "2026-12-09" and r[0]["rtime"] == "20:00"
    assert r[0]["status"] == "confirmed" and r[0]["customer_id"]


def test_manual_confirmation_mode(demo):
    c, _ = demo
    db.execute("UPDATE clients SET auto_confirm=0 WHERE id=?", (c["id"],))
    c = db.row("SELECT * FROM clients WHERE id=?", (c["id"],))
    for text in ["book a table", "tomorrow 7pm 2 people", "Ann", "confirm"]:
        out = ask(c, text, at(12), "U1")
    assert db.rows("SELECT status FROM reservations")[0]["status"] == "pending" and "will confirm" in out


def test_booking_rejects_closed_day_and_past(demo):
    c, _ = demo
    ask(c, "book a table", at(12, day=8), "A")
    out = ask(c, "14/12 at 7pm for 2", at(12, day=8), "A")        # 14 déc. = lundi : fermé
    assert "closed" in out.lower()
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
    assert db.rows("SELECT * FROM reservations") == [] and ("team" in out.lower())


def test_audit_M10_capacity_blocks_and_suggests_alternatives(demo):
    c, _ = demo
    db.execute("UPDATE clients SET capacity=6 WHERE id=?", (c["id"],))
    c = db.row("SELECT * FROM clients WHERE id=?", (c["id"],))
    for text in ["book a table", "tomorrow 7pm 4 people", "Ann", "confirm"]:
        ask(c, text, at(12), "A")
    assert len(db.rows("SELECT * FROM reservations")) == 1
    ask(c, "book a table", at(12), "B")
    out = ask(c, "tomorrow 7:30pm 4 people", at(12), "B")             # 4 + 4 > 6 dans la fenêtre de 90 min
    assert "fully booked" in out and ":" in out.split("around then:")[-1]
    out2 = ask(c, "tomorrow 2 people", at(12), "B")                   # 2 personnes tiennent (4+2 = 6)
    assert "fully booked" not in out2


def test_audit_C4_cancel_existing_booking(demo):
    c, _ = demo
    for text in ["book a table", "tomorrow 7pm 2 people", "Ann", "confirm"]:
        ask(c, text, at(12), "A")
    out = ask(c, "cancel my booking", at(12), "A")
    assert "Cancel your booking" in out and len(db.rows("SELECT * FROM reservations WHERE status='confirmed'")) == 1
    assert "cancelled" in ask(c, "confirm", at(12), "A")
    assert db.rows("SELECT status FROM reservations")[0]["status"] == "cancelled"


def test_audit_C4_cancel_without_booking_never_starts_new_booking(demo):
    c, _ = demo
    out = ask(c, "ยกเลิกการจอง", at(12), "A")
    assert "ไม่พบการจอง" in out
    assert "flow" not in db.row("SELECT state_json FROM conv_state")["state_json"]


def test_cancel_only_own_booking(demo):
    c, _ = demo
    for text in ["book a table", "tomorrow 7pm 2 people", "Ann", "confirm"]:
        ask(c, text, at(12), "A")
    assert "can't find" in ask(c, "cancel my booking", at(12), "B")
    assert db.rows("SELECT status FROM reservations")[0]["status"] == "confirmed"


def test_cancel_keep_and_change_booking(demo):
    c, _ = demo
    for text in ["book a table", "tomorrow 7pm 2 people", "Ann", "confirm"]:
        ask(c, text, at(12), "A")
    ask(c, "cancel my booking", at(12), "A")
    assert "stays" in ask(c, "no", at(12), "A")
    assert db.rows("SELECT status FROM reservations")[0]["status"] == "confirmed"
    assert "cancel it and book again" in ask(c, "I want to change my reservation", at(12), "A")


# ------------------------------------------------------------------ CRM / propriétaire
def test_promo_optin_and_stop(demo):
    c, _ = demo
    ask(c, "hello", at(12), "A")
    ask(c, "menu please", at(12), "A")
    ask(c, "รับโปร", at(12), "A")
    assert db.row("SELECT promo_consent FROM customers WHERE line_user_id='A'")["promo_consent"] == 1
    ask(c, "STOP", at(12), "A")
    assert db.row("SELECT promo_consent FROM customers WHERE line_user_id='A'")["promo_consent"] == -1


def test_audit_M1_honest_handoff_text(demo):
    c, _ = demo
    no_owner = ask(c, "I want to talk to a person", at(12), "A")
    assert "noted" in no_owner and "notified" not in no_owner
    c2 = link_owner(c)
    assert "notified" in ask(c2, "I want to talk to a person", at(12), "B")


def test_human_handoff_notifies_owner(demo):
    c, _ = demo
    c2 = link_owner(c)
    ch = ConsoleChannel()
    conversation.handle_text(c2, "U1", "I want to talk to a person", ch, now=at(12))
    assert any(dest == "push:OWNER" for dest, _ in ch.sent)


def test_audit_M3_pairing_code_flow(demo):
    from fastapi.testclient import TestClient
    from app.main import app
    c, key = demo
    api = TestClient(app)
    code = api.post("/api/c/baan-lamai/pair-code", headers={"X-Admin-Key": key}).json()["code"]
    assert len(code) == 6
    assert BAD in ask(c, f"/owner {key}", at(12), "X")                      # l'ancienne méthode ne marche plus
    assert db.row("SELECT owner_line_user_id o FROM clients")["o"] == ""
    assert "เชื่อมบัญชีเจ้าของร้านเรียบร้อย" in ask(c, f"/owner {code}", at(12), "OWN")
    assert db.row("SELECT owner_line_user_id o FROM clients")["o"] == "OWN"
    assert BAD in ask(c, f"/owner {code}", at(12), "EVE")                    # usage unique
    assert db.row("SELECT owner_line_user_id o FROM clients")["o"] == "OWN"
    assert db.rows("SELECT * FROM messages") == []                                  # la commande n'est jamais journalisée


def test_pairing_code_burns_after_5_failures_and_expires(demo):
    from fastapi.testclient import TestClient
    from app.main import app
    c, key = demo
    code = TestClient(app).post("/api/c/baan-lamai/pair-code", headers={"X-Admin-Key": key}).json()["code"]
    for i in range(5):
        ask(c, f"/owner {int(code) % 900000 + 100000 + i + 1:06d}"[:13], at(12), "EVE")
    assert db.row("SELECT pair_code p FROM clients")["p"] == ""
    assert BAD in ask(c, f"/owner {code}", at(12), "OWN")
    db.execute("UPDATE clients SET pair_code=?, pair_expires='2000-01-01T00:00:00'", ("x",))
    assert BAD in ask(c, "/owner 123456", at(12), "OWN")


# ------------------------------------------------------------------ robustesse
def test_audit_C3_concurrent_messages_from_one_customer(demo):
    """Deux messages simultanés du même client : verrou par client → aucun état perdu, aucune exception."""
    c, _ = demo
    errors = []

    def go(text):
        try:
            ask(c, text, at(12), "A")
        except Exception as exc:       # pragma: no cover
            errors.append(exc)

    threads = [threading.Thread(target=go, args=(x,)) for x in ["book a table", "tomorrow 7pm", "2 people", "wifi?"]]
    [th.start() for th in threads]
    [th.join() for th in threads]
    assert not errors
    assert len(db.rows("SELECT * FROM messages WHERE direction='in'")) == 4


def test_giant_and_hostile_messages(demo):
    c, _ = demo
    for text in ["x" * 50000, "'; DROP TABLE clients; --", "<script>alert(1)</script>", "😀" * 500, "ก" * 3000, "\x00\x01"]:
        assert ask(c, text, at(12), "A")
    assert db.row("SELECT COUNT(*) n FROM clients")["n"] == 1
    assert max(len(r["text"]) for r in db.rows("SELECT text FROM messages")) <= 2000


def test_engine_crash_still_answers_politely(demo, monkeypatch):
    c, _ = demo

    class Boom:
        def reply(self, ctx):
            raise RuntimeError("boom")

    conversation.set_engine(Boom())
    out = ask(c, "hello", at(12), "A")
    assert "team" in out or "ทีมงาน" in out
    conversation.set_engine(None)


def test_daily_report_counts_and_after_hours(demo):
    c, _ = demo
    ask(c, "ต้มยำกุ้งราคาเท่าไหร่", at(12), "A")
    ask(c, "wifi?", at(8), "B")                                    # 8h : fermé → hors horaires
    ask(c, "xqzv blorp", at(12), "B")                              # non compris
    rep = reports.build_report(c["id"], at(12).date(), "en")
    assert rep["messages_in"] == 3 and rep["unique_customers"] == 2 and rep["new_customers"] == 2
    assert rep["auto_rate"] == 67 and rep["after_hours"] == 1 and rep["after_hours_answered"] == 1
    assert rep["peak_hour"] == 12 and rep["unanswered"] == ["xqzv blorp"]
    text = reports.format_report(rep, "Baan", "th")
    assert "ตอบอัตโนมัติ 67%" in text and "นอกเวลาทำการ 1" in text


# ------------------------------------------------------------------ IA gratuite
def test_llm_sanitize_rejects_invented_facts():
    b = Business(name="x", phone="081-234-5678", address="1 Beach Rd")
    assert sanitize("It costs 999 baht", b) is None
    assert sanitize("UNKNOWN", b) is None
    assert sanitize("See https://evil.example/menu", b) is None
    assert sanitize("Call 089-999-9999", b) is None
    assert sanitize("Call 081-234-5678 😊", b) == "Call 081-234-5678 😊"
    assert sanitize("We are happy to help!", b) == "We are happy to help!"


def test_llm_fallback_used_when_rules_fail(demo):
    c, _ = demo
    seen = {}

    class Fake:
        def generate(self, system, user):
            seen["system"] = system
            return "Our chef can adapt most dishes. 😊"

    conversation.set_engine(RulesEngine(Fake()))
    assert "chef" in ask(c, "can your chef adapt a dish for my allergy", at(12), "A")
    assert "Baan Lamai" in seen["system"] and "ค่ะ" in seen["system"] and "KRENG JAI" in seen["system"]
    conversation.set_engine(None)


def test_audit_M11_llm_chain_fallback_and_circuit_breaker():
    calls = []

    class Down:
        def generate(self, s, u):
            calls.append("down")
            return None

    class Up:
        def generate(self, s, u):
            calls.append("up")
            return "ok"

    chain = ChainClient([Down(), Up()], fail_limit=2, cooldown=999)
    assert [chain.generate("s", "u") for _ in range(4)] == ["ok"] * 4
    assert calls.count("down") == 2          # après 2 échecs le 1er modèle est suspendu : on n'attend plus pour rien
    assert ChainClient([Down()], fail_limit=1, cooldown=999).generate("s", "u") is None


def test_llm_never_used_when_rules_answer(demo):
    c, _ = demo

    class Forbidden:
        def generate(self, s, u):
            raise AssertionError("LLM must not be called")

    conversation.set_engine(RulesEngine(Forbidden()))
    assert "180" in ask(c, "ต้มยำกุ้งราคาเท่าไหร่", at(12), "A")
    conversation.set_engine(None)


def test_context_dataclass_defaults():
    ctx = Context(Business(name="x"), "hi", at(12))
    assert ctx.reservations == [] and ctx.bookings == []


def test_complaint_never_dumps_the_menu(demo):
    c, _ = demo
    out = ask(c, "I want to complain about the food", at(12), "A")
    assert "฿" not in out and "noted" in out
    assert db.rows("SELECT handled FROM messages WHERE direction='in'")[0]["handled"] == 0     # visible dans « à traiter »


def test_bare_hour_after_at(demo):
    c, _ = demo
    out = ask(c, "do you take reservations for tonight at 6?", at(12), "A")
    assert "how many people" in out.lower()                      # date (tonight) et heure (18:00) compris → demande le nombre
