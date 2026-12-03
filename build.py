#!/usr/bin/env python3
"""Build the art-style-atlas skill data from the site's captured catalog.

Run from the repository root:
    python3 skill/build.py

Outputs (shipped with the skill):
    skill/art-style-atlas/data/styles.json
    skill/art-style-atlas/data/prompts.json
    skill/art-style-atlas/data/categories.json
    skill/art-style-atlas/data/aliases.json
"""

from __future__ import annotations

import gzip
import json
import re
from pathlib import Path

from data_tools import ALIASES, CATEGORY_ZH, pick_samples

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "app" / "data"
OUT = Path(__file__).resolve().parent / "art-style-atlas" / "data"
ZH_PATH = Path(__file__).resolve().parent / "i18n" / "zh.json"
PRESETS_PATH = Path(__file__).resolve().parent / "presets.json"


def clip(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    head = text[:limit]
    cut = max(head.rfind(". "), head.rfind("! "), head.rfind("? "))
    return (head[: cut + 1] if cut > limit // 2 else head.rsplit(" ", 1)[0]) + "…"


def typographic(text: str) -> str:
    """Add the missing space between Latin/digits and CJK, collapse whitespace."""
    text = re.sub(r"(?<=[A-Za-z0-9])(?=[\u4e00-\u9fff])", " ", text)
    text = re.sub(r"(?<=[\u4e00-\u9fff])(?=[A-Za-z0-9])", " ", text)
    return " ".join(text.split())


def normalize_zh(rows: list[dict], zh: dict[str, dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for row in rows:
        item = zh.get(row["slug"])
        if not item:
            continue
        out[row["slug"]] = {
            "name_zh": typographic(item.get("name_zh", "")),
            "intro_zh": typographic(item.get("intro_zh", "")),
            "signature_zh": [typographic(x) for x in item.get("signature_zh", [])],
            "technique_zh": [typographic(x) for x in item.get("technique_zh", [])],
            "samples_zh": [typographic(x) for x in item.get("samples_zh", [])],
        }

    # Distinct styles can share a literal translation (Art Brut / Outsider Art,
    # Art Deco / Decorative Art). Append the English name to make them distinct.
    groups: dict[str, list[str]] = {}
    for slug, item in out.items():
        groups.setdefault(item["name_zh"], []).append(slug)
    names = {row["slug"]: row["name"] for row in rows}
    for name, slugs in groups.items():
        if len(slugs) > 1:
            for slug in slugs:
                out[slug]["name_zh"] = f"{name}（{names[slug]}）"
    return out


def main() -> None:
    index = json.loads((DATA / "style-index.json").read_text())
    category_of = json.loads((DATA / "style-cat.json").read_text())
    categories = json.loads((DATA / "categories.json").read_text())
    names = {c["slug"]: c["name"] for c in categories}
    members: dict[str, list[str]] = {}
    for category in categories:
        for slug in category["styles"]:
            members.setdefault(slug, []).append(category["slug"])

    rows = sorted(index, key=lambda e: e["name"].lower())

    japanese_keywords = [
        "anime", "manga", "chibi", "mecha", "shoujo", "shonen", "seinen",
        "slice of life", "cel animation", "magical girl", "otaku", "isekai",
        "kawaii", "superflat", "ukiyo", "japanese", "japan", "edo period",
        "raku", "sofubi", "japandi", "vaporwave anime", "shin-hanga",
        "wabi sabi", "zen circle", "kyoto zen", "gutai", "japonisme", "nara art",
    ]
    japanese = {
        entry["slug"]
        for entry in rows
        if any(keyword in entry["name"].lower() for keyword in japanese_keywords)
    }
    names["japanese"] = "Japanese"
    for slug in japanese:
        members[slug].append("japanese")
    categories = [
        {"slug": "japanese", "name": "Japanese", "styles": sorted(japanese)}
    ] + categories

    zh = normalize_zh(rows, json.loads(ZH_PATH.read_text())) if ZH_PATH.exists() else {}

    OUT.mkdir(parents=True, exist_ok=True)
    stats = {"styles": 0, "prompts": 0, "zh": 0}

    with gzip.GzipFile(OUT / "styles.json", "wb", mtime=0) as styles_out, gzip.GzipFile(
        OUT / "prompts.json", "wb", mtime=0
    ) as prompts_out:
        for entry in rows:
            slug = entry["slug"]
            copy = json.loads((DATA / "copy" / f"{slug}.json").read_text())
            prompts = json.loads((DATA / "prompts" / f"{slug}.json").read_text())
            local = zh.get(slug, {})
            samples_en = pick_samples(prompts.get("groups") or [], 4, 11)
            samples_zh = local.get("samples_zh") or []
            samples = [
                {"en": text, "zh": samples_zh[i] if i < len(samples_zh) else ""}
                for i, text in enumerate(samples_en)
            ]

            profile = {
                "slug": slug,
                "name": entry["name"],
                "name_zh": local.get("name_zh", ""),
                "category": category_of[slug],
                "category_name": names.get(category_of[slug], category_of[slug]),
                "category_zh": CATEGORY_ZH.get(category_of[slug], ""),
                "categories": members[slug],
                "category_names": [names.get(c, c) for c in members[slug]],
                "count": entry["count"],
                "intro": clip((copy.get("intro") or [""])[0], 280),
                "intro_zh": local.get("intro_zh", ""),
                "what_is": clip(" ".join(copy.get("whatIs") or []), 520),
                "signature": [
                    {"name": d["title"], "note": clip(d["text"], 220)}
                    for d in copy.get("defines") or []
                ],
                "signature_zh": local.get("signature_zh") or [],
                "technique": [
                    {"name": h["title"], "note": clip(h["text"], 220)}
                    for h in copy.get("howTo") or []
                ],
                "technique_zh": local.get("technique_zh") or [],
                "samples": samples,
            }
            styles_out.write((json.dumps(profile, ensure_ascii=False) + "\n").encode())
            stats["styles"] += 1
            stats["zh"] += bool(local.get("name_zh"))

            for group in prompts.get("groups") or []:
                for n, prompt in enumerate(group.get("prompts") or [], 1):
                    row = {
                        "style": slug,
                        "group": group.get("group", ""),
                        "n": n,
                        "prompt": prompt,
                    }
                    prompts_out.write((json.dumps(row, ensure_ascii=False) + "\n").encode())
                    stats["prompts"] += 1

    compact_categories = [
        {
            "slug": c["slug"],
            "name": c["name"],
            "zh": CATEGORY_ZH.get(c["slug"], c["name"]),
            "count": len(c["styles"]),
        }
        for c in categories
    ]
    (OUT / "categories.json").write_text(
        json.dumps(compact_categories, ensure_ascii=False, indent=1) + "\n"
    )
    (OUT / "aliases.json").write_text(
        json.dumps(ALIASES, ensure_ascii=False, indent=1) + "\n"
    )

    presets = json.loads(PRESETS_PATH.read_text())
    known = {row["slug"] for row in rows}
    for preset in presets:
        if preset["base"] not in known:
            raise SystemExit(f"preset {preset['slug']} points at unknown base {preset['base']}")
    (OUT / "presets.json").write_text(
        json.dumps(presets, ensure_ascii=False, indent=1) + "\n"
    )
    stats["presets"] = len(presets)

    print(json.dumps(stats))
    for path in sorted(OUT.iterdir()):
        print(f"{path.name}\t{path.stat().st_size / 1_000_000:.2f} MB")


if __name__ == "__main__":
    main()
