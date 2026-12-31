---
name: ai-restructure-video
description: 《AI重构医美》栏目的端到端成片流水线。当李刚提供口播原片（本地视频路径/附件，如 .mov/.mp4），或说「做一期AI重构医美」「把这条口播做成成片」「出成片」「剪成完整成片」「口播视频给你」「给我完整成片」「重新合成/出最终版」时使用：从原片自动完成转写、去口误与停顿、调色、真人全屏+AI经营工作台演示+人脸跟踪圆形画中画、烧录字幕、原创音效铺底、自动建议剪辑点、分镜草稿、逐字点亮字幕、场景缓出转场、浅色产品摄影封面并写入成片第1帧、视频号标题/描述/热门标签发布包、按主题自动起草的「本期带走」资料卡、专业术语/仪器/产品配图（一术语一张：AI 机制示意卡＋工作台内嵌术语图卡；实物图只用真实授权来源）＋清单校验、机器 QA + 观感 QA + 数据一致性三向校验，收尾用 run_all.py 一条命令自动完成合成封装/三 QA/归档/推送，与 01–07 全套交付。
agent_created: true
---

# AI重构医美 · 口播原片 → 完整成片

> 版本 **V2.8**（2026-12-22）｜代码仓库 `github.com/yangfu20171212-hue/ai-restructure-video`｜变更记录 `CHANGELOG.md`｜001 期基线品项：玻尿酸 1ml（原「水光针头 9pin」，2026-12-22 更名）。V2.3.1 为其他软件/其他机器调用兼容修复（模板字体路径自动适配、术语校验空目录保护）。V2.3.2 固化「开工先 pull、改完必 push」双向同步（`sync_pull.sh` / `sync_github.sh`）。V2.3.3 增加 `references/agent-onboarding.md`（豆包/云电脑/第三方客户端接入提示词与三端限制）。V2.4：开场 5 秒钩子前置（铁律 13）＋场景模板库 new_scene.py（铁律 14）。V2.5：观感 QA 自动化 `qa_visual.py`（铁律 15）＋口播↔字幕↔画面三向数据一致性 `check_data_consistency.py`（铁律 16）。**V2.6：一键收尾 `run_all.py`（铁律 17）—— 一条命令自动完成「拉最新 skill → 重渲 → 合成（自动清尾帧缓存＋自动补下游转场）→ 封装封面首帧 → 三 QA → 推送 GitHub → 归档 01/06/07」；`render_scene.py` 自动合并 `scenes.js`；人不再需要记任何分步命令。** V2.6.1：`run_all.py` 修复「QA 验收汇总先写盘、再复制到交付 07」的时序（原顺序首次运行缺 `QA_验收汇总.json`）。 **V2.7：片尾 CTA 模板 `cta`（模板库第 7 类，片尾 end 场景：品牌收束＋本期资料卡＋「评论区回复『关键词』」呼吸按钮＋可选下期预告；`new_scene.py --type cta --register` 自动登记 type=end）；001 片尾 s14 改由模板生成（final_v10）。** **V2.8：专业术语 / 仪器 / 产品配图（铁律 18）—— 口播出现专业术语、仪器设备、产品品项时「一术语一张」配图：`term_assets.py scan` 扫字幕命中词库 → AI 出无字底图（仪器/产品只用官方授权图或机构实拍）→ `make_term_card.py` 脚本叠字出 1080×1920 术语卡（规范 `references/term-visual-spec.md`）→ `new_scene.py --type term`（模板库第 8 类）把图卡内嵌进工作台「左图右文」；`term_assets.py check` 交付前校验缺图/尺寸/实物类不得 AI 冒充/合规用语。**

## 目标
输入一条口播原片（李刚出镜），直接产出可发布的成套交付：成片（封面已写入第 1 帧）、封面 PNG、SRT、资料卡、视频号发布包、交付说明、模板副本。用户只提供视频时，自动完成其余一切；信息缺失时用最合理默认值推进并在交付说明里注明，不要停下来反复追问。**资料卡内容未给时，按本期主题自动起草一版（提示词＋测算表＋使用提醒），这是默认行为，不是例外。**

## 铁律（全程不可违反）
1. **不改人物**：五官、身材、服饰、声音特征不动；只做去重录/口误/长停顿 + 轻调色 + 响度归一。保留真人原声。
2. **数据全部模拟**：演示数据为模拟测算，与口播数字逐项一致；画面持续标注「模拟演示 · 非真实系统」/「SIMULATION · 模拟数据」；片尾与发布文案附声明。
3. **封面固定版式**：浅色产品摄影版式（见 `references/cover-and-publish-spec.md`），每期换空镜背景＋两行主标题＋期数；封面由 `embed_cover.py` 写成片第 1 帧，同时保留 PNG。
4. **每期必交视频号发布包**：标题（1 主推＋2 备选，≤20 字，主推与封面主标题一致）、描述（120–220 字）、话题标签 6–8 个（固定 `#AI重构医美`）、置顶评论、发布设置。不得省略。
5. **合规**：只谈经营与管理，不谈疗效、不做案例效果暗示；不暴露真实客户/机构数据。
6. **视觉 V2.1 医疗美学工作台**：每个 demo 场景顶栏必须显示「AI 经营工作台 ｜ 模块名 · 当前对象 ｜ ✦ AI 助手段位 ｜ SIMULATION」；模块与对象由 `ui/data.js` 的 `EP_MODULE='库存管理|玻尿酸 1ml'`、`EP_AI='库存分析助手'` 控制（`build_data.py --module "模块|对象" --ai "助手名"` 写入），换期只换这两个值；业务语境用真实医美角色（店长/咨询师/皮肤管理师）与具体品项 SKU（玻尿酸 1ml 等），全部标明模拟。品项随期更换，示例基线＝玻尿酸 1ml；换品项统一走 `rename_item.py`（铁律 10）。
7. **视觉 V2.2 动效规范**：① 字幕逐字点亮——每条字幕必须有 `ct[]` 字符级时间（`cap_timing.py` 由口播词级时间戳生成），已说出的字全亮、未说出的字 36% 暗显，彩色关键词点亮时带柔光；不得整句同时出现。② 场景转场——`compose.py` 默认在**类型变化**的边界（full↔demo、full→end）做 5 帧（0.167s）缓出溶解（上一场尾帧淡出叠在新场首帧上），demo→demo 保持硬切；不得用全片 xfade 压缩时长。
8. **资料卡自动起草**：李刚没给「本期带走」资料内容时**不追问**，按主题自动起草：①可直接复制的 AI 提示词 ②关键测算字段表（5–8 行，示例与本期模拟数据同口径）③提醒条＋领取关键词＋下期预告 → 写 `kit.json` 交 `make_kit.py` 出 04 PNG；关键词与 05 置顶评论一致；交付说明注明「资料卡按主题自动起草，可按实际口径替换」。规范见 `references/kit-card-spec.md`。
9. **交付后必须** `present_files` 成片及关键文件，并把本次工作写入工作区记忆。
10. **品项/术语替换标准化**：李刚说「把片中的 X 改成 Y」时不手改散落文本——统一走 `scripts/rename_item.py`：dry-run 看命中 → `--apply` 写入并输出「需重渲场景」（改 `ui/data.js` 顶栏＝全部 demo 场景重渲；改 `scenes_sX.js`＝仅 sX）→ 重渲 → `compose.py` → concat/封装 → `qa_check.py` → `--verify` 旧词零残留 → 更新 06 交付说明（MD5/大小/版本记录）→ 同步 `assets/example-001/`。SOP 见 `references/term-replacement.md`。
11. **skill 双向同步 GitHub（所有软件/所有机器同一规则）**：
    - **改完必推**：任何对本地 skill 的修改（不论谁改：WorkBuddy、其他 AI/软件、另一台机器）经确认后，立即 `bash $SK/scripts/sync_github.sh "本次改动说明"` 推送到 `yangfu20171212-hue/ai-restructure-video`；推送前 `git status --short` 核对只含本次改动，禁止把渲染产物、临时文件、密钥带进仓库。脚本会自动 fetch，若远端已有别处新提交则先 `pull --rebase` 再推（rebase 冲突需手工解决）。
    - **只改本地不推送 = 违规**：别处（包括下次的自己）会拿到旧版。
12. **开工前必须拉最新**：每次剪辑任务的第一步（流水线 Step 0）执行 `bash $SK/scripts/sync_pull.sh` —— 落后会自动快进并列出本次更新；输出非绿灯（exit 2 非 git 仓库 / exit 1 网络或冲突 / exit 3 本地领先待推 / exit 4 已分叉）必须按提示处理后再开工，**不得带着旧版 skill 剪辑**。交付说明（06）记录本次所用 `skill V<版本> @ <短 commit>`。（用 `run_all.py` 收尾时会自动执行这一步，无需另跑。）
13. **开场 5 秒钩子前置（V2.4，每期固化）**：`s0`（首个真人全屏）必须叠加 ①**主题问题卡**（两枚 chip：琥珀句＋薄荷句，与封面主标题同句/同义，0.35/0.55s 滑入，0.85s 出小字主张，3.98s 前淡出）＋ ②**身份条前置**（`李刚 ／ 品牌 创始人 ／ N 年医美行业`，0.15s 起左下显示，`s2` 自我介绍段仍保留）；文字带投影，不得遮脸/字幕；参考 `assets/example-001/scenes_full.js` 的 `scene_s0`。
14. **场景模板库优先（V2.4）**：新一期 demo 场景先用 `python3 $SK/scripts/new_scene.py --type chat|bars|table|calendar|kpi|steps|cta --id sX --data d.json --out ui/scenes_sX.js [--register]` 生成起点再微调，不要每期从零手写 15 个场景 JS；字段见 `references/scene-templates.md`。**片尾 CTA 卡固定用 `cta` 模板（V2.7：2~3 秒 end 场景，品牌收束＋本期资料＋「评论区回复『关键词』」呼吸按钮＋可选下期预告；关键词必须与 04 资料卡、05 置顶评论一致；没定下期主题就不填 `next`）。**
15. **观感 QA 自动化（V2.5，交付前必跑）**：`python3 $SK/scripts/qa_visual.py --video <成片> --scenes scene_frames.json --json qa_visual.json` 必须全 PASS：① 场景 JS 无报错 ② 文字不越界 1080×1920 ③ 不被容器裁切 ④ 同层文字不重叠（跨层整屏浮层不算）⑤ 正文最小字号 ≥13px @1080（14–17px 辅助标注仅统计）⑥ 字幕缩到 390px 宽后有效字号 ≥9px ⑦ 无黑帧 ⑧ 无 ≥2.5s 长静帧 ⑨ 输出手机宽度联系表 `qa/qa_visual_mobile.jpg`。任一 FAIL 先修再交付；联系表仍须人工扫一眼（机器只兜底，不替代观感）。改动场景后重跑。
16. **三向数据一致性（V2.5，交付前必跑）**：`python3 $SK/scripts/check_data_consistency.py --json qa_consistency.json` 必须 3 项全 PASS：① 口播数字都在字幕中 ② 字幕数字都来自口播（数字+量词归一化：两个=2个、四周=四周、50 %=50%）③ 演示场景末段可见的带量词数字，全部来自口播或已人工确认的白名单 `data_consistency_allow.json`
    - 首次/新增画面专有数字：`--write-allow` 生成候选 → **人工逐项复核**（如 6盒/18支/50% 这类剧情模拟细节）→ 保留 `data_consistency_allow.json` 随工程走并同步到 `assets/example-001/`。
    - 改任何数字（口播重录、字幕、场景、封面）必须三处同步改，否则校验 FAIL；画面把 56盒 改成 58盒 也会被白名单拦截。
17. **收尾全自动：一条命令 `run_all.py`（V2.6，取代手工逐条命令）**：从「改完场景/改完文案」到「交付成片」只跑这一条，**人不用记任何分步命令**：
    ```bash
    SK=~/.workbuddy/skills/ai-restructure-video
    # A. 重新合成（全量）+ 三 QA + 归档 + 推送 skill
    python3 "$SK/scripts/run_all.py" --build --audio final_audio_raw.wav --out final_v9.mp4 \
        --cover "<交付目录>/02_封面_xxx.png" --deliver "<交付目录>" --push "提交说明"
    # B. 改了某几个场景 JS（自动重建 scenes.js → 只重渲这几个 → 自动补合成下游转场 → 三 QA → 归档）
    python3 "$SK/scripts/run_all.py" --render s0,s1 --audio final_audio_raw.wav --out final_v9.mp4 --deliver "<交付目录>"
    # C. 已有成片只做三 QA + 归档
    python3 "$SK/scripts/run_all.py" --video final_v9.mp4 --cover "<交付目录>/02_封面_xxx.png" --deliver "<交付目录>"
    ```
    - 脚本内部顺序固定：① `sync_pull.sh` 拉最新 ② `render_scene.py` 自动合并 `ui/scenes.js`、重渲 ③ `compose.py` **自动删除重做场景的旧尾帧缓存**、**自动把下一场类型变化的场景一并重做**（转场落在下一场首帧），`--build` 或未指定 `--render` 时全量重合成 → concat → 混入音轨 → `embed_cover.py` 写封面第 1 帧 ④ 三 QA（`qa_report.json` / `qa_visual.json` / `qa_consistency.json`）**任一 FAIL 立即停止，不归档、不推送** ⑤ `--push` 有值时 `sync_github.sh` 推送 skill ⑥ `--deliver` 归档：覆盖 `01_成片_*.mp4`、自动更新 `06` 顶部参数表（大小/帧数/响度/时长）并追加构建记录、重打 `07` 的 skill zip、同步手机联系表与 `QA_验收汇总.json`；写 `qa/qa_summary.json`。
    - 退出码 0 才算完成；`qa/qa_summary.json` 是本次构建的唯一汇总凭据（含 MD5/字节/帧数/响度/skill 版本 commit/三 QA 结果）。
    - **禁止**在 `run_all.py` 已覆盖的环节（合成→封装→三 QA→归档）再手敲散命令；禁止在 QA 未过的情况下手工拷贝成片到交付目录。局部手工命令仅在调试单场景时使用，正式成片必须回到 `run_all.py`。
    - `--push` 仅在该轮任务明确要更新 GitHub 时使用（推送前默认先过三 QA）。skill 层面的改动确认后仍需推（铁律 11），推送由 `run_all.py --push` 或 `sync_github.sh` 二者其一执行，不要重复推送。
18. **专业术语 / 仪器 / 产品必配图（V2.8，让机制看得见）**：口播/字幕里出现**专业术语、仪器设备、产品品项**时，在分镜设计阶段一并做「一术语一张」配图，SOP 见 `references/term-visual-spec.md`：
    - **扫词**：`python3 $SK/scripts/term_assets.py scan --captions captions.json [--write-draft term_assets/terms.json]`（词库 `assets/term-library/terms.json`，没命中但确属专业词的往词库补条目）。
    - **分级配图（红线）**：`concept` / `material`（机制/材料）→ `image_gen` 出**无字**竖版示意插画 + `make_term_card.py` 脚本叠中文；`device` / `product` / `brand`（仪器/产品/品牌）→ **只能用厂商官方图、机构实拍或授权图**（`official_photo|self_photo|authorized_photo`，`credit` 写清来源），**严禁 AI 生成外观冒充**；拿不到授权图就不配这张，或改成 `concept` 标「非特定品牌示意」。解剖断面、真人前后对比不凭空生成。
    - **出卡**：`python3 $SK/scripts/make_term_card.py --spec term_assets/terms.json` → `term_assets/NN_术语.png`（1080×1920：顶部标签＋`**关键词**` 着色的主标题＋一句话口径＋底部合规声明「科普示意 · 非临床治疗图 · 不构成医疗建议」，实物图自动改「实物/官方图片 · 仅作科普展示」＋图源）。AI 图里**不写汉字**，文字一律脚本渲染；不得出现「永久/根治/最安全/零风险/100%/无副作用」等绝对化或承诺性用语。
    - **进成片**：讲到该术语的 2–4 秒用 `new_scene.py --type term` 模板生成 demo 场景（工作台内左 9:16 图卡＋右术语名/英文/一句话/≤3 条要点/合规角标，`img` 写相对 `ui/index.html` 的路径如 `../term_assets/01_xxx.png`）；同批卡片也可作图文素材、资料卡、置顶评论配图。
    - **不改变事实**：配图只是把口播里的机制画出来，不新增口播没有的结论/数字/疗效暗示；交付回复附「术语 → 配图」对应表并标明哪些是 AI 示意、哪些需补实拍。

## 输入判定
- 给了视频路径 → 直接开工。可选附加：主题词、期数 NNN、资料关键词（评论区回复什么）、资料内容。**资料内容未给 → 自动按主题起草（默认）；关键词未给 → 取口播里反复出现的那 2 个字。**
- 只给主题没给视频 → 告诉用户需要先录一条口播原片（竖屏 9:16，建议 2–3 分钟，一次录完），不要凭空生成数字人。
- 期数未给 → 从项目记忆/交付目录推断下一期（001 已完成）。主题未给 → 转写后提炼一句 ≤14 字主题。

## 工作区约定
- 工程目录：`~/Downloads/wb_work_<NNN>/`（首次复制：`cp -R $SK/assets/ui ./ui`、`cp $SK/assets/ring.png .`；`$SK=~/.workbuddy/skills/ai-restructure-video`）
- 交付目录：`.../workbuddy/<会话目录>/AI重构医美_<NNN>_<主题>/`，固定 01–07 七个条目（命名见 `references/pipeline-details.md` 末尾）。
- 全部脚本在 `$SK/scripts/`，参考文档在 `$SK/references/`，001 期实例在 `$SK/assets/example-001/`（场景 JS、字幕源、声音合成脚本、发布文案、交付说明，可直接当模板改）。
- 本机执行环境：所有脚本用 `~/.hermes/video-venv/bin/python` 跑（系统 python3 缺库），ffmpeg 用 `~/.local/bin/ffmpeg`；无真原片时怎么做测试样片、字体/模型/依赖怎么装，见 `references/hermes-host-env.md`。

## 十步流水线
| 步 | 动作 | 工具/产出 | 门控 |
|---|---|---|---|
| 0 | **先拉最新 skill**：`bash $SK/scripts/sync_pull.sh`（落后自动快进；exit≠0 先处理；`run_all.py` 收尾时也会自动再拉一次）；自检 `python3 $SK/scripts/check_env.py`；看片：`ffprobe` 记下时长/分辨率/帧率/音频 | — | env 全通过；竖屏 9:16 且人物居中；时长 ≤ 4 分钟 |
| 1 | 转写：`python3 $SK/scripts/transcribe.py "$SRC" --workdir .` | audio.json/words.txt | 有词级时间戳 |
| 2 | EDL：`suggest_edl.py --whisper audio_words.json --wav audio.wav` 出候选（重录/长停顿/首尾静音），人工复核后 `build_edl.py` → edl.json | candidates.json、edl.json | 重录段必须点中；TOTAL 比源短 4–8s，段数 10–15 |
| 3 | 人声：按 EDL 切 48k 原声（12ms 淡入出）→ EQ/压缩 → 两遍 loudnorm | voice_master.wav | 142s 左右，-15.5 LUFS |
| 4 | 母版：全片调色 → base_graded.mp4；按 EDL 帧号裁拼 → base_cut.mp4 | base_cut.mp4 | 帧数 = round(total×30) |
| 5 | 人脸跟踪：`swift scripts/track.swift` → face_track.json；`pip_extract.py --track` | pip_track.json | 缺失样本 ≤ 5% |
| 6 | 设计：`plan_scenes.py` 起草分镜 → 改定 scene_frames.json；写 captions（源时间→成片时间，无 ct）→ `cap_timing.py --captions --words audio_words.json --edl edl.json` 补逐字时间 ct[]；**术语配图（V2.8）**：`term_assets.py scan --captions captions.json` 扫出专业术语/仪器/产品 → 按 `references/term-visual-spec.md` 出无字底图 + `make_term_card.py` 出术语卡（仪器/产品只用官方授权图或实拍）→ 需要进画面的用 `new_scene.py --type term`；各场景 `ui/scenes_s*.js`（demo 场景优先 `new_scene.py --type …` 模板生成；片尾 end 场景用 `--type cta`）；`build_data.py --captions captions.json --scenes --module "模块|对象" --ai "助手"` 生成 ui/data.js；cat 各 scenes 拼 scenes.js | scene_frames.json、captions.json(带ct)、term_assets/（terms.json＋术语卡 PNG）、ui/data.js、scenes.js | build_data 无 ERROR/重叠；`term_assets.py check --dir .` PASS；`preview.py` 看关键帧（字幕逐字点亮、无溢出/遮挡、术语卡图能加载） |
| 7 | 渲染：`render_scene.py` 逐场景（全量或仅改动场景；**自动重建 `ui/scenes.js`**，不用再手工 cat 合并）→ `compose.py`（自动做类型变化边界的缓出转场、**自动清本轮旧尾帧缓存**、**自动补下一场转场场景**；`--no-trans` 可关）→ concat → video_track.mp4（或直接 `run_all.py` 一条命令做到 Step 10） | gfx/ seg/ | 帧数一致、帧时间戳均匀、转场边界抽帧无残留（且叠影中不得出现旧品项/旧文字） |
| 8 | 声音：写 `events.json`（音效事件表＋bed 参数）→ `make_audio.py --events events.json --voice voice_master.wav --out final_audio.wav` 出 sfx/bed/混音/两遍 loudnorm | events.json、sfx.wav、bed.wav、final_audio.wav | 成片响度 −15.4±0.6 LUFS，TP ≤ −1.0；sfx 峰值 ≤ 0.3 |
| 9 | 封面：ImageGen 出空镜 → `make_cover.py`；`make_srt.py` 出 SRT；按主题起草 `kit.json` → `make_kit.py` 出资料卡 | 02/03/04 | 封面文字位置误差 ≤ 6px；资料卡无溢出（`fs` 未触底 0.72） |
| 10 | 封装与交付：**首选一条命令** `run_all.py`（自动 合成→concat→mux→`embed_cover.py`→`qa_check.py` 13 项→`qa_visual.py` 9 项＋手机联系表→`check_data_consistency.py` 3 项→`--deliver` 归档 01/06/07→`--push` 推送 skill）；等价分步命令为 mux → `embed_cover.py` → 三 QA → 05/06/07 → present_files | 01–07 | `run_all.py` 退出码 0（三 QA 全 PASS＋归档完成） |

详细命令、代码片段、坑与解法：**开工前读 `references/pipeline-details.md`**。

## 分镜设计法（每期最重要的创作环节）
1. 先按口播逻辑切 12–16 个场景：可先跑 `python3 "$SK/scripts/plan_scenes.py" --captions captions.json --out-scenes scene_frames.draft.json --out-md storyboard.md` 拿自动草稿（按字幕停顿/转折/时长切场＋判 full/demo＋抽数字线索），再人工改定。`full`（真人全屏）与 `demo`（工作台演示＋PIP）交替：开头 3–5s、自我介绍、关键判断句、收束必须 `full`；真人全屏合计 24–30%。
2. 每个 `demo` 场景讲清一个业务动作，让观众看到完整过程：导入 → 计算 → 图表 → 核对 → 结论；最重要的是「老板发现 AI 漏了什么」（如 001：AI 只看出库表→少进 28 盒；补库存流水才知道缺货 14 天）。
3. 画面元素只用统一 UI 语言：`.stage` 工作台、`.stage-bar`、`.track` 进程、表格、柱状图、日历网格、决策树、循环图。动画用 `common.js` 的 `prog/eo/eio/back/rise/pop/cnt/vis`；数字用 `cnt()` 跳动；每个场景 2–3 个 Phase 用 `vis()` 切换。
4. 文字与口播严格对齐：标题 H1 随口播阶段切换；专业术语、数字（盒数/天数/百分比/人数）必须与口播和演示数据同一口径，全片一致。
5. 字幕：单行 ≤ 18 字，1.2–3.2s；关键词上色 `{y:暖黄}{t:蓝}{a:琥珀}{m:薄荷}{r:红}`；每条 b ≤ 下一场景起点；每条必须带 `ct[]`（cap_timing.py 自动生成，来自真实词级时间戳），渲染层按 ct 逐字点亮＋关键词柔光，未说到字暗显 36%。
6. 色彩语义固定：正常=薄荷绿、风险/缺货=琥珀橙、结论=暖黄、品牌强调=蒂芙尼蓝、负面=红。
7. 音效只卡业务动作（消息/点击/分析/数字/异常/确认/whoosh），关键反转或犹豫处留白；事件表写 `events.json`（`["msg",4.55]` / `["tick",8.68,{"f":880}]`），由 `make_audio.py` 合成。
8. **医美语境**：群聊/记录/台账里的角色写「店长 / 咨询师 / 皮肤管理师 / 前台」，品项写具体 SKU（如玻尿酸 1ml、术后修护套盒），表格与图表标题带品项；不出现真实客户名、医院名、疗效承诺。工作台顶栏的「模块 · 对象」全片一致（如 `库存管理|玻尿酸 1ml`）。
9. **术语/仪器/产品配图（V2.8，铁律 18）**：讲到「交联、PLLA 微球、成纤维细胞、玻尿酸酶、热玛吉、水光仪、嗨体」这类专业术语/仪器/产品时，别只放文字——给每个术语配一张图并尽量放进对应画面：机制类用 AI 无字示意插画 + `make_term_card.py` 叠字成 1080×1920 术语卡；仪器/产品/品牌只用官方授权图或机构实拍（不 AI 冒充实物）。进成片用 `new_scene.py --type term`（工作台内左图右文，约 2–4 秒），同批图卡也留作图文/资料卡素材。每期 `term_assets/terms.json` 留档，`term_assets.py check` PASS 才算完成。范例见 `references/term-visual-spec.md` 与 `assets/term-library/`。

## 资料卡起草法（04，未给内容时自动出）
1. 主题 → 三张表 → 算三个指标：从口播里挑出「要哪几张表、算什么」，提示词按「角色＋上传表清单＋3–4 步＋输出顺序＋可追溯」写，≤300 字。
2. 表格 5–8 行：`字段 / 怎么算 / 本期示例`，示例数字只用本期口播与演示里的模拟数据（口径一致），核心 2 行首列加 `*` 变暖黄。
3. 页脚：`评论区回复「关键词」领取可打印版 · 下期《AIxxx》见`；关键词=口播核心词 2 字，与 05 置顶评论一致；下期没把握就只留领取句。
4. 落地：写 `kit.json` → `python3 "$SK/scripts/make_kit.py" --spec kit.json --out 04_附赠资料_<资料名>.png`；看返回 `fs`（≥0.76 正常）并肉眼验收。
5. 交付说明与回复里注明：「资料卡为按主题自动起草，如与你实际口径不同，给关键词/字段我再替换重出一张」。

## 品项/术语替换（改片中文字，如「水光针头」→「玻尿酸」）
1. dry-run：`python3 "$SK/scripts/rename_item.py" --dir . --map "旧长串=>新长串" --map "旧词=>新词"`（长串在前）。
2. 写入：同命令加 `--apply`；脚本会打印「需重渲场景」与后续步骤。
3. 重渲：`printf 's1\ns3\n…' | xargs -P 5 -I{} python3 render_scene.py {}`（`gfx/<sid>/` 原位覆盖，不删目录）。
4. 合成封装：`compose.py`（转场自动带上）→ concat → `embed_cover.py` → `qa_check.py`；抽帧看改字后无溢出/换行。
5. 校验：`python3 "$SK/scripts/rename_item.py" --dir . --verify --old "旧词"` 必须 PASS。
6. 收尾：更新 06 交付说明（版本记录、MD5、字节数、大小），把改后的场景文件同步到 `assets/example-001/`，`sync_github.sh` 推送。

## 验收门控（全过才交付）
- **一键验收＋归档**：`python3 "$SK/scripts/run_all.py" --video <成片> --cover <封面> --deliver <交付目录>`（或 `--build` / `--render sX` 从合成开始跑）。脚本自动依次执行下列三条 QA，任一 FAIL 即停、不归档；全 PASS 才写 `01/06/07`，并把汇总写进 `qa/qa_summary.json`（MD5/字节/帧数/响度/帧数/skill 版本 commit/三 QA 结果）。
- 先跑 `qa_check.py`：规格/帧数/解码/faststart/响度/首帧=封面 13 项全 PASS（退出码 0）。
- 跑 `qa_visual.py`：9 项全 PASS（无 JS 报错/越界/裁切/同层重叠/小字/手机字幕字号/黑帧/长静帧/联系表）；打开 `qa/qa_visual_mobile.jpg` 人工扫一眼。
- 跑 `check_data_consistency.py`：3 项全 PASS（口播↔字幕双向、画面↔口播/白名单）；`data_consistency_allow.json` 只放画面专有模拟数字且经人工复核。
- `ffprobe`：1080×1920、30fps、H.264 High、AAC 48k 立体声、时长=scene 末帧/30+1/30。
- 帧数：成片 = 正片帧数 + 1（封面帧）；`ffmpeg -v error -i 成片 -f null -` 无输出；`moov` 前置。
- 首帧=封面（与 PNG 像素级接近）、第 2 帧=原成片第 1 帧。
- 响度 −15.4±0.5 LUFS、TP ≤ −1.0 dBFS、尾部自然淡出。
- 抽帧联系表（`qa_sheet.py`，至少 8 个点含每个场景边界）无黑帧、无字幕叠显、无元素溢出、PIP 不遮脸不遮字幕。
- 成片音轨再转写一遍（whisper）：口播完整、无重复段、无口误残留，片尾语正常。
- 04 资料卡：01 提示词 / 02 表格 / 提醒 / 页脚齐全，关键词与 05 置顶评论一致，`make_kit.py` 输出无 WARN、无字面 `*`、无截断。
- 字幕：每条 ct 长度=字符数（build_data WARN）；任意抽 3 帧，字幕呈现「前半亮、后半暗」；彩色关键词点亮带柔光。
- 转场：类型变化边界首 5 帧有淡出叠影、第 6 帧起干净；demo→demo 无叠影。
- 07 目录齐全；05 视频号包六项齐全；06 与实际一致（文件名、时长、大小）。
- 术语一致性：`rename_item.py --verify` 零残留（旧品项名全片不得再出现）。
- 术语配图（V2.8）：`python3 $SK/scripts/term_assets.py check --dir .` PASS（无 todo/缺图、1080×1920、无绝对化用语、仪器/产品/品牌未被 AI 图冒充、实物图有 credit）；`term` 场景抽帧确认配图加载正常、文字不越界；交付回复附「术语 → 配图」表。
- skill 版本：开工前 `sync_pull.sh` 绿灯（已是最新或已快进）；06 记录 `skill V<版本> @ <短 commit>`；本次若改了 skill，已 `sync_github.sh` 推送且 `git status` clean。

## 结束动作
1. `present_files`：成片、封面、附赠资料、05、06（按此顺序）。
2. 给用户的回复：结论先行；成片参数表；口播剪辑说明；分镜/视觉落地要点；视频号发布包要点；待确认项 ≤ 4 条。
3. 写入 `.workbuddy/memory/YYYY-MM-DD.md`（当天日志：本期期数、主题、时长/帧数、EDL 摘要、交付路径）与 `MEMORY.md`（如产生新规则/新期数状态）。

## 资源
- `scripts/`：run_all.py（V2.6 一键收尾：拉最新→渲染→合成→三 QA→推送→交付归档）、check_env.py、transcribe.py、suggest_edl.py、build_edl.py、track.swift、pip_extract.py、render_scene.py（V2.6 自动重建 scenes.js）、preview.py、plan_scenes.py、cap_timing.py、build_data.py、compose.py（V2.6 含转场＋自动清尾帧缓存/自动补下游转场）、audio_kit.py、make_audio.py、make_srt.py、qa_sheet.py、qa_check.py、make_cover.py、cover_template.html、make_kit.py、kit_template.html、embed_cover.py、rename_item.py（品项/术语替换＋残留校验＋重渲范围）、make_term_card.py（V2.8 术语/仪器/产品配图卡：无字底图＋脚本叠字 → 1080×1920 PNG，批量/单张）、term_assets.py（V2.8 术语配图清单：`scan` 扫字幕命中词库＋`check` 校验配图与合规）、new_scene.py（V2.4 场景模板生成器，V2.7 起含 cta 片尾模板，V2.8 起含 term 术语图卡模板：--list/--example/--register）、qa_visual.py（V2.5 观感 QA：排版/字号/黑帧/静帧/手机联系表）、check_data_consistency.py（V2.5 三向数字一致性校验）、sync_pull.sh（开工前拉最新 skill）、sync_github.sh（改后推送，自动 rebase 远端新提交）
- `assets/ui/`：style.css、common.js、app.js、index.html（工作台 UI 基座）；`assets/ring.png`（PIP 外环）
- `assets/scene-templates/`：V2.4 场景模板库（chat/bars/table/calendar/kpi/steps，V2.7 增 cta 片尾模板，V2.8 增 term 术语图卡模板，字段见 `references/scene-templates.md`）；`assets/term-library/`：V2.8 术语/仪器/产品配图词库 `terms.json`（30 条，含 aliases/category/visual/一句话口径）＋四大材料示例清单 `example-四大材料.terms.json`；`assets/example-001/`：001 期完整场景 JS（scenes_*.js）、data.js、captions_src.py、scene_frames.json、synth_audio.py、发布文案、交付说明、封面空镜、`consistency_allow_001.json`（画面专有数字白名单样本）
- `references/visual-spec-v2.md`（视觉 V2.1 医疗美学工作台/声音/节奏规范）、`references/term-visual-spec.md`（V2.8 术语/仪器/产品配图规范：何时配/三分法/版式/terms.json/命令/验收）、`references/cover-and-publish-spec.md`（封面版式＋视频号发布包规则＋标签池）、`references/kit-card-spec.md`（资料卡三段结构＋自动起草规则＋JSON 结构）、`references/episode-001-baseline.md`（001 实战基线）、`references/pipeline-details.md`（逐步命令与踩坑）、`references/term-replacement.md`（品项/术语替换 SOP）、`references/agent-onboarding.md`（豆包/第三方 AI 客户端接入与更新提示词）、`references/scene-templates.md`（场景模板库字段说明）、`README.md`、`CHANGELOG.md`
