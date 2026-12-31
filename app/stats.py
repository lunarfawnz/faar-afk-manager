import json
import os
import re
import threading
import time

from . import storage

DAILY_FILE = os.path.join(storage.DATA_DIR, "daily_stats.json")
CATCH_FILE = os.path.join(storage.DATA_DIR, "catches.json")
CATCH_DIR = os.path.join(storage.DATA_DIR, "catches")
CASH_FILE = os.path.join(storage.DATA_DIR, "cash.json")
KEEP_DAYS = 31
KEEP_CATCHES = 300
CASH_HOURS = 48

COUNTERS = [
    ("rare_god", "God"), ("rare_omniscient", "Omniscient"), ("rare_apex", "Apex"),
    ("rare_transcendent", "Transcendent"), ("dracula", "Dracula"), ("rebirth", "Rebirths"),
    ("selene_clicks", "Selene buys"), ("boost_clicks", "Boost buys"), ("rejoin", "Rejoins"),
    ("frozen", "Frozen windows restarted"),
]


def today():
    return time.strftime("%Y-%m-%d")


def _read(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, type(default)) else default
    except Exception:
        return default


def _write(path, data):
    try:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        os.replace(tmp, path)
    except Exception:
        pass


class Daily:
    def __init__(self, path=None):
        self.path = path or DAILY_FILE
        self.lock = threading.RLock()
        self.data = _read(self.path, {})

    def add(self, uid, key, n=1):
        if not n:
            return
        with self.lock:
            day = self.data.setdefault(today(), {})
            row = day.setdefault(str(uid), {})
            row[key] = row.get(key, 0) + int(n)
            for old in sorted(self.data)[:-KEEP_DAYS]:
                self.data.pop(old, None)
            _write(self.path, self.data)

    def day(self, date=None):
        with self.lock:
            return json.loads(json.dumps(self.data.get(date or today(), {})))

    def totals(self, date=None):
        out = {}
        for row in self.day(date).values():
            for k, v in row.items():
                out[k] = out.get(k, 0) + v
        return out


def summary_lines(daily, names, date=None):
    tot = daily.totals(date)
    parts = [f"{label} {tot[k]}" for k, label in COUNTERS if tot.get(k)]
    lines = [", ".join(parts) if parts else "Nothing counted today."]
    day = daily.day(date)
    for uid, row in day.items():
        rare = [f"{label} {row[k]}" for k, label in COUNTERS[:5] if row.get(k)]
        if rare:
            lines.append(f"{names.get(uid, uid)}: " + ", ".join(rare))
    if tot.get("rejoin"):
        counts = {uid: int(day.get(uid, {}).get("rejoin", 0)) for uid in set(names) | set(day)}
        shown = sorted(counts.items(), key=lambda kv: (-kv[1], str(names.get(kv[0], kv[0]))))
        lines.append("Rejoins today: " + ", ".join(f"{names.get(uid, uid)} {n}" for uid, n in shown))
    return lines


class Catches:
    def __init__(self, path=None, folder=None):
        self.path = path or CATCH_FILE
        self.folder = folder or CATCH_DIR
        self.lock = threading.RLock()
        self.items = _read(self.path, [])

    def add(self, uid, user, tier, name, jpeg=None, odds=""):
        with self.lock:
            cid = f"{int(time.time() * 1000)}"
            shot = ""
            if jpeg:
                try:
                    os.makedirs(self.folder, exist_ok=True)
                    shot = cid + ".jpg"
                    with open(os.path.join(self.folder, shot), "wb") as f:
                        f.write(jpeg)
                except Exception:
                    shot = ""
            entry = {"id": cid, "t": int(time.time()), "uid": uid, "user": user, "tier": tier, "name": name,
                     "shot": shot, "odds": odds or ""}
            self.items.append(entry)
            for old in self.items[:-KEEP_CATCHES]:
                self._drop_shot(old)
            self.items = self.items[-KEEP_CATCHES:]
            _write(self.path, self.items)
            return dict(entry)

    def _drop_shot(self, entry):
        if entry.get("shot"):
            try:
                os.remove(os.path.join(self.folder, entry["shot"]))
            except OSError:
                pass

    def recent(self, n=100):
        with self.lock:
            return [dict(e) for e in self.items[-n:]][::-1]

    def image(self, cid):
        with self.lock:
            e = next((x for x in self.items if x["id"] == str(cid)), None)
        if not e or not e.get("shot"):
            return None
        try:
            with open(os.path.join(self.folder, e["shot"]), "rb") as f:
                return f.read()
        except OSError:
            return None

    def remove(self, cid):
        with self.lock:
            keep = []
            for e in self.items:
                if e["id"] == str(cid):
                    self._drop_shot(e)
                else:
                    keep.append(e)
            self.items = keep
            _write(self.path, self.items)


class Cash:
    def __init__(self, path=None):
        self.path = path or CASH_FILE
        self.lock = threading.RLock()
        self.data = _read(self.path, {})

    def add(self, uid, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            return
        now = int(time.time())
        with self.lock:
            pts = [p for p in self.data.get(str(uid), []) if now - p[0] < CASH_HOURS * 3600]
            pts.append([now, value])
            self.data[str(uid)] = pts
            _write(self.path, self.data)

    def set_cost(self, uid, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            return
        with self.lock:
            self.data.setdefault("_costs", {})[str(uid)] = [int(time.time()), value]
            _write(self.path, self.data)

    def cost(self, uid):
        with self.lock:
            got = (self.data.get("_costs") or {}).get(str(uid))
        return got[1] if got else None

    def rebirth_eta(self, uid):
        cost = self.cost(uid)
        pts = self.points(uid, 24)
        if not cost or not pts:
            return None
        since = [p for p in pts if p[0] >= pts[-1][0] - 3 * 3600]
        rate = per_hour(since) or per_hour(pts)
        t, cash = pts[-1]
        if not rate or rate <= 0:
            return 0 if cash >= cost else None
        cash += rate * max(0.0, time.time() - t) / 3600
        return 0 if cash >= cost else (cost - cash) / rate * 3600

    def points(self, uid, hours=24):
        now = time.time()
        with self.lock:
            return clean_points([list(p) for p in self.data.get(str(uid), []) if now - p[0] < hours * 3600])


def clean_points(points):
    out = []
    for i, p in enumerate(points):
        v = p[1]
        last = out[-1][1] if out else None
        nxt = points[i + 1][1] if i + 1 < len(points) else None
        if last is not None and last > 0 and v >= 3 * last and (nxt is None or nxt < 0.5 * v):
            continue
        if last is not None and v <= last / 3 and nxt is not None and nxt >= 0.5 * last:
            continue
        out.append(p)
    return out


def per_hour(points):
    points = clean_points(points)
    if len(points) < 2:
        return None
    gained, secs = 0.0, 0.0
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if v1 >= v0 and t1 > t0:
            gained += v1 - v0
            secs += t1 - t0
    return gained / secs * 3600 if secs >= 600 else None


DEBUG_DIR = os.path.join(storage.DATA_DIR, "catch_debug")
KEEP_DEBUG = 3


def save_debug_frames(name, frames):
    try:
        os.makedirs(DEBUG_DIR, exist_ok=True)
        folder = os.path.join(DEBUG_DIR, re.sub(r"[^\w.-]", "_", name))
        os.makedirs(folder, exist_ok=True)
        for i, jpg in enumerate(f for f in frames if f):
            with open(os.path.join(folder, f"frame_{i:02d}.jpg"), "wb") as fh:
                fh.write(jpg)
        old = sorted(d for d in os.listdir(DEBUG_DIR) if os.path.isdir(os.path.join(DEBUG_DIR, d)))
        for d in old[:-KEEP_DEBUG]:
            import shutil
            shutil.rmtree(os.path.join(DEBUG_DIR, d), ignore_errors=True)
    except Exception:
        pass


SUFFIXES = ["", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc", "Ud", "Dd", "Td", "Qad", "Qid",
            "Sxd", "Spd", "Ocd", "Nod", "Vg"]


def cash_text(v):
    if v is None:
        return "?"
    i = 0
    while abs(v) >= 1000 and i < len(SUFFIXES) - 1:
        v /= 1000.0
        i += 1
    num = f"{v:.0f}" if v >= 100 else f"{v:.1f}" if v >= 10 else f"{v:.2f}"
    if "." in num:
        num = num.rstrip("0").rstrip(".")
    return "$" + num + SUFFIXES[i]


def bundle_debug(dest_dir, log_lines=3000):
    import zipfile
    from .version import __version__
    folders = []
    if os.path.isdir(DEBUG_DIR):
        folders = sorted(d for d in os.listdir(DEBUG_DIR) if os.path.isdir(os.path.join(DEBUG_DIR, d)))
    if not folders:
        return None
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, time.strftime("FAAR catch frames %Y-%m-%d %H%M.zip"))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        for d in folders:
            for name in sorted(os.listdir(os.path.join(DEBUG_DIR, d))):
                full = os.path.join(DEBUG_DIR, d, name)
                if os.path.isfile(full):
                    z.write(full, f"catch_debug/{d}/{name}")
        log = os.path.join(storage.DATA_DIR, "log.txt")
        if os.path.isfile(log):
            try:
                with open(log, "r", encoding="utf-8", errors="replace") as f:
                    tail = f.readlines()[-log_lines:]
                z.writestr("log_end.txt", "".join(tail), zipfile.ZIP_DEFLATED)
            except OSError:
                pass
        z.writestr("about.txt", f"FAAR Manager {__version__}\n"
                                f"Made {time.strftime('%Y-%m-%d %H:%M')}\n"
                                f"{len(folders)} catch(es) whose name couldn't be read. Each folder is named "
                                f"<time>_<account>_<what the app thought it was>.\n", zipfile.ZIP_DEFLATED)
    return path


SECRET_KEYS = ("webhook", "url", "link", "pin", "cookie", "secret", "token", "password", "key")


def safe_settings(settings):
    out = {}
    for k, v in (settings or {}).items():
        if any(w in k.lower() for w in SECRET_KEYS) and not k.endswith("_key"):
            out[k] = "(set)" if v else ""
        elif isinstance(v, str) and ("http" in v.lower() or "roblosecurity" in v.lower()):
            out[k] = "(set)"
        else:
            out[k] = v
    return out


def bundle_report(dest_dir, settings, log_lines=3000):
    import platform
    import zipfile
    from .version import __version__
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, time.strftime("FAAR problem report %Y-%m-%d %H%M.zip"))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        log = os.path.join(storage.DATA_DIR, "log.txt")
        if os.path.isfile(log):
            try:
                with open(log, "r", encoding="utf-8", errors="replace") as f:
                    z.writestr("log_end.txt", "".join(f.readlines()[-log_lines:]))
            except OSError:
                pass
        z.writestr("settings.json", json.dumps(safe_settings(settings), indent=2, default=str))
        tests = os.path.join(storage.DATA_DIR, "test_detection")
        if os.path.isdir(tests):
            pics = sorted((os.path.join(tests, n) for n in os.listdir(tests) if n.lower().endswith(".png")),
                          key=os.path.getmtime, reverse=True)[:3]
            for full in pics:
                z.write(full, f"test_detection/{os.path.basename(full)}", zipfile.ZIP_STORED)
        z.writestr("about.txt", f"FAAR Manager {__version__}\n"
                                f"Made {time.strftime('%Y-%m-%d %H:%M')}\n"
                                f"{platform.platform()}\n"
                                f"Python {platform.python_version()}\n"
                                "Links, webhooks and logins are left out of settings.json.\n")
    return path


_PID_SINCE = {}


def window_since(acc):
    pid = acc.pid
    if pid not in _PID_SINCE:
        since = time.time()
        try:
            import psutil
            since = psutil.Process(pid).create_time()
        except Exception:
            pass
        if len(_PID_SINCE) > 200:
            _PID_SINCE.clear()
        _PID_SINCE[pid] = since
    return _PID_SINCE[pid]


def running_text(sec):
    m = max(0, int(sec)) // 60
    if m < 1:
        return "under a minute"
    if m < 60:
        return f"{m} min"
    h, m = divmod(m, 60)
    if h < 24:
        return f"{h}h {m:02d}m"
    d, h = divmod(h, 24)
    return f"{d}d {h}h"


def eta_text(secs):
    if secs is None:
        return ""
    if secs <= 0:
        return "ready"
    if secs < 90 * 60:
        return f"in ~{max(1, round(secs / 60))} min"
    if secs < 48 * 3600:
        return f"in ~{secs / 3600:.1f} h".replace(".0 h", " h")
    return f"in ~{secs / 86400:.1f} days".replace(".0 days", " days")


def gap_text(secs):
    if secs < 3600:
        return f"{max(1, round(secs / 60))} min"
    if secs < 48 * 3600:
        return f"{secs / 3600:.1f} h".replace(".0 h", " h")
    return f"{secs / 86400:.1f} days".replace(".0 days", " days")


CATCH_TIERS = ["God", "Omniscient", "Apex", "Transcendent", "Paradox"]


def catch_stats(items, now=None):
    now = now or time.time()
    count, times = {}, {}
    for e in items:
        tier, user, t = e.get("tier") or "", e.get("user") or "?", float(e.get("t", 0))
        if not tier:
            continue
        for who in (user, "All"):
            d, w, a = count.get((who, tier), (0, 0, 0))
            count[(who, tier)] = (d + (now - t < 86400), w + (now - t < 7 * 86400), a + 1)
        times.setdefault(tier, []).append(t)
    tiers = [t for t in CATCH_TIERS if t in times] + sorted(t for t in times if t not in CATCH_TIERS)
    users = sorted({u for u, _ in count if u != "All"},
                   key=lambda u: -sum(count.get((u, t), (0, 0, 0))[2] for t in tiers))
    gap = {}
    for tier, ts in times.items():
        if len(ts) >= 2:
            ts = sorted(ts)
            gap[tier] = (ts[-1] - ts[0]) / (len(ts) - 1)
    return {"users": users, "tiers": tiers, "count": count, "gap": gap}
