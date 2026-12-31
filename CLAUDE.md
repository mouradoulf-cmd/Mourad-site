# Repo notes

Multi-project repo of demo/showcase websites (one static site per client type).

## Giulivo — reference template for restaurant / fast-food sites

The user has explicitly asked to reuse **Giulivo** (`index.html`, `en.html`,
`de.html`, `th.html`, `assets/`) as the base style/reference for any future
restaurant or fast-food site built in this repo. When starting a new
restaurant/fast-food project, start from Giulivo's structure and adapt
rather than designing from scratch:

- Design language: dark warm palette (`--terracotta`, `--olive`, `--gold`,
  `--cream`, `--ink` in `assets/css/style.css`), `Fraunces` display serif +
  `Jost` sans-serif body, ambient glow blobs, glassmorphism navbar.
- Sections: hero, stats, story, motto, menu (with modal for full menu),
  gallery, reviews, reservation form (WhatsApp deep link), contact
  (address/hours/map), footer.
- Interactions: scroll-triggered GSAP/ScrollTrigger + Lenis smooth scroll,
  optional decorative custom cursor dot (never hide the native cursor —
  keep it additive, see git history for the bug this caused), scroll
  progress bar, mobile burger menu, language switcher (IT/EN/DE/TH,
  instant client-side switch via `assets/js/i18n.js` — one dictionary per
  language, `data-i18n*` attributes on the DOM; each `.html` file also
  ships its own language baked in for no-JS/SEO). Adding a new language
  means: a new dictionary block in `i18n.js`, a new baked `.html` file,
  the switcher link added to *all* existing language files, and a Google
  Fonts fallback in `--font-display`/`--font-body` if the script needs one
  Jost/Fraunces don't cover (see `Noto Sans Thai` for Thai).
- Plain HTML/CSS/JS, no build step — keep new restaurant sites the same way
  unless asked otherwise.
- Booking/phone CTAs use `tel:` links — always add `target="_blank"
  rel="noopener"` to them (needed for the Claude artifact demo sandbox,
  harmless on a real deployed site).

## Façadiers — reference template for company / B2B sites

The user has asked to reuse **Façadiers** (`facadiers/index.html`,
`facadiers/assets/`) as the base style/reference for any future company,
trade, or B2B/professional-services site built in this repo (as opposed to
Giulivo, which covers restaurants/fast-food). `atelier-facadiers/` is the
original React/Vite/TypeScript source this was converted from — kept only
as historical reference, not edited directly (same relationship as
`basilico-app/` to `basilico/`).

- Design language: bright corporate palette on white/off-white
  (`--navy`, `--slate`, `--teal`, `--yellow`, `--pink`, `--blue`, `--purple`
  as accent colors in `assets/css/style.css`), `Playfair Display` serif for
  emphasis (`<em>`) + `Inter` sans-serif for everything else, large radii
  (`--radius-lg/md/sm`), pill-shaped buttons.
- Sections: header with pill CTA + burger menu, hero (full-bleed photo,
  headline, single CTA), brand/logo marquee band, pillars/services grid,
  about, projects/portfolio, CTA band (phone + contact), footer.
- Plain HTML/CSS/JS, no build step — keep new company sites the same way
  unless asked otherwise.
- Phone CTAs use `tel:` links — always add `target="_blank" rel="noopener"`
  to them, same reason as Giulivo above.

When starting a new company/B2B project, start from Façadiers' structure
and adapt (new palette, new copy/photos, keep or drop sections as the
client's business needs) rather than designing from scratch.

## Noir — reference template for hair salon / beauty sites

The user has asked to reuse **Noir** (`noir/index.html`, `noir/assets/`) as
the base style/reference for any future hair salon, barbershop, or beauty
site built in this repo (as opposed to Giulivo for restaurants and
Façadiers for B2B). Rebuilt as a premium site with real photography
(Unsplash License, sources in `noir/README.md`); the studio, team names,
reviews and phone number are demo content to swap per client.

- Design language: near-black warm palette (`--ink`, `--cream`, `--bronze`
  in `assets/css/style.css`), `Bodoni Moda` (italic for emphasis) +
  `Manrope`, both self-hosted variable woff2 in `assets/fonts/` (small serif
  headings pin `font-variation-settings: "opsz" 14` so hairlines stay
  sturdy). Editorial/fashion-magazine feel.
- Sections: intro curtain (once per session), full-bleed photo hero with
  live Bangkok-time "open now" status, marquee, studio + count-up stats,
  services menu (ARIA tabs, photo per category), ritual steps, lookbook
  bento (explicit `grid-template-areas`, no holes) + lightbox, team,
  reviews carousel, booking (service → stylist → calendar → time slots →
  WhatsApp message; mobile shows a compact recap instead of the summary
  card), FAQ, contact (hours with today highlighted, map), final CTA.
- The bento/lightbox and the calendar+slots are vanilla ports of 21st.dev
  patterns ("Interactive Bento Gallery", "Preset Time Selection Calendar").
- i18n EN/FR/TH in `assets/js/i18n.js`: English is baked into the HTML and
  captured from the DOM, so only FR/TH dictionaries exist; strings built
  in JS live in its `UI` table (all three languages). Prices follow the
  language (`CURRENCY`/`PRICES` in `i18n.js`: EN → USD, FR → EUR, TH → THB,
  hand-rounded, not live-converted); menu prices carry `data-price="key"`,
  and a "guide price, paid in baht" note shows outside THB.
- Interactions: vanilla JS only (no GSAP/Lenis). Reveals only hide content
  after IntersectionObserver is confirmed (`html.reveal-ready`); clip
  reveals put the `clip-path` on the inner `<picture>`, never on the
  observed element (a fully clipped element never intersects).
- Plain HTML/CSS/JS, no build step, same as the other templates.
- Booking/phone CTAs use `tel:`/`wa.me` links — always add
  `target="_blank" rel="noopener"` to them, same reason as above.

## Neon Tiger — reference template for bars / pubs / nightlife

The user asked for a festive Pattaya bar site (pool, beer, parties);
**Neon Tiger** (`neon-tiger/`) is the reference for future bar, pub or
nightlife sites. Photos: Unsplash + CC0 pool shots (sources in
`neon-tiger/README.md`); bar name, events, prices and reviews are demo.

- Design language: night palette (`--night`, neon `--pink`/`--cyan`/
  `--violet`, `--amber` for beer and happy hour, `--green` for pool) with
  text-shadow neon glows (`.glow`, `.glow--amber`, `.glow--green`);
  `--pink-btn` is the darker pink used under white text (AA contrast).
  Fonts self-hosted: `Unbounded` (display, uppercase), `Monoton` (neon
  sign logo), `Manrope` (body).
- Sections: neon-sign intro, hero slideshow + live panel (open status,
  happy-hour countdown, tonight's event — Bangkok time, a night after
  midnight still counts as the previous evening), tilted marquee, the bar,
  weekly events tabs (today highlighted), drinks tabs with happy-hour
  prices switching live, colour-changing signature cocktail, pool (free
  tables, hall of fame), bento gallery + lightbox, reviews, booking
  (night → time → people → spot → WhatsApp, ticket-style summary), FAQ,
  find us with a Thai address card for taxi drivers, final CTA.
- EN/FR/TH/RU in `assets/js/i18n.js` (English baked into the HTML). Prices
  are stored in baht and shown as EN → USD, FR → EUR, TH/RU → THB.
- The site does not market staff as an attraction: the team is presented
  as a friendly crew (keeps it usable for Google/Meta ads).
- Plain HTML/CSS/JS, no build step; `tel:`/`wa.me` links keep
  `target="_blank" rel="noopener"`.

## Malee — reference for massage / spa / wellness (`v6-thai-spa/`)

Premium rebuild (folder name kept because NM Studio links to it). Jungle
green + ivory + gold, Cormorant Garamond + Inter Tight self-hosted,
vanilla JS like Noir/Neon Tiger (`MLI18n`, EN baked + FR/TH/RU, baht →
USD/EUR/THB). Treatment cards with duration pills, a mood recommender, a
gift-card builder and a WhatsApp booking flow. Photos are Unsplash (IDs in
its README); business details are fictional demo content.

## Mae Lek — reference for street food / casual eateries (`street-food/`)

Simple but polished: paper + chili + turmeric "sticker" cards (hard ink
shadow), Rubik + Manrope + Caveat. Filterable 15-dish menu, takeaway bag →
WhatsApp order drawer, spice meter, nightly chalkboard special, phrase cards
to show the cook. `SFI18n` EN/FR/TH/RU, baht → USD/EUR/THB. Careful: i18n
rewrites the text of every `[data-price]`, so containers use `data-thb`.

## Ride Siam — reference for rentals / premium services (`scooter/`)

Premium scooter rental: graphite + off-white + tangerine, Geologica +
Inter. Fleet cards carry `data-day/-week/-month/-deposit`; a period toggle
switches displayed prices. Booking builder with a vanilla range calendar
(2 months desktop / 1 mobile), tiered pricing (7+ days weekly, 28+ monthly),
extras, delivery and a WhatsApp request; `RSI18n` EN/FR/TH/RU.

## ÔBlanc — café-restaurant demo for a real business (`oblanc/`)

Built for a real café in Mohammédia (Morocco) on the Neon Tiger structure,
recoloured to its identity (white + navy + blue neon sign, gold prices),
Fraunces + Manrope. Real address, phone, hours, Google rating and menu
prices (from menu photos); real photos from its Google listing. FR baked +
EN/AR (RTL) via `OBI18n` in `assets/js/i18n.js`. Details in `oblanc/README.md`.

## NM Studio — the studio's own site (`nm/`)

Plain HTML/CSS/JS, no build step. v4 "Night future, touch of gold"
(user-approved plan, full restructure): night `#07060c`, violet `#7b61ff` →
blue `#4f7bff` light, gold `#e6c27a` details, one stylesheet
`assets/css/site.css`. Satoshi (display) + Fraunces italic gold key word +
Inter, self-hosted. Home order: 50/50 hero « Be found. Be chosen. » (MacBook
+ iPhone cycling the 7 live demos, gold dust, orb), key figures + sectors
marquee, the 7 demos in device mockups (live preview `.pv`), 4 offers +
morphing dialog `.om`, why us (3 photos), how it works (3 steps), FAQ (8),
« Ready to be visible? » giant WhatsApp finale, footer. No testimonials
until real ones exist. Every logo must be the real brand mark (Simple Icons
paths, official Google G, PromptPay image in `assets/img/logos/`); footer
social icons stay hidden until `social` links are filled in
`offers-config.js`. Other pages: `services.html`, `pricing.html` (care plan
Monthly/Yearly toggle, comparison table), `checkout.html`, `success.html`,
`cancel.html`, `account.html`, `legal.html`. `nm/README.md` documents
everything (Stripe setup, going live).

- Offers/prices: `assets/js/offers-config.js` (`NM_OFFERS` + `NMPrice`):
  Google ฿990, QR ฿1,990, Complete ฿4,990, Ultimate ฿9,990 one-time; optional
  care plan 0/290/590/1,490 ฿/month, yearly = 10 months. Baht is always the
  real price; `data-thb` renders it, `data-approx` shows ≈ €/DH.
  `videos` slots for the 4 offer videos (animated SVG `offer-icons.js` until
  then — CSS animations override SVG `transform` attributes, so animate
  inner elements, never ones carrying `transform="…"`).
- i18n EN/FR/IT/TH/AR (RTL): original strings in `assets/js/i18n.js`, new
  ones in `assets/js/nm-dict.js` (merged via `NM_EXTRA_DICT`, loaded before
  i18n.js), checkout ones in `checkout-i18n.js` (merges too). Every new
  string needs all five languages.
- Payments stay static: Stripe Payment Links per offer / offer+care
  (`payment-config.js`: `google…ultimate`, `qr_monthly…ultimate_yearly`,
  `portal` = customer-portal login link), redirect to `success.html`;
  PromptPay QR generated client-side; anything empty falls back to WhatsApp.
  Never add card-number fields. Thai visitors get the Thai QR flow (order
  ref, 15-min validity, save-as-image, slip upload → WhatsApp);
  `checkout.html?demo=1` previews it with a sample QR.
- Pages share partials generated by an authoring script (not in the repo):
  when editing header/footer/offer cards, update every page.
- GSAP gotcha: elements with a CSS `transition: transform` must use
  `fromTo` + `clearProps` (and `transition:none` during the tween), or GSAP
  reads a mid-transition value as the resting state and cards stay offset.
- QR codes are always real (`nm-qr.js` → SVG modules, `data-qr`); never
  draw a fake QR. Motion lives in `main.js` (GSAP), `home.js` (home only:
  dust, hero device carousel, tilt) and `fx.js` (cursor trail, ripple,
  marquee speed, count-up).
- Showcase screenshots in `nm/assets/img/work/` are captured from the live
  demos with Playwright (1280×800 and 390×780 @1.5 → jpg + webp + 360w).
  Deployed via the `claude/thai-app-mnw166` branch (GitHub Pages source).
- The user wants the live link sent at the end of every finished change:
  https://mouradoulf-cmd.github.io/Mourad-site/nm/ (plus the page changed).

## Open Edit CLI — video creation/editing tool

The user has asked to have `@veedstudio/openedit-cli` (https://github.com/veedstudio/open-edit)
available for video tasks (promo/demo videos for client sites, social content)
across all sessions in this repo. Run it via `npx @veedstudio/openedit-cli
<command>` — no persistent install needed, npx fetches it on demand.

**Free-plan only — do not spend paid credits without explicit user confirmation
for that specific run:**

- Safe/free: `transcribe` (default WhisperX, local, no login needed),
  `whisper`, `prep`, `synth-timings`, `background-removal` (default free VEED
  route — never add `--fast`, which bills a fal key), `install-ffmpeg`,
  `install-whisperx`, `install-engine`, `content-root`, `engine-path`, `lint`,
  `wcag-pass`, `design-gate`, `probe-qa`, `scoped-edit`, `brand`,
  `expect-windows`, `mux-audio`, `mix-audio`, `token`.
- Never run without asking first (each spends real money/credits):
  `generate` / `generate-set` (AI Playground + TTS credits), `lipsync`
  (always fal-billed), `background-removal --fast` (fal-billed),
  `transcribe --provider veed` (spends VEED transcription credits).
- `login` opens a VEED OAuth browser flow — only needed for the free
  `background-removal` route (to host the file) or if the user explicitly
  wants a paid feature.

## SOCAP Paysage — reference for landscaping / trades sites (`socap-paysage/`)

Demo redesign of a real landscaper (socap-paysage.com) after the user rejected a low-poly 3D version as "basic/fake". v3 = cinematic + futuristic. Plain HTML/CSS/JS, no build. Dark forest night + mint/lime + amber, Unbounded + Manrope + Bodoni Moda italic (self-hosted). Pieces to reuse: animated SVG logo + loader, raw-WebGL liquid-wipe hero slideshow (`assets/js/hero.js`, day→dusk→night, fallback crossfade), word-scrub manifesto, plan→photo scan scrub with callouts (OpenCV Canny blueprints `bp-*.webp`), services explorer, horizontal pinned gallery, 3D radar map with real projection.
**Imagery is hybrid**: atmosphere/hero/services/manifesto images are royalty-free stock (Pexels, labelled "Photo d'illustration"/"Inspiration"); only the Réalisations section uses the client's real photos (pill "Photo SOCAP"). Never present stock as the client's work; swap stock for client photos before launch. Form needs `CONFIG.email` in `site.js`. Launch steps in `LANCEMENT.md`.
v3.1 adds a *Studio d'ambiance* configurator (`#studio`, `assets/js/studio.js`: style + day/night + wishes → pre-filled contact message), stock photos `st-*.webp`. On touch/≤900px: no Lenis, no WebGL, crossfades, `*-m.webp` image variants (class `lite` on `<html>`).

## Organisation des discussions (règle pour toutes les sessions)

Mourad travaille dans plusieurs discussions Claude en parallèle. Tableau de bord privé :
`nm/organisation.html` (données : `nm/assets/js/discussions-data.js`, lien aussi dans Mon espace).
Quand une discussion termine une étape importante ou attend une action de Mourad, elle met à jour
SA fiche dans `window.DISC` (etat cours/attente/pause/fini, maj, fait, attend, liens) et, si besoin,
`window.DISC_TODO`, puis `DISC_UPDATED` = date du jour, sur la branche publiée `claude/thai-app-mnw166`.
Un nouveau sujet = une nouvelle discussion avec un nom clair. Les liens publiés vont aussi dans
`nm/assets/js/demos-data.js` (Mon espace), dans le bon espace (site / video / formation).

## Skills partagés entre toutes les discussions

Mourad veut que chaque skill installé soit disponible dans toutes ses discussions. Installer un skill =
le mettre dans `.claude/skills/<nom>/` (jamais d'installation globale hors du dépôt), puis le copier
aussi sur la branche par défaut `claude/modern-professional-websites-0cetce` (où démarrent les nouvelles
discussions) et sur `claude/thai-app-mnw166`, en ajout seulement (ne rien écraser ni supprimer).
Une discussion déjà ouverte ne voit les nouveaux skills qu'au prochain démarrage.

## Chaque nouveau skill améliore NM Studio (demandé par Mourad)

Tous les 3 à 5 nouveaux skills installés (ou quand des skills ont été ajoutés depuis la dernière passe),
faire une « passe d'amélioration » du site NM Studio (`nm/`), carte blanche, sans attendre que Mourad le
demande : utiliser les nouveaux skills pour améliorer fluidité, performance, finitions visuelles,
accessibilité et SEO. Garder la structure, le style, les textes de vente et les prix (sauf demande
explicite). Tester ordinateur + téléphone dans les 5 langues, publier sur `claude/thai-app-mnw166`, puis
envoyer à Mourad un court rapport : ce qui a changé, le lien, et ton avis sur ce qui reste à améliorer.
Noter la date et les skills utilisés dans `nm/README.md` (section « Passes d'amélioration »).
Les gros changements (nouvelle section, refonte, offres) : proposer d'abord — Mourad a refusé une section
« essai en direct » qui donnait l'impression que le travail se fait en une minute.

## Méthode « parfait du premier coup » pour chaque nouveau site (demandé par Mourad)

Mourad veut un site réussi dès la première version : seulement de petites retouches ensuite.
NIVEAU PAR DÉFAUT = MAXIMUM : une simple demande « fais-moi un site » vaut demande premium, niveau agence à
100 000 € (direction artistique, concept signature, finitions, fluidité, contrôle qualité). Mourad ne doit
jamais avoir à écrire un prompt « premium / pro / au max » pour l'obtenir, ni demander une deuxième passe pour
que ce soit beau. Ne jamais livrer une version « basique » à améliorer plus tard.
1. Brief en 5 questions max avant de coder, uniquement si l'info manque : activité et ville, clients visés,
   ce qui doit donner envie (l'émotion), contenus réels disponibles (photos, menu, logo, textes), action
   principale (réserver, appeler, WhatsApp, commander). Sinon partir de ce que Mourad a envoyé.
2. Étudier le site actuel du client s'il existe + 3 à 5 sites de référence du secteur (Awwwards, Godly).
3. Montrer 3 directions artistiques très différentes (planche : couleurs, typos, style photo, idée de
   mouvement signature) et laisser Mourad choisir AVANT de construire.
4. Un concept signature par site, pas une accumulation d'effets ; structure adaptée au métier (pas toujours
   le même squelette). Textes avec une vraie voix, contenu réel du client en priorité, jamais de faux avis.
5. Contrôle qualité avant de montrer : téléphone + ordinateur, fluidité (défilement natif sur tactile),
   chaque lien et bouton, chaque langue, lisibilité, captures d'écran relues avec un œil critique
   (skills de design : impeccable, high-end-visual-design, design-taste-frontend, modern-web-guidance).
6. Livrer avec le lien, ce qui a été fait, et ce qui reste à fournir par le client.

## Méthode « le téléphone doit sonner » — conversion pour sites de métier/commerce (vidéo étudiée à la demande de Mourad)

Tirée d'une vidéo TikTok « Si demain je devais créer un site de plombier »
que Mourad a demandé d'apprendre et d'appliquer **à chaque futur site client**
(artisans, commerces, restaurants, spas, services). Le but d'un site client
n'est pas d'être joli, c'est **que le client appelle / écrive / réserve**.
Cela complète la méthode « parfait du premier coup » (le waouh reste, mais au
service de la conversion). Checklist à appliquer et à vérifier avant livraison :

1. **Hero = une promesse en une phrase + le contact tout de suite.** Pas de
   « Bienvenue sur notre site ». Promesse concrète (ex. « Réparer vite,
   installer pour longtemps »), numéro / bouton WhatsApp-LINE visible sans
   scroller, + un bouton « urgence » / action directe si le métier s'y prête.
   Quelqu'un de pressé ne lit pas : il appelle.
2. **Des preuves, pas des adjectifs.** Remplacer « professionnels et
   réactifs » par des chiffres réels : année de création, nombre d'employés,
   taux de réussite, délai moyen, nombre de clients/avis Google. Jamais de
   chiffres inventés : demander au client ou les marquer « à compléter ».
3. **3 services, pas 15.** Chacun avec une vraie photo + une ligne de bénéfice
   concret (« Un plombier chez vous en 45 minutes »). Le visiteur trouve sa
   case en 2 secondes.
4. **Chaque peur du client devient un engagement.** Section « Peur de… ? →
   promesse » : attendre → délai moyen ; se faire arnaquer → prix fixe annoncé
   avant ; que ça lâche → garantie/certification. Adapter au métier
   (restaurant : attente, prix, propreté ; spa : hygiène, prix cachés, etc.).
5. **Bandeau des zones/quartiers desservis** (ex. Pattaya, Jomtien, Naklua…) :
   le client « se voit dedans » et c'est du SEO local gratuit.
6. **Carnet / conseils / réalisations** : vrais chantiers et vrais cas avec
   des titres précis (« Réparer un robinet qui goutte ») → montre l'expertise
   et ramène du trafic Google sur des recherches précises.
7. **Pour ceux qui n'osent pas appeler : un seul champ.** « Ton numéro, on te
   rappelle en 10 min » (ou un bouton WhatsApp/LINE pré-rempli). Jamais de
   formulaire à 8 cases. Moins de friction = plus de demandes.
8. **Le contact reste visible jusqu'en bas** : bouton flottant / barre
   collante sur mobile + gros numéro en finale. Tous les liens `tel:`/`wa.me`
   gardent `target="_blank" rel="noopener"`.

Le format de la vidéo elle-même est aussi un modèle pour la pub TikTok de
NM Studio : 90 s verticales, fond sombre, titre court en haut (« Une phrase.
Un numéro. »), maquette du site qui défile au centre avec zooms sur l'élément
dont on parle, sous-titres mot à mot avec le mot clé surligné, appel final
« Écris SITE en commentaire ». Pour un « site de [métier] que je ferais »,
reprendre ce déroulé, en thaï/français selon la cible.

## OpenMontage — production vidéo (installé à la demande de Mourad)

Skill partagé `.claude/skills/openmontage/` : outil open source de production vidéo par agent
(github.com/calesthio/OpenMontage) pour les pubs TikTok/Reels, vidéos de démo des sites clients,
explainers, sous-titres, doublage. C'est un projet complet sous licence **AGPL-3.0** : on le clone
à la demande dans `/tmp/claude-0/openmontage` (`make setup`, ~3-5 min), on l'utilise comme outil,
et seules les vidéos finales reviennent dans le dépôt (jamais son code). Gratuit par défaut : aucun
fournisseur payant sans le « oui » de Mourad pour ce rendu précis ; pas de face swap ni de clone de
voix/visage d'une vraie personne sans son accord. Détails dans le SKILL.md.

## Skills « 5 skills pour marques » (post TikTok envoyé par Mourad, 2026-10-16)

- **n8n** (`n8n-*`, `using-n8n-mcp-skills`, MIT, czlonkowski) : construire des automatisations n8n
  (ex. demande du site → WhatsApp/LINE de Mourad + Google Sheet, rappel de suivi client). Il faut une
  instance n8n (auto-hébergée gratuite ou n8n Cloud payant) : demander avant de créer un compte payant.
  Jamais d'envoi de messages en masse non sollicités.
- **Higgsfield** (`higgsfield-product-photoshoot`, `higgsfield-generate`, MIT) : photos produit 4K et
  visuels/vidéos IA. **Payant** (compte Higgsfield + crédits, `higgsfield auth login` fait par Mourad
  lui-même) : annoncer le coût et attendre son « oui » pour chaque génération. Images IA = « illustration »,
  jamais présentées comme de vraies photos du client.
- **Brand brain** (`brand-brain`, écrit pour NM Studio) : un dossier `clients/<slug>/brain.md` avec les
  vrais faits du client (infos, menu, avis Google, photos et leur origine, concurrents) avant tout site,
  pub ou vidéo. Seulement des infos publiques dans le dépôt (il est publié).
- **UGC** : déjà couvert par `ugc-ad-scripts` + `influencer-marketing`. **Pub Meta** : `facebook-ads`
  (MIT, Rebecca Rae Barton) en plus de `ads` / `ad-creative` ; `marketing-council` pour l'avis « façon Seth Godin ».

## Giulivo v2 — refonte premium (`giulivo/`, 2026-10-20)

Version « restaurant à 100 000 € » demandée par Mourad (carte blanche, mêmes couleurs) : nuit toscane,
vraie carte du restaurant (5 pages transcrites) en feuilles de papier 3D qui se tournent, héros WebGL où la
nuit tombe sur la vraie terrasse et les vraies lanternes s'allument, logo vectorisé depuis le menu, « roue » 3D
de toutes les vraies photos de plats juste après le héros, réservation → WhatsApp. Contenu réel uniquement
(détails dans `giulivo/README.md`). Validé par Mourad (2026-10-21) : c'est le Giulivo montré dans NM Studio
(liens, aperçu, captures) ; l'ancien reste à la racine seulement pour l'historique. Nouvelle référence de qualité
pour les sites de restaurant (textes « grande maison », vouvoiement, faits réels uniquement).

**Goût de Mourad (2026-10-20)** : il n'aime pas les objets 3D décoratifs comme le logo extrudé en laiton —
ne plus en faire. Il veut les **photos des plats mises en avant** (grandes, en premier), avec des
animations 3D qui servent les photos (ex. la roue des plats), pas des objets 3D à côté.

## find-skills : à utiliser à chaque nouvelle tâche (demandé par Mourad, 2026-11-11)

Avant de commencer une tâche (site, vidéo, pub, automatisation, outil…), utiliser le skill `find-skills`
pour vérifier s'il existe déjà un skill adapté : d'abord parmi ceux installés dans `.claude/skills/`, puis dans
l'écosystème (`npx skills find <mot-clé>`). S'il y en a un de pertinent, l'utiliser. Un skill trouvé hors du dépôt
ne s'installe qu'avec la règle « Skills partagés » ci-dessus (dossier du dépôt, copie sur les deux branches,
jamais global) et après avoir regardé son contenu. Si rien ne convient, continuer normalement. Ne pas ralentir
Mourad : une ligne en fin de réponse suffit pour dire quel skill a servi.


## Menu QR « Premium » — le modèle pour TOUS les futurs menus (décidé par Mourad, 2026-11-24)

Mourad a validé le menu de **Fisherman's Garden** (`menus/fishermans-garden/`, vrai resto, 200 plats) et celui de **Mae Lek**
(`menus/mae-lek/`, démo) : **chaque nouveau menu QR se construit à partir de ce modèle, toujours**, jamais depuis un ancien menu
(giulivo, steak-dek-naew, thai-seafood = anciens). Cela **remplace l'étape 2** de la procédure « nouveau client menu QR » ci-dessus
(copier `menus/fishermans-garden/` au lieu de `menus/mae-lek/`).
- Contenu du modèle : 20 langues avec drapeaux (th en zh zt ru ko ja hi ms id lo de fr it vi km fil ar he es), écran d'ouverture compact
  (un bouton + pastille drapeau en haut à droite → feuille de tous les drapeaux avec les noms), cartes de plats à grande photo (prix + bouton
  d'ajout sur la photo, quantité − 2 +, panier animé), onglets de catégories avec photo et indicateur glissant, vue grille/large, vitrine 3D
  automatique, recherche, filtres piment/régime, plats épuisés, allergènes, photo d'ouverture WebGL, 7 identités (`?styles=1` = mode vente).
  Prix en baht uniquement (plus de conversion de devises). Bouton « Style » invisible pour les clients du resto.
- **Mode d'emploi complet : `menus/NOUVEAU-MENU.md`** (branche publiée `claude/thai-app-mnw166`) + `menus/PLUS.md` + scripts
  `menus/tools/prep-images.py` (fabrique les photos -m/-t/-sc) et `menus/tools/qa/*.js` (contrôles onglets, 20 langues, a11y, 404, perf).
- Règles : contenu réel seulement (jamais de plats/prix/photos/horaires inventés) ; traductions faites par Claude = à faire relire par un natif ;
  avant de montrer : tester téléphone + ordinateur en fr/th/ar, zéro erreur, zéro 404, zéro débordement, onglet = catégorie à l'écran.
- Piège connu : l'indicateur des onglets doit être le DERNIER enfant du `<nav id="tabs">` (le moteur adresse les boutons par index).

- **Atelier (2026-11-25)** : `plus.atelier:true` = composition éditoriale (planches 4:5, nom sur la photo, prix en cachet, arche tous les 3 plats, 3D `depth`) — vitrine : Mae Lek (`menus/NOUVEAU-MENU.md`).

## Photos : CHAQUE plat a sa photo, belle (exigence de Mourad, 2026-11-24)

Tout menu QR livré doit avoir une photo sur **chaque** plat/boisson, de qualité « magazine » — jamais des cartes sans photo.
Ordre de préférence : 1) les vraies photos du restaurant (fichiers d'origine > photos du menu papier) ; 2) visuels générés par
IA du plat exact (Higgsfield / autre — payant : annoncer le coût et attendre le « oui » de Mourad, il se connecte lui-même),
affichés comme « illustration » (le menu porte la mention `footnote`) ; 3) photo libre (Openverse/Wikimedia) seulement si elle montre
vraiment le même plat/la même marque et est belle — **jamais une photo d'un autre plat pour boucher un trou** (test du 24/11 :
la recherche libre renvoie des fleurs pour « blue hawaii », des marchés pour « som tam » : inutilisable en masse).
Donc dès la fiche client : demander les photos d'origine ou préparer la liste des visuels à générer (`menus/<slug>/PHOTOS-A-FAIRE.md`)
et demander le feu vert pour le coût AVANT de livrer. Les menus d'Android/Chrome traduisent la page : `translate="no"` + meta notranslate sont déjà dans le modèle.

## QR Business AI Agent (2026-11-25)
`qr-agent/` (branche publiée) : logiciel de prospection/CRM/emails/démos de menus QR (Node+Fastify+PGlite/PostgreSQL, React+Tailwind). Règles inviolables : validation humaine d'abord, aucun email deviné, désinscription immédiate, pays « accord préalable » (DE) bloqués, démos = « prototype non officiel », aucune donnée inventée. Ne jamais mettre `EMAIL_LIVE=true` ni activer l'envoi automatique sans accord explicite de Mourad. Détails : `qr-agent/README.md`.

## RÈGLE PERMANENTE (Mourad, 2026-11-26) : chaque plat a une SUPERBE photo trouvée sur le net, sans qu'il ait à le demander
Pour tout menu QR (démo ou client), si les photos d'origine sont floues/grainées/absentes : chercher sur le web (Wikimedia Commons en priorité, licence libre,
fichiers ≥ 1600 px, titre correspondant au plat exact) une photo nette et belle pour CHAQUE plat et boisson, relue à l'œil, créditée dans `CREDITS.md`,
mention « photos d'illustration » dans le `footnote`. Le héros doit être une photo magnifique (pas une photo de téléphone moyenne). Ne jamais attendre
que Mourad le redemande ; viser l'effet « choqué » quand il montre le menu au restaurateur. Jamais la photo d'un autre plat pour boucher un trou : si rien de beau
ne correspond, chercher davantage (autres noms, autres requêtes) plutôt que de livrer flou.

## Radar Menus QR — prospection mondiale (2026-11-27, priorité n°1 de Mourad)
`prospection/` : moteur Python sans dépendance (OpenStreetMap/Overpass via miroir maps.mail.ru + pages publiques des restaurants), score /100 explicable, messages en 14 langues, tableau de bord = artifact privé (base `db` : collections `prospects`, `runs`, `index/known`). Objectif : ≥ 1 prospect **qualifié** par jour, jamais fabriqué ; rien n'est envoyé sans Mourad ; email à froid interdit en Allemagne/Autriche ; « stop » = jamais recontacter. Les prospects ne vont **pas** dans le dépôt (public). Tâche quotidienne cloud (18h47 Thaïlande), texte dans `prospection/DAILY.md`. Détails : `prospection/README.md`.

## Avant de proposer un prospect : toujours vérifier (demandé par Mourad, 2026-11-30)
Mourad a reçu plusieurs fois des restaurants qu'il avait déjà contactés, et personne ne répond. Avant tout nouveau prospect :
lire `prospection/CONTACTES.md` (registre « déjà contacté »), `clients/`, les statuts du tableau de bord et `known.txt`, et vérifier
que le canal existe vraiment (bouton/lien WhatsApp ou LINE publié par le restaurant ; un mobile seul = non vérifié, à dire).
Claude n'envoie rien et ne voit pas les réponses : demander à Mourad ce qu'il a déjà contacté en cas de doute, puis mettre à jour le registre.
Pour la Thaïlande, la vente en personne (Jomtien/Pattaya, il habite à côté) marche mieux qu'un message à froid : toujours la proposer en premier.
Nouveaux menus : la langue du pays du restaurant en PREMIER (réglage `forceDefaultLang:true`, `defaultLang` = langue locale, langue locale en tête de `langs`) ; déjà dans le moteur `menus/assets/menu.js`.

## Démarchage : signer NM Studio, jamais le prénom (demandé par Mourad, 2026-12-31)
Pour chaque site proposé à un client : le lien envoyé porte le **nom du restaurant** (jamais l'adresse `mouradoulf-cmd.github.io`), et le message
est signé **NM Studio** (jamais « Mourad », ni son nom, ni où il habite). Ton du message : « NM Studio, des sites pas chers mais de grande qualité ».
Ne jamais envoyer depuis une adresse email qui affiche son nom. Vérifier aussi les balises de partage (`og:image`, `canonical`) et le pied de page.
La page reste marquée « maquette non officielle » et `noindex` tant que le client n'a pas dit oui.
Adresse (créée le 2026-12-31) : organisation GitHub `Nmstudio-website`, dépôt `nmstudio-website.github.io` (branche `main`, publié tout seul) = un dossier par client → `https://nmstudio-website.github.io/<nom-du-restaurant>/`. Toutes les nouvelles maquettes vont là, jamais dans ce dépôt ; dépôt public : aucun nom de Mourad, aucune note de prospection. Vérifier avec `grep -rniE "mourad|oulf"` avant de publier.
Premier message (Mourad, 2026-12-31) : **jamais de prix**. Dire : maquette préparée gratuitement, si elle plaît on peut la mettre en ligne, dites-nous ce que vous en pensez, répondez pour fixer un rendez-vous au téléphone. Le prix (100 € puis 10 €/mois) se dit pendant ce rendez-vous, avant tout accord ; écrire que la *maquette* est gratuite, jamais que la mise en ligne l’est.
Goût (Mourad, 2026-12-31) : **une seule** belle animation au début du site, liée à la vraie photo du plat ; ensuite un site sobre et sérieux, sans effets de défilement répétés. Pas de « trous » qui abîment un plat. Référence : `georgian-house/` sur le dépôt NM Studio (vraies photos et vraie carte du restaurant).
