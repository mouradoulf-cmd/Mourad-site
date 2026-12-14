# Projets de Mourad : mémoire de travail

Mis à jour le 19 octobre 2026. Ce fichier garde l'état de tous les projets discutés avec Claude, pour reprendre sans rien perdre. (Les documents personnels, comme l'attestation, ne sont volontairement pas gardés ici.)

## 1. NM Academy : site de vente des formations
- **Dossier :** `nm-academy/` — lien à jour : https://claude.ai/artifact/8nSXmvuVbzfwtwMEkdeBjh (privé au départ ; la page indiquait « toute personne avec le lien » à la dernière publication).
- **Formations :** Plan A (créer et vendre des sites, 100 €), Plan B (vidéo IA, 150 €), Pack A+B (200 €), coaching 1:1 (297 €), garantie 14 jours. Prix d'exemple dans `nm-academy/assets/js/config.js`.
- **Pages :** langues (`langues.html`, fond aurore), vente, formations (+ détail sites / vidéo), réalisations (galerie 3D), tarifs, contact, inscription (`paiement.html`). Trois langues : FR / EN / TH. Palette bleu et rose.
- **Honnêteté :** pas de promesse de revenus, pas de faux avis, pas de faux compte à rebours.
- **À faire :** vrais liens de paiement (`LINKS` vide), vrai numéro WhatsApp (valeur actuelle = faux `33600000000`), vrais avis/élèves, relecture du thaï par un natif, décider si `vente.html` devient la page d'entrée (`index.html` appartient à une autre session).
- Lien ajouté dans le hub « Mon espace » (branche `claude/thai-app-mnw166`, fichier `nm/assets/js/demos-data.js`).

## 2. Diagnostic pour petits commerces (Pattaya)
- **Dossier :** `diagnostic/` (notes détaillées dans `diagnostic/NOTES.md`) — modèle : https://claude.ai/artifact/T19n9QyvTCDtnhynfcCNHT
- 5 questions d'un clic, animation de réflexion (~13 s), 3 solutions avec bénéfices, **sans prix**. Carnet de visites sur le téléphone (5 touches sur le logo).
- Solutions proposées : site vitrine, fiche Google Maps, menu QR multilingue, bouton LINE/WhatsApp, page promos, réservation simple, carte de fidélité.
- **Prochaine étape :** carte de fidélité avec deux QR codes (table = menu, caisse = point), anti-triche (1 point / 12 h + écran de confirmation), puis version avec base de données et tableau de bord pour le gérant.
- Guide de visite en français (PDF, 3 pages : questions, outils, devis type) envoyé à Mourad ; version thaï puis anglaise à faire. Les prix du guide sont des estimations non vérifiées ; Mourad préfère discuter le prix en direct.

## 3. Business en Thaïlande (objectif 20 à 30 €/jour)
- Piste retenue : sites + outils sur mesure pour commerces locaux, avec abonnement mensuel de maintenance. Routine : prospecter ~10 commerces par jour.
- Plan « revenus passifs » (sites/modèles, formations, packs de prompts, contenu TikTok/YouTube) donné en conversation.
- À vérifier : permis de travail et impôts en Thaïlande, règles PDPA si on garde des numéros de téléphone.

## 4. Rappels automatiques (dans cette conversation)
- OmniRoute : tous les jours à 17h59 (Paris) — `trig_01DRZMbNW2CVtLW5kS1GgKk4`.
- Reverse engineering : 17h48, 18h08, 18h28 — `trig_01Y3Qf5UTw9qbAe9bhvbXDXN`, `trig_012zixFSfwwwwi8auhs9nmWz`, `trig_01B4P6pvvZSG8Mf22MJj5t3C`.
- Pour arrêter : demander à Claude de supprimer le rappel.

## 5. OmniRoute (passerelle d'IA)
- Installé seulement dans le conteneur temporaire de Claude (effacé en fin de session). Pour l'avoir : installer Node.js puis `npm install -g omniroute` sur le PC de Mourad.
- Il ne donne pas « 7 milliards de tokens » : il regroupe des offres gratuites d'autres services (≈1,62 milliard/mois annoncé, estimation, avec ses propres comptes). Ne remplace pas Claude Code.

- 2026-10-25 : OmniRoute installé sur le PC Windows de Mourad (Node 24.22.1, `npm install -g omniroute`). Règle de Mourad : **sites web et choses importantes = Claude Code seulement** (son abonnement Claude). OmniRoute (IA gratuites via `http://localhost:20128/v1`) seulement pour les petites tâches répétitives (traductions en masse, brouillons, chatbot simple). Ne jamais modifier la configuration normale de Claude Code ; le mode secours (limite Claude atteinte) = une fenêtre à part avec `omniroute launch` (Claude Code CLI installé par `npm install -g @anthropic-ai/claude-code`, qui ne change que cette fenêtre), réservé aux petites retouches, à relire ensuite avec Claude ; ne jamais utiliser les fournisseurs « Claude Web » par cookies (contraire aux conditions d'Anthropic). Pour un robot qui tourne 24 h/24 (rappels LINE), utiliser directement une clé d'IA gratuite dans les secrets GitHub, car OmniRoute ne tourne que quand le PC est allumé.

## 6. Autres travaux faits
- Sous-titres français d'une vidéo traduits en thaï (vidéo remontée et livrée) ; textes d'une seconde vidéo traduits en thaï (texte seulement).
- Aide au dépannage d'un PC de jeu (mémoire réglée en XMP, câbles d'alimentation à vérifier, températures à mesurer avec HWiNFO) : plantage en jeu non résolu.

## 7. Menus QR par abonnement (Thaïlande, 2026-10-25)

Offre : menu QR traduit (ไทย, English, 中文, Русский, Français, Italiano) donné gratuitement 1 mois, puis 390 ฿/mois.
- Tableau de bord privé : https://mouradoulf-cmd.github.io/Mourad-site/nm/menus.html (vert = payé, orange = à relancer, rouge = en pause, QR à imprimer, rappel WhatsApp).
- Exemple à montrer (thaï, en baht) : https://mouradoulf-cmd.github.io/Mourad-site/menus/mae-lek/ (Giulivo en euros reste en ligne mais n'est plus montré)
- Priorité de Mourad (2026-10-25) : 100 % business thaïlandais, tout en baht, prêt pour son arrivée.
- Décisions en discussion (2026-10-25, rien de changé sur le site) : seulement 2 offres, menu QR (installation gratuite, 1 mois offert, puis 390 ฿/mois) et site + menu (installation gratuite, ~790 ฿/mois, premier mois payé à la mise en ligne). Pas de fiche Google à vendre, pas d'offre à l'année (option 3 mois possible). Page à mettre à jour : nm/th/pricing.html quand Mourad dit « go ».
- Paiement : message LINE avec le QR PromptPay de sa femme (relié à son téléphone, jamais à sa carte d'identité), le client renvoie le reçu (slip). Semaine prochaine : robot LINE Official Account (Messaging API + tâche GitHub quotidienne) pour les rappels à J-7, J0 et à la mise en pause. La clé LINE va dans les secrets GitHub, jamais dans la discussion.
- À faire dès l'arrivée en Thaïlande : nouveau numéro thaï → WhatsApp Business + LINE Official Account. Mettre le numéro dans `whatsappNumber` et l'ID LINE (@…) dans `lineOA` de `nm/assets/js/contact-config.js` (branche publiée) : le formulaire de rendez-vous du site thaï (nom du commerce, adresse, prénom) envoie alors le message déjà écrit. Sans numéro, le lien QR WhatsApp ne peut pas pré-remplir. Penser aussi au numéro dans le tableau de bord des menus (`menus/abonnements.json` → rappels).
- Légal : démarrer avec l'entreprise individuelle (ทะเบียนพาณิชย์, environ 50 ฿) au nom de sa femme, qui vend, signe et encaisse. Plus tard, si ça marche : société thaïe (elle 51 %, lui 49 % et directeur) + visa mariage + permis de travail, après avis d'un avocat thaï.
- Fichiers (branche publiée `claude/thai-app-mnw166`) : `menus/abonnements.json` (date « payé jusqu'au » par restaurant, pause auto après 4 jours de retard), `menus/<slug>/menu.js` (contenu), `menus/assets/` (affichage commun).
- Quand Mourad dit « X a payé » : repousser `paidUntil` d'un mois. Nouveau restaurant : copier `menus/giulivo/`, remplir `menu.js`, ajouter une ligne dans `abonnements.json`.
- Nuit du 26 au 27/10 (carte blanche) : photos des plats de Mae Lek refaites depuis les originaux Unsplash 4000 px +
  retouche (`.claude/skills/photo-plat/grade.py`), cartes 4:5 et fiche 4:3 (`"photoHD": true`), grille 2 colonnes sur
  ordinateur, photo d'accueil en HD. Kit de vente privé pour sa femme : https://mouradoulf-cmd.github.io/Mourad-site/nm/kit.html
  (nom du resto → QR → menu d'exemple à son nom via `?shop=`, pitch 1 min, objections, prix, check-list ; TH/FR).
  Site thaï : bandeau des photos HD au-dessus des 2 offres.
- À faire : premiers vrais restaurants pendant son séjour en Thaïlande.

## Règles de travail avec Mourad
- Réponses en français, courtes, avec le lien à jour quand une page change.
- Honnêteté d'abord : dire ce qui n'est pas vérifié ; ne pas promettre de revenus.
- Quand Mourad dit « fais rien encore, on parle », ne rien construire avant son « go ».

## Skills installés (2026-10-19, vidéo « 10 repos GitHub pour Claude »)
- `hallmark` (Nutlope, MIT) : design sans look « IA ».
- `rea` (morluto, MIT) : rétro-ingénierie d'apps ; l'installation de son serveur reste à faire et à approuver (Hopper/Ghidra requis pour le natif).
- `last30days` (mvanhorn, MIT) : recherche des 30 derniers jours (Reddit, TikTok, YouTube…) ; certaines sources demandent une clé API.
- Déjà présents : ponytail, superpowers, impeccable, ui-ux-pro-max.

## NM Studio : passe de finitions (27 octobre 2026)
- Audit du site (téléphone + ordinateur) : déjà solide (page d'accueil ~2,9 Mo, aucune erreur, réponse au toucher rapide). Les conseils « promesse + contact, preuves, zones, un seul champ » étaient déjà en place depuis la passe du 16 octobre.
- Ajouts (branche `claude/thai-app-mnw166`, dossier `nm/`) : fluidité au toucher ; proposition de la version thaïe une seule fois pour les visiteurs à Bangkok avec un téléphone en anglais ; menu d'exemple v2 (filtres Végétarien / Pas épicé / Épicé / Choix du chef + bouton fixe WhatsApp et LINE) ; chevalet QR A5 à imprimer (`nm/print/chevalet-qr.html`).
- Pas fait : un « carnet » d'articles pour le référencement, de vrais avis clients (aucun inventé), vrai numéro WhatsApp / vrais liens de paiement à confirmer.
- Skills installés ce jour-là : hallmark, rea, last30days (aucun lancé pour cette passe).

## Tableau de bord des menus : 3 onglets (27 octobre 2026, soir)
- `nm/menus.html` : Clients (existant) · Chiffres (abonnés, essais, retards, abandons, revenu, visites du site) · + Nouveau client (4 photos à prendre, fiche à copier dans la discussion, étapes de chaque client sur le téléphone).
- Procédure complète pour traiter un nouveau client : voir `CLAUDE.md`, section « Procédure nouveau client menu QR ».
- Idée non faite (attend un « oui ») : compter les scans de chaque menu pour montrer au restaurant « 120 scans ce mois-ci ».


## « Mon espace » → Site web : 5 onglets (27 octobre 2026, nuit)
- Site thaï (traduit en français en premier) · Menus QR (état en direct : en ligne / à payer bientôt / hors ligne / revenu) · NM Studio (site dans toutes les langues + outils) · Démos · Modèles. Barre d'onglets collante, en-tête compact : plus besoin de tout faire défiler.
- Détails techniques dans `nm/README.md` (branche `claude/thai-app-mnw166`).

## Supports de table avec QR : offre décidée par Mourad (28 octobre 2026)
- Support en acrylique A5 vertical (Lazada, ~36 ฿ la pièce, prix promo vu le 27/10) + feuille A5 imprimée papier épais mat, **sans plastification** (le support protège déjà). Coût estimé 46 à 56 ฿ par pièce (impression = estimation à confirmer par devis dans 2 imprimeries de Pattaya).
- Offre (corrigée par Mourad) : **support avec QR à 100 ฿ la pièce ; pour 3 achetés, le 4ᵉ est offert** (4 supports = 300 ฿, bénéfice ~76 à 116 ฿ sur les 4, soit ~24 ฿ par pièce : marge faible, 120 ฿ conseillé). Le vrai revenu reste l'abonnement 390 ฿/mois.
- Avant de commander 100 : acheter 10 pièces A5 vertical, tester le scan du QR (plusieurs téléphones, soleil et pénombre).

## Paiement en ligne Thaïlande : page d'inscription (10 novembre 2026)

- Lien : https://mouradoulf-cmd.github.io/Mourad-site/nm/th/signup.html (boutons « สมัครเลย » des 2 offres du site thaï).
- Menu QR 390 : rien à payer (1er mois gratuit), message prêt sur WhatsApp/LINE. Site 790 : QR PromptPay de 790 ฿ avec le montant exact.
- **Reste à fournir par Mourad** : numéro PromptPay de sa femme (téléphone, pas la carte d'identité) + nom affiché par la banque
  → `nm/assets/js/payment-config.js` (`promptpay`, `promptpayName`) ; numéro WhatsApp thaï + LINE OA (`contact-config.js`) ;
  numéro d'enregistrement de l'activité (mentions légales). En attendant, la page dit « on vous envoie le QR » (pas de faux QR).
- Corrigé le même jour : boutons « Choisir » des pages fr/it/ar (page introuvable), anciennes offres dans le titre/données Google de la page thaïe.

## Passe « carte blanche » (11 novembre 2026)

Site thaï réordonné (offres juste après la démo du menu), barre « สมัครเลย » fixe sur téléphone, « 8 vrais sites » corrigé en
« 8 sites conçus par nous » (5 langues), menus QR utilisables sans réseau (`menus/sw.js`). Détails : `nm/README.md`.

## Menus QR en 9 langues (11 novembre 2026)

Ajout du hindi (demande de Mourad : beaucoup de touristes indiens), de l’arabe (Golfe) et de l’allemand. Mae Lek entièrement traduit,
arabe de droite à gauche. Chaque plat de Mae Lek a maintenant une photo (Unsplash, voir `menus/assets/dishes/CREDITS.md`).

## Relecture thaï + conditions de vente (12 novembre 2026)

Site thaï, menu, kit et conditions de vente relus et alignés sur les offres 390 / 790 ฿ (PromptPay, pause si impayé). Rendez-vous fermés
du 12 au 17 novembre (voyage) dans `nm/assets/js/contact-config.js` → `booking.closed` : à ajuster quand Mourad donne sa date d’arrivée.

## Premier vrai client menu QR : Steak Dek Naew (สเต็กเด็กแนว) — 19/11/2026

Menu v1 publié : https://mouradoulf-cmd.github.io/Mourad-site/menus/steak-dek-naew/ (branche `claude/thai-app-mnw166`, 52 plats, 9 langues, essai gratuit jusqu'au 19/12). Prix lus sur les photos du menu papier (écriture au stylo bleu), photos des plats = celles de son menu imprimé.
**À compléter (demander à Mourad)** : plats dont le prix est caché par un autocollant jaune (côtes de porc BBQ, poisson grillé sauce seafood, 3 riz « น้ำจิ้มแจ่ว », burgers x4 + œuf, spaghetti « ผัดขี้เมา » et sauce tomate — ces deux photos sont barrées au stylo, sans doute indisponibles, une salade au nom caché à 89 ฿) ; carte Krapao n°1–6, riz sauté n°7–10 et boissons (aucun prix sur les photos) ; à confirmer : nom latin exact, ville, contact LINE/WhatsApp, « สเต็กหมูบด » (le menu anglais écrit « Minced Beef » par erreur : on a mis porc haché), photos des riz/bols assignées par position. Aucun allergène ni description inventés. Site vitrine : 3 directions à proposer avant de construire.

**Photos (19/11)** : 41 plats sur 52 ont une vraie photo (celles de son menu imprimé, réutilisées pour les variantes de sauce). Sans photo : saba, riz poisson croustillant→photo du steak de poisson, riz saba, salades porc et poisson, sets 2, 4, 5, 6, 8, 11, 13. Mourad voulait des « super belles photos » pour chaque plat, même du web : refusé de mettre des photos web de plats différents (trompeur, droits) ; les banques gratuites accessibles ne donnaient rien de fiable. À faire : demander au patron / à la franchise les photos de ces plats, ou photos du téléphone retouchées ; option payante : illustrations IA (Higgsfield), uniquement avec le « oui » de Mourad et marquées « illustration ».

**Photos, mise à jour 19/11 (soir)** : les 52 plats ont une photo. Vraies photos du restaurant pour 40+ plats ; saba, riz saba, salade de porc, salade de poisson = photos libres Wikimedia (créditées dans la fiche et dans `menus/assets/dishes/CREDITS.md`, marquées « photo d'illustration ») ; sets 2, 4, 5, 6, 8, 11, 13 = photo du set voisin du restaurant, marquée « assortiment proche ». Pexels : création de clés API suspendue (vu 19/11) ; Unsplash bloque les robots ; Wikimedia Commons et Openverse marchent sans clé. À remplacer par les vraies photos du patron dès qu'il les envoie.

**Contact NM Studio (19/11)** : numéro thaï **+66 96 540 5754** (WhatsApp Business + LINE, donné par Mourad) remplace le lien WhatsApp QR et le +33 sur tout `nm/` ; bouton LINE = https://line.me/ti/p/vMkNZMcALE (LINE personnel, pas un Official Account : `lineOA` reste vide, donc les formulaires thaïs ouvrent encore WhatsApp). À faire : créer un LINE Official Account (@nmstudio) puis renseigner `lineOA` dans `nm/assets/js/contact-config.js`.

**Contrôle qualité site thaï (19/11)** : 0 erreur, 0 image cassée, 33 liens OK, pas de débordement (téléphone + ordinateur). Corrigé : le bouton LINE flottant gênait le contenu, maintenant empilé au-dessus de WhatsApp (grow.css). Reste : mention légale « numéro fiscal : en cours d'enregistrement » (à remplir quand Mourad a son statut), nom de domaine propre (les cartes pointent vers github.io), relecture du thaï par la femme de Mourad.

**Site démo Steak Dek Naew (19/11)** : https://mouradoulf-cmd.github.io/Mourad-site/demos/steak-dek-naew/ (thaï / anglais / français, noindex, bandeau « maquette gratuite », ses vraies photos découpées + hero composé, QR du menu). Contenu 100 % réel (prix du menu papier, aucun faux avis). Blocs « adresse/horaires » et « LINE/téléphone » volontairement marqués à compléter. Listé dans Mon espace → Démos client.

**Décision du 19/11 : plus de paiement en ligne.** Tous les boutons « s'inscrire / commander » du site NM Studio (thaï, th-fr, fr, en, it, ar) mènent à LINE (https://line.me/ti/p/vMkNZMcALE) et WhatsApp (+66 96 540 5754), ou au bloc contact : on fixe un rendez-vous, Mourad se fait payer en personne. checkout.html, success.html, account.html, cancel.html et th/signup.html redirigent vers le contact ; les bandeaux de moyens de paiement sont masqués (`[data-payment-claim]` dans grow.css) ; conditions de vente (6 pages légales) mises à jour. « Installation gratuite / 1er mois offert » retiré partout : Mourad veut une installation payée d'avance puis 390 ฿/mois, **montant de l'installation pas encore donné** : le site dit « ça se voit au rendez-vous ». Si Mourad donne un tarif, l'ajouter dans nm-offers.js (free/proof2/a_b) et sur la carte (print/carte-th.html). Le fichier de paiement (PromptPay, Stripe) reste vide et inutilisé.

**Bug langue corrigé (19/11)** : choisir « English » depuis une page FR/IT/AR/TH ouvrait nm/index.html mais la page repassait en français, car les pages anglaises (index, services, pricing, legal, start) n'avaient pas le verrou de langue `data-nm-lang-lock` des dossiers fr/it/th/ar : la préférence `nmLang` enregistrée s'imposait. Verrou ajouté en tête de ces 5 pages (NM_LANG="en"). Test complet : 6 pages × 5 langues × 2 langues de navigateur + menu QR en 9 langues (par l'écran d'accueil et par le bouton de langue), sans erreur. Toute nouvelle page à la racine /nm/ doit recevoir ce verrou.

## NM Studio en darija marocaine (27 novembre 2026)
Version marocaine du site : https://mouradoulf-cmd.github.io/Mourad-site/nm/ma/ (branche `claude/thai-app-mnw166`, dossier `nm/ma/`).
Les 5 pages sont copiées de `nm/ar/` ; les scripts tournent sur les dictionnaires arabes et `nm/assets/js/darija.js` remplace chaque phrase
arabe connue par sa version en darija (aussi « cuite » dans le HTML). Pour corriger un mot : modifier la phrase dans la table `M` de `darija.js`
ET dans le HTML de `nm/ma/`. Accueil, services, prix et démarrage en darija ; mentions légales en arabe classique. Bouton « الدارجة » ajouté
au sélecteur de langue de toutes les pages (drapeau marocain avec l'étiquette « دارجة »). Les offres affichées sont celles de la version arabe
(en euros, avec la fiche Google) : à mettre à jour si Mourad vise des clients au Maroc. À faire : relecture par un Marocain natif.

## Sabai Room — massage dans la chambre (Bew, amie de Mourad) (14 décembre 2026)
Site : https://mouradoulf-cmd.github.io/Mourad-site/sabai-room/ (branche `claude/thai-app-mnw166`, dossier `sabai-room/`).
Concept « Do not disturb » (panneau de porte 3D), 6 langues (EN, RU, ZH, KO, HI, TH), réservation WhatsApp pré-remplie anglais + thaï,
WhatsApp de Bew +66 64 014 6867. Pas de vraie photo d'elle (sa demande) : photos Unsplash d'illustration. Positionnement « massage
thérapeutique uniquement » partout. Prix proposés par Claude (Thaï 500/700/900, huile 600/850/1100, pieds 450/600, dos-cou 500/700)
dans `sabai-room/assets/js/config.js`. À confirmer avec Mourad : prix, nom, massages qu'elle fait vraiment, serviettes/huiles apportées, LINE.
