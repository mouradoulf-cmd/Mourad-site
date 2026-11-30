"""Moteur de réponse par défaut : RÈGLES d'abord, modèle gratuit en secours.

Ordre de décision (le premier qui répond gagne) :
  1. STOP / désabonnement            6. changer / nouvelle réservation
  2. réponse « oui/non » promo       7. accusé de réception (« ok », 👍, 555)
  3. annulation en cours             8. FAQ du commerçant (correspondance forte)
  4. réservation en cours            9. plat cité · recommandations · horaires · adresse · téléphone · menu · prix
  5. annuler une réservation        10. FAQ approchante → modèle gratuit → repli poli + signalement au patron
Le moteur ne lit ni n'écrit rien d'externe : il renvoie du texte, un nouvel état et des actions.
"""
from __future__ import annotations

from datetime import date
from typing import Any

from . import booking as B
from . import knowledge as K
from . import nlp
from .base import Action, ChatEngine, Context, EngineResult
from .llm import SYSTEM_TEMPLATE, LlmClient, sanitize
from .replies import t

MENU_INLINE_LIMIT = 18   # au-delà, on propose d'abord les catégories
MAX_TEXT = 1000          # on ignore le reste d'un message géant


class RulesEngine(ChatEngine):
    def __init__(self, llm: LlmClient | None = None):
        self.llm = llm

    # ------------------------------------------------------------------ point d'entrée
    def reply(self, ctx: Context) -> EngineResult:
        if len(ctx.text) > MAX_TEXT:
            ctx.text = ctx.text[:MAX_TEXT]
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

        # 3. annulation d'une réservation en cours de dialogue
        if state.get("cancel"):
            res = self._cancel_step(ctx, n, lang, state)
            if res:
                return res

        # 4. réservation en cours
        if B.is_active(state, ctx.now):
            flow = state.get("flow") or {}
            slots = B.extract_slots(ctx, n, flow.get("expect"), flow.get("slots", {}))
            side = [i for i in intents if i in ("hours", "address", "phone", "menu", "price", "human", "recommend")]
            if side and not slots and not nlp.has(n, *B.CANCEL_TERMS):
                answer = self._answer_intents(ctx, n, lang, state, side)
                reminder = B.prompt_for(ctx, state["flow"], lang) or t("book_again_confirm", lang, b)
                answer.text += "\n\n" + t("book_continue", lang, b, prompt=reminder)
                answer.state = state
                return answer
            return self._booking(ctx, n, lang, state, start=False)

        # 5. annuler / modifier une réservation existante
        if "cancel" in intents:
            return self._cancel_start(ctx, lang, state)
        if "change_booking" in intents:
            return EngineResult(t("change_booking", lang, b), "booking_change", lang, True, state)

        # 6. nouvelle réservation
        if "reservation" in intents:
            if not b.reservations_enabled:
                return EngineResult(t("book_disabled", lang, b), "booking_disabled", lang, True, state)
            return self._booking(ctx, n, lang, state, start=True)

        # 7. accusé de réception
        if not intents and nlp.is_ack(n):
            return EngineResult(t("ack", lang, b, seed=n), "ack", lang, True, state)

        # 8. FAQ forte
        faq, score = K.match_faq(b, n)
        if faq and score >= 4:
            return EngineResult(faq.answer, "faq", lang, True, state)

        # 9. plat cité, puis intentions simples
        items = K.find_items(b, n)
        other = [i for i in intents if i not in ("price", "menu", "greeting", "thanks")]
        if items and not other:
            return EngineResult(self._items_text(items, lang, b), "item", lang, True, state)

        core = [i for i in intents if i not in ("greeting", "thanks")]
        if "human" in core:                                  # une demande de contact humain/une plainte prime sur tout
            core = ["human"]
        if core:
            return self._answer_intents(ctx, n, lang, state, core[:2], greeting=("greeting" in intents))
        if "greeting" in intents:
            return EngineResult(self._greeting(b, lang), "greeting", lang, True, state)
        if "thanks" in intents:
            return EngineResult(t("thanks", lang, b, seed=n), "thanks", lang, True, state)

        # 10. FAQ faible
        if faq and score >= 2:
            return EngineResult(faq.answer, "faq", lang, True, state)

        # modèle gratuit (si configuré et autorisé pour ce commerce)
        if self.llm and b.llm_enabled:
            system = SYSTEM_TEMPLATE.format(facts=K.facts_for_llm(b, ctx.now), name=b.name,
                                            particle=b.particle or "ค่ะ")
            ans = sanitize(self.llm.generate(system, ctx.text), b)
            if ans:
                return EngineResult(ans, "ai", lang, True, state)

        # repli : le patron verra la question dans son rapport
        return EngineResult(t("fallback", lang, b, seed=n), "unknown", lang, False, state,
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
        return EngineResult(text, intent, lang, intent != "booking_big", new_state, actions)

    # ----- annulation d'une réservation existante
    @staticmethod
    def _res_desc(r: dict[str, Any], lang: str) -> str:
        d = K.fmt_date(date.fromisoformat(r["rdate"]), lang)
        return f"{d} {r['rtime']}" + (" น." if lang == "th" else "") + f" ({r['party_size']})"

    def _cancel_start(self, ctx: Context, lang: str, state: dict[str, Any]) -> EngineResult:
        b, mine = ctx.business, ctx.reservations
        if not mine:
            return EngineResult(t("cancel_none", lang, b), "cancel_none", lang, True, state)
        if len(mine) == 1:
            state["cancel"] = {"ids": [mine[0]["id"]], "sel": mine[0]["id"], "desc": self._res_desc(mine[0], lang)}
            return EngineResult(t("cancel_ask", lang, b, desc=state["cancel"]["desc"]), "cancel_ask", lang, True, state)
        state["cancel"] = {"ids": [r["id"] for r in mine[:5]], "sel": None}
        lines = "\n".join(f"{i}. {self._res_desc(r, lang)}" for i, r in enumerate(mine[:5], 1))
        return EngineResult(t("cancel_choose", lang, b, list=lines), "cancel_ask", lang, True, state)

    def _cancel_step(self, ctx: Context, n: str, lang: str, state: dict[str, Any]) -> EngineResult | None:
        b, c = ctx.business, dict(state["cancel"])
        by_id = {r["id"]: r for r in ctx.reservations}
        if c.get("sel") is None:                                   # choix du numéro
            digits = "".join(ch for ch in n if ch.isdigit())
            if digits and 1 <= int(digits) <= len(c["ids"]) and by_id.get(c["ids"][int(digits) - 1]):
                r = by_id[c["ids"][int(digits) - 1]]
                state["cancel"] = {**c, "sel": r["id"], "desc": self._res_desc(r, lang)}
                return EngineResult(t("cancel_ask", lang, b, desc=state["cancel"]["desc"]), "cancel_ask", lang, True, state)
            state.pop("cancel", None)                              # autre chose : on abandonne et on route normalement
            return None
        state.pop("cancel", None)
        if nlp.is_yes(n):
            if c["sel"] in by_id:
                return EngineResult(t("cancel_done", lang, b, desc=c["desc"]), "cancel_done", lang, True, state,
                                    [Action("cancel_reservation", {"id": c["sel"], "desc": c["desc"]})])
            return EngineResult(t("cancel_none", lang, b), "cancel_none", lang, True, state)
        if nlp.is_no(n):
            return EngineResult(t("cancel_keep", lang, b), "cancel_keep", lang, True, state)
        return None

    # ----- textes
    def _greeting(self, b, lang: str) -> str:
        custom = b.greeting_th if lang == "th" else b.greeting_en
        return custom.strip() or t("greeting", lang, b)

    def _items_text(self, items, lang: str, b) -> str:
        lines = []
        for it in items:
            price = K.price_text(it.price)
            head = (t("item_one", lang, b, name=K.item_name(it, lang), price=price) if price
                    else t("item_noprice", lang, b, name=K.item_name(it, lang)))
            desc = K.item_desc(it, lang)
            sold = " " + t("item_sold_out", lang, b) if not it.available else ""
            lines.append(head + sold + (f"\n{desc}" if desc and len(items) == 1 else ""))
        return "\n".join(lines)

    def _menu_reply(self, ctx: Context, n: str, lang: str) -> str:
        b = ctx.business
        if not b.menu:
            return t("menu_empty", lang, b)
        cat = K.find_category(b, n)
        if cat:
            return t("menu_header", lang, b) + "\n" + K.menu_text(b, lang, cat, t("sold_out", lang, b))
        if len(b.menu) > MENU_INLINE_LIMIT and K.categories(b):
            return t("menu_many", lang, b, cats="\n".join(f"• {c}" for c in K.categories(b)))
        return t("menu_header", lang, b) + "\n" + K.menu_text(b, lang, None, t("sold_out", lang, b))

    def _hours_reply(self, ctx: Context, n: str, lang: str) -> str:
        b, today = ctx.business, ctx.now.date()
        if not K.has_hours(b):
            return t("hours_missing", lang, b)
        out: list[str] = []
        asked = nlp.parse_date(n, today)
        if asked and asked != today:                                # « วันจันทร์เปิดไหม », « open tomorrow? »
            w = K.open_window(b, asked)
            day = K.fmt_date(asked, lang)
            out.append(t("day_open", lang, b, day=day, open=w[0].strftime("%H:%M"), close=w[1].strftime("%H:%M"))
                       if w else t("day_closed", lang, b, day=day))
        elif today.isoformat() in b.closures:
            out.append(t("closure_today", lang, b))
        elif K.is_open(b, ctx.now):
            out.append(t("hours_open", lang, b, close=K.closing_time_today(b, ctx.now) or ""))
        else:
            nxt = K.next_opening(b, ctx.now)
            out.append(t("hours_closed", lang, b, when=K.fmt_when(nxt, ctx.now, lang) if nxt else "-"))
        out.append(t("hours_full", lang, b, lines=K.hours_lines(b, lang)))
        if b.notice:
            out.append(t("notice", lang, b, notice=b.notice))
        return "\n\n".join(out)

    def _answer_intents(self, ctx: Context, n: str, lang: str, state: dict[str, Any],
                        intents: list[str], greeting: bool = False) -> EngineResult:
        b = ctx.business
        parts: list[str] = []
        actions: list[Action] = []
        handled = True
        if {"recommend", "cheapest"} & set(intents):      # « มีเมนูแนะนำไหม » : pas le menu complet en plus
            intents = [i for i in intents if i not in ("menu", "price")]
        main = intents[0]
        for intent in intents:
            if intent == "hours":
                parts.append(self._hours_reply(ctx, n, lang))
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
            elif intent == "recommend":
                feat = K.featured_items(b)
                parts.append((t("recommend_header", lang, b) + "\n" + K.items_text(feat, lang)) if feat
                             else self._menu_reply(ctx, n, lang))
            elif intent == "cheapest":
                cheap = K.cheapest_items(b)
                parts.append((t("cheapest_header", lang, b) + "\n" + K.items_text(cheap, lang)) if cheap
                             else self._menu_reply(ctx, n, lang))
            elif intent in ("menu", "price"):
                items = K.find_items(b, n)
                if items:
                    parts.append(self._items_text(items, lang, b))
                elif intent == "price" and "menu" not in intents and b.menu and self._names_something(n):
                    parts.append(t("price_unknown", lang, b) + "\n" + self._menu_reply(ctx, n, lang))
                else:
                    parts.append(self._menu_reply(ctx, n, lang))
            elif intent == "human":
                parts.append(t("human_notified" if b.owner_linked else "human_noted", lang, b))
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

    @staticmethod
    def _names_something(n: str) -> bool:
        """Le message contient-il autre chose que « ราคา / how much » ? (sinon c'est une demande générale de prix)."""
        rest = n
        for term in nlp.INTENT_TERMS["price"] + ("ของ", "อะไร", "ไหม", "หน่อย", "ค่ะ", "ครับ", "คะ", "the", "is", "of", "your"):
            rest = rest.replace(term, " ")
        return len([w for w in rest.replace("?", " ").split() if len(w) >= 2]) > 0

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
                or res.intent not in ("menu", "price", "hours", "item", "faq", "address", "recommend", "cheapest")):
            return
        res.text += "\n\n" + t("promo_ask", lang, ctx.business)
        s["promo_asked"] = True
        s["awaiting_consent"] = True
