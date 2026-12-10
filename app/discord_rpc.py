"""Discord Rich Presence: shows "Playing FAAR Manager" on your Discord profile, with how many accounts are running and
for how long. Talks to the Discord app on this PC through its local pipe; nothing goes over the internet from here.

Only the account count and the run time are shown, never account names."""
import json
import os
import struct
import threading
import time
import uuid

# The "FAAR Manager" application on Discord's developer portal. Its ID is public (it's what Discord shows as the
# game name); it isn't a secret.
APP_ID = "1580566888415625278"
ICON_URL = "https://raw.githubusercontent.com/lunarfawnz/faar-afk-manager/main/assets/icon_256.png"
REPO_URL = "https://github.com/lunarfawnz/faar-afk-manager"


class Presence:
    def __init__(self, app_id=APP_ID):
        self.app_id = app_id
        self.pipe = None
        self.lock = threading.Lock()
        self.last = None

    # --- the pipe ------------------------------------------------------------------------------------------------
    def _open(self):
        if os.name != "nt" or not self.app_id:
            return False
        for i in range(10):
            try:
                pipe = open(rf"\\.\pipe\discord-ipc-{i}", "r+b", buffering=0)
            except OSError:
                continue
            try:
                self.pipe = pipe
                self._send(0, {"v": 1, "client_id": self.app_id})
                reply = self._recv()
                if reply and reply.get("evt") == "READY":
                    return True
            except OSError:
                pass
            self._close()
        return False

    def _send(self, op, data):
        body = json.dumps(data).encode("utf-8")
        self.pipe.write(struct.pack("<II", op, len(body)) + body)

    def _recv(self):
        head = self.pipe.read(8)
        if len(head) < 8:
            raise OSError("Discord closed the connection")
        op, size = struct.unpack("<II", head)
        body = self.pipe.read(size)
        return json.loads(body.decode("utf-8", "replace")) if body else {}

    def _close(self):
        try:
            if self.pipe:
                self.pipe.close()
        except OSError:
            pass
        self.pipe = None

    # --- what the app calls --------------------------------------------------------------------------------------
    def update(self, activity):
        """activity: the dict to show, or None to clear. Only sends when it changed. Quietly does nothing if
        Discord isn't running (and tries again next time)."""
        with self.lock:
            if activity == self.last and self.pipe:
                return
            if not self.pipe and not self._open():
                return
            try:
                self._send(1, {"cmd": "SET_ACTIVITY", "nonce": str(uuid.uuid4()),
                               "args": {"pid": os.getpid(), "activity": activity}})
                self._recv()
                self.last = activity
            except (OSError, ValueError):
                self._close()
                self.last = None

    def clear(self):
        self.update(None)

    def close(self):
        with self.lock:
            if self.pipe:
                try:
                    self._send(1, {"cmd": "SET_ACTIVITY", "nonce": str(uuid.uuid4()),
                                   "args": {"pid": os.getpid(), "activity": None}})
                except OSError:
                    pass
            self._close()


def activity(running, total, status, since, version):
    """What to show. running/total: accounts with an open Roblox window / accounts added. status: Running, Paused or
    Stopped. since: when automation started (unix time), shown by Discord as "00:42:10 elapsed"."""
    word = "account" if running == 1 else "accounts"
    act = {
        "details": (f"{running} of {total} accounts running" if total > running else f"{running} {word} running"),
        "state": {"Running": "Automation on", "Paused": "Automation paused"}.get(status, "Automation off"),
        "assets": {"large_image": ICON_URL, "large_text": f"FAAR Manager v{version}"},
        "buttons": [{"label": "Get FAAR Manager", "url": REPO_URL}],
    }
    if status in ("Running", "Paused") and since:
        act["timestamps"] = {"start": int(since)}
    return act
