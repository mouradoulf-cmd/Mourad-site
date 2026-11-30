# LINE Agent — réceptionniste IA pour comptes officiels LINE (Thaïlande)

Répond 24h/24 en **thaï et anglais** sur LINE : horaires, adresse, menu, prix, FAQ, **réservations**, collecte des
clients (mini-CRM + consentement promo), alertes au patron, **rapport quotidien**. **Zéro coût obligatoire** : le moteur
fonctionne par règles (aucune API payante) ; un modèle gratuit (Ollama local, Groq, Together, Hugging Face) peut en option
répondre aux questions inhabituelles.

Python 3.10+ · FastAPI · SQLite · admin HTML/JS (sans build) · voir `ARCHITECTURE.md` pour le rôle de chaque fichier.

## 1. Installer
```bash
cd line-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # puis éditez (facultatif pour tester)
```

## 2. Voir la démo (aucun compte LINE requis)
```bash
python scripts/demo_conversation.py
```
Simule une cliente fictive (thaï + anglais) : question d'horaires quand c'est fermé, prix, FAQ, réservation complète,
demande d'un humain, puis le rapport du jour. Tests : `pip install -r requirements-dev.txt && pytest -q` (29 tests).

## 3. Lancer le serveur
```bash
python run.py                # http://localhost:8000  (port $PORT si défini)
```
Au premier lancement, créez un commerce (une clé admin s'affiche **une seule fois**) :
```bash
python scripts/add_client.py --slug mon-resto --name "Mon Resto" --particle ครับ --secret <LINE secret> --token <LINE token>
```
Ou le restaurant de démonstration : `python -c "from app import db; db.init_db(); from app.seed import seed_demo; print(seed_demo())"`.
Ouvrez `http://localhost:8000/admin/?c=mon-resto`, collez la clé : tableau de bord, horaires, menu, réponses (FAQ),
réservations, clients (export CSV), **simulateur** (« Try the bot ») et connexion LINE.

## 4. Brancher un vrai compte LINE
Pas à pas dans `deploy/DEPLOY.md` (secret + access token → URL `https://…/webhook/<slug>` → *Verify*). LINE exige du HTTPS public ;
en local, utilisez un tunnel (ex. `cloudflared tunnel --url http://localhost:8000` ou ngrok).

## 5. Ajouter un nouveau client (commerce)
1. `python scripts/add_client.py --slug <id> --name "<Nom>" --secret … --token …` (ou `POST /api/super/clients` avec `X-Super-Key`).
2. Donnez-lui son lien admin + sa clé ; il remplit horaires, menu et réponses (≈ 15 min), teste dans le simulateur.
3. Il met le webhook `https://votre-domaine/webhook/<id>` dans LINE Developers et lui envoie `/owner <clé>` pour recevoir alertes et rapports.
Chaque commerce a son propre webhook, ses clés LINE et ses données (isolation par `client_id`).

## 6. Comment ça répond
Ordre : STOP → réponse promo → réservation en cours → nouvelle réservation → FAQ du patron → plat cité → horaires / adresse /
téléphone / menu / prix / humain / promo → FAQ approchante → **IA gratuite (si activée)** → repli poli + signalement au patron.
Le moteur n'invente **jamais** un prix : les réponses IA contenant un prix absent du menu sont rejetées.
Réservation : date → heure → nombre → nom, avec contrôles (jour fermé, heure passée, hors horaires, > 30 personnes → un humain).
Les réservations arrivent « en attente » : le patron confirme dans l'admin (le robot n'a pas accès à un vrai planning de tables).

### IA gratuite (facultatif)
Dans `.env` : `LLM_PROVIDER=ollama` (local, `ollama pull qwen2.5:3b`) ou `groq|together|huggingface` + `LLM_API_KEY` (clé gratuite du fournisseur).

## 7. Incertitudes documentées (à vérifier avant de vendre)
- **Quotas LINE** : les réponses (*reply*) ne comptent pas dans le quota de messages, mais les *push* (rapport quotidien, alertes patron)
  y comptent. Le plan gratuit du compte officiel limite les messages envoyés par mois ; vérifiez la page tarifs LINE OA actuelle.
- **Modèles/offres gratuits** : les noms de modèles (`llama-3.1-8b-instant`, etc.), URL et limites des offres gratuites changent souvent.
  Les valeurs par défaut de `app/engine/llm.py` sont des points de départ ; fixez `LLM_MODEL` / `LLM_BASE_URL`. En cas d'échec, le robot retombe sur la réponse de repli.
- **Thaï** : l'analyse est à base de règles (heures « 2 ทุ่ม », dates bouddhistes, chiffres thaïs) : testée sur la démo, à enrichir avec les vraies conversations de chaque client (ajouter des mots-clés FAQ).
- **Hébergement gratuit** (Render free…) : disque non persistant et mise en veille → seulement pour démos.
- **Sécurité** : les clés LINE sont stockées en clair dans SQLite (chiffrement = phase 2) ; protégez le serveur et la sauvegarde. Les clés admin sont stockées hachées.
- **PDPA** : la collecte d'ID LINE + promos repose sur un consentement explicite (« รับโปร » / STOP). Informez le commerçant de ses obligations.

## 8. Licence & limites
Prototype complet mais v1 : pas de multi-utilisateurs par commerce, pas de messages riches (Flex/rich menu), pas d'images entrantes (réponse polie). Voir `PROGRESS.md` (phase 2) et `IDEAS.md`.
