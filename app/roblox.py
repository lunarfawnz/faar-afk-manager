import os
import random
import re
import threading
import time
import urllib.parse
import uuid

import requests

from . import win

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
TIMEOUT = 15


class RobloxError(Exception):
    pass


def clean_cookie(raw):
    c = raw.strip().strip('"').strip("'")
    if c.lower().startswith(".roblosecurity="):
        c = c.split("=", 1)[1]
    c = c.split(";")[0].strip()
    if "_|WARNING:-DO-NOT-SHARE-THIS" not in c or len(c) < 100:
        raise RobloxError("That doesn't look like a .ROBLOSECURITY cookie.")
    return c


def _session(cookie):
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    s.cookies.set(".ROBLOSECURITY", cookie, domain=".roblox.com")
    return s


def whoami(cookie):
    r = _session(cookie).get("https://users.roblox.com/v1/users/authenticated", timeout=TIMEOUT)
    if r.status_code == 401:
        raise RobloxError("Roblox rejected this cookie (expired or logged out).")
    r.raise_for_status()
    return r.json()


def headshot_url(user_id):
    try:
        r = requests.get("https://thumbnails.roblox.com/v1/users/avatar-headshot",
                         params={"userIds": user_id, "size": "150x150", "format": "Png",
                                 "isCircular": "true"},
                         headers={"User-Agent": UA}, timeout=TIMEOUT)
        return r.json()["data"][0]["imageUrl"] or ""
    except Exception:
        return ""


def user_profile(user_id):
    r = requests.get(f"https://users.roblox.com/v1/users/{int(user_id)}", headers={"User-Agent": UA},
                     timeout=TIMEOUT)
    r.raise_for_status()
    d = r.json()
    return d.get("name", ""), d.get("displayName", "")


def auth_ticket(cookie):
    s = _session(cookie)
    s.headers.update({"Referer": "https://www.roblox.com/", "Origin": "https://www.roblox.com",
                      "RBXAuthenticationNegotiation": "1", "Content-Type": "application/json"})
    url = "https://auth.roblox.com/v1/authentication-ticket"
    r = s.post(url, data="{}", timeout=TIMEOUT)
    token = r.headers.get("x-csrf-token")
    if token:
        s.headers["X-CSRF-TOKEN"] = token
        r = s.post(url, data="{}", timeout=TIMEOUT)
    ticket = r.headers.get("rbx-authentication-ticket")
    if r.status_code == 401:
        raise RobloxError("Cookie expired. Remove the account and add it again with a fresh cookie.")
    if not ticket:
        raise RobloxError(f"Couldn't get a login ticket (HTTP {r.status_code}).")
    return ticket


def _universe_name(universe_id):
    r = requests.get("https://games.roblox.com/v1/games", params={"universeIds": universe_id},
                     headers={"User-Agent": UA}, timeout=TIMEOUT)
    data = r.json().get("data") or []
    return (data[0]["name"], data[0]["rootPlaceId"]) if data else (None, None)


def resolve_place(link_or_id):
    m = re.search(r"(\d{5,})", str(link_or_id))
    if not m:
        raise RobloxError("Paste the game's roblox.com link or its ID.")
    num = int(m.group(1))
    try:
        r = requests.get(f"https://apis.roblox.com/universes/v1/places/{num}/universe",
                         headers={"User-Agent": UA}, timeout=TIMEOUT)
        uni = r.json().get("universeId") if r.ok else None
        if uni:
            name, root = _universe_name(uni)
            if name:
                return num, name
    except Exception:
        pass
    name, root = _universe_name(num)
    if root:
        return int(root), name
    raise RobloxError(f"No Roblox game found for {num}.")


def _resolve_share_link(code, cookie):
    s = _session(cookie)
    s.headers.update({"Content-Type": "application/json", "Origin": "https://www.roblox.com",
                      "Referer": "https://www.roblox.com/"})
    url = "https://apis.roblox.com/sharelinks/v1/resolve-link"
    body = {"linkId": code, "linkType": "Server"}
    r = s.post(url, json=body, timeout=TIMEOUT)
    token = r.headers.get("x-csrf-token")
    if r.status_code == 403 and token:
        s.headers["X-CSRF-TOKEN"] = token
        r = s.post(url, json=body, timeout=TIMEOUT)
    if not r.ok:
        raise RobloxError(f"Couldn't open that private server link (HTTP {r.status_code}).")
    data = r.json().get("privateServerInviteData") or {}
    if data.get("status") not in (None, "Valid") or not data.get("linkCode"):
        raise RobloxError("That private server link is expired or invalid. Copy a fresh one.")
    return int(data["placeId"]), data["linkCode"]


def resolve_link(link, cookie=None):
    link = str(link).strip()
    share = re.search(r"/share\?.*?code=([A-Za-z0-9]+)", link)
    if share and "type=server" in link.lower():
        if not cookie:
            raise RobloxError("Add an account first: private server share links need one to open.")
        place_id, code = _resolve_share_link(share.group(1), cookie)
        try:
            _, name = resolve_place(place_id)
        except Exception:
            name = "private server"
        return place_id, code, name
    code = re.search(r"privateServerLinkCode=([A-Za-z0-9_-]+)", link)
    games = re.search(r"/games/(\d+)", link)
    place_id, name = resolve_place(games.group(1) if games else link)
    return place_id, (code.group(1) if code else None), name


def parse_join_link(link, cookie=None):
    link = str(link or "").strip()
    if not link:
        raise RobloxError("Paste a link first.")
    q = urllib.parse.unquote(link)
    job = re.search(r"(?:gameInstanceId|gameId)=([0-9a-fA-F-]{36})", q)
    access = re.search(r"accessCode=([0-9a-fA-F-]{36})", q)
    place = re.search(r"placeId=(\d+)", q) or re.search(r"/games/(\d+)", q)
    if access and place:
        return int(place.group(1)), None, access.group(1), None
    if job and place:
        return int(place.group(1)), job.group(1), None, None
    if re.search(r"/share\?", q) or "privateServerLinkCode=" in q or place:
        pid, code, _ = resolve_link(link, cookie)
        return int(pid), None, None, code
    raise RobloxError("That doesn't look like a Roblox game, server or private server link.")


def _post_json(cookie, url, body):
    s = _session(cookie)
    s.headers.update({"Content-Type": "application/json"})
    r = s.post(url, json=body, timeout=TIMEOUT)
    token = r.headers.get("x-csrf-token")
    if r.status_code == 403 and token:
        s.headers["X-CSRF-TOKEN"] = token
        r = s.post(url, json=body, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def current_server(cookie, user_id):
    data = _post_json(cookie, "https://presence.roblox.com/v1/presence/users", {"userIds": [int(user_id)]})
    for p in data.get("userPresences") or []:
        if int(p.get("userId") or 0) == int(user_id) and p.get("userPresenceType") == 2:
            job, place = p.get("gameId"), p.get("placeId") or p.get("rootPlaceId")
            if job and place:
                return int(place), str(job)
    return None


def private_access_code(cookie, place_id, job_id, user_id=None):
    s = _session(cookie)
    cursor = ""
    for _ in range(5):
        url = f"https://games.roblox.com/v1/games/{int(place_id)}/private-servers?limit=100"
        if cursor:
            url += f"&cursor={urllib.parse.quote(cursor)}"
        r = s.get(url, timeout=TIMEOUT)
        if not r.ok:
            return None
        data = r.json()
        for srv in data.get("data") or []:
            if not srv.get("accessCode"):
                continue
            ids = {str(p.get("id") or p.get("userId") or "") for p in (srv.get("players") or [])
                   if isinstance(p, dict)}
            if str(srv.get("id") or "") == str(job_id) or (user_id and str(user_id) in ids):
                return str(srv["accessCode"])
        cursor = data.get("nextPageCursor") or ""
        if not cursor:
            break
    return None


def launch_uri(ticket, place_id, link_code=None, tracker=None, job_id=None, access_code=None):
    tracker = tracker or str(random.randint(100_000_000_000, 999_999_999_999))
    if access_code:
        place_url = ("https://www.roblox.com/Game/PlaceLauncher.ashx?request=RequestPrivateGame"
                     f"&browserTrackerId={tracker}&placeId={place_id}&accessCode={access_code}&linkCode="
                     f"&joinAttemptId={uuid.uuid4()}&joinAttemptOrigin=PlayButton")
    elif job_id:
        place_url = ("https://www.roblox.com/Game/PlaceLauncher.ashx?request=RequestGameJob"
                     f"&browserTrackerId={tracker}&placeId={place_id}&gameId={job_id}&isPlayTogetherGame=false"
                     f"&joinAttemptId={uuid.uuid4()}&joinAttemptOrigin=PlayButton")
    elif link_code:
        place_url = ("https://www.roblox.com/Game/PlaceLauncher.ashx?request=RequestPrivateGame"
                     f"&browserTrackerId={tracker}&placeId={place_id}&accessCode=&linkCode={link_code}"
                     f"&joinAttemptId={uuid.uuid4()}&joinAttemptOrigin=PlayButton")
    else:
        place_url = ("https://www.roblox.com/Game/PlaceLauncher.ashx?request=RequestGame"
                     f"&browserTrackerId={tracker}&placeId={place_id}&isPlayTogetherGame=false"
                     f"&joinAttemptId={uuid.uuid4()}&joinAttemptOrigin=PlayButton")
    parts = [
        "roblox-player:1",
        "launchmode:play",
        f"gameinfo:{ticket}",
        f"launchtime:{int(time.time() * 1000)}",
        f"placelauncherurl:{urllib.parse.quote(place_url, safe='')}",
        f"browsertrackerid:{tracker}",
        "robloxLocale:en_us",
        "gameLocale:en_us",
        "channel:",
    ]
    return "+".join(parts)


class Pending:
    def __init__(self, account, tracker, before):
        self.account = account
        self.tracker = tracker
        self.before = before
        self.t = time.time()
        self.got = None
        self.pid = None
        self.adopted = False
        self.done = False


_pending = []
_trackers = set()
_plock = threading.Lock()
_claimed = set()
_cmd_cache = {}


def _cmdline(pid):
    if pid in _cmd_cache:
        return _cmd_cache[pid]
    import psutil
    try:
        cmd = " ".join(psutil.Process(pid).cmdline())
    except Exception:
        cmd = None
    if cmd is not None:
        _cmd_cache[pid] = cmd
    return cmd


def _pids_with_tracker(tracker):
    out = []
    for pid in win.roblox_pids():
        cmd = _cmdline(pid)
        if cmd and tracker in cmd:
            out.append(pid)
    return out


def start(account, place_id, link_code=None, job_id=None, access_code=None):
    if not win.hold_multi_instance_lock() and win.roblox_pids():
        raise RobloxError("Multi-instance is off because a Roblox window was opened before it could be "
                          "turned on. Close every Roblox window, wait a few seconds, then launch again.")
    ticket = auth_ticket(account.cookie)
    tracker = str(random.randint(100_000_000_000, 999_999_999_999))
    p = Pending(account, tracker, win.roblox_pids())
    with _plock:
        _pending.append(p)
        _trackers.add(tracker)
    os.startfile(launch_uri(ticket, place_id, link_code, tracker, job_id, access_code))
    return p


_ctime = {}
ORPHAN_AFTER = 15
IDENTIFY = None


def _who(pid):
    if IDENTIFY is None:
        return None
    try:
        return IDENTIFY(pid)
    except Exception:
        return None


def _created(pid):
    if pid not in _ctime:
        import psutil
        try:
            _ctime[pid] = psutil.Process(pid).create_time()
        except Exception:
            return time.time()
    return _ctime[pid]


def _poll(known_pids=()):
    with _plock:
        live = [p for p in _pending if not p.done and p.got is None]
        if not live:
            return
        pids = win.roblox_pids()
        cmds = {pid: _cmdline(pid) for pid in pids}
        for p in live:
            if p.pid is not None and p.pid not in pids:
                p.pid = None
        taken = set(_claimed) | set(known_pids) | {p.pid for p in _pending if p.pid}
        for p in live:
            if p.pid is None:
                own = [pid for pid, c in cmds.items() if c and p.tracker in c and pid not in taken]
                if own:
                    p.pid = min(own, key=_created)
                    taken.add(p.pid)
        spare = sorted((pid for pid in pids if pid not in taken
                        and not (cmds.get(pid) and any(tr in cmds[pid] for tr in _trackers))), key=_created)
        for pid in spare:
            fits = [p for p in live if p.pid is None and pid not in p.before and _created(pid) >= p.t - 2]
            if fits:
                p = min(fits, key=lambda x: x.t)
                p.pid = pid
                taken.add(pid)
        wins = win.roblox_windows(any_title=True)
        for pid in wins:
            if pid in taken and not any(o.pid == pid for o in live):
                continue
            uid = _who(pid)
            if uid is None:
                continue
            for p in live:
                if p.account.user_id == uid and p.pid != pid:
                    for o in live:
                        if o is not p and o.pid == pid:
                            o.pid = None
                    p.pid = pid
                    taken.add(pid)
        for p in live:
            if p.pid is not None and p.pid in wins:
                p.got = (p.pid, wins[p.pid])
                _claimed.add(p.pid)
        now = time.time()
        for p in sorted(live, key=lambda x: x.t):
            if p.got or p.pid is not None or now - p.t < ORPHAN_AFTER:
                continue
            busy = set(_claimed) | set(known_pids) | {o.pid for o in _pending if o is not p and o.pid}
            plain = [pid for pid in wins if pid not in busy
                     and not (cmds.get(pid) and any(tr in cmds[pid] for tr in _trackers if tr != p.tracker))
                     and win.window_title(wins[pid]).strip().lower() == "roblox"]
            if not plain:
                continue
            fresh = [pid for pid in plain if pid not in p.before]
            pid = min(fresh or plain, key=_created)
            p.pid, p.got = pid, (pid, wins[pid])
            p.adopted = pid in p.before
            _claimed.add(pid)


def wait_window(p, wait_s=100, status=lambda s: None, cancelled=lambda: False, known_pids=lambda: ()):
    end = time.time() + wait_s
    extended = False
    try:
        while True:
            why = cancelled()
            if why:
                if why != "linked":
                    for pid in _pids_with_tracker(p.tracker):
                        _kill(pid)
                return None
            _poll(known_pids())
            if p.got:
                pid, hwnd = p.got
                win.set_title(hwnd, f"Roblox - {p.account.username}")
                return pid, hwnd
            left = int(end - time.time())
            if left <= 0:
                if not extended and _pids_with_tracker(p.tracker):
                    extended = True
                    end = time.time() + 90
                    continue
                return None
            status(f"Waiting for window... {left}s" + (" (Roblox is still starting)" if extended else ""))
            time.sleep(0.5)
    finally:
        with _plock:
            p.done = True
            if p in _pending:
                _pending.remove(p)


def forget(pid):
    with _plock:
        _claimed.discard(pid)
        _cmd_cache.pop(pid, None)
        _ctime.pop(pid, None)


def launch(account, place_id, status=lambda s: None, wait_s=100, link_code=None, tries=2,
           cancelled=lambda: False, known_pids=lambda: (), job_id=None, access_code=None):
    for attempt in range(1, tries + 1):
        status("Getting login ticket..." if attempt == 1 else "Starting Roblox again...")
        p = start(account, place_id, link_code, job_id, access_code)
        got = wait_window(p, wait_s, status, cancelled, known_pids)
        if got:
            return got
        if cancelled():
            raise RobloxError("Cancelled.")
    raise RobloxError(f"Roblox didn't open a window in time (tried {tries} times).")


def _kill(pid):
    import psutil
    try:
        pr = psutil.Process(pid)
        if (pr.name() or "").lower().startswith("roblox"):
            pr.kill()
    except Exception:
        pass


def close(account, wait_s=10):
    import psutil
    pids = {account.pid} if account.pid else set()
    try:
        for pid, hwnd in win.roblox_windows().items():
            if win.window_title(hwnd) == f"Roblox - {account.username}":
                pids.add(pid)
    except Exception:
        pass
    if account.hwnd and win.is_window(account.hwnd):
        try:
            p = win.window_pid(account.hwnd)
            if p:
                pids.add(p)
        except Exception:
            pass
    procs = []
    for pid in pids:
        try:
            pr = psutil.Process(pid)
            if (pr.name() or "").lower().startswith("roblox"):
                pr.terminate()
                procs.append(pr)
        except Exception:
            pass
    for pid in pids:
        forget(pid)
    if not procs:
        return
    _, alive = psutil.wait_procs(procs, timeout=wait_s)
    for pr in alive:
        try:
            pr.kill()
        except Exception:
            pass
    psutil.wait_procs(alive, timeout=5)


def link_unclaimed(accounts, busy_ids=()):
    if not win.IS_WIN:
        return []
    with _plock:
        pending_pids = {p.pid for p in _pending if p.pid}
    linked = {a.pid for a in accounts if a.pid and a.hwnd and win.is_window(a.hwnd)}
    out = []
    for pid, hwnd in win.roblox_windows(any_title=True).items():
        if pid in linked or pid in pending_pids:
            continue
        title = win.window_title(hwnd)
        named = next((a for a in accounts if title == f"Roblox - {a.username}"), None)
        uid = named.user_id if named else _who(pid)
        if uid is None:
            continue
        acc = next((a for a in accounts if a.user_id == uid), None)
        if acc is None or acc.user_id in busy_ids or (acc.hwnd and win.is_window(acc.hwnd)):
            continue
        acc.pid, acc.hwnd, acc.status = pid, hwnd, "In game"
        win.set_title(hwnd, f"Roblox - {acc.username}")
        with _plock:
            _claimed.add(pid)
        linked.add(pid)
        out.append(acc)
    return out


def reattach(accounts):
    if not win.IS_WIN:
        return
    wins = win.roblox_windows()
    for pid, hwnd in wins.items():
        title = win.window_title(hwnd)
        for a in accounts:
            if title == f"Roblox - {a.username}" and not a.hwnd:
                a.pid, a.hwnd, a.status = pid, hwnd, "In game"


def all_windows(known_pids=()):
    import psutil
    out = []
    names = {}
    for pr in psutil.process_iter(["name"]):
        try:
            n = (pr.info["name"] or "")
            if "roblox" in n.lower() and "crash" not in n.lower() and "studio" not in n.lower():
                names[pr.pid] = n
        except Exception:
            pass
    for hwnd, pid, title in win.top_windows():
        if pid not in names or "roblox" not in title.lower():
            continue
        try:
            _, _, w, h = win.client_rect(hwnd)
        except Exception:
            w = h = 0
        if w < 200 or h < 120:
            continue
        out.append({"pid": pid, "hwnd": hwnd, "title": title, "exe": names[pid], "size": (w, h),
                    "linked": pid in set(known_pids)})
    return out


def describe_windows(known):
    rows = []
    for w in all_windows(known.keys()):
        owner = known.get(w["pid"])
        rows.append(f"'{w['title']}' ({w['exe']}, pid {w['pid']}, {w['size'][0]}x{w['size'][1]}"
                    + (f", linked to {owner})" if owner else ", not linked)"))
    return "; ".join(rows) or "none"


def link(account, pid, hwnd):
    with _plock:
        _claimed.add(pid)
    win.set_title(hwnd, f"Roblox - {account.username}")
    account.pid, account.hwnd = pid, hwnd
