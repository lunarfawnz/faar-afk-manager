import difflib
import re

import cv2
import numpy as np

from . import builtin

TIERS = {"god": "God", "omniscient": "Omniscient", "apex": "Apex", "transcendent": "Transcendent"}
LOWER = {"celestial": "Celestial"}
LOWER_VOTES = 2
VOTES = {"transcendent": 4}
VOTES_DEFAULT = 2
VOTE_WINDOW = 15.0
NAME_WAIT = 100.0
READ_FOR = 5.0
COOLDOWN = 40.0


def _stats(img):
    h, w = img.shape[:2]
    f = 320.0 / max(1, w)
    small = cv2.resize(img, (320, max(1, int(h * f))), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.int16)
    hh, s, v = hsv[:, 0], hsv[:, 1], hsv[:, 2]
    return {
        "red": float((((hh <= 8) | (hh >= 172)) & (s > 150) & (v > 60)).mean()),
        "mag": float(((hh >= 140) & (hh <= 165) & (s > 120) & (v > 80)).mean()),
        "navy": float(((hh >= 95) & (hh <= 125) & (s > 150) & (v >= 20) & (v < 70)).mean()),
        "dark": float((v < 40).mean()),
        "dred": float((((hh <= 8) | (hh >= 170)) & (s > 120) & (v >= 12) & (v < 60)).mean()),
        "white": float(((s < 30) & (v > 200)).mean()),
        "green": float(((hh >= 45) & (hh <= 75) & (s > 150) & (v > 150)).mean()),
    }


def _hud(img):
    from . import hallows
    try:
        return bool(hallows.hotbar_layout(img))
    except Exception:
        return False


def cutscene(img):
    if img is None:
        return None
    st = _stats(img)
    if st["green"] > 0.01:
        return None
    if st["navy"] >= 0.5:
        kind = "apex"
    elif st["dark"] >= 0.6 and st["dred"] >= 0.15 and st["red"] < 0.12:
        kind = "transcendent"
    elif st["dred"] >= 0.3 and st["red"] >= 0.1 and st["mag"] < 0.03:
        kind = "omniscient"
    elif st["red"] >= 0.18 and st["white"] >= 0.2 and st["mag"] < 0.03:
        kind = "omniscient"
    elif st["mag"] >= 0.1 and st["dark"] >= 0.4 and st["red"] < 0.05:
        kind = "god"
    else:
        return None
    return None if (_top_buttons(img) or _hud(img)) else kind


def _top_buttons(img):
    h, w = img.shape[:2]
    band = img[int(h * .02):int(h * .10), int(w * .25):int(w * .75)]
    if band.size == 0:
        return False
    hsv = cv2.cvtColor(band, cv2.COLOR_BGR2HSV).astype(np.int16)
    hh, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    green = ((hh >= 45) & (hh <= 75) & (sat >= 120) & (val >= 50)).mean()
    cyan = ((hh >= 85) & (hh <= 100) & (sat >= 120) & (val >= 50)).mean()
    return bool(green >= 0.03 and cyan >= 0.03)


CAUGHT_RE = re.compile(r"caught\W*\[?\s*([A-Za-z]{2,14})\s*[\]\)|}]?\s*(.{1,80})")
JOINERS = ("of", "the", "and", "de", "no")
BANG = "lI1i|!"


def clean_name(raw):
    parts = re.split(r"[!}\])|]", raw)
    raw, ended = parts[0], len(parts) > 1
    words = re.findall(r"[A-Za-z']+", raw)
    runs, cur = [], []
    for wd in words:
        if wd[0].isupper() and len(wd) >= 3:
            cur.append(wd)
        elif cur and wd in JOINERS:
            cur.append(wd)
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    if not runs:
        return ""
    best = runs[-1]
    while best and best[-1] in JOINERS:
        best.pop()
    name = " ".join(best)
    return name + "!" if name and ended and best is runs[-1] else name


def caught_texts(img):
    if img is None or not builtin.ocr_ready():
        return []
    h, w = img.shape[:2]
    sub = img[int(h * .60):int(h * .80), int(w * .36):int(w * .70)]
    if sub.size == 0:
        return []
    f = max(1.5, 2.0 * 1080.0 / max(1, h))
    big = cv2.resize(sub, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
    tess = builtin._OCR["mod"]
    out = []
    for var in (np.where((hsv[..., 1] > 90) & (hsv[..., 2] > 150), 0, 255).astype(np.uint8),
                255 - cv2.cvtColor(big, cv2.COLOR_BGR2GRAY),
                np.where(big.max(axis=2) > 200, 0, 255).astype(np.uint8)):
        try:
            txt = tess.image_to_string(var, config="--psm 6")
        except Exception:
            continue
        flat = " ".join(t.strip() for t in txt.splitlines() if t.strip())
        m = CAUGHT_RE.search(flat)
        if m:
            name = clean_name(m.group(2))
            if name.lower() in {t.lower() for t in TIERS.values()}:
                name = ""
            out.append((m.group(1).strip().title(), name))
    return out


def caught_text(img):
    got = caught_texts(img)
    named = [g for g in got if g[1]]
    return (named or got or [None])[0]


def tier_of(read):
    for kind in TIERS:
        if tier_matches(read, kind):
            return kind
    return None


def lower_tier_of(read):
    if len(re.sub(r"[^a-z]", "", (read or "").lower())) < 5 or tier_of(read):
        return None
    for kind in LOWER:
        if tier_matches(read, kind, LOWER):
            return kind
    return None


def tier_matches(read, kind, table=TIERS):
    want = table[kind].lower()
    got = re.sub(r"[^a-z]", "", read.lower())
    if not got:
        return False
    if want in got or got.startswith(want[:2]):
        return True
    import difflib
    return difflib.SequenceMatcher(None, got[:len(want) + 1], want).ratio() >= 0.6


def best_name(reads, bang=True):
    import difflib
    tiers = {t.lower() for t in TIERS.values()}
    names = [n for n in reads if n and len(n.rstrip("!")) >= 3 and n.rstrip("!").lower() not in tiers]
    if not names:
        return ""
    ended = [n[:-1] for n in names if n.endswith("!")]
    pool = ended or [n.rstrip("!") for n in names]
    late = pool[len(pool) // 2:]
    final = max(set(late), key=lambda n: (sum(difflib.SequenceMatcher(None, n, o).ratio() for o in late),
                                         late.count(n)))
    if bang and len(final) > 3 and final[-1] in BANG and (not ended or final[:-1] in
                                                         {n.rstrip("!") for n in names}):
        final = final[:-1]
    return final


ANNOUNCE_RE = re.compile(r"([A-Za-z0-9_]{3,20})\W{0,3}\s*has\s*just\s*\W?\s*[a-z]?[ao]ught\W{0,2}\s*(.+?)\s+w[il1]th\b",
                         re.I)
PANEL_RIGHT = 0.24
NEXT_ODDS_RE = re.compile(r"\W{0,3}\s*a?\s*\W{0,2}\s*1\s*[/l|]\s*(\d[\d,\.]{2,})")
ODDS_RE = re.compile(r"1\s*[/l|]\s*([\d][\d,\.]{2,})")


def _letter_fills(band, thr):
    dark = (band.max(axis=2) < thr).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats((1 - dark).astype(np.uint8), connectivity=4)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        keep[i] = 3 <= h <= 45 and w <= 60 and a >= 6
    return keep[lab]


def announcement_texts(img):
    if img is None or not builtin.ocr_ready():
        return []
    h, w = img.shape[:2]
    band = img[int(h * .30):int(h * .46)]
    f = 1080.0 / max(1, h)
    if abs(f - 1) > 0.05:
        band = cv2.resize(band, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    tess = builtin._OCR["mod"]
    out = []
    for thr in (45, 70):
        mask = _letter_fills(band, thr)
        if mask.mean() < 0.01:
            continue
        pic = cv2.resize(np.where(mask, 0, 255).astype(np.uint8), None, fx=1.5, fy=1.5,
                         interpolation=cv2.INTER_NEAREST)
        try:
            txt = tess.image_to_string(pic, config="--psm 6")
        except Exception:
            continue
        flat = " ".join(t.strip() for t in txt.splitlines() if t.strip())
        m = ANNOUNCE_RE.search(flat)
        if not m:
            continue
        name = " ".join(wd for wd in re.findall(r"[A-Za-z']+", m.group(2)) if len(wd) >= 2)
        odds = NEXT_ODDS_RE.match(flat[m.end():])
        out.append((m.group(1), name, clean_odds(odds.group(1)) if odds else ""))
    return out


BIG_RE = re.compile(r"(?:a?u[gq]ht|cau\w*|\])\W*(?:\[?\s*[A-Za-z]{2,14}\s*[\]\)\}1l|]+)?\s*(.+?)\s+w[il1]th\b", re.I)
def clean_odds(raw):
    t = re.sub(r"\s", "", str(raw or "")).rstrip(".,")
    m = re.match(r"\d{1,3}(?:[,.]\d{3})+(?!\d)", t)
    if m:
        return m.group(0).replace(".", ",")
    m = re.match(r"(\d{1,3}(?:[,.]\d{3})+)\d", t)
    if m:
        return m.group(1).replace(".", ",")
    if re.fullmatch(r"\d{2,7}", t):
        return f"{int(t):,}"
    return ""


BIG_ODDS_RE = re.compile(r"1\s*[/l|]\s*(\d[\d,\. ]{1,12}\d)\W{0,3}\s*[Cc]")
BIG_ODDS2_RE = re.compile(r"(\d{1,3}(?:[,.]\s?\d{3})+)\W{0,3}\s*Ch[ae]", re.I)
BIG_WAIT = 15.0


def big_lower(flat):
    m = re.search(r"\[\s*([A-Za-z]{4,14})\s*[\]\)\}1l|]", flat)
    return lower_tier_of(m.group(1)) if m else None


def big_texts(img):
    if img is None or not builtin.ocr_ready():
        return []
    h, w = img.shape[:2]
    band = img[int(h * .30):int(h * .50), int(w * .12):int(w * .88)]
    if band.size == 0:
        return []
    f = 2 * 1080.0 / max(1, h)
    big = cv2.resize(band, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
    hh, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    pics = []
    for m in ((((hh <= 8) | (hh >= 172)) & (sat > 150) & (val > 120)),
              ((hh >= 40) & (hh <= 80) & (sat > 150) & (val > 120))):
        if m.mean() >= 0.01:
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            pics.append(np.where(m > 0, 0, 255).astype(np.uint8))
    half = cv2.resize(big, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    for thr in (45, 70):
        mask = _letter_fills(half, thr)
        if mask.mean() >= 0.01:
            pics.append(cv2.resize(np.where(mask, 0, 255).astype(np.uint8), None, fx=1.5, fy=1.5,
                                   interpolation=cv2.INTER_NEAREST))
    tess = builtin._OCR["mod"]
    out = []
    cut = (PANEL_RIGHT - .12) / .76
    for pic in pics:
        pic[:, :int(pic.shape[1] * cut)] = 255
        try:
            flat = " ".join(tess.image_to_string(pic, config="--psm 6").split())
        except Exception:
            continue
        low = big_lower(flat)
        if low:
            out.append(("", "", low))
        odds = BIG_ODDS_RE.search(flat) or BIG_ODDS2_RE.search(flat)
        if odds and clean_odds(odds.group(1)):
            out.append(("", clean_odds(odds.group(1))))
        w_at = re.search(r"\s+w[il1]th\b", flat, re.I)
        if not w_at:
            continue
        before = flat[:w_at.start()]
        if "]" in before:
            before = before[before.rindex("]") + 1:]
        words = [wd for wd in re.findall(r"[A-Za-z']+", before) if len(wd) >= 2 and wd.lower() not in
                 ("you", "have", "caught", "god", "omniscient", "apex", "transcendent", "celestial")][-3:]
        for k in range(1, len(words) + 1):
            out.append((" ".join(words[-k:]), ""))
    return out


PANEL_LINE_RE = re.compile(r"([A-Za-z]{3,14})\W{0,3}\s*[=:-]+\s*\W?\s*1\s*[/l|]\s*(\d[\d,\. ]{1,14}\d)")


PANEL_ORDER = ["paradox", "transcendent", "apex", "omniscient", "god", "ancient", "celestial"]


def panel_reads(img):
    if img is None or not builtin.ocr_ready():
        return {}
    h, w = img.shape[:2]
    band = img[int(h * .24):int(h * .72), :int(w * PANEL_RIGHT)]
    if band.size == 0:
        return {}
    tess = builtin._OCR["mod"]
    out = {}
    for scale, thr in ((1.5, 70), (1.5, 45), (2.0, 70)):
        f = scale * 1080.0 / max(1, h)
        big = cv2.resize(band, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
        mask = _letter_fills(big, thr)
        if mask.mean() < 0.005:
            continue
        try:
            txt = tess.image_to_string(np.where(mask, 0, 255).astype(np.uint8), config="--psm 6")
        except Exception:
            continue
        for line in txt.splitlines():
            for m in PANEL_LINE_RE.finditer(line):
                word = m.group(1).lower()
                tier = max(PANEL_ORDER, key=lambda t: difflib.SequenceMatcher(None, word, t).ratio())
                if difflib.SequenceMatcher(None, word, tier).ratio() < 0.75:
                    continue
                raw = re.sub(r"\s", "", m.group(2))
                odds = clean_odds(raw)
                if odds and odds == raw.rstrip(".,").replace(".", ","):
                    out.setdefault(tier, []).append(odds)
    return out


def _odds_num(odds):
    try:
        return int(odds.replace(",", ""))
    except ValueError:
        return 0


def panel_pick(reads, kind):
    best = {}
    for tier, got in reads.items():
        votes = {o: got.count(o) for o in set(got)}
        top = max(votes, key=votes.get)
        if votes[top] >= 2:
            best[tier] = _odds_num(top)
    if kind not in best:
        return ""
    i = PANEL_ORDER.index(kind)
    rarer = [best[t] for t in PANEL_ORDER[:i] if t in best]
    commoner = [best[t] for t in PANEL_ORDER[i + 1:] if t in best]
    if any(best[kind] >= r for r in rarer) or any(best[kind] <= c for c in commoner):
        return ""
    return f"{best[kind]:,}"


def panel_odds(img, kind):
    return panel_pick(panel_reads(img), kind)


def same_player(read, username):
    import difflib
    a, b = re.sub(r"\W", "", read.lower()), re.sub(r"\W", "", username.lower())
    return bool(a) and (a == b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.75)


KNOWN = {
    "god": ["Riyo Reaper", "Froza", "Inora", "Nekopura II", "Ai Hoshi", "Asani", "Emeliara", "Mokia Akashia",
            "Moon Goddess", "Ronavia", "Mast", "Yaea Mikko", "Modernya", "Angelia", "Aemira", "Rimura Tempesta",
            "Star Goddess"],
    "omniscient": ["Ada Smasher", "Exodia", "Girlyfang", "Rora Mercuri", "Ame Chan", "Griffina", "Guthia", "Lella",
                   "Mokia II", "Remielle"],
    "apex": ["Ishmaela", "Witch Of Darkness", "Hayaki", "Cinderia", "Kurumo"],
    "transcendent": ["Furin", "Ada", "Akito Nemu", "Lina Oblivion", "Aby"],
    "paradox": ["Kurozane", "Porcelaine & Mistress", "Entity"],
}
MATCH_MIN = 0.75
OTHER_TIER = 0.15


def _flat(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _closeness(read, known):
    import difflib
    r, k = _flat(read.rstrip("!")), _flat(known)
    if len(r) < 3 or not k:
        return 0.0
    best = 0.0
    words = re.findall(r"[a-z0-9]+", known.lower())
    for n in range(1, len(words)):
        if r == "".join(words[:n]):
            best = 0.8
    for cand in {r, r[:-1] if len(r) > 3 and r[-1] in "li1" else r}:
        best = max(best, difflib.SequenceMatcher(None, cand, k).ratio())
        if len(cand) >= 4 and k.startswith(cand):
            best = max(best, 0.6 + 0.4 * len(cand) / len(k))
    return best


def match_known(reads, kind=None, strict=False):
    reads = [r for r in reads if r and len(_flat(r)) >= 3]
    if not reads:
        return None
    scores = []
    for tier, names in KNOWN.items():
        if strict and kind and tier != kind:
            continue
        for known in names:
            each = [_closeness(r, known) for r in reads]
            top = max(each)
            if top < MATCH_MIN:
                continue
            total = sum(c for c in each if c >= MATCH_MIN) - (OTHER_TIER * len(reads) if kind and tier != kind
                                                             else 0)
            scores.append((total, top, known, tier))
    if not scores:
        return None
    total, top, known, tier = max(scores)
    return known, tier, top
