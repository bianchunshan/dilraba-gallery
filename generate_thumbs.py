#!/usr/bin/env python3
"""Generate 480w and 720w WebP thumbnails from images/."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
IMG_DIR = ROOT / "images"
SIZES = ((480, 720, 84), (720, 1080, 86))


def main():
    for w, h, q in SIZES:
        out_dir = ROOT / "thumbs" / str(w)
        out_dir.mkdir(parents=True, exist_ok=True)
        for src in sorted(IMG_DIR.glob("*.webp")):
            dst = out_dir / src.name
            with Image.open(src) as im:
                im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS).save(dst, format="WEBP", quality=q, method=4)
    print("Thumbnails regenerated.")


if __name__ == "__main__":
    main()
