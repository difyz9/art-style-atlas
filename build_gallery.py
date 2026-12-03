#!/usr/bin/env python3
"""Build the offline style-browser page shipped with the skill.

Run from the repository root:
    python3 skill/build_gallery.py

Outputs:
    skill/art-style-atlas/gallery/index.html
    skill/art-style-atlas/assets/thumbs.jpg

The page is fully static: no network, no build step, no external fonts.
"""

from __future__ import annotations

import base64
import gzip
import json
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "app" / "data"
PUBLIC = ROOT / "app" / "public"
SKILL = Path(__file__).resolve().parent / "art-style-atlas"
OUT = SKILL / "gallery"



def load_styles() -> list[dict]:
    with gzip.open(SKILL / "data" / "styles.json", "rt") as handle:
        return [json.loads(line) for line in handle]


def build_data() -> dict:
    styles = load_styles()
    index = json.loads((DATA / "style-index.json").read_text())
    images = {entry["slug"]: entry["imgs"][0] for entry in index}
    categories = json.loads((SKILL / "data" / "categories.json").read_text())
    aliases = json.loads((SKILL / "data" / "aliases.json").read_text())
    presets = json.loads((SKILL / "data" / "presets.json").read_text())

    OUT.mkdir(parents=True, exist_ok=True)
    old = OUT / "thumbs"
    if old.exists():
        shutil.rmtree(old)

    tile, cols, rows = 80, 34, 33
    ordered = sorted(styles, key=lambda r: r["name"].lower())
    if len(ordered) > cols * rows:
        raise SystemExit("sprite grid too small")
    sheet = Image.new("RGB", (cols * tile, rows * tile), (243, 244, 246))

    rows_data = []
    positions: dict[str, tuple[int, int]] = {}
    for i, row in enumerate(ordered):
        slug = row["slug"]
        source = PUBLIC / images[slug].lstrip("/")
        image = Image.open(source).convert("RGB").resize((tile, tile), Image.LANCZOS)
        x, y = i % cols, i // cols
        sheet.paste(image, (x * tile, y * tile))
        positions[slug] = (x, y)
        rows_data.append(
            {
                "slug": slug,
                "name": row["name"],
                "name_zh": row.get("name_zh", ""),
                "category": row["category"],
                "category_zh": row.get("category_zh", ""),
                "categories": row["categories"],
                "count": row["count"],
                "intro": row["intro"],
                "intro_zh": row.get("intro_zh", ""),
                "signature": [x["name"] for x in row["signature"]],
                "signature_zh": row.get("signature_zh", []),
                "technique": [x["name"] for x in row["technique"]],
                "technique_zh": row.get("technique_zh", []),
                "samples": row.get("samples", []),
                "thumb_x": x,
                "thumb_y": y,
            }
        )

    sheet.save(OUT / "thumbs.jpg", "JPEG", quality=55, optimize=True, progressive=True)
    for preset in presets:
        preset["thumb_x"], preset["thumb_y"] = positions.get(preset["base"], (0, 0))

    return {
        "total": len(rows_data),
        "aliases": aliases,
        "categories": categories,
        "presets": presets,
        "sprite_cols": cols,
        "sprite_rows": rows,
        "styles": rows_data,
    }


HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>艺术风格图鉴 · __TOTAL__ 种风格</title>
<style>
:root{color-scheme:light;--thumb-cols:__COLS__;--thumb-rows:__ROWS__;--bg:#fbfbfa;--panel:#fff;--fg:#171717;--muted:#6b7280;--line:#e5e7eb;--soft:#f3f4f6;--accent:#4f46e5;--accent-soft:#eef2ff}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0e0e10;--panel:#17171a;--fg:#f4f4f5;--muted:#a1a1aa;--line:#2a2a2f;--soft:#1f1f24;--accent:#8b8cf9;--accent-soft:#24243a}}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
button,input,select{font:inherit;color:inherit}
header{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.bar{max-width:1280px;margin:0 auto;padding:14px 20px 12px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.brand{font-size:16px;font-weight:650;letter-spacing:.02em;white-space:nowrap}
.brand span{color:var(--muted);font-weight:400;margin-left:8px;font-size:12px}
.search{flex:1 1 260px;min-width:200px;position:relative}
.search input{width:100%;padding:9px 12px 9px 34px;border:1px solid var(--line);border-radius:10px;background:var(--panel);outline:none}
.search input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.search svg{position:absolute;left:11px;top:50%;transform:translateY(-50%);width:15px;height:15px;color:var(--muted)}
select{padding:9px 10px;border:1px solid var(--line);border-radius:10px;background:var(--panel);max-width:180px}
.chips{max-width:1280px;margin:0 auto;padding:0 20px 10px;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{border:1px solid var(--line);background:var(--panel);border-radius:999px;padding:5px 10px;white-space:nowrap;cursor:pointer}
.chip[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:#fff}
main{max-width:1280px;margin:0 auto;padding:18px 20px 80px}
.presets{max-width:1280px;margin:0 auto;padding:6px 20px 0}
.preset-head{display:flex;align-items:baseline;gap:10px;margin:2px 0 10px}
.preset-head h2{font-size:14px;margin:0}
.preset-head span{color:var(--muted);font-size:11.5px}
.preset-row{display:flex;gap:10px;overflow-x:auto;padding:0 0 8px;scrollbar-width:none}
.preset-row::-webkit-scrollbar{display:none}
.preset{flex:0 0 190px;display:flex;gap:9px;align-items:center;text-align:left;border:1px solid var(--line);border-radius:10px;background:var(--panel);padding:8px;cursor:pointer}
.preset:hover{border-color:color-mix(in srgb,var(--accent) 40%,var(--line))}
.preset .pthumb{width:52px;height:52px;border-radius:8px;flex:0 0 auto}
.preset b{display:block;font-size:12.5px;line-height:1.3}
.preset .sub{display:block;color:var(--muted);font-size:10.5px;margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:118px}
.preset .tags{margin-top:4px}
.meta{color:var(--muted);font-size:12px;margin:0 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(164px,1fr));gap:14px}
.thumb{position:relative;overflow:hidden;background:var(--soft)}
.thumb::before{content:"";position:absolute;width:calc(100% * var(--thumb-cols));height:calc(100% * var(--thumb-rows));background-image:url("__SPRITE__");background-size:100% 100%;left:calc(-100% * var(--x,0));top:calc(-100% * var(--y,0))}
.card{text-align:left;padding:0;border:1px solid var(--line);border-radius:12px;background:var(--panel);overflow:hidden;cursor:pointer;transition:transform .14s ease,box-shadow .14s ease,border-color .14s ease}
.card:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(0,0,0,.08);border-color:color-mix(in srgb,var(--accent) 40%,var(--line))}
.card .thumb{width:100%;aspect-ratio:1/1}
.card .body{padding:9px 10px 10px}
.card h3{margin:0;font-size:13px;line-height:1.35;font-weight:600;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.7em}
.card .en{color:var(--muted);font-size:10.5px;line-height:1.3;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .cat{margin-top:4px;color:var(--muted);font-size:11px;display:flex;justify-content:space-between;gap:6px}
.tags{display:flex;gap:4px;margin-top:7px;flex-wrap:wrap}
.tag{font-size:10px;color:var(--muted);background:var(--soft);border-radius:999px;padding:2px 6px;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.empty{padding:64px 0;text-align:center;color:var(--muted)}
.drawer{position:fixed;inset:0;z-index:30;display:none}
.drawer.show{display:block}
.backdrop{position:absolute;inset:0;background:rgba(0,0,0,.42)}
.sheet{position:absolute;top:0;right:0;height:100%;width:min(580px,100%);background:var(--bg);border-left:1px solid var(--line);overflow-y:auto;box-shadow:-18px 0 50px rgba(0,0,0,.18)}
.sheet .inner{padding:18px 20px 40px}
.head{display:flex;gap:14px;align-items:flex-start;margin-bottom:14px}
.head .hero{width:112px;height:112px;border-radius:10px;flex:0 0 auto}
.sheet h2{margin:0;font-size:21px;line-height:1.3}
.sheet .sub{margin:6px 0 0;color:var(--muted);font-size:12px}
.close{position:sticky;top:12px;margin-left:auto;margin-right:12px;display:block;width:32px;height:32px;border-radius:999px;border:1px solid var(--line);background:color-mix(in srgb,var(--panel) 90%,transparent);cursor:pointer;font-size:16px;line-height:1;z-index:2}
.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:14px 0 4px}
.btn{border:1px solid var(--line);background:var(--panel);border-radius:8px;padding:7px 11px;font-size:12px;cursor:pointer}
.btn.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.btn:active{transform:translateY(1px)}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;margin-left:auto}
.seg button{border:0;background:var(--panel);padding:6px 9px;font-size:12px;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--accent);color:#fff}
p.intro{margin:12px 0 16px;color:var(--fg)}
h4{margin:18px 0 8px;font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
ul.plain{margin:0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:6px}
ul.plain li{background:var(--soft);border-radius:8px;padding:5px 8px;font-size:12px}
ol.steps{margin:0;padding-left:18px;color:var(--fg)}
ol.steps li{margin:4px 0}
.sample{display:flex;gap:8px;align-items:flex-start;justify-content:space-between;border:1px solid var(--line);background:var(--panel);border-radius:10px;padding:8px 10px;margin:6px 0}
.sample p{margin:0;font-size:12.5px;line-height:1.5}
.copy{flex:0 0 auto;border:1px solid var(--line);background:var(--soft);border-radius:7px;padding:4px 8px;font-size:11px;cursor:pointer}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 12px;border-radius:8px;font-size:12px;opacity:0;pointer-events:none;transition:opacity .2s;z-index:60}
.toast.show{opacity:1}
footer{max-width:1280px;margin:0 auto;padding:0 20px 40px;color:var(--muted);font-size:11.5px}
@media (max-width:520px){.grid{grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}.bar{padding:12px 14px 10px}.chips{padding:0 14px 10px}main{padding:14px 14px 60px}.head .hero{width:88px;height:88px}}
</style>
</head>
<body>
<header>
  <div class="bar">
    <div class="brand">艺术风格图鉴<span>__TOTAL__ 种 · 本地</span></div>
    <label class="search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
      <input id="q" type="search" placeholder="搜索中文/英文风格、类目、视觉特征" autocomplete="off" aria-label="搜索">
    </label>
    <select id="cat" aria-label="按类目筛选"><option value="">全部类目</option></select>
    <select id="sort" aria-label="排序">
      <option value="name">按英文名</option>
      <option value="cat">按类目</option>
    </select>
  </div>
  <div class="chips" id="chips"></div>
</header>
<main>
  <section class="presets">
    <div class="preset-head"><h2>灵感预设</h2><span>导演/氛围不在目录里时，用视觉特征拆解</span></div>
    <div class="preset-row" id="preset-row"></div>
  </section>
  <p class="meta" id="meta"></p>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden>没有匹配的风格，换个关键词试试。</div>
</main>
<footer><span id="f-total"></span> 种风格 · <span id="f-cats"></span> 个类目 · 本地离线索引 · 页面无网络请求 · 点击卡片查看视觉签名与创意种子</footer>
<div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-labelledby="d-title">
  <div class="backdrop" data-close></div>
  <div class="sheet" id="sheet"></div>
</div>
<div class="toast" id="toast"></div>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const DB = JSON.parse(document.getElementById("data").textContent);
const ALIAS = DB.aliases || {};
const $ = (s) => document.querySelector(s);
const grid = $("#grid"), empty = $("#empty"), meta = $("#meta"), drawer = $("#drawer"), sheet = $("#sheet"), toastEl = $("#toast");
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const PRESETS = DB.presets || [];
const state = { q: "", cat: "", sort: "name", lang: "zh", open: null, openType: "style" };

function groups(q) {
  q = q.trim().toLowerCase();
  if (!q) return [];
  return q.split(/[\s,，、]+/).filter(Boolean).map((part) => {
    const alts = [part];
    let best = null;
    for (const [zh, en] of Object.entries(ALIAS)) {
      if (part.includes(zh) && (!best || zh.length > best[0])) best = [zh.length, en];
    }
    if (best) alts.push(best[1]);
    return alts;
  });
}
function hay(s) {
  return [s.name, s.name_zh, s.category, s.category_zh, s.intro, s.intro_zh,
    ...s.signature, ...s.signature_zh, ...s.technique, ...s.technique_zh]
    .join(" ").toLowerCase();
}
function matches(s, qs) {
  if (!qs.length) return true;
  const text = hay(s);
  return qs.every((alts) => alts.some((t) => text.includes(t)));
}
function score(s, qs) {
  if (!qs.length) return 0;
  const names = (s.name + " " + s.name_zh).toLowerCase();
  const sig = (s.signature.join(" ") + " " + s.signature_zh.join(" ")).toLowerCase();
  let n = 0;
  for (const alts of qs) {
    if (alts.some((t) => names.includes(t))) n += 20;
    if (alts.some((t) => sig.includes(t))) n += 4;
    if (alts.some((t) => (s.category + " " + s.category_zh).toLowerCase().includes(t))) n += 3;
  }
  if (qs.length && qs[0].some((t) => (s.name_zh || "").toLowerCase().startsWith(t) || s.name.toLowerCase().startsWith(t))) n += 30;
  return n;
}
function filtered() {
  const qs = groups(state.q);
  let rows = DB.styles.filter((s) => (!state.cat || s.categories.includes(state.cat)) && matches(s, qs));
  if (qs.length) rows.sort((a, b) => score(b, qs) - score(a, qs) || a.name.localeCompare(b.name));
  else if (state.sort === "cat") rows.sort((a, b) => a.category_zh.localeCompare(b.category_zh, "zh") || a.name.localeCompare(b.name));
  else rows.sort((a, b) => a.name.localeCompare(b.name));
  return rows;
}
function card(s) {
  const zh = s.name_zh || s.name;
  const en = s.name_zh ? `<div class="en">${esc(s.name)}</div>` : "";
  const tags = (s.signature_zh.length ? s.signature_zh : s.signature).slice(0, 2).map((t) => `<span class="tag">${esc(t)}</span>`).join("");
  return `<button class="card" data-slug="${esc(s.slug)}" aria-label="${esc(zh)}">
    <div class="thumb" style="--x:${s.thumb_x};--y:${s.thumb_y}" role="img" aria-label="${esc(zh)}"></div>
    <div class="body"><h3>${esc(zh)}</h3>${en}
    <div class="cat"><span>${esc(s.category_zh)}</span><span>${s.count} 条</span></div>
    <div class="tags">${tags}</div></div></button>`;
}
function render() {
  const rows = filtered();
  grid.innerHTML = rows.map(card).join("");
  empty.hidden = rows.length > 0;
  meta.textContent = rows.length === DB.total ? `${DB.total} 种风格，${DB.categories.length} 个类目（风格可跨类目）` : `匹配 ${rows.length} / ${DB.total} 种风格`;
}
function promptFor(s, sample, lang) {
  if (lang === "zh") {
    const base = s.prompt_label || ((s.name_zh || s.name).replace(/风格$/, "") + "风格");
    const sig = (s.signature_zh.length ? s.signature_zh : s.signature).slice(0, 2).join("、");
    return `${sample.zh || sample.en}，${base}，${sig}，构图完整，高细节`;
  }
  const sig = s.signature.slice(0, 2).join(", ");
  return `${sample.en}, ${s.name}, ${sig}, highly detailed composition`;
}
function anchorFor(s, lang) {
  if (lang === "zh") {
    const sig = (s.signature_zh.length ? s.signature_zh : s.signature).join("、");
    return `${s.name_zh || s.name}：${sig}`;
  }
  return `${s.name}: ${s.signature.join(", ")}`;
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); }
  catch {
    const ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch {}
    ta.remove();
  }
  toastEl.textContent = "已复制";
  toastEl.classList.add("show");
  setTimeout(() => toastEl.classList.remove("show"), 1200);
}
function currentItem() {
  if (state.openType === "preset") {
    const p = PRESETS.find((x) => x.slug === state.open);
    if (!p) return null;
    const base = DB.styles.find((x) => x.slug === p.base) || {};
    return {
      ...p,
      name: p.name_en,
      name_zh: p.name,
      category_zh: "灵感预设",
      count: p.samples.length,
      intro: p.note_en,
      intro_zh: p.note,
      technique: [],
      technique_zh: [],
      thumb: p.base,
      base_name: base.name,
      base_name_zh: base.name_zh,
    };
  }
  return DB.styles.find((x) => x.slug === state.open);
}
function detail(slug) {
  const s = DB.styles.find((x) => x.slug === slug);
  if (!s) return;
  state.open = slug;
  state.openType = "style";
  renderDetail();
  drawer.classList.add("show");
  try { history.replaceState(null, "", "#" + s.slug); } catch {}
  sheet.scrollTop = 0;
}
function presetDetail(slug) {
  const p = PRESETS.find((x) => x.slug === slug);
  if (!p) return;
  state.open = slug;
  state.openType = "preset";
  renderDetail();
  drawer.classList.add("show");
  try { history.replaceState(null, "", "#preset/" + slug); } catch {}
  sheet.scrollTop = 0;
}
function renderDetail() {
  const s = currentItem();
  if (!s) return;
  const lang = state.lang;
  const name = lang === "zh" ? (s.name_zh || s.name) : s.name;
  const intro = lang === "zh" ? (s.intro_zh || s.intro) : s.intro;
  const sig = lang === "zh" ? (s.signature_zh.length ? s.signature_zh : s.signature) : s.signature;
  const tech = lang === "zh" ? (s.technique_zh.length ? s.technique_zh : s.technique) : s.technique;
  const sub = [s.name, s.category_zh, s.base_name_zh ? `基础风格 ${s.base_name_zh}` : "", `${s.count} 条创意种子`].filter(Boolean).join(" · ");
  const samples = s.samples.map((x, i) => {
    const text = lang === "zh" ? (x.zh || x.en) : x.en;
    return `<div class="sample"><p>${esc(text)}</p><button class="copy" data-copy-sample="${i}">复制提示词</button></div>`;
  }).join("");
  sheet.innerHTML = `<button class="close" data-close aria-label="关闭">×</button>
    <div class="inner">
      <div class="head">
        <div class="hero thumb" style="--x:${s.thumb_x};--y:${s.thumb_y}" role="img" aria-label="${esc(name)}"></div>
        <div><h2 id="d-title">${esc(name)}</h2><div class="sub">${esc(sub)}</div></div>
      </div>
      <div class="actions">
        <button class="btn primary" data-copy-first>复制提示词</button>
        <button class="btn" data-copy-anchor>复制风格锚点</button>
        <div class="seg" role="group" aria-label="语言">
          <button data-lang="zh" aria-pressed="${lang === "zh"}">中文</button>
          <button data-lang="en" aria-pressed="${lang === "en"}">EN</button>
        </div>
      </div>
      <p class="intro" lang="${lang === "zh" ? "zh-CN" : "en"}">${esc(intro)}</p>
      <h4>视觉签名</h4><ul class="plain">${sig.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>
      ${tech.length ? `<h4>做法</h4><ol class="steps">${tech.map((t) => `<li>${esc(t)}</li>`).join("")}</ol>` : ""}
      <h4>创意种子 · 点击复制完整提示词</h4><div>${samples}</div>
    </div>`;
}
function close() {
  drawer.classList.remove("show");
  state.open = null;
  state.openType = "style";
  try { history.replaceState(null, "", location.pathname + location.search); } catch {}
}
document.addEventListener("click", (e) => {
  const presetEl = e.target.closest(".preset");
  if (presetEl) { presetDetail(presetEl.dataset.preset); return; }
  const cardEl = e.target.closest(".card");
  if (cardEl) { detail(cardEl.dataset.slug); return; }
  if (e.target.closest("[data-close]")) { close(); return; }
});
sheet.addEventListener("click", (e) => {
  const s = currentItem();
  if (!s) return;
  const langBtn = e.target.closest("[data-lang]");
  if (langBtn) { state.lang = langBtn.dataset.lang; renderDetail(); return; }
  if (e.target.closest("[data-copy-first]")) { copyText(promptFor(s, s.samples[0], state.lang)); return; }
  if (e.target.closest("[data-copy-anchor]")) { copyText(anchorFor(s, state.lang)); return; }
  const sampleBtn = e.target.closest("[data-copy-sample]");
  if (sampleBtn) {
    const idx = Number(sampleBtn.dataset.copySample);
    copyText(promptFor(s, s.samples[idx], state.lang));
  }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && drawer.classList.contains("show")) close(); });
$("#q").addEventListener("input", (e) => { state.q = e.target.value; render(); });
$("#cat").addEventListener("change", (e) => {
  state.cat = e.target.value;
  chips.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", String(c.dataset.cat === state.cat)));
  render();
});
$("#sort").addEventListener("change", (e) => { state.sort = e.target.value; render(); });
const chips = $("#chips");
chips.innerHTML = `<button class="chip" aria-pressed="true" data-cat="">全部</button>` +
  DB.categories.map((c) => `<button class="chip" aria-pressed="false" data-cat="${esc(c.slug)}">${esc(c.zh || c.name)} <span style="opacity:.6">${c.count}</span></button>`).join("");
chips.addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  state.cat = chip.dataset.cat;
  $("#cat").value = state.cat;
  chips.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
  render();
});
const catSel = $("#cat");
catSel.innerHTML = `<option value="">全部类目</option>` + DB.categories.map((c) => `<option value="${esc(c.slug)}">${esc(c.zh || c.name)}</option>`).join("");
const presetRow = $("#preset-row");
presetRow.innerHTML = PRESETS.map((p) => {
  const tags = p.signature_zh.slice(0, 2).map((t) => `<span class="tag">${esc(t)}</span>`).join("");
  return `<button class="preset" data-preset="${esc(p.slug)}">
    <div class="pthumb thumb" style="--x:${p.thumb_x};--y:${p.thumb_y}" role="img" aria-label="${esc(p.name)}"></div>
    <div><b>${esc(p.name)}</b><span class="sub">${p.aliases.length ? p.aliases.slice(0, 3).map(esc).join(" · ") : esc(p.name_en)}</span>
    <div class="tags">${tags}</div></div></button>`;
}).join("");
$("#f-total").textContent = DB.total;
$("#f-cats").textContent = DB.categories.length;
render();
if (location.hash.startsWith("#preset/")) presetDetail(decodeURIComponent(location.hash.slice(8)));
else if (location.hash.length > 1) detail(decodeURIComponent(location.hash.slice(1)));
</script>
</body>
</html>
"""


def main() -> None:
    data = build_data()
    html = HTML.replace("__TOTAL__", str(data["total"])).replace(
        "__COLS__", str(data["sprite_cols"])
    ).replace("__ROWS__", str(data["sprite_rows"])).replace(
        "__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    )
    sprite = OUT / "thumbs.jpg"
    encoded = base64.b64encode(sprite.read_bytes()).decode("ascii")
    html = html.replace("__SPRITE__", "data:image/jpeg;base64," + encoded)
    target = OUT / "index.html"
    target.write_text(html, encoding="utf-8")
    sprite_bytes = sprite.stat().st_size
    sprite.unlink()
    print(
        json.dumps(
            {
                "styles": data["total"],
                "sprite_bytes": sprite_bytes,
                "html_bytes": target.stat().st_size,
            }
        )
    )


if __name__ == "__main__":
    main()
