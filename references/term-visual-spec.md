# 术语 / 仪器 / 产品 配图规范（V2.8）

> 目的：口播、字幕、场景、资料卡、发布文案里出现**专业术语、仪器设备、产品品项**时，配上对应的图，让机制看得见、内容更形象生动。
> 原则：**一术语一张**（同片同词复用）、**能配才配，配不了不硬凑**、**机制示意可 AI，实物必须真图**、**文字由脚本叠，AI 不写汉字**。

## 1. 什么时候配

出现以下任一类词 → 进配图清单（`term_assets/terms.json`）：

| category | 例子 | 建议配图 `source_type` |
|---|---|---|
| `concept` 概念/机制 | 交联、微球、成纤维细胞、玻尿酸酶、脚手架 | `ai_illustration`（AI 无字插画，脚本叠字） |
| `material` 材料/品类 | 玻尿酸、胶原蛋白、童颜针 PLLA、少女针 PCL、肉毒素 | `ai_illustration`（机制示意） |
| `device` 仪器设备 | 射频仪、超声炮、皮秒激光、光子嫩肤、黄金微针、水光仪 | **只能** `official_photo` / `self_photo` / `authorized_photo` |
| `product` 产品/SKU | 玻尿酸 1ml、术后修护套盒、医用冷敷贴 | **只能** `self_photo` / `official_photo` / `authorized_photo` |
| `brand` 品牌/设备品牌 | 热玛吉、Fotona 4D、VISIA、嗨体、濡白天使、伊妍仕 | **只能** `official_photo` / `self_photo` / `authorized_photo`，写清图源 |

硬规则（`term_assets.py check` 会拦）：
- **仪器 / 产品 / 品牌不得用 AI 生成的外观图冒充实物**——观众会当真；没有授权图就不配这张，或改成 `concept` 的「非特定品牌机制示意」并在文案写明。
- 实物图必须在 `credit` 写清来源（厂商官方图 / 机构实拍 / 授权说明）；不露未授权品牌 LOGO，不把竞品图放一起对比。
- **解剖层次、真人前后对比、真实显微照片**：不凭空生成；用合规解剖示意图（注明「示意」）或直接不用。
- 图只是帮助理解，**不改变口播数字与结论**；不新增口播里没有的疗效暗示。

## 2. 配图三分法（先判断来源，再动手）

| 类型 | 怎么做 | 例子 |
|---|---|---|
| A 机制/概念示意 | `image_gen`（seedream_5.5）出**无字**竖版插画（浅色医疗风、蒂芙尼蓝 #81D8D0 系、主体居中、上下留白 ≥420px/280px）→ `make_term_card.py` 叠中文 | 交联网格、PLLA 微球＋成纤维细胞、玻尿酸酶分解网状物 |
| B 仪器/产品实物 | 机构实拍 / 厂商官方图 / 授权图 → 同一模板出卡（页脚自动改「实物/官方图片 · 仅作科普展示」并显示图源） | 热玛吉探头、水光仪、玻尿酸 1ml 实拍 |
| C 不适合配 | 不配；用文字/图标/数据卡表达，或告知用户需自有素材 | 真人效果对比、患者面部特写、复杂解剖断面 |

AI 生图提示词要点（实测有效）：
- 一次 `image_gen` 最多 **6 张**（8 张分两批），全部 9:16；每张只说「画什么」不写汉字；不要点名真实品牌/真实仪器外观。
- 统一画风：浅色干净背景、柔和青/薄荷/肉粉、3D 医疗科普插画、微距、主体居中、顶部 25% 与底部 15% 留白放字；**构图里不要出现任何文字/字母/数字/水印**。
- 出图后先用 Pillow 拼缩略联系表肉眼复核（主体不贴边、上下能放字），再进叠字步骤。

## 3. 卡片版式（1080×1920，`scripts/make_term_card.py` 已固化）

- 画布 1080×1920；底图自动居中裁切/缩放铺满；顶部 520px 白→透柔光、底部 280px 透→白柔光，保证深色字可读。
- 顶部标签 pill（左上 70/70，薄荷底 `#81D8D0` 深青字 28px Bold）：`术语配图 NN · 术语名`。
- 主标题（y≈146，Black 76px 起，超宽自动降到 ≥48px，最多约 20 字）：`**关键词**` 包住的部分 = 蒂芙尼绿 `#0E8F85`，其余深墨 `#061B1C`。
- 一句话说明（Medium 33→29px，最多 3 行，避开行尾孤字）：取自口播口径，纯机制/事实，不承诺疗效。
- 底部合规声明（居中，自动按来源切换）：
  - `ai_illustration` / `icon`：**科普示意 · 非临床治疗图 · 不构成医疗建议** ＋「机制为简化示意，具体方案以医生面诊为准」
  - 实物图：**实物/官方图片 · 仅作科普展示 · 不构成医疗建议** ＋「图源：〈credit〉｜具体方案以医生面诊为准」
- 文字永远由脚本渲染（Pillow），**不让 AI 在图里写汉字**；文案不含「永久 / 根治 / 最安全 / 零风险 / 100% / 无副作用 / 最好」等绝对化或承诺性用语（check 会拦）。
- 视觉一体化：同一期 8 张同版式、同标签、同字号层级；配色只用墨绿/蒂芙尼蓝/浅灰白。

示例（2026-12-22 四大材料 8 张，清单见 `assets/term-library/example-四大材料.terms.json`）：

| # | 术语 | 标题示例 | 一句话口径示例 |
|---|---|---|---|
| 01 | 填充剂 vs 胶原刺激剂 | **填充剂** vs **胶原刺激剂** | 填充剂打进去什么就撑什么；刺激剂先搭脚手架，让身体自己长 |
| 02 | 玻尿酸 · 交联 | **玻尿酸**：交联成网，物理占位 | 非交联偏补水、维持短；交联成网状 → 硬度/支撑力/降解速度都会变 |
| 03 | 胶原蛋白 | **胶原蛋白**：乳白色物理填充 | 本身有颜色、有支撑；动物源维持约 6–12 个月，重组人源代谢更快 |
| 04 | 童颜针 · PLLA | **童颜针**：PLLA 微球，慢启动 | 微球当脚手架 → 招募成纤维细胞 → 慢慢长出新胶原 |
| 05 | 少女针 · PCL＋CMC | **少女针**：先给体积，再换胶原 | CMC 凝胶即刻填充 → PCL 微球持续刺激胶原（约 3 成微球＋7 成凝胶） |
| 06 | 微球 | **微球**：临时的“脚手架” | 微球会被代谢干净，但诱发长出的组织网络会留下来 |
| 07 | 玻尿酸酶 | **玻尿酸酶**：可降解的退路 | 玻尿酸可被玻尿酸酶分解；是否使用、何时使用需医生评估 |
| 08 | 成纤维细胞 | **成纤维细胞**：长胶原的“工人” | 被招募后合成 Ⅰ/Ⅲ 型胶原与弹性蛋白，长出新细胞外基质 |

## 4. 工程落地（目录、清单、命令）

工程目录固定：`<工程>/term_assets/`

```
term_assets/
├── terms.json        # 配图清单（唯一事实源：改文案/换图都改这里，再重跑脚本）
├── 01_xxx.png …      # make_term_card.py 输出的 1080×1920 成品卡
└── raw/01.png …      # 无字底图（AI 出图或实拍原件）；也可放别处，bg 写相对路径
```

`terms.json` 结构：

```json
{
  "version": 1,
  "items": [
    {
      "id": "01",
      "term": "填充剂 vs 胶原刺激剂",
      "en": "Filler vs Collagen Biostimulator",
      "category": "concept",                 // concept|material|device|product|brand
      "source_type": "ai_illustration",      // ai_illustration|icon|official_photo|self_photo|authorized_photo
      "title": "**填充剂** vs **胶原刺激剂**",
      "sub": "填充剂：打进去什么就撑什么｜刺激剂：先搭脚手架，让身体自己长出组织",
      "bg": "raw/01.png",                    // 无字底图（相对 terms.json 所在目录）
      "img": "01_两大底层逻辑_填充剂vs胶原刺激剂.png",   // 输出/已存在的成品文件名
      "credit": "",                          // 实物图必填：图源/授权说明
      "scenes": ["s6"],                      // 可选：用在哪几个场景（term 模板场景）
      "status": "done"                       // 草稿为 todo；check 要求非 todo
    }
  ]
}
```

四步命令（`SK=~/.workbuddy/skills/ai-restructure-video`）：

```bash
# ① 扫字幕：命中的术语/仪器/产品（按术语库最长匹配），可顺手写草稿清单
python3 "$SK/scripts/term_assets.py" scan --captions captions.json
python3 "$SK/scripts/term_assets.py" scan --captions captions.json --write-draft term_assets/terms.json
# ② 出图：AI 出无字底图 → raw/（实物类用实拍/官方授权图）→ 改定 terms.json 的 title/sub
python3 "$SK/scripts/make_term_card.py" --spec term_assets/terms.json            # 批量；--only 01,03 只重出某几张
# ③ 进成片：用 term 场景模板把术语卡放进工作台（左图右文，可选）
python3 "$SK/scripts/new_scene.py" --type term --id s6 --scenes scene_frames.json --data term_s6.json --out ui/scenes_s6.js
# ④ 校验（交付前必过，任一 FAIL 先修）
python3 "$SK/scripts/term_assets.py" check --dir . --json term_assets/check.json
```

术语库：`assets/term-library/terms.json`（30 条：concept 9 / material 5 / device 7 / brand 6 / product 3，含 aliases、category、visual、一句话 `caption`）；口播里出现新词就往里加条目（`term`/`aliases`/`category`/`visual`/`caption`）。`scan` 没命中但口播确实有专业词 → 手动补条目再扫。

## 5. 进成片的三种用法

1. **term 场景（首选，V2.8 模板库第 8 类）**：`new_scene.py --type term` 生成 demo 场景——工作台内左侧 9:16 配图卡（330×587），右侧术语名＋英文＋一句话口径＋≤3 条要点＋底部合规角标（实物图显示图源）。适合口播讲到该术语的 2–4 秒；`img` 写相对 `ui/index.html` 的路径（如 `../term_assets/01_xxx.png`）。`h1` ≤ 26 字；`points` ≤3 条、每条 ≤ 22 字。timing 走模板默认：图 0.10s、术语 0.24s、口径 0.40s、要点 0.52s 起每条 +0.20s、角标 0.78s。
2. **独立素材**：同一条口播拆成图文/小红书/朋友圈，或作为 04 资料卡、评论置顶、直播贴片。
3. **不进成片也要留档**：`term_assets/` 随工程走；若改了术语名（`rename_item.py`），同步改 `terms.json` 的 `term/title/sub` 并重出受影响卡片。

## 6. 验收门控（加进交付前检查）

- `python3 $SK/scripts/term_assets.py check --dir .` 必须 **PASS**：无 todo、无缺图、尺寸 1080×1920、无绝对化用语、实物类没有 AI 冒充、实物图有 credit。
- 用了 `term` 场景：照常过 `qa_visual.py`（文字不越界/不裁切/不重叠）＋抽帧肉眼看配图是否加载（图片路径相对 `ui/index.html`）。
- 合规：每张卡带免责声明；发布文案里若引用配图，注明「科普示意，非临床治疗图，不构成医疗建议」。
- 交付回复里列出「术语 → 配图」对应表，并说明哪些是 AI 机制示意、哪些需要机构补实拍图。