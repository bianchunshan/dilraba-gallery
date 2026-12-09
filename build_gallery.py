#!/usr/bin/env python3
"""
Generate luxury editorial index.html for MINGXINGKU (星光高定 · 四频道统一比例精选画廊).
Features:
- Atelier Ivory (museum daylight) & Velvet Noir (dark gold) dual themes with localStorage persistence
- Editorial Hero Stage with signature triptych showcase & per-star dynamic ambient aura
- Unified All-Stars (1,610) merged stream + 4 curated star channels (#dilraba/#yangmi/#nini/#guanzhilin/#all)
- Clean frameless museum cards with 120fps content-visibility, favorites, density switcher & eye-line alignment guide
- Cinema-grade Lightbox with ambient blurred backdrop, auto-play slideshow, interactive filmstrip, zoom & HD download
"""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build():
    channels_path = ROOT / "channels/index.json"
    photos = json.loads((ROOT / "new_photos.json").read_text(encoding="utf-8"))
    photos.sort(key=lambda x: x["rank"])
    n = len(photos)
    updated = dt.date.today().strftime("%Y.%m.%d")
    og_img = photos[0]["thumb_720"] if photos else ""

    if channels_path.exists():
        channels = json.loads(channels_path.read_text(encoding="utf-8"))
    else:
        channels = [{
            "slug": "dilraba",
            "name": "迪丽热巴",
            "en_name": "Dilraba Dilmurat",
            "subtitle": "明艳高定 · 冰蓝白柔光棚拍",
            "count": n,
            "cover": og_img,
            "data_url": "new_photos.json",
        }]

    # Enrich channel metadata with top-3 cover thumbs for the Editorial Hero Triptych & signature aura colors
    AURAS = {
        "dilraba":    {"accent": "#8ba8c8", "glow_l": "rgba(186,210,238,0.42)", "glow_d": "rgba(128,172,224,0.16)", "edition": "EDITION 01 · ICE SAPPHIRE STUDIO"},
        "yangmi":     {"accent": "#b093c4", "glow_l": "rgba(218,198,234,0.42)", "glow_d": "rgba(182,146,216,0.16)", "edition": "EDITION 02 · CHAMPAGNE LILAC STUDIO"},
        "nini":       {"accent": "#8f99a8", "glow_l": "rgba(202,210,222,0.44)", "glow_d": "rgba(164,176,196,0.15)", "edition": "EDITION 03 · SILVER MIST CINEMA"},
        "guanzhilin": {"accent": "#c29d6a", "glow_l": "rgba(236,218,188,0.45)", "glow_d": "rgba(216,177,106,0.18)", "edition": "EDITION 04 · PEARL IVORY HERITAGE"},
    }

    for c in channels:
        slug = c["slug"]
        data = json.loads((ROOT / c["data_url"]).read_text(encoding="utf-8"))
        data.sort(key=lambda x: x["rank"])
        c["top3"] = [
            {"thumb": p["thumb_720"], "src": p["src"], "rank": p["rank"], "score": p["score"]}
            for p in data[:3]
        ]
        aura = AURAS.get(slug, AURAS["dilraba"])
        c.update(aura)

    total_all = sum(int(c["count"]) for c in channels)

    c_latest = sum(1 for p in photos if p.get("era") == "latest")
    c_new = sum(1 for p in photos if p.get("era") in ("latest", "added"))
    c_archive = sum(1 for p in photos if p.get("era") == "archive")
    c94 = sum(1 for p in photos if p["score"] >= 9.4)
    c90 = sum(1 for p in photos if p["score"] >= 9.0)

    # Channel switcher pills (All-Stars + 4 individual star channels)
    v = "?v=3"
    ch_pills = [
        f'<button class="ch-pill" data-slug="all" role="tab" aria-selected="false">'
        f'<span class="ch-av-all" aria-hidden="true">✦</span>'
        f'<span class="ch-name">全部星光</span>'
        f'<span class="ch-cnt">{total_all}</span></button>'
    ]
    for idx, c in enumerate(channels):
        act = " active" if idx == 0 else ""
        sel = "true" if idx == 0 else "false"
        ch_pills.append(
            f'<button class="ch-pill{act}" data-slug="{c["slug"]}" role="tab" aria-selected="{sel}">'
            f'<img class="ch-av" src="{c["cover"]}{v}" alt="{c["name"]}" width="28" height="28" loading="eager">'
            f'<span class="ch-name">{c["name"]}</span>'
            f'<span class="ch-cnt">{c["count"]}</span></button>'
        )

    # Initial Hero Triptych (Dilraba top 3)
    dil_top3 = channels[0]["top3"]
    triptych_html = []
    for i, item in enumerate(dil_top3):
        triptych_html.append(
            f'<button class="trip-card trip-{i}" data-trip-idx="{i}" aria-label="查看精选 #{item["rank"]}">'
            f'<img src="{item["thumb"]}{v}" alt="迪丽热巴 #{item["rank"]}" loading="eager" decoding="async">'
            f'<span class="trip-cap">NO.{item["rank"]:02d} · {item["score"]}</span>'
            f'</button>'
        )

    # SSR initial cards for default channel (Dilraba) — preserves exact `<a class="card" href="images/...">` contract
    cards = []
    for idx_p, p in enumerate(photos):
        era = p.get("era", "archive")
        era_label = p.get("era_label", "经典典藏")
        added_order = int(p.get("added_order", p["rank"]))
        new_dot = '<span class="card-new">NEW</span>' if era == "latest" else ""
        key = f'dilraba:{p["rank"]}'
        ld = "eager" if idx_p < 10 else "lazy"
        cards.append(
            f'<a class="card" href="{p["src"]}" data-key="{key}" data-slug="dilraba" data-star="迪丽热巴" '
            f'data-rank="{p["rank"]}" data-score="{p["score"]}" data-thumb="{p["thumb_480"]}{v}" '
            f'data-era="{era}" data-era-label="{era_label}" data-order="{added_order}" '
            f'data-meta="{era_label} · 脸高 {p["face_h"]*100:.1f}% · 眼线 {p["eye_y"]*100:.1f}% · 人物高 {p["person_h"]*100:.1f}%">'
            f'<img src="{p["thumb_480"]}{v}" srcset="{p["thumb_480"]}{v} 480w, {p["thumb_720"]}{v} 720w" '
            f'sizes="(max-width:640px) 48vw, (max-width:1100px) 30vw, 240px" '
            f'width="480" height="720" loading="{ld}" decoding="async" alt="迪丽热巴 #{p["rank"]}">'
            f'{new_dot}'
            f'<span class="eye-guide" aria-hidden="true"></span>'
            f'<div class="card-veil">'
            f'<div class="card-meta-l"><span class="card-rank">#{p["rank"]:02d}</span><span class="card-score">{p["score"]}</span></div>'
            f'<button class="card-fav" type="button" data-fav-key="{key}" aria-label="收藏">&#9825;</button>'
            f'</div></a>'
        )

    channels_json = json.dumps(channels, ensure_ascii=False)

    html = f"""<!doctype html>
<html lang="zh-CN" data-theme="ivory">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MINGXINGKU · 星光高定精选棚拍画廊</title>
<meta name="description" content="迪丽热巴、杨幂、倪妮、关之琳四频道高清高定写真精选画廊，共 {total_all} 张，统一面部与人物比例、专属高调棚拍光影、沉浸放映与新旧排序。">
<meta property="og:title" content="MINGXINGKU · 星光高定精选棚拍画廊">
<meta property="og:description" content="迪丽热巴 · 杨幂 · 倪妮 · 关之琳，共 {total_all} 张统一比例高定棚拍人像。">
<meta property="og:type" content="website">
<meta property="og:image" content="{og_img}">
<style>
:root {{
  --bg: #f6f4ef;
  --bg-elev: rgba(255, 255, 255, 0.84);
  --surface: #ffffff;
  --surface-soft: #efebe3;
  --text: #15131a;
  --text-2: #5b5563;
  --muted: #8a8293;
  --hairline: rgba(21, 19, 26, 0.085);
  --hairline-strong: rgba(21, 19, 26, 0.16);
  --gold: #a97f3b;
  --gold-soft: rgba(169, 127, 59, 0.11);
  --gold-border: rgba(169, 127, 59, 0.42);
  --shadow-card: 0 10px 30px -14px rgba(20, 16, 28, 0.14), 0 2px 6px rgba(20, 16, 28, 0.04);
  --shadow-hover: 0 22px 46px -14px rgba(20, 16, 28, 0.24), 0 4px 12px rgba(20, 16, 28, 0.07);
  --aura: rgba(186, 210, 238, 0.42);
  --serif: "Didot", "Bodoni MT", "Songti SC", "STSong", "Noto Serif SC", Georgia, serif;
  --sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", sans-serif;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
  --cols-min: 230px;
}}

html[data-theme="noir"] {{
  --bg: #0b0a0e;
  --bg-elev: rgba(16, 14, 21, 0.82);
  --surface: #16141d;
  --surface-soft: #1f1c29;
  --text: #f4f0e8;
  --text-2: #b9b1c2;
  --muted: #857d90;
  --hairline: rgba(255, 255, 255, 0.08);
  --hairline-strong: rgba(255, 255, 255, 0.16);
  --gold: #d8b36d;
  --gold-soft: rgba(216, 179, 109, 0.14);
  --gold-border: rgba(216, 179, 109, 0.48);
  --shadow-card: 0 12px 32px -12px rgba(0, 0, 0, 0.56);
  --shadow-hover: 0 26px 56px -12px rgba(0, 0, 0, 0.78);
  --aura: rgba(128, 172, 224, 0.16);
}}

* {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
html {{ scroll-behavior: smooth; background: var(--bg); overflow-x: clip; }}
body {{
  margin: 0;
  min-height: 100vh;
  overflow-x: clip;
  background:
    radial-gradient(1100px 540px at 50% -120px, var(--aura), transparent 68%),
    var(--bg);
  color: var(--text);
  font-family: var(--sans);
  -webkit-font-smoothing: antialiased;
  transition: background-color 0.35s var(--ease), color 0.35s var(--ease);
}}

/* Top Luxury Masthead */
.masthead {{
  position: sticky;
  top: 0;
  z-index: 40;
  backdrop-filter: blur(20px) saturate(160%);
  -webkit-backdrop-filter: blur(20px) saturate(160%);
  background: var(--bg-elev);
  border-bottom: 1px solid var(--hairline);
}}
.mast-inner {{
  max-width: 1680px;
  margin: 0 auto;
  padding: 10px clamp(14px, 3vw, 36px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}}
.brand {{
  display: inline-flex;
  align-items: baseline;
  gap: 10px;
  text-decoration: none;
  color: var(--text);
}}
.brand-en {{
  font-family: var(--serif);
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.22em;
}}
.brand-cn {{
  font-size: 11px;
  letter-spacing: 0.16em;
  color: var(--muted);
  border-left: 1px solid var(--hairline-strong);
  padding-left: 10px;
}}
.mast-actions {{
  display: flex;
  align-items: center;
  gap: 8px;
}}
.icon-btn {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 34px;
  padding: 0 13px;
  border-radius: 999px;
  border: 1px solid var(--hairline-strong);
  background: var(--surface);
  color: var(--text);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.22s var(--ease);
  white-space: nowrap;
}}
.icon-btn:hover {{
  border-color: var(--gold-border);
  color: var(--gold);
  transform: translateY(-1px);
}}
.icon-btn.primary {{
  background: var(--text);
  color: var(--bg);
  border-color: var(--text);
}}
.icon-btn.primary:hover {{
  opacity: 0.88;
  color: var(--bg);
}}
.icon-btn.active {{
  background: var(--gold-soft);
  border-color: var(--gold-border);
  color: var(--gold);
}}
.fav-dot {{
  font-variant-numeric: tabular-nums;
  font-size: 11px;
  opacity: 0.85;
}}

/* Editorial Hero Section */
.hero {{
  max-width: 1680px;
  margin: 0 auto;
  padding: clamp(24px, 4vw, 48px) clamp(14px, 3vw, 36px) 22px;
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: clamp(20px, 4vw, 56px);
  align-items: center;
}}
.hero-eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  letter-spacing: 0.26em;
  text-transform: uppercase;
  color: var(--gold);
  font-weight: 600;
  margin-bottom: 12px;
}}
.hero-eyebrow::before {{
  content: "";
  width: 24px;
  height: 1px;
  background: var(--gold);
}}
.hero h1 {{
  margin: 0;
  font-family: var(--serif);
  font-size: clamp(34px, 5vw, 62px);
  font-weight: 500;
  letter-spacing: 0.06em;
  line-height: 1.12;
}}
.hero-en {{
  margin-top: 6px;
  font-family: var(--serif);
  font-style: italic;
  font-size: clamp(14px, 1.5vw, 18px);
  color: var(--muted);
  letter-spacing: 0.08em;
}}
.hero-sub {{
  margin: 14px 0 0;
  max-width: 560px;
  color: var(--text-2);
  font-size: 13.5px;
  line-height: 1.8;
}}
.hero-metrics {{
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px solid var(--hairline);
}}
.metric b {{
  display: block;
  font-family: var(--serif);
  font-size: 24px;
  font-weight: 600;
  color: var(--text);
  font-variant-numeric: tabular-nums;
  line-height: 1.15;
}}
.metric span {{
  font-size: 11px;
  letter-spacing: 0.1em;
  color: var(--muted);
}}
.hero-cta {{
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 22px;
}}
.btn-luxe {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 500;
  letter-spacing: 0.04em;
  cursor: pointer;
  border: 1px solid var(--hairline-strong);
  background: var(--surface);
  color: var(--text);
  transition: all 0.25s var(--ease);
}}
.btn-luxe.solid {{
  background: var(--text);
  color: var(--bg);
  border-color: var(--text);
}}
.btn-luxe:hover {{
  transform: translateY(-2px);
  box-shadow: var(--shadow-card);
  border-color: var(--gold-border);
}}

/* Editorial Hero Triptych Stage */
.triptych {{
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.16fr) minmax(0, 1fr);
  gap: 12px;
  align-items: center;
  min-width: 0;
  width: 100%;
}}
.trip-card {{
  position: relative;
  min-width: 0;
  width: 100%;
  padding: 0;
  border: 1px solid var(--hairline);
  border-radius: 16px;
  overflow: hidden;
  background: var(--surface);
  box-shadow: var(--shadow-card);
  cursor: pointer;
  transition: transform 0.45s var(--ease), box-shadow 0.45s var(--ease);
}}
.trip-card.trip-0 {{ transform: translateY(10px); }}
.trip-card.trip-2 {{ transform: translateY(10px); }}
.trip-card:hover {{
  transform: translateY(-4px) scale(1.02);
  box-shadow: var(--shadow-hover);
  z-index: 3;
}}
.trip-card img {{
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  display: block;
}}
.trip-cap {{
  position: absolute;
  left: 8px;
  bottom: 8px;
  padding: 3px 9px;
  border-radius: 999px;
  background: rgba(15, 13, 20, 0.56);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: #fff;
  font-size: 10px;
  letter-spacing: 0.08em;
  font-variant-numeric: tabular-nums;
}}

/* Floating Museum Channel Dock */
.ch-wrap {{
  max-width: 1680px;
  margin: 0 auto;
  padding: 4px clamp(14px, 3vw, 36px) 16px;
}}
.ch-bar {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  padding: 6px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--hairline);
  box-shadow: var(--shadow-card);
}}
.ch-pill {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 14px 5px 6px;
  border-radius: 999px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--text-2);
  font-size: 13.5px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.24s var(--ease);
}}
.ch-pill:hover {{
  color: var(--text);
  background: var(--surface-soft);
}}
.ch-pill.active {{
  background: var(--text);
  color: var(--bg);
  box-shadow: 0 6px 18px -6px rgba(0, 0, 0, 0.3);
}}
.ch-av {{
  width: 28px;
  height: 28px;
  border-radius: 50%;
  object-fit: cover;
  object-position: 50% 22%;
  border: 1.5px solid rgba(255, 255, 255, 0.7);
}}
.ch-av-all {{
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  background: var(--gold-soft);
  color: var(--gold);
  border: 1px solid var(--gold-border);
}}
.ch-pill.active .ch-av-all {{
  background: rgba(255, 255, 255, 0.16);
  color: var(--bg);
  border-color: rgba(255, 255, 255, 0.3);
}}
.ch-cnt {{
  font-size: 11px;
  font-variant-numeric: tabular-nums;
  opacity: 0.72;
  padding: 1px 6px;
  border-radius: 999px;
  background: rgba(128, 128, 128, 0.14);
}}
.ch-pill.active .ch-cnt {{
  background: rgba(255, 255, 255, 0.18);
  opacity: 0.95;
}}

/* Refined Control Ribbon */
.ribbon {{
  position: sticky;
  top: 55px;
  z-index: 30;
  backdrop-filter: blur(18px) saturate(150%);
  -webkit-backdrop-filter: blur(18px) saturate(150%);
  background: var(--bg-elev);
  border-top: 1px solid var(--hairline);
  border-bottom: 1px solid var(--hairline);
}}
.ribbon-inner {{
  max-width: 1680px;
  margin: 0 auto;
  padding: 10px clamp(14px, 3vw, 36px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}}
.rb-group {{
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}}
.seg {{
  display: inline-flex;
  padding: 3px;
  border-radius: 999px;
  background: var(--surface-soft);
  border: 1px solid var(--hairline);
  gap: 2px;
}}
.sort-btn, .dens-btn {{
  border: none;
  background: transparent;
  color: var(--text-2);
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s var(--ease);
  white-space: nowrap;
}}
.sort-btn:hover, .dens-btn:hover {{ color: var(--text); }}
.sort-btn.active, .dens-btn.active {{
  background: var(--surface);
  color: var(--text);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}}
.chip {{
  border: 1px solid var(--hairline-strong);
  background: var(--surface);
  color: var(--text-2);
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s var(--ease);
  white-space: nowrap;
}}
.chip:hover {{
  border-color: var(--gold-border);
  color: var(--text);
}}
.chip.active {{
  background: var(--gold-soft);
  border-color: var(--gold-border);
  color: var(--gold);
}}

/* Museum Portrait Grid */
.gallery {{
  max-width: 1680px;
  margin: 0 auto;
  padding: 24px clamp(14px, 3vw, 36px) 64px;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(var(--cols-min), 1fr));
  gap: 18px;
  min-height: 45vh;
}}
.gallery.dens-large {{ --cols-min: 310px; gap: 24px; }}
.gallery.dens-compact {{ --cols-min: 175px; gap: 12px; }}

.loading-tip {{
  grid-column: 1 / -1;
  text-align: center;
  padding: 80px 20px;
  color: var(--muted);
  font-size: 14px;
  letter-spacing: 0.06em;
}}

/* Clean Museum Frame Card */
.card {{
  position: relative;
  display: block;
  min-width: 0;
  border-radius: 14px;
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--hairline);
  box-shadow: var(--shadow-card);
  text-decoration: none;
  content-visibility: auto;
  contain-intrinsic-size: 240px 360px;
  transition: transform 0.4s var(--ease), box-shadow 0.4s var(--ease), border-color 0.3s ease;
}}
.card:hover {{
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
  border-color: var(--gold-border);
}}
.card img {{
  width: 100%;
  height: auto;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  display: block;
  background: var(--surface-soft);
  transition: transform 0.65s var(--ease);
}}
.card:hover img {{
  transform: scale(1.032);
}}
.card-new {{
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 2;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(20, 18, 26, 0.56);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: #f6e1b2;
  font-size: 9.5px;
  font-weight: 600;
  letter-spacing: 0.14em;
  opacity: 0.88;
}}
.card-star-tag {{
  position: absolute;
  top: 10px;
  left: 10px;
  z-index: 2;
  padding: 3px 9px;
  border-radius: 999px;
  background: rgba(20, 18, 26, 0.54);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: #fff;
  font-size: 10.5px;
  letter-spacing: 0.06em;
}}

/* Subtle Bottom Hover Veil — zero clutter when browsing! */
.card-veil {{
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 26px 11px 10px;
  background: linear-gradient(to top, rgba(12, 10, 16, 0.68), rgba(12, 10, 16, 0.18) 58%, transparent);
  display: flex;
  align-items: center;
  justify-content: space-between;
  opacity: 0;
  transform: translateY(4px);
  transition: opacity 0.28s var(--ease), transform 0.28s var(--ease);
  pointer-events: none;
}}
.card:hover .card-veil,
.card.is-fav .card-veil {{
  opacity: 1;
  transform: translateY(0);
}}
.card-meta-l {{
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
  color: #fff;
  font-variant-numeric: tabular-nums;
}}
.card-rank {{
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.05em;
}}
.card-score {{
  font-size: 11px;
  color: #f2d08b;
}}
.card-fav {{
  pointer-events: auto;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.25);
  background: rgba(16, 14, 22, 0.45);
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
  color: #fff;
  font-size: 14px;
  line-height: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.2s var(--ease), background 0.2s ease, color 0.2s ease;
}}
.card-fav:hover {{ transform: scale(1.12); background: rgba(16, 14, 22, 0.72); }}
.card-fav.liked {{
  background: rgba(224, 72, 104, 0.9);
  border-color: rgba(255, 160, 180, 0.6);
  color: #fff;
}}

/* Optional Eye-Line Alignment Hairline (25.1% Studio Flex!) */
.eye-guide {{
  position: absolute;
  left: 0;
  right: 0;
  top: 25.1%;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(216, 179, 109, 0.9), transparent);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.25s ease;
}}
body.show-guides .eye-guide {{ opacity: 1; }}

/* Cinema-Grade Lightbox Studio */
.lightbox {{
  position: fixed;
  inset: 0;
  z-index: 100;
  display: none;
  flex-direction: column;
  justify-content: space-between;
  background: #09080c;
  color: #f4f0e8;
  overflow: hidden;
  touch-action: none;
}}
.lightbox.open {{ display: flex; animation: lbFade 0.26s var(--ease); }}
@keyframes lbFade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}

.lb-ambient {{
  position: absolute;
  inset: -40px;
  width: calc(100% + 80px);
  height: calc(100% + 80px);
  object-fit: cover;
  filter: blur(56px) saturate(1.25) brightness(0.36);
  opacity: 0.78;
  pointer-events: none;
  transition: opacity 0.4s ease;
}}
.lb-top {{
  position: relative;
  z-index: 4;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: max(12px, env(safe-area-inset-top)) 18px 10px;
  background: linear-gradient(to bottom, rgba(8, 7, 12, 0.72), transparent);
}}
.lb-title {{
  display: flex;
  align-items: baseline;
  gap: 10px;
  font-size: 13.5px;
  font-weight: 500;
}}
.lb-title strong {{
  font-family: var(--serif);
  font-size: 16px;
  letter-spacing: 0.08em;
}}
.lb-count {{
  color: rgba(255, 255, 255, 0.65);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}}
.lb-tools {{
  display: flex;
  align-items: center;
  gap: 8px;
}}
.lb-act {{
  height: 36px;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: rgba(20, 18, 28, 0.58);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  color: #f4f0e8;
  font-size: 12.5px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  text-decoration: none;
  transition: all 0.2s ease;
}}
.lb-act:hover {{ border-color: rgba(216, 179, 109, 0.7); color: #f2d08b; }}
.lb-act.on {{ background: rgba(216, 179, 109, 0.24); border-color: #d8b36d; color: #f4d898; }}
.lb-act.liked {{ background: rgba(224, 72, 104, 0.85); border-color: rgba(255, 160, 180, 0.6); color: #fff; }}
.lb-act.sq {{ width: 36px; padding: 0; justify-content: center; font-size: 16px; }}

.lb-stage {{
  position: relative;
  z-index: 2;
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 6px 64px;
  overflow: hidden;
}}
.lb-stage img {{
  max-width: 100%;
  max-height: 100%;
  border-radius: 12px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.68);
  transition: transform 0.35s var(--ease), opacity 0.22s ease;
  cursor: zoom-in;
  user-select: none;
}}
.lb-stage img.zoomed {{
  transform: scale(1.95);
  cursor: zoom-out;
}}
.lb-nav {{
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 5;
  width: 46px;
  height: 46px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: rgba(18, 16, 26, 0.55);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: #fff;
  font-size: 18px;
  cursor: pointer;
  transition: all 0.2s ease;
}}
.lb-nav:hover {{ border-color: #d8b36d; color: #f2d08b; transform: translateY(-50%) scale(1.06); }}
.lb-prev {{ left: 16px; }}
.lb-next {{ right: 16px; }}

.lb-bottom {{
  position: relative;
  z-index: 4;
  padding: 8px 16px max(14px, env(safe-area-inset-bottom));
  background: linear-gradient(to top, rgba(8, 7, 12, 0.86), rgba(8, 7, 12, 0.38) 65%, transparent);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 9px;
}}
.lb-progress {{
  width: min(360px, 76vw);
  height: 2px;
  background: rgba(255, 255, 255, 0.14);
  border-radius: 2px;
  overflow: hidden;
  display: none;
}}
.lb-progress.on {{ display: block; }}
.lb-progress-fill {{
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, #d8b36d, #f5e1b6);
}}
.lb-meta {{
  font-size: 12px;
  color: rgba(255, 255, 255, 0.72);
  text-align: center;
  letter-spacing: 0.03em;
}}
.lb-strip {{
  display: flex;
  gap: 6px;
  max-width: min(92vw, 820px);
  overflow-x: auto;
  padding: 2px 4px;
  scrollbar-width: none;
}}
.lb-strip::-webkit-scrollbar {{ display: none; }}
.strip-it {{
  flex: 0 0 auto;
  width: 40px;
  height: 60px;
  border-radius: 6px;
  overflow: hidden;
  border: 2px solid transparent;
  opacity: 0.5;
  cursor: pointer;
  padding: 0;
  background: #1a1822;
  transition: all 0.2s var(--ease);
}}
.strip-it:hover {{ opacity: 0.85; }}
.strip-it.cur {{
  opacity: 1;
  border-color: #d8b36d;
  transform: translateY(-2px);
}}
.strip-it img {{
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}}

/* Floating Back-to-Top */
.to-top {{
  position: fixed;
  right: 20px;
  bottom: max(22px, env(safe-area-inset-bottom));
  z-index: 35;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  border: 1px solid var(--hairline-strong);
  background: var(--bg-elev);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  color: var(--text);
  font-size: 16px;
  cursor: pointer;
  box-shadow: var(--shadow-card);
  opacity: 0;
  pointer-events: none;
  transform: translateY(10px);
  transition: all 0.25s var(--ease);
}}
.to-top.show {{ opacity: 1; pointer-events: auto; transform: translateY(0); }}
.to-top:hover {{ border-color: var(--gold-border); color: var(--gold); }}

footer {{
  border-top: 1px solid var(--hairline);
  padding: 36px 20px 52px;
  text-align: center;
  color: var(--muted);
  font-size: 12px;
  letter-spacing: 0.06em;
}}

/* Mobile Responsive Polish (iPhone-first!) */
@media (max-width: 900px) {{
  .hero {{ grid-template-columns: minmax(0, 1fr); gap: 20px; padding-top: 18px; }}
  .hero-copy {{ min-width: 0; }}
  .triptych {{ width: 100%; max-width: 460px; margin: 0 auto; }}
  .trip-card.trip-0, .trip-card.trip-2 {{ transform: none; }}
}}
@media (max-width: 640px) {{
  .mast-inner {{ padding: 9px 12px; gap: 8px; }}
  .brand-en {{ font-size: 14.5px; letter-spacing: 0.15em; }}
  .brand-cn {{ display: none; }}
  .mast-actions {{ gap: 5px; }}
  .icon-btn span.hide-sm {{ display: none; }}
  .icon-btn {{ padding: 0 9px; height: 30px; font-size: 11.5px; }}
  .hero {{ padding: 16px 14px 14px; gap: 16px; }}
  .hero h1 {{ font-size: 32px; }}
  .hero-sub {{ font-size: 13px; }}
  .hero-metrics {{ gap: 14px; }}
  .metric b {{ font-size: 19px; }}
  .triptych {{ max-width: 100%; gap: 8px; }}
  .trip-card {{ border-radius: 12px; }}
  .trip-cap {{ font-size: 9px; left: 5px; bottom: 5px; padding: 2px 6px; }}
  .ch-wrap {{ padding: 2px 12px 12px; }}
  .ch-bar {{
    display: flex;
    width: 100%;
    max-width: 100%;
    flex-wrap: nowrap;
    overflow-x: auto;
    border-radius: 16px;
    scrollbar-width: none;
    -webkit-overflow-scrolling: touch;
  }}
  .ch-bar::-webkit-scrollbar {{ display: none; }}
  .ch-pill {{ flex: 0 0 auto; padding: 4px 11px 4px 5px; font-size: 12.5px; }}
  .ch-av, .ch-av-all {{ width: 24px; height: 24px; }}
  .ribbon {{ top: 49px; }}
  .ribbon-inner {{ padding: 8px 12px; gap: 7px; }}
  .rb-group.scroll-sm {{
    flex-wrap: nowrap;
    overflow-x: auto;
    max-width: 100%;
    scrollbar-width: none;
  }}
  .rb-group.scroll-sm::-webkit-scrollbar {{ display: none; }}
  .dens-wrap {{ display: none; }}
  .gallery {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
    padding: 14px 12px 44px;
  }}
  .card {{ border-radius: 11px; }}
  .card-veil {{ opacity: 1; padding: 18px 8px 7px; background: linear-gradient(to top, rgba(12,10,16,.52), transparent); }}
  .card-fav {{ width: 26px; height: 26px; font-size: 12px; }}
  .lb-stage {{ padding: 4px 10px; }}
  .lb-nav {{ width: 36px; height: 36px; font-size: 15px; }}
  .lb-prev {{ left: 8px; }}
  .lb-next {{ right: 8px; }}
  .lb-act span.hide-sm {{ display: none; }}
  .strip-it {{ width: 34px; height: 51px; }}
}}
</style>
</head>
<body>

<header class="masthead">
  <div class="mast-inner">
    <a class="brand" href="#dilraba">
      <span class="brand-en">MINGXINGKU</span>
      <span class="brand-cn">星光高定 · 统一比例棚拍画廊</span>
    </a>
    <div class="mast-actions">
      <button class="icon-btn primary" id="btn-slideshow" type="button" title="沉浸幻灯片放映">▶ <span class="hide-sm">沉浸放映</span></button>
      <button class="icon-btn" id="btn-fav-view" type="button" title="只看我的收藏">♡ <span class="fav-dot" id="fav-count">0</span></button>
      <button class="icon-btn" id="btn-guide" type="button" title="显示统一眼线比例参考线">⌖ <span class="hide-sm">比例线</span></button>
      <button class="icon-btn" id="btn-theme" type="button" title="切换画廊白昼 / 暗夜黑金">☾ <span class="hide-sm" id="theme-lbl">暗夜黑金</span></button>
    </div>
  </div>
</header>

<section class="hero">
  <div class="hero-copy">
    <div class="hero-eyebrow" id="hero-edition">EDITION 01 · ICE SAPPHIRE STUDIO</div>
    <h1 id="hero-title">迪丽热巴</h1>
    <div class="hero-en" id="hero-en">Dilraba Dilmurat</div>
    <p class="hero-sub" id="hero-sub">明艳高定 · 冰蓝白柔光棚拍。经双模型发丝级抠图去暗底、棚拍肤色白平衡统一与 22.6% 黄金面比几何锁定（1024×1536）。</p>
    <div class="hero-metrics">
      <div class="metric"><b id="stat-count">{n}</b><span>当前展厅</span></div>
      <div class="metric"><b>{total_all}</b><span>四星馆藏</span></div>
      <div class="metric"><b>22.6%</b><span>统一面部高度</span></div>
      <div class="metric"><b>{updated}</b><span>最新精修</span></div>
    </div>
    <div class="hero-cta">
      <button class="btn-luxe solid" id="hero-play" type="button">▶ 开启沉浸放映</button>
      <button class="btn-luxe" id="hero-shuffle" type="button">✦ 随机邂逅佳作</button>
    </div>
  </div>
  <div class="triptych" id="hero-triptych">{"".join(triptych_html)}</div>
</section>

<div class="ch-wrap">
  <div class="ch-bar" id="ch-bar" role="tablist" aria-label="明星频道">{"".join(ch_pills)}</div>
</div>

<nav class="ribbon" aria-label="排序、筛选与排版">
  <div class="ribbon-inner">
    <div class="rb-group">
      <div class="seg" role="group" aria-label="排序方式">
        <button class="sort-btn active" data-sort="rank">精选评分</button>
        <button class="sort-btn" data-sort="newest">最新优先 ↓</button>
        <button class="sort-btn" data-sort="oldest">最早优先 ↑</button>
        <button class="sort-btn" data-sort="shuffle">随机</button>
      </div>
    </div>
    <div class="rb-group scroll-sm" id="filter-row">
      <button class="chip active" data-filter="all">全部 ({n})</button>
      <button class="chip" data-filter="era:latest">2025–26 最新 ({c_latest})</button>
      <button class="chip" data-filter="era:new">本轮新增 ({c_new})</button>
      <button class="chip" data-filter="era:archive">经典典藏 ({c_archive})</button>
      <button class="chip" data-filter="min:9.4">殿堂 9.4+ ({c94})</button>
      <button class="chip" data-filter="min:9.0">精选 9.0+ ({c90})</button>
    </div>
    <div class="rb-group dens-wrap">
      <div class="seg" role="group" aria-label="画廊密度">
        <button class="dens-btn" data-dens="large">大画幅</button>
        <button class="dens-btn active" data-dens="std">标准</button>
        <button class="dens-btn" data-dens="compact">密排</button>
      </div>
    </div>
  </div>
</nav>

<main class="gallery" id="gallery">{"".join(cards)}</main>

<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="高清写真预览">
  <img class="lb-ambient" id="lb-bg" alt="" aria-hidden="true">
  <div class="lb-top">
    <div class="lb-title">
      <strong id="lb-star">迪丽热巴</strong>
      <span class="lb-count" id="lb-count">1 / {n}</span>
    </div>
    <div class="lb-tools">
      <button class="lb-act" id="lb-play" type="button">▶ <span class="hide-sm">自动放映</span></button>
      <button class="lb-act" id="lb-zoom" type="button">🔍 <span class="hide-sm">缩放</span></button>
      <button class="lb-act" id="lb-fav" type="button">♡ <span class="hide-sm">收藏</span></button>
      <a class="lb-act" id="lb-dl" href="#" download>↓ <span class="hide-sm">原图</span></a>
      <button class="lb-act sq" id="lb-close" type="button" aria-label="关闭">&#10005;</button>
    </div>
  </div>
  <div class="lb-stage" id="lb-stage">
    <button class="lb-nav lb-prev" id="lb-prev" type="button" aria-label="上一张">&#10094;</button>
    <img id="lb-img" alt="">
    <button class="lb-nav lb-next" id="lb-next" type="button" aria-label="下一张">&#10095;</button>
  </div>
  <div class="lb-bottom">
    <div class="lb-progress" id="lb-progress"><div class="lb-progress-fill" id="lb-pfill"></div></div>
    <div class="lb-meta" id="lb-meta"></div>
    <div class="lb-strip" id="lb-strip"></div>
  </div>
</div>

<button class="to-top" id="to-top" type="button" aria-label="回到顶部">↑</button>

<footer id="site-footer">MINGXINGKU · 星光高定棚拍画廊 · 四频道共 {total_all} 张（迪丽热巴 · 杨幂 · 倪妮 · 关之琳）· 统一比例与棚拍光影精修</footer>

<script>
const IMG_VER = '?v=3';
const CHANNELS = {channels_json};
const chMap = Object.fromEntries(CHANNELS.map(c => [c.slug, c]));
const ALL_META = {{
  slug: 'all',
  name: '全部星光',
  en_name: 'Dilraba · Yang Mi · Ni Ni · Rosamund Kwan',
  subtitle: '四大明星 1,610 张统一比例高定棚拍合并总览，同屏感受一致的黄金面比与杂志棚拍光影',
  edition: 'COMPLETE COLLECTION · 4 MUSES',
  count: {total_all},
  glow_l: 'rgba(226, 206, 170, 0.42)',
  glow_d: 'rgba(216, 179, 109, 0.16)',
  top3: [CHANNELS[0].top3[0], CHANNELS[1].top3[0], CHANNELS[2].top3[0]]
}};

const gal = document.getElementById('gallery');
const filterRow = document.getElementById('filter-row');
const lb = document.getElementById('lightbox');
const lbi = document.getElementById('lb-img');
const lbbg = document.getElementById('lb-bg');
const lbm = document.getElementById('lb-meta');
const lbStar = document.getElementById('lb-star');
const lbCount = document.getElementById('lb-count');
const lbStrip = document.getElementById('lb-strip');
const lbFavBtn = document.getElementById('lb-fav');
const lbDl = document.getElementById('lb-dl');
const lbPlayBtn = document.getElementById('lb-play');
const lbProg = document.getElementById('lb-progress');
const lbPfill = document.getElementById('lb-pfill');
const favCountEl = document.getElementById('fav-count');
const btnFavView = document.getElementById('btn-fav-view');

const FAV_KEY = 'mxk_favorites_v1';
const favs = new Set(JSON.parse(localStorage.getItem(FAV_KEY) || '[]'));
function saveFavs() {{
  localStorage.setItem(FAV_KEY, JSON.stringify([...favs]));
  favCountEl.textContent = favs.size;
}}
favCountEl.textContent = favs.size;

// Theme management (Atelier Ivory default / Velvet Noir)
const savedTheme = localStorage.getItem('mxk_theme') || 'ivory';
function applyTheme(t) {{
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem('mxk_theme', t);
  const btn = document.getElementById('btn-theme');
  btn.innerHTML = t === 'ivory'
    ? '☾ <span class="hide-sm" id="theme-lbl">暗夜黑金</span>'
    : '☀ <span class="hide-sm" id="theme-lbl">画廊白昼</span>';
  applyAura(activeSlug);
}}

function applyAura(slug) {{
  const meta = slug === 'all' ? ALL_META : (chMap[slug] || CHANNELS[0]);
  const isNoir = document.documentElement.getAttribute('data-theme') === 'noir';
  document.documentElement.style.setProperty('--aura', isNoir ? meta.glow_d : meta.glow_l);
}}

let activeSlug = 'dilraba';
let all = [...gal.querySelectorAll('.card')];
let vis = [...all];
let cur = -1;
let curSort = 'rank';
let curFilter = 'all';
let favOnly = false;
let shuffleSeed = 1;
let playTimer = null;
const PLAY_MS = 3800;

const cache = {{
  dilraba: {{ nodes: [...all], photos: null }}
}};

function syncFavUI(node) {{
  const k = node.dataset.key;
  const liked = favs.has(k);
  node.classList.toggle('is-fav', liked);
  const b = node.querySelector('.card-fav');
  if (b) {{
    b.classList.toggle('liked', liked);
    b.innerHTML = liked ? '&#9829;' : '&#9825;';
  }}
}}

function toggleFav(key) {{
  if (favs.has(key)) favs.delete(key);
  else favs.add(key);
  saveFavs();
  all.forEach(n => {{ if (n.dataset.key === key) syncFavUI(n); }});
  if (cur >= 0 && vis[cur] && vis[cur].dataset.key === key) updateLbFav();
  if (favOnly) applyView();
}}

function makeCardNode(p, starName, slug, showStarTag = false, eager = false) {{
  const a = document.createElement('a');
  const key = `${{slug}}:${{p.rank}}`;
  a.className = 'card';
  a.href = p.src;
  a.dataset.key = key;
  a.dataset.slug = slug;
  a.dataset.star = starName;
  a.dataset.rank = p.rank;
  a.dataset.score = p.score;
  a.dataset.thumb = p.thumb_480 + IMG_VER;
  a.dataset.era = p.era || 'curated';
  a.dataset.eraLabel = p.era_label || '高定大片';
  a.dataset.order = p.added_order || p.rank;
  a.dataset.meta = `${{p.era_label || '高定大片'}} · 脸高 ${{(p.face_h * 100).toFixed(1)}}% · 眼线 ${{(p.eye_y * 100).toFixed(1)}}% · 人物高 ${{(p.person_h * 100).toFixed(1)}}%`;
  const tagNew = (p.era === 'latest') ? '<span class="card-new">NEW</span>' : '';
  const tagStar = showStarTag ? `<span class="card-star-tag">${{starName}}</span>` : '';
  const rk = String(p.rank).padStart(2, '0');
  const ld = eager ? 'eager' : 'lazy';
  a.innerHTML = `<img src="${{p.thumb_480}}${{IMG_VER}}" srcset="${{p.thumb_480}}${{IMG_VER}} 480w, ${{p.thumb_720}}${{IMG_VER}} 720w" sizes="(max-width:640px) 48vw, (max-width:1100px) 30vw, 240px" width="480" height="720" loading="${{ld}}" decoding="async" alt="${{starName}} #${{p.rank}}">${{tagStar}}${{tagNew}}<span class="eye-guide" aria-hidden="true"></span><div class="card-veil"><div class="card-meta-l"><span class="card-rank">#${{rk}}</span><span class="card-score">${{p.score}}</span></div><button class="card-fav" type="button" data-fav-key="${{key}}" aria-label="收藏">&#9825;</button></div>`;
  syncFavUI(a);
  return a;
}}

function bindCards(nodes) {{
  nodes.forEach(c => {{
    syncFavUI(c);
    c.onclick = e => {{
      const fb = e.target.closest('.card-fav');
      if (fb) {{
        e.preventDefault();
        e.stopPropagation();
        toggleFav(fb.dataset.favKey);
        return;
      }}
      e.preventDefault();
      show(vis.indexOf(c));
    }};
  }});
}}
bindCards(all);

function matchFilter(c) {{
  if (favOnly && !favs.has(c.dataset.key)) return false;
  if (curFilter === 'all') return true;
  if (curFilter.startsWith('star:')) return c.dataset.slug === curFilter.slice(5);
  if (curFilter === 'era:latest') return c.dataset.era === 'latest';
  if (curFilter === 'era:new') return c.dataset.era === 'latest' || c.dataset.era === 'added';
  if (curFilter === 'era:archive') return c.dataset.era === 'archive';
  if (curFilter === 'era:classic') return c.dataset.era === 'classic';
  if (curFilter.startsWith('min:')) return +c.dataset.score >= +curFilter.slice(4);
  return true;
}}

function pseudoHash(str) {{
  let h = shuffleSeed * 2654435761;
  for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 2246822519);
  return (h >>> 0);
}}

function applyView() {{
  const sorted = [...all].sort((a, b) => {{
    if (curSort === 'newest') return (+b.dataset.order) - (+a.dataset.order);
    if (curSort === 'oldest') return (+a.dataset.order) - (+b.dataset.order);
    if (curSort === 'shuffle') return pseudoHash(a.dataset.key) - pseudoHash(b.dataset.key);
    if (activeSlug === 'all') {{
      const rDiff = (+a.dataset.rank) - (+b.dataset.rank);
      if (rDiff !== 0) return rDiff;
      return (+b.dataset.score) - (+a.dataset.score);
    }}
    return (+a.dataset.rank) - (+b.dataset.rank);
  }});
  const frag = document.createDocumentFragment();
  vis = [];
  for (const c of sorted) {{
    const ok = matchFilter(c);
    c.style.display = ok ? '' : 'none';
    if (ok) vis.push(c);
    frag.appendChild(c);
  }}
  gal.innerHTML = '';
  if (!vis.length) {{
    gal.innerHTML = `<div class="loading-tip">${{favOnly ? '还没有收藏作品，点击任意作品右下角的 ♡ 即可收入展厅收藏夹。' : '当前筛选条件下暂无匹配作品。'}}</div>`;
  }} else {{
    gal.appendChild(frag);
  }}
}}

function renderTriptych(meta) {{
  const box = document.getElementById('hero-triptych');
  box.innerHTML = meta.top3.map((t, i) =>
    `<button class="trip-card trip-${{i}}" data-trip-src="${{t.src}}" aria-label="查看精选 #${{t.rank}}">` +
    `<img src="${{t.thumb}}${{IMG_VER}}" alt="${{meta.name}} #${{t.rank}}" loading="eager" decoding="async">` +
    `<span class="trip-cap">NO.${{String(t.rank).padStart(2, '0')}} · ${{t.score}}</span></button>`
  ).join('');
  box.querySelectorAll('.trip-card').forEach(btn => {{
    btn.onclick = () => {{
      const targetSrc = btn.dataset.tripSrc;
      const idx = vis.findIndex(c => c.getAttribute('href') === targetSrc);
      show(idx >= 0 ? idx : 0);
    }};
  }});
}}

function renderFilters(slug, nodes) {{
  const n = nodes.length;
  const c94 = nodes.filter(c => +c.dataset.score >= 9.4).length;
  const c90 = nodes.filter(c => +c.dataset.score >= 9.0).length;
  let chips = [];
  if (slug === 'all') {{
    chips = [
      ['all', `全部 (${{n}})`],
      ['min:9.4', `殿堂 9.4+ (${{c94}})`],
      ['min:9.0', `精选 9.0+ (${{c90}})`],
      ...CHANNELS.map(c => [`star:${{c.slug}}`, `${{c.name}} (${{c.count}})`])
    ];
  }} else if (slug === 'dilraba') {{
    const cl = nodes.filter(c => c.dataset.era === 'latest').length;
    const cn = nodes.filter(c => c.dataset.era === 'latest' || c.dataset.era === 'added').length;
    const ca = nodes.filter(c => c.dataset.era === 'archive').length;
    chips = [
      ['all', `全部 (${{n}})`], ['era:latest', `2025–26 最新 (${{cl}})`], ['era:new', `本轮新增 (${{cn}})`],
      ['era:archive', `经典典藏 (${{ca}})`], ['min:9.4', `殿堂 9.4+ (${{c94}})`], ['min:9.0', `精选 9.0+ (${{c90}})`]
    ];
  }} else if (slug === 'guanzhilin') {{
    const cc = nodes.filter(c => c.dataset.era === 'classic').length;
    chips = [['all', `全部 (${{n}})`], ['era:classic', `经典港风 (${{cc}})`], ['min:9.4', `殿堂 9.4+ (${{c94}})`], ['min:9.0', `精选 9.0+ (${{c90}})`]];
  }} else {{
    const cl = nodes.filter(c => c.dataset.era === 'latest').length;
    chips = [['all', `全部 (${{n}})`]];
    if (cl > 0) chips.push(['era:latest', `近期精选 (${{cl}})`]);
    chips.push(['min:9.4', `殿堂 9.4+ (${{c94}})`], ['min:9.0', `精选 9.0+ (${{c90}})`]);
  }}
  filterRow.innerHTML = chips.map(([f, txt], i) => `<button class="chip${{i === 0 ? ' active' : ''}}" data-filter="${{f}}">${{txt}}</button>`).join('');
  filterRow.querySelectorAll('.chip').forEach(b => b.onclick = () => {{
    filterRow.querySelectorAll('.chip').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    curFilter = b.dataset.filter;
    applyView();
  }});
}}

async function ensureChannelData(slug) {{
  if (cache[slug] && cache[slug].photos) return cache[slug].photos;
  const ch = chMap[slug];
  const res = await fetch(ch.data_url);
  const data = await res.json();
  if (!cache[slug]) {{
    const nodes = data.map((p, idx) => makeCardNode(p, ch.name, slug, false, idx < 12));
    bindCards(nodes);
    cache[slug] = {{ nodes, photos: data }};
  }} else {{
    cache[slug].photos = data;
  }}
  return data;
}}

async function switchChannel(slug, pushHash = true) {{
  if (slug !== 'all' && !chMap[slug]) slug = 'dilraba';
  const meta = slug === 'all' ? ALL_META : chMap[slug];
  activeSlug = slug;
  applyAura(slug);
  document.querySelectorAll('.ch-pill').forEach(b => {{
    const on = b.dataset.slug === slug;
    b.classList.toggle('active', on);
    b.setAttribute('aria-selected', on ? 'true' : 'false');
  }});
  document.getElementById('hero-edition').textContent = meta.edition;
  document.getElementById('hero-title').textContent = meta.name;
  document.getElementById('hero-en').textContent = meta.en_name;
  document.getElementById('hero-sub').textContent = `${{meta.subtitle}}。经双模型发丝级抠图去暗底、棚拍肤色白平衡统一与 22.6% 黄金面比几何锁定（1024×1536）。`;
  document.getElementById('stat-count').textContent = meta.count;
  document.title = `${{meta.name}} · MINGXINGKU 星光高定画廊`;
  renderTriptych(meta);
  if (pushHash && location.hash !== `#${{slug}}`) history.replaceState(null, '', `#${{slug}}`);

  curFilter = 'all';
  if (slug === 'all') {{
    if (!cache['all']) {{
      gal.innerHTML = `<div class="loading-tip">正在汇聚四星 1,610 张高定馆藏...</div>`;
      const datasets = await Promise.all(CHANNELS.map(c => ensureChannelData(c.slug)));
      const merged = [];
      datasets.forEach((data, idx) => {{
        const ch = CHANNELS[idx];
        data.forEach((p, i) => merged.push(makeCardNode(p, ch.name, ch.slug, true, i < 4)));
      }});
      bindCards(merged);
      cache['all'] = {{ nodes: merged, photos: null }};
    }}
    all = cache['all'].nodes;
  }} else {{
    if (!cache[slug]) {{
      gal.innerHTML = `<div class="loading-tip">正在进入 ${{meta.name}} 展厅（${{meta.count}} 张）...</div>`;
      await ensureChannelData(slug);
    }}
    all = cache[slug].nodes;
  }}
  renderFilters(slug, all);
  applyView();
  window.scrollTo({{ top: 0, behavior: 'instant' }});
}}

// Cinema Lightbox with Filmstrip, Zoom, Ambient Backdrop & Slideshow
function preload(i) {{
  if (!vis.length) return;
  const im = new Image();
  im.src = vis[(i + vis.length) % vis.length].getAttribute('href') + IMG_VER;
}}

function updateLbFav() {{
  if (cur < 0 || !vis[cur]) return;
  const liked = favs.has(vis[cur].dataset.key);
  lbFavBtn.classList.toggle('liked', liked);
  lbFavBtn.innerHTML = liked
    ? '&#9829; <span class="hide-sm">已收藏</span>'
    : '&#9825; <span class="hide-sm">收藏</span>';
}}

function renderStrip() {{
  const total = vis.length;
  const radius = 7;
  const items = [];
  const start = Math.max(0, cur - radius);
  const end = Math.min(total - 1, cur + radius);
  for (let i = start; i <= end; i++) {{
    const c = vis[i];
    items.push(
      `<button class="strip-it${{i === cur ? ' cur' : ''}}" data-sidx="${{i}}" type="button">` +
      `<img src="${{c.dataset.thumb}}" alt="" loading="lazy"></button>`
    );
  }}
  lbStrip.innerHTML = items.join('');
  lbStrip.querySelectorAll('.strip-it').forEach(b => b.onclick = () => show(+b.dataset.sidx));
  const curEl = lbStrip.querySelector('.strip-it.cur');
  if (curEl) curEl.scrollIntoView({{ inline: 'center', block: 'nearest', behavior: 'smooth' }});
}}

function show(i) {{
  if (!vis.length) return;
  cur = (i + vis.length) % vis.length;
  const c = vis[cur];
  const fullUrl = c.getAttribute('href') + IMG_VER;
  lbi.classList.remove('zoomed');
  lbi.src = fullUrl;
  lbbg.src = c.dataset.thumb;
  lbStar.textContent = c.dataset.star;
  lbCount.textContent = `${{cur + 1}} / ${{vis.length}}`;
  lbm.textContent = `原序 #${{c.dataset.rank}} · 评分 ${{c.dataset.score}} · ${{c.dataset.meta}}`;
  lbDl.href = fullUrl;
  lbDl.download = `${{c.dataset.slug}}_${{String(c.dataset.rank).padStart(3, '0')}}.webp`;
  updateLbFav();
  renderStrip();
  lb.classList.add('open');
  document.body.style.overflow = 'hidden';
  preload(cur + 1);
  preload(cur - 1);
  if (playTimer) restartProgress();
}}

function closeLb() {{
  stopPlay();
  lbi.classList.remove('zoomed');
  lb.classList.remove('open');
  document.body.style.overflow = '';
}}

function restartProgress() {{
  lbPfill.style.transition = 'none';
  lbPfill.style.width = '0%';
  void lbPfill.offsetWidth;
  lbPfill.style.transition = `width ${{PLAY_MS}}ms linear`;
  lbPfill.style.width = '100%';
}}

function startPlay() {{
  if (!lb.classList.contains('open')) show(0);
  stopPlay();
  lbPlayBtn.classList.add('on');
  lbPlayBtn.innerHTML = '❚❚ <span class="hide-sm">暂停放映</span>';
  lbProg.classList.add('on');
  restartProgress();
  playTimer = setInterval(() => {{ show(cur + 1); }}, PLAY_MS);
}}

function stopPlay() {{
  if (playTimer) clearInterval(playTimer);
  playTimer = null;
  lbPlayBtn.classList.remove('on');
  lbPlayBtn.innerHTML = '▶ <span class="hide-sm">自动放映</span>';
  lbProg.classList.remove('on');
}}

// Bindings
document.querySelectorAll('.ch-pill').forEach(b => b.onclick = () => switchChannel(b.dataset.slug, true));
window.addEventListener('hashchange', () => {{
  const h = location.hash.replace('#', '');
  if ((h === 'all' || chMap[h]) && h !== activeSlug) switchChannel(h, false);
}});

document.getElementById('btn-theme').onclick = () => {{
  const next = document.documentElement.getAttribute('data-theme') === 'ivory' ? 'noir' : 'ivory';
  applyTheme(next);
}};
document.getElementById('btn-guide').onclick = e => {{
  const on = document.body.classList.toggle('show-guides');
  e.currentTarget.classList.toggle('active', on);
}};
btnFavView.onclick = () => {{
  favOnly = !favOnly;
  btnFavView.classList.toggle('active', favOnly);
  applyView();
}};
document.getElementById('btn-slideshow').onclick = () => startPlay();
document.getElementById('hero-play').onclick = () => startPlay();
document.getElementById('hero-shuffle').onclick = () => {{
  if (!vis.length) return;
  show(Math.floor(Math.random() * Math.min(vis.length, 120)));
}};

// Bind initial triptych clicks
renderTriptych(CHANNELS[0]);

document.querySelectorAll('.sort-btn').forEach(b => b.onclick = () => {{
  document.querySelectorAll('.sort-btn').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  curSort = b.dataset.sort;
  if (curSort === 'shuffle') shuffleSeed++;
  applyView();
}});
filterRow.querySelectorAll('.chip').forEach(b => b.onclick = () => {{
  filterRow.querySelectorAll('.chip').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  curFilter = b.dataset.filter;
  applyView();
}});
document.querySelectorAll('.dens-btn').forEach(b => b.onclick = () => {{
  document.querySelectorAll('.dens-btn').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  gal.classList.remove('dens-large', 'dens-compact');
  if (b.dataset.dens === 'large') gal.classList.add('dens-large');
  if (b.dataset.dens === 'compact') gal.classList.add('dens-compact');
}});

// Lightbox controls & touch gestures
document.getElementById('lb-prev').onclick = () => show(cur - 1);
document.getElementById('lb-next').onclick = () => show(cur + 1);
document.getElementById('lb-close').onclick = closeLb;
lbPlayBtn.onclick = () => (playTimer ? stopPlay() : startPlay());
document.getElementById('lb-zoom').onclick = () => lbi.classList.toggle('zoomed');
lbi.onclick = () => lbi.classList.toggle('zoomed');
lbFavBtn.onclick = () => {{ if (cur >= 0 && vis[cur]) toggleFav(vis[cur].dataset.key); }};
document.getElementById('lb-stage').onclick = e => {{ if (e.target === e.currentTarget) closeLb(); }};

let tx = 0, ty = 0;
lb.addEventListener('touchstart', e => {{ tx = e.touches[0].clientX; ty = e.touches[0].clientY; }}, {{ passive: true }});
lb.addEventListener('touchend', e => {{
  const dx = e.changedTouches[0].clientX - tx;
  const dy = e.changedTouches[0].clientY - ty;
  if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy)) show(dx > 0 ? cur - 1 : cur + 1);
  else if (dy > 90 && Math.abs(dy) > Math.abs(dx)) closeLb();
}}, {{ passive: true }});

document.addEventListener('keydown', e => {{
  if (!lb.classList.contains('open')) return;
  if (e.key === 'ArrowLeft') show(cur - 1);
  else if (e.key === 'ArrowRight') show(cur + 1);
  else if (e.key === 'Escape') closeLb();
  else if (e.key === ' ') {{ e.preventDefault(); playTimer ? stopPlay() : startPlay(); }}
  else if (e.key === 'z' || e.key === 'Z') lbi.classList.toggle('zoomed');
  else if (e.key === 'h' || e.key === 'H') {{ if (cur >= 0 && vis[cur]) toggleFav(vis[cur].dataset.key); }}
}});

// Back to top
const toTop = document.getElementById('to-top');
window.addEventListener('scroll', () => {{
  toTop.classList.toggle('show', window.scrollY > 520);
}}, {{ passive: true }});
toTop.onclick = () => window.scrollTo({{ top: 0, behavior: 'smooth' }});

// Init theme & deep-link hash
applyTheme(savedTheme);
const initHash = location.hash.replace('#', '');
if (initHash && (initHash === 'all' || chMap[initHash]) && initHash !== 'dilraba') {{
  switchChannel(initHash, false);
}}
</script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"Built Luxury Editorial MINGXINGKU index.html ({len(channels)} channels + All-Stars, {total_all} total portraits!)")


if __name__ == "__main__":
    build()
