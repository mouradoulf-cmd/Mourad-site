"""Tests de l'intégration LINE : signature, analyse des événements, webhook complet."""
import json

from fastapi.testclient import TestClient

from app.channels.console import ConsoleChannel
from app.channels.line import parse_events, _split
from app.routes import webhook
from app.security import sign_line_body, verify_line_signature


def test_signature_roundtrip():
    body = b'{"events":[]}'
    sig = sign_line_body(body, "secret")
    assert verify_line_signature(body, sig, "secret")
    assert not verify_line_signature(body, sig, "other")
    assert not verify_line_signature(body, None, "secret")
    assert not verify_line_signature(body, "garbage", "secret")


def test_parse_events():
    payload = {"events": [
        {"type": "message", "replyToken": "r1", "webhookEventId": "e1", "source": {"userId": "U1"},
         "message": {"type": "text", "text": "hi"}},
        {"type": "message", "replyToken": "r2", "source": {"userId": "U1"}, "message": {"type": "sticker"}},
        {"type": "follow", "replyToken": "r3", "source": {"userId": "U2"}},
        {"type": "message", "source": {"type": "group"}, "message": {"type": "text", "text": "x"}},
        {"type": "beacon", "source": {"userId": "U3"}},
    ]}
    evs = parse_events(payload)
    assert [e["type"] for e in evs] == ["message", "message", "follow"]
    assert evs[0]["text"] == "hi" and evs[1]["kind"] == "sticker" and evs[1]["text"] == ""


def test_split_long_text():
    parts = _split("x" * 12000)
    assert all(len(p) <= 4900 for p in parts) and len(parts) <= 5


def test_process_payload_replies_and_dedups(demo):
    c, _ = demo
    ch = ConsoleChannel()
    payload = {"events": [{"type": "message", "replyToken": "tok", "webhookEventId": "evt-1",
                           "source": {"userId": "U9"}, "message": {"type": "text", "text": "wifi?"}}]}
    assert webhook.process_payload(c, payload, ch) == 1
    assert webhook.process_payload(c, payload, ch) == 0          # même événement redélivré
    assert ch.sent[0][0] == "reply:tok"


def test_webhook_http_signature(demo, monkeypatch):
    c, _ = demo
    from app.main import app
    sent = []
    monkeypatch.setattr(webhook, "LineChannel", lambda token: _Rec(sent))
    client = TestClient(app)
    body = json.dumps({"events": [{"type": "message", "replyToken": "t", "webhookEventId": "e-http",
                                   "source": {"userId": "U5"}, "message": {"type": "text", "text": "ที่อยู่ร้าน"}}]}).encode()
    bad = client.post("/webhook/baan-lamai", content=body, headers={"x-line-signature": "nope"})
    assert bad.status_code == 403
    ok = client.post("/webhook/baan-lamai", content=body, headers={"x-line-signature": sign_line_body(body, "demo-secret")})
    assert ok.status_code == 200 and sent and "Koh Samui" in sent[0]
    verify = b'{"destination":"U","events":[]}'
    assert client.post("/webhook/baan-lamai", content=verify,
                       headers={"x-line-signature": sign_line_body(verify, "demo-secret")}).status_code == 200
    assert client.post("/webhook/unknown", content=b"{}").status_code == 404


class _Rec(ConsoleChannel):
    def __init__(self, sink):
        super().__init__()
        self.sink = sink

    def reply(self, token, text):
        self.sink.append(text)
        return True
