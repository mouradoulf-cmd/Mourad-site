"""Service de conversation : SEUL lien entre le moteur IA, la base de données et les canaux.

Flux d'un message : verrou par client → fiche client → état de conversation → moteur → actions (réservation,
annulation, consentement, alerte patron) → enregistrement des messages → texte de réponse.
Aucune exception ne sort : en cas de problème interne le client reçoit un message d'excuse.
"""
from __future__ import annotations

import json
import logging
import re
import threading
import time
from collections import defaultdict, deque
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from .. import config, db
from ..engine import knowledge as K
from ..engine.base import Business, Context, EngineResult, Faq, MenuItem
from ..engine.llm import build_chain
from ..engine.replies import t
from ..engine.rules_engine import RulesEngine
from ..security import check_key
from . import crm

log = logging.getLogger("line_agent.conversation")
msg_log = logging.getLogger("line_agent.message")

_engine: RulesEngine | None = None
_hits: dict[tuple[int, str], deque] = defaultdict(deque)
_user_locks: dict[tuple[int, str], threading.Lock] = {}
_pair_fails: dict[int, int] = defaultdict(int)
_lock = threading.Lock()
PAIR_RE = re.compile(r"^/owner\s+(\d{6})\s*$", re.I)


def get_engine() -> RulesEngine:
    global _engine
    if _engine is None:
        s = config.settings
        _engine = RulesEngine(build_chain(
            dict(provider=s.llm_provider, model=s.llm_model, base_url=s.llm_base_url, api_key=s.llm_api_key, timeout=s.llm_timeout),
            dict(provider=s.llm2_provider, model=s.llm2_model, base_url=s.llm2_base_url, api_key=s.llm2_api_key, timeout=s.llm_timeout)))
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
                     r["description_en"], bool(r["available"]), bool(r["featured"]))
            for r in db.rows("SELECT * FROM menu_items WHERE client_id=? ORDER BY sort, id", (client["id"],))]
    faqs = [Faq(r["question"], r["answer"], [k.strip() for k in r["keywords"].split(",") if k.strip()])
            for r in db.rows("SELECT * FROM faqs WHERE client_id=? ORDER BY id", (client["id"],))]
    try:
        closures = {str(d) for d in json.loads(client.get("closures_json") or "[]")}
    except (TypeError, ValueError):
        closures = set()
    return Business(
        name=client["name"], business_type=client["business_type"], default_lang=client["default_lang"],
        address=client["address"], phone=client["phone"], maps_url=client["maps_url"], about=client["about"],
        greeting_th=client["greeting_th"], greeting_en=client["greeting_en"], timezone=client["timezone"],
        particle=client["particle"] or "ค่ะ", hours=hours, menu=menu, faqs=faqs,
        reservations_enabled=bool(client["reservations_enabled"]), llm_enabled=bool(client["llm_enabled"]),
        closures=closures, notice=client.get("notice", ""), capacity=int(client.get("capacity") or 0),
        auto_confirm=bool(client.get("auto_confirm", 1)), owner_linked=bool(client.get("owner_line_user_id")))


def local_now(client: dict) -> datetime:
    try:
        return datetime.now(ZoneInfo(client["timezone"] or config.settings.default_timezone))
    except Exception:  # fuseau inconnu
        return datetime.now(ZoneInfo("Asia/Bangkok"))


# ---------------------------------------------------------------------- limite de débit / verrous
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
        if len(_hits) > 5000:                       # nettoyage : on oublie les clients inactifs
            for key in [k for k, v in _hits.items() if not v or now - v[-1] > 60]:
                _hits.pop(key, None)
    return False


def _user_lock(client_id: int, user_id: str) -> threading.Lock:
    with _lock:
        if len(_user_locks) > 5000:
            for key in [k for k, v in _user_locks.items() if not v.locked()]:
                _user_locks.pop(key, None)
        return _user_locks.setdefault((client_id, user_id), threading.Lock())


def reset_runtime_state() -> None:
    with _lock:
        _hits.clear()
        _pair_fails.clear()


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
                 handled: bool, now: datetime, after_hours: bool = False, ms: int = 0) -> None:
    db.execute("INSERT INTO messages(client_id,customer_id,direction,text,intent,lang,handled,after_hours,ms,local_date,created_at)"
               " VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               (client_id, customer_id, direction, text[:2000], intent, lang, 1 if handled else 0, 1 if after_hours else 0,
                ms, now.date().isoformat(), now.replace(tzinfo=None).isoformat(timespec="seconds")))


def _upcoming(client_id: int, today: date, customer_id: int | None = None) -> list[dict]:
    sql = ("SELECT id, customer_id, rdate, rtime, party_size, status FROM reservations "
           "WHERE client_id=? AND rdate>=? AND status<>'cancelled'")
    params: list = [client_id, today.isoformat()]
    if customer_id is not None:
        sql += " AND customer_id=?"
        params.append(customer_id)
    return db.rows(sql + " ORDER BY rdate, rtime LIMIT 300", params)


# ---------------------------------------------------------------------- actions
def _apply_actions(client: dict, customer: dict, res: EngineResult, now: datetime, notify) -> None:
    for act in res.actions:
        if act.type == "set_consent":
            crm.set_consent(customer["id"], int(act.data.get("value", 0)))
        elif act.type == "create_reservation":
            d = act.data
            status = d.get("status", "pending") if d.get("status") in ("pending", "confirmed") else "pending"
            rid = db.execute(
                "INSERT INTO reservations(client_id,customer_id,name,phone,party_size,rdate,rtime,status,local_date,created_at)"
                " VALUES(?,?,?,?,?,?,?,?,?,?)",
                (client["id"], customer["id"], str(d.get("name", ""))[:80], str(d.get("phone", ""))[:20], int(d["party_size"]),
                 d["rdate"], d["rtime"], status, now.date().isoformat(), now.replace(tzinfo=None).isoformat(timespec="seconds")))
            notify(f"🔔 New booking #{rid}: {d.get('name','')} · {d['party_size']} pax · {d['rdate']} {d['rtime']}"
                   f" · {d.get('phone','')} ({status})")
        elif act.type == "cancel_reservation":
            rid = int(act.data["id"])
            # on n'annule que SES propres réservations
            changed = db.execute_rowcount("UPDATE reservations SET status='cancelled' WHERE id=? AND client_id=? AND customer_id=?",
                                          (rid, client["id"], customer["id"]))
            if changed:
                notify(f"❌ Booking #{rid} cancelled by the customer ({act.data.get('desc','')}).")
        elif act.type == "handoff":
            who = customer["display_name"] or customer["line_user_id"][:8]
            notify(f"⚠ Customer {who} needs a human ({act.data.get('reason','')}).")


# ---------------------------------------------------------------------- point d'entrée
def handle_text(client: dict, user_id: str, text: str, channel, now: datetime | None = None) -> str:
    """Traite un message texte et renvoie la réponse (déjà journalisée). Les messages d'un même client sont sériels."""
    now = now or local_now(client)
    started = time.perf_counter()
    try:
        with _user_lock(client["id"], user_id):
            customer = db.row("SELECT * FROM customers WHERE client_id=? AND line_user_id=?", (client["id"], user_id))
            profile = {} if customer else (channel.profile(user_id) or {})
            customer, is_new = crm.upsert_customer(client["id"], user_id, now, profile.get("displayName", ""),
                                                   profile.get("pictureUrl", ""))
            stripped = text.strip()
            if stripped.lower().startswith("/owner"):                      # appairage du propriétaire
                return _link_owner(client, customer, stripped)

            state = _load_state(client["id"], customer["id"])
            business = load_business(client)
            ctx = Context(business, text, now, customer["display_name"], state, is_new, customer["promo_consent"],
                          customer["message_count"], _upcoming(client["id"], now.date(), customer["id"]),
                          _upcoming(client["id"], now.date()))
            res = get_engine().reply(ctx)

            def notify(msg: str) -> None:
                owner = client.get("owner_line_user_id")
                if owner and client.get("notify_owner") and owner != user_id:
                    if not channel.push(owner, msg):
                        log.warning("owner notification failed", extra={"client": client["slug"]})

            _apply_actions(client, customer, res, now, notify)
            closed = K.has_hours(business) and not K.is_open(business, now)
            ms = int((time.perf_counter() - started) * 1000)
            _log_message(client["id"], customer["id"], "in", text, res.intent, res.lang, res.handled, now, closed, ms)
            _log_message(client["id"], customer["id"], "out", res.text, res.intent, res.lang, res.handled, now, closed)
            crm.bump_messages(customer["id"], res.lang)
            _save_state(client["id"], customer["id"], res.state, now)
            msg_log.info("message", extra={"client": client["slug"], "intent": res.intent, "lang": res.lang,
                                           "handled": res.handled, "after_hours": closed, "ms": ms})
            return res.text
    except Exception:  # ne jamais laisser le client sans réponse
        log.exception("handle_text failed", extra={"client": client.get("slug")})
        lang = client.get("default_lang", "th")
        return t("fallback", lang, Business(name=client.get("name", ""), particle=client.get("particle") or "ค่ะ"), seed=text)


def _link_owner(client: dict, customer: dict, message: str) -> str:
    """« /owner 123456 » : code à 6 chiffres affiché dans l'admin (15 min, usage unique, 5 essais max)."""
    b = Business(name=client["name"], particle=client["particle"] or "ค่ะ")
    lang = client["default_lang"]
    fresh = db.row("SELECT pair_code, pair_expires FROM clients WHERE id=?", (client["id"],))
    m = PAIR_RE.match(message)
    ok = False
    if m and fresh and fresh["pair_code"] and fresh["pair_expires"]:
        try:
            alive = datetime.fromisoformat(fresh["pair_expires"]) > datetime.now(timezone.utc).replace(tzinfo=None)
        except ValueError:
            alive = False
        ok = alive and check_key(m.group(1), fresh["pair_code"])
    if ok:
        db.execute("UPDATE clients SET owner_line_user_id=?, pair_code='', pair_expires='' WHERE id=?",
                   (customer["line_user_id"], client["id"]))
        _pair_fails.pop(client["id"], None)
        return t("owner_linked", lang, b)
    with _lock:
        _pair_fails[client["id"]] += 1
        too_many = _pair_fails[client["id"]] >= 5
    if too_many:                                                            # le code est brûlé après 5 erreurs
        db.execute("UPDATE clients SET pair_code='', pair_expires='' WHERE id=?", (client["id"],))
        _pair_fails.pop(client["id"], None)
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
