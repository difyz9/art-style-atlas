---
name: art-style-atlas
slug: art-style-atlas
displayName: AI 绘画风格图鉴
display_name: AI 绘画风格图鉴
display_name_en: AI Art Style Atlas
version: 0.2.2
summary: 一句话选对画风：1,103 种艺术风格 + 4.4 万条画面灵感，直接生成可粘贴的生图/生视频提示词。
description: 把一句画面想法变成可直接粘贴的生图提示词：1,103 种风格、22 个类目、4.4 万条画面灵感，含日系 44 与 6 个导演/氛围预设（新海诚式、吉卜力式、京阿尼式等）；支持中英切换与一键复制，适配 Midjourney/SD/Flux/即梦/可灵/豆包。适合海报、封面、插画、角色、分镜。提到画风、风格、流派时使用；不直接生成图片。
description_zh: 把一句画面想法变成可直接粘贴的生图提示词：1,103 种风格、4.4 万条画面灵感、6 个导演/氛围预设；中英切换，一键复制，适配 Midjourney/SD/Flux/即梦/可灵/豆包。
description_en: Turn one image idea into a paste-ready prompt. 1,103 art styles, 44k visual ideas, Japanese and Chinese collections, 6 named-vibe presets, bilingual UI and one-click copy. Works with Midjourney, SD, Flux, Jimeng, Kling and Doubao. For posters, covers, illustration, characters and storyboards. Does not generate images.
when_to_use: 用户要配图、海报、封面、插画、角色、场景或分镜，并提到画风、风格、流派、日系、国风、艺术家风格；或要在两种画风之间选择、寻找风格灵感时。
tags: [AI绘画, 提示词, 艺术风格, Midjourney, Stable Diffusion, Flux, 即梦, 可灵, 豆包, 日系, 国风, 海报, 插画]
license: Other
homepage: https://artstyles.com/
---

# AI 绘画风格图鉴

把「一个想法」变成「一条 AI 听得懂、画得准、风格稳定的提示词」。核心资产是本地风格库，不是自由发挥。

## 何时使用

- 用户要配图、海报、封面、插画、角色、场景、分镜，且对画风有要求或没主意。
- 用户说「赛博朋克风」「水彩感」「像老漫画」「16-bit 像素」等风格词。
- 用户要在两种画风之间选，或想知道某风格怎么描述。
- 用户要一批同风格的创意选题。

不适用：直接生成图片/视频；给在世艺术家做风格仿冒授权；把整篇风格百科当文章输出。

## 数据与边界

- 规模：1103 种风格，21 个类目，44162 条创意种子；风格名/简介/视觉签名/做法已中英双语，创意种子仍为英文。
- `data/prompts.json` 里是**题材种子**（脚本自动解压）（"Young mechanic with goggles…"），不是成品提示词；成品由你按下面的公式组装。
- 风格说明是编辑性资料，不是学术结论；涉及历史、年代、流派归属时，用「通常」「常被描述为」并标注不确定。
- 不捆绑全尺寸图片；`gallery/` 只带 160 px 缩略图用于浏览，高清参考让用户提供，或访问 `homepage` 对应风格页。
- 引用风格说明时用自己的话转述，单次引用不超过一句。

## 命令

`<SKILL_DIR>` 指本 `SKILL.md` 所在目录；`<PYTHON>`：macOS/Linux 用 `python3`，Windows 用 `py -3`。

| 目的 | 命令 |
|---|---|
| 列出/翻页浏览 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py list --category painting --limit 30 --offset 0` |
| 日系精选 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py list --category japanese --limit 30` |
| 命名氛围预设 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py presets` |
| 看预设详情 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py preset shinkai-esque` |
| 按关键词找风格 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py search "cyberpunk city" --limit 8` |
| 看风格全貌 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py show anime-art-style --n 8` |
| 取创意种子 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py ideas watercolor-portrait-art-style --n 12 [--group "Characters & Portraits"]` |
| 列类目 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py categories` |
| 比较两种风格 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py compare anime-art-style manga-art-style` |
| 随机抽一个 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py random --category anime-manga` |
| 校验数据 | `<PYTHON> <SKILL_DIR>/scripts/atlas.py stats` |

输出均为 JSON。`search` 支持中英文：中文词可直接查（水彩、赛博朋克、人像），英文词按原目录查；常见中文词会自动映射到英文。

分工：**枚举**用 `list`（默认 30 条，单页最多 200，配合 `--offset` 翻页）；**按关键词**用 `search`；**深看一个**用 `show`。不要一次把 1,103 条倒进上下文。

## 浏览风格页面

`gallery/index.html` 是随包发布的离线风格图鉴：1103 张卡片，中文优先，支持中英文关键词、类目筛选（含“日系 44”）、中文/EN 切换、详情抽屉（视觉签名 / 做法 / 4 条创意种子），并可一键复制完整提示词或风格锚点；顶部另有 6 个“灵感预设”。

- **WorkBuddy**：调用 `present_files("<SKILL_DIR 绝对路径>/gallery/index.html")` 在右侧预览打开。不要用 `file://`，也不要自己起 HTTP 服务。
- **其他环境**：直接用浏览器打开该文件。
- 用户说「看看有哪些风格」「打开风格库」「浏览一下风格」时，先展示页面，再用文字补充 2–3 个推荐；不要把 1103 条目录倒进聊天。

## 命名氛围与导演风格

目录只收通用风格，不收在世艺术家的专属风格。用户说「新海诚」「宫崎骏」「京阿尼」时：

1. 先 `presets` 查命名预设；`preset shinkai-esque` 读视觉特征。
2. 用视觉特征描述，不写 `in the style of <在世艺术家>`，不复制具体作品或角色。
3. 预设不够时，按「5 条视觉签名 + 2 条种子 + 1 个基础风格」补一条，别新造一个假风格名。

现有：日系青春光影（新海诚式）、吉卜力式自然田园、京阿尼式日常、国风水墨、赛博朋克雨夜、90 年代赛璐璐。

## 工作流

### 1. 收 brief

必须拿到：主体/动作、用途（封面/插图/海报/分镜）、平台或模型、画幅比例。缺哪项就推断并在输出里标注「假设」；最多问 3 个问题。

顺手确认约束：画面内文字、品牌色、真实人物、必须避开的元素。用户没提就不加戏。

### 2. 选风格

1. 把 brief 拆成 2–4 个关键词：主体 + 媒介 + 时代/情绪；中文或英文均可。
2. `search` 拿候选；没有命中就换同义词再查一次，仍没有就直说「目录里没有直接对应」，给 3 个最近类目。
3. 定 1 个主风格 + 2 个备选。主风格必须同时匹配**题材**和**媒介**；备选要真的不同（一个更稳、一个更大胆），不是同义反复。
4. 用 `show` 读 `name_zh` / `intro_zh` / `signature_zh`（中文解释）和 `signature` / `technique`（英文提示词），别凭风格名脑补。

### 3. 组提示词（七层）

按顺序拼，每层都要有信息量，不要形容词堆砌：

1. **主体与动作**：谁/什么，在做什么，几个，朝向。
2. **风格签名**：中文解释用 `signature_zh`，英文提示词用 `signature`；选 2–3 条最关键的改写成视觉描述（不要 5 条全塞）。
3. **构图与镜头**：景别、视角、主体位置、留白/裁切。
4. **光线与色彩**：光源方向、时间、对比度、主色 2–3 个。
5. **媒介与笔触**：来自 `technique`，写材质、笔刷、渲染方式。
6. **质感与细节**：颗粒、纸张、噪点、边缘处理；只写 1–2 个。
7. **约束**：画幅比例、画面文字、负面词。

长度：自然语言模型（即梦/豆包/可灵/GPT Image）60–120 词；Midjourney 25–50 词 + 参数；SD/Flux 用逗号短语 + 权重。

### 4. 平台适配

| 平台 | 写法 |
|---|---|
| Midjourney | 短句 + `--ar 3:4 --stylize 250 --v 6`；风格词前置 |
| SD / Flux | 正向短语逗号分隔；负向提示词单列；必要时 `(term:1.2)` |
| 即梦 / 豆包 / 可灵 | 中文自然语言；从 `signature_zh` 取锚点，避免权重语法 |
| 生视频 | 主体 + 动作 + 镜头运动 + 时长；风格锚点固定，只改动作 |

### 5. 交付格式

```text
【风格】水彩肖像风格（Watercolor Portrait Art Style / watercolor-portrait-art-style）
为什么：<一句，对应 brief 的哪个约束>

【主提示词】
<目标平台语言：即梦/豆包/可灵用中文，Midjourney/SD/Flux 用英文>

【负提示词】
<逗号分隔；无则为「无」>

【参数】
<比例 / 模型参数 / 中文平台则写「中文直出」>

【风格锚点】
<风格名 + 2–3 条视觉签名，与主提示词同语言>

【备选】
1. <风格名> — <一句差异，什么时候选它>
2. <风格名> — <同上>

【假设】
<推断但未确认的信息；没有就省略>
```

用户要批量时，用 `ideas` 取种子，再按同一风格锚点批量改写；保持第 2、3、5 层不变，只换主体与动作。

## 质量检查

- 提示词里能数出七层吗？缺层就补，不要用「masterpiece, best quality」凑数。
- 风格签名是否来自 `show` 的字段，而不是风格名的字面联想？
- 主风格和备选是否真的不同？把两个名字互换后提示词还成立，说明没选好。
- 中文平台是否误用了 `--ar`、权重、`::` 语法？
- 是否声称了目录里不存在的风格、数量或历史事实？
- 是否把编辑性说明整段复述？改成自己的话。

## 失败处理

- `search` 无结果：换英文同义词；仍无，给最近类目 + 明确说没有精确匹配。
- 用户只要「随便来个风格」：`random` 抽 3 个，按用途筛，不要一次列 20 个。
- 用户要「某在世艺术家的风格」：改为描述其公开视觉特征（线条、配色、构图），不写「in the style of <在世艺术家>」，并说明边界。
- 数据文件缺失/损坏：停止编造，报告 `atlas.py stats` 的实际输出。
