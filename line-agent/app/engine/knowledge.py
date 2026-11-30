"""Connaissances du commerce : horaires, menu, FAQ.

Fonctions pures qui travaillent sur un `Business` : "est-ce ouvert maintenant ?", "quel plat
correspond à ce texte ?", "quelle FAQ répond à ça ?". Aucune entrée/sortie.
"""
from __future__ import annotations

import difflib
import re
from datetime import date, datetime, time, timedelta

from .base import Business, Faq, MenuItem
from .nlp import THAI_RE, has, normalize

DAY_TH = ["จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส.", "อา."]
DAY_TH_FULL = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
DAY_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTH_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ----------------------------------------------------------------------------- horaires
def _hm(value: str) -> time:
    h, m = value.split(":")
    return time(int(h), int(m))


def open_window(b: Business, d: date) -> tuple[datetime, datetime] | None:
    """Fenêtre d'ouverture (début, fin) pour le jour d (fin = lendemain si on ferme après minuit)."""
    if d.isoformat() in b.closures:          # fermeture exceptionnelle (Songkran, vacances…)
        return None
    spec = b.hours.get(d.weekday())
    if not spec:
        return None
    try:
        start = datetime.combine(d, _hm(spec[0]))
        end = datetime.combine(d, _hm(spec[1]))
    except (ValueError, TypeError):
        return None
    if end <= start:
        end += timedelta(days=1)
    return start, end


def is_open(b: Business, now: datetime) -> bool:
    """Ouvert maintenant ? (gère la fermeture après minuit)."""
    if not b.hours:
        return True
    naive = now.replace(tzinfo=None)
    for d in (naive.date() - timedelta(days=1), naive.date()):
        w = open_window(b, d)
        if w and w[0] <= naive < w[1]:
            return True
    return False


def has_hours(b: Business) -> bool:
    return any(v for v in b.hours.values())


def closing_time_today(b: Business, now: datetime) -> str | None:
    naive = now.replace(tzinfo=None)
    for d in (naive.date() - timedelta(days=1), naive.date()):
        w = open_window(b, d)
        if w and w[0] <= naive < w[1]:
            return w[1].strftime("%H:%M")
    return None


def next_opening(b: Business, now: datetime) -> datetime | None:
    """Prochaine ouverture dans les 8 jours à venir."""
    naive = now.replace(tzinfo=None)
    for i in range(0, 8):
        w = open_window(b, naive.date() + timedelta(days=i))
        if w and w[0] > naive:
            return w[0]
    return None


def time_in_hours(b: Business, d: date, hhmm: str) -> bool:
    """Vrai si une réservation à cette heure tombe dans l'ouverture (jusqu'à 30 min avant la fermeture)."""
    if not has_hours(b):
        return True
    w = open_window(b, d)
    if not w:
        return False
    try:
        t = datetime.combine(d, _hm(hhmm))
    except ValueError:
        return False
    if t < w[0]:
        t += timedelta(days=1) if (w[1].date() > d and t.hour < 6) else timedelta(0)
    return w[0] <= t <= w[1] - timedelta(minutes=30)


def hours_lines(b: Business, lang: str) -> str:
    """Horaires regroupés : 'จ.–ศ. 10:00–22:00 / ส.–อา. ปิด'."""
    names = DAY_TH if lang == "th" else DAY_EN
    closed = "ปิด" if lang == "th" else "Closed"
    suffix = " น." if lang == "th" else ""
    groups: list[list] = []
    for i in range(7):
        spec = b.hours.get(i)
        label = f"{spec[0]}–{spec[1]}{suffix}" if spec else closed
        if groups and groups[-1][2] == label:
            groups[-1][1] = i
        else:
            groups.append([i, i, label])
    out = []
    for a, z, label in groups:
        day = names[a] if a == z else f"{names[a]}–{names[z]}"
        out.append(f"{day} {label}")
    return "\n".join(out)


def fmt_date(d: date, lang: str) -> str:
    if lang == "th":
        return f"วัน{DAY_TH_FULL[d.weekday()]} {d.day}/{d.month}"
    return f"{DAY_EN[d.weekday()]} {d.day} {MONTH_EN[d.month - 1]}"


def fmt_when(dt: datetime, now: datetime, lang: str) -> str:
    """'วันนี้ 18:00' / 'พรุ่งนี้ 10:00' / 'วันศุกร์ 5/12 10:00'."""
    naive_now = now.replace(tzinfo=None)
    delta = (dt.date() - naive_now.date()).days
    hhmm = dt.strftime("%H:%M")
    if delta == 0:
        return (f"วันนี้ {hhmm} น." if lang == "th" else f"today at {hhmm}")
    if delta == 1:
        return (f"พรุ่งนี้ {hhmm} น." if lang == "th" else f"tomorrow at {hhmm}")
    return f"{fmt_date(dt.date(), lang)} {hhmm}" + (" น." if lang == "th" else "")


# ----------------------------------------------------------------------------- menu
def categories(b: Business) -> list[str]:
    seen: list[str] = []
    for it in b.menu:
        if it.category and it.category not in seen:
            seen.append(it.category)
    return seen


def item_name(it: MenuItem, lang: str) -> str:
    if lang == "th":
        return it.name_th or it.name_en
    return it.name_en or it.name_th


def item_desc(it: MenuItem, lang: str) -> str:
    if lang == "th":
        return it.description_th or it.description_en
    return it.description_en or it.description_th


def price_text(price: float | None) -> str:
    if price is None:
        return ""
    return f"{int(price)}฿" if float(price).is_integer() else f"{price:.2f}฿"


_STOP = {"with", "and", "the", "for", "from", "fresh"}


def _lcs(a: str, b: str) -> int:
    """Longueur de la plus longue sous-chaîne commune (le thaï n'a pas d'espaces : « ผัดไทย » ⊂ « ผัดไทยกุ้งสด »)."""
    if not a or not b:
        return 0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b)).size


def find_items(b: Business, text_n: str, limit: int = 5) -> list[MenuItem]:
    """Plats cités dans le message : nom entier, nom thaï partiel (≥ 4 caractères et ≥ 50 % du nom),
    mots du nom anglais (≥ 2 mots communs, tolérance de faute)."""
    tokens = [t for t in re.split(r"[^a-z0-9ก-๙]+", text_n) if len(t) >= 3]
    scored: list[tuple[float, MenuItem]] = []
    for it in b.menu:
        score = 0.0
        for nm in (it.name_th, it.name_en):
            nm_n = normalize(nm)
            if len(nm_n) < 3:
                continue
            if nm_n in text_n:
                score = max(score, 3 + len(nm_n) / 100)
                continue
            core = re.sub(r"\(.*?\)", " ", nm_n).strip()      # « Som Tam Thai (papaya salad) » → « som tam thai »
            if THAI_RE.search(core):
                size = _lcs(core, text_n)
                if size >= 4 and size / len(core) >= 0.5:
                    score = max(score, 2 + size / len(core))
                continue
            name_tokens = [t for t in re.split(r"[^a-z0-9ก-๙]+", core) if len(t) >= 3 and t not in _STOP]
            if not name_tokens:
                continue
            hit = sum(any(difflib.SequenceMatcher(None, nt, tk).ratio() >= 0.84 for tk in tokens) for nt in name_tokens)
            if hit == len(name_tokens) or (hit >= 2 and hit / len(name_tokens) >= 0.5):
                score = max(score, 2 + 0.1 * hit)
        if score > 0:
            scored.append((score, it))
    scored.sort(key=lambda x: -x[0])
    if scored:                                   # ne garde que les meilleurs (évite « pad thai » + un plat voisin)
        top = scored[0][0]
        scored = [x for x in scored if x[0] >= top - 0.25]
    return [it for _, it in scored[:limit]]


def find_category(b: Business, text_n: str) -> str | None:
    for cat in categories(b):
        if normalize(cat) and normalize(cat) in text_n:
            return cat
    return None


def menu_text(b: Business, lang: str, category: str | None = None, sold_out_label: str = "") -> str:
    """Menu groupé par catégorie ; chaque ligne '• Nom — 120฿'."""
    cats = [category] if category else categories(b) or [""]
    lines: list[str] = []
    for cat in cats:
        items = [it for it in b.menu if (it.category == cat or not cat)]
        if not items:
            continue
        if cat:
            lines.append(f"【{cat}】")
        for it in items:
            tail = price_text(it.price)
            mark = f" ({sold_out_label})" if (not it.available and sold_out_label) else ""
            lines.append(f"• {item_name(it, lang)}" + (f" — {tail}" if tail else "") + mark)
        lines.append("")
    return "\n".join(lines).strip()


# ----------------------------------------------------------------------------- FAQ
def match_faq(b: Business, text_n: str) -> tuple[Faq | None, int]:
    """FAQ la plus proche : mots-clés (2 pts), question contenue (5 pts), mots communs (1 pt)."""
    best: tuple[Faq | None, int] = (None, 0)
    text_tokens = set(t for t in re.split(r"[^a-z0-9ก-๙]+", text_n) if len(t) >= 4)
    for f in b.faqs:
        score = 0
        for kw in f.keywords:
            kw_n = normalize(kw)
            if kw_n and has(text_n, kw_n):
                score += 2
        q_n = normalize(f.question)
        if q_n and q_n in text_n:
            score += 5
        elif q_n and len(text_n) >= 5 and text_n in q_n:
            score += 4
        q_tokens = set(t for t in re.split(r"[^a-z0-9ก-๙]+", q_n) if len(t) >= 4)
        score += min(3, len(q_tokens & text_tokens))
        if score > best[1]:
            best = (f, score)
    return best


# ----------------------------------------------------------------------------- contexte pour un modèle
def facts_for_llm(b: Business, now: datetime) -> str:
    """Résumé compact des faits du commerce, donné à un modèle de langage (jamais d'invention)."""
    parts = [f"Business: {b.name} ({b.business_type})"]
    if b.about:
        parts.append(f"About: {b.about}")
    if b.address:
        parts.append(f"Address: {b.address}")
    if b.phone:
        parts.append(f"Phone: {b.phone}")
    if b.notice:
        parts.append(f"Announcement: {b.notice}")
    if b.closures:
        parts.append("Closed on: " + ", ".join(sorted(b.closures)))
    if has_hours(b):
        parts.append("Opening hours:\n" + hours_lines(b, "en"))
        parts.append("Open right now: " + ("yes" if is_open(b, now) else "no"))
    if b.menu:
        parts.append("Menu:\n" + "\n".join(
            f"- {it.category}: {it.name_en or it.name_th} / {it.name_th or it.name_en}"
            f" = {price_text(it.price) or 'price on request'}" + ("" if it.available else " (sold out)")
            for it in b.menu[:80]))
    if b.faqs:
        parts.append("FAQ:\n" + "\n".join(f"Q: {f.question}\nA: {f.answer}" for f in b.faqs[:30]))
    return "\n".join(parts)


# ----------------------------------------------------------------------------- recommandations
def featured_items(b: Business) -> list[MenuItem]:
    return [it for it in b.menu if it.featured and it.available]


def cheapest_items(b: Business, n: int = 4) -> list[MenuItem]:
    priced = [it for it in b.menu if it.available and it.price is not None]
    return sorted(priced, key=lambda it: it.price)[:n]


def items_text(items: list[MenuItem], lang: str) -> str:
    return "\n".join(f"• {item_name(it, lang)}" + (f" — {price_text(it.price)}" if it.price is not None else "")
                     for it in items)
