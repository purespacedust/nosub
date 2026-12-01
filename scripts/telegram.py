"""Publish one generated meme to the explicitly configured Telegram channel."""

import argparse
import json
import os
import re
from pathlib import Path
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

SITE = "https://purespacedust.github.io/nosub/#daily"
DIST = Path(__file__).resolve().parents[1] / "dist"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def build_request(token, chat, caption, photo):
    boundary = uuid4().hex
    fields = {"chat_id": chat, "caption": caption}
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
        for name, value in fields.items()
    ]
    parts.extend((
        f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="daily.png"\r\n'
        'Content-Type: image/png\r\n\r\n'.encode(),
        photo,
        f"\r\n--{boundary}--\r\n".encode(),
    ))
    return Request(f"https://api.telegram.org/bot{token}/sendPhoto", data=b"".join(parts),
                   headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    edition = json.loads((DIST / "daily" / "edition.json").read_text(encoding="utf-8"))
    photo = (DIST / edition["image"]).read_bytes()
    caption = (f'UNSUBSCRIBE daily satire / {edition["date"]} UTC\n\n'
               f'{edition["headline"]}\n{edition["punchline"]}\n\n'
               f'{edition["launch_post"]}\n\n'
               f'Cancel everything.\n$NOSUB is pre-launch.\n{SITE}')
    if args.dry_run:
        print(caption)
        return
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
        raise SystemExit("Configure the TELEGRAM_BOT_TOKEN GitHub Actions secret.")
    if not re.fullmatch(r"(?:-100[0-9]+|@[A-Za-z][A-Za-z0-9_]{4,})", chat):
        raise SystemExit("Configure a Telegram channel username or -100… channel ID.")
    request = build_request(token, chat, caption, photo)
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            result = json.load(response)
    except (URLError, OSError, ValueError):
        raise SystemExit("Telegram delivery could not be confirmed. Check the channel before retrying.") from None
    if not result.get("ok"):
        raise SystemExit("Telegram rejected the message. Check the bot and channel permissions.")
    print("Telegram accepted the daily meme.")


if __name__ == "__main__":
    main()
