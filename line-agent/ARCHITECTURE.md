# LINE Agent — architecture

Produit : agent IA de réponse automatique pour LINE OA (restaurants, boutiques, cliniques), Thaïlande.
Zéro coût d'API obligatoire : le moteur répond d'abord par règles (aucun modèle), puis, si configuré, par un modèle gratuit (Ollama local, Groq/Together/Hugging Face free tier).

```
line-agent/
├── README.md                  Installation, configuration LINE, lancement, ajout d'un client, limites connues
├── PROGRESS.md                État exact du chantier : fait / reste à faire / prochain fichier
├── IDEAS.md                   Idées de produits IA vendables en Thaïlande (mise à jour à chaque session)
├── ARCHITECTURE.md            Ce fichier : arborescence et rôle de chaque fichier
├── requirements.txt           Dépendances Python (fastapi, uvicorn)
├── requirements-dev.txt       + pytest, httpx (tests)
├── .env.example               Variables d'environnement (clés, modèle IA, base de données)
├── run.py                     Lance le serveur (uvicorn) avec les réglages de .env
├── Dockerfile                 Image prête pour Render/Railway/VPS
├── deploy/
│   ├── DEPLOY.md              Guide de déploiement pas cher + connexion d'un vrai compte LINE OA
│   ├── render.yaml            Déploiement Render en un clic (disque persistant pour SQLite)
│   └── Procfile               Déploiement Railway/Heroku-like
├── app/
│   ├── __init__.py
│   ├── main.py                Crée l'application FastAPI, branche les routes, démarre le planificateur
│   ├── config.py              Lit les variables d'environnement (.env) en un objet Settings
│   ├── db.py                  SQLite : schéma (clients, menu, FAQ, clients LINE, messages, réservations, état) + helpers
│   ├── security.py            Signature LINE (HMAC-SHA256), clés admin hachées, comparaison en temps constant
│   ├── seed.py                Données de démonstration (restaurant fictif) pour la démo et les tests
│   ├── engine/                MOTEUR IA — ne connaît ni LINE ni la base de données (remplaçable)
│   │   ├── __init__.py
│   │   ├── base.py            Interface ChatEngine + structures (Business, Context, EngineResult)
│   │   ├── nlp.py             Détection thaï/anglais, dates, heures (« 2 ทุ่ม »), nombre de personnes, intentions
│   │   ├── knowledge.py       Horaires (ouvert maintenant ?), menu, recherche d'un plat, FAQ, textes formatés
│   │   ├── replies.py         Tous les textes de réponse en thaï et en anglais
│   │   ├── booking.py         Machine à états de réservation (date, heure, personnes, confirmation)
│   │   ├── llm.py             Fournisseurs de modèles gratuits (Ollama, API compatible OpenAI) + garde-fous
│   │   └── rules_engine.py    Moteur par défaut : règles d'abord, modèle gratuit en secours, jamais d'invention de prix
│   ├── channels/              CANAUX — ne connaissent pas le moteur
│   │   ├── __init__.py
│   │   ├── base.py            Interface Channel + IncomingMessage
│   │   ├── line.py            LINE Messaging API : webhook, reply, push, profil
│   │   └── console.py         Canal simulé (démo sans compte LINE, tests)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── conversation.py    Orchestre : client → moteur → base de données → canal (CRM, messages, réservations)
│   │   ├── reports.py         Rapport quotidien (messages, réservations, questions fréquentes) + envoi au patron
│   │   ├── crm.py             Liste/export CSV des clients LINE, consentement promo, envoi de promos
│   │   └── scheduler.py       Tâche de fond : rapport quotidien à l'heure choisie
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── webhook.py         POST /webhook/{client} : reçoit LINE, vérifie la signature, répond
│   │   ├── admin_api.py       API d'administration du commerçant (menu, horaires, FAQ, réservations, stats, test)
│   │   └── super_api.py       API du propriétaire du SaaS : créer un client
│   └── static/
│       ├── admin.html         Interface d'administration (une page, thaï/anglais)
│       ├── admin.js           Logique de l'interface (JavaScript pur, sans build)
│       └── admin.css          Style
├── scripts/
│   ├── add_client.py          Crée un client en ligne de commande (affiche sa clé admin et son URL de webhook)
│   ├── demo_conversation.py   Démo : simule une conversation LINE complète, sans compte LINE, sans internet
│   └── send_daily_reports.py  Envoie les rapports quotidiens (cron externe si pas de planificateur)
└── tests/
    ├── test_engine.py         Moteur : intentions, horaires, réservation, prix, thaï/anglais
    ├── test_line.py           Signature LINE, analyse des événements, webhook de bout en bout
    └── test_api.py            API admin : menu, FAQ, rapports, authentification
```

Principes : (1) `engine/` est pur : `reply(contexte) -> résultat`, testable sans réseau. (2) `channels/` traduit un canal (LINE, console, demain Facebook/WhatsApp) en `IncomingMessage`. (3) `services/conversation.py` est le seul endroit qui relie les deux et écrit en base.

## Ajouts de la v2 (audit du 2026-11-30)
- `app/logging_setup.py` — journaux JSON structurés dans logs/app.log (sans texte de client).
- `app/services/queue.py` — file d'attente durable (table inbox) : anti-doublon, ordre par client, reprise après crash, repli reply→push.
- `app/services/reservations.py` — messages au client (rappel la veille, confirmation, annulation par le patron).
- `app/services/scheduler.py` — rapport du soir avec rattrapage, rappels, purge PDPA (table job_log, jamais de doublon).
- `tests/test_sched.py`, `tests/test_line.py` (file d'attente + webhook), `AUDIT.md`, `GUIDE-VENTE.md`.
