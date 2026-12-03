import argparse
import os
import sys

import requests

DEFAULT_URL = "http://localhost:8080/darija-translator/api"


def translate(text, base_url=None, user=None, password=None, timeout=60):
    """Traduit `text` en Darija via l'API REST. Lève RuntimeError en cas d'erreur."""
    base_url = base_url or os.environ.get("DARIJA_API_URL", DEFAULT_URL)
    user = user or os.environ.get("DARIJA_USER", "darija")
    password = password or os.environ.get("DARIJA_PASSWORD")
    if not password:
        raise RuntimeError("Mot de passe manquant : définir la variable DARIJA_PASSWORD")

    try:
        resp = requests.post(
            f"{base_url}/translate",
            json={"text": text},
            auth=(user, password),
            timeout=timeout,
        )
    except requests.RequestException as e:
        raise RuntimeError(f"Serveur injoignable : {e}") from e

    if resp.status_code == 200:
        return resp.json()["translation"]

    try:
        message = resp.json().get("message", resp.reason)
    except ValueError:
        message = resp.reason
    raise RuntimeError(f"HTTP {resp.status_code} : {message}")


def main():
    parser = argparse.ArgumentParser(description="Traduire un texte en Darija marocaine")
    parser.add_argument("text", nargs="*", help="texte à traduire (sinon lu sur l'entrée standard)")
    args = parser.parse_args()

    text = " ".join(args.text) if args.text else sys.stdin.read()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(translate(text))
    except RuntimeError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()