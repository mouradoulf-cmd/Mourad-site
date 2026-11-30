"""API « propriétaire du logiciel » (vous) : créer des clients. Authentification : X-Super-Key = SUPER_ADMIN_KEY."""
from __future__ import annotations

import hmac
import re

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field

from .. import config, db
from ..security import auth_limiter, hash_key, new_admin_key

router = APIRouter(prefix="/api/super")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")


def _check(key: str | None, request: Request) -> None:
    ip = "super:" + (request.client.host if request.client else "?")
    if auth_limiter.blocked(ip):
        raise HTTPException(429, "too many attempts, try again in a few minutes")
    expected = config.settings.super_admin_key
    if not expected or not key or not hmac.compare_digest(key.encode(), expected.encode()):
        auth_limiter.fail(ip)
        raise HTTPException(401, "invalid super key")
    auth_limiter.ok(ip)


class NewClient(BaseModel):
    slug: str
    name: str = Field(min_length=1, max_length=120)
    business_type: str = Field(default="restaurant", pattern="^(restaurant|shop|clinic)$")
    default_lang: str = Field(default="th", pattern="^(th|en)$")
    particle: str = Field(default="ค่ะ", pattern="^(ค่ะ|ครับ)$")
    line_channel_secret: str = ""
    line_access_token: str = ""


def create_client(data: NewClient) -> tuple[dict, str]:
    """Crée un commerce (réutilisé par scripts/add_client.py). Renvoie (fiche, clé admin en clair — une seule fois)."""
    if not SLUG.match(data.slug):
        raise HTTPException(422, "slug: lowercase letters, digits, dashes (2-41 chars)")
    if db.get_client_by_slug(data.slug):
        raise HTTPException(409, "slug already used")
    key = new_admin_key()
    db.execute("INSERT INTO clients(slug,name,business_type,default_lang,particle,line_channel_secret,line_access_token,admin_key_hash)"
               " VALUES(?,?,?,?,?,?,?,?)", (data.slug, data.name, data.business_type, data.default_lang, data.particle,
                                            data.line_channel_secret, data.line_access_token, hash_key(key)))
    return db.get_client_by_slug(data.slug), key


@router.post("/clients")
def add_client(body: NewClient, request: Request, x_super_key: str | None = Header(default=None)):
    _check(x_super_key, request)
    client, key = create_client(body)
    return {"slug": client["slug"], "admin_key": key, "webhook_path": f"/webhook/{client['slug']}",
            "admin_url": f"{config.settings.public_base_url}/admin/?c={client['slug']}",
            "note": "Keep the admin key: it is shown only once."}


@router.get("/clients")
def list_clients(request: Request, x_super_key: str | None = Header(default=None)):
    _check(x_super_key, request)
    return db.rows("SELECT id, slug, name, business_type, created_at, "
                   "(line_channel_secret<>'' AND line_access_token<>'') AS line_configured FROM clients ORDER BY id")


@router.post("/clients/{slug}/reset-key")
def reset_key(slug: str, request: Request, x_super_key: str | None = Header(default=None)):
    _check(x_super_key, request)
    if not db.get_client_by_slug(slug):
        raise HTTPException(404, "unknown client")
    key = new_admin_key()
    db.execute("UPDATE clients SET admin_key_hash=? WHERE slug=?", (hash_key(key), slug))
    return {"slug": slug, "admin_key": key}
