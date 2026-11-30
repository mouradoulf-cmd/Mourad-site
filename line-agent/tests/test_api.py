"""Tests de l'API d'administration, de la sécurité et de la santé du serveur."""
from fastapi.testclient import TestClient

from app import db
from app.channels.console import ConsoleChannel
from app.main import app
from app.services import conversation
from tests.conftest import at


def H(key):
    return {"X-Admin-Key": key}


def test_auth_required(demo):
    c = TestClient(app)
    assert c.get("/api/c/baan-lamai/profile").status_code == 401
    assert c.get("/api/c/baan-lamai/profile", headers=H("lk_bad")).status_code == 401
    assert c.get("/api/c/nobody/profile", headers=H("lk_bad")).status_code == 401      # même réponse : pas d'énumération


def test_audit_M4_brute_force_lockout(demo):
    _, key = demo
    c = TestClient(app)
    for _ in range(10):
        assert c.get("/api/c/baan-lamai/profile", headers=H("lk_guess")).status_code == 401
    assert c.get("/api/c/baan-lamai/profile", headers=H(key)).status_code == 429       # même la bonne clé : bloqué 10 min
    assert c.post("/api/super/clients", headers={"X-Super-Key": "x"}, json={"slug": "ab", "name": "n"}).status_code in (401, 429)


def test_profile_hours_closures_crud(demo):
    _, key = demo
    c = TestClient(app)
    p = c.put("/api/c/baan-lamai/profile", headers=H(key), json={
        "address": "New address", "hours": {"0": ["09:00", "21:00"], "1": None, "2": ["18:00", "02:00"]},
        "closures": ["2026-12-25", "2026-12-24", "2026-12-25"], "notice": "Songkran special", "capacity": 30,
        "auto_confirm": False}).json()
    assert p["address"] == "New address" and p["hours"]["0"] == ["09:00", "21:00"] and p["hours"]["1"] is None
    assert p["hours"]["2"] == ["18:00", "02:00"]                                       # fermeture après minuit permise
    assert p["closures"] == ["2026-12-24", "2026-12-25"] and p["capacity"] == 30 and p["auto_confirm"] == 0
    for bad in ({"hours": {"0": ["25:00", "21:00"]}}, {"hours": {"9": None}}, {"hours": {"0": ["10:00", "10:00"]}},
                {"closures": ["not-a-date"]}, {"capacity": -1}, {"particle": "xx"}, {"name": ""}):
        assert c.put("/api/c/baan-lamai/profile", headers=H(key), json=bad).status_code == 422, bad


def test_menu_and_faq_crud_and_quick_toggles(demo):
    _, key = demo
    c = TestClient(app)
    item = c.post("/api/c/baan-lamai/menu", headers=H(key), json={"name_en": "Fried rice", "price": 80, "category": "Rice"}).json()
    assert c.put(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key),
                 json={"name_en": "Fried rice", "price": 85, "available": False, "featured": True}).json()["price"] == 85
    p = c.patch(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key), json={"available": True}).json()
    assert p["available"] == 1 and p["featured"] == 1
    assert c.post("/api/c/baan-lamai/menu", headers=H(key), json={"price": 1}).status_code == 422
    assert c.post("/api/c/baan-lamai/menu", headers=H(key), json={"name_en": "x", "price": -5}).status_code == 422
    assert c.patch("/api/c/baan-lamai/menu/99999", headers=H(key), json={"available": True}).status_code == 404
    assert c.delete(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key)).json()["ok"]
    f = c.post("/api/c/baan-lamai/faqs", headers=H(key), json={"question": "Delivery?", "answer": "Yes", "keywords": "delivery"}).json()
    assert any(x["id"] == f["id"] for x in c.get("/api/c/baan-lamai/faqs", headers=H(key)).json())


def test_isolation_between_clients(demo):
    from app.routes.super_api import NewClient, create_client
    _, key = demo
    other, other_key = create_client(NewClient(slug="other-shop", name="Other"))
    c = TestClient(app)
    item = c.post("/api/c/other-shop/menu", headers=H(other_key), json={"name_en": "Secret dish", "price": 1}).json()
    assert c.put(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key), json={"name_en": "hack"}).status_code == 404
    assert c.delete(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key)).status_code == 200      # sans effet
    assert any(m["name_en"] == "Secret dish" for m in c.get("/api/c/other-shop/menu", headers=H(other_key)).json())
    assert c.get("/api/c/other-shop/profile", headers=H(key)).status_code == 401


def test_secrets_never_returned(demo):
    _, key = demo
    p = TestClient(app).get("/api/c/baan-lamai/profile", headers=H(key)).json()
    for secret in ("admin_key_hash", "line_access_token", "line_channel_secret", "pair_code", "owner_line_user_id"):
        assert secret not in p
    assert p["line_configured"] is True and p["webhook_url"] == "http://test/webhook/baan-lamai"


def test_checklist_and_pair_code(demo):
    _, key = demo
    c = TestClient(app)
    cl = c.get("/api/c/baan-lamai/checklist", headers=H(key)).json()
    assert cl["total"] == 6 and {s["key"]: s["done"] for s in cl["steps"]}["owner"] is False and cl["done"] == 5
    assert len(c.post("/api/c/baan-lamai/pair-code", headers=H(key)).json()["code"]) == 6
    db.execute("UPDATE clients SET owner_line_user_id='OWN'")
    assert c.get("/api/c/baan-lamai/checklist", headers=H(key)).json()["done"] == 6
    assert c.delete("/api/c/baan-lamai/owner", headers=H(key)).json()["ok"]


def test_test_chat_does_not_persist(demo):
    _, key = demo
    c = TestClient(app)
    r = c.post("/api/c/baan-lamai/test", headers=H(key), json={"text": "wifi?"}).json()
    assert "Wi-Fi" in r["reply"] and db.rows("SELECT * FROM messages") == []
    r = c.post("/api/c/baan-lamai/test", headers=H(key), json={"text": "อยากจองโต๊ะ"}).json()
    r2 = c.post("/api/c/baan-lamai/test", headers=H(key), json={"text": "พรุ่งนี้ 2 ทุ่ม 4 คน", "state": r["state"]}).json()
    assert "สรุปการจอง" in r2["reply"] and db.rows("SELECT * FROM reservations") == []


def test_stats_customers_export_and_erasure(demo):
    cl, key = demo
    conversation.handle_text(cl, "U1", "wifi?", ConsoleChannel(), now=at(12))
    c = TestClient(app)
    s = c.get("/api/c/baan-lamai/stats", params={"day": "2026-12-08"}, headers=H(key)).json()
    assert s["messages_in"] == 1 and len(s["week"]) == 7 and s["auto_rate"] == 100 and "Baan Lamai" in s["text"]
    assert c.get("/api/c/baan-lamai/stats", params={"day": "bad"}, headers=H(key)).status_code == 422
    csv = c.get("/api/c/baan-lamai/customers.csv", headers=H(key))
    assert csv.status_code == 200 and "line_user_id" in csv.text and "U1" in csv.text
    cid = c.get("/api/c/baan-lamai/customers", headers=H(key)).json()[0]["id"]
    assert c.delete(f"/api/c/baan-lamai/customers/{cid}", headers=H(key)).json()["ok"]            # PDPA : effacement
    assert db.rows("SELECT * FROM customers") == [] and db.rows("SELECT * FROM messages") == []
    assert c.delete(f"/api/c/baan-lamai/customers/{cid}", headers=H(key)).status_code == 404


def test_reservations_manual_status_and_customer_notification(demo, monkeypatch):
    cl, key = demo
    sent = cl["_sent"]
    c = TestClient(app)
    for text in ["book a table", "tomorrow 7pm 2 people", "Ann", "confirm"]:
        conversation.handle_text(cl, "U1", text, ConsoleChannel(), now=at(12))
    rid = db.rows("SELECT id FROM reservations")[0]["id"]
    db.execute("UPDATE reservations SET status='pending'")
    r = c.put(f"/api/c/baan-lamai/reservations/{rid}", headers=H(key), json={"status": "confirmed"}).json()
    assert r["customer_notified"] and sent[-1][0] == "push" and sent[-1][1] == "U1" and "confirmed" in sent[-1][2].lower()
    r = c.put(f"/api/c/baan-lamai/reservations/{rid}", headers=H(key), json={"status": "cancelled"}).json()
    assert r["customer_notified"] and "cancel" in sent[-1][2].lower()
    assert c.put(f"/api/c/baan-lamai/reservations/{rid}", headers=H(key), json={"status": "weird"}).status_code == 422
    assert c.put("/api/c/baan-lamai/reservations/99999", headers=H(key), json={"status": "confirmed"}).status_code == 404
    walk = c.post("/api/c/baan-lamai/reservations", headers=H(key),
                  json={"name": "Phone guest", "party_size": 5, "rdate": "2026-12-20", "rtime": "19:00"}).json()
    assert walk["status"] == "confirmed"
    assert c.post("/api/c/baan-lamai/reservations", headers=H(key),
                  json={"name": "x", "party_size": 0, "rdate": "2026-12-20", "rtime": "19:00"}).status_code == 422
    assert c.post("/api/c/baan-lamai/reservations", headers=H(key),
                  json={"name": "x", "party_size": 2, "rdate": "2026-13-45", "rtime": "19:00"}).status_code == 422


def test_super_api(demo):
    c = TestClient(app)
    assert c.post("/api/super/clients", json={"slug": "new-shop", "name": "N"}).status_code == 401
    sk = {"X-Super-Key": "super-test-key"}
    r = c.post("/api/super/clients", headers=sk, json={"slug": "new-shop", "name": "N"})
    assert r.status_code == 200 and r.json()["admin_key"].startswith("lk_")
    assert c.post("/api/super/clients", headers=sk, json={"slug": "new-shop", "name": "N"}).status_code == 409
    assert c.post("/api/super/clients", headers=sk, json={"slug": "Bad Slug", "name": "N"}).status_code == 422
    assert any(x["slug"] == "new-shop" for x in c.get("/api/super/clients", headers=sk).json())
    key2 = c.post("/api/super/clients/new-shop/reset-key", headers=sk).json()["admin_key"]
    assert c.get("/api/c/new-shop/profile", headers=H(key2)).status_code == 200


def test_audit_M16_security_headers_and_hidden_docs(demo):
    c = TestClient(app)
    r = c.get("/admin/")
    assert r.status_code == 200 and r.headers["x-frame-options"] == "DENY" and "default-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff"
    assert c.get("/docs").status_code == 404 and c.get("/openapi.json").status_code == 404


def test_health(demo):
    r = TestClient(app).get("/health").json()
    assert r["status"] == "ok" and r["worker"] is False
