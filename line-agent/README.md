# LINE Agent — réceptionniste IA pour comptes officiels LINE (Thaïlande)

Répond 24h/24 en **thaï et en anglais** sur LINE : horaires (par jour, jours fériés), adresse, menu, prix (même sur un nom partiel :
« ผัดไทย »), recommandations, FAQ du restaurant, **réservations complètes** (capacité, confirmation automatique, annulation par le
client, rappel la veille), collecte des clients LINE (mini-CRM, promo uniquement avec consentement), alertes au patron et **rapport du soir**.
**Zéro coût obligatoire** : le moteur fonctionne par règles (aucune API payante). Un modèle gratuit (Ollama local, Groq, Together,
Hugging Face — avec 2e modèle de repli et disjoncteur) peut en option répondre aux questions inhabituelles ; ses réponses sont filtrées
(aucun prix, lien ou téléphone inventé).

Python 3.10+ · FastAPI · SQLite · admin HTML/JS en **thaï** (sans build) · `ARCHITECTURE.md` = rôle de chaque fichier · `AUDIT.md` = audit et corrections.

## 1. Installer
```bash
cd line-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # facultatif pour tester
```

## 2. Voir la démo (aucun compte LINE requis)
```bash
python scripts/demo_conversation.py
```
Une cliente fictive écrit en thaï/anglais un lundi soir (restaurant fermé) : horaires de demain, prix d'un plat par nom partiel, FAQ,
recommandations, réservation, 👍, annulation, demande d'un humain, puis le rapport du soir. Tests : `pip install -r requirements-dev.txt && pytest -q` (≈ 80 tests).

## 3. Lancer le serveur
```bash
python run.py                # http://localhost:8000  (port $PORT si défini)
```
Créer un commerce (la clé admin n'apparaît qu'**une fois**) :
```bash
python scripts/add_client.py --slug mon-resto --name "Mon Resto" --particle ครับ --secret <LINE secret> --token <LINE token>
```
Restaurant de démonstration (secret LINE aléatoire) : `python -c "from app import db; db.init_db(); from app.seed import seed_demo; print(seed_demo())"`.
Ouvrez `http://localhost:8000/admin/?c=mon-resto` : **guide de démarrage** (6 étapes), tableau de bord, boutique + horaires + jours de fermeture,
menu (interrupteurs « épuisé » / « ⭐ recommandé »), réponses (FAQ, exemples à un clic, « ajouter comme réponse » depuis les questions
non comprises), réservations, clients (CSV, effacement PDPA), **« ลองคุยกับบอท »** (simulateur) et connexion LINE pas à pas. Interface thaï (bouton EN).

## 4. Brancher un vrai compte LINE
Pas à pas dans `deploy/DEPLOY.md` (secret + access token → webhook `https://…/webhook/<slug>` → *Verify*). LINE exige du HTTPS public ;
en local : `cloudflared tunnel --url http://localhost:8000` ou ngrok. Le patron relie son LINE avec un **code à 6 chiffres** (admin → Connecter LINE).

## 5. Ajouter un nouveau client
1. `python scripts/add_client.py --slug <id> --name "<Nom>" --secret … --token …` (ou `POST /api/super/clients`, en-tête `X-Super-Key`).
2. Envoyez-lui lien admin + clé ; il suit le guide de démarrage (≈ 15 min) et teste dans « ลองคุยกับบอท ».
3. Il colle le webhook dans LINE Developers et relie son LINE (code 6 chiffres) pour les alertes et rapports.
Chaque commerce a son webhook, ses clés LINE, ses données (isolation par `client_id`, testée).

## 6. Comment ça marche (fiabilité)
`LINE → webhook (signature, 200 immédiat) → file d'attente durable → worker → moteur → réponse (reply, sinon push)`.
Aucun message perdu si le serveur redémarre, doublons ignorés, un client servi dans l'ordre, IA lente sans bloquer le serveur, journaux JSON dans `logs/app.log`.
Moteur : STOP → promo → annulation → réservation en cours → changer/annuler/réserver → « ok/👍 » → FAQ → plat → recommandations → horaires (par jour) / adresse /
téléphone / menu / prix / humain → FAQ approchante → IA gratuite → repli poli + signalement au patron. Le thaï suit la grammaire (ค่ะ affirmatif, คะ pour les questions, ครับ si homme).

## 7. Comment vendre ce produit à un restaurateur
Voir **`GUIDE-VENTE.md`** (script de démo en 3 minutes, phrases en thaï, arguments, objections, prix, où trouver les premiers clients).
Résumé : « Vos clients écrivent le soir quand vous êtes fermé : le bot répond et prend la réservation, vous recevez le résumé à 21h. »
Prix de départ à tester : installation 1 000 ฿ (offerte le 1er mois) + **299 ฿/mois** (Lite) ou **590 ฿/mois** (réservations + rappels + rapport).

## 8. Incertitudes documentées (à vérifier avant de vendre)
- **Pas encore testé avec un vrai compte LINE** : le code suit la doc officielle (Messaging API : reply/push/profile/signature) et est couvert par tests simulés.
- **Quotas LINE** : les *push* (rapport du soir, rappels, alertes) comptent dans le quota du plan du compte officiel (le plan gratuit est limité) ; les *reply* sont
  prévues pour ne pas compter, mais vérifiez la page tarifs LINE OA actuelle. Un jeton `reply` expiré déclenche un `push` de repli.
- **Modèles/offres gratuits** : noms (`llama-3.1-8b-instant`…), URL et limites changent ; fixez `LLM_MODEL`/`LLM_BASE_URL`, vérifiez chez le fournisseur.
- **Thaï** : règles testées sur ~60 phrases ; chaque client ajoutera ses mots-clés FAQ ; relecture par un natif des textes de `replies.py` recommandée.
- **Hébergement gratuit** (Render free) : disque non persistant et veille → démos seulement.
- **Sécurité** : clés LINE en clair dans SQLite (chiffrement = phase 3). Clés admin hachées, anti brute-force, en-têtes CSP, signature LINE obligatoire.
- **PDPA** : consentement explicite pour les promos, effacement d'un client en un clic, purge des messages après `RETENTION_DAYS`.

## 9. Limites v2
Pas de multi-utilisateurs par commerce, ni messages riches (Flex/rich menu), ni images entrantes (réponse polie), ni paiement. Voir `PROGRESS.md` (phase 3) et `IDEAS.md`.
