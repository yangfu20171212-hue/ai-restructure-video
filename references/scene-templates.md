# 场景模板库（V2.4）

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

## 六类模板与关键字段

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

## 通用

- 所有模板都支持 `overline`、`h1`、`steps`、`stepsAt`（`stepsAt` 缺省时也可给 `active: 数字`）。
- 生成的是标准 `function scene_<id>(t)`，与手写场景完全等价；可在此基础上继续加动画/改布局。
- 复杂版式（双表匹配、决策树、循环图等）模板库不覆盖，参考 `assets/example-001/scenes_s*.js` 手改。
- 视觉约束不变：`.stage` 内 916×612；底部字幕 1508+ 与右下 PIP（700,1142 292px）不可遮挡；颜色走五色语义（薄荷/琥珀/暖黄/红/蒂芙尼蓝）。
