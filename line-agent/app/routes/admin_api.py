"""API d'administration d'UN commerce (/api/c/{slug}/...). Authentification : en-tête X-Admin-Key."""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, Field

from .. import db
from ..security import check_key
from ..engine.base import Context
from ..services import conversation, crm, reports

router = APIRouter(prefix="/api/c/{slug}")
HHMM = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def auth(slug: str, x_admin_key: str | None = Header(default=None)) -> dict:
    client = db.get_client_by_slug(slug)
    if not client or not check_key(x_admin_key, client["admin_key_hash"]):
        raise HTTPException(401, "invalid key")
    return client


class ProfileIn(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    business_type: str | None = Field(default=None, pattern="^(restaurant|shop|clinic)$")
    default_lang: str | None = Field(default=None, pattern="^(th|en)$")
    address: str | None = Field(default=None, max_length=400)
    phone: str | None = Field(default=None, max_length=40)
    maps_url: str | None = Field(default=None, max_length=500)
    about: str | None = Field(default=None, max_length=1500)
    greeting_th: str | None = Field(default=None, max_length=600)
    greeting_en: str | None = Field(default=None, max_length=600)
    particle: str | None = Field(default=None, pattern="^(ค่ะ|ครับ)$")
    hours: dict[str, list[str] | None] | None = None
    reservations_enabled: bool | None = None
    llm_enabled: bool | None = None
    notify_owner: bool | None = None
    line_channel_secret: str | None = Field(default=None, max_length=200)
    line_access_token: str | None = Field(default=None, max_length=600)


class MenuIn(BaseModel):
    category: str = Field(default="", max_length=60)
    name_th: str = Field(default="", max_length=120)
    name_en: str = Field(default="", max_length=120)
    price: float | None = Field(default=None, ge=0, le=1_000_000)
    description_th: str = Field(default="", max_length=400)
    description_en: str = Field(default="", max_length=400)
    available: bool = True


class FaqIn(BaseModel):
    question: str = Field(min_length=1, max_length=300)
    answer: str = Field(min_length=1, max_length=1500)
    keywords: str = Field(default="", max_length=300)


class StatusIn(BaseModel):
    status: str = Field(pattern="^(pending|confirmed|cancelled)$")


class TestIn(BaseModel):
    text: str = Field(max_length=1000)
    state: dict = Field(default_factory=dict)


def _public_client(c: dict) -> dict:
    out = {k: v for k, v in c.items() if k not in ("admin_key_hash", "line_channel_secret", "line_access_token")}
    out["hours"] = db.hours_of(c)
    out["line_configured"] = bool(c["line_channel_secret"] and c["line_access_token"])
    out["owner_linked"] = bool(c["owner_line_user_id"])
    return out


# ---------------------------------------------------------------- profil / horaires
@router.get("/profile")
def get_profile(client: dict = Depends(auth)):
    return _public_client(client)


@router.put("/profile")
def put_profile(body: ProfileIn, client: dict = Depends(auth)):
    data = body.model_dump(exclude_none=True)
    if "hours" in data:
        hours = {}
        for k, v in data.pop("hours").items():
            if k not in {"0", "1", "2", "3", "4", "5", "6"}:
                raise HTTPException(422, f"bad weekday {k}")
            if v is None:
                hours[k] = None
            elif len(v) == 2 and HHMM.match(v[0]) and HHMM.match(v[1]):
                hours[k] = v
            else:
                raise HTTPException(422, "hours must be [\"HH:MM\",\"HH:MM\"] or null")
        data["hours_json"] = json.dumps(hours)
    for flag in ("reservations_enabled", "llm_enabled", "notify_owner"):
        if flag in data:
            data[flag] = 1 if data[flag] else 0
    if data:
        cols = ", ".join(f"{k}=?" for k in data)
        db.execute(f"UPDATE clients SET {cols} WHERE id=?", (*data.values(), client["id"]))
    return _public_client(db.row("SELECT * FROM clients WHERE id=?", (client["id"],)))


# ---------------------------------------------------------------- menu
@router.get("/menu")
def list_menu(client: dict = Depends(auth)):
    return db.rows("SELECT * FROM menu_items WHERE client_id=? ORDER BY sort, id", (client["id"],))


@router.post("/menu")
def add_menu(body: MenuIn, client: dict = Depends(auth)):
    if not (body.name_th or body.name_en):
        raise HTTPException(422, "a name is required")
    n = db.row("SELECT COALESCE(MAX(sort),0)+1 n FROM menu_items WHERE client_id=?", (client["id"],))["n"]
    iid = db.execute("INSERT INTO menu_items(client_id,category,name_th,name_en,price,description_th,description_en,available,sort)"
                     " VALUES(?,?,?,?,?,?,?,?,?)", (client["id"], body.category, body.name_th, body.name_en, body.price,
                                                    body.description_th, body.description_en, int(body.available), n))
    return db.row("SELECT * FROM menu_items WHERE id=?", (iid,))


@router.put("/menu/{item_id}")
def edit_menu(item_id: int, body: MenuIn, client: dict = Depends(auth)):
    if not db.row("SELECT id FROM menu_items WHERE id=? AND client_id=?", (item_id, client["id"])):
        raise HTTPException(404, "item not found")
    db.execute("UPDATE menu_items SET category=?,name_th=?,name_en=?,price=?,description_th=?,description_en=?,available=? WHERE id=?",
               (body.category, body.name_th, body.name_en, body.price, body.description_th, body.description_en,
                int(body.available), item_id))
    return db.row("SELECT * FROM menu_items WHERE id=?", (item_id,))


@router.delete("/menu/{item_id}")
def del_menu(item_id: int, client: dict = Depends(auth)):
    db.execute("DELETE FROM menu_items WHERE id=? AND client_id=?", (item_id, client["id"]))
    return {"ok": True}


# ---------------------------------------------------------------- FAQ
@router.get("/faqs")
def list_faqs(client: dict = Depends(auth)):
    return db.rows("SELECT * FROM faqs WHERE client_id=? ORDER BY id", (client["id"],))


@router.post("/faqs")
def add_faq(body: FaqIn, client: dict = Depends(auth)):
    fid = db.execute("INSERT INTO faqs(client_id,question,answer,keywords) VALUES(?,?,?,?)",
                     (client["id"], body.question, body.answer, body.keywords))
    return db.row("SELECT * FROM faqs WHERE id=?", (fid,))


@router.put("/faqs/{faq_id}")
def edit_faq(faq_id: int, body: FaqIn, client: dict = Depends(auth)):
    if not db.row("SELECT id FROM faqs WHERE id=? AND client_id=?", (faq_id, client["id"])):
        raise HTTPException(404, "faq not found")
    db.execute("UPDATE faqs SET question=?,answer=?,keywords=? WHERE id=?", (body.question, body.answer, body.keywords, faq_id))
    return db.row("SELECT * FROM faqs WHERE id=?", (faq_id,))


@router.delete("/faqs/{faq_id}")
def del_faq(faq_id: int, client: dict = Depends(auth)):
    db.execute("DELETE FROM faqs WHERE id=? AND client_id=?", (faq_id, client["id"]))
    return {"ok": True}


# ---------------------------------------------------------------- stats, clients, réservations
@router.get("/stats")
def stats(day: str | None = None, client: dict = Depends(auth)):
    try:
        d = date.fromisoformat(day) if day else conversation.local_now(client).date()
    except ValueError:
        raise HTTPException(422, "day must be YYYY-MM-DD")
    rep = reports.build_report(client["id"], d, client["default_lang"])
    week = []
    for i in range(6, -1, -1):
        dd = d - timedelta(days=i)
        n = db.row("SELECT COUNT(*) n FROM messages WHERE client_id=? AND local_date=? AND direction='in'",
                   (client["id"], dd.isoformat()))["n"]
        week.append({"date": dd.isoformat(), "messages": n})
    rep["week"] = week
    rep["text"] = reports.format_report(rep, client["name"], client["default_lang"])
    return rep


@router.get("/customers")
def customers(optin: bool = False, client: dict = Depends(auth)):
    return crm.list_customers(client["id"], optin)


@router.get("/customers.csv")
def customers_csv(client: dict = Depends(auth)):
    return Response(crm.export_csv(client["id"]), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f"attachment; filename={client['slug']}-customers.csv"})


@router.get("/reservations")
def reservations(client: dict = Depends(auth)):
    return db.rows("SELECT * FROM reservations WHERE client_id=? ORDER BY rdate DESC, rtime DESC LIMIT 200", (client["id"],))


@router.put("/reservations/{rid}")
def set_reservation(rid: int, body: StatusIn, client: dict = Depends(auth)):
    if not db.row("SELECT id FROM reservations WHERE id=? AND client_id=?", (rid, client["id"])):
        raise HTTPException(404, "reservation not found")
    db.execute("UPDATE reservations SET status=? WHERE id=?", (body.status, rid))
    return {"ok": True}


@router.get("/messages")
def recent_messages(limit: int = 50, client: dict = Depends(auth)):
    return db.rows("SELECT m.*, c.display_name FROM messages m LEFT JOIN customers c ON c.id=m.customer_id "
                   "WHERE m.client_id=? ORDER BY m.id DESC LIMIT ?", (client["id"], max(1, min(limit, 200))))


# ---------------------------------------------------------------- simulateur (sans écrire en base)
@router.post("/test")
def test_chat(body: TestIn, client: dict = Depends(auth)):
    """Essayer le robot depuis l'admin : état renvoyé au navigateur, rien n'est enregistré."""
    now = conversation.local_now(client)
    ctx = Context(conversation.load_business(client), body.text, now, "", dict(body.state), False, 0, 1)
    res = conversation.get_engine().reply(ctx)
    return {"reply": res.text, "intent": res.intent, "lang": res.lang, "handled": res.handled, "state": res.state}
