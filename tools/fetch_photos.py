#!/usr/bin/env python3
"""
Fetch real, freely licensed car photographs from Wikimedia Commons.

For every car in the Heritage Motors catalogue this script:

1. Searches Commons for the model.
2. Keeps only files with a free licence (public domain, CC0, CC BY, CC BY-SA).
3. Rejects obvious non-photos (replicas, model cars, logos, engines, ...).
4. Ranks the remaining candidates and downloads up to four: three exterior
   views and, where available, an interior shot.
5. Centre-crops each to 4:3, resizes to 1600x1200, strips metadata, and writes
   it to photos/<car-id>-<n>.jpg -- the exact names the site already expects.
6. Regenerates CREDITS.md and credits.html from the licence metadata.

Usage
    python3 tools/fetch_photos.py                 # all 25 cars
    python3 tools/fetch_photos.py --only porsche-356-speedster,ferrari-250-gto
    python3 tools/fetch_photos.py --refresh       # ignore cached API responses
    python3 tools/fetch_photos.py --dry-run       # show picks, download nothing

Requires Pillow:  pip install pillow

Only free licences are accepted. CC BY and CC BY-SA files require the
attribution recorded in CREDITS.md / credits.html, which this script keeps in
sync. Review the picks visually before publishing; the script cannot judge
composition or confirm the exact camera angle.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS_DIR = os.path.join(ROOT, "photos")
CACHE_DIR = os.path.join(os.environ.get("TMPDIR", "/tmp"), "opencode", "hm-commons-cache")
TEMPLATE = os.path.join(ROOT, "tools", "credits_template.html")
SIZE = (1600, 1200)
MAX_BYTES = 320 * 1024
API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = (
    "HeritageMotors/1.0 "
    "(https://heritagemotors.example; concierge@heritagemotors.example) python-urllib"
)

# --------------------------------------------------------------------------
# Catalogue: search query + title filters + editorial preferences
# --------------------------------------------------------------------------
# `require`  -- list of groups; every group must match at least one alternative.
# `prefer`   -- phrases that raise a candidate's rank.
# `reject`   -- phrases that disqualify a candidate for this car.
CARS = [
    dict(
        id="porsche-356-speedster", name="1955 Porsche 356 Speedster",
        query="Porsche 356 Speedster", require=[["356"], ["speedster"]],
        prefer=["speedster", "356 a", "356 pre a"], reject=[],
    ),
    dict(
        id="porsche-356-carrera", name="1956 Porsche 356 Carrera",
        query="Porsche 356 Carrera", require=[["356"], ["carrera"]],
        prefer=["carrera", "356 a", "gs"], reject=["911", "904", "550"],
    ),
    dict(
        id="porsche-550-spyder", name="1955 Porsche 550 Spyder",
        query="Porsche 550 Spyder", require=[["550"], ["spyder"]],
        prefer=["spyder", "550"], reject=[],
    ),
    dict(
        id="porsche-911-1964", name="1964 Porsche 911",
        query="Porsche 911 1964", require=[["911"], ["1964", "1965", "swb", "2 0", "classic", "urmodell", "early"]],
        prefer=["1964", "1965", "classic", "swb", "urmodell", "2 0"],
        reject=["901", "930", "964", "991", "992", "993", "996", "997",
                "918", "959", "962", "935", "956", "carrera rs", "gt3", "turbo",
                "carrera 3 2", "3 2", "sc", "introduced", "two door",
                "1966", "1967", "1968", "1969", "1970", "1971", "1972", "1973",
                "1974", "1975", "1976", "1977", "1978", "1979", "1980", "1981",
                "1982", "1983", "1984", "1985", "1986", "1987", "1988", "1989"],
    ),
    dict(
        id="porsche-911-carrera-rs-27", name="1973 Porsche 911 Carrera RS 2.7",
        query="Porsche 911 Carrera RS 2.7", require=[["911"], ["rs"]],
        prefer=["2 7", "carrera rs", "rs 2 7"],
        reject=["901", "930", "964", "991", "992", "993", "996", "997",
                "918", "959", "962", "935", "956", "gt3"],
    ),
    dict(
        id="ferrari-166-mm-barchetta", name="1949 Ferrari 166 MM Barchetta",
        query="Ferrari 166 MM Barchetta", require=[["166"]],
        prefer=["barchetta", "mm", "tour de france"], reject=["inter"],
    ),
    dict(
        id="ferrari-250-gt-lusso", name="1963 Ferrari 250 GT Berlinetta Lusso",
        query="Ferrari 250 GT Lusso", require=[["250"], ["lusso"]],
        prefer=["lusso", "berlinetta"], reject=[],
    ),
    dict(
        id="ferrari-250-gt-california-spyder",
        name="1961 Ferrari 250 GT California Spyder",
        query="Ferrari 250 GT California Spyder", require=[["250"], ["california"]],
        prefer=["california", "spyder", "swb", "1961"], reject=["lwb"],
    ),
    dict(
        id="ferrari-250-testa-rossa", name="1958 Ferrari 250 Testa Rossa",
        query="Ferrari 250 Testa Rossa", require=[["250"], ["testa"]],
        prefer=["testa rossa", "tr"], reject=[],
    ),
    dict(
        id="ferrari-250-gto", name="1962 Ferrari 250 GTO",
        query="Ferrari 250 GTO", require=[["250"], ["gto"]],
        prefer=["gto", "1962", "series 1"], reject=["64", "330"],
    ),
    dict(
        id="mercedes-540k-special-roadster",
        name="1937 Mercedes-Benz 540K Special Roadster",
        query="Mercedes-Benz 540K", require=[["540k", "540 k"]],
        prefer=["special roadster", "roadster", "w29"],
        reject=["autobahnkurier", "autobahn kurier"],
    ),
    dict(
        id="mercedes-300sl-gullwing", name="1955 Mercedes-Benz 300 SL Gullwing",
        query="Mercedes-Benz 300 SL Gullwing", require=[["300"], ["sl"]],
        prefer=["gullwing", "gull wing", "w198", "coupe"], reject=["roadster"],
    ),
    dict(
        id="mercedes-190sl", name="1957 Mercedes-Benz 190 SL",
        query="Mercedes-Benz 190 SL", require=[["190"], ["sl"]],
        prefer=["190 sl", "w121"], reject=["sls", "slk", "slr"],
    ),
    dict(
        id="mercedes-300sl-roadster", name="1958 Mercedes-Benz 300 SL Roadster",
        query="Mercedes-Benz 300 SL Roadster", require=[["300"], ["sl"], ["roadster"]],
        prefer=["roadster", "w198"], reject=["gullwing", "gull wing", "umbau", "sls"],
    ),
    dict(
        id="mercedes-280sl-pagoda", name="1969 Mercedes-Benz 280 SL Pagoda",
        query="Mercedes-Benz 280 SL Pagoda", require=[["280"], ["sl"]],
        prefer=["pagoda", "w113"], reject=["sls", "slk", "slr"],
    ),
    dict(
        id="jaguar-xk120", name="1951 Jaguar XK120",
        query="Jaguar XK120", require=[["xk120", "xk 120"]],
        prefer=["xk120", "roadster", "ots", "fhc"],
        reject=["xk140", "xk150", "xk 140", "xk 150", "xk ss"],
    ),
    dict(
        id="jaguar-c-type", name="1952 Jaguar C-Type",
        query="Jaguar C-Type", require=[["c type"]],
        prefer=["c type", "xkc"], reject=["d type", "e type", "xj"],
    ),
    dict(
        id="jaguar-d-type", name="1955 Jaguar D-Type",
        query="Jaguar D-Type", require=[["d type"]],
        prefer=["d type", "xk ss"], reject=["c type", "e type", "xj"],
    ),
    dict(
        id="jaguar-e-type-series-1", name="1961 Jaguar E-Type Series 1",
        query="Jaguar E-Type Series 1", require=[["e type"]],
        prefer=["series 1", "series i", "s1", "3 8", "4 2", "coupe", "roadster"],
        reject=["series 2", "series 3", "series ii", "series iii", "v12"],
    ),
    dict(
        id="jaguar-xj6-series-1", name="1969 Jaguar XJ6 Series 1",
        query="Jaguar XJ6 Series 1", require=[["xj6", "xj 6"]],
        prefer=["series 1", "series i", "s1"], reject=["xj40", "xj8", "xj12", "xj 12"],
    ),
    dict(
        id="rolls-royce-silver-ghost", name="1912 Rolls-Royce Silver Ghost",
        query="Rolls-Royce Silver Ghost", require=[["silver ghost"]],
        prefer=["silver ghost", "1907", "1912", "40 50"], reject=[],
    ),
    dict(
        id="rolls-royce-phantom-i", name="1928 Rolls-Royce Phantom I",
        query="Rolls-Royce Phantom I", require=[["phantom"]],
        prefer=["phantom i", "new phantom"],
        reject=["phantom ii", "phantom iii", "phantom iv", "phantom v",
                "phantom vi", "phantom vii", "phantom viii"],
    ),
    dict(
        id="rolls-royce-phantom-ii", name="1933 Rolls-Royce Phantom II",
        query="Rolls-Royce Phantom II", require=[["phantom"]],
        prefer=["phantom ii", "phantom 2"],
        reject=["phantom iii", "phantom iv", "phantom v", "phantom vi",
                "phantom vii", "phantom viii"],
    ),
    dict(
        id="rolls-royce-silver-cloud", name="1957 Rolls-Royce Silver Cloud",
        query="Rolls-Royce Silver Cloud", require=[["silver cloud"]],
        prefer=["silver cloud", "series i", "series 1"],
        reject=["cloud ii", "cloud iii", "series ii", "series iii"],
    ),
    dict(
        id="rolls-royce-silver-shadow", name="1967 Rolls-Royce Silver Shadow",
        query="Rolls-Royce Silver Shadow", require=[["silver shadow"]],
        prefer=["silver shadow", "series 1", "series i"], reject=[],
    ),
]

GLOBAL_REJECT = [
    "replica", "recreation", "re creation", "nachbau", "kit car", "model car",
    "diecast", "die cast", "toy", "slot car", "1 18", "1 43", "1 24", "1 12",
    "1 32", "1 87", "modell", "cmc", "scale model", "miniature",
    "logo", "badge", "emblem", "mascot", "hood ornament", "engine", "motorraum",
    "engine bay", "chassis", "blueprint", "drawing", "poster", "stamp", "coin",
    "patent", "advertisement", "brochure", "manual",
]

INTERIOR = [
    "interior", "innenraum", "innere", "cockpit", "dashboard", "armaturenbrett",
    "instrument panel", "instrument cluster", "steering wheel", "cabin",
    "seats", "seat", "inside",
]

FRONT = ["front", "vorder", "frontansicht", "front view", "front 3 4"]
SIDE = ["side", "seite", "seitenansicht", "profile", "profil", "side view"]
REAR = ["rear", "heck", "hinten", "back", "rear view", "rear 3 4"]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", text.lower())).strip()


def has_phrase(haystack: str, phrase: str) -> bool:
    return f" {phrase} " in f" {haystack} "


def any_phrase(haystack: str, phrases) -> bool:
    return any(has_phrase(haystack, p) for p in phrases)


def matches_requirements(haystack: str, groups) -> bool:
    return all(any(has_phrase(haystack, alt) for alt in group) for group in groups)


def licence_rank(short_name: str) -> int:
    name = (short_name or "").lower()
    if not name:
        return 0
    if "public domain" in name or "cc0" in name or "no restrictions" in name:
        return 3
    if re.search(r"cc[ -]by[ -]sa", name):
        return 2
    if re.search(r"cc[ -]by", name):
        return 2
    if "copyright expired" in name:
        return 3
    return 0


def strip_html(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


class Candidate:
    def __init__(self, page):
        info = page["imageinfo"][0]
        meta = info.get("extmetadata", {})
        self.title = page["title"]
        self.pageid = page.get("pageid")
        self.width = info.get("width", 0)
        self.height = info.get("height", 0)
        self.thumburl = info.get("thumburl") or info.get("url")
        self.descriptionurl = info.get("descriptionurl") or (
            "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(page["title"].replace(" ", "_"))
        )
        self.artist = strip_html(meta.get("Artist", {}).get("value", "")) or "Unknown author"
        self.licence = meta.get("LicenseShortName", {}).get("value", "") or "See source"
        self.licence_url = meta.get("LicenseUrl", {}).get("value", "") or self.descriptionurl
        self.norm = normalise(self.title)

    @property
    def aspect(self) -> float:
        return (self.width / self.height) if self.height else 0.0

    @property
    def is_interior(self) -> bool:
        return any_phrase(self.norm, INTERIOR)

    @property
    def angle(self) -> str:
        if self.is_interior:
            return "interior"
        if any_phrase(self.norm, FRONT):
            return "front"
        if any_phrase(self.norm, SIDE):
            return "side"
        if any_phrase(self.norm, REAR):
            return "rear"
        return "exterior"


def candidate_score(c: Candidate, prefer) -> float:
    ar = c.aspect
    ar_score = max(0.0, 1.0 - abs(ar - 1.5) / 1.5)  # 3:2 crops closest to 4:3
    res_score = min(max(c.width, 0), 2400) / 2400.0
    pref_hits = sum(1 for p in prefer if has_phrase(c.norm, p))
    return licence_rank(c.licence) * 3 + ar_score * 4 + res_score * 2 + pref_hits * 2


def http_json(url: str, tries: int = 6) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    delay = 4.0
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < tries:
                retry_after = exc.headers.get("Retry-After")
                wait = float(retry_after) if retry_after and retry_after.isdigit() else delay
                print(f"    HTTP {exc.code}; waiting {wait:.0f}s (attempt {attempt}/{tries})")
                time.sleep(wait)
                delay *= 2
                continue
            raise
    raise RuntimeError(f"Failed to fetch {url}")


def _search(query: str, cache_key: str, limit: int, refresh: bool) -> list[dict]:
    """Run one Commons search and return the raw pages, cached to disk."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_path = os.path.join(CACHE_DIR, cache_key + ".json")
    if os.path.exists(cache_path) and not refresh:
        with open(cache_path, encoding="utf-8") as fh:
            payload = json.load(fh)
    else:
        params = {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": query + " filetype:bitmap",
            "gsrnamespace": "6",
            "gsrlimit": str(limit),
            "prop": "imageinfo",
            "iiprop": "url|size|extmetadata",
            "iiurlwidth": "1600",
        }
        payload = http_json(API + "?" + urllib.parse.urlencode(params))
        with open(cache_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh)
        time.sleep(2.0)

    pages = payload.get("query", {}).get("pages", {})
    return sorted(pages.values(), key=lambda p: p.get("index", 0))


def fetch_candidates(car: dict, refresh: bool) -> list[Candidate]:
    raw = _search(car["query"], car["id"], 40, refresh)
    # A targeted interior search fills slot 4 far more reliably than the
    # general search, which ranks exterior beauty shots first.
    raw += _search(car["query"] + " interior", car["id"] + "-interior", 15, refresh)

    candidates = []
    seen = set()
    for page in raw:
        if "imageinfo" not in page:
            continue
        c = Candidate(page)
        if c.title in seen:
            continue
        seen.add(c.title)
        if not c.thumburl:
            continue
        if c.width < 1200 or c.height < 700:
            continue
        if not (1.15 <= c.aspect <= 2.8):
            continue
        if licence_rank(c.licence) == 0:
            continue
        if any_phrase(c.norm, GLOBAL_REJECT):
            continue
        if not matches_requirements(c.norm, car["require"]):
            continue
        if any_phrase(c.norm, car["reject"]):
            continue
        candidates.append(c)
    return candidates


def choose(car: dict, candidates: list[Candidate]):
    """Return three exterior picks (front/side/rear where possible) and an interior pick."""
    scored = sorted(candidates, key=lambda c: candidate_score(c, car["prefer"]), reverse=True)
    exteriors = [c for c in scored if not c.is_interior]
    interiors = [c for c in scored if c.is_interior]

    picks = []
    used = set()

    def take(predicate):
        for c in exteriors:
            if c.title not in used and predicate(c):
                picks.append(c)
                used.add(c.title)
                return True
        return False

    if exteriors:
        front = next((c for c in exteriors if c.angle == "front"), None)
        first = front or exteriors[0]
        picks.append(first)
        used.add(first.title)

    if not take(lambda c: c.angle == "side"):
        take(lambda c: True)
    if not take(lambda c: c.angle == "rear"):
        take(lambda c: True)

    interior = interiors[0] if interiors else None
    return picks, interior, scored


def download(url: str, dest: str, tries: int = 4) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    delay = 3.0
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                data = response.read()
            with open(dest, "wb") as fh:
                fh.write(data)
            return
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            code = getattr(exc, "code", None)
            if attempt < tries and (code is None or code in (429, 500, 502, 503, 504)):
                print(f"    download issue ({exc}); retrying in {delay:.0f}s")
                time.sleep(delay)
                delay *= 2
                continue
            raise


def process(src: str, dest: str) -> None:
    with Image.open(src) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        image = ImageOps.fit(image, SIZE, Image.LANCZOS, centering=(0.5, 0.5))
        quality = 82
        while True:
            image.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)
            if os.path.getsize(dest) <= MAX_BYTES or quality <= 44:
                break
            quality -= 6


def materialise(car: dict, picks, interior, scored, refresh: bool):
    """Download the chosen photos into photos/<id>-1..4.jpg. Returns credit rows."""
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    tmp = os.path.join(CACHE_DIR, "tmp-" + car["id"] + ".jpg")

    slots = []  # list of (candidate, dest)
    exterior_pool = [c for c in picks]
    # add remaining exteriors as fallbacks, then interiors
    for c in scored:
        if not c.is_interior and c not in exterior_pool:
            exterior_pool.append(c)
    interior_pool = [c for c in scored if c.is_interior]

    def try_slot(candidate, dest):
        download(candidate.thumburl, tmp)
        process(tmp, dest)
        if os.path.exists(tmp):
            os.remove(tmp)
        return True

    # Slots 1-3: exterior views.
    for i in range(3):
        dest = os.path.join(PHOTOS_DIR, f"{car['id']}-{i + 1}.jpg")
        placed = False
        while exterior_pool:
            candidate = exterior_pool.pop(0)
            if any(candidate.title == c.title for c, _ in slots):
                continue
            try:
                print(f"    {i + 1}. {candidate.title[5:]}")
                try_slot(candidate, dest)
                slots.append((candidate, dest))
                placed = True
                break
            except Exception as exc:  # noqa: BLE001 - keep going on network failures
                print(f"       failed: {exc}")
        if not placed:
            if slots:
                shutil.copyfile(slots[0][1], dest)
                slots.append((slots[0][0], dest))
            else:
                raise RuntimeError(f"No usable exterior photo for {car['id']}")

    # Slot 4: interior when available, then a fourth exterior, then reuse photo 1.
    dest = os.path.join(PHOTOS_DIR, f"{car['id']}-4.jpg")
    placed = False
    used_titles = {c.title for c, _ in slots}
    for candidate in interior_pool:
        if candidate.title in used_titles:
            continue
        try:
            print(f"    4. {candidate.title[5:]}")
            try_slot(candidate, dest)
            slots.append((candidate, dest))
            placed = True
            break
        except Exception as exc:  # noqa: BLE001
            print(f"       failed: {exc}")
    if not placed:
        for candidate in exterior_pool:
            if candidate.title in used_titles:
                continue
            try:
                print(f"    4. {candidate.title[5:]} (extra exterior)")
                try_slot(candidate, dest)
                slots.append((candidate, dest))
                placed = True
                break
            except Exception as exc:  # noqa: BLE001
                print(f"       failed: {exc}")
    if not placed:
        shutil.copyfile(slots[0][1], dest)
        slots.append((slots[0][0], dest))

    return slots


def write_credits(rows: list[dict]) -> None:
    today = date.today().isoformat()
    by_car: dict[str, list[dict]] = {}
    for row in rows:
        by_car.setdefault(row["car_name"], []).append(row)

    lines = [
        "# Photo Credits",
        "",
        "All vehicle photographs on this site come from [Wikimedia Commons](https://commons.wikimedia.org/) "
        "and are used under the free licences listed below. Images were centre-cropped and resized to "
        f"1600 × 1200 for the collection; those derivative files are distributed under the same licence as their source.",
        "",
        f"Generated by `tools/fetch_photos.py` on {today}. Re-run the script to refresh this file.",
        "",
        "> Review each pick visually before publishing. The script ranks by licence, resolution, and "
        "filename keywords; it cannot judge composition or confirm the exact camera angle.",
        "",
    ]
    for car in CARS:
        entries = by_car.get(car["name"], [])
        if not entries:
            continue
        lines.append(f"## {car['name']}")
        lines.append("")
        for row in entries:
            licence = f"[{row['licence']}]({row['licence_url']})"
            title = row["title"][5:] if row["title"].startswith("File:") else row["title"]
            lines.append(
                f"- `photos/{row['file']}` — “{title}” by {row['artist']}, {licence}. "
                f"[Source]({row['source']})."
            )
        lines.append("")
    with open(os.path.join(ROOT, "CREDITS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")

    if not os.path.exists(TEMPLATE):
        return
    with open(TEMPLATE, encoding="utf-8") as fh:
        template = fh.read()

    blocks = []
    for car in CARS:
        entries = by_car.get(car["name"], [])
        if not entries:
            continue
        items = []
        for row in entries:
            title = row["title"][5:] if row["title"].startswith("File:") else row["title"]
            items.append(
                '        <li class="credits-item">\n'
                f'          <span class="credits-item__file type-mono-sm">photos/{html.escape(row["file"])}</span>\n'
                f'          <a class="credits-item__title" href="{html.escape(row["source"])}" '
                f'rel="noopener noreferrer">{html.escape(title)}</a>\n'
                f'          <span class="credits-item__meta type-label-sm">'
                f'{html.escape(row["artist"])} · '
                f'<a href="{html.escape(row["licence_url"])}" rel="noopener noreferrer">'
                f'{html.escape(row["licence"])}</a></span>\n'
                "        </li>"
            )
        blocks.append(
            '      <section class="credits-group" aria-labelledby="credit-' + html.escape(car["id"]) + '">\n'
            f'        <h2 id="credit-{html.escape(car["id"])}" class="type-headline-sm">'
            f'{html.escape(car["name"])}</h2>\n'
            '        <ul class="credits-list">\n'
            + "\n".join(items) + "\n"
            "        </ul>\n"
            "      </section>"
        )

    page = (
        template.replace("{{CREDITS}}", "\n".join(blocks))
        .replace("{{DATE}}", today)
    )
    with open(os.path.join(ROOT, "credits.html"), "w", encoding="utf-8") as fh:
        fh.write(page)


PAGE_FILES = [
    "index.html", "explore.html", "buy.html", "payment.html",
    "discoveries.html", "profile.html",
]

ANGLE_REPLACEMENTS = (
    ("front 3/4 view", "exterior view"),
    ("rear 3/4 view", "exterior view"),
    ("side profile", "exterior view"),
    ("Front 3/4", "Exterior"),
    ("Rear 3/4", "Exterior"),
    ("Side profile", "Exterior"),
)


def neutralise_labels(rows: list[dict]) -> None:
    """Drop unverifiable angle claims and keep 'Interior' only where slot 4 is one.

    The fetcher ranks by filename keywords, not image content, so it cannot
    promise that photo 1 is a front three-quarter or photo 2 a side profile.
    Alt text and gallery labels therefore say "exterior" unless an interior
    shot was actually selected for photo 4.
    """
    if not rows:
        return
    interior_cars = {r["car_id"] for r in rows if r.get("slot") == 4 and r.get("is_interior")}
    no_interior = {r["car_id"] for r in rows} - interior_cars

    def fix_card(match):
        block = match.group(0)
        id_match = re.search(r"buy\.html#([a-z0-9\-]+)", block)
        if id_match and id_match.group(1) in no_interior:
            for old in ("4/4 · Interior", "4/4 · Detail", "4/4 · Exterior"):
                block = block.replace(old, "4/4 · Exterior")
            for old in ("Show photo 4: Interior", "Show photo 4: Detail", "Show photo 4: Exterior"):
                block = block.replace(old, "Show photo 4: Exterior")
        elif id_match and id_match.group(1) in interior_cars:
            for old in ("4/4 · Exterior", "4/4 · Detail"):
                block = block.replace(old, "4/4 · Interior")
            for old in ("Show photo 4: Exterior", "Show photo 4: Detail"):
                block = block.replace(old, "Show photo 4: Interior")
        return block

    for name in PAGE_FILES:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        original = text
        for old, new in ANGLE_REPLACEMENTS:
            text = text.replace(old, new)
        if name in ("index.html", "explore.html"):
            text = re.sub(r'(?s)<article class="car-card".*?</article>', fix_card, text)
        if text != original:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)


def merge_existing_credits(rows: list[dict]) -> list[dict]:
    """Merge a partial run into photos/credits.json so other cars keep their data."""
    path = os.path.join(PHOTOS_DIR, "credits.json")
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as fh:
        existing = json.load(fh)
    for row in existing:
        if "is_interior" not in row:
            row["is_interior"] = row.get("slot") == 4 and any_phrase(
                normalise(row.get("title", "")), INTERIOR
            )
    current = {r["car_id"] for r in rows}
    merged = [r for r in existing if r["car_id"] not in current] + rows
    order = {car["id"]: index for index, car in enumerate(CARS)}
    merged.sort(key=lambda r: (order.get(r["car_id"], 999), r.get("slot", 0)))
    return merged


def write_sheet(rows: list[dict], path: str) -> None:
    cards = []
    for row in rows:
        src = "file://" + os.path.join(PHOTOS_DIR, row["file"])
        cards.append(
            f'<figure><img src="{html.escape(src)}" alt="">'
            f'<figcaption><b>{html.escape(row["car_name"])}</b><br>'
            f'{html.escape(row["file"])}<br>{html.escape(row["title"][5:])}</figcaption></figure>'
        )
    doc = (
        "<!DOCTYPE html><meta charset='utf-8'><title>Heritage Motors photo picks</title>"
        "<style>body{font:14px/1.4 system-ui;background:#f6f1e9;margin:24px}"
        "figure{margin:0 0 24px}img{width:100%;max-width:520px;border-radius:8px;display:block}"
        "figcaption{margin-top:6px;max-width:520px}main{display:grid;"
        "grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:24px}</style>"
        "<h1>Heritage Motors — fetched photo picks</h1><main>" + "\n".join(cards) + "</main>"
    )
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", help="comma-separated car IDs to fetch")
    parser.add_argument("--refresh", action="store_true", help="ignore cached API responses")
    parser.add_argument("--dry-run", action="store_true", help="print picks without downloading")
    parser.add_argument("--sheet", help="write an HTML contact sheet of the picks to this path")
    parser.add_argument("--no-credits", action="store_true", help="do not rewrite CREDITS.md / credits.html")
    args = parser.parse_args()

    selected = CARS
    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        selected = [c for c in CARS if c["id"] in wanted]
        missing = wanted - {c["id"] for c in selected}
        if missing:
            print("Unknown car ID(s): " + ", ".join(sorted(missing)))
            return 2

    rows: list[dict] = []
    summary: list[tuple[str, str]] = []
    for index, car in enumerate(selected, 1):
        print(f"[{index}/{len(selected)}] {car['name']}")
        try:
            candidates = fetch_candidates(car, args.refresh)
        except Exception as exc:  # noqa: BLE001
            print(f"    search failed: {exc}")
            summary.append(("search-failed", car["name"]))
            continue
        if not candidates:
            print("    no free-licensed candidates found")
            summary.append(("no-candidates", car["name"]))
            continue

        picks, interior, scored = choose(car, candidates)
        print(
            "    picks: "
            + ", ".join(c.title[5:] for c in picks)
            + (" | interior: " + interior.title[5:] if interior else " | interior: none")
        )
        if args.dry_run:
            continue

        try:
            slots = materialise(car, picks, interior, scored, args.refresh)
        except Exception as exc:  # noqa: BLE001
            print(f"    could not materialise photos: {exc}")
            summary.append(("download-failed", car["name"]))
            continue

        for slot_index, (candidate, dest) in enumerate(slots, 1):
            rows.append(
                dict(
                    car_id=car["id"],
                    car_name=car["name"],
                    file=os.path.basename(dest),
                    slot=slot_index,
                    title=candidate.title,
                    artist=candidate.artist,
                    licence=candidate.licence,
                    licence_url=candidate.licence_url,
                    source=candidate.descriptionurl,
                    is_interior=candidate.is_interior,
                )
            )
        has_interior = any(c.is_interior for c, _ in slots)
        summary.append(("interior" if has_interior else "no-interior", car["name"]))

    if not args.dry_run:
        if rows and args.only:
            rows = merge_existing_credits(rows)
        if rows:
            if not args.no_credits:
                write_credits(rows)
                print(f"\nWrote CREDITS.md and credits.html ({len(rows)} photo entries).")
            neutralise_labels(rows)
        with open(os.path.join(PHOTOS_DIR, "credits.json"), "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=2, ensure_ascii=False)
        if args.sheet:
            write_sheet(rows, args.sheet)
            print(f"Wrote contact sheet to {args.sheet}")

    print("\nSummary")
    for status, name in summary:
        print(f"  {status:<14} {name}")
    problems = [s for s in summary if s[0] not in ("interior", "no-interior")]
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
