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

---
## PHASE 2 — TERMINÉE (2026-11-30)

### Problèmes trouvés et corrigés
- **CRITIQUES : 7** (webhook bloquant, pas de file d'attente/perte de messages, état écrasé en concurrence, annulation = nouvelle réservation, noms de plats partiels non reconnus, pluriels anglais, voyelle thaï « ำ » cassée par NFKC)
- **MAJEURS : 18** · **MINEURS : 8** · **trouvés pendant les corrections : 5** — détail et tests dans `AUDIT.md` (tout coché CORRIGÉ).

### Améliorations apportées
1. **Qualité des réponses** : thaï grammatical (ค่ะ/คะ/ครับ, texte neutre), variantes non robotiques, recommandations ⭐ et « moins cher », horaires par jour (« วันจันทร์เปิดไหม »), jours de fermeture + annonce, « ok/👍/555 » compris, plainte → humain, textes honnêtes (« noté » vs « prévenu »). Prompt IA : ton Kreng Jai, particule du commerce, exemples, règle UNKNOWN ; **2e modèle de repli + disjoncteur** ; filtre anti-invention (prix, liens, téléphones).
2. **Robustesse** : webhook 200 immédiat, **file d'attente durable** (anti-doublon en base, ordre par client, reprise après crash, repli reply→push, reprise avec délai), verrou par client, limite de débit bornée, journaux JSON `logs/app.log` sans texte client, `/health`, migrations de schéma, en-têtes CSP, anti brute-force, taille max du webhook.
3. **Admin en thaï** (bouton EN) : guide de démarrage 6 étapes, tableau de bord lisible, interrupteurs « épuisé/⭐ », exemples de FAQ à un clic, « ajouter comme réponse » depuis les questions non comprises, simulateur avec phrases-exemples, connexion LINE pas à pas, code d'appairage à 6 chiffres.
4. **Réservation complète** : capacité par créneau + créneaux alternatifs, confirmation automatique (ou manuelle), annulation par le client, **rappel la veille**, notification client quand le patron confirme/annule, réservation téléphonique ajoutée par le patron.
5. **Statistiques** : rapport du soir (messages, % répondus seuls, **messages hors horaires répondus**, réservations/couverts, questions fréquentes, heure de pointe, non-compris).
6. **Documentation** : README refait, `GUIDE-VENTE.md` (démo 3 min, phrases thaï, objections, prix, où trouver des clients), DEPLOY (exploitation), AUDIT.md.
7. **PDPA** : effacement d'un client en un clic, purge automatique des anciens messages, consentement promo explicite.

### Test final
Démo complète OK · 76 tests verts · redémarrage simulé (clients, clés, menu, réservations, conversation en cours conservés) · fonctionne sans aucune clé payante · serveur réel : webhook signé 200 en 83 ms.

### Points restants (phase 3, par priorité)
1. **Essai avec un vrai compte LINE OA** (1 h) : valider reply/push/profile en vrai, quotas du plan, comportement du webhook en production. (Jamais testé ici : pas de compte.)
2. Relecture des textes thaï par un natif (ton, politesse) + enrichir les mots-clés avec de vraies conversations.
3. Chiffrer les clés LINE en base ; multi-utilisateurs par commerce (serveur + patron).
4. Messages riches LINE (Flex/boutons de réservation, rich menu), images entrantes (photo de menu/preuve de paiement).
5. Facturation (PromptPay/Stripe) et page de vente ; import du menu par photo ; statistiques sur 30 jours ; envoi de promos segmentées.

### Note qualité : **7,5 / 10**
Solide et testé : logique, sécurité, robustesse, admin utilisable, démo convaincante. Retenu : jamais validé contre un vrai compte LINE ni avec de vrais clients thaïs (les règles NLP ont été testées sur ~60 phrases, pas sur des milliers), textes thaï à faire relire par un natif, pas de chiffrement des clés LINE, mono-instance SQLite. Passera à 9/10 après un pilote réel d'une semaine.

### Reprise (« continue »)
Lire ce fichier + AUDIT.md puis traiter la phase 3 dans l'ordre ; ne rien reconstruire.
