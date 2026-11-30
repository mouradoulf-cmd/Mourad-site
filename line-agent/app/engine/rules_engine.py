"""Moteur de réponse par défaut : RÈGLES d'abord, modèle gratuit en secours.

Ordre de décision (le premier qui répond gagne) :
  1. STOP / désabonnement      5. FAQ du commerçant (correspondance forte)
  2. réponse « oui/non » promo 6. plat cité (prix, description)
  3. réservation en cours      7. horaires / adresse / téléphone / menu / prix / humain / promo / salut
  4. nouvelle réservation      8. FAQ (correspondance faible) → 9. modèle gratuit → 10. repli + alerte patron
Le moteur ne lit ni n'écrit rien d'externe : il renvoie du texte, un nouvel état et des actions.
"""
from __future__ import annotations

from typing import Any

from . import booking as B
from . import knowledge as K
from . import nlp
from .base import Action, ChatEngine, Context, EngineResult
from .llm import SYSTEM_TEMPLATE, LlmClient, sanitize
from .replies import t

MENU_INLINE_LIMIT = 18   # au-delà, on propose d'abord les catégories


class RulesEngine(ChatEngine):
    def __init__(self, llm: LlmClient | None = None):
        self.llm = llm

    # ------------------------------------------------------------------ point d'entrée
    def reply(self, ctx: Context) -> EngineResult:
        n = nlp.normalize(ctx.text)
        state = dict(ctx.state)
        lang = self._lang(ctx, n, state)
        state["lang"] = lang
        res = self._route(ctx, n, lang, state)
        res.lang = lang
        self._closed_note(ctx, res, lang)
        self._soft_optin(ctx, res, lang)
        return res

    # ------------------------------------------------------------------ langue
    @staticmethod
    def _lang(ctx: Context, n: str, state: dict[str, Any]) -> str:
        previous = state.get("lang") or ctx.business.default_lang
        letters = sum(ch.isalpha() for ch in n)
        if letters <= 3 and state.get("lang"):      # « ok », « 7 » : on garde la langue de la conversation
            return previous
        return nlp.detect_lang(n, previous)

    # ------------------------------------------------------------------ routage
    def _route(self, ctx: Context, n: str, lang: str, state: dict[str, Any]) -> EngineResult:
        b = ctx.business
        if not n:
            return EngineResult(t("media", lang, b), "media", lang, True, state)

        # 1. désabonnement
        if nlp.is_stop(n):
            return EngineResult(t("stop_ok", lang, b), "optout", lang, True, self._clear(state),
                                [Action("set_consent", {"value": -1})])

        # 2. réponse à « voulez-vous les promos ? »
        if state.get("awaiting_consent"):
            state["awaiting_consent"] = False
            if nlp.is_optin(n) or nlp.is_yes(n):
                return EngineResult(t("promo_yes", lang, b), "optin", lang, True, state,
                                    [Action("set_consent", {"value": 1})])
            if nlp.is_no(n) and len(n) <= 15:
                return EngineResult(t("promo_no", lang, b), "optout", lang, True, state,
                                    [Action("set_consent", {"value": -1})])
        elif nlp.is_optin(n):
            if ctx.promo_consent == 1:
                return EngineResult(t("promo_already", lang, b), "optin", lang, True, state)
            return EngineResult(t("promo_yes", lang, b), "optin", lang, True, state,
                                [Action("set_consent", {"value": 1})])

        intents = nlp.intents_in(n)

        # 3. réservation en cours
        if B.is_active(state, ctx.now):
            slots = B.extract_slots(ctx, n, (state.get("flow") or {}).get("expect"), (state.get("flow") or {}).get("slots", {}))
            side = [i for i in intents if i in ("hours", "address", "phone", "menu", "price", "human")]
            if side and not slots and not nlp.has(n, *B.CANCEL_TERMS):
                answer = self._answer_intents(ctx, n, lang, state, side)
                flow = state["flow"]
                reminder = B.prompt_for(ctx, flow, lang) or t("book_again_confirm", lang, b)
                answer.text += "\n\n" + t("book_continue", lang, b, prompt=reminder)
                answer.state = state
                return answer
            return self._booking(ctx, n, lang, state, start=False)

        # 4. nouvelle réservation
        if "reservation" in intents:
            if not b.reservations_enabled:
                return EngineResult(t("book_disabled", lang, b), "booking_disabled", lang, True, state)
            return self._booking(ctx, n, lang, state, start=True)

        # 5. FAQ forte
        faq, score = K.match_faq(b, n)
        if faq and score >= 4:
            return EngineResult(faq.answer, "faq", lang, True, state)

        # 6. plat cité
        items = K.find_items(b, n)
        other = [i for i in intents if i not in ("price", "menu", "greeting", "thanks")]
        if items and not other:
            return EngineResult(self._items_text(items, lang, b), "item", lang, True, state)

        # 7. intentions simples
        core = [i for i in intents if i not in ("greeting", "thanks")]
        if core:
            return self._answer_intents(ctx, n, lang, state, core[:2], greeting=("greeting" in intents))
        if "greeting" in intents:
            return EngineResult(self._greeting(b, lang), "greeting", lang, True, state)
        if "thanks" in intents:
            return EngineResult(t("thanks", lang, b), "thanks", lang, True, state)

        # 8. FAQ faible
        if faq and score >= 2:
            return EngineResult(faq.answer, "faq", lang, True, state)

        # 9. modèle gratuit (si configuré et autorisé pour ce commerce)
        if self.llm and b.llm_enabled:
            system = SYSTEM_TEMPLATE.format(facts=K.facts_for_llm(b, ctx.now))
            ans = sanitize(self.llm.generate(system, ctx.text), b)
            if ans:
                return EngineResult(ans, "ai", lang, True, state)

        # 10. repli : le patron sera alerté dans le rapport
        return EngineResult(t("fallback", lang, b), "unknown", lang, False, state,
                            [Action("handoff", {"reason": "unanswered"})])

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _clear(state: dict[str, Any]) -> dict[str, Any]:
        s = dict(state)
        s["awaiting_consent"] = False
        return s

    def _booking(self, ctx: Context, n: str, lang: str, state: dict[str, Any], start: bool) -> EngineResult:
        text, new_state, actions, intent = B.booking_step(ctx, n, lang, state, start=start)
        if new_state.get("flow"):
            new_state["flow_ts"] = ctx.now.replace(tzinfo=None).isoformat()
        else:
            new_state.pop("flow_ts", None)
        handled = intent != "booking_big"
        return EngineResult(text, intent, lang, handled, new_state, actions)

    def _greeting(self, b, lang: str) -> str:
        custom = b.greeting_th if lang == "th" else b.greeting_en
        return custom.strip() or t("greeting", lang, b)

    def _items_text(self, items, lang: str, b) -> str:
        lines = []
        for it in items:
            price = K.price_text(it.price)
            head = t("item_one", lang, b, name=K.item_name(it, lang), price=price) if price else \
                t("item_noprice", lang, b, name=K.item_name(it, lang))
            desc = K.item_desc(it, lang)
            sold = " " + t("item_sold_out", lang, b) if not it.available else ""
            lines.append(head + sold + (f"\n{desc}" if desc and len(items) == 1 else ""))
        return "\n".join(lines)

    def _menu_reply(self, ctx: Context, n: str, lang: str, price_asked: bool) -> str:
        b = ctx.business
        if not b.menu:
            return t("menu_empty", lang, b)
        cat = K.find_category(b, n)
        if cat:
            return t("menu_header", lang, b) + "\n" + K.menu_text(b, lang, cat, t("sold_out", lang, b))
        if len(b.menu) > MENU_INLINE_LIMIT and K.categories(b):
            return t("menu_many", lang, b, cats="\n".join(f"• {c}" for c in K.categories(b)))
        return t("menu_header", lang, b) + "\n" + K.menu_text(b, lang, None, t("sold_out", lang, b))

    def _hours_reply(self, ctx: Context, lang: str) -> str:
        b = ctx.business
        if not K.has_hours(b):
            return t("hours_missing", lang, b)
        if K.is_open(b, ctx.now):
            status = t("hours_open", lang, b, close=K.closing_time_today(b, ctx.now) or "")
        else:
            nxt = K.next_opening(b, ctx.now)
            status = t("hours_closed", lang, b, when=K.fmt_when(nxt, ctx.now, lang) if nxt else "-")
        return status + "\n\n" + t("hours_full", lang, b, lines=K.hours_lines(b, lang))

    def _answer_intents(self, ctx: Context, n: str, lang: str, state: dict[str, Any],
                        intents: list[str], greeting: bool = False) -> EngineResult:
        b = ctx.business
        parts: list[str] = []
        actions: list[Action] = []
        handled = True
        main = intents[0]
        for intent in intents:
            if intent == "hours":
                parts.append(self._hours_reply(ctx, lang))
            elif intent == "address":
                if b.address:
                    s = t("address", lang, b, address=b.address)
                    if b.maps_url:
                        s += "\n" + t("address_map", lang, b, url=b.maps_url)
                    parts.append(s)
                else:
                    parts.append(t("address_missing", lang, b))
            elif intent == "phone":
                parts.append(t("phone", lang, b, phone=b.phone) if b.phone else t("phone_missing", lang, b))
            elif intent in ("menu", "price"):
                items = K.find_items(b, n)
                if items:
                    parts.append(self._items_text(items, lang, b))
                elif intent == "price" and "menu" not in intents and not K.find_category(b, n) and b.menu:
                    parts.append(t("price_unknown", lang, b) + "\n" + self._menu_reply(ctx, n, lang, True))
                else:
                    parts.append(self._menu_reply(ctx, n, lang, intent == "price"))
            elif intent == "human":
                parts.append(t("human", lang, b))
                actions.append(Action("handoff", {"reason": "customer asked for staff"}))
                handled = False
            elif intent == "promo":
                if ctx.promo_consent == 1:
                    parts.append(t("promo_already", lang, b))
                else:
                    parts.append(t("promo_ask", lang, b))
                    state["awaiting_consent"] = True
                    state["promo_asked"] = True
        text = "\n\n".join(p for p in parts if p)
        if greeting:
            text = self._greeting(b, lang).split("\n")[0] + "\n\n" + text
        return EngineResult(text, main, lang, handled, state, actions)

    # ------------------------------------------------------------------ post-traitements
    def _closed_note(self, ctx: Context, res: EngineResult, lang: str) -> None:
        """Quand le commerce est fermé : rappelle qu'on répond et qu'on prend les réservations 24h/24."""
        b = ctx.business
        if res.intent not in ("greeting", "unknown", "human") or not K.has_hours(b) or K.is_open(b, ctx.now):
            return
        nxt = K.next_opening(b, ctx.now)
        res.text += "\n\n" + t("closed_note", lang, b, when=K.fmt_when(nxt, ctx.now, lang) if nxt else "-")

    def _soft_optin(self, ctx: Context, res: EngineResult, lang: str) -> None:
        """Une seule fois, après quelques échanges utiles, propose les promotions (consentement explicite)."""
        s = res.state
        if (ctx.promo_consent != 0 or s.get("promo_asked") or ctx.message_count < 1 or not res.handled
                or res.intent not in ("menu", "price", "hours", "item", "faq", "address")):
            return
        res.text += "\n\n" + t("promo_ask", lang, ctx.business)
        s["promo_asked"] = True
        s["awaiting_consent"] = True
