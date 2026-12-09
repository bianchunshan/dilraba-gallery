#!/usr/bin/env python3
"""Generate index.html for the Multi-Channel Curated Studio Portrait Hub (Dilraba / Yang Mi / Ni Ni / Rosamund Kwan)."""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build():
    channels_path = ROOT / "channels/index.json"
    photos = json.loads((ROOT / "new_photos.json").read_text(encoding="utf-8"))
    photos.sort(key=lambda x: x["rank"])
    n = len(photos)
    top_score = max((p["score"] for p in photos), default=9.8)
    updated = dt.date.today().strftime("%m.%d")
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

    total_all = sum(int(c["count"]) for c in channels)

    c_latest = sum(1 for p in photos if p.get("era") == "latest")
    c_new = sum(1 for p in photos if p.get("era") in ("latest", "added"))
    c_archive = sum(1 for p in photos if p.get("era") == "archive")
    c94 = sum(1 for p in photos if p["score"] >= 9.4)
    c90 = sum(1 for p in photos if p["score"] >= 9.0)

    # Render channel switcher pills with circular mini avatars
    ch_pills = []
    for idx, c in enumerate(channels):
        act = " active" if idx == 0 else ""
        ch_pills.append(
            f'<button class="ch-pill{act}" data-slug="{c["slug"]}">'
            f'<img class="ch-av" src="{c["cover"]}" alt="{c["name"]}" width="26" height="26" loading="eager">'
            f'<span class="ch-name">{c["name"]}</span>'
            f'<span class="ch-cnt">{c["count"]}</span></button>'
        )

    # SSR initial cards for default channel (Dilraba) so first paint is instant
    cards = []
    for p in photos:
        era = p.get("era", "archive")
        era_label = p.get("era_label", "经典典藏")
        added_order = int(p.get("added_order", p["rank"]))
        tag_html = '<span class="tag-new">NEW</span>' if era == "latest" else ""
        cards.append(
            f'<a class="card" href="{p["src"]}" data-rank="{p["rank"]}" data-score="{p["score"]}" '
            f'data-era="{era}" data-era-label="{era_label}" data-order="{added_order}" '
            f'data-meta="{era_label} · 脸高 {p["face_h"]*100:.1f}% · 眼线 {p["eye_y"]*100:.1f}% · 人物高 {p["person_h"]*100:.1f}%">'
            f'<span class="badge">#{p["rank"]} <span class="score">{p["score"]}</span></span>'
            f'{tag_html}'
            f'<img src="{p["thumb_480"]}" srcset="{p["thumb_480"]} 480w, {p["thumb_720"]} 720w" '
            f'sizes="(max-width:640px) 48vw, 260px" width="480" height="720" loading="lazy" decoding="async" '
            f'alt="迪丽热巴 #{p["rank"]}"></a>'
        )

    channels_json = json.dumps(channels, ensure_ascii=False)

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>星光高定 · 统一比例精选棚拍画廊</title>
<meta name="description" content="迪丽热巴、杨幂、倪妮、关之琳四频道高清写真精选画廊，共 {total_all} 张，统一面部与人物比例、专属高调棚拍光影与新旧顺序排序。">
<meta property="og:title" content="星光高定 · 统一比例精选棚拍画廊">
<meta property="og:description" content="迪丽热巴 · 杨幂 · 倪妮 · 关之琳，共 {total_all} 张统一比例高定棚拍人像。">
<meta property="og:type" content="website">
<meta property="og:image" content="{og_img}">
<style>
:root{{--bg:#0d0b10;--card:#1c1824;--text:#f2eee8;--muted:#9a93a5;--gold:#d8b16a;--gold-soft:rgba(216,177,106,.16)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:radial-gradient(1200px 500px at 50% -100px,rgba(216,177,106,.10),transparent 60%),var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif;-webkit-font-smoothing:antialiased}}
header{{padding:44px 20px 20px;text-align:center}}
.kicker{{display:inline-block;font-size:12px;letter-spacing:.34em;text-indent:.34em;color:var(--gold);margin-bottom:12px;text-transform:uppercase}}
h1{{margin:0;font-size:clamp(26px,5.4vw,46px);font-weight:650;letter-spacing:.06em}}
.sub{{margin:10px auto 0;max-width:660px;color:var(--muted);font-size:13.5px;line-height:1.75}}
.stats{{display:flex;justify-content:center;gap:28px;margin-top:18px}}
.stat b{{display:block;color:var(--gold);font-size:23px}}
.stat span{{font-size:11.5px;color:var(--muted)}}
.ch-bar{{display:flex;justify-content:center;gap:8px;flex-wrap:wrap;padding:0 14px 16px;max-width:960px;margin:0 auto}}
.ch-pill{{display:inline-flex;align-items:center;gap:8px;padding:5px 13px 5px 6px;border-radius:999px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);color:var(--text);font-size:13.5px;font-weight:500;cursor:pointer;transition:all .22s ease}}
.ch-pill:hover{{border-color:rgba(216,177,106,.55);transform:translateY(-1px)}}
.ch-pill.active{{background:var(--gold-soft);border-color:var(--gold);color:var(--gold);box-shadow:0 0 18px rgba(216,177,106,.18)}}
.ch-av{{width:26px;height:26px;border-radius:50%;object-fit:cover;object-position:50% 22%;border:1px solid rgba(255,255,255,.22)}}
.ch-cnt{{font-size:11px;color:var(--muted);background:rgba(0,0,0,.32);padding:2px 7px;border-radius:999px}}
.ch-pill.active .ch-cnt{{color:var(--gold);background:rgba(216,177,106,.18)}}
.toolbar{{position:sticky;top:0;z-index:20;display:flex;flex-direction:column;align-items:center;gap:8px;padding:11px 14px;background:rgba(13,11,16,.88);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.06);border-top:1px solid rgba(255,255,255,.05)}}
.tb-row{{display:flex;justify-content:center;align-items:center;gap:7px;flex-wrap:wrap}}
.tb-label{{font-size:11px;color:var(--muted);letter-spacing:.08em;margin-right:2px}}
.chip,.sort-btn{{border:1px solid rgba(255,255,255,.12);background:transparent;color:var(--muted);padding:6px 13px;border-radius:999px;font-size:12.5px;cursor:pointer;transition:all .2s ease;white-space:nowrap}}
.chip:hover,.sort-btn:hover{{color:var(--text);border-color:rgba(216,177,106,.5)}}
.chip.active,.sort-btn.active{{background:var(--gold-soft);border-color:var(--gold);color:var(--gold)}}
.sort-group{{display:inline-flex;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);border-radius:999px;padding:2px;gap:2px}}
.sort-btn{{border:none;padding:5px 12px;font-size:12px}}
.sort-btn.active{{background:var(--gold-soft);color:var(--gold)}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px;padding:22px clamp(14px,3vw,36px) 44px;max-width:1720px;margin:0 auto;min-height:40vh}}
.loading-tip{{grid-column:1/-1;text-align:center;color:var(--muted);padding:60px 20px;font-size:14px}}
@media(max-width:640px){{header{{padding:32px 14px 14px}}.gallery{{grid-template-columns:repeat(2,1fr);gap:10px;padding:14px 12px 30px}}.chip{{padding:5px 10px;font-size:12px}}.sort-btn{{padding:5px 10px;font-size:11.5px}}.ch-pill{{padding:4px 10px 4px 5px;font-size:12.5px;gap:6px}}.ch-av{{width:22px;height:22px}}}}
.card{{position:relative;display:block;border-radius:14px;overflow:hidden;background:var(--card);box-shadow:0 3px 14px rgba(0,0,0,.38);transition:transform .28s ease;text-decoration:none}}
.card:hover{{transform:translateY(-3px)}}
.card img{{width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;display:block;background:#17131d}}
.badge{{position:absolute;left:10px;top:10px;z-index:2;background:rgba(10,8,14,.68);border:1px solid rgba(255,255,255,.1);padding:4px 10px;border-radius:999px;font-size:11px;color:var(--text)}}
.badge .score{{color:var(--gold)}}
.tag-new{{position:absolute;right:10px;top:10px;z-index:2;background:rgba(216,177,106,.22);border:1px solid rgba(216,177,106,.65);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);padding:3px 7px;border-radius:999px;font-size:10px;font-weight:600;letter-spacing:.08em;color:var(--gold)}}
.lightbox{{position:fixed;inset:0;z-index:100;display:none;align-items:center;justify-content:center;background:rgba(8,6,11,.94);touch-action:pan-y}}
.lightbox.open{{display:flex}}
.lightbox img{{max-width:min(94vw,1024px);max-height:86vh;border-radius:10px;box-shadow:0 12px 40px rgba(0,0,0,.6)}}
.lb-meta{{position:fixed;left:0;right:0;bottom:20px;text-align:center;color:var(--muted);font-size:13px;padding:0 16px}}
.lb-btn{{position:fixed;top:50%;transform:translateY(-50%);width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.16);background:rgba(20,17,26,.75);color:var(--text);font-size:18px;cursor:pointer}}
.lb-prev{{left:18px}}.lb-next{{right:18px}}.lb-close{{top:18px;right:18px;transform:none}}
footer{{padding:30px 20px 44px;text-align:center;color:var(--muted);font-size:12px}}
</style>
</head>
<body>
<header>
  <span class="kicker" id="hero-kicker">Dilraba Dilmurat · Curated Studio Edition</span>
  <h1 id="hero-title">迪丽热巴 · 统一比例精选画廊</h1>
  <p class="sub" id="hero-sub">明艳高定 · 冰蓝白柔光棚拍。经 ArcFace 身份锁定、双闸门去重、统一几何比例抠图与棚拍亮度校准（1024×1536）。</p>
  <div class="stats">
    <div class="stat"><b id="stat-count">{n}</b><span>当前频道</span></div>
    <div class="stat"><b>{total_all}</b><span>四频道总计</span></div>
    <div class="stat"><b>{updated}</b><span>更新</span></div>
  </div>
</header>
<div class="ch-bar" id="ch-bar" role="tablist" aria-label="明星频道">{"".join(ch_pills)}</div>
<nav class="toolbar" aria-label="排序与筛选">
  <div class="tb-row">
    <span class="tb-label">排序</span>
    <div class="sort-group" role="group" aria-label="排序方式">
      <button class="sort-btn active" data-sort="rank">评分排序</button>
      <button class="sort-btn" data-sort="newest">最新优先 ↓</button>
      <button class="sort-btn" data-sort="oldest">最早优先 ↑</button>
    </div>
  </div>
  <div class="tb-row" id="filter-row">
    <button class="chip active" data-filter="all">全部 ({n})</button>
    <button class="chip" data-filter="era:latest">2025–26 最新 ({c_latest})</button>
    <button class="chip" data-filter="era:new">本轮新增 ({c_new})</button>
    <button class="chip" data-filter="era:archive">经典典藏 ({c_archive})</button>
    <button class="chip" data-filter="min:9.4">殿堂 9.4+ ({c94})</button>
    <button class="chip" data-filter="min:9.0">精选 9.0+ ({c90})</button>
  </div>
</nav>
<main class="gallery" id="gallery">{"".join(cards)}</main>
<div class="lightbox" id="lightbox">
  <img id="lb-img" alt="">
  <div class="lb-meta" id="lb-meta"></div>
  <button class="lb-btn lb-prev" id="lb-prev" aria-label="上一张">&#10094;</button>
  <button class="lb-btn lb-next" id="lb-next" aria-label="下一张">&#10095;</button>
  <button class="lb-btn lb-close" id="lb-close" aria-label="关闭">&#10005;</button>
</div>
<footer id="site-footer">四频道共 {total_all} 张（迪丽热巴 · 杨幂 · 倪妮 · 关之琳）· 统一面部与人物比例 · Curated Studio Hub</footer>
<script>
const CHANNELS={channels_json};
const chMap=Object.fromEntries(CHANNELS.map(c=>[c.slug,c]));
const cache={{}};
const gal=document.getElementById('gallery');
const filterRow=document.getElementById('filter-row');
const lb=document.getElementById('lightbox'),lbi=document.getElementById('lb-img'),lbm=document.getElementById('lb-meta');

let activeSlug='dilraba';
let all=[...gal.querySelectorAll('.card')];
let vis=[...all],cur=-1,tx=0,curSort='rank',curFilter='all';

// Save initial SSR Dilraba DOM nodes for instant switching back
cache['dilraba']={{nodes:[...all],photos:null}};

function matchFilter(c){{
  if(curFilter==='all')return true;
  if(curFilter==='era:latest')return c.dataset.era==='latest';
  if(curFilter==='era:new')return c.dataset.era==='latest'||c.dataset.era==='added';
  if(curFilter==='era:archive')return c.dataset.era==='archive';
  if(curFilter==='era:classic')return c.dataset.era==='classic';
  if(curFilter.startsWith('min:'))return +c.dataset.score>=+curFilter.slice(4);
  return true;
}}

function applyView(){{
  const sorted=[...all].sort((a,b)=>{{
    if(curSort==='newest')return (+b.dataset.order)-(+a.dataset.order);
    if(curSort==='oldest')return (+a.dataset.order)-(+b.dataset.order);
    return (+a.dataset.rank)-(+b.dataset.rank);
  }});
  const frag=document.createDocumentFragment();
  vis=[];
  for(const c of sorted){{
    const ok=matchFilter(c);
    c.style.display=ok?'':'none';
    if(ok)vis.push(c);
    frag.appendChild(c);
  }}
  gal.innerHTML='';
  gal.appendChild(frag);
}}

function preload(i){{if(!vis.length)return;const im=new Image();im.src=vis[(i+vis.length)%vis.length].href;}}
function show(i){{
  if(!vis.length)return;
  cur=(i+vis.length)%vis.length;
  const c=vis[cur];
  lbi.src=c.href;
  lbm.textContent=`${{chMap[activeSlug].name}} · 第 ${{cur+1}} / ${{vis.length}} 张 · 原序 #${{c.dataset.rank}} · 评分 ${{c.dataset.score}} · ${{c.dataset.meta}}`;
  lb.classList.add('open');
  preload(cur+1);preload(cur-1);
}}
function bindCards(nodes){{
  nodes.forEach(c=>c.onclick=e=>{{e.preventDefault();show(vis.indexOf(c));}});
}}
bindCards(all);

function renderFilters(slug,nodes){{
  const n=nodes.length;
  const c94=nodes.filter(c=>+c.dataset.score>=9.4).length;
  const c90=nodes.filter(c=>+c.dataset.score>=9.0).length;
  let chips=[];
  if(slug==='dilraba'){{
    const cl=nodes.filter(c=>c.dataset.era==='latest').length;
    const cn=nodes.filter(c=>c.dataset.era==='latest'||c.dataset.era==='added').length;
    const ca=nodes.filter(c=>c.dataset.era==='archive').length;
    chips=[
      ['all',`全部 (${{n}})`],['era:latest',`2025–26 最新 (${{cl}})`],['era:new',`本轮新增 (${{cn}})`],
      ['era:archive',`经典典藏 (${{ca}})`],['min:9.4',`殿堂 9.4+ (${{c94}})`],['min:9.0',`精选 9.0+ (${{c90}})`]
    ];
  }}else if(slug==='guanzhilin'){{
    const cc=nodes.filter(c=>c.dataset.era==='classic').length;
    chips=[['all',`全部 (${{n}})`],['era:classic',`经典港风 (${{cc}})`],['min:9.4',`殿堂 9.4+ (${{c94}})`],['min:9.0',`精选 9.0+ (${{c90}})`]];
  }}else{{
    const cl=nodes.filter(c=>c.dataset.era==='latest').length;
    chips=[['all',`全部 (${{n}})`]];
    if(cl>0)chips.push(['era:latest',`近期精选 (${{cl}})`]);
    chips.push(['min:9.4',`殿堂 9.4+ (${{c94}})`],['min:9.0',`精选 9.0+ (${{c90}})`]);
  }}
  filterRow.innerHTML=chips.map(([f,txt],i)=>`<button class="chip${{i===0?' active':''}}" data-filter="${{f}}">${{txt}}</button>`).join('');
  filterRow.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{{
    filterRow.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));
    b.classList.add('active');
    curFilter=b.dataset.filter;
    applyView();
  }});
}}

function makeCardNode(p,starName){{
  const a=document.createElement('a');
  a.className='card';
  a.href=p.src;
  a.dataset.rank=p.rank;
  a.dataset.score=p.score;
  a.dataset.era=p.era||'curated';
  a.dataset.eraLabel=p.era_label||'高定大片';
  a.dataset.order=p.added_order||p.rank;
  a.dataset.meta=`${{p.era_label||'高定大片'}} · 脸高 ${{(p.face_h*100).toFixed(1)}}% · 眼线 ${{(p.eye_y*100).toFixed(1)}}% · 人物高 ${{(p.person_h*100).toFixed(1)}}%`;
  const tag=(p.era==='latest')?'<span class="tag-new">NEW</span>':'';
  a.innerHTML=`<span class="badge">#${{p.rank}} <span class="score">${{p.score}}</span></span>${{tag}}<img src="${{p.thumb_480}}" srcset="${{p.thumb_480}} 480w, ${{p.thumb_720}} 720w" sizes="(max-width:640px) 48vw, 260px" width="480" height="720" loading="lazy" decoding="async" alt="${{starName}} #${{p.rank}}">`;
  return a;
}}

async function switchChannel(slug,pushHash=true){{
  if(!chMap[slug])slug='dilraba';
  const ch=chMap[slug];
  activeSlug=slug;
  document.querySelectorAll('.ch-pill').forEach(b=>b.classList.toggle('active',b.dataset.slug===slug));
  document.getElementById('hero-kicker').textContent=`${{ch.en_name}} · Curated Studio Edition`;
  document.getElementById('hero-title').textContent=`${{ch.name}} · 统一比例精选画廊`;
  document.getElementById('hero-sub').textContent=`${{ch.subtitle}}。经 ArcFace 身份锁定、双闸门去重、统一几何比例抠图与棚拍亮度校准（1024×1536）。`;
  document.getElementById('stat-count').textContent=ch.count;
  document.title=`${{ch.name}} · 星光高定精选棚拍画廊`;
  if(pushHash&&location.hash!==`#${{slug}}`)history.replaceState(null,'',`#${{slug}}`);

  curFilter='all';
  if(!cache[slug]){{
    gal.innerHTML=`<div class="loading-tip">正在加载 ${{ch.name}} 频道（${{ch.count}} 张）...</div>`;
    const res=await fetch(ch.data_url);
    const data=await res.json();
    const nodes=data.map(p=>makeCardNode(p,ch.name));
    bindCards(nodes);
    cache[slug]={{nodes,photos:data}};
  }}
  all=cache[slug].nodes;
  renderFilters(slug,all);
  applyView();
  window.scrollTo({{top:0,behavior:'instant'}});
}}

document.querySelectorAll('.ch-pill').forEach(b=>b.onclick=()=>switchChannel(b.dataset.slug,true));
window.addEventListener('hashchange',()=>{{
  const h=location.hash.replace('#','');
  if(h&&chMap[h]&&h!==activeSlug)switchChannel(h,false);
}});

document.getElementById('lb-prev').onclick=()=>show(cur-1);
document.getElementById('lb-next').onclick=()=>show(cur+1);
document.getElementById('lb-close').onclick=()=>lb.classList.remove('open');
lb.onclick=e=>{{if(e.target===lb)lb.classList.remove('open');}};
lb.ontouchstart=e=>{{tx=e.touches[0].clientX;}};
lb.ontouchend=e=>{{const dx=e.changedTouches[0].clientX-tx;if(Math.abs(dx)>45)show(dx>0?cur-1:cur+1);}};
document.onkeydown=e=>{{if(!lb.classList.contains('open'))return;if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1);if(e.key==='Escape')lb.classList.remove('open');}};

document.querySelectorAll('.sort-btn').forEach(b=>b.onclick=()=>{{
  document.querySelectorAll('.sort-btn').forEach(x=>x.classList.remove('active'));
  b.classList.add('active');
  curSort=b.dataset.sort;
  applyView();
}});
filterRow.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{{
  filterRow.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));
  b.classList.add('active');
  curFilter=b.dataset.filter;
  applyView();
}});

// Deep-link initial hash support (e.g. #nini, #yangmi, #guanzhilin)
const initHash=location.hash.replace('#','');
if(initHash&&chMap[initHash]&&initHash!=='dilraba')switchChannel(initHash,false);
</script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"Built Multi-Channel index.html ({len(channels)} channels, {total_all} total portraits!)")


if __name__ == "__main__":
    build()
