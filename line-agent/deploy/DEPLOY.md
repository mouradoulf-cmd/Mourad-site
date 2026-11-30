# Déploiement

LINE exige une URL **HTTPS publique** pour le webhook. Trois options, de la moins chère à la plus simple.

## A. VPS à ~5 $/mois (recommandé pour de vrais clients)
N'importe quel VPS Ubuntu (Hetzner, DigitalOcean, Vultr…).
```bash
sudo apt update && sudo apt install -y python3-venv git caddy
git clone <votre-dépôt> /opt/line-agent && cd /opt/line-agent/line-agent
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env && nano .env        # SUPER_ADMIN_KEY, PUBLIC_BASE_URL=https://bot.votredomaine.com
```
Service systemd `/etc/systemd/system/line-agent.service` :
```ini
[Unit]
Description=LINE Agent
After=network.target
[Service]
WorkingDirectory=/opt/line-agent/line-agent
ExecStart=/opt/line-agent/line-agent/.venv/bin/python run.py
Restart=always
User=www-data
[Install]
WantedBy=multi-user.target
```
`sudo systemctl enable --now line-agent`. HTTPS automatique avec Caddy (`/etc/caddy/Caddyfile`) :
```
bot.votredomaine.com {
    reverse_proxy localhost:8000
}
```
Sauvegarde : copiez `data/line_agent.db` chaque nuit (`sqlite3 data/line_agent.db ".backup backup.db"`).

## B. Railway
1. Nouveau projet → « Deploy from GitHub repo », dossier racine `line-agent/` (ou `Dockerfile`).
2. Variables : `SUPER_ADMIN_KEY`, `PUBLIC_BASE_URL` (l'URL fournie), `DB_PATH=/data/line_agent.db`.
3. Ajoutez un **Volume** monté sur `/data` (sans volume, la base est perdue à chaque déploiement).
⚠ Railway n'est plus gratuit en continu (crédit d'essai puis abonnement) : vérifiez la page tarifs actuelle.

## C. Render
Utilisez `deploy/render.yaml` (Blueprint). ⚠ Le plan **gratuit** s'endort après ~15 min : le premier message reçu
après une pause peut dépasser le délai de LINE, et le disque n'est pas persistant → réservez-le aux démos.

## Connecter un vrai compte officiel LINE
1. Créez un compte LINE Official Account (gratuit) puis activez l'API Messaging : *LINE Official Account Manager → Settings → Messaging API → Enable*.
2. Sur https://developers.line.biz → votre « Provider » → canal Messaging API :
   - copiez le **Channel secret** (onglet Basic settings) ;
   - générez le **Channel access token (long-lived)** (onglet Messaging API).
3. Créez le client : `python scripts/add_client.py --slug mon-resto --name "Mon Resto" --secret <secret> --token <token>`
   (ou collez-les dans l'admin → *Connect LINE*). Notez la **clé admin** affichée.
4. Dans LINE Developers → Messaging API : **Webhook URL** = `https://votre-domaine/webhook/mon-resto`, activez **Use webhook**, cliquez **Verify** (doit afficher *Success*).
5. Dans LINE Official Account Manager → *Response settings* : désactivez « Auto-response messages » et « Greeting message » (le robot s'en charge) ; gardez « Webhooks » activé.
6. Dans l'admin → *Connecter LINE* → « ขอรหัสเชื่อมต่อ » : un code à 6 chiffres s'affiche. Ajoutez le compte comme ami avec votre LINE personnel et envoyez `/owner 123456` : vous recevrez les alertes et le rapport du soir (le code vaut 15 min, usage unique).
7. Testez en écrivant au compte : « ร้านเปิดกี่โมง ».

## Exploitation
- **Une seule instance** du serveur (SQLite) ; le worker interne traite la file d'attente. Sondes : `GET /health` → `{status, worker, queue}`.
- **Journaux** : `logs/app.log` (JSON, rotation 5 × 2 Mo). Aucun texte de client n'y est écrit.
- **Derrière Caddy/nginx** : lancez `uvicorn app.main:app --proxy-headers --forwarded-allow-ips='*'` (ou gardez `python run.py` et mettez le proxy en local uniquement) pour que le blocage anti brute-force voie la vraie adresse.
- **Redémarrage** : rien n'est perdu (base SQLite + file d'attente durable ; les événements interrompus repartent).
- **Sauvegarde** quotidienne de `data/line_agent.db` ; **mise à jour** : `git pull && pip install -r requirements.txt && systemctl restart line-agent` (la base se migre seule).
