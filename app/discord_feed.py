"""Posts to a Discord channel through a webhook the user pastes in. Only catch/summary text and game screenshots
are ever sent; never logins, cookies or anything from the data folder."""
import json
import re
import threading

WEBHOOK_RE = re.compile(r"^https://(?:(?:canary|ptb)\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]+$")
COLORS = {"rare_god": 0xC000E2, "rare_omniscient": 0xC10004, "rare_apex": 0x00CEEC,
          "rare_transcendent": 0xEE7503, "rare_paradox": 0xD39D05, "dracula": 0xB0122B, "summary": 0x7C5CFF, "test": 0x7C5CFF}


def valid(url):
    return bool(WEBHOOK_RE.match(str(url or "").strip()))


def send(url, title, body, kind="", jpeg=None, log=None):
    """Posts in the background. log(msg, level) is told about failures."""
    url = str(url or "").strip()
    if not valid(url):
        return False

    def run():
        import requests
        embed = {"title": title[:256], "description": body[:4000], "color": COLORS.get(kind, 0x7C5CFF)}
        payload = {"embeds": [embed], "allowed_mentions": {"parse": []}, "username": "FAAR Manager"}
        try:
            if jpeg:
                embed["image"] = {"url": "attachment://catch.jpg"}
                r = requests.post(url, data={"payload_json": json.dumps(payload)},
                                  files={"files[0]": ("catch.jpg", jpeg, "image/jpeg")}, timeout=20)
            else:
                r = requests.post(url, json=payload, timeout=20)
            if r.status_code >= 400 and log:
                log(f"Discord didn't take the post (HTTP {r.status_code}). Check the webhook link in Settings.",
                    "warn")
        except Exception as e:
            if log:
                log(f"Couldn't post to Discord: {e}", "warn")

    threading.Thread(target=run, daemon=True).start()
    return True
