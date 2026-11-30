"""API d'administration d'UN commerce (/api/c/{slug}/...). Authentification : en-tête X-Admin-Key.

Trop d'échecs d'authentification depuis une même adresse → 429 pendant 10 minutes (anti brute-force).
"""
from __future__ import annotations

import json
import re
import secrets
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field, field_validator

from .. import config, db
from ..engine.base import Context
from ..security import auth_limiter, check_key, hash_key
from ..services import conversation, crm, reports, reservations

router = APIRouter(prefix="/api/c/{slug}")
HHMM = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
PROFILE_COLUMNS = {   # liste blanche : seules ces colonnes peuvent être modifiées par l'API (aucun nom venant du client)
    "name", "business_type", "default_lang", "address", "phone", "maps_url", "about", "greeting_th", "greeting_en",
    "particle", "hours_json", "reservations_enabled", "llm_enabled", "notify_owner", "line_channel_secret",
    "line_access_token", "closures_json", "notice", "capacity", "auto_confirm", "reminders_enabled"}


def auth(slug: str, request: Request, x_admin_key: str | None = Header(default=None)) -> dict:
    ip = request.client.host if request.client else "?"
    if auth_limiter.blocked(ip):
        raise HTTPException(429, "too many attempts, try again in a few minutes")
    client = db.get_client_by_slug(slug)
    if not client or not check_key(x_admin_key, client["admin_key_hash"]):
        auth_limiter.fail(ip)
        raise HTTPException(401, "invalid key")
    auth_limiter.ok(ip)
    return client


class ProfileIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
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
    closures: list[str] | None = None
    notice: str | None = Field(default=None, max_length=300)
    capacity: int | None = Field(default=None, ge=0, le=5000)
    auto_confirm: bool | None = None
    reminders_enabled: bool | None = None
    reservations_enabled: bool | None = None
    llm_enabled: bool | None = None
    notify_owner: bool | None = None
    line_channel_secret: str | None = Field(default=None, max_length=200)
    line_access_token: str | None = Field(default=None, max_length=600)

    @field_validator("closures")
    @classmethod
    def _dates(cls, v):
        if v is None:
            return v
        out = []
        for d in v[:200]:
            try:
                out.append(date.fromisoformat(d).isoformat())
            except ValueError:
                raise ValueError(f"bad date {d!r} (use YYYY-MM-DD)")
        return sorted(set(out))


class MenuIn(BaseModel):
    category: str = Field(default="", max_length=60)
    name_th: str = Field(default="", max_length=120)
    name_en: str = Field(default="", max_length=120)
    price: float | None = Field(default=None, ge=0, le=1_000_000)
    description_th: str = Field(default="", max_length=400)
    description_en: str = Field(default="", max_length=400)
    available: bool = True
    featured: bool = False


class MenuPatch(BaseModel):
    available: bool | None = None
    featured: bool | None = None


class FaqIn(BaseModel):
    question: str = Field(min_length=1, max_length=300)
    answer: str = Field(min_length=1, max_length=1500)
    keywords: str = Field(default="", max_length=300)


class StatusIn(BaseModel):
    status: str = Field(pattern="^(pending|confirmed|cancelled)$")


class ReservationIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    phone: str = Field(default="", max_length=20)
    party_size: int = Field(ge=1, le=200)
    rdate: str
    rtime: str

    @field_validator("rdate")
    @classmethod
    def _d(cls, v):
        date.fromisoformat(v)
        return v

    @field_validator("rtime")
    @classmethod
    def _t(cls, v):
        if not HHMM.match(v):
            raise ValueError("time must be HH:MM")
        return v


class TestIn(BaseModel):
    text: str = Field(max_length=1000)
    state: dict = Field(default_factory=dict)


def _public_client(c: dict) -> dict:
    out = {k: v for k, v in c.items() if k not in ("admin_key_hash", "line_channel_secret", "line_access_token", "pair_code", "pair_expires")}
    out["hours"] = db.hours_of(c)
    try:
        out["closures"] = json.loads(c.get("closures_json") or "[]")
    except ValueError:
        out["closures"] = []
    out.pop("closures_json", None)
    out["line_configured"] = bool(c["line_channel_secret"] and c["line_access_token"])
    out["owner_linked"] = bool(c["owner_line_user_id"])
    out.pop("owner_line_user_id", None)
    out["webhook_url"] = f"{config.settings.public_base_url}/webhook/{c['slug']}"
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
            elif len(v) == 2 and HHMM.match(v[0]) and HHMM.match(v[1]) and v[0] != v[1]:
                hours[k] = v                       # une fermeture après minuit (18:00–02:00) est permise
            else:
                raise HTTPException(422, "hours must be [\"HH:MM\",\"HH:MM\"] (different) or null")
        data["hours_json"] = json.dumps(hours)
    if "closures" in data:
        data["closures_json"] = json.dumps(data.pop("closures"))
    for flag in ("reservations_enabled", "llm_enabled", "notify_owner", "auto_confirm", "reminders_enabled"):
        if flag in data:
            data[flag] = 1 if data[flag] else 0
    assert set(data) <= PROFILE_COLUMNS, "unexpected column"
    if data:
        cols = ", ".join(f"{k}=?" for k in data)          # noms issus de la liste blanche, valeurs paramétrées
        db.execute(f"UPDATE clients SET {cols} WHERE id=?", (*data.values(), client["id"]))  # nosec B608
    return _public_client(db.row("SELECT * FROM clients WHERE id=?", (client["id"],)))


@router.get("/checklist")
def checklist(client: dict = Depends(auth)):
    """Guide de démarrage : ce qui reste à faire pour que le robot soit prêt."""
    n_menu = db.row("SELECT COUNT(*) n FROM menu_items WHERE client_id=?", (client["id"],))["n"]
    n_faq = db.row("SELECT COUNT(*) n FROM faqs WHERE client_id=?", (client["id"],))["n"]
    has_hours = any(v for v in db.hours_of(client).values())
    steps = [("info", bool(client["address"] and client["phone"])), ("hours", has_hours), ("menu", n_menu >= 3),
             ("faq", n_faq >= 3), ("line", bool(client["line_channel_secret"] and client["line_access_token"])),
             ("owner", bool(client["owner_line_user_id"]))]
    return {"steps": [{"key": k, "done": d} for k, d in steps], "done": sum(d for _, d in steps), "total": len(steps)}


@router.post("/pair-code")
def pair_code(client: dict = Depends(auth)):
    """Code à 6 chiffres (15 min, usage unique) à envoyer au compte LINE : « /owner 123456 »."""
    code = f"{secrets.randbelow(1_000_000):06d}"
    expires = (datetime.now(timezone.utc) + timedelta(minutes=15)).replace(tzinfo=None).isoformat(timespec="seconds")
    db.execute("UPDATE clients SET pair_code=?, pair_expires=? WHERE id=?", (hash_key(code), expires, client["id"]))
    return {"code": code, "expires_in_minutes": 15}


@router.delete("/owner")
def unlink_owner(client: dict = Depends(auth)):
    db.execute("UPDATE clients SET owner_line_user_id='' WHERE id=?", (client["id"],))
    return {"ok": True}


# ---------------------------------------------------------------- menu
@router.get("/menu")
def list_menu(client: dict = Depends(auth)):
    return db.rows("SELECT * FROM menu_items WHERE client_id=? ORDER BY sort, id", (client["id"],))


@router.post("/menu")
def add_menu(body: MenuIn, client: dict = Depends(auth)):
    if not (body.name_th.strip() or body.name_en.strip()):
        raise HTTPException(422, "a name is required")
    n = db.row("SELECT COALESCE(MAX(sort),0)+1 n FROM menu_items WHERE client_id=?", (client["id"],))["n"]
    iid = db.execute("INSERT INTO menu_items(client_id,category,name_th,name_en,price,description_th,description_en,available,featured,sort)"
                     " VALUES(?,?,?,?,?,?,?,?,?,?)", (client["id"], body.category, body.name_th.strip(), body.name_en.strip(), body.price,
                                                      body.description_th, body.description_en, int(body.available), int(body.featured), n))
    return db.row("SELECT * FROM menu_items WHERE id=?", (iid,))


@router.put("/menu/{item_id}")
def edit_menu(item_id: int, body: MenuIn, client: dict = Depends(auth)):
    if not db.row("SELECT id FROM menu_items WHERE id=? AND client_id=?", (item_id, client["id"])):
        raise HTTPException(404, "item not found")
    db.execute("UPDATE menu_items SET category=?,name_th=?,name_en=?,price=?,description_th=?,description_en=?,available=?,featured=? WHERE id=?",
               (body.category, body.name_th, body.name_en, body.price, body.description_th, body.description_en,
                int(body.available), int(body.featured), item_id))
    return db.row("SELECT * FROM menu_items WHERE id=?", (item_id,))


@router.patch("/menu/{item_id}")
def patch_menu(item_id: int, body: MenuPatch, client: dict = Depends(auth)):
    """Bascule rapide « épuisé » / « recommandé » sans rouvrir la fiche."""
    if not db.row("SELECT id FROM menu_items WHERE id=? AND client_id=?", (item_id, client["id"])):
        raise HTTPException(404, "item not found")
    for col, val in (("available", body.available), ("featured", body.featured)):
        if val is not None:
            db.execute(f"UPDATE menu_items SET {col}=? WHERE id=?", (int(val), item_id))  # nosec B608 - col en dur ci-dessus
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


@router.delete("/customers/{cid}")
def delete_customer(cid: int, client: dict = Depends(auth)):
    """Droit à l'effacement (PDPA) : supprime le client, ses messages, ses réservations et son état de conversation."""
    if not db.row("SELECT id FROM customers WHERE id=? AND client_id=?", (cid, client["id"])):
        raise HTTPException(404, "customer not found")
    for table in ("messages", "reservations", "conv_state"):
        col = "customer_id"
        db.execute(f"DELETE FROM {table} WHERE client_id=? AND {col}=?", (client["id"], cid))  # nosec B608 - noms en dur
    db.execute("DELETE FROM customers WHERE id=? AND client_id=?", (cid, client["id"]))
    return {"ok": True}


@router.get("/customers.csv")
def customers_csv(client: dict = Depends(auth)):
    return Response(crm.export_csv(client["id"]), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f"attachment; filename={client['slug']}-customers.csv"})


@router.get("/reservations")
def list_reservations(client: dict = Depends(auth)):
    return db.rows("SELECT * FROM reservations WHERE client_id=? ORDER BY rdate DESC, rtime DESC LIMIT 200", (client["id"],))


@router.post("/reservations")
def add_reservation(body: ReservationIn, client: dict = Depends(auth)):
    """Réservation prise par téléphone / sur place : apparaît dans la liste et compte dans la capacité."""
    local = conversation.local_now(client)
    rid = db.execute("INSERT INTO reservations(client_id,name,phone,party_size,rdate,rtime,status,local_date,created_at)"
                     " VALUES(?,?,?,?,?,?,'confirmed',?,?)",
                     (client["id"], body.name, body.phone, body.party_size, body.rdate, body.rtime, local.date().isoformat(),
                      local.replace(tzinfo=None).isoformat(timespec="seconds")))
    return db.row("SELECT * FROM reservations WHERE id=?", (rid,))


@router.put("/reservations/{rid}")
def set_reservation(rid: int, body: StatusIn, client: dict = Depends(auth)):
    old = db.row("SELECT * FROM reservations WHERE id=? AND client_id=?", (rid, client["id"]))
    if not old:
        raise HTTPException(404, "reservation not found")
    db.execute("UPDATE reservations SET status=? WHERE id=?", (body.status, rid))
    notified = False
    if body.status != old["status"] and body.status in ("confirmed", "cancelled"):
        notified = reservations.notify_customer(rid, body.status)       # le client est prévenu sur LINE
    return {"ok": True, "customer_notified": notified}


@router.get("/messages")
def recent_messages(limit: int = 50, client: dict = Depends(auth)):
    return db.rows("SELECT m.*, c.display_name FROM messages m LEFT JOIN customers c ON c.id=m.customer_id "
                   "WHERE m.client_id=? ORDER BY m.id DESC LIMIT ?", (client["id"], max(1, min(limit, 200))))


# ---------------------------------------------------------------- simulateur (sans écrire en base)
@router.post("/test")
def test_chat(body: TestIn, client: dict = Depends(auth)):
    """Essayer le robot depuis l'admin : état renvoyé au navigateur, rien n'est enregistré."""
    now = conversation.local_now(client)
    ctx = Context(conversation.load_business(client), body.text, now, "ลูกค้าทดสอบ", dict(body.state), False, 0, 1, [],
                  conversation._upcoming(client["id"], now.date()))
    res = conversation.get_engine().reply(ctx)
    return {"reply": res.text, "intent": res.intent, "lang": res.lang, "handled": res.handled, "state": res.state}
