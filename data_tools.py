"""Shared helpers for the skill build scripts and the translation pass."""

from __future__ import annotations

import random


def pick_samples(groups: list[dict], n: int = 4, seed: int = 11) -> list[str]:
    """Deterministically pick n prompts across groups, avoiding duplicates."""
    rng = random.Random(seed)
    buckets: dict[str, list[str]] = {}
    for group in groups:
        for prompt in group.get("prompts") or []:
            buckets.setdefault(group.get("group", ""), []).append(prompt)
    for bucket in buckets.values():
        rng.shuffle(bucket)
    keys = sorted(buckets)
    rng.shuffle(keys)

    chosen: list[str] = []
    seen: set[str] = set()
    while len(chosen) < n and any(buckets[k] for k in keys):
        for key in keys:
            if buckets[key] and len(chosen) < n:
                prompt = buckets[key].pop()
                if prompt not in seen:
                    seen.add(prompt)
                    chosen.append(prompt)
    return chosen


CATEGORY_ZH = {
    "digital-art": "数字艺术",
    "painting": "绘画",
    "cultural-traditional": "文化与传统",
    "art-movements": "艺术流派",
    "drawing-illustration": "绘画与插画",
    "aesthetics": "美学",
    "graphic-design": "平面设计",
    "architecture": "建筑",
    "retro-vintage": "复古",
    "sculpture-3d": "雕塑与 3D",
    "minimalist-modern": "极简与现代",
    "abstract": "抽象",
    "fantasy-scifi": "奇幻科幻",
    "photography": "摄影",
    "surreal-conceptual": "超现实",
    "interior-design": "室内设计",
    "jewelry-design": "珠宝设计",
    "comics-cartoon": "漫画卡通",
    "fashion": "时尚",
    "street-art": "街头艺术",
    "anime-manga": "动漫",
    "japanese": "日系",
}

ALIASES = {
    "水彩": "watercolor",
    "油画": "oil painting",
    "水墨": "ink wash",
    "国画": "chinese painting",
    "赛博朋克": "cyberpunk",
    "赛博": "cyber",
    "蒸汽朋克": "steampunk",
    "蒸汽波": "vaporwave",
    "像素": "pixel",
    "动漫": "anime",
    "二次元": "anime",
    "漫画": "manga comic",
    "插画": "illustration",
    "手绘": "hand drawn",
    "素描": "sketch",
    "版画": "printmaking",
    "写实": "realism",
    "超现实": "surreal",
    "极简": "minimal",
    "复古": "retro vintage",
    "科幻": "sci-fi",
    "奇幻": "fantasy",
    "恐怖": "horror",
    "暗黑": "dark",
    "哥特": "gothic",
    "巴洛克": "baroque",
    "印象派": "impressionism",
    "波普": "pop art",
    "抽象": "abstract",
    "霓虹": "neon",
    "胶片": "film",
    "摄影": "photography",
    "电影感": "cinematic",
    "建筑": "architecture",
    "室内": "interior",
    "珠宝": "jewelry",
    "时尚": "fashion",
    "涂鸦": "graffiti",
    "人像": "portrait",
    "肖像": "portrait",
    "风景": "landscape",
    "山水": "landscape",
    "动物": "animal",
    "植物": "botanical",
    "产品": "product",
    "海报": "poster",
    "封面": "cover",
    "儿童": "children",
    "绘本": "storybook",
    "治愈": "cozy",
    "国潮": "chinese modern",
    "日系": "japanese",
    "日本": "japanese",
    "日式": "japanese",
    "日漫": "anime manga",
    "日本动漫": "anime",
    "日本漫画": "manga",
    "新海诚": "anime",
    "新海城": "anime",
    "你的名字": "anime",
    "天气之子": "anime",
    "秒速五厘米": "anime",
    "吉卜力": "anime",
    "宫崎骏": "anime",
    "京阿尼": "anime",
    "京都动画": "anime",
    "机甲": "mecha",
    "童话": "fairy tale",
    "未来": "futuristic",
    "3d": "3d",
}
