"""Tests de l'API d'administration."""
from fastapi.testclient import TestClient

from app.main import app


def H(key):
    return {"X-Admin-Key": key}


def test_auth_required(demo):
    c = TestClient(app)
    assert c.get("/api/c/baan-lamai/profile").status_code == 401
    assert c.get("/api/c/baan-lamai/profile", headers=H("lk_bad")).status_code == 401


def test_profile_hours_menu_faq_crud(demo):
    _, key = demo
    c = TestClient(app)
    p = c.put("/api/c/baan-lamai/profile", headers=H(key), json={
        "address": "New address", "hours": {"0": ["09:00", "21:00"], "1": None}}).json()
    assert p["address"] == "New address" and p["hours"]["0"] == ["09:00", "21:00"] and p["hours"]["1"] is None
    assert c.put("/api/c/baan-lamai/profile", headers=H(key), json={"hours": {"0": ["25:00", "21:00"]}}).status_code == 422
    assert c.put("/api/c/baan-lamai/profile", headers=H(key), json={"hours": {"9": None}}).status_code == 422
    item = c.post("/api/c/baan-lamai/menu", headers=H(key), json={"name_en": "Fried rice", "price": 80, "category": "Rice"}).json()
    assert c.put(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key),
                 json={"name_en": "Fried rice", "price": 85, "available": False}).json()["price"] == 85
    assert c.post("/api/c/baan-lamai/menu", headers=H(key), json={"price": 1}).status_code == 422
    assert c.delete(f"/api/c/baan-lamai/menu/{item['id']}", headers=H(key)).json()["ok"]
    f = c.post("/api/c/baan-lamai/faqs", headers=H(key), json={"question": "Delivery?", "answer": "Yes", "keywords": "delivery"}).json()
    assert any(x["id"] == f["id"] for x in c.get("/api/c/baan-lamai/faqs", headers=H(key)).json())


def test_secrets_never_returned(demo):
    _, key = demo
    p = TestClient(app).get("/api/c/baan-lamai/profile", headers=H(key)).json()
    assert "admin_key_hash" not in p and "line_access_token" not in p and "line_channel_secret" not in p
    assert p["line_configured"] is True


def test_test_chat_does_not_persist(demo):
    from app import db
    _, key = demo
    c = TestClient(app)
    r = c.post("/api/c/baan-lamai/test", headers=H(key), json={"text": "wifi?"}).json()
    assert "Wi-Fi" in r["reply"]
    assert db.rows("SELECT * FROM messages") == []


def test_stats_and_customers_export(demo):
    from app.channels.console import ConsoleChannel
    from app.services import conversation
    from tests.conftest import at
    cl, key = demo
    conversation.handle_text(cl, "U1", "wifi?", ConsoleChannel(), now=at(12))
    c = TestClient(app)
    s = c.get("/api/c/baan-lamai/stats", params={"day": "2026-12-08"}, headers=H(key)).json()
    assert s["messages_in"] == 1 and len(s["week"]) == 7 and "Baan Lamai" in s["text"]
    assert c.get("/api/c/baan-lamai/stats", params={"day": "bad"}, headers=H(key)).status_code == 422
    csv = c.get("/api/c/baan-lamai/customers.csv", headers=H(key))
    assert csv.status_code == 200 and "line_user_id" in csv.text and "U1" in csv.text


def test_reservation_status(demo):
    from app import db
    cl, key = demo
    rid = db.execute("INSERT INTO reservations(client_id,name,party_size,rdate,rtime,local_date,created_at)"
                     " VALUES(?,?,?,?,?,?,?)", (cl["id"], "A", 2, "2026-12-09", "19:00", "2026-12-08", "2026-12-08T10:00:00"))
    c = TestClient(app)
    assert c.put(f"/api/c/baan-lamai/reservations/{rid}", headers=H(key), json={"status": "confirmed"}).status_code == 200
    assert c.put(f"/api/c/baan-lamai/reservations/{rid}", headers=H(key), json={"status": "weird"}).status_code == 422
    assert c.get("/api/c/baan-lamai/reservations", headers=H(key)).json()[0]["status"] == "confirmed"


def test_super_api(demo):
    c = TestClient(app)
    assert c.post("/api/super/clients", json={"slug": "new-shop", "name": "N"}).status_code == 401
    r = c.post("/api/super/clients", headers={"X-Super-Key": "super-test-key"}, json={"slug": "new-shop", "name": "N"})
    assert r.status_code == 200 and r.json()["admin_key"].startswith("lk_")
    assert c.post("/api/super/clients", headers={"X-Super-Key": "super-test-key"}, json={"slug": "new-shop", "name": "N"}).status_code == 409
    assert c.post("/api/super/clients", headers={"X-Super-Key": "super-test-key"}, json={"slug": "Bad Slug", "name": "N"}).status_code == 422
