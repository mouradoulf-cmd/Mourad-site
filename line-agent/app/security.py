"""Sécurité : signature des webhooks LINE et clés d'administration.

- LINE signe chaque requête : en-tête X-Line-Signature = base64(HMAC-SHA256(corps, channel secret)).
- Les clés d'administration ne sont jamais stockées en clair : on garde leur empreinte SHA-256.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets


def verify_line_signature(body: bytes, signature: str | None, channel_secret: str) -> bool:
    """Vérifie la signature d'un webhook LINE (comparaison en temps constant)."""
    if not signature or not channel_secret:
        return False
    digest = hmac.new(channel_secret.encode("utf-8"), body, hashlib.sha256).digest()
    expected = base64.b64encode(digest).decode("ascii")
    return hmac.compare_digest(expected, signature.strip())


def sign_line_body(body: bytes, channel_secret: str) -> str:
    """Calcule la signature LINE (utile pour les tests et la démo)."""
    digest = hmac.new(channel_secret.encode("utf-8"), body, hashlib.sha256).digest()
    return base64.b64encode(digest).decode("ascii")


def new_admin_key() -> str:
    """Clé d'administration aléatoire, lisible (ex. 'lk_3f9a...')."""
    return "lk_" + secrets.token_urlsafe(18)


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def check_key(key: str | None, key_hash: str | None) -> bool:
    """Compare une clé reçue à l'empreinte stockée, en temps constant."""
    if not key or not key_hash:
        return False
    return hmac.compare_digest(hash_key(key), key_hash)


class FailLimiter:
    """Bloque temporairement une source (IP) après trop d'échecs d'authentification (anti brute-force)."""

    def __init__(self, max_fails: int = 10, window: float = 600.0):
        self.max_fails, self.window = max_fails, window
        self._fails: dict[str, list[float]] = {}

    def _recent(self, key: str, now: float) -> list[float]:
        recent = [t for t in self._fails.get(key, []) if now - t < self.window]
        if recent:
            self._fails[key] = recent
        else:
            self._fails.pop(key, None)
        return recent

    def blocked(self, key: str, now: float | None = None) -> bool:
        import time
        return len(self._recent(key, now or time.time())) >= self.max_fails

    def fail(self, key: str, now: float | None = None) -> None:
        import time
        now = now or time.time()
        self._recent(key, now)
        self._fails.setdefault(key, []).append(now)
        if len(self._fails) > 5000:                         # mémoire bornée
            for k in list(self._fails)[:1000]:
                self._recent(k, now)

    def ok(self, key: str) -> None:
        self._fails.pop(key, None)


auth_limiter = FailLimiter()
