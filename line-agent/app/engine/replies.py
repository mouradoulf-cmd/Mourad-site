"""Tous les textes de réponse, en thaï et en anglais.

`{p}` = particule de politesse du commerce (ค่ะ ou ครับ ; vide en anglais). Pour changer le ton d'un
commerce : champ « particle » dans l'interface d'administration. Pour changer une phrase : ici.
"""
from __future__ import annotations

from .base import Business

T: dict[str, dict[str, str]] = {
    "greeting": {
        "th": "สวัสดี{p} ยินดีต้อนรับสู่ {name} 😊\nสอบถามเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะได้เลย{p}",
        "en": "Hello! Welcome to {name} 😊\nAsk me about our menu, prices, opening hours, location, or book a table.",
    },
    "thanks": {
        "th": "ยินดีเสมอ{p} 🙏 หากมีอะไรสอบถามเพิ่มเติม ทักได้เลย{p}",
        "en": "You're very welcome! 🙏 Message me anytime if you need anything else.",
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
    "hours_missing": {
        "th": "ขออภัย{p} ตอนนี้ยังไม่มีข้อมูลเวลาเปิด-ปิดในระบบ เดี๋ยวทางร้านจะตอบกลับให้นะ{p}",
        "en": "Sorry, I don't have our opening hours yet. The team will get back to you shortly.",
    },
    "closed_note": {
        "th": "🌙 ตอนนี้ร้านปิดอยู่ (เปิดอีกครั้ง {when}) แต่ฉันตอบคำถามและรับจองได้ตลอด 24 ชั่วโมง{p}",
        "en": "🌙 We're closed now (opening again {when}), but I can answer questions and take bookings 24/7.",
    },
    "address": {"th": "📍 {address}", "en": "📍 {address}"},
    "address_map": {"th": "แผนที่: {url}", "en": "Map: {url}"},
    "address_missing": {
        "th": "ขออภัย{p} ยังไม่มีที่อยู่ในระบบ เดี๋ยวทางร้านจะส่งให้นะ{p}",
        "en": "Sorry, I don't have our address on file yet. The team will send it shortly.",
    },
    "phone": {"th": "📞 โทรหาเราได้ที่ {phone}", "en": "📞 You can call us at {phone}"},
    "phone_missing": {
        "th": "ขออภัย{p} ยังไม่มีเบอร์โทรในระบบ ทักแชทนี้ไว้ได้เลย ทางร้านจะตอบกลับ{p}",
        "en": "I don't have a phone number on file — just keep chatting here and the team will reply.",
    },
    "menu_header": {"th": "เมนูของ {name} 🍽", "en": "{name} menu 🍽"},
    "menu_many": {
        "th": "เรามีหลายหมวด{p} 😊 พิมพ์ชื่อหมวดที่สนใจได้เลย:\n{cats}",
        "en": "We have several categories 😊 type the one you'd like to see:\n{cats}",
    },
    "menu_empty": {
        "th": "ขออภัย{p} ตอนนี้ยังไม่มีเมนูในระบบ เดี๋ยวทางร้านจะส่งให้นะ{p}",
        "en": "Sorry, the menu isn't loaded yet. The team will send it to you shortly.",
    },
    "sold_out": {"th": "หมด", "en": "sold out"},
    "item_one": {"th": "{name} — {price}", "en": "{name} — {price}"},
    "item_noprice": {
        "th": "{name} ราคาสอบถามทางร้านได้เลย{p}",
        "en": "{name} — please ask the team for the price.",
    },
    "item_sold_out": {"th": "(ขออภัย ตอนนี้หมดแล้ว{p})", "en": "(Sorry, currently sold out)"},
    "price_unknown": {
        "th": "ขอโทษ{p} หาเมนูที่ถามไม่เจอ ลองดูเมนูทั้งหมดนี้นะ{p}",
        "en": "Sorry, I couldn't find that item. Here is our full menu:",
    },
    "promo_ask": {
        "th": "อยากรับโปรโมชั่นและข่าวสารจาก {name} ทาง LINE ไหม{p}? ตอบ “รับโปร” ได้เลย (พิมพ์ STOP เมื่อไม่ต้องการ)",
        "en": "Would you like to receive promotions from {name} on LINE? Reply “PROMO” (send STOP anytime to opt out).",
    },
    "promo_yes": {
        "th": "เรียบร้อย{p} 🎉 เราจะส่งโปรโมชั่นดี ๆ ให้ (พิมพ์ STOP เพื่อยกเลิกได้ทุกเมื่อ)",
        "en": "Done! 🎉 You'll get our best offers (send STOP anytime to opt out).",
    },
    "promo_no": {
        "th": "รับทราบ{p} จะไม่ส่งโปรโมชั่นให้นะ{p} ถามอะไรได้เสมอ",
        "en": "No problem — no promotions. You can still ask me anything.",
    },
    "promo_already": {
        "th": "คุณรับโปรโมชั่นจากเราอยู่แล้ว{p} 🎉",
        "en": "You're already on our promotions list! 🎉",
    },
    "stop_ok": {
        "th": "ยกเลิกการรับโปรโมชั่นเรียบร้อย{p} ขอบคุณที่ติดตามนะ{p}",
        "en": "You've been unsubscribed from promotions. Thanks for following us.",
    },
    "human": {
        "th": "รับทราบ{p} 🙏 ฉันแจ้งทีมงานแล้ว เดี๋ยวพนักงานจะตอบกลับในแชทนี้โดยเร็วที่สุด{p}",
        "en": "Understood 🙏 I've notified the team — a staff member will reply here as soon as possible.",
    },
    "fallback": {
        "th": "ขออภัย{p} ฉันยังไม่แน่ใจคำตอบ 🙏 ฉันแจ้งทีมงานแล้ว จะตอบกลับโดยเร็วที่สุด{p}\nระหว่างนี้ถามเรื่องเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะได้เลย{p}",
        "en": "Sorry, I'm not sure about that 🙏 I've notified the team and they'll reply soon.\nMeanwhile I can help with the menu, prices, opening hours, location or a booking.",
    },
    "media": {
        "th": "ขอบคุณที่ส่งมา{p} 😊 ตอนนี้ฉันอ่านได้เฉพาะข้อความ พิมพ์คำถามมาได้เลย{p}",
        "en": "Thanks for sharing! 😊 I can only read text messages for now — please type your question.",
    },
    "welcome_follow": {
        "th": "ขอบคุณที่เพิ่มเพื่อนกับ {name} 😊\nสอบถามเมนู ราคา เวลาเปิด-ปิด ที่อยู่ หรือจองโต๊ะได้ตลอด 24 ชั่วโมง{p}",
        "en": "Thanks for adding {name}! 😊\nAsk about the menu, prices, hours, location, or book a table — 24/7.",
    },
    # --- réservation
    "book_disabled": {
        "th": "ตอนนี้ยังไม่เปิดรับจองผ่านแชท{p} กรุณาโทรสอบถามทางร้านนะ{p}",
        "en": "Online booking isn't available here — please call us to reserve.",
    },
    "book_ask_date": {
        "th": "ยินดีรับจอง{p} 😊 ต้องการจองวันไหนดี{p}? (เช่น วันนี้, พรุ่งนี้, วันเสาร์, 25/12)",
        "en": "Happy to book you a table! 😊 Which day would you like? (e.g. today, tomorrow, Saturday, 25/12)",
    },
    "book_ask_time": {
        "th": "จองวันที่ {date} เวลากี่โมงดี{p}? (เช่น 18:30 หรือ 2 ทุ่ม)",
        "en": "Booking for {date} — what time? (e.g. 18:30 or 7pm)",
    },
    "book_ask_party": {
        "th": "จองวันที่ {date} เวลา {time} น. มากี่ท่านดี{p}?",
        "en": "{date} at {time} — how many people?",
    },
    "book_ask_name": {
        "th": "ขอชื่อสำหรับจองด้วยนะ{p}",
        "en": "May I have a name for the booking?",
    },
    "book_confirm": {
        "th": "สรุปการจอง 📝\n• วันที่: {date}\n• เวลา: {time} น.\n• จำนวน: {party} ท่าน\n• ชื่อ: {name}\nถูกต้องไหม{p}? ตอบ “ยืนยัน” เพื่อจอง หรือพิมพ์สิ่งที่ต้องการแก้",
        "en": "Booking summary 📝\n• Date: {date}\n• Time: {time}\n• Guests: {party}\n• Name: {name}\nIs that right? Reply “confirm” to book, or tell me what to change.",
    },
    "book_done": {
        "th": "รับจองแล้ว{p} ✅ {date} เวลา {time} น. {party} ท่าน ชื่อ {name}\nทางร้านจะยืนยันกลับอีกครั้ง ขอบคุณที่ใช้บริการ{p} 🙏",
        "en": "Booked! ✅ {date} at {time} for {party} — {name}.\nThe team will confirm shortly. Thank you! 🙏",
    },
    "book_cancelled": {
        "th": "ยกเลิกการจองให้แล้ว{p} หากต้องการจองใหม่ พิมพ์ “จองโต๊ะ” ได้เลย{p}",
        "en": "Booking cancelled. Type “book a table” anytime to start again.",
    },
    "book_past_date": {
        "th": "วันที่นั้นผ่านไปแล้ว{p} ลองเลือกวันใหม่ได้ไหม{p}?",
        "en": "That date has already passed — could you pick another day?",
    },
    "book_past_time": {
        "th": "เวลานั้นผ่านไปแล้ว{p} ลองเลือกเวลาใหม่ได้ไหม{p}?",
        "en": "That time has already passed — could you pick a later time?",
    },
    "book_closed_day": {
        "th": "วันที่ {date} ร้านปิดทำการ{p} 🙏 เวลาทำการ:\n{lines}\nเลือกวันอื่นได้ไหม{p}?",
        "en": "We're closed on {date} 🙏 Opening hours:\n{lines}\nCould you pick another day?",
    },
    "book_outside_hours": {
        "th": "เวลา {time} น. อยู่นอกเวลาทำการ{p} 🙏 วันที่ {date} เปิด {open}–{close} น. (รับจองถึงก่อนปิด 30 นาที) เลือกเวลาใหม่ได้ไหม{p}?",
        "en": "{time} is outside our hours 🙏 On {date} we're open {open}–{close} (last booking 30 min before closing). Another time?",
    },
    "book_too_big": {
        "th": "กลุ่มใหญ่ขนาดนี้ขอให้พนักงานดูแลโดยตรงนะ{p} 🙏 ฉันแจ้งทีมงานแล้ว เดี๋ยวติดต่อกลับ{p}",
        "en": "For a group this size I'll hand you to the team 🙏 — they'll contact you shortly.",
    },
    "book_again_confirm": {
        "th": "ตอบ “ยืนยัน” เพื่อจอง หรือ “ยกเลิก” หากไม่จองแล้วนะ{p}",
        "en": "Please reply “confirm” to book, or “cancel” to stop.",
    },
    "book_continue": {"th": "(ต่อเรื่องการจอง) {prompt}", "en": "(Back to your booking) {prompt}"},
    # --- propriétaire
    "owner_linked": {
        "th": "เชื่อมบัญชีเจ้าของร้านเรียบร้อย ✅ ฉันจะส่งรายงานประจำวันและแจ้งเตือนการจองมาที่แชทนี้",
        "en": "Owner account linked ✅ I'll send daily reports and booking alerts to this chat.",
    },
    "owner_bad_key": {"th": "รหัสไม่ถูกต้อง", "en": "Invalid key."},
}


def t(key: str, lang: str, b: Business, **kw) -> str:
    """Texte localisé ; `lang` hors 'th'/'en' → anglais."""
    lang = "th" if lang == "th" else "en"
    tpl = T[key][lang]
    fields = {"p": b.particle if lang == "th" else "", "name": b.name}
    fields.update(kw)                      # un paramètre explicite (ex. nom du plat) l'emporte
    return tpl.format(**fields)
