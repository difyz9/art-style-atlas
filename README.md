# AI 绘画风格图鉴 / Art Style Atlas

A bilingual art-style library and prompt workflow for image and video models.
Browse 1,103 styles, pick one, copy a paste-ready prompt.

- 1,103 styles / 22 categories / 44,162 visual ideas
- Chinese-first, EN toggle, one-click copy
- 6 named-vibe presets: Japanese youth-light, Ghibli-esque, KyoAni-esque,
  Chinese ink wash, cyberpunk rain, 90s cel anime
- Offline gallery, no network calls

## What it does

Tell it the subject, use case, platform and aspect ratio. It picks one primary
style plus two alternates, composes a prompt in seven layers, adapts it to
Midjourney / SD / Flux / 即梦 / 可灵 / 豆包, and returns a paste-ready block with
negative prompts, parameters and a style anchor. It does not generate images.

## Listing copy

### 中文

```text
把一句画面想法，变成可直接粘贴的生图提示词。

1,103 种艺术风格 · 22 个类目 · 4.4 万条画面灵感
日系动漫 / 国风水墨 / 赛博朋克 / 油画 / 摄影 / 3D
6 个导演与氛围预设：日系青春光影（新海诚式）、吉卜力式、京阿尼式、国风水墨、赛博朋克雨夜、90 年代赛璐璐

打开风格库即可浏览 1,103 张卡片：中文优先、中英切换、类目筛选、一键复制完整提示词或风格锚点。适配 Midjourney、Stable Diffusion、Flux、即梦、可灵、豆包。全部本地离线。

适合：海报、封面、插画、角色、场景、分镜、电商图、短视频。
你说想法，它负责选风格、写提示词、给 2 个备选；出图交给你的生图工具。
```

### English

```text
Turn one image idea into a paste-ready prompt.

1,103 art styles · 22 categories · 44,162 visual ideas
Japanese anime / Chinese ink / cyberpunk / oil painting / photography / 3D
6 named-vibe presets: Japanese youth-light, Ghibli-esque, KyoAni-esque, Chinese ink, cyberpunk rain, 90s cel anime

Open the style library to browse 1,103 cards: Chinese-first, EN toggle, category filters, one-click copy of a full prompt or style anchor. Works with Midjourney, Stable Diffusion, Flux, Jimeng, Kling and Doubao. Fully local and offline.

For posters, covers, illustration, characters, storyboards, e-commerce images and short video.
You bring the idea; it picks the style, writes the prompt and offers two alternates. The image generator does the rest.
```

## Build

```sh
python3 skill/build.py          # text index: 1,103 profiles + 44,162 seeds + 6 presets
python3 skill/build_gallery.py  # offline browser page + 1,103 thumbnails
```

`build.py` reads `app/data/{style-index,categories,style-cat}.json` plus
`app/data/{copy,prompts}/`, merges the Chinese layer from `skill/i18n/zh.json`,
adds the `japanese` curated category, and copies `skill/presets.json` into
`skill/art-style-atlas/data/`.

`build_gallery.py` writes `gallery/index.html` and 144 px WebP thumbnails from
`app/public/neutral/`. Page (1.95 MB) + thumbs (4.2 MB) put the whole package at
~9.4 MB raw — under the 10 MB publish limit. Rebuild the thumbnails with
Pillow (`pip install pillow`).

## Validate locally

```sh
python3 skill/art-style-atlas/scripts/atlas.py stats
python3 skill/art-style-atlas/scripts/atlas.py list --category japanese --limit 5
python3 skill/art-style-atlas/scripts/atlas.py search 水彩
python3 skill/art-style-atlas/scripts/atlas.py show anime-art-style
python3 skill/art-style-atlas/scripts/atlas.py presets
python3 skill/art-style-atlas/scripts/atlas.py preset shinkai-esque
skillhub publish ./skill/art-style-atlas --dry-run
```

Open `skill/art-style-atlas/gallery/index.html` in a browser. In WorkBuddy,
pass its absolute path to `present_files`.

## Publish

Publisher has confirmed redistribution rights. Publish with:

```sh
skillhub publish ./skill/art-style-atlas --version 0.2.2 --changelog "Benefit-first listing copy, search keywords, product README"
```

## Measure downloads

`skillhub` has no stats subcommand; the public detail endpoint does:

```sh
curl -s https://api.skillhub.cn/api/v1/skills/art-style-atlas \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["skill"]["stats"])'
```

Fields: `downloads`, `installs`, `stars`, `comments`, `versions`.
Observed on a comparable skill (`image-prompt-master`): downloads 4,010,
installs 0, stars 1 — treat `installs` as unreliable and use download deltas.

## Source and rights

See `art-style-atlas/NOTICE.md`.
