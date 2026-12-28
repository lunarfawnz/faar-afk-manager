import os
import re
import shutil
import subprocess
import sys
import threading
import zipfile

import requests

from .version import __version__, REPO
from . import storage

API_LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"
ZIPBALL = f"https://api.github.com/repos/{REPO}/zipball"
TIMEOUT = 12


def is_frozen():
    return getattr(sys, "frozen", False)


def _app_dir():
    if is_frozen():
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def has_git():
    return os.path.isdir(os.path.join(_app_dir(), ".git")) and shutil.which("git") is not None


def _nums(tag):
    parts = re.findall(r"\d+", tag or "")
    return tuple(int(p) for p in parts[:4]) or (0,)


def is_newer(latest, current=__version__):
    return _nums(latest) > _nums(current)


def check():
    try:
        r = requests.get(API_LATEST, timeout=TIMEOUT,
                         headers={"Accept": "application/vnd.github+json"})
        if r.status_code != 200:
            return None
        data = r.json()
        tag = data.get("tag_name") or data.get("name") or ""
        version = re.sub(r"^v", "", tag)
        exe_url = None
        for a in data.get("assets", []):
            if a.get("name", "").lower().endswith(".exe"):
                exe_url = a.get("browser_download_url")
                break
        return {"version": version, "tag": tag, "notes": data.get("body", "") or "",
                "exe_url": exe_url, "newer": is_newer(version)}
    except Exception:
        return None


API_RELEASES = f"https://api.github.com/repos/{REPO}/releases?per_page=30"


def notes_since(current=__version__):
    try:
        r = requests.get(API_RELEASES, timeout=TIMEOUT, headers={"Accept": "application/vnd.github+json"})
        if r.status_code != 200:
            return []
        out = []
        for rel in r.json():
            if rel.get("draft") or rel.get("prerelease"):
                continue
            tag = rel.get("tag_name") or ""
            if is_newer(tag, current):
                out.append((re.sub(r"^v", "", tag), (rel.get("body") or "").strip()))
        out.sort(key=lambda x: _nums(x[0]), reverse=True)
        return out
    except Exception:
        return []


def local_changelog():
    base = getattr(sys, "_MEIPASS", None) or _app_dir()
    for path in (os.path.join(base, "CHANGELOG.md"), os.path.join(_app_dir(), "CHANGELOG.md")):
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        return re.sub(r"(?ms)^## Next\s*$.*?(?=^## |\Z)", "", text)
    return ""


def _download(url, dest, progress=None):
    with requests.get(url, stream=True, timeout=TIMEOUT * 3) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        done = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=262144):
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    if progress and total:
                        progress(done / total)
    return os.path.getsize(dest)


def _clean_env():
    env = {k: v for k, v in os.environ.items()
           if not (k.startswith("_MEI") or k.startswith("_PYI")
                   or k in ("TCL_LIBRARY", "TK_LIBRARY", "TESSDATA_PREFIX"))}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def update_exe(info, progress=None):
    url = info.get("exe_url")
    if not url:
        raise RuntimeError("That release has no .exe attached.")
    exe = os.path.abspath(sys.executable)
    folder = os.path.dirname(exe)
    stage = os.path.join(storage.DATA_DIR, "update")
    os.makedirs(stage, exist_ok=True)
    new_exe = os.path.join(stage, "FAAR Manager.new.exe")
    try:
        os.remove(new_exe)
    except OSError:
        pass
    size = _download(url, new_exe, progress)
    if size < 1_000_000:
        os.remove(new_exe)
        raise RuntimeError("The download looks incomplete. Try again.")
    old_exe = os.path.join(folder, "FAAR Manager.old.exe")
    bat = os.path.join(stage, "_faar_update.bat")
    name = os.path.basename(exe)
    script = (
        "@echo off\r\n"
        "chcp 65001 >nul\r\n"
        "setlocal\r\n"
        ":wait\r\n"
        f'tasklist /fi "imagename eq {name}" | find /i "{name}" >nul && (timeout /t 1 >nul & goto wait)\r\n'
        f'move /y "{exe}" "{old_exe}" >nul\r\n'
        f'move /y "{new_exe}" "{exe}" >nul\r\n'
        f'if not exist "{exe}" move /y "{old_exe}" "{exe}" >nul\r\n'
        f'if exist "{new_exe}" start "" explorer /select,"{new_exe}"\r\n'
        f'start "" "{exe}"\r\n'
        'del "%~f0"\r\n'
    )
    with open(bat, "w", encoding="utf-8") as f:
        f.write(script)
    subprocess.Popen(["cmd", "/c", bat], creationflags=0x08000000, env=_clean_env())
    return True


def update_source(progress=None, tag=None):
    folder = _app_dir()
    if has_git():
        steps = [["git", "-C", folder, "fetch", "--tags", "origin"]]
        steps.append(["git", "-C", folder, "merge", "--ff-only", tag] if tag else
                     ["git", "-C", folder, "pull", "--ff-only"])
        for cmd in steps:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if out.returncode != 0:
                raise RuntimeError("git failed: " + (out.stderr.strip() or out.stdout.strip())[:200])
        return f"Updated to {tag or 'the latest code'}. Restart to apply."
    tmp_zip = os.path.join(folder, "_faar_update.zip")
    _download(f"{ZIPBALL}/{tag}" if tag else ZIPBALL, tmp_zip, progress)
    with zipfile.ZipFile(tmp_zip) as z:
        root = z.namelist()[0].split("/")[0]
        extract_to = os.path.join(folder, "_faar_update_tmp")
        shutil.rmtree(extract_to, ignore_errors=True)
        z.extractall(extract_to)
    src = os.path.join(extract_to, root)
    for name in os.listdir(src):
        if name == "data":
            continue
        s, d = os.path.join(src, name), os.path.join(folder, name)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)
    shutil.rmtree(extract_to, ignore_errors=True)
    os.remove(tmp_zip)
    return "Downloaded the latest files. Restart to apply."


def restart():
    if is_frozen():
        subprocess.Popen([sys.executable], env=_clean_env())
    else:
        subprocess.Popen([sys.executable, os.path.join(_app_dir(), "main.py")])
    os._exit(0)
