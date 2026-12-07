#!/usr/bin/env python3
"""Rebuild photos/ from the Commons file titles recorded in photos/credits.json.

This is the deterministic counterpart to fetch_photos.py: instead of searching
Commons again, it downloads the exact files that are already credited and
applies the same centre-crop / resize / compression used by the fetch script.

Intended for CI (GitHub Actions) where the network is fast, so the photo set
does not have to be uploaded from a slow local connection.

Usage:
    pip install pillow
    python tools/restore_photos.py
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS_DIR = os.path.join(ROOT, "photos")
CREDITS = os.path.join(PHOTOS_DIR, "credits.json")
TMP = os.path.join(os.environ.get("TMPDIR", "/tmp"), "hm-restore")
SIZE = (1600, 1200)
MAX_BYTES = 320 * 1024
API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = (
    "HeritageMotors/1.0 "
    "(https://heritagemotors.example; concierge@heritagemotors.example) python-urllib"
)


def normalise(title: str) -> str:
    title = title.replace("_", " ")
    title = re.sub(r"^file:\s*", "", title, flags=re.I)
    return re.sub(r"\s+", " ", title).strip().lower()


def http_json(url: str, tries: int = 6) -> dict:
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                return json.loads(response.read().decode())
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            code = getattr(exc, "code", None)
            if attempt < tries and (code is None or code in (429, 500, 502, 503, 504)):
                time.sleep(3 * attempt)
                continue
            raise
    raise RuntimeError("unreachable")


def download(url: str, dest: str, tries: int = 5) -> None:
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                data = response.read()
            with open(dest, "wb") as fh:
                fh.write(data)
            return
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            code = getattr(exc, "code", None)
            if attempt < tries and (code is None or code in (429, 500, 502, 503, 504)):
                time.sleep(3 * attempt)
                continue
            raise
    raise RuntimeError("unreachable")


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


def resolve_urls(titles: list[str]) -> dict[str, str]:
    urls: dict[str, str] = {}
    for start in range(0, len(titles), 40):
        chunk = titles[start : start + 40]
        query = urllib.parse.urlencode(
            {
                "action": "query",
                "format": "json",
                "formatversion": "2",
                "prop": "imageinfo",
                "iiprop": "url",
                "iiurlwidth": str(SIZE[0]),
                "titles": "|".join(chunk),
            }
        )
        data = http_json(API + "?" + query)
        pages = data.get("query", {}).get("pages", [])
        for page in pages:
            info = (page.get("imageinfo") or [{}])[0]
            url = info.get("thumburl") or info.get("url")
            if page.get("title") and url:
                urls[normalise(page["title"])] = url
        # follow normalisations/redirects if the API reported them
        for item in data.get("query", {}).get("normalized", []) + data.get("query", {}).get("redirects", []):
            frm, to = item.get("from"), item.get("to")
            if frm and to and normalise(to) in urls:
                urls[normalise(frm)] = urls[normalise(to)]
        time.sleep(0.3)
    return urls


def main() -> int:
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    with open(CREDITS) as fh:
        entries = json.load(fh)

    titles = sorted({e["title"] for e in entries})
    print(f"resolving {len(titles)} Commons files")
    urls = resolve_urls(titles)
    missing = [t for t in titles if normalise(t) not in urls]
    if missing:
        raise SystemExit(f"Could not resolve {len(missing)} files: {missing[:5]}")

    def fetch(entry: dict) -> None:
        dest = os.path.join(PHOTOS_DIR, entry["file"])
        tmp = os.path.join(TMP, entry["file"])
        download(urls[normalise(entry["title"])], tmp)
        process(tmp, dest)
        os.remove(tmp)
        print(f"  {entry['file']} ({os.path.getsize(dest) // 1024} KB)")

    failures = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(fetch, e): e for e in entries}
        for fut in as_completed(futures):
            entry = futures[fut]
            try:
                fut.result()
            except Exception as exc:  # noqa: BLE001 - report and fail at the end
                failures += 1
                print(f"FAILED {entry['file']}: {exc}")

    made = [e for e in entries if os.path.exists(os.path.join(PHOTOS_DIR, e["file"]))]
    print(f"{len(made)}/{len(entries)} photos present, {failures} failures")
    if failures or len(made) != len(entries):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
