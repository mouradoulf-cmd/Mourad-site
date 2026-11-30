"""Interface d'un canal de messagerie. Le moteur ne connaît pas les canaux : seul le service les utilise."""
from __future__ import annotations

from typing import Protocol


class Channel(Protocol):
    def reply(self, reply_token: str, text: str) -> bool:
        """Répond à un message (jeton à usage unique). True si accepté."""

    def push(self, user_id: str, text: str) -> bool:
        """Envoie un message sans que le client ait écrit (compte dans le quota du plan LINE)."""

    def profile(self, user_id: str) -> dict:
        """Nom affiché / photo du client ({} si indisponible)."""
