import re

import cv2
import numpy as np

from . import builtin

# The three catch cutscenes, recognised by how the whole screen looks while the game's HUD is hidden:
#   omniscient: "IT KNOWS / NEVER SIN AGAIN", a red figure on dark red, then a white island under a red sky
#   apex:       a deep-blue starfield ("APEX", depth counter, kanji), then a pale-blue island
#   god:        "ARE YOU A GOD?", a pink figure on dark purple
#   transcendent: about a minute of near-black screens with a faint dark-red glow (hell names, kanji,
#                 white shapes, a red seal, "TRANSCENDENT"), then a pale island under a dark red sky
TIERS = {"god": "God", "omniscient": "Omniscient", "apex": "Apex", "transcendent": "Transcendent"}  # rarity order
# Tiers below the rare ones whose cutscenes can look like a rare one (Celestial's dark-blue starfield passes for
# Apex). A catch message naming one of these cancels the notification.
LOWER = {"celestial": "Celestial"}
LOWER_VOTES = 2   # readings of a lower tier needed to cancel, so one misread can't drop a real catch
VOTES = {"transcendent": 4}  # it has short red flashes that look like Omniscient, so it needs a longer look
VOTES_DEFAULT = 2
VOTE_WINDOW = 15.0
NAME_WAIT = 100.0
READ_FOR = 5.0  # keep reading this long after the name first shows up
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
        "navy": float(((hh >= 95) & (hh <= 125) & (s > 150) & (v >= 20) & (v < 70)).mean()),  # v>=20: not the
        # near-black blue of Roblox's loading screen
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
    """Which catch cutscene this frame belongs to, or None."""
    if img is None:
        return None
    st = _stats(img)
    if st["green"] > 0.01:  # the game's green buttons are hidden during a cutscene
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
    """The SHOPS (green) and PLOT (cyan) buttons at the top: hidden during a cutscene. Checked with a low
    brightness bar, because a menu or a Robux pop-up dims them (Hell's Gates' red sky behind a dimmed rebirth
    menu otherwise looks like the Transcendent cutscene)."""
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
BANG = "lI1i|!"  # how the "!" after the name tends to come out


def clean_name(raw):
    """Keeps the character name: the last run of Capitalised words (small joining words like 'of' allowed).
    The name is the last thing before the "!", and stray marks from the background come before it."""
    parts = re.split(r"[!}\])|]", raw)
    raw, ended = parts[0], len(parts) > 1   # ended: the "!" after the name was seen as a mark, not a letter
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
    """Every reading of the "You have caught [Tier] Name!" notice in this frame, as (tier, name) pairs."""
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
    """Which rare tier the notice's [Tier] text names, or None."""
    for kind in TIERS:
        if tier_matches(read, kind):
            return kind
    return None


def lower_tier_of(read):
    """Which lower (not notified) tier the [Tier] text names, or None."""
    if len(re.sub(r"[^a-z]", "", (read or "").lower())) < 5 or tier_of(read):
        return None   # a short scrap like "Ce" could be anything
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
    """reads: names in the order they were read. The notice types itself out letter by letter, so early reads
    are cut short; the final text is the reading that agrees best with the later ones.

    The box always ends the name with "!". Reads ending in "!" saw it as a mark, so their name is complete and
    trusted first. Otherwise the reader turned the "!" into a letter (usually "l", as in "Exodial" for
    "Exodia!"), so that last letter is dropped. bang=False for text with no "!" after the name."""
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
        final = final[:-1]   # the "!" read as a letter (sometimes as "l" and "!" both)
    return final


# The big server-wide announcement, e.g. "falselies Has just Caught Yaea Mikko With a 1/71,571 Chance!".
# God catches show this instead of the "You have caught" box. It's a wide pixel font with a thick black outline
# whose colour flashes, so the letters are found from their outlines rather than their colour.
ANNOUNCE_RE = re.compile(r"([A-Za-z0-9_]{3,20})\W{0,3}\s*has\s*just\s*\W?\s*[a-z]?[ao]ught\W{0,2}\s*(.+?)\s+w[il1]th\b",
                         re.I)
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
    """Readings of the big announcement in this frame, as (catcher, name, odds) tuples."""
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
        odds = ODDS_RE.search(flat[m.end():])
        out.append((m.group(1), name, odds.group(1).rstrip(".,") if odds else ""))
    return out


# The big "You Have Caught [God] Riyo Reaper With a 1/77,401 Chance!" text across the middle of the screen.
# Every rare tier shows it right after the cutscene (God catches show only this, no box). It flashes between
# colours and sits over busy backgrounds, so it's read several ways and the name is checked against KNOWN.
BIG_RE = re.compile(r"(?:a?u[gq]ht|cau\w*|\])\W*(?:\[?\s*[A-Za-z]{2,14}\s*[\]\)\}1l|]+)?\s*(.+?)\s+w[il1]th\b", re.I)
BIG_ODDS_RE = re.compile(r"1\s*[/l|]\s*(\d[\d,\. ]{1,12}\d)\W{0,3}\s*[Cc]")
BIG_ODDS2_RE = re.compile(r"(\d{1,3}(?:[,.]\s?\d{3})+)\W{0,3}\s*Ch[ae]", re.I)   # "1/" misread
BIG_WAIT = 15.0   # after the first name reading, keep looking this long for the "1/N Chance" text


def big_lower(flat):
    """The lower tier named as "[Celestial]" in the big text, or None."""
    m = re.search(r"\[\s*([A-Za-z]{4,14})\s*[\]\)\}1l|]", flat)
    return lower_tier_of(m.group(1)) if m else None


def big_texts(img):
    """Readings of the big catch text in this frame, as (name, odds) tuples (either may be "").
    A lower tier named in it ("[Celestial]") comes back as ("", "", tier)."""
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
    for m in ((((hh <= 8) | (hh >= 172)) & (sat > 150) & (val > 120)),     # red letters
              ((hh >= 40) & (hh <= 80) & (sat > 150) & (val > 120))):        # green letters
        if m.mean() >= 0.01:
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            pics.append(np.where(m > 0, 0, 255).astype(np.uint8))
    half = cv2.resize(big, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    for thr in (45, 70):   # letters found from their black outline, whatever colour they are
        mask = _letter_fills(half, thr)
        if mask.mean() >= 0.01:
            pics.append(cv2.resize(np.where(mask, 0, 255).astype(np.uint8), None, fx=1.5, fy=1.5,
                                   interpolation=cv2.INTER_NEAREST))
    tess = builtin._OCR["mod"]
    out = []
    for pic in pics:
        try:
            flat = " ".join(tess.image_to_string(pic, config="--psm 6").split())
        except Exception:
            continue
        low = big_lower(flat)
        if low:
            out.append(("", "", low))
        odds = BIG_ODDS_RE.search(flat) or BIG_ODDS2_RE.search(flat)
        if odds:
            out.append(("", re.sub(r"\s", "", odds.group(1)).rstrip(".,")))
        w_at = re.search(r"\s+w[il1]th\b", flat, re.I)
        if not w_at:
            continue
        before = flat[:w_at.start()]
        if "]" in before:
            before = before[before.rindex("]") + 1:]
        words = [wd for wd in re.findall(r"[A-Za-z']+", before) if len(wd) >= 2 and wd.lower() not in
                 ("you", "have", "caught", "god", "omniscient", "apex", "transcendent", "celestial")][-3:]
        # The name is the last word or two before "With"; each ending is offered, KNOWN picks the real one
        for k in range(1, len(words) + 1):
            out.append((" ".join(words[-k:]), ""))
    return out


def same_player(read, username):
    import difflib
    a, b = re.sub(r"\W", "", read.lower()), re.sub(r"\W", "", username.lower())
    return bool(a) and (a == b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.75)


# Every rare character in the game, by tier. What the reader saw is matched against these, so a stray letter
# (the "!" read as "l") or a name read part-way through typing out still gives the right name.
# A new character only needs adding here; until then the reading is used as it is.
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
MATCH_MIN = 0.75     # a reading has to be at least this close to a known name to count for it
OTHER_TIER = 0.15    # a name from another tier than the cutscene's needs to match this much better


def _flat(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _closeness(read, known):
    """How well one reading fits a known name (0..1)."""
    import difflib
    r, k = _flat(read.rstrip("!")), _flat(known)
    if len(r) < 3 or not k:
        return 0.0
    best = 0.0
    words = re.findall(r"[a-z0-9]+", known.lower())
    # Only the first word(s) were read ("Ame" for "Ame Chan": the box wraps the rest onto the next line or
    # hasn't typed it yet). A whole leading word counts; the tier check keeps "Ada" and "Ada Smasher" apart.
    for n in range(1, len(words)):
        if r == "".join(words[:n]):
            best = 0.8
    for cand in {r, r[:-1] if len(r) > 3 and r[-1] in "li1" else r}:   # with and without the "!"-as-letter
        best = max(best, difflib.SequenceMatcher(None, cand, k).ratio())
        if len(cand) >= 4 and k.startswith(cand):   # cut off while the box was still typing it out
            best = max(best, 0.6 + 0.4 * len(cand) / len(k))
    return best


def match_known(reads, kind=None, strict=False):
    """The known name that best fits all the readings, as (name, tier, closeness), or None.
    Each reading votes for the names it's close to; later full readings outweigh early partial ones.
    strict: kind came from the catch message itself, so only that tier's names are considered."""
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
