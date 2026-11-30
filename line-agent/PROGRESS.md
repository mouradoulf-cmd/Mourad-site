# PROGRESS — LINE Agent

## ÉTAT : v1 COMPLÈTE (29 tests pytest verts, démo OK, admin testé sur mobile via Playwright, 0 erreur console)

### Fait
- Architecture (ARCHITECTURE.md), config, sécurité (signature LINE HMAC), base SQLite (clients, menu_items, faqs, customers, messages, reservations, conv_state)
- Moteur pur : nlp (thaï/anglais), knowledge, replies, booking, llm (Ollama/Groq/Together/HF), rules_engine
- Canaux : line, console ; services : conversation, crm, reports, scheduler ; routes : webhook, admin_api, super_api
- Admin web (app/static) : tableau de bord, boutique + horaires, menu, FAQ, réservations, clients + CSV, simulateur, connexion LINE
- scripts : add_client, demo_conversation, send_daily_reports ; seed démo « Baan Lamai »
- README, deploy/DEPLOY.md, render.yaml, Procfile, Dockerfile, .env.example, IDEAS.md

### Pas encore fait / à valider avec un vrai compte LINE
- Test réel contre l'API LINE (aucun compte ici) : la logique suit la doc officielle, voir README « Incertitudes »
- Test réel d'un modèle gratuit (Ollama/Groq) : seulement testé avec un faux client

### Phase 2
Chiffrer les clés LINE en base, rich menus / Flex, images entrantes, multi-utilisateurs par commerce, facturation (Stripe/PromptPay),
import du menu par photo, rappels de réservation la veille, confirmation de réservation poussée au client.

### Reprise (« continue »)
Lire ce fichier, puis choisir dans « Phase 2 » ou corriger les retours du test LINE réel. Ne rien reconstruire.
