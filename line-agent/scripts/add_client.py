"""Ajoute un nouveau commerce depuis le terminal.

Exemple :
  python scripts/add_client.py --slug cafe-noi --name "Café Noi" --type restaurant --particle ครับ \
      --secret <Channel secret LINE> --token <Channel access token LINE>
Affiche la clé admin (une seule fois), l'URL du webhook à coller dans la console LINE et l'URL de l'admin.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import config, db  # noqa: E402
from app.routes.super_api import NewClient, create_client  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Add a client (business) to LINE Agent")
    p.add_argument("--slug", required=True, help="identifiant court, ex. cafe-noi")
    p.add_argument("--name", required=True)
    p.add_argument("--type", default="restaurant", choices=["restaurant", "shop", "clinic"])
    p.add_argument("--lang", default="th", choices=["th", "en"])
    p.add_argument("--particle", default="ค่ะ", choices=["ค่ะ", "ครับ"])
    p.add_argument("--secret", default="", help="LINE Channel secret")
    p.add_argument("--token", default="", help="LINE Channel access token (long-lived)")
    a = p.parse_args()
    db.init_db()
    try:
        client, key = create_client(NewClient(slug=a.slug, name=a.name, business_type=a.type, default_lang=a.lang,
                                              particle=a.particle, line_channel_secret=a.secret, line_access_token=a.token))
    except Exception as exc:  # HTTPException ou validation
        print("Error:", getattr(exc, "detail", exc))
        return 1
    base = config.settings.public_base_url
    print(f"Client created: {client['name']}\n  Admin key (save it, shown once): {key}")
    print(f"  Admin page : {base}/admin/?c={client['slug']}")
    print(f"  Webhook URL: {base}/webhook/{client['slug']}   (paste in LINE Developers > Messaging API)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
