"""Interface du moteur IA et structures de données partagées.

Le moteur est PUR : il reçoit un `Context` (commerce + message + état) et renvoie un
`EngineResult`. Il ne touche ni à LINE, ni à la base de données, ni à Flask/FastAPI.
Pour changer de modèle ou de logique, on écrit une autre classe qui respecte `ChatEngine`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol


@dataclass
class MenuItem:
    category: str = ""
    name_th: str = ""
    name_en: str = ""
    price: float | None = None
    description_th: str = ""
    description_en: str = ""
    available: bool = True
    featured: bool = False              # plat « recommandé » (⭐)


@dataclass
class Faq:
    question: str
    answer: str
    keywords: list[str] = field(default_factory=list)


@dataclass
class Business:
    """Photographie d'un commerce au moment de la réponse."""
    name: str
    business_type: str = "restaurant"
    default_lang: str = "th"
    address: str = ""
    phone: str = ""
    maps_url: str = ""
    about: str = ""
    greeting_th: str = ""
    greeting_en: str = ""
    timezone: str = "Asia/Bangkok"
    particle: str = "ค่ะ"
    hours: dict[int, tuple[str, str] | None] = field(default_factory=dict)  # 0 = lundi
    menu: list[MenuItem] = field(default_factory=list)
    faqs: list[Faq] = field(default_factory=list)
    reservations_enabled: bool = True
    llm_enabled: bool = True
    closures: set[str] = field(default_factory=set)   # dates de fermeture exceptionnelle 'YYYY-MM-DD'
    notice: str = ""                                  # annonce libre (ex. « fermé pour travaux du 1 au 5 »)
    capacity: int = 0                                 # couverts max par créneau de 90 min (0 = illimité)
    auto_confirm: bool = True                         # réservation confirmée sans validation du patron
    owner_linked: bool = False                        # un propriétaire reçoit les alertes (vrai « j'ai prévenu »)


@dataclass
class Context:
    business: Business
    text: str
    now: datetime                       # datetime avec fuseau du commerce
    customer_name: str = ""
    state: dict[str, Any] = field(default_factory=dict)
    is_new_customer: bool = False
    promo_consent: int = 0              # 0 inconnu, 1 oui, -1 non
    message_count: int = 0
    reservations: list[dict[str, Any]] = field(default_factory=list)   # réservations à venir de CE client
    bookings: list[dict[str, Any]] = field(default_factory=list)       # toutes les réservations à venir (capacité)


@dataclass
class Action:
    """Effet de bord demandé au service (le moteur ne l'exécute pas lui-même)."""
    type: str                           # create_reservation | set_consent | handoff
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class EngineResult:
    text: str
    intent: str
    lang: str
    handled: bool = True                # False = le robot n'a pas su répondre (à voir par le patron)
    state: dict[str, Any] = field(default_factory=dict)
    actions: list[Action] = field(default_factory=list)


class ChatEngine(Protocol):
    def reply(self, ctx: Context) -> EngineResult: ...
