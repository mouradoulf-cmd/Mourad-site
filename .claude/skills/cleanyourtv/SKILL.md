---
name: cleanyourtv
description: Nettoyer une télé Android TV / Google TV (Xiaomi, TCL, Hisense, Sony, Philips, Nvidia Shield…) par le Wi-Fi — désactiver pubs, pistage et applis inutiles, et installer un écran d'accueil propre. Utiliser quand Mourad parle de nettoyer sa télé, télé lente, pubs sur la télé, debloat, cleanyourtv.
---

# CleanYourTV

Source : https://github.com/Gathin23/cleanyourtv (licence MIT, voir `LICENSE`).
Commit relu le 2027-01-01 : `bd19f087e7cad689bceea9c2f1d95c7c92c11d82`.

## Avant tout
1. **Il faut un ordinateur sur le même Wi-Fi que la télé.** Une session cloud ne peut pas atteindre la télé :
   travailler sur l'ordinateur de l'utilisateur (Claude Code installé dessus ou dossier partagé), sinon le dire.
2. Demander marque et modèle. **Ne marche pas** sur Samsung (Tizen), LG (webOS), Roku, Vizio, VIDAA :
   dans ce cas, https://cleanyour.tv/not-android (réglages à la télécommande). Fire TV : nettoyage seulement.
3. Seulement la télé de l'utilisateur, avec son accord.

## Marche à suivre
1. Cloner le projet à la demande, hors du dépôt (150 Mo), à la version relue :
   `git clone https://github.com/Gathin23/cleanyourtv && git -C cleanyourtv checkout bd19f087e7cad689bceea9c2f1d95c7c92c11d82`
   (une version plus récente : la relire avant de l'utiliser).
2. Suivre `PROMPT.md` (copie dans ce dossier) avec les scripts `tools/` du projet, qui ont des sécurités.

## Règles à ne jamais sauter
- Sauvegarde et script de restauration **avant** tout changement.
- `pm disable-user` seulement, jamais désinstaller un paquet système ; petits lots, vérifier entre chaque.
- Ne jamais désactiver les paquets vitaux listés dans `PROMPT.md` : la télé peut ne plus démarrer.
- Demander quelles applis garder (Netflix, YouTube, Chromecast, assistant vocal…).
- À la fin, couper le débogage USB/réseau et vérifier que le port 5555 est fermé.
- Ne pas proposer les extras qui contournent un abonnement ou la pub d'un service payant.
