"""Tous les textes de réponse, en thaï et en anglais.

Placeholders :
  {p}  particule de politesse des phrases affirmatives : ค่ะ (femme) ou ครับ (homme) ; vide en anglais
  {q}  particule des questions et de « นะ… » : คะ (femme) ou ครับ (homme) — en thaï on écrit « ไหมคะ », « นะคะ »
Le texte thaï est volontairement neutre en genre (pas de ฉัน/ผม) : « ทางร้าน », « ระบบ ».
Une valeur peut être une LISTE de variantes : `t(..., seed=...)` en choisit une de façon stable (réponses moins robotiques).
Pour changer une phrase : ici. Pour changer le ton d'un commerce : champ « particle » dans l'administration.
"""
from __future__ import annotations

import zlib

from .base import Business

T: dict[str, dict[str, str | list[str]]] = {
    "greeting": {
        "th": "สวัสดี{p} ยินดีต้อนรับสู่ {name} 😊\nสอบถามเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะได้เลย{p}",
        "en": "Hello! Welcome to {name} 😊\nAsk me about our menu, prices, opening hours, location, or book a table.",
    },
    "thanks": {
        "th": ["ยินดีเสมอ{p} 🙏 หากมีอะไรสอบถามเพิ่มเติม ทักมาได้เลยนะ{q}",
               "ด้วยความยินดี{p} 😊 ขอบคุณที่ติดต่อมานะ{q}"],
        "en": ["You're very welcome! 🙏 Message us anytime if you need anything else.",
               "My pleasure! 😊 Thanks for getting in touch."],
    },
    "ack": {
        "th": ["รับทราบ{p} 😊 หากต้องการสอบถามเมนู ราคา หรือจองโต๊ะ ทักมาได้เลยนะ{q}",
               "ได้เลย{p} 🙏 มีอะไรให้ช่วยเพิ่มเติม บอกได้เลยนะ{q}"],
        "en": ["Got it 😊 Just message us if you'd like the menu, prices or a table.",
               "Sure thing 🙏 Let us know if there's anything else we can help with."],
    },
    "hours_open": {
        "th": "ตอนนี้ร้านเปิดอยู่{p} (ปิดเวลา {close} น.) ✅",
        "en": "We're open right now (until {close}). ✅",
    },
    "hours_closed": {
        "th": "ตอนนี้ร้านปิดอยู่{p} เปิดอีกครั้ง {when} 🌙",
        "en": "We're closed right now. We open again {when}. 🌙",
    },
    "hours_full": {"th": "เวลาทำการ:\n{lines}", "en": "Opening hours:\n{lines}"},
    "day_open": {"th": "{day} ร้านเปิด {open}–{close} น.{p} ✅", "en": "On {day} we're open {open}–{close}. ✅"},
    "day_closed": {"th": "{day} ร้านปิดทำการ{p} 🙏", "en": "We're closed on {day}. 🙏"},
    "closure_today": {"th": "วันนี้ร้านปิดทำการพิเศษ{p} 🙏", "en": "We're closed today (special closure). 🙏"},
    "notice": {"th": "📢 {notice}", "en": "📢 {notice}"},
    "hours_missing": {
        "th": "ขออภัย{p} ตอนนี้ยังไม่มีข้อมูลเวลาเปิด-ปิดในระบบ ทางร้านจะตอบกลับให้นะ{q}",
        "en": "Sorry, we don't have our opening hours on file yet. The team will get back to you shortly.",
    },
    "closed_note": {
        "th": "🌙 ตอนนี้ร้านปิดอยู่ (เปิดอีกครั้ง {when}) แต่ระบบตอบคำถามและรับจองได้ตลอด 24 ชั่วโมง{p}",
        "en": "🌙 We're closed now (opening again {when}), but we can still answer questions and take bookings 24/7.",
    },
    "address": {"th": "📍 {address}", "en": "📍 {address}"},
    "address_map": {"th": "แผนที่: {url}", "en": "Map: {url}"},
    "address_missing": {
        "th": "ขออภัย{p} ยังไม่มีที่อยู่ในระบบ ทางร้านจะส่งให้นะ{q}",
        "en": "Sorry, we don't have our address on file yet. The team will send it shortly.",
    },
    "phone": {"th": "📞 โทรหาทางร้านได้ที่ {phone}", "en": "📞 You can call us at {phone}"},
    "phone_missing": {
        "th": "ขออภัย{p} ยังไม่มีเบอร์โทรในระบบ ทักแชทนี้ไว้ได้เลย ทางร้านจะตอบกลับ{p}",
        "en": "We don't have a phone number on file — just keep chatting here and the team will reply.",
    },
    "menu_header": {"th": "เมนูของ {name} 🍽", "en": "{name} menu 🍽"},
    "recommend_header": {"th": "เมนูแนะนำของ {name} ⭐", "en": "Our recommendations at {name} ⭐"},
    "cheapest_header": {"th": "เมนูราคาประหยัด 💰", "en": "Our most affordable dishes 💰"},
    "menu_many": {
        "th": "เมนูมีหลายหมวด{p} 😊 พิมพ์ชื่อหมวดที่สนใจได้เลย:\n{cats}",
        "en": "We have several categories 😊 type the one you'd like to see:\n{cats}",
    },
    "menu_empty": {
        "th": "ขออภัย{p} ตอนนี้ยังไม่มีเมนูในระบบ ทางร้านจะส่งให้นะ{q}",
        "en": "Sorry, the menu isn't loaded yet. The team will send it to you shortly.",
    },
    "sold_out": {"th": "หมด", "en": "sold out"},
    "item_one": {"th": "{name} — {price}", "en": "{name} — {price}"},
    "item_noprice": {
        "th": "{name} สอบถามราคาทางร้านได้เลย{p}",
        "en": "{name} — please ask the team for the price.",
    },
    "item_sold_out": {"th": "(ขออภัย ตอนนี้หมดแล้ว{p})", "en": "(Sorry, currently sold out)"},
    "price_unknown": {
        "th": "ขออภัย{p} ไม่พบเมนูที่ถาม ลองดูเมนูทั้งหมดนี้นะ{q}",
        "en": "Sorry, I couldn't find that item. Here is our menu:",
    },
    "promo_ask": {
        "th": "อยากรับโปรโมชั่นและข่าวสารจาก {name} ทาง LINE ไหม{q}? ตอบ “รับโปร” ได้เลย (พิมพ์ STOP เมื่อไม่ต้องการ)",
        "en": "Would you like to receive promotions from {name} on LINE? Reply “PROMO” (send STOP anytime to opt out).",
    },
    "promo_yes": {
        "th": "เรียบร้อย{p} 🎉 ทางร้านจะส่งโปรโมชั่นดี ๆ ให้ (พิมพ์ STOP เพื่อยกเลิกได้ทุกเมื่อ)",
        "en": "Done! 🎉 You'll get our best offers (send STOP anytime to opt out).",
    },
    "promo_no": {
        "th": "รับทราบ{p} จะไม่ส่งโปรโมชั่นให้นะ{q} ถามอะไรได้เสมอ",
        "en": "No problem — no promotions. You can still ask anything.",
    },
    "promo_already": {
        "th": "คุณรับโปรโมชั่นจากทางร้านอยู่แล้ว{p} 🎉",
        "en": "You're already on our promotions list! 🎉",
    },
    "stop_ok": {
        "th": "ยกเลิกการรับโปรโมชั่นเรียบร้อย{p} ขอบคุณที่ติดตามนะ{q}",
        "en": "You've been unsubscribed from promotions. Thanks for following us.",
    },
    "human_notified": {
        "th": "รับทราบ{p} 🙏 แจ้งทีมงานแล้ว พนักงานจะตอบกลับในแชทนี้โดยเร็วที่สุด{p}",
        "en": "Understood 🙏 I've notified the team — a staff member will reply here as soon as possible.",
    },
    "human_noted": {
        "th": "รับทราบ{p} 🙏 บันทึกเรื่องนี้ให้ทีมงานแล้ว พนักงานจะตอบกลับในแชทนี้เมื่อเข้ามาดูข้อความ{p}",
        "en": "Understood 🙏 I've noted this for the team — a staff member will reply here as soon as they see it.",
    },
    "fallback": {
        "th": ["ขออภัย{p} ยังไม่แน่ใจคำตอบเรื่องนี้ 🙏 บันทึกคำถามไว้ให้ทีมงานแล้ว จะตอบกลับโดยเร็วที่สุด{p}\nระหว่างนี้ถามเรื่องเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะได้เลย{p}",
               "ขออภัย{p} คำถามนี้ขอให้ทีมงานช่วยตอบนะ{q} 🙏 บันทึกไว้ให้แล้ว จะติดต่อกลับโดยเร็ว{p}\nส่วนเรื่องเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะ ถามได้ทันที{p}"],
        "en": ["I'm not sure about that one 🙏 I've noted your question for the team and they'll get back to you.\nMeanwhile I can help with the menu, prices, opening hours, location or a booking.",
               "That's one for the team 🙏 I've saved your question and they'll reply soon.\nI can answer right away about the menu, prices, hours, location or bookings."],
    },
    "media": {
        "th": "ขอบคุณที่ส่งมา{p} 😊 ตอนนี้ระบบอ่านได้เฉพาะข้อความ พิมพ์คำถามมาได้เลยนะ{q}",
        "en": "Thanks for sharing! 😊 I can only read text messages for now — please type your question.",
    },
    "welcome_follow": {
        "th": "ขอบคุณที่เพิ่มเพื่อนกับ {name} 😊\nสอบถามเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะได้ตลอด 24 ชั่วโมง{p}",
        "en": "Thanks for adding {name}! 😊\nAsk about the menu, prices, hours, location, or book a table — 24/7.",
    },
    # --- réservation
    "book_disabled": {
        "th": "ตอนนี้ยังไม่เปิดรับจองผ่านแชท{p} กรุณาโทรสอบถามทางร้านนะ{q}",
        "en": "Online booking isn't available here — please call us to reserve.",
    },
    "book_ask_date": {
        "th": "ยินดีรับจอง{p} 😊 ต้องการจองวันไหนดี{q}? (เช่น วันนี้, พรุ่งนี้, วันเสาร์, 25/12)",
        "en": "Happy to book you a table! 😊 Which day would you like? (e.g. today, tomorrow, Saturday, 25/12)",
    },
    "book_ask_time": {
        "th": "จองวันที่ {date} เวลากี่โมงดี{q}? (เช่น 18:30 หรือ 2 ทุ่ม)",
        "en": "Booking for {date} — what time? (e.g. 18:30 or 7pm)",
    },
    "book_ask_party": {
        "th": "จองวันที่ {date} เวลา {time} น. มากี่ท่านดี{q}?",
        "en": "{date} at {time} — how many people?",
    },
    "book_ask_name": {
        "th": "ขอชื่อสำหรับจองด้วยนะ{q}",
        "en": "May I have a name for the booking?",
    },
    "book_confirm": {
        "th": "สรุปการจอง 📝\n• วันที่: {date}\n• เวลา: {time} น.\n• จำนวน: {party} ท่าน\n• ชื่อ: {name}\nถูกต้องไหม{q}? ตอบ “ยืนยัน” เพื่อจอง หรือพิมพ์สิ่งที่ต้องการแก้",
        "en": "Booking summary 📝\n• Date: {date}\n• Time: {time}\n• Guests: {party}\n• Name: {name}\nIs that right? Reply “confirm” to book, or tell me what to change.",
    },
    "book_done_auto": {
        "th": "จองเรียบร้อย{p} ✅ {date} เวลา {time} น. {party} ท่าน ชื่อ {name}\nทางร้านรอต้อนรับนะ{q} 🙏 หากต้องการยกเลิก พิมพ์ “ยกเลิกการจอง” ได้เลย{p}",
        "en": "You're booked! ✅ {date} at {time} for {party} — {name}.\nWe look forward to seeing you 🙏 To cancel, just type “cancel my booking”.",
    },
    "book_done_pending": {
        "th": "รับเรื่องการจองแล้ว{p} ✅ {date} เวลา {time} น. {party} ท่าน ชื่อ {name}\nทางร้านจะยืนยันกลับอีกครั้ง ขอบคุณที่ใช้บริการ{p} 🙏",
        "en": "Booking request received ✅ {date} at {time} for {party} — {name}.\nThe team will confirm shortly. Thank you! 🙏",
    },
    "book_full": {
        "th": "ขออภัย{p} วันที่ {date} เวลา {time} น. โต๊ะเต็มแล้ว 🙏{alt}",
        "en": "Sorry, {date} at {time} is fully booked 🙏{alt}",
    },
    "book_alt": {"th": "\nช่วงที่ยังว่าง: {times} — ต้องการเวลาไหนดี{q}?", "en": "\nAvailable around then: {times} — which suits you?"},
    "book_alt_none": {"th": "\nลองเลือกวันอื่นได้ไหม{q}?", "en": "\nCould you pick another day?"},
    "book_cancelled": {
        "th": "ยกเลิกการจองให้แล้ว{p} หากต้องการจองใหม่ พิมพ์ “จองโต๊ะ” ได้เลย{p}",
        "en": "Booking cancelled. Type “book a table” anytime to start again.",
    },
    "book_past_date": {
        "th": "วันที่นั้นผ่านไปแล้ว{p} ลองเลือกวันใหม่ได้ไหม{q}?",
        "en": "That date has already passed — could you pick another day?",
    },
    "book_past_time": {
        "th": "เวลานั้นผ่านไปแล้ว{p} ลองเลือกเวลาใหม่ได้ไหม{q}?",
        "en": "That time has already passed — could you pick a later time?",
    },
    "book_closed_day": {
        "th": "วันที่ {date} ร้านปิดทำการ{p} 🙏 เวลาทำการ:\n{lines}\nเลือกวันอื่นได้ไหม{q}?",
        "en": "We're closed on {date} 🙏 Opening hours:\n{lines}\nCould you pick another day?",
    },
    "book_outside_hours": {
        "th": "เวลา {time} น. อยู่นอกเวลาทำการ{p} 🙏 วันที่ {date} เปิด {open}–{close} น. (รับจองถึงก่อนปิด 30 นาที) เลือกเวลาใหม่ได้ไหม{q}?",
        "en": "{time} is outside our hours 🙏 On {date} we're open {open}–{close} (last booking 30 min before closing). Another time?",
    },
    "book_too_big": {
        "th": "กลุ่มใหญ่ขนาดนี้ขอให้พนักงานดูแลโดยตรงนะ{q} 🙏 บันทึกเรื่องไว้ให้ทีมงานแล้ว จะติดต่อกลับ{p}",
        "en": "For a group this size the team will take care of you personally 🙏 — I've noted it and they'll contact you shortly.",
    },
    "book_again_confirm": {
        "th": "ตอบ “ยืนยัน” เพื่อจอง หรือ “ยกเลิก” หากไม่จองแล้วนะ{q}",
        "en": "Please reply “confirm” to book, or “cancel” to stop.",
    },
    "book_continue": {"th": "(ต่อเรื่องการจอง) {prompt}", "en": "(Back to your booking) {prompt}"},
    # --- annulation / modification d'une réservation existante
    "cancel_ask": {
        "th": "ต้องการยกเลิกการจอง {desc} ใช่ไหม{q}? ตอบ “ยืนยัน” เพื่อยกเลิก หรือ “ไม่” เพื่อเก็บไว้",
        "en": "Cancel your booking {desc}? Reply “confirm” to cancel, or “no” to keep it.",
    },
    "cancel_choose": {
        "th": "คุณมีการจองหลายรายการ{p} ต้องการยกเลิกรายการไหน{q}? ตอบเลขข้อ:\n{list}",
        "en": "You have several bookings — which one should I cancel? Reply with the number:\n{list}",
    },
    "cancel_done": {
        "th": "ยกเลิกการจอง {desc} เรียบร้อย{p} หวังว่าจะได้ต้อนรับในโอกาสหน้านะ{q} 🙏",
        "en": "Your booking {desc} is cancelled. We hope to see you another time 🙏",
    },
    "cancel_keep": {"th": "รับทราบ{p} คงการจองไว้เหมือนเดิมนะ{q} 😊", "en": "No problem — your booking stays as it is 😊"},
    "cancel_none": {
        "th": "ไม่พบการจองที่ยังไม่ถึงวันของคุณ{p} หากจองผ่านช่องทางอื่น รบกวนติดต่อทางร้านโดยตรงนะ{q}",
        "en": "I can't find an upcoming booking under your LINE account. If you booked another way, please contact us directly.",
    },
    "change_booking": {
        "th": "ต้องการเปลี่ยนการจอง{p} 😊 วิธีที่ง่ายที่สุดคือยกเลิกอันเดิมแล้วจองใหม่ — พิมพ์ “ยกเลิกการจอง” แล้วตามด้วย “จองโต๊ะ” ได้เลย{p}",
        "en": "Want to change your booking? Easiest is to cancel it and book again — type “cancel my booking”, then “book a table”.",
    },
    # --- rappel et notifications au client (envoyés par le système)
    "reminder": {
        "th": "🔔 เตือนความจำจาก {name}\nพรุ่งนี้ {date} เวลา {time} น. จอง {party} ท่าน\nหากไม่สะดวกมา พิมพ์ “ยกเลิกการจอง” ได้เลย{p} แล้วพบกันนะ{q} 😊",
        "en": "🔔 Reminder from {name}\nTomorrow {date} at {time} — table for {party}.\nCan't make it? Just type “cancel my booking”. See you soon! 😊",
    },
    "notify_confirmed": {
        "th": "✅ ทางร้านยืนยันการจองของคุณแล้ว{p}: {date} เวลา {time} น. {party} ท่าน ขอบคุณที่ใช้บริการ{p} 🙏",
        "en": "✅ Your booking is confirmed: {date} at {time} for {party}. Thank you! 🙏",
    },
    "notify_cancelled": {
        "th": "ขออภัย{p} ทางร้านต้องยกเลิกการจอง {date} เวลา {time} น. 🙏 กรุณาติดต่อทางร้านหรือจองใหม่ได้เลย{p}",
        "en": "We're sorry — we had to cancel your booking on {date} at {time} 🙏 Please contact us or book another time.",
    },
    # --- propriétaire
    "owner_linked": {
        "th": "เชื่อมบัญชีเจ้าของร้านเรียบร้อย ✅ ระบบจะส่งรายงานประจำวันและแจ้งเตือนการจองมาที่แชทนี้",
        "en": "Owner account linked ✅ Daily reports and booking alerts will be sent to this chat.",
    },
    "owner_bad_key": {
        "th": "รหัสไม่ถูกต้องหรือหมดอายุ กรุณาขอรหัสใหม่ในหน้าผู้ดูแล (เมนู “เชื่อมต่อ LINE”)",
        "en": "Invalid or expired code — please request a new one in the admin page (Connect LINE).",
    },
}


def particles(b: Business) -> tuple[str, str]:
    """(affirmatif, question) selon la particule du commerce."""
    return ("ครับ", "ครับ") if b.particle == "ครับ" else ("ค่ะ", "คะ")


def t(key: str, lang: str, b: Business, seed: str | int = 0, **kw) -> str:
    """Texte localisé ; `lang` hors 'th'/'en' → anglais. `seed` choisit une variante de façon stable."""
    lang = "th" if lang == "th" else "en"
    tpl = T[key][lang]
    if isinstance(tpl, list):
        tpl = tpl[zlib.crc32(str(seed).encode("utf-8")) % len(tpl)]
    p, q = particles(b)
    fields = {"p": p if lang == "th" else "", "q": q if lang == "th" else "", "name": b.name}
    fields.update(kw)                      # un paramètre explicite (ex. nom du plat) l'emporte
    return tpl.format(**fields)
