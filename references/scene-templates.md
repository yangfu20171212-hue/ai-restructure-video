# 场景模板库（V2.4，V2.7 增片尾 cta，V2.8 增术语图卡 term）

`scripts/new_scene.py` + `assets/scene-templates/*.js`：把「每期手写 15 个场景 JS」变成「填一份 JSON → 生成可渲染场景起点」。

## 用法

```bash
SK=~/.workbuddy/skills/ai-restructure-video
# 1) 看有哪些类型 + 某类型的样例数据
python3 "$SK/scripts/new_scene.py" --list
python3 "$SK/scripts/new_scene.py" --type chat --print-example

# 2) 生成（scene_frames.json 里已有该 id 的 fa/fb 时不用 --fa/--fb）
python3 "$SK/scripts/new_scene.py" --type chat --id s5 \
  --scenes scene_frames.json --data chat.json --out ui/scenes_s5.js

# 3) 新场景自动登记（追加 scene_frames.json ＋ app.js 的 case）
python3 "$SK/scripts/new_scene.py" --type bars --id s15 --fa 4020 --frames 300 \
  --scenes scene_frames.json --example --out ui/scenes_s15.js --register

# 4) 数据也可从 stdin 传
cat bars.json | python3 "$SK/scripts/new_scene.py" --type bars --id s5 --scenes scene_frames.json --data - --out ui/scenes_s5.js
```

生成后：`build_data.py` 重建 data.js → `render_scene.py <id>` 渲染（V2.6 起自动合并 `scenes_full.js + scenes_s*.js → ui/scenes.js`，无需手工 cat；也可直接 `run_all.py --render <id>` 一步重渲+补转场+三 QA）→ 按 `scene_frames.json` 顺序合成。

**时间约定**：数据 JSON 里所有时间（`at` / `startAt` / `resultAt` / `stepsAt` / `cellAt` …）都是**场景内相对秒**（`u = 成片秒 − t0`）；`t0`、`dur` 由脚本按 `fa/fb` 自动注入，不用自己换算。

## 八类模板与关键字段

### chat · 群聊催问 + AI 分析（左右双卡）
| 字段 | 说明 |
|---|---|
| `overline` / `h1` | 场景标题区（h1 支持 `<span class='t'>` 等强调类） |
| `group` / `groupCount` / `time` / `dateLabel` | 群名、人数、时间 |
| `roles` | `{ "店长": {av:'店', grad:'linear-gradient(...)', fg:'#…'} }` 头像样式表 |
| `messages[]` | `{who, text, at, hl?}`；`hl:true` 为琥珀高亮消息 |
| `ai.name` / `waitText` / `analyzingText` / `analyzingNote` / `startAt` / `resultAt` | 右侧 AI 卡：等待 → 分析中（进度条）→ 结果 |
| `ai.result` | `{chartTitle, chartNote, pct, pctNote, label, num, unit, side, foot}`；`num` 自动滚动 |
| `steps[]` / `stepsAt[]` | 左下「分析进程」三/四步及其激活时间 |

### bars · 柱状对比 + 结论卡（左图右数）
字段：`chartTitle/chartSub/max/unit/chartH/barW`；`groups:[{name,value,color,at?,note?}]`；`verdict:{title,num,unit,note,sub,at?,color?}`。

### table · 数据表（可高亮行 + 合计）
字段：`title/sub`；`columns:[{name,w?}]`；`rows:[[...]]`；`hlRow`（高亮行号）；`rowAt/rowGap`；`foot:{left,right,color?}`。

### calendar · 月历状态网格
字段：`title/sub`；`days:[{d,st:'ok'|'out'|'none',tag?}]`；`cols`（默认 7）；`legend:[{st,label,n?}]`；`note/noteColor`；`cellAt/cellStep/cellH`。

### kpi · 数字卡组 + 结论条
字段：`cards:[{label,num,unit,note,color,at?,big?,value?}]`（>3 张自动 2×2）；`bottom`（底部结论条，可含 span 上色）；`bottomAt`。

### steps · 步骤/清单 + 结论条
字段：`title`；`items:[{no,title,sub,color,at?}]`；`conclusion` / `conclAt`。

### cta · 片尾 CTA 卡（V2.7，场景类型 `end`）
整幅不透明片尾卡：品牌收束 + 本期资料 + 「评论区回复『关键词』」呼吸按钮 + 可选下期预告。放成片最后 2~3 秒。
| 字段 | 说明 |
|---|---|
| `ep` / `total` | 期数角标，如 `001` / `100` |
| `brandLogo` / `brandName` / `brandSub` | 左上品牌块（默认 AI / AI重构医美 / 用 AI 重做一家医美机构） |
| `overline` | 标题上方小字（默认同 brandSub） |
| `title` | 主标题（可含 `<br>` 与 `<span style='color:…'>` 强调） |
| `giftLabel` / `giftTitle` | 资料卡眉标（如「本期带走 · 可落地资料」）/ 资料名（如「库存分析提示词 ＋ 备货测算表」） |
| `ctaPrefix` / `ctaKeyword` / `ctaNote` | 按钮前缀（默认「评论区回复」）/ 关键词（必须与 04 资料卡、05 置顶评论一致）/ 按钮右侧说明（默认「领取本期资料」） |
| `next` | 可选：`{label, text}` 下期预告胶囊；**没定下期主题就不要填**（不填则不显示） |
| `author` | 底部署名（可含 span 上色） |
| `giftAt` / `ctaAt` / `nextAt` / `authorAt` | 可选时间点（场景内相对秒；默认 0.20 / 0.30 / 0.46 / 0.52） |
| `ctaPulse` | 可选：按钮呼吸周期秒（默认 1.05；`0` 关闭呼吸） |

- 视觉：标题区 `left:62 top:330 width:956`；资料卡容器 `left:90 top:960 width:900`（卡＋预告胶囊纵向流式排布，长文案自动往下推不重叠）；署名 `top:1436`。
- 关键约束：2~3 秒内读完 → 资料名 ≤ 1 行（≤ 16 字）、关键词 2 字、`next.text` ≤ 18 字；`--register` 自动登记 `type: "end"`。
- 示例（001 实际数据）：`assets/example-001/s14_cta_data.json`。

### term · 术语 / 仪器 / 产品 图卡（V2.8，demo 场景，左图右文）
把 `term_assets/make_term_card.py` 出的 9:16 术语卡（1080×1920）内嵌进「AI 经营工作台」：左 330×587 图卡，右 术语名＋英文＋一句话口径＋≤3 条要点＋底部合规角标。适合口播讲到该术语的 2–4 秒。规范见 `references/term-visual-spec.md`。
| 字段 | 说明 |
|---|---|
| `overline` / `h1` | 场景标题区（h1 ≤ 26 字，建议 1 行；`<span class='t'>` / `'y'` 可上色） |
| `kicker` | 右侧眉标（默认 `TERM CARD · 术语图卡`） |
| `term` / `en` | 术语名（48px，≤ 10 字为宜）/ 英文或缩写（可空） |
| `img` | 术语卡路径，**相对 `ui/index.html`**：`../term_assets/01_xxx.png`（缺图时留白不报错，但 `term_assets.py check` 会拦） |
| `caption` | 一句话口径（26px，建议 ≤ 44 字，最多 3 行） |
| `points[]` | 要点 ≤ 3 条：`"字符串"` 或 `{"k":"关键词","text":"说明"}`（每条 ≤ 22 字） |
| `pointsAt[]` | 可选：每条要点出现时间（场景内相对秒，默认 0.52 起每条 +0.20） |
| `foot` / `credit` / `source_type` | 合规角标文案（默认「科普示意 · 非临床治疗图 · 不构成医疗建议」）；`source_type` 为 `official_photo|self_photo|authorized_photo` 时自动换成实物口径并显示「图源：credit」 |
| `steps` / `stepsAt` / `active` | 走 demoShell 的底部分析进程（可省略 = 不显示步骤高亮） |

动画默认：图 0.10s / 眉标 0.18s / 术语 0.24s / 英文 0.30s / 口径 0.40s / 要点 0.52s 起 / 角标 0.78s。示例数据 `python3 new_scene.py --type term --print-example`。

## 通用

- 所有模板都支持 `overline`、`h1`、`steps`、`stepsAt`（`stepsAt` 缺省时也可给 `active: 数字`）。
- 生成的是标准 `function scene_<id>(t)`，与手写场景完全等价；可在此基础上继续加动画/改布局。
- 复杂版式（双表匹配、决策树、循环图等）模板库不覆盖，参考 `assets/example-001/scenes_s*.js` 手改。
- `cta` 是唯一的 `end` 类型模板（其余 7 类 chat/bars/table/calendar/kpi/steps/term 均为 demo 场景，走 demoShell）；片尾场景请直接用 cta 模板生成，不要手抄。
- `term` 场景依赖 `term_assets/*.png`：先 `make_term_card.py --spec term_assets/terms.json` 出图，再 `new_scene.py --type term --id sX --data term_sX.json …`；`--register` 按 demo 登记。
- 视觉约束不变：`.stage` 内 916×612；底部字幕 1508+ 与右下 PIP（700,1142 292px）不可遮挡；颜色走五色语义（薄荷/琥珀/暖黄/红/蒂芙尼蓝）。
