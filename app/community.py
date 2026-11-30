"""The shared FAAR Discord feed. The webhook link is NOT in the source code or on GitHub: it's put inside the exe
when it's built (build_exe.bat reads %LOCALAPPDATA%\\FAAR Manager\\build\\community_webhook.txt), or read from
community_webhook.txt in the data folder when running from source."""
import os
import sys

from . import discord_feed, storage

FILE = "community_webhook.txt"
# The FAAR catch relay (a Cloudflare Worker that holds the real webhook). This address isn't secret: the relay
# only accepts catch-shaped posts, strips pings and links, and limits how often anyone can post.
RELAY_URL = "https://faar.leelynndlang.workers.dev/"
_cached = None


def webhook():
    global _cached
    if _cached is None:
        _cached = ""
        places = [os.path.join(storage.DATA_DIR, FILE)]
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            places.insert(0, os.path.join(sys._MEIPASS, "community", FILE))
        for p in places:
            try:
                with open(p, "r", encoding="utf-8") as f:
                    url = f.read().strip()
                if discord_feed.valid(url):
                    _cached = url
                    break
            except OSError:
                pass
    return _cached


def available():
    return bool(webhook())


def relay():
    return RELAY_URL.strip()


def send_relay(kind, user, name="", detail="", jpeg=None, log=None):
    url = relay()
    if not url:
        return False
    import threading

    def run():
        import requests
        data = {"kind": kind, "user": user, "name": name, "detail": detail}
        files = {"image": ("catch.jpg", jpeg, "image/jpeg")} if jpeg else None
        try:
            r = requests.post(url, data=data, files=files, headers={"X-FAAR": "1"}, timeout=25)
            if r.status_code >= 400 and r.status_code != 429 and log:
                log(f"The FAAR Discord feed didn't take the post (HTTP {r.status_code}).", "warn")
        except Exception as e:
            if log:
                log(f"Couldn't reach the FAAR Discord feed: {e}", "warn")

    threading.Thread(target=run, daemon=True).start()
    return True
