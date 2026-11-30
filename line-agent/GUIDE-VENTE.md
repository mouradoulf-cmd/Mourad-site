# Guide de vente — LINE Agent (pour Mourad)

## En une phrase
« Quand vos clients vous écrivent sur LINE le soir ou pendant le service, un assistant répond à votre place en thaï et en anglais,
prend la réservation, et vous envoyez le résumé à 21h. Vous ne perdez plus un client. »
Thaï : **« ลูกค้าทักไลน์มาตอนร้านปิดหรือตอนยุ่ง ระบบตอบแทนให้ทันที ทั้งไทยและอังกฤษ รับจองโต๊ะให้ด้วย แล้วสรุปให้เจ้าของร้านตอนกลางคืน ไม่พลาดลูกค้าอีกเลย »**

## À quoi ça sert concrètement (ce que vous promettez — et rien de plus)
- Répond **24h/24** : horaires (même « demain », « lundi »), adresse + lien Google Maps, téléphone, menu, **prix d'un plat**, plats recommandés, FAQ du restaurant (parking, wifi, paiement…).
- **Réservations** : le client donne jour, heure, nombre → le bot vérifie jour d'ouverture, horaires, places libres, confirme, **rappelle la veille**, accepte l'annulation.
- **Le patron est prévenu** sur son LINE : nouvelle réservation, client qui veut un humain, rapport du soir (messages, % répondus seuls, réservations, questions fréquentes, ce que le bot n'a pas su).
- **Liste de clients LINE** : promo envoyée seulement à ceux qui ont dit oui (légal, PDPA).
- Ne promettez PAS : « l'IA comprend tout ». Dites : « ce qu'elle ne comprend pas, elle vous le signale et vous ajoutez la réponse en 10 secondes, elle apprend ainsi. »

## Où trouver les premiers clients (priorité : en personne, vous habitez Jomtien)
1. **Restaurants/cafés/bars de Jomtien-Pattaya qui ont déjà un compte LINE OA** (QR code LINE sur la table ou la vitrine) : ils utilisent déjà LINE, ils comprennent tout de suite.
2. Restaurants **fréquentés par des touristes** (messages en anglais/russe) : le bot anglais+thaï est un vrai plus.
3. **Spas, massages, cliniques, salons, location de scooters** : mêmes questions répétées (horaires, prix, réservation).
4. Commencez par **1 ami / 1 restaurant où vous êtes connu** : installation **gratuite 2 semaines** en échange d'un retour honnête et d'un avis → c'est aussi votre vrai test avec un compte LINE réel (jamais fait encore : prévoyez 1 h de réglages).
5. Ne démarchez pas à froid par message : allez-y entre 14h et 17h (creux), montrez sur votre téléphone, laissez un QR/carte.

## La démo en 3 minutes (sur votre téléphone)
1. Ouvrez l'admin → onglet **« ลองคุยกับบอท »** avec le restaurant démo (ou celui du prospect, après avoir saisi son menu en 10 min).
2. Tapez comme un client : `ร้านเปิดกี่โมง` → `ผัดไทยกี่บาท` → `มีเมนูแนะนำไหม` → `อยากจองโต๊ะ` → `พรุ่งนี้ 2 ทุ่ม 4 คน` → `ยืนยัน`.
3. Montrez l'onglet **« การจอง »** (la réservation est là) et **« วันนี้ »** (le résumé, « ตอบให้ตอนร้านปิด »).
4. Phrase de fin : « Si vous voulez, je mets votre menu et vos horaires aujourd'hui, vous testez gratuitement 2 semaines. »
Astuce forte : saisissez **le vrai menu du prospect avant la visite** (photo de son menu Facebook/Wongnai) : voir son propre plat répondre déclenche l'achat.

## Objections fréquentes (réponses courtes)
| Objection | Réponse |
|---|---|
| « J'ai déjà un employé pour répondre » | « Il dort la nuit et il est occupé au service. Le bot répond aux 80 % de questions répétitives, votre employé garde les cas spéciaux. » |
| « Mes clients sont thaïs, pas besoin de bot » | « Justement : ils écrivent à toute heure. Et pour vos clients étrangers, il répond en anglais. » |
| « Ça coûte combien ? » | « 299 ฿/mois, c'est le prix d'un plat par jour. 2 semaines gratuites, vous arrêtez quand vous voulez. » |
| « Et si le bot se trompe ? » | « Il ne donne que les prix/horaires que vous avez saisis, jamais inventés. S'il ne sait pas, il s'excuse poliment et vous prévient. » |
| « Je ne sais pas utiliser l'ordinateur » | « L'admin est en thaï sur téléphone ; je fais la première saisie avec vous (15 min). » |
| « Mes clients ne veulent pas de robot » | « Il répond poliment avec vos mots (vous écrivez les réponses), et pour une demande délicate il passe la main à vous. » |

## Prix à tester (hypothèses, à ajuster après 5 clients)
- **Installation : 1 000 ฿** (offerte si abonnement 3 mois d'avance).  **Lite 299 ฿/mois** (réponses + menu + FAQ + rapport).  **Pro 590 ฿/mois** (+ réservations, rappels, alertes, plusieurs langues).
- Essai gratuit 14 jours. Facturation simple : PromptPay chaque mois (envoyez le QR le 1er du mois).
- Votre coût réel : ≈ 0 ฿ (serveur 5 $/mois partagé entre tous vos clients ; modèle IA gratuit optionnel). **Vérifiez avant d'engager** : quota de messages « push » du plan LINE OA du client (le rapport du soir et les rappels en consomment ; le plan gratuit est limité).

## Mise en place chez un client (checklist de 30 min)
1. `python scripts/add_client.py --slug nom --name "Nom" --particle ค่ะ|ครับ` → notez la clé admin (une seule fois).
2. Admin → **guide de démarrage** : adresse, téléphone, horaires, menu (≥ 3), réponses (≥ 3 : parking, wifi, paiement).
3. Il crée/ouvre son **LINE Official Account** (gratuit) et active Messaging API ; vous copiez Channel secret + token (admin → *เชื่อมต่อ LINE*), vous collez le webhook, **Verify**, et vous désactivez ses réponses automatiques LINE.
4. Il relie son LINE personnel avec le **code à 6 chiffres** → il reçoit alertes et rapport.
5. Testez ensemble avec un autre téléphone : horaires, prix, réservation, annulation. Donnez-lui le **QR de son compte LINE** pour la table/vitrine.
6. Dans les 3 premiers jours : regardez « คำถามที่บอทตอบไม่ได้ » avec lui et ajoutez les réponses manquantes (c'est ce qui fait vraiment la qualité).

## Après la vente
- Semaine 1 : message au client « tout va bien ? » + corrigez les questions non comprises. Semaine 2 : montrez le premier rapport (« X messages répondus pendant la fermeture »).
- Demandez un avis/témoignage réel + 2 recommandations (jamais d'avis inventé).
- **Légal** : informez le client qu'il doit respecter la PDPA (promo seulement aux clients consentants — le bot le fait ; effacement possible en un clic).
- **Honnêteté** : annoncez « version en démarrage, je vous accompagne » — c'est un argument de confiance, pas une faiblesse.
