#!/usr/bin/env python3
"""Verify strict consistency across ALL channels (JSON == images == thumbs/480 == thumbs/720) and index.html."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_channel(name, json_path, base_dir, errors):
    photos = json.loads(json_path.read_text(encoding="utf-8"))
    json_files = [p["filename"] for p in photos]
    img_files = sorted(p.name for p in (base_dir / "images").glob("*.webp"))
    t480_files = sorted(p.name for p in (base_dir / "thumbs/480").glob("*.webp"))
    t720_files = sorted(p.name for p in (base_dir / "thumbs/720").glob("*.webp"))

    if len(json_files) != len(set(json_files)):
        errors.append(f"[{name}] Duplicate filenames in {json_path.name}")
    if sorted(json_files) != img_files:
        errors.append(f"[{name}] JSON ({len(json_files)}) != images/ ({len(img_files)})")
    if sorted(json_files) != t480_files:
        errors.append(f"[{name}] JSON ({len(json_files)}) != thumbs/480/ ({len(t480_files)})")
    if sorted(json_files) != t720_files:
        errors.append(f"[{name}] JSON ({len(json_files)}) != thumbs/720/ ({len(t720_files)})")
    return len(json_files), json_files


def main():
    errors = []
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    # 1. Verify primary Dilraba channel + SSR cards in index.html
    n_dil, dil_files = check_channel("dilraba", ROOT / "new_photos.json", ROOT, errors)
    html_hrefs = re.findall(r'<a class="card" href="images/([^"]+)"', html)
    if dil_files != html_hrefs:
        errors.append(f"[dilraba] HTML SSR card order/count ({len(html_hrefs)}) != new_photos.json ({len(dil_files)})")

    total = n_dil
    summary = [f"dilraba={n_dil}"]

    # 2. Verify all multi-star sub-channels listed in channels/index.json
    ch_index = ROOT / "channels/index.json"
    if ch_index.exists():
        channels = json.loads(ch_index.read_text(encoding="utf-8"))
        for c in channels:
            slug = c["slug"]
            if slug == "dilraba":
                if int(c["count"]) != n_dil:
                    errors.append(f"[channels/index.json] dilraba count {c['count']} != {n_dil}")
                continue
            ch_dir = ROOT / "channels" / slug
            n_ch, _ = check_channel(slug, ch_dir / "photos.json", ch_dir, errors)
            if int(c["count"]) != n_ch:
                errors.append(f"[channels/index.json] {slug} count {c['count']} != {n_ch}")
            if f'data-slug="{slug}"' not in html:
                errors.append(f"[index.html] Missing channel pill for {slug}")
            total += n_ch
            summary.append(f"{slug}={n_ch}")

    if errors:
        for e in errors:
            print("FAIL:", e)
        sys.exit(1)
    print(f"OK: {total} total portraits verified across all channels ({', '.join(summary)})!")


if __name__ == "__main__":
    main()
