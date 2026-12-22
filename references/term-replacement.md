# 品项 / 术语替换 SOP（改名，不改剪辑）

> 场景：成片已出，李刚说「把片子里的 X 改成 Y」（例：001 期 2026-12-22「水光针头」→「玻尿酸」）。口播原声没说到该词 → 只改画面文本层，不动音轨、不改 EDL、不重渲 full 场景。

## 0. 先确认三件事

| 检查 | 方法 | 判断 |
|---|---|---|
| 口播里有没有说这个词 | `grep "水光\|针头" words.txt audio_words.json` | 没说到 → 只改图形文字，音轨零改动；说到了 → 字幕也要改，且**必须重配音或换词**，不能只改字幕（音字不符） |
| 单位/规格是否合理 | 看场景里「盒」「9pin」「1 台」等 | 只换品项名时**保留原单位**（口播说了「56 盒」，字幕/画面不能改成「支」）；规格词（9pin→1ml）可换，但需与品项常识一致 |
| 字幕/资料卡/发布文案是否含该词 | `rename_item.py --verify --old "旧词"`（自动扫 05/06/kit/captions） | 命中则在 `--map` 中一起替换（05 文案按需补一句品项也可） |

## 1. 标准命令

```bash
SK=~/.workbuddy/skills/ai-restructure-video
cd ~/Downloads/wb_work            # 当季工程目录

# ① dry-run（必做，先看命中与重渲范围）
python3 "$SK/scripts/rename_item.py" --dir . \
  --map "水光针头 9pin=>玻尿酸 1ml" --map "水光针头=>玻尿酸" \
  --map "18 台水光=>18 支玻尿酸" --map "9pin=>1ml"

# ② 写入 + 打印需重渲场景（长串在前，顺序敏感）
python3 "$SK/scripts/rename_item.py" --dir . --apply \
  --map "水光针头 9pin=>玻尿酸 1ml" --map "水光针头=>玻尿酸" \
  --map "18 台水光=>18 支玻尿酸" --map "9pin=>1ml"

# ③ 残留校验（渲染前必须 PASS）
python3 "$SK/scripts/rename_item.py" --dir . --verify --old "水光针头" --old "9pin"
```

脚本会扫描：`ui/data.js`、`ui/scenes_s*.js`、`ui/scenes_full.js`、`kit.json`、`captions*.json`、`05_发布文案*.md`、`06_交付说明*.md`、`资料卡*.json`。

## 2. 重渲范围规则

| 改动文件 | 重渲场景 |
|---|---|
| `ui/data.js`（`EP_MODULE` / `EP_AI` 顶栏） | **全部 demo 场景**（所有含 `demoShell` 的 `scenes_s*.js`；001 = s1,s3,s4,s6,s7,s9,s10,s11,s12 共 9 个） |
| `ui/scenes_sX.js` | 仅 `sX` |
| `captions*.json` | 不需重渲图形场景（字幕全局渲染）；但若同时改了字符串长度，需重跑 `cap_timing.py` → `build_data.py` |
| `kit.json` | 重跑 `make_kit.py` 出 04 PNG，不重渲视频 |

```bash
printf 's1\ns3\ns4\ns6\ns7\ns9\ns10\ns11\ns12\n' | xargs -P 5 -I{} python3 render_scene.py {} > render_vXX.log 2>&1
```

- `gfx/<sid>/` 原位覆盖，不删目录（沙箱/权限下 `rm -rf gfx/*` 可能被拦截）。
- 9 个 demo 场景 3347 帧，5 路并行约 5–6 分钟；先单帧预览（`render_scene.py s1 70 71`）确认改字不溢出再全跑。

## 3. 合成与封装

**V2.6 起推荐一条命令**（自动合并 scenes.js、只重渲列出的场景、自动补下游转场、封装、三 QA、归档 06/07、推送 skill）：

```bash
SK=~/.workbuddy/skills/ai-restructure-video
python3 "$SK/scripts/run_all.py" --render s1,s3,s4,s6,s7,s9,s10,s11,s12 \
    --audio final_audio_raw.wav --out final_v9.mp4 \
    --cover "<交付目录>/02_封面_xxx.png" --deliver "<交付目录>" --push "001 品项改名：X→Y"
```
退出码 0 才算完成；任一 QA FAIL 自动停止且不归档。

分步命令（仅调试时用）：

```bash
python3 compose.py                 # 自动带类型变化边界转场；--no-trans 可关
# concat 顺序沿用 segs.txt；封面帧与音频沿用原工程（音轨不变）
# 封装 → qa_check.py 13 项 PASS → 抽帧复核改字处
```

- 只重渲了部分场景时，`compose.py` 只重做受影响段（读 `seg/clean/` 原件）；未改段的 `seg/*.mp4` 保留；V2.6 起它会自动清掉所重做场景的 `_last_<sid>.png` 缓存，并自动补做类型变化的下游场景转场。
- 改字后**逐项抽帧**看：顶栏、群聊气泡、pill、表格表头、日历副标题，是否溢出或换行。
- `qa_check.py --video final_vN.mp4 --scenes scene_frames.json --cover 02_封面.png`：全 PASS 再替换交付 01。
- 成片 MD5/字节数/大小变化 → 更新 06 交付说明（新增本轮版本记录）与 `07` 的 zip。

## 4. 同步与记忆

1. 把改后的 `ui/data.js`、`ui/scenes_s*.js` 复制到 `assets/example-001/`（保持基线=最新成片）。
2. 更新 `references/episode-001-baseline.md`（追加本轮记录）、`references/visual-spec-v2.md` / `pipeline-details.md` 中的示例值。
3. 同步交付 `06_交付说明` 到 `assets/example-001/`。
4. `bash $SK/scripts/sync_github.sh "001 品项改名：水光针头→玻尿酸"`。
5. 工作区记忆追加当天日志。

## 5. 踩坑

| 现象 | 原因 | 解法 |
|---|---|---|
| 只改了 s1，顶栏还是旧品项 | 顶栏来自 `ui/data.js` 的 `EP_MODULE`，全部 demo 场景共用 | 改 `data.js` 后按脚本提示重渲**全部 demo 场景** |
| 改完字幕/画面出现「支」「盒」混乱 | 口播说的是「盒」，字幕被顺手改成「支」 | 单位以口播为准，只换品项名与规格词 |
| 群聊气泡换行 | 新品项字数变长（如 4 字→3 字反而更短，通常无碍） | 单帧预览看气泡宽度 ≤ 332px，必要时缩短文案 |
| `--map` 替换后残留「1ml 1ml」 | 长串没排前面，短串被二次命中 | 总是先长串后短串；`--verify` 兜底 |
| 转场首帧叠影里还是旧品项 | `seg/clean/_last_*.png` 复用了上一轮尾帧缓存 | V2.6 起 `compose.py` 自动删除所重做场景的缓存；旧工程/旧脚本才需手工把 `seg/clean/_last_*.png` 移到 `_bak_<ver>/` 再跑 `compose.py` |
| 旧词在交付 05/06 里残留 | 脚本只扫工程目录，交付目录在 iCloud | 交付目录手动改 06（05 通常不含品项），或用 `--dir` 指向交付目录再跑一次 `--verify` |
