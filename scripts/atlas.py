#!/usr/bin/env python3
"""Local index for the art-style-atlas skill.

Pure standard library. Every command prints JSON on stdout.

Usage:
    python3 scripts/atlas.py search "cyberpunk city" --limit 8
    python3 scripts/atlas.py show anime-art-style
    python3 scripts/atlas.py ideas watercolor-portrait-art-style --n 12
    python3 scripts/atlas.py categories
    python3 scripts/atlas.py compare anime-art-style manga-art-style
    python3 scripts/atlas.py random --category anime-manga
    python3 scripts/atlas.py stats
"""

from __future__ import annotations

import argparse
import gzip
import json
import random
import re
import sys
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
def aliases() -> dict[str, str]:
    return json.loads((DATA / "aliases.json").read_text())


def query_groups(query: str) -> list[list[str]]:
    """Each query word becomes a list of alternatives (original + English alias)."""
    parts = [p for p in re.split(r"[\s,，、]+", query.lower()) if p]
    out = []
    for part in parts:
        alts = [part]
        best = None
        for zh, en in aliases().items():
            if zh in part and (best is None or len(zh) > best[0]):
                best = (len(zh), en)
        if best:
            alts.extend(x for x in re.split(r"[\s,]+", best[1]) if x)
        out.append(list(dict.fromkeys(alts)))
    return out


def haystack(row: dict) -> str:
    parts = [
        row["name"],
        row.get("name_zh", ""),
        row["slug"],
        " ".join(row["category_names"]),
        row.get("category_zh", ""),
        row.get("intro", ""),
        row.get("intro_zh", ""),
        " ".join(f'{d["name"]} {d["note"]}' for d in row["signature"]),
        " ".join(row.get("signature_zh", [])),
        " ".join(f'{h["name"]} {h["note"]}' for h in row["technique"]),
        " ".join(row.get("technique_zh", [])),
    ]
    return " ".join(parts).lower()


def open_lines(name: str):
    path = DATA / name
    magic = path.open("rb").read(2)
    return (
        gzip.open(path, "rt", encoding="utf-8")
        if magic == b"\x1f\x8b"
        else path.open("rt", encoding="utf-8")
    )


@lru_cache(maxsize=1)
def styles() -> list[dict]:
    with open_lines("styles.json") as handle:
        return [json.loads(line) for line in handle]


@lru_cache(maxsize=1)
def by_slug() -> dict[str, dict]:
    return {row["slug"]: row for row in styles()}


@lru_cache(maxsize=1)
def presets() -> list[dict]:
    return json.loads((DATA / "presets.json").read_text())


def list_presets() -> dict:
    return {
        "count": len(presets()),
        "items": [
            {
                "slug": p["slug"],
                "name": p["name"],
                "name_en": p["name_en"],
                "aliases": p.get("aliases", []),
                "base": p["base"],
            }
            for p in presets()
        ],
    }


def show_preset(slug: str) -> dict:
    preset = next((p for p in presets() if p["slug"] == slug), None)
    if not preset:
        return {"error": "not_found", "slug": slug}
    base = by_slug().get(preset["base"], {})
    return {
        **preset,
        "base_name": base.get("name", ""),
        "base_name_zh": base.get("name_zh", ""),
    }


def load_prompts(slug: str) -> list[dict]:
    out = []
    with open_lines("prompts.json") as handle:
        for line in handle:
            row = json.loads(line)
            if row["style"] == slug:
                out.append(row)
    return out


def search(query: str, category: str | None, limit: int) -> dict:
    groups = query_groups(query)
    if not groups:
        return {"error": "empty_query"}

    hits = []
    for row in styles():
        if category and category not in row["categories"]:
            continue
        text = haystack(row)
        if not all(any(alt in text for alt in alts) for alts in groups):
            continue

        name = (row["name"] + " " + row.get("name_zh", "")).lower()
        sig = (
            " ".join(f'{d["name"]} {d["note"]}' for d in row["signature"])
            + " "
            + " ".join(row.get("signature_zh", []))
        ).lower()
        category_text = (row["category_name"] + " " + row.get("category_zh", "")).lower()

        score = 0
        if row["name"].lower() == query.lower() or row.get("name_zh", "").lower() == query.lower():
            score += 100
        for alts in groups:
            if any(alt in name for alt in alts):
                score += 20
            if any(alt in sig for alt in alts):
                score += 4
            if any(alt in category_text for alt in alts):
                score += 3
        first = groups[0]
        if any(row["name"].lower().startswith(alt) or row.get("name_zh", "").startswith(alt) for alt in first):
            score += 30

        matched, matched_zh = [], []
        zhs = row.get("signature_zh") or []
        for i, item in enumerate(row["signature"]):
            blob = (item["name"] + " " + item["note"]).lower()
            zh = zhs[i] if i < len(zhs) else ""
            if any(alt in blob or (zh and alt in zh.lower()) for alts in groups for alt in alts):
                matched.append(item["name"])
                matched_zh.append(zh)

        hits.append(
            {
                "slug": row["slug"],
                "name": row["name"],
                "name_zh": row.get("name_zh", ""),
                "category": row["category"],
                "category_name": row["category_name"],
                "category_zh": row.get("category_zh", ""),
                "count": row["count"],
                "score": score,
                "matched_signature": matched[:4],
                "matched_signature_zh": matched_zh[:4],
                "intro": row["intro"],
                "intro_zh": row.get("intro_zh", ""),
            }
        )

    hits.sort(key=lambda h: (-h["score"], -h["count"], h["name"]))
    return {"query": query, "count": len(hits), "results": hits[:limit]}


def sample_prompts(rows: list[dict], n: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    by_group: dict[str, list[dict]] = {}
    for row in rows:
        by_group.setdefault(row["group"], []).append(row)
    for group in by_group.values():
        rng.shuffle(group)
    groups = sorted(by_group)
    rng.shuffle(groups)

    picked: list[dict] = []
    while len(picked) < n and any(by_group[g] for g in groups):
        for group in groups:
            if by_group[group] and len(picked) < n:
                picked.append(by_group[group].pop())
    return picked


def show(slug: str, n: int, seed: int) -> dict:
    row = by_slug().get(slug)
    if not row:
        return {"error": "not_found", "slug": slug}
    rows = load_prompts(slug)
    groups = sorted({r["group"] for r in rows})
    return {
        **row,
        "groups": groups,
        "samples": sample_prompts(rows, n, seed),
        "sample_pairs": row.get("samples", []),
    }


def ideas(slug: str, n: int, group: str | None, seed: int) -> dict:
    if slug not in by_slug():
        return {"error": "not_found", "slug": slug}
    rows = load_prompts(slug)
    if group:
        rows = [r for r in rows if group.lower() in r["group"].lower()]
    return {
        "slug": slug,
        "name": by_slug()[slug]["name"],
        "group": group,
        "count": len(rows),
        "ideas": sample_prompts(rows, n, seed),
    }


def list_styles(category: str | None, limit: int, offset: int, sort: str) -> dict:
    rows = [r for r in styles() if not category or category in r["categories"]]
    if sort == "category":
        rows.sort(key=lambda r: (r["category_name"], r["name"].lower()))
    elif sort == "count":
        rows.sort(key=lambda r: (-r["count"], r["name"].lower()))
    else:
        rows.sort(key=lambda r: r["name"].lower())
    total = len(rows)
    page = rows[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "items": [
            {
                "slug": r["slug"],
                "name": r["name"],
                "name_zh": r.get("name_zh", ""),
                "category": r["category"],
                "category_name": r["category_name"],
                "category_zh": r.get("category_zh", ""),
                "count": r["count"],
                "signature": [d["name"] for d in r["signature"][:2]],
                "signature_zh": r.get("signature_zh", [])[:2],
            }
            for r in page
        ],
    }


def compare(a: str, b: str) -> dict:
    left, right = by_slug().get(a), by_slug().get(b)
    if not left or not right:
        return {"error": "not_found", "missing": [s for s, v in ((a, left), (b, right)) if not v]}
    ls = {d["name"] for d in left["signature"]}
    rs = {d["name"] for d in right["signature"]}
    return {
        "a": {"slug": a, "name": left["name"], "name_zh": left.get("name_zh", ""), "category": left["category_name"], "category_zh": left.get("category_zh", ""), "count": left["count"]},
        "b": {"slug": b, "name": right["name"], "name_zh": right.get("name_zh", ""), "category": right["category_name"], "category_zh": right.get("category_zh", ""), "count": right["count"]},
        "shared": sorted(ls & rs),
        "only_a": sorted(ls - rs),
        "only_b": sorted(rs - ls),
    }


def random_style(category: str | None, seed: int | None) -> dict:
    pool = [r for r in styles() if not category or category in r["categories"]]
    if not pool:
        return {"error": "unknown_category", "category": category}
    row = random.Random(seed).choice(pool)
    return {
        k: row[k]
        for k in ("slug", "name", "name_zh", "category", "category_name", "category_zh", "count", "intro", "intro_zh")
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["search", "list", "show", "ideas", "categories", "compare", "random", "presets", "preset", "stats"])
    parser.add_argument("args", nargs="*")
    parser.add_argument("--category")
    parser.add_argument("--group")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--sort", choices=["name", "category", "count"], default="name")
    parser.add_argument("--n", type=int, default=10)
    parser.add_argument("--seed", type=int)
    opts = parser.parse_args()

    seed = 7 if opts.seed is None else opts.seed

    if opts.command == "search":
        result = search(" ".join(opts.args), opts.category, opts.limit)
    elif opts.command == "list":
        result = list_styles(opts.category, max(1, min(opts.limit, 200)), max(0, opts.offset), opts.sort)
    elif opts.command == "show":
        result = show(opts.args[0], opts.n, seed) if opts.args else {"error": "missing_slug"}
    elif opts.command == "ideas":
        result = ideas(opts.args[0], opts.n, opts.group, seed) if opts.args else {"error": "missing_slug"}
    elif opts.command == "categories":
        result = json.loads((DATA / "categories.json").read_text())
    elif opts.command == "presets":
        result = list_presets()
    elif opts.command == "preset":
        result = show_preset(opts.args[0]) if opts.args else {"error": "missing_slug"}
    elif opts.command == "compare":
        result = compare(*opts.args[:2]) if len(opts.args) >= 2 else {"error": "need_two_slugs"}
    elif opts.command == "random":
        result = random_style(opts.category, opts.seed)
    else:
        result = {
            "styles": len(styles()),
            "prompts": sum(r["count"] for r in styles()),
            "presets": len(presets()),
        }

    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")
    if isinstance(result, dict) and result.get("error"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
