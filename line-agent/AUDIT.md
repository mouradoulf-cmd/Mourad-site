# AUDIT.md — LINE Agent (audit du 2026-11-30)

Méthode : `py_compile` + `node --check` sur tous les fichiers (aucune erreur de syntaxe), `pyflakes`, `bandit`, lecture du code,
puis **50 messages réalistes/hostiles** passés au robot (`/tmp/probe.py`) et revue des cas limites (doublons, concurrence, panne IA).
Gravité : CRITIQUE = empêche/fait échouer le fonctionnement · MAJEUR = fonctionne mal ou dangereux · MINEUR = qualité.
État : `[ ]` à corriger · `[x] CORRIGÉ <date>`.

## CRITIQUES
- [x] CORRIGÉ 2026-11-30 · C7 (trouvé pendant les corrections) `nlp.normalize` : NFKC éclate la voyelle thaï « ำ » (U+0E33) → **tous les mots-clés avec ำ** (แนะนำ, เวลาทำการ, สำรองที่นั่ง, สำหรับ…) n'étaient jamais reconnus. Recomposé après NFKC. Test : `test_audit_C7_*`.
- [x] CORRIGÉ 2026-11-30 · C1 `routes/webhook.py` : endpoint `async` qui exécute du code bloquant (SQLite, appels IA jusqu'à 8 s, appels LINE) → **un seul message lent gèle tout le serveur** et peut dépasser le délai de LINE. → file d'attente durable + worker.
- [x] CORRIGÉ 2026-11-30 · C2 Aucune file d'attente : si le serveur plante pendant le traitement, le message est perdu ; si la réponse (replyToken expiré) échoue, le client n'a **jamais** de réponse. → table `inbox` durable, reprise au démarrage, repli par push.
- [x] CORRIGÉ 2026-11-30 · C3 Deux messages rapides du même client traités en parallèle → **état de conversation écrasé** (réservation perdue). → traitement sériel par client.
- [x] CORRIGÉ 2026-11-30 · C4 « Annuler ma réservation » / « ยกเลิกการจอง » **démarre une nouvelle réservation** au lieu d'annuler (testé). → intention d'annulation + action `cancel_reservation`.
- [x] CORRIGÉ 2026-11-30 · C5 Les prix/plats cités de façon courte (« ผัดไทยกี่บาท », « ส้มตำ », « ราคาเบียร์ », « กะเพราหมู ») **ne sont pas reconnus** (le nom doit être contenu en entier dans la phrase) → réponse « je ne trouve pas » alors que le plat existe. Cas le plus fréquent d'un vrai restaurant.
- [x] CORRIGÉ 2026-11-30 · C6 « do you take reservations for tonight » **non compris** (« reservations » pluriel, mots latins entiers seulement) → question de réservation traitée comme inconnue. Idem « delivery », « bookings ».

## MAJEURS
- [x] CORRIGÉ 2026-11-30 · M1 Le robot affirme « j'ai prévenu l'équipe » même quand aucun propriétaire n'est lié (affirmation fausse). → texte honnête selon `owner_linked`.
- [x] CORRIGÉ 2026-11-30 · M2 Messages « ok », « ได้ค่ะ », « 555 », emoji seul, 👍 → traités comme **inconnus + alerte au patron** (bruit permanent). → intention « accusé de réception ».
- [x] CORRIGÉ 2026-11-30 · M3 Lien propriétaire par `/owner <clé admin>` : **la clé admin circule dans l'historique LINE** (et de l'admin au chat). → code d'appairage à 6 chiffres, valable 15 min, usage unique.
- [x] CORRIGÉ 2026-11-30 · M4 Aucune protection contre le **brute-force** de la clé admin / clé super-admin.
- [x] CORRIGÉ 2026-11-30 · M5 Pas de limite de taille du webhook ni du texte (3000 caractères traités tels quels).
- [x] CORRIGÉ 2026-11-30 · M6 Anti-doublon des événements **en mémoire** : perdu au redémarrage (LINE peut redélivrer) → anti-doublon dans la base (UNIQUE).
- [x] CORRIGÉ 2026-11-30 · M7 Rapport quotidien : anti-doublon en mémoire, et **raté si le serveur est éteint à l'heure exacte** (test `now.hour == heure`). → table `report_log` + rattrapage.
- [x] CORRIGÉ 2026-11-30 · M8 « Quel jour/heure ouvre-t-on ? » : « วันจันทร์เปิดไหม » / « open on Monday? » répondent « ouvert maintenant » (réponse **fausse pour la question posée**). → réponse par jour demandé.
- [x] CORRIGÉ 2026-11-30 · M9 Pas de **jours de fermeture exceptionnels** (Songkran, vacances) → le robot annoncerait « ouvert ».
- [x] CORRIGÉ 2026-11-30 · M10 Pas de gestion de capacité ni de confirmation automatique ni de **rappel la veille** (réservation incomplète).
- [x] CORRIGÉ 2026-11-30 · M11 Appel IA : une seule source, pas de repli, **pas de disjoncteur** (IA en panne = 8 s d'attente à chaque message) ; réponse IA non filtrée sur URLs/téléphones inventés.
- [x] CORRIGÉ 2026-11-30 · M12 Prompt IA minimal : pas de ton thaï (Kreng Jai), pas de particule ค่ะ/ครับ du commerce, pas d'exemples.
- [x] CORRIGÉ 2026-11-30 · M13 Pas de journal fichier ; pas de métriques de latence ; message d'erreur interne **non journalisé** côté base.
- [x] CORRIGÉ 2026-11-30 · M14 Pas de purge des anciens messages ni de suppression d'un client (PDPA).
- [x] CORRIGÉ 2026-11-30 · M15 Pas de migration de schéma (`ALTER`) : toute évolution casserait une base existante.
- [x] CORRIGÉ 2026-11-30 · M16 En-têtes de sécurité absents sur l'admin (clickjacking, CSP, nosniff).
- [x] CORRIGÉ 2026-11-30 · M17 `seed_demo` utilise un secret LINE **connu** (`demo-secret`) → webhook forgeable si le démo est créé en production.
- [x] CORRIGÉ 2026-11-30 · M18 Admin : libellés par défaut en anglais, pas de guide de démarrage, pas d'exemples → inutilisable par un restaurateur qui ne lit pas l'anglais. Pas de bouton « plat épuisé » rapide.

## MINEURS
- [x] CORRIGÉ 2026-11-30 · m1 Imports inutilisés (pyflakes) : `FileResponse`, `time`, `datetime`, `app.config`, `tempfile`, `pytest`, `Context`.
- [x] CORRIGÉ 2026-11-30 · m2 Mémoire : `_hits` (limite de débit) grandit indéfiniment.
- [x] CORRIGÉ 2026-11-30 · m3 « Quel est le plat le moins cher / recommandé ? » non géré (réponse = simple salutation).
- [x] CORRIGÉ 2026-11-30 · m4 Réponse « inconnue » identique à chaque fois (robotique).
- [x] CORRIGÉ 2026-11-30 · m5 Rapport sans taux de réponse automatique, sans messages hors horaires (argument de vente n°1), sans heure de pointe.
- [x] CORRIGÉ 2026-11-30 · m6 Bandit B608 (SQL construit dynamiquement dans `put_profile`) : sûr (clés issues du modèle Pydantic) mais à verrouiller par liste blanche.
- [x] CORRIGÉ 2026-11-30 · m7 Bandit B310 (`urlopen`) : schémas http(s) uniquement à imposer.
- [x] CORRIGÉ 2026-11-30 · m8 Clés LINE en clair dans SQLite (chiffrement → phase 3, documenté).

## Vérifié OK (aucun défaut trouvé)
Signature LINE (secret vide refusé, comparaison en temps constant) · requêtes SQL paramétrées · échappement HTML de l'admin (XSS) ·
secrets jamais renvoyés par l'API · webhook de vérification (`events: []`) · emoji/thaï/chiffres thaï · pas de plantage sur texte hostile.

## Trouvés pendant l'audit/les corrections (tous CORRIGÉS 2026-11-30)
- [x] N1 Grammaire thaï : « ไหมค่ะ / นะค่ะ » (faux : ไหมคะ / นะคะ) et « ฉัน » (genré) dans les réponses → particules {p}/{q}, texte neutre « ทางร้าน ». Test : `test_polite_particles_follow_thai_grammar`.
- [x] N2 « I want to complain about the food » renvoyait le MENU (« food » trop générique + priorité) → demande humaine prioritaire. Test : `test_complaint_never_dumps_the_menu`.
- [x] N3 « tonight at 6 » : heure nue après « at/เวลา » non comprise → `_pick_hour`. Test : `test_bare_hour_after_at`.
- [x] N4 Webhook : un échec LINE rejouait l'événement 3× en 2 s → délai croissant (5 s, 20 s). Test : `test_audit_C2_total_failure_retries_then_dead_*`.
- [x] N5 Réservation : annulation d'une réservation d'un AUTRE client impossible (vérifié) — test `test_cancel_only_own_booking`.

## Vérification finale (2026-11-30)
- `py_compile` + `node --check` : 0 erreur · `pyflakes` : 0 avertissement · `bandit` : les 3 alertes restantes sont des faux positifs documentés (`# nosec`, listes blanches).
- 76 tests pytest verts (moteur, LINE/file d'attente, API, planificateur, migration, redémarrage) · démo sans erreur · admin testé sur téléphone (Playwright, 0 erreur console, 0 débordement).
- Test réel du serveur : webhook signé → 200 en 83 ms ; appel réel à `api.line.me` avec un faux jeton → 401 (la syntaxe de requête est acceptée jusqu'à l'authentification).
- Mode 100 % gratuit : tout passe avec `LLM_PROVIDER=none` ; aucune clé payante n'est lue nulle part.

## Reste à améliorer (phase 3)
Voir PROGRESS.md.
