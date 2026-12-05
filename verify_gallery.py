#!/usr/bin/env python3
"""Verify consistency between new_photos.json, images/, thumbs/, and index.html."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    photos = json.loads((ROOT / "new_photos.json").read_text(encoding="utf-8"))
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    json_files = [p["filename"] for p in photos]
    img_files = sorted(p.name for p in (ROOT / "images").glob("*.webp"))
    t480_files = sorted(p.name for p in (ROOT / "thumbs/480").glob("*.webp"))
    t720_files = sorted(p.name for p in (ROOT / "thumbs/720").glob("*.webp"))
    html_hrefs = re.findall(r'<a class="card" href="images/([^"]+)"', html)

    errors = []
    if len(json_files) != len(set(json_files)):
        errors.append("Duplicate filenames in new_photos.json")
    if sorted(json_files) != img_files:
        errors.append(f"JSON ({len(json_files)}) != images/ ({len(img_files)})")
    if sorted(json_files) != t480_files:
        errors.append(f"JSON ({len(json_files)}) != thumbs/480/ ({len(t480_files)})")
    if sorted(json_files) != t720_files:
        errors.append(f"JSON ({len(json_files)}) != thumbs/720/ ({len(t720_files)})")
    if json_files != html_hrefs:
        errors.append(f"HTML card order/count ({len(html_hrefs)}) != new_photos.json ({len(json_files)})")

    if errors:
        for e in errors:
            print("FAIL:", e)
        sys.exit(1)
    print(f"OK: {len(json_files)} portraits verified (JSON == images == thumbs/480 == thumbs/720 == index.html)")


if __name__ == "__main__":
    main()
