"""Service de conversation : SEUL lien entre le moteur IA, la base de données et les canaux.

Flux d'un message : anti-doublon → limite de débit → fiche client → état de conversation → moteur →
actions (réservation, consentement, alerte patron) → enregistrement des messages → texte de réponse.
Aucune exception ne sort : en cas de problème interne le client reçoit un message d'excuse.
"""
from __future__ import annotations

import json
import logging
import threading
import time
from collections import OrderedDict, defaultdict, deque
from datetime import datetime
from zoneinfo import ZoneInfo

from .. import config, db
from ..engine.base import Business, Context, EngineResult, Faq, MenuItem
from ..engine.llm import build_client
from ..engine.replies import t
from ..engine.rules_engine import RulesEngine
from ..security import check_key
from . import crm

log = logging.getLogger("line_agent.conversation")

_engine: RulesEngine | None = None
_seen_events: "OrderedDict[str, float]" = OrderedDict()
_hits: dict[tuple[int, str], deque] = defaultdict(deque)
_lock = threading.Lock()


def get_engine() -> RulesEngine:
    global _engine
    if _engine is None:
        s = config.settings
        _engine = RulesEngine(build_client(s.llm_provider, s.llm_model, s.llm_base_url, s.llm_api_key, s.llm_timeout))
    return _engine


def set_engine(engine: RulesEngine | None) -> None:
    """Pour les tests : remplace le moteur."""
    global _engine
    _engine = engine


# ---------------------------------------------------------------------- chargement du commerce
def load_business(client: dict) -> Business:
    hours: dict[int, tuple[str, str] | None] = {}
    for k, v in db.hours_of(client).items():
        try:
            hours[int(k)] = (v[0], v[1]) if v else None
        except (ValueError, TypeError, IndexError):
            continue
    menu = [MenuItem(r["category"], r["name_th"], r["name_en"], r["price"], r["description_th"],
                     r["description_en"], bool(r["available"]))
            for r in db.rows("SELECT * FROM menu_items WHERE client_id=? ORDER BY sort, id", (client["id"],))]
    faqs = [Faq(r["question"], r["answer"], [k.strip() for k in r["keywords"].split(",") if k.strip()])
            for r in db.rows("SELECT * FROM faqs WHERE client_id=? ORDER BY id", (client["id"],))]
    return Business(
        name=client["name"], business_type=client["business_type"], default_lang=client["default_lang"],
        address=client["address"], phone=client["phone"], maps_url=client["maps_url"], about=client["about"],
        greeting_th=client["greeting_th"], greeting_en=client["greeting_en"], timezone=client["timezone"],
        particle=client["particle"] or "ค่ะ", hours=hours, menu=menu, faqs=faqs,
        reservations_enabled=bool(client["reservations_enabled"]), llm_enabled=bool(client["llm_enabled"]))


def local_now(client: dict) -> datetime:
    try:
        return datetime.now(ZoneInfo(client["timezone"] or config.settings.default_timezone))
    except Exception:  # fuseau inconnu
        return datetime.now(ZoneInfo("Asia/Bangkok"))


# ---------------------------------------------------------------------- anti-doublon / débit
def already_seen(event_id: str) -> bool:
    """LINE peut renvoyer un événement (redelivery) : on ne répond qu'une fois."""
    if not event_id:
        return False
    with _lock:
        if event_id in _seen_events:
            return True
        _seen_events[event_id] = time.time()
        while len(_seen_events) > 5000:
            _seen_events.popitem(last=False)
    return False


def rate_limited(client_id: int, user_id: str) -> bool:
    limit = config.settings.rate_limit_per_min
    if limit <= 0:
        return False
    now = time.time()
    with _lock:
        q = _hits[(client_id, user_id)]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= limit:
            return True
        q.append(now)
    return False


def reset_runtime_state() -> None:
    with _lock:
        _seen_events.clear()
        _hits.clear()


# ---------------------------------------------------------------------- état de conversation
def _load_state(client_id: int, customer_id: int) -> dict:
    r = db.row("SELECT state_json FROM conv_state WHERE client_id=? AND customer_id=?", (client_id, customer_id))
    try:
        return json.loads(r["state_json"]) if r else {}
    except ValueError:
        return {}


def _save_state(client_id: int, customer_id: int, state: dict, now: datetime) -> None:
    db.execute("INSERT INTO conv_state(client_id,customer_id,state_json,updated_at) VALUES(?,?,?,?) "
               "ON CONFLICT(client_id,customer_id) DO UPDATE SET state_json=excluded.state_json, updated_at=excluded.updated_at",
               (client_id, customer_id, json.dumps(state, ensure_ascii=False), now.isoformat(timespec="seconds")))


def _log_message(client_id: int, customer_id: int, direction: str, text: str, intent: str, lang: str,
                 handled: bool, now: datetime) -> None:
    db.execute("INSERT INTO messages(client_id,customer_id,direction,text,intent,lang,handled,local_date,created_at)"
               " VALUES(?,?,?,?,?,?,?,?,?)",
               (client_id, customer_id, direction, text[:2000], intent, lang, 1 if handled else 0,
                now.date().isoformat(), now.replace(tzinfo=None).isoformat(timespec="seconds")))


# ---------------------------------------------------------------------- actions
def _apply_actions(client: dict, customer: dict, res: EngineResult, now: datetime, notify) -> None:
    for act in res.actions:
        if act.type == "set_consent":
            crm.set_consent(customer["id"], int(act.data.get("value", 0)))
        elif act.type == "create_reservation":
            d = act.data
            rid = db.execute(
                "INSERT INTO reservations(client_id,customer_id,name,phone,party_size,rdate,rtime,status,local_date,created_at)"
                " VALUES(?,?,?,?,?,?,?,'pending',?,?)",
                (client["id"], customer["id"], d.get("name", ""), d.get("phone", ""), int(d["party_size"]),
                 d["rdate"], d["rtime"], now.date().isoformat(), now.replace(tzinfo=None).isoformat(timespec="seconds")))
            notify(f"🔔 New booking #{rid}: {d.get('name','')} · {d['party_size']} pax · {d['rdate']} {d['rtime']}"
                   f" · {d.get('phone','')}")
        elif act.type == "handoff":
            who = customer["display_name"] or customer["line_user_id"][:8]
            notify(f"⚠ Customer {who} needs a human ({act.data.get('reason','')}).")


# ---------------------------------------------------------------------- point d'entrée
def handle_text(client: dict, user_id: str, text: str, channel, now: datetime | None = None) -> str:
    """Traite un message texte et renvoie la réponse (déjà journalisée)."""
    now = now or local_now(client)
    try:
        profile = {}
        customer = db.row("SELECT * FROM customers WHERE client_id=? AND line_user_id=?", (client["id"], user_id))
        if not customer:
            profile = channel.profile(user_id) or {}
        customer, is_new = crm.upsert_customer(client["id"], user_id, now, profile.get("displayName", ""),
                                               profile.get("pictureUrl", ""))
        # lien patron : « /owner <clé> »
        stripped = text.strip()
        if stripped.lower().startswith("/owner"):
            return _link_owner(client, customer, stripped[6:].strip(), now)

        state = _load_state(client["id"], customer["id"])
        business = load_business(client)
        ctx = Context(business, text, now, customer["display_name"], state, is_new, customer["promo_consent"],
                      customer["message_count"])
        res = get_engine().reply(ctx)

        def notify(msg: str) -> None:
            owner = client.get("owner_line_user_id")
            if owner and client.get("notify_owner") and owner != user_id:
                channel.push(owner, msg)

        _apply_actions(client, customer, res, now, notify)
        _log_message(client["id"], customer["id"], "in", text, res.intent, res.lang, res.handled, now)
        _log_message(client["id"], customer["id"], "out", res.text, res.intent, res.lang, res.handled, now)
        crm.bump_messages(customer["id"])
        _save_state(client["id"], customer["id"], res.state, now)
        return res.text
    except Exception:  # ne jamais laisser le client sans réponse
        log.exception("handle_text failed")
        return t("fallback", client.get("default_lang", "th"), Business(name=client.get("name", ""),
                 particle=client.get("particle") or "ค่ะ"))


def _link_owner(client: dict, customer: dict, key: str, now: datetime) -> str:
    b = Business(name=client["name"], particle=client["particle"] or "ค่ะ")
    lang = client["default_lang"]
    if check_key(key, client["admin_key_hash"]):
        db.execute("UPDATE clients SET owner_line_user_id=? WHERE id=?", (customer["line_user_id"], client["id"]))
        return t("owner_linked", lang, b)
    return t("owner_bad_key", lang, b)


def handle_follow(client: dict, user_id: str, channel, now: datetime | None = None) -> str:
    """Nouvel abonné : on l'enregistre et on envoie le message de bienvenue."""
    now = now or local_now(client)
    profile = channel.profile(user_id) or {}
    customer, _ = crm.upsert_customer(client["id"], user_id, now, profile.get("displayName", ""),
                                      profile.get("pictureUrl", ""))
    business = load_business(client)
    lang = client["default_lang"]
    greeting = client["greeting_th"] if lang == "th" else client["greeting_en"]
    text = greeting.strip() or t("welcome_follow", lang, business, name=client["name"])
    _log_message(client["id"], customer["id"], "out", text, "follow", lang, True, now)
    return text


def handle_unfollow(client: dict, user_id: str) -> None:
    crm.mark_blocked(client["id"], user_id)
