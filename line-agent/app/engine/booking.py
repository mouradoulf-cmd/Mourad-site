"""Réservation : machine à états qui remplit date, heure, nombre de personnes, nom.

L'état vit dans `state["flow"]` (sérialisé en base par le service) :
    {"step": "collect" | "confirm", "slots": {...}, "expect": "date" | "time" | "party" | "name" | None}
Le moteur ne crée jamais la réservation lui-même : il émet une Action("create_reservation").
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Any

from . import knowledge as K
from . import nlp
from .base import Action, Context
from .replies import t

CANCEL_TERMS = ("ยกเลิก", "ไม่จองแล้ว", "ไม่เอา", "cancel", "nevermind", "never mind", "forget it")
MAX_PARTY = 30


def new_flow() -> dict[str, Any]:
    return {"step": "collect", "slots": {}, "expect": None}


def _pick_hour(ctx: Context, dstr: str | None, h: int) -> str | None:
    """Heure nue ('7') → 07:00 ou 19:00 selon les horaires d'ouverture (préfère le soir)."""
    candidates = [h + 12, h] if 1 <= h <= 11 else [h]
    d = date.fromisoformat(dstr) if dstr else ctx.now.date()
    for c in candidates:
        if 0 <= c <= 23 and K.time_in_hours(ctx.business, d, f"{c:02d}:00"):
            return f"{c:02d}:00"
    return f"{candidates[0]:02d}:00" if 0 <= candidates[0] <= 23 else None


def extract_slots(ctx: Context, n: str, expect: str | None, known: dict[str, Any]) -> dict[str, Any]:
    """Slots trouvés dans le message (date, time, party, name, phone)."""
    out: dict[str, Any] = {}
    today = ctx.now.date()
    d = nlp.parse_date(n, today)
    if d:
        out["date"] = d.isoformat()
    t_ = nlp.parse_time(n)
    if t_:
        out["time"] = t_
    p = nlp.parse_party_size(n, allow_bare=(expect == "party"))
    if p:
        out["party"] = p
    ph = nlp.parse_phone(n)
    if ph:
        out["phone"] = ph
    nm = nlp.parse_name(n, ctx.text)
    if nm:
        out["name"] = nm
    if "time" not in out:                                     # « tonight at 6 », « เวลา 7 » : heure nue après at/เวลา/ตอน
        m = re.search(r"(?:\bat|@|เวลา|ตอน)\s*(\d{1,2})(?![\d:/.]|\s*(?:people|pax|คน|ท่าน))", n)
        if m:
            tt = _pick_hour(ctx, out.get("date") or known.get("date"), int(m.group(1)))
            if tt:
                out["time"] = tt
    if expect == "time" and "time" not in out:
        m = re.fullmatch(r"\s*(\d{1,2})\s*(?:น\.?|o'clock)?\s*", n)
        if m:
            tt = _pick_hour(ctx, out.get("date") or known.get("date"), int(m.group(1)))
            if tt:
                out["time"] = tt
        else:
            m = re.fullmatch(r"\s*([01]\d|2[0-3])([0-5]\d)\s*", n)
            if m:
                out["time"] = f"{m.group(1)}:{m.group(2)}"
    if expect == "name" and "name" not in out and not out:
        txt = ctx.text.strip()
        if 2 <= len(txt) <= 40 and not re.search(r"\d", txt) and not nlp.intents_in(n):
            out["name"] = txt
    return out


def _fmt(slots: dict[str, Any], lang: str) -> tuple[str, str]:
    d = date.fromisoformat(slots["date"])
    return K.fmt_date(d, lang), slots["time"]


def prompt_for(ctx: Context, flow: dict[str, Any], lang: str) -> str:
    """Prochaine question à poser selon le slot manquant (met à jour flow['expect'])."""
    s = flow["slots"]
    b = ctx.business
    if "date" not in s:
        flow["expect"] = "date"
        return t("book_ask_date", lang, b)
    d_txt = K.fmt_date(date.fromisoformat(s["date"]), lang)
    if "time" not in s:
        flow["expect"] = "time"
        return t("book_ask_time", lang, b, date=d_txt)
    if "party" not in s:
        flow["expect"] = "party"
        return t("book_ask_party", lang, b, date=d_txt, time=s["time"])
    if "name" not in s and not ctx.customer_name:
        flow["expect"] = "name"
        return t("book_ask_name", lang, b)
    flow["expect"] = None
    return ""


def _minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def seats_booked(ctx: Context, d: date, hhmm: str) -> int:
    """Couverts déjà réservés autour de ce créneau (fenêtre de 90 min, réservations non annulées)."""
    total, target = 0, _minutes(hhmm)
    for r in ctx.bookings:
        if r.get("rdate") == d.isoformat() and r.get("status") != "cancelled":
            if abs(_minutes(r["rtime"]) - target) < 90:
                total += int(r.get("party_size", 0))
    return total


def _fits(ctx: Context, d: date, hhmm: str, party: int) -> bool:
    cap = ctx.business.capacity
    return cap <= 0 or seats_booked(ctx, d, hhmm) + party <= cap


def _alternatives(ctx: Context, d: date, party: int, around: str, limit: int = 3) -> list[str]:
    """Créneaux (pas de 30 min, dans les horaires, pas dans le passé) où le groupe tient, les plus proches d'abord."""
    center = _minutes(around)
    cands = []
    for step in range(0, 24 * 2):
        hhmm = f"{step // 2:02d}:{(step % 2) * 30:02d}"
        if hhmm == around or not K.time_in_hours(ctx.business, d, hhmm):
            continue
        if d == ctx.now.date() and _minutes(hhmm) <= ctx.now.hour * 60 + ctx.now.minute:
            continue
        if _fits(ctx, d, hhmm, party):
            cands.append((abs(_minutes(hhmm) - center), hhmm))
    return sorted(h for _, h in sorted(cands)[:limit])


def _validate(ctx: Context, flow: dict[str, Any], lang: str) -> str | None:
    """Vérifie date/heure (passé, jour fermé, hors horaires). Retire le slot fautif et renvoie le message."""
    s, b, now = flow["slots"], ctx.business, ctx.now
    today = now.date()
    if "date" in s:
        d = date.fromisoformat(s["date"])
        if d < today:
            s.pop("date", None)
            s.pop("time", None)
            return t("book_past_date", lang, b)
        if K.has_hours(b) and not K.open_window(b, d):
            s.pop("date", None)
            s.pop("time", None)
            return t("book_closed_day", lang, b, date=K.fmt_date(d, lang), lines=K.hours_lines(b, lang))
    if "time" in s and "date" in s:
        d = date.fromisoformat(s["date"])
        hh, mm = map(int, s["time"].split(":"))
        if d == today and (hh, mm) <= (now.hour, now.minute):
            s.pop("time", None)
            return t("book_past_time", lang, b)
        if not K.time_in_hours(b, d, s["time"]):
            w = K.open_window(b, d)
            o = w[0].strftime("%H:%M") if w else "-"
            c = w[1].strftime("%H:%M") if w else "-"
            bad = s.pop("time", None)
            return t("book_outside_hours", lang, b, time=bad, date=K.fmt_date(d, lang), open=o, close=c)
    if {"date", "time", "party"} <= s.keys():
        d = date.fromisoformat(s["date"])
        if not _fits(ctx, d, s["time"], int(s["party"])):
            alts = _alternatives(ctx, d, int(s["party"]), s["time"])
            bad = s.pop("time")
            tail = (t("book_alt", lang, b, times=", ".join(alts)) if alts else t("book_alt_none", lang, b))
            return t("book_full", lang, b, date=K.fmt_date(d, lang), time=bad, alt=tail)
    return None


def booking_step(ctx: Context, n: str, lang: str, state: dict[str, Any], start: bool = False
                 ) -> tuple[str, dict[str, Any], list[Action], str]:
    """Fait avancer la réservation d'un cran. Renvoie (texte, nouvel état, actions, intention)."""
    b = ctx.business
    state = dict(state)
    flow = state.get("flow") or new_flow()
    flow.setdefault("slots", {})
    slots = flow["slots"]

    # annulation explicite à tout moment (pas au tout premier message de la demande)
    if not start:
        short_no = flow.get("step") == "confirm" and nlp.is_no(n) and len(n) <= 20
        if nlp.has(n, *CANCEL_TERMS) or short_no:
            state.pop("flow", None)
            return t("book_cancelled", lang, b), state, [], "booking_cancelled"

    # confirmation
    if flow.get("step") == "confirm" and not start:
        if nlp.is_yes(n) and not extract_slots(ctx, n, None, slots):
            name = slots.get("name") or ctx.customer_name or "LINE customer"
            d_txt, tm = _fmt(slots, lang)
            action = Action("create_reservation", {
                "name": name, "phone": slots.get("phone", ""), "party_size": int(slots["party"]),
                "rdate": slots["date"], "rtime": slots["time"],
                "status": "confirmed" if b.auto_confirm else "pending",
            })
            state.pop("flow", None)
            key = "book_done_auto" if b.auto_confirm else "book_done_pending"
            return (t(key, lang, b, date=d_txt, time=tm, party=slots["party"], name=name),
                    state, [action], "booking_done")

    found = extract_slots(ctx, n, flow.get("expect"), slots)
    changed = bool(found)
    slots.update(found)
    if slots.get("party", 0) > MAX_PARTY:
        state.pop("flow", None)
        return t("book_too_big", lang, b), state, [Action("handoff", {"reason": "large group"})], "booking_big"
    problem = _validate(ctx, flow, lang)
    if problem:
        flow["step"] = "collect"
        state["flow"] = flow
        return problem, state, [], "booking"

    ask = prompt_for(ctx, flow, lang)
    if ask:
        flow["step"] = "collect"
        state["flow"] = flow
        return ask, state, [], "booking"

    # tout est rempli → confirmation
    name = slots.get("name") or ctx.customer_name or "LINE customer"
    d_txt, tm = _fmt(slots, lang)
    if flow.get("step") == "confirm" and not changed:
        state["flow"] = flow
        return t("book_again_confirm", lang, b), state, [], "booking"
    flow["step"] = "confirm"
    state["flow"] = flow
    return (t("book_confirm", lang, b, date=d_txt, time=tm, party=slots["party"], name=name),
            state, [], "booking")


def is_active(state: dict[str, Any], now: datetime, max_age_hours: int = 6) -> bool:
    """Un flux de réservation est en cours (et pas trop ancien)."""
    flow = state.get("flow")
    if not flow:
        return False
    ts = state.get("flow_ts")
    if ts:
        try:
            if now.replace(tzinfo=None) - datetime.fromisoformat(ts) > timedelta(hours=max_age_hours):
                return False
        except ValueError:
            pass
    return True
