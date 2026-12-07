#!/usr/bin/env python3
"""
Import real car photos into photos/ with the exact filenames the site expects.

Put your source images in one folder and name each one <car-id>-<n>.<ext>, e.g.
    sources/jaguar-e-type-series-1-1.jpg   (front 3/4)
    sources/jaguar-e-type-series-1-2.jpg   (side profile)
    sources/jaguar-e-type-series-1-3.jpg   (rear 3/4)
    sources/jaguar-e-type-series-1-4.jpg   (interior)

Then run:
    python3 tools/import_photos.py sources/

Each image is centre-cropped to 4:3, resized to 1600x1200, saved as an
optimised progressive JPG (EXIF/GPS metadata removed), and written to photos/.
Missing files are listed at the end so you can see what is still outstanding.

Requires Pillow:  pip install pillow
"""
import os
import sys

from PIL import Image, ImageOps

CAR_IDS = [
    "porsche-356-speedster", "porsche-356-carrera", "porsche-550-spyder",
    "porsche-911-1964", "porsche-911-carrera-rs-27",
    "ferrari-166-mm-barchetta", "ferrari-250-gt-lusso",
    "ferrari-250-gt-california-spyder", "ferrari-250-testa-rossa", "ferrari-250-gto",
    "mercedes-540k-special-roadster", "mercedes-300sl-gullwing", "mercedes-190sl",
    "mercedes-300sl-roadster", "mercedes-280sl-pagoda",
    "jaguar-xk120", "jaguar-c-type", "jaguar-d-type", "jaguar-e-type-series-1", "jaguar-xj6-series-1",
    "rolls-royce-silver-ghost", "rolls-royce-phantom-i", "rolls-royce-phantom-ii",
    "rolls-royce-silver-cloud", "rolls-royce-silver-shadow",
]
ANGLES = 4
SIZE = (1600, 1200)
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
PHOTOS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "photos")


def find_source(src_dir, car_id, n):
    """Return the source file for <car_id>-<n>, matching any supported extension (case-insensitive)."""
    base = f"{car_id}-{n}"
    for name in os.listdir(src_dir):
        stem, ext = os.path.splitext(name)
        if stem == base and ext.lower() in EXTENSIONS:
            return os.path.join(src_dir, name)
    return None


def process(src_path, dest_path):
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = ImageOps.fit(im, SIZE, Image.LANCZOS, centering=(0.5, 0.5))
        im.save(dest_path, "JPEG", quality=82, optimize=True, progressive=True)


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__)
    src_dir = sys.argv[1]
    os.makedirs(PHOTOS_DIR, exist_ok=True)

    done, missing = 0, []
    for car_id in CAR_IDS:
        for n in range(1, ANGLES + 1):
            src = find_source(src_dir, car_id, n)
            if src is None:
                missing.append(f"{car_id}-{n}")
                continue
            dest = os.path.join(PHOTOS_DIR, f"{car_id}-{n}.jpg")
            process(src, dest)
            done += 1

    print(f"Imported {done} of {len(CAR_IDS) * ANGLES} photos into photos/")
    if missing:
        print(f"Still missing {len(missing)}:")
        for name in missing:
            print("  -", name)


if __name__ == "__main__":
    main()
