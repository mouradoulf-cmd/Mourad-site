"""Compréhension du texte : langue, dates, heures, nombre de personnes, intentions.

Tout est fait par règles (expressions régulières), sans modèle : rapide, gratuit, prévisible.
Les mots thaïs sont cherchés par sous-chaîne (le thaï n'a pas d'espaces), les mots anglais
avec des frontières de mot.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date, timedelta

THAI_RE = re.compile(r"[฀-๿]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_THAI_DIGITS = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")
_ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍﻿"), None)

# Nombres écrits en lettres thaï (suivis de โมง/ทุ่ม/คน)
THAI_NUM_WORDS = {
    "หนึ่ง": 1, "เอ็ด": 1, "สอง": 2, "สาม": 3, "สี่": 4, "ห้า": 5, "หก": 6, "เจ็ด": 7,
    "แปด": 8, "เก้า": 9, "สิบเอ็ด": 11, "สิบสอง": 12, "สิบ": 10, "ยี่สิบ": 20,
}
_NUM = r"(?:\d{1,2}|สิบเอ็ด|สิบสอง|ยี่สิบ|สิบ|หนึ่ง|เอ็ด|สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า)"


def _num(token: str) -> int | None:
    token = token.strip()
    if token.isdigit():
        return int(token)
    return THAI_NUM_WORDS.get(token)


def normalize(text: str) -> str:
    """Minuscules, chiffres thaïs → arabes, espaces simplifiés, sans caractères invisibles."""
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("\u0e4d\u0e32", "\u0e33")     # NFKC éclate « ำ » en « ํา » : on le recompose (นำ, ทำ, สำ, ยำ…)
    text = text.translate(_THAI_DIGITS).translate(_ZERO_WIDTH).lower()
    return re.sub(r"\s+", " ", text).strip()


def detect_lang(text: str, default: str = "th") -> str:
    """'th' si le message contient surtout du thaï, 'en' si surtout du latin, sinon la langue par défaut."""
    thai = len(THAI_RE.findall(text))
    latin = len(_LATIN_RE.findall(text))
    if thai == 0 and latin == 0:
        return default
    return "th" if thai >= latin else "en"


def has(text: str, *terms: str) -> bool:
    """Vrai si le texte contient l'un des termes (sous-chaîne pour le thaï, mot entier pour le latin)."""
    for term in terms:
        if THAI_RE.search(term):
            if term in text:
                return True
        else:
            suffix = r"[a-z]{0,4}" if len(term) >= 4 and " " not in term else ""
            if re.search(r"(?<![a-z0-9])" + re.escape(term) + suffix + r"(?![a-z0-9])", text):
                return True
    return False


# ----------------------------------------------------------------------------- intentions
INTENT_TERMS: dict[str, tuple[str, ...]] = {
    "greeting": ("สวัสดี", "หวัดดี", "ดีครับ", "ดีค่ะ", "ดีจ้า", "hello", "hi", "hey", "good morning",
                 "good evening", "good afternoon", "hola"),
    "thanks": ("ขอบคุณ", "ขอบใจ", "thank", "thanks", "thx", "ty"),
    "hours": ("เปิดกี่โมง", "ปิดกี่โมง", "เวลาเปิด", "เวลาทำการ", "กี่โมง", "เปิดไหม", "เปิดรึเปล่า",
              "เปิดหรือเปล่า", "ปิดไหม", "วันนี้เปิด", "เปิดทุกวัน", "hours", "opening", "open", "close",
              "closing", "closed", "what time", "until when", "till when"),
    "address": ("ที่อยู่", "อยู่ที่ไหน", "อยู่ตรงไหน", "แผนที่", "เดินทาง", "ไปยังไง", "พิกัด", "ร้านอยู่",
                "location", "address", "where are you", "where is", "map", "direction", "directions",
                "how to get", "find you"),
    "phone": ("เบอร์", "โทร", "ติดต่อ", "phone", "telephone", "call you", "contact"),
    "menu": ("เมนู", "รายการอาหาร", "มีอะไรบ้าง", "ขายอะไร", "เครื่องดื่ม", "menu", "what do you have",
             "what do you serve", "drinks", "dishes", "specials"),
    "recommend": ("แนะนำ", "ขายดี", "ยอดนิยม", "recommend", "best seller", "bestseller", "popular", "signature",
                  "what's good", "whats good", "must try", "must-try", "favourite", "favorite"),
    "cheapest": ("ถูกที่สุด", "ถูกสุด", "ราคาถูก", "ประหยัด", "cheapest", "least expensive", "budget", "inexpensive"),
    "cancel": ("ยกเลิกการจอง", "ยกเลิกจอง", "เลิกจอง", "ไม่จองแล้ว", "cancel my booking", "cancel my reservation",
               "cancel booking", "cancel reservation", "cancel the booking", "cancel the reservation",
               "cancel our booking", "cancel our reservation", "cancel table"),
    "change_booking": ("เปลี่ยนการจอง", "แก้ไขการจอง", "เลื่อนการจอง", "เปลี่ยนวันจอง", "เปลี่ยนเวลาจอง",
                       "change my booking", "change my reservation", "change booking", "reschedule",
                       "modify my booking", "modify my reservation", "move my booking"),
    "price": ("ราคา", "เท่าไหร่", "เท่าไร", "กี่บาท", "price", "prices", "how much", "cost", "ราคาเท่า"),
    "reservation": ("จองโต๊ะ", "จอง", "สำรองที่นั่ง", "สำรองโต๊ะ", "ว่างไหม", "โต๊ะว่าง", "book", "booking",
                    "reserve", "reservation", "table for", "a table", "available tonight"),
    "promo": ("โปรโมชั่น", "โปรโมชัน", "โปร", "ส่วนลด", "คูปอง", "promotion", "promotions", "promo", "discount",
              "coupon", "deal", "deals"),
    "human": ("พนักงาน", "เจ้าของร้าน", "เจ้าของ", "คุยกับคน", "ขอคุยกับ", "ผู้จัดการ", "ร้องเรียน", "staff",
              "human", "manager", "talk to someone", "talk to a person", "talk to a human", "talk to a real", "real person",
              "live agent", "เจ้าหน้าที่", "คนจริง", "speak to a person", "a person", "speak to", "speak with", "owner", "complaint", "complain"),
}
ACK_WORDS = {"ok", "okay", "k", "kk", "okey", "oki", "alright", "fine", "great", "cool", "nice", "good", "perfect",
             "got it", "noted", "sure", "yes", "yep", "no problem", "np", "ได้", "ได้ค่ะ", "ได้ครับ", "ได้เลย", "ได้เลยค่ะ",
             "ได้เลยครับ", "โอเค", "โอเคค่ะ", "โอเคครับ", "รับทราบ", "เข้าใจแล้ว", "เข้าใจค่ะ", "เข้าใจครับ", "ค่ะ",
             "ครับ", "คะ", "จ้า", "จ้ะ", "จ้ะ", "เยี่ยม", "ดี", "ดีค่ะ", "ดีครับ", "สุดยอด", "เจ๋ง", "ok ok", "okok",
             "ครับผม", "ค่า", "คับ", "ค้าบ", "ค่ะๆ", "ครับๆ"}
STOP_TERMS = ("stop", "unsubscribe", "opt out", "optout", "เลิกรับ", "ไม่รับโปร", "ยกเลิกรับ", "หยุดส่ง")
OPTIN_TERMS = ("รับโปร", "รับโปรโมชั่น", "subscribe", "opt in", "optin")
YES_TERMS = ("ยืนยัน", "ตกลง", "โอเค", "ok", "okay", "yes", "yep", "yeah", "confirm", "sure", "ใช่", "ถูกต้อง",
             "ได้เลย", "correct", "right", "เอา")
NO_TERMS = ("ยกเลิก", "ไม่เอา", "ไม่ใช่", "cancel", "no", "nope", "nevermind", "never mind", "ไม่")


def intents_in(text: str) -> list[str]:
    """Liste des intentions détectées (dans l'ordre de INTENT_TERMS)."""
    return [name for name, terms in INTENT_TERMS.items() if has(text, *terms)]


def is_ack(text: str) -> bool:
    """Simple accusé de réception : « ok », « ได้ค่ะ », « 555 », 👍, emoji seul. (À tester APRÈS les flux en cours.)"""
    core = re.sub(r"[^\wก-๙]+", " ", text, flags=re.UNICODE).strip()
    if not core:
        return bool(text.strip())            # uniquement emoji/ponctuation
    return core in ACK_WORDS or bool(re.fullmatch(r"5{3,}\+?|555+|ฮ่า+|ahaha+|haha+|lol", core))


def is_stop(text: str) -> bool:
    return len(text) <= 30 and has(text, *STOP_TERMS)


def is_optin(text: str) -> bool:
    """Demande explicite de recevoir les promotions ('รับโปร', 'PROMO', 'subscribe')."""
    return text in ("promo", "promos", "โปร", "รับ") or has(text, *OPTIN_TERMS)


def is_yes(text: str) -> bool:
    return has(text, *YES_TERMS) and not is_no(text)


def is_no(text: str) -> bool:
    return has(text, *NO_TERMS)


# ----------------------------------------------------------------------------- réservation
def parse_party_size(text: str, allow_bare: bool = False) -> int | None:
    """Nombre de personnes : '4 คน', 'for 4', 'table for two'... (1 à 99)."""
    patterns = [
        rf"({_NUM})\s*(?:คน|ท่าน|ที่นั่ง|ที่)(?![a-zก-๙])",
        r"(\d{1,2})\s*(?:people|persons|person|pax|guests|guest|ppl|adults|seats)\b",
        r"\b(?:for|party of|group of|table for|of)\s*(\d{1,2})\b",
        r"\b(\d{1,2})\s*of us\b",
        rf"(?:สำหรับ|จำนวน|กัน)\s*({_NUM})",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            n = _num(m.group(1))
            if n and 1 <= n <= 99:
                return n
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
             "nine": 9, "ten": 10}
    m = re.search(r"\b(?:for|party of|table for)\s+(one|two|three|four|five|six|seven|eight|nine|ten)\b", text)
    if m:
        return words[m.group(1)]
    if allow_bare:
        m = re.fullmatch(r"\s*(\d{1,2})\s*(?:คน|ท่าน|people|pax)?\s*", text)
        if m and 1 <= int(m.group(1)) <= 99:
            return int(m.group(1))
    return None


def parse_time(text: str) -> str | None:
    """Heure explicite → 'HH:MM'. Gère 19:30, 7pm, 2 ทุ่ม, บ่าย 3, 6 โมงเย็น, เที่ยง."""
    # 19:30 / 19.30 / 7:30pm
    m = re.search(r"(?<![\d/])(\d{1,2})[:.](\d{2})\s*(am|pm|น\.?)?(?!\d)", text)
    if m:
        h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3)
        if ap == "pm" and h < 12:
            h += 12
        if ap == "am" and h == 12:
            h = 0
        if 0 <= h <= 23 and 0 <= mi <= 59:
            return f"{h:02d}:{mi:02d}"
    # 7pm / 7 pm
    m = re.search(r"(?<![\d/])(\d{1,2})\s*(am|pm)\b", text)
    if m:
        h = int(m.group(1))
        if 1 <= h <= 12:
            if m.group(2) == "pm" and h < 12:
                h += 12
            if m.group(2) == "am" and h == 12:
                h = 0
            return f"{h:02d}:00"
    # X ทุ่ม (1 ทุ่ม = 19:00 ... 5 ทุ่ม = 23:00), "ทุ่มครึ่ง"
    m = re.search(rf"({_NUM})?\s*ทุ่ม(ครึ่ง)?", text)
    if m:
        n = _num(m.group(1)) if m.group(1) else 1
        if n and 1 <= n <= 5:
            return f"{18 + n:02d}:{'30' if m.group(2) else '00'}"
    if "เที่ยง" in text and "คืน" not in text:
        return "12:00"
    # บ่าย (13h–17h)
    m = re.search(rf"บ่าย\s*({_NUM})?\s*(?:โมง)?(ครึ่ง)?", text)
    if m:
        n = _num(m.group(1)) if m.group(1) else 1
        if n and 1 <= n <= 6:
            return f"{12 + n:02d}:{'30' if m.group(2) else '00'}"
    # X โมงเช้า / โมงเย็น / โมง
    m = re.search(rf"({_NUM})\s*โมง\s*(เช้า|เย็น)?(ครึ่ง)?", text)
    if m:
        n = _num(m.group(1))
        part = m.group(2)
        if n and 1 <= n <= 12:
            if part == "เช้า":
                h = n
            elif part == "เย็น":
                h = n + 12 if n < 12 else n
            else:
                h = n + 12 if 1 <= n <= 6 else n   # 'โมง' seul : 1–6 → après-midi, 7–12 → tel quel
            return f"{h:02d}:{'30' if m.group(3) else '00'}"
    return None


_WEEKDAYS = {
    0: ("จันทร์", "monday", "mon"), 1: ("อังคาร", "tuesday", "tue", "tues"), 2: ("พุธ", "wednesday", "wed"),
    3: ("พฤหัส", "thursday", "thu", "thur", "thurs"), 4: ("ศุกร์", "friday", "fri"),
    5: ("เสาร์", "saturday", "sat"), 6: ("อาทิตย์", "sunday", "sun"),
}


def parse_date(text: str, today: date) -> date | None:
    """Date : 'today', 'พรุ่งนี้', '2026-12-05', '5/12', 'วันเสาร์', 'friday'."""
    if has(text, "มะรืน", "day after tomorrow"):
        return today + timedelta(days=2)
    if has(text, "พรุ่งนี้", "tomorrow", "tmr", "tmrw"):
        return today + timedelta(days=1)
    if has(text, "วันนี้", "คืนนี้", "today", "tonight", "tonite"):
        return today
    m = re.search(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    m = re.search(r"(?<![\d:.])(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?(?!\d)", text)
    if m:
        d, mo = int(m.group(1)), int(m.group(2))
        y = today.year
        if m.group(3):
            y = int(m.group(3))
            y = y - 543 if y > 2400 else (y + 2000 if y < 100 else y)
        try:
            cand = date(y, mo, d)
        except ValueError:
            return None
        if not m.group(3) and cand < today:
            try:
                cand = date(y + 1, mo, d)
            except ValueError:
                return None
        return cand
    for wd, names in _WEEKDAYS.items():
        if has(text, *names):
            return today + timedelta(days=(wd - today.weekday()) % 7)
    return None


def parse_phone(text: str) -> str | None:
    m = re.search(r"(?<!\d)(?:\+?66|0)[\s-]?\d[\d\s-]{7,10}\d(?!\d)", text)
    return re.sub(r"[\s-]", "", m.group(0)) if m else None


def parse_name(text: str, original: str) -> str | None:
    """'ชื่อ สมชาย' / 'name is John' / 'I'm John' → nom (depuis le texte d'origine pour garder la casse)."""
    m = re.search(r"(?:ชื่อ|name is|my name's|my name is|i am|i'm|this is)\s+([^\d,.;\n]{2,40})", original, re.I)
    if m:
        name = re.split(r"\s+(?:คน|and|for|at|on|เบอร์|tel)\b", m.group(1).strip(), maxsplit=1)[0]
        name = name.strip(" .,!?")
        if name and len(name) <= 40:
            return name
    m = re.search(r"(คุณ\s*[ก-๙]{2,30})", original)      # « คุณสมศรี 0812345678 »
    if m:
        return m.group(1).strip()
    return None
