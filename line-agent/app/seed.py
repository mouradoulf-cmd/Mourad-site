"""Données de démonstration : un restaurant fictif « Baan Lamai » (menu, horaires, FAQ). Aucune donnée réelle."""
from __future__ import annotations

import json
import secrets

from . import db
from .routes.super_api import NewClient, create_client

MENU = [
    ("อาหารจานเดียว", "ผัดกะเพราหมูสับ", "Pad Kra Pao (minced pork basil)", 70, "ใส่ไข่ดาว +10 บาท", "Add fried egg +10 THB"),
    ("อาหารจานเดียว", "ผัดไทยกุ้งสด", "Pad Thai with fresh prawns", 120, "", "Stir-fried rice noodles, tamarind sauce"),
    ("อาหารจานเดียว", "ข้าวมันไก่", "Hainanese chicken rice", 65, "", ""),
    ("ต้ม/แกง", "ต้มยำกุ้ง", "Tom Yum Goong", 180, "เผ็ดน้อย/กลาง/มาก", "Mild / medium / spicy"),
    ("ต้ม/แกง", "แกงเขียวหวานไก่", "Green curry with chicken", 130, "", ""),
    ("ยำ/สลัด", "ส้มตำไทย", "Som Tam Thai (papaya salad)", 60, "", "Ask for no chili if needed"),
    ("ของหวาน", "ข้าวเหนียวมะม่วง", "Mango sticky rice", 110, "", "Seasonal"),
    ("เครื่องดื่ม", "ชาไทยเย็น", "Thai iced tea", 45, "", ""),
    ("เครื่องดื่ม", "เบียร์ช้าง", "Chang beer", 90, "", ""),
]
FEATURED = {"ผัดกะเพราหมูสับ", "ต้มยำกุ้ง", "ข้าวเหนียวมะม่วง"}
FAQS = [
    ("มีที่จอดรถไหม", "มีที่จอดรถหน้าร้านประมาณ 10 คันค่ะ", "จอดรถ,ที่จอด,parking"),
    ("รับบัตรเครดิตไหม", "รับบัตรเครดิตและ PromptPay ค่ะ / We accept credit cards and PromptPay.", "บัตร,เครดิต,credit,card,promptpay,จ่าย"),
    ("มีเดลิเวอรี่ไหม", "ส่งฟรีในระยะ 3 กม. สั่งผ่านแชทนี้หรือโทร 081-234-5678 ค่ะ / Free delivery within 3 km — order here or call 081-234-5678.", "เดลิเวอรี่,ส่งถึงที่,delivery,deliver,takeaway,take away,grab,lineman"),
    ("Do you have vegetarian dishes?", "Yes! Ask us for vegetarian versions of Pad Thai, Som Tam and curries. / มีเมนูมังสวิรัติค่ะ", "vegetarian,vegan,มังสวิรัติ,เจ"),
    ("เลี้ยงสัตว์เข้าได้ไหม", "นำสัตว์เลี้ยงนั่งโซนนอกร้านได้ค่ะ / Pets are welcome in the outdoor area.", "สัตว์เลี้ยง,หมา,แมว,pet,dog"),
    ("มีไวไฟไหม", "มี Wi-Fi ฟรีค่ะ / Free Wi-Fi available.", "wifi,wi-fi,ไวไฟ,ไวฟาย"),
]


def seed_demo(slug: str = "baan-lamai", line_secret: str | None = None, line_token: str = "demo-token") -> tuple[dict, str | None]:
    """Crée le restaurant démo s'il n'existe pas. Renvoie (fiche, clé admin ou None si déjà là)."""
    existing = db.get_client_by_slug(slug)
    if existing:
        return existing, None
    # secret ALÉATOIRE par défaut : un secret connu permettrait à n'importe qui de forger des webhooks
    client, key = create_client(NewClient(slug=slug, name="Baan Lamai (demo)", particle="ค่ะ",
                                          line_channel_secret=line_secret or secrets.token_hex(16),
                                          line_access_token=line_token))
    hours = {str(d): ["10:00", "22:00"] for d in range(7)}
    hours["0"] = None                                         # fermé le lundi
    db.execute("UPDATE clients SET capacity=40, address=?, phone=?, maps_url=?, about=?, hours_json=?, greeting_en=?, greeting_th=? WHERE id=?",
               ("99/9 Soi Lamai, Koh Samui, Surat Thani 84310", "081-234-5678", "https://maps.google.com/?q=Koh+Samui",
                "Family Thai restaurant, home-style cooking since 2015.", json.dumps(hours),
                "Hello! Welcome to Baan Lamai 🌴 Ask me about our menu, opening hours, or book a table.",
                "สวัสดีค่ะ ยินดีต้อนรับสู่บ้านละไม 🌴 สอบถามเมนู เวลาเปิด หรือจองโต๊ะได้เลยค่ะ", client["id"]))
    for i, (cat, th, en, price, dth, den) in enumerate(MENU):
        db.execute("INSERT INTO menu_items(client_id,category,name_th,name_en,price,description_th,description_en,featured,sort)"
                   " VALUES(?,?,?,?,?,?,?,?,?)", (client["id"], cat, th, en, price, dth, den, 1 if th in FEATURED else 0, i))
    for q, a, kw in FAQS:
        db.execute("INSERT INTO faqs(client_id,question,answer,keywords) VALUES(?,?,?,?)", (client["id"], q, a, kw))
    return db.get_client_by_slug(slug), key
