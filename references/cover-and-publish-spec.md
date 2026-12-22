# 《AI重构医美》封面版式与视频号发布包规范 v1.0

> 适用：AI重构医美 001 起全部期数。版式固定，每期只换「背景主体 + 两行主标题 + 期数」。

## 1. 封面统一版式（浅色产品摄影版，1080×1920）

参考李刚提供的样图（941×1672）等比换算至 1080×1920，误差 ≤ 6px。

| 元素 | 参数（1080×1920 坐标） | 内容示例（001 期） |
|---|---|---|
| 背景 | 9:16 浅色产品摄影，无水印无文字；上半部干净留白，下半部为与主题冲突的关键物件 | 白色诊所货架虚化 ＋ 玻璃抽屉（蒂芙尼绿玻璃边）里只放一盒白盒 |
| 文字区衬底 | 竖向柔光白渐变 250–1150px，峰值 56% | — |
| 系列名 | 思源黑体 Heavy／72px／字距 6px／`#035143`／居中／上边 394px | 用 AI 重做一家医美机构 |
| 期数 | DIN Alternate Bold／49px／字距 6px／`#0C1B18`／居中／上边 500px；两侧金色渐变细线 136×5px `#CCAB72`，距左右各 170px | 001 / 100 |
| 主标题行 1 | 思源黑体 Heavy／136px 基准／行高 168.7px／字距 2px／居中／`#061B1C`／上边 645px | 店里都缺货了 |
| 主标题行 2 | 同上字号行高，颜色 `#026757`（反常识 / 疑问句放第二行变绿） | 还要少进货？ |
| 自动适配 | 单行文字宽 > 950px 自动降字号（最低 92px）；系列名 > 1000px 自动降字母 | — |
| 行数上限 | 主标题 2 行（可选第 3 行，沿用深墨色）；每行 ≤ 7 字 | — |

**版式原则**
1. 深色字压在浅色虚化照片上，不加深色遮罩；靠「柔光白衬底 + 浅景深背景」保证可读。
2. 系列名与期数放画面上部 1/5，主标题占画面中部 35%–51%，下半部 45% 留给产品主体物件，不压字。
3. 颜色只有三种：深墨 `#061B1C`、深绿 `#035143`/`#026757`、金 `#CCAB72`；不用荧光色。
4. 两行标题为主：第一行陈述事实（黑），第二行抛出反常识问题（绿）。封面文案与视频号主推标题保持一致。

## 2. 每期背景图生成规则

**统一元素**：白 / 浅灰 / 米白主调、柔和自然光、浅景深；玻璃（带蒂芙尼绿边）或亚克力质感；画面里只出现 **1 个** 与本期经营难题矛盾的关键物件（例：001 缺货 → 抽屉只剩一盒）。

**禁止**：任何文字、数字、logo、水印、人物面部；高饱和色；杂乱背景；主体放在上半部。

**提示词模板（英文，替换 `{SUBJECT}` 与 `{TOPIC_CONTEXT}` 即可）：**

```
Vertical 9:16 editorial product photograph for a premium medical-aesthetics clinic
cover background. Bright, airy, minimal, high-key lighting. Upper 45 percent:
softly blurred white matte shelving with a few out-of-focus white boxes, and a
clean large pale warm-grey panel as empty negative space for typography.
Lower 45 percent: {SUBJECT}. Soft diffused daylight from upper left, gentle
natural shadows, shallow depth of field, muted palette of white, pale grey and
soft mint green accent. Realistic high-end commercial photography, calm and
restrained. No text, no letters, no numbers, no logo, no watermark, no people.
```

001 期 `{SUBJECT}` = *a sleek drawer pulled open toward the camera, clear glass drawer front with subtle Tiffany-green tinted glass edges, brushed stainless steel rail, and inside the drawer only ONE small matte white product box sitting alone*

**出图后检查**：① 上半部 0–55% 能放字且不花；② 主体物件在画面下半部且一眼看懂；③ 无文字 / logo / 人手；④ 文字叠上去后对比度足够（深色字在浅底）。

## 3. 出图方法

```bash
cd 07_模板_封面与视频号发布包
python3 make_cover.py \
  --bg 背景图.png \
  --line1 "店里都缺货了" \
  --line2 "还要少进货？" \
  --ep 002 --total 100 \
  --out "../02_封面_AI重构医美002_主题_1080x1920.png"
```

- 可选参数：`--line3 "第三行"`、`--series "用 AI 重做一家医美机构"`（默认）、`--title-size 136`（基准字号）、`--bg-pos center|top|bottom`（背景裁切锚点）。
- 依赖：Python3 + Pillow + Playwright（`channel="chrome"`，系统 Chrome）＋本机字体 `~/Library/Fonts/SourceHanSansSC-Heavy.otf`、`/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf`。Mac mini 已具备。
- 输出固定 1080×1920 PNG（文字为真实字体渲染，非 AI 生字，不会出现错别字）。

## 4. 视频号发布包（每期成片后必交，模板见 `05_发布文案.md`）

**必含六项**：标题（1 主推 + 2 备选）、描述（简介）、话题标签、置顶评论、封面文件、发布设置备注。

| 项 | 规则 |
|---|---|
| 标题 | ≤ 20 字；主推标题与封面第二行/主标题同义；公式＝「经营冲突 + 反常识结果」，可用数字（如 14 天、50%）；不用极限词、不用疗效承诺、不做标题党 |
| 描述 | 120–220 字；结构＝场景冲突 → 转折 / 核验 → 数据证据 → 结论 → 栏目与身份落款 → 资料领取 → 模拟数据声明；首句 ≤ 24 字防折叠；分段用空行，视频号不识别 Markdown |
| 话题标签 | 6–8 个＝固定 1 个 `#AI重构医美` ＋ 行业 2–3 ＋ 痛点 / 干货 2–3 ＋ 流量泛词 1–2；放在描述末尾 |
| 置顶评论 | 资料领取关键词（评论区回复「XX」）＋ 1 个与业务有关的互动提问 |
| 合规声明 | 有模拟数据必写「片中数据为模拟测算，界面为模拟演示」；医美相关只谈经营，不谈疗效、不做案例效果暗示 |
| 发布设置 | 封面用当期 02 文件；建「AI重构医美」合集；可挂门店定位；不挂医疗类活动 |

**视频号标签池（按主题挑选组合）**

- 固定栏目：`#AI重构医美`
- 行业圈层：`#医美经营 #医美机构 #医美管理 #医美老板 #轻医美`
- 经营干货：`#库存管理 #经营分析 #降本增效 #数据驱动 #门店管理 #门店经营 #客户管理 #现金流`
- AI / 流量泛词：`#AI工具 #AI应用 #AI #商业思维 #老板思维 #实体门店经营 #创业日记`

## 5. 每期交付清单（固定）

| 序号 | 交付物 | 说明 |
|---|---|---|
| 01 | 成片 MP4 | 1080×1920 / 30fps / 烧录字幕 |
| 02 | 封面 PNG | 本规范第 1 节版式 |
| 03 | 字幕 SRT | 全片字幕 |
| 04 | 本期资料 PNG | 视频承诺的「带走」资料卡 |
| 05 | 发布文案 MD | 含 **视频号发布包** 六项 |
| 06 | 交付说明 MD | 技术参数、剪辑、分镜、封面、发布包 |
| 07 | 模板文件夹 | 封面模板、渲染脚本、本规范 |
