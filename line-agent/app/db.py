"""Base de données SQLite : schéma et petites fonctions d'accès.

Une connexion est ouverte par opération (SQLite est rapide en local et ça évite les
problèmes de threads avec FastAPI). Mode WAL pour lire pendant qu'on écrit.
Tables : clients, menu_items, faqs (questions fréquentes), customers (clients LINE),
messages, reservations, conv_state (état des conversations en cours).
"""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterable, Iterator

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    business_type TEXT NOT NULL DEFAULT 'restaurant',      -- restaurant | shop | clinic
    default_lang TEXT NOT NULL DEFAULT 'th',
    address TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',
    maps_url TEXT NOT NULL DEFAULT '',
    about TEXT NOT NULL DEFAULT '',
    greeting_th TEXT NOT NULL DEFAULT '',
    greeting_en TEXT NOT NULL DEFAULT '',
    timezone TEXT NOT NULL DEFAULT 'Asia/Bangkok',
    particle TEXT NOT NULL DEFAULT 'ค่ะ',                      -- particule de politesse : ค่ะ ou ครับ
    hours_json TEXT NOT NULL DEFAULT '{}',                  -- {"0":["10:00","22:00"],...,"6":null} 0 = lundi
    line_channel_secret TEXT NOT NULL DEFAULT '',
    line_access_token TEXT NOT NULL DEFAULT '',
    owner_line_user_id TEXT NOT NULL DEFAULT '',
    admin_key_hash TEXT NOT NULL DEFAULT '',
    llm_enabled INTEGER NOT NULL DEFAULT 1,
    notify_owner INTEGER NOT NULL DEFAULT 1,
    reservations_enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    category TEXT NOT NULL DEFAULT '',
    name_th TEXT NOT NULL DEFAULT '',
    name_en TEXT NOT NULL DEFAULT '',
    price REAL,
    description_th TEXT NOT NULL DEFAULT '',
    description_en TEXT NOT NULL DEFAULT '',
    available INTEGER NOT NULL DEFAULT 1,
    sort INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_menu_client ON menu_items(client_id);
CREATE TABLE IF NOT EXISTS faqs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    keywords TEXT NOT NULL DEFAULT '',                      -- mots-clés séparés par des virgules
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_faq_client ON faqs(client_id);
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    line_user_id TEXT NOT NULL,
    display_name TEXT NOT NULL DEFAULT '',
    picture_url TEXT NOT NULL DEFAULT '',
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    message_count INTEGER NOT NULL DEFAULT 0,
    promo_consent INTEGER NOT NULL DEFAULT 0,               -- 0 inconnu, 1 accepté, -1 refusé
    blocked INTEGER NOT NULL DEFAULT 0,                     -- 1 = a bloqué le compte officiel (unfollow)
    notes TEXT NOT NULL DEFAULT '',
    UNIQUE(client_id, line_user_id)
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    customer_id INTEGER REFERENCES customers(id) ON DELETE SET NULL,
    direction TEXT NOT NULL,                                -- in | out
    text TEXT NOT NULL,
    intent TEXT NOT NULL DEFAULT '',
    lang TEXT NOT NULL DEFAULT '',
    handled INTEGER NOT NULL DEFAULT 1,                     -- 0 = le robot n'a pas su répondre
    local_date TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_msg_client_date ON messages(client_id, local_date);
CREATE TABLE IF NOT EXISTS reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    customer_id INTEGER REFERENCES customers(id) ON DELETE SET NULL,
    name TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',
    party_size INTEGER NOT NULL,
    rdate TEXT NOT NULL,                                    -- YYYY-MM-DD
    rtime TEXT NOT NULL,                                    -- HH:MM
    note TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending',                 -- pending | confirmed | cancelled
    local_date TEXT NOT NULL,                               -- jour où la demande a été faite
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_res_client ON reservations(client_id, rdate);
CREATE TABLE IF NOT EXISTS conv_state (
    client_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    state_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL,
    PRIMARY KEY (client_id, customer_id)
);
"""


def _path() -> str:
    return config.settings.db_path


@contextmanager
def get_conn(path: str | None = None) -> Iterator[sqlite3.Connection]:
    """Ouvre une connexion SQLite (clés étrangères actives), valide ou annule proprement."""
    p = path or _path()
    if p != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    conn = sqlite3.connect(p, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(path: str | None = None) -> None:
    """Crée les tables si elles n'existent pas (idempotent)."""
    with get_conn(path) as conn:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA)


def rows(sql: str, params: Iterable[Any] = ()) -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, tuple(params)).fetchall()]


def row(sql: str, params: Iterable[Any] = ()) -> dict | None:
    with get_conn() as conn:
        r = conn.execute(sql, tuple(params)).fetchone()
        return dict(r) if r else None


def execute(sql: str, params: Iterable[Any] = ()) -> int:
    """Exécute une écriture ; renvoie l'id inséré (ou 0)."""
    with get_conn() as conn:
        cur = conn.execute(sql, tuple(params))
        return cur.lastrowid or 0


def get_client_by_slug(slug: str) -> dict | None:
    return row("SELECT * FROM clients WHERE slug = ?", (slug,))


def hours_of(client: dict) -> dict:
    """Horaires d'un client sous forme de dict {"0": ["10:00","22:00"] | None, ...}."""
    try:
        data = json.loads(client.get("hours_json") or "{}")
        return data if isinstance(data, dict) else {}
    except (TypeError, ValueError):
        return {}
