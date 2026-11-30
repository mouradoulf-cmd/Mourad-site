"""Canal « console » : garde les messages en mémoire. Sert à la démo et aux tests (aucun compte LINE requis)."""
from __future__ import annotations


class ConsoleChannel:
    def __init__(self, names: dict[str, str] | None = None):
        self.sent: list[tuple[str, str]] = []      # (destinataire ou jeton, texte)
        self.names = names or {}

    def reply(self, reply_token: str, text: str) -> bool:
        self.sent.append((f"reply:{reply_token}", text))
        return True

    def push(self, user_id: str, text: str) -> bool:
        self.sent.append((f"push:{user_id}", text))
        return True

    def profile(self, user_id: str) -> dict:
        return {"displayName": self.names.get(user_id, ""), "pictureUrl": ""}
