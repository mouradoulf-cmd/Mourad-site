"""Tests de l'intégration LINE : signature, événements, file d'attente durable, webhook HTTP."""
import json
import time

from fastapi.testclient import TestClient

from app import config, db
from app.channels.line import _split, parse_events
from app.security import sign_line_body, verify_line_signature
from app.services import queue
from tests.conftest import RecordingChannel, make_settings


def msg_event(uid, text, eid, token="tok"):
    return {"type": "message", "replyToken": token, "webhookEventId": eid, "source": {"userId": uid},
            "message": {"type": "text", "text": text}}


def test_signature_roundtrip():
    body = b'{"events":[]}'
    sig = sign_line_body(body, "secret")
    assert verify_line_signature(body, sig, "secret")
    assert not verify_line_signature(body, sig, "other")
    assert not verify_line_signature(body, None, "secret")
    assert not verify_line_signature(body, "garbage", "secret")
    assert not verify_line_signature(body, sign_line_body(body, ""), "")        # secret vide : toujours refusé


def test_parse_events():
    payload = {"events": [
        msg_event("U1", "hi", "e1"),
        {"type": "message", "replyToken": "r2", "source": {"userId": "U1"}, "message": {"type": "sticker"}},
        {"type": "follow", "replyToken": "r3", "source": {"userId": "U2"}},
        {"type": "message", "source": {"type": "group"}, "message": {"type": "text", "text": "x"}},
        {"type": "beacon", "source": {"userId": "U3"}},
        "garbage", None,
    ]}
    evs = parse_events(payload)
    assert [e["type"] for e in evs] == ["message", "message", "follow"]
    assert evs[0]["text"] == "hi" and evs[1]["kind"] == "sticker" and evs[1]["text"] == ""
    assert parse_events({"events": "nope"}) == [] and parse_events({}) == []


def test_split_long_text():
    parts = _split("x" * 12000)
    assert all(len(p) <= 4900 for p in parts) and len(parts) <= 5
    assert _split("") == ["…"]


# ------------------------------------------------------------------ file d'attente
def test_queue_replies_and_dedups_across_restarts(demo):
    c, _ = demo
    sent = c["_sent"]
    evs = parse_events({"events": [msg_event("U9", "wifi?", "evt-1")]})
    assert queue.enqueue(c["id"], evs) == 1
    assert queue.enqueue(c["id"], evs) == 0                       # redélivrance : ignorée (anti-doublon en base)
    assert queue.process_all() == 1
    assert sent[0][0] == "reply" and sent[0][1] == "tok" and "Wi-Fi" in sent[0][2]
    assert queue.enqueue(c["id"], evs) == 0                       # même après traitement / « redémarrage »
    assert queue.stats() == {"done": 1}


def test_audit_C2_reply_token_refused_falls_back_to_push(demo, monkeypatch):
    c, _ = demo
    sent = c["_sent"]
    monkeypatch.setattr(queue, "channel_factory", lambda cl: RecordingChannel(sent, fail_reply=True))
    queue.enqueue(c["id"], parse_events({"events": [msg_event("U9", "wifi?", "e1")]}))
    queue.process_all()
    assert sent[0][0] == "push" and sent[0][1] == "U9" and "Wi-Fi" in sent[0][2]


def test_audit_C2_total_failure_retries_then_dead_without_recomputing(demo, monkeypatch):
    c, _ = demo
    sent = c["_sent"]
    monkeypatch.setattr(queue, "channel_factory", lambda cl: RecordingChannel(sent, fail_reply=True, fail_push=True))
    queue.enqueue(c["id"], parse_events({"events": [msg_event("U9", "wifi?", "e1")]}))
    queue.process_all()
    assert queue.stats() == {"pending": 1}                                     # échec 1 : reprise différée (5 s), pas immédiate
    assert db.row("SELECT next_at n FROM inbox")["n"] != ""
    for _ in range(3):
        db.execute("UPDATE inbox SET next_at='' WHERE status='pending'")      # on « avance l'horloge »
        queue.process_all()
    assert queue.stats() == {"dead": 1}
    assert len(db.rows("SELECT * FROM messages WHERE direction='in'")) == 1    # la réponse n'a pas été recalculée 3 fois
    assert "failed" in db.row("SELECT error FROM inbox")["error"].lower()


def test_audit_C2_crash_recovery_requeues_processing_events(demo):
    c, _ = demo
    queue.enqueue(c["id"], parse_events({"events": [msg_event("U9", "wifi?", "e1")]}))
    row = queue._claim()                                                       # le serveur « plante » ici
    assert row and db.row("SELECT status FROM inbox")["status"] == "processing"
    assert queue.process_next() is False                                       # rien d'autre à faire pour l'instant
    assert queue.recover() == 1
    assert queue.process_all() == 1 and c["_sent"]                             # le message n'est pas perdu


def test_per_user_order_is_preserved(demo):
    c, _ = demo
    evs = [msg_event("U1", "book a table", "a", "t1"), msg_event("U1", "tomorrow 7pm", "b", "t2"),
           msg_event("U1", "2 people", "c", "t3")]
    queue.enqueue(c["id"], parse_events({"events": evs}))
    queue.process_all()
    texts = [m[2] for m in c["_sent"]]
    assert "name" in texts[2].lower() or "summary" in texts[2].lower()          # le 3e message a bien vu les 2 premiers


def test_follow_unfollow_and_media_events(demo):
    c, _ = demo
    payload = {"events": [
        {"type": "follow", "replyToken": "f1", "webhookEventId": "f", "source": {"userId": "U5"}},
        {"type": "message", "replyToken": "m1", "webhookEventId": "m", "source": {"userId": "U5"}, "message": {"type": "image"}},
        {"type": "unfollow", "webhookEventId": "u", "source": {"userId": "U5"}}]}
    queue.enqueue(c["id"], parse_events(payload))
    queue.process_all()
    assert "บ้านละไม" in c["_sent"][0][2]                                       # accueil du commerce
    assert "ข้อความ" in c["_sent"][1][2]                                        # image : réponse polie
    assert db.row("SELECT blocked FROM customers WHERE line_user_id='U5'")["blocked"] == 1


def test_rate_limit_drops_spam(demo, monkeypatch):
    c, _ = demo
    monkeypatch.setattr(config, "settings", make_settings(config.settings.db_path, rate_limit_per_min=3))
    evs = [msg_event("SPAM", "hi", f"s{i}", f"t{i}") for i in range(10)]
    queue.enqueue(c["id"], parse_events({"events": evs}))
    queue.process_all()
    assert len(c["_sent"]) == 3


def test_purge_removes_old_done_events(demo):
    c, _ = demo
    queue.enqueue(c["id"], parse_events({"events": [msg_event("U", "hi", "e")]}))
    queue.process_all()
    db.execute("UPDATE inbox SET created_at='2000-01-01T00:00:00'")
    assert queue.purge() == 1


# ------------------------------------------------------------------ webhook HTTP
def test_webhook_http_signature_size_and_flow(demo):
    c, _ = demo
    from app.main import app
    api = TestClient(app)
    body = json.dumps({"events": [msg_event("U5", "ที่อยู่ร้าน", "e-http")]}).encode()
    assert api.post("/webhook/baan-lamai", content=body, headers={"x-line-signature": "nope"}).status_code == 403
    assert api.post("/webhook/baan-lamai", content=body).status_code == 403
    ok = api.post("/webhook/baan-lamai", content=body, headers={"x-line-signature": sign_line_body(body, "demo-secret")})
    assert ok.status_code == 200 and "Koh Samui" in c["_sent"][0][2]            # (sans worker : traité dans la requête)
    ok2 = api.post("/webhook/baan-lamai", content=body, headers={"x-line-signature": sign_line_body(body, "demo-secret")})
    assert ok2.status_code == 200 and len(c["_sent"]) == 1                      # doublon ignoré
    verify = b'{"destination":"U","events":[]}'
    sig = sign_line_body(verify, "demo-secret")
    assert api.post("/webhook/baan-lamai", content=verify, headers={"x-line-signature": sig}).status_code == 200
    assert api.post("/webhook/unknown", content=b"{}").status_code == 404
    big = b"x" * 1_100_000
    assert api.post("/webhook/baan-lamai", content=big, headers={"x-line-signature": sign_line_body(big, "demo-secret")}).status_code == 413
    for junk in (b"not json", b"[1,2,3]", b'"str"', b"\xff\xfe"):
        assert api.post("/webhook/baan-lamai", content=junk, headers={"x-line-signature": sign_line_body(junk, "demo-secret")}).status_code == 200


def test_audit_C1_webhook_answers_fast_while_ai_is_slow(demo, monkeypatch):
    """Avec le worker, le webhook répond 200 immédiatement même si le traitement (IA lente) dure 1,5 s."""
    c, _ = demo
    from app.main import app
    from app.services import conversation
    monkeypatch.setattr(config, "settings", make_settings(config.settings.db_path, worker=True))

    class Slow:
        def reply(self, ctx):
            time.sleep(1.5)
            from app.engine.base import EngineResult
            return EngineResult("slow answer", "ai", "en", True, {})

    conversation.set_engine(Slow())
    queue.start()
    try:
        body = json.dumps({"events": [msg_event("U7", "anything", "slow-1")]}).encode()
        t0 = time.perf_counter()
        r = TestClient(app).post("/webhook/baan-lamai", content=body, headers={"x-line-signature": sign_line_body(body, "demo-secret")})
        assert r.status_code == 200 and time.perf_counter() - t0 < 0.8
        deadline = time.time() + 6
        while not c["_sent"] and time.time() < deadline:
            time.sleep(0.1)
        assert c["_sent"] and c["_sent"][0][2] == "slow answer"
    finally:
        queue.stop()
        conversation.set_engine(None)
