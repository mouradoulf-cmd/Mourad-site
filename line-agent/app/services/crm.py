"""Mini-CRM : clients LINE d'un commerce (identifiants, consentement promo, export)."""
from __future__ import annotations

import csv
import io
from datetime import datetime

from .. import db


def upsert_customer(client_id: int, line_user_id: str, now: datetime, display_name: str = "",
                    picture_url: str = "") -> tuple[dict, bool]:
    """Crée ou met à jour un client. Renvoie (fiche, est_nouveau)."""
    ts = now.replace(tzinfo=None).isoformat(timespec="seconds")
    existing = db.row("SELECT * FROM customers WHERE client_id=? AND line_user_id=?", (client_id, line_user_id))
    if existing:
        db.execute("UPDATE customers SET last_seen=?, blocked=0, display_name=CASE WHEN ?<>'' THEN ? ELSE display_name END,"
                   " picture_url=CASE WHEN ?<>'' THEN ? ELSE picture_url END WHERE id=?",
                   (ts, display_name, display_name, picture_url, picture_url, existing["id"]))
        return db.row("SELECT * FROM customers WHERE id=?", (existing["id"],)), False
    cid = db.execute("INSERT INTO customers(client_id,line_user_id,display_name,picture_url,first_seen,last_seen)"
                     " VALUES(?,?,?,?,?,?)", (client_id, line_user_id, display_name, picture_url, ts, ts))
    return db.row("SELECT * FROM customers WHERE id=?", (cid,)), True


def bump_messages(customer_id: int, lang: str = "") -> None:
    db.execute("UPDATE customers SET message_count = message_count + 1, lang=CASE WHEN ?<>'' THEN ? ELSE lang END WHERE id=?",
               (lang, lang, customer_id))


def set_consent(customer_id: int, value: int) -> None:
    db.execute("UPDATE customers SET promo_consent=? WHERE id=?", (value, customer_id))


def mark_blocked(client_id: int, line_user_id: str) -> None:
    db.execute("UPDATE customers SET blocked=1 WHERE client_id=? AND line_user_id=?", (client_id, line_user_id))


def list_customers(client_id: int, only_optin: bool = False) -> list[dict]:
    sql = "SELECT * FROM customers WHERE client_id=?"
    if only_optin:
        sql += " AND promo_consent=1 AND blocked=0"
    return db.rows(sql + " ORDER BY last_seen DESC", (client_id,))


def export_csv(client_id: int) -> str:
    """CSV (UTF-8) des clients ; utile pour importer dans une autre appli."""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["line_user_id", "name", "first_seen", "last_seen", "messages", "promo_consent", "blocked"])
    for c in list_customers(client_id):
        w.writerow([c["line_user_id"], c["display_name"], c["first_seen"], c["last_seen"],
                    c["message_count"], {1: "yes", -1: "no", 0: "unknown"}[c["promo_consent"]], c["blocked"]])
    return buf.getvalue()
