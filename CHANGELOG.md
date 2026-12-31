# CHANGELOG

本项目遵循「每个成片验证过的改动才进基线」原则。版本号与 `SKILL.md` 头部一致。

## V2.8.1 — 2026-12-31（本机 Hermes 环境适配 + 扁平词表兼容）

### 修复
- `transcribe.py`：`python -m mlx_whisper` 报「is a package and cannot be directly executed」→ 改为优先 `import mlx_whisper` 走 Python API，缺包再退回命令行。
- `suggest_edl.py` / `cap_timing.py`：`load_words()` 增加扁平词表 `[{w,s,e}]`（`audio_words.json`）分支，不再报「没有读到词级时间戳」/ 逐字时间全部退回线性。
- `check_data_consistency.py`：`load_speech()` 支持扁平词表（原来口播数字统计为 0，误报「字幕里的数字都来自口播 多 N」）。

### 文档
- 新增 `references/hermes-host-env.md`：本机执行环境（`~/.hermes/video-venv` 专用环境、字体/模型/依赖安装、无真原片时怎么做测试样片、模板场景静止导致静帧的解法、推 GitHub 前置条件）。

### 验证
- 用 001 期文案合成的 41s 测试样片跑完整条流水线：转写 136 词 → EDL 2 段 40.76s → 母带 −15.5 LUFS → 底片 1223 帧 → 人脸跟踪 82 样本 0 缺失 → 6 场景（full/demo×3/end）→ 合成 1290 帧 → 封面/资料卡/字幕 → 三 QA 13+9+3 全 PASS（`qa/qa_summary.json`）。

## V2.8 — 2026-12-22（术语 / 仪器 / 产品配图：一术语一张，机制看得见）

### 新增
- `references/term-visual-spec.md`：术语/仪器/产品配图规范——何时配（concept/material/device/product/brand）、配图三分法（机制示意可 AI 无字插画＋脚本叠字；仪器/产品/品牌只用官方授权图或机构实拍，严禁 AI 冒充；解剖/真人对比不凭空生成）、1080×1920 卡片版式、`terms.json` 清单结构、4 步命令、`term` 场景模板字段、验收门控。
- `scripts/make_term_card.py`：术语卡生成器（批量 `--spec term_assets/terms.json` / 单张 `--bg --title --sub --out`）：自动裁 9:16、顶部/底部柔光白衬底、标签 pill、`**关键词**` 蒂芙尼绿着色、标题自适应 76→48px、副标题 33→29px 最多 3 行避孤字；按 `source_type` 自动切页脚（机制类「科普示意 · 非临床治疗图 · 不构成医疗建议」；实物类「实物/官方图片 · 仅作科普展示」＋图源）；macOS 思源黑体 / Linux Noto CJK 自动适配。
- `scripts/term_assets.py`：`scan` 按词库最长匹配扫字幕命中专业术语/仪器/产品（可 `--write-draft` 生成草稿清单）；`check` 交付前校验（无 todo、缺图、尺寸 1080×1920、绝对化/承诺性用语、仪器/产品/品牌不得用 AI 插画/图标冒充、实物图必须在 credit 写明来源）。
- `assets/term-library/terms.json`：30 条术语/仪器/产品词库（concept 9、material 5、device 7、brand 6、product 3；含 aliases、category、visual、一句话 `caption`、各 category 配图政策 `policy`）。附示例 `example-四大材料.terms.json`（四大材料 8 张）。
- `assets/scene-templates/term.js` + `scripts/new_scene.py --type term`：模板库第 8 类（demo）——工作台内「左图右文」术语图卡：左 330×587 的 9:16 配图卡，右 术语名/英文/一句话口径/≤3 条要点/底部合规角标（实物图显示图源）；时间全部场景内相对秒。
- SKILL.md 升 V2.8：新增铁律 18（术语/仪器/产品必配图）、分镜设计法第 9 条、Step 6 与验收门控/资源清单同步；frontmatter description 补「术语/仪器/产品配图」。

### 验证（2026-12-22，vm 环境）
- 以抖音「晒不黑」《玻尿酸胶原童颜针少女针的区别》口播术语为样：AI 出 8 张无字竖版机制插画 → `make_term_card.py` 出 8 张 1080×1920 术语卡（填充剂 vs 胶原刺激剂 / 玻尿酸交联 / 胶原蛋白 / 童颜针 PLLA / 少女针 PCL＋CMC / 微球 / 玻尿酸酶 / 成纤维细胞）→ `term_assets.py check` 8/8 PASS 0 警告。
- 负向测试：device（热玛吉）配 `ai_illustration` → FAIL；标题/副标题含「永久」「零风险」→ FAIL；缺图 → FAIL；brand（嗨体）`official_photo` 无 credit → FAIL。
- `term_assets.py scan` 合成字幕命中 8 个术语（含「玻尿酸酶」先于「玻尿酸」、PLLA/PCL 微球归并「微球」），`--write-draft` 生成 8 项草稿（status=todo，check 会拦）。
- `term` 场景模板在 Chromium（vm，1080×1920）实渲两帧：配图 naturalWidth=1080 加载正常，图/术语/口径/3 要点/合规角标全部在 stage 内，无 JS 报错、无越界；实物分支（`--source-type official_photo --credit`）页脚正确切换为「实物/官方图片…＋图源」。
- 已知：`term_assets.py check` 只校验清单与卡片文件，不替代 `qa_visual.py`；`term` 场景仍须随成片过三 QA。

## V2.7 — 2026-12-22（片尾 CTA 模板 cta：领取动作进画面，2 秒读完）

### 新增
- `assets/scene-templates/cta.js`：片尾 CTA 卡模板（`type=end` 整幅）——品牌头/期数角标、「用 AI 解决 100 个医美经营难题」主标题、本期资料卡、**「评论区回复『关键词』」呼吸按钮**（默认 1.05s 呼吸，`ctaPulse:0` 可关）、可选下期预告胶囊、署名；时间点全部场景内相对秒（默认 标题 0.06 / 资料卡 0.20 / CTA 0.30 / 预告 0.46 / 署名 0.52），资料卡与预告胶囊流式排布不重叠。
- `scripts/new_scene.py`：`--type cta` 支持（`--list` / `--print-example` / `--data` / `--register`）；`--register` 对 cta 自动写 `type:"end"`；下一步提示改为「render_scene 自动合并 scenes.js」，不再提示手工 cat。
- 文档：SKILL.md 铁律 14 / 十步流水线 Step 6 / 文件清单、README、references/scene-templates.md（新增 cta 字段表）、pipeline-details（模板库段）、visual-spec §12.2 同步。

### 001 应用（第八轮，最终成片 final_v10）
- `ui/scenes_s14.js` 由 `new_scene.py --type cta --id s14 --data s14_cta_data.json` 生成，`scenes_full.js` 中旧手写 `scene_s14` 移除；仅重渲 s14（68 帧）→ compose s14（自动带 s13→s14 5 帧转场）→ concat/mux/封面 → 三 QA。
- 对比旧 s14：CTA 按钮提前至场景 0.30s 出现并带呼吸高亮（可见时长由 ~1.9s → ~1.97s 且视觉更显性）；按钮字号 29→31px、说明 24→27px、署名 24→25px；CTA 卡整体上移贴合标题。
- 数据字段存工程 `s14_cta_data.json` 并入 `assets/example-001/`；001 未填 `next`（下期主题未定）。

## V2.6.1 — 2026-12-22（run_all 归档时序修复）

- 修复 `scripts/run_all.py`：`qa/qa_summary.json` 改为**先写盘，再复制**到交付 `07_*/QA_验收汇总.json`（V2.6 在写盘前复制，首次运行会缺这个文件）；`--deliver` 归档时 07 的 `QA_验收汇总.json` 现可稳定生成。
- 同步：`assets/example-001/06_交付说明` 补 3.6 节（V2.6 记录与 final_v9 参数）；`references/episode-001-baseline.md` 追加第七轮记录；`references/pipeline-details.md` 踩坑补「两次合成帧哈希不一致」的已知现象说明。
- 001 归档补录：交付 07 补 `QA_验收汇总.json`、重打 skill zip 为 V2.6.1。

## V2.6 — 2026-12-22（一键收尾 run_all.py：人不用再记分步命令）

### 新增
- `scripts/run_all.py`：一条命令按固定顺序自动完成——① `sync_pull.sh` 拉最新 ② 重建 `ui/scenes.js`、（可选 `--render`）重渲场景 ③ 合成（全量 `--build`/`--compose all`，或仅受影响场景）→ concat → 混入音轨 → `embed_cover.py` 写封面首帧（`--out` 指定成片名）④ 三 QA（`qa_report.json` / `qa_visual.json` / `qa_consistency.json`，任一 FAIL 退出码 1、不归档不推送）⑤ `--push` 推送 skill（`sync_github.sh`）⑥ `--deliver` 归档：覆盖 `01_成片_*.mp4`、更新 `06` 顶部参数（大小/帧数/响度/时长）并追加自动构建记录、重打 `07` 的 skill zip、同步手机联系表与 `QA_验收汇总.json` ⑦ 写 `qa/qa_summary.json`（MD5/字节/帧数/响度/skill 版本 commit/三 QA 结果）。
- 模式：`--build`（全量重合成）/ `--render s0,s1`（自动重建 scenes.js → 重渲 → 自动补合成下游转场）/ `--video`（已有成片只做三 QA + 归档）；`--skip-pull` `--skip-qa` `--verbose-qa` `--jobs` 可选。

### 修复（以前靠人记的隐性坑）
- `compose.py`：重建场景后**自动删除** `seg/clean/_last_<sid>.png` 尾帧缓存（不再需要手工清缓存）；局部重做时**自动把「类型变化的下一场」加入重做**（转场落在下一场首帧，打印 `自动补做转场场景: sX`），不再出现「改了 s0 只 compose s0 → s0→s1 转场还是旧画面」。
- `render_scene.py`：渲染前**自动合并** `ui/scenes_full.js + ui/scenes_s*.js → ui/scenes.js`（结果有变化才写），改完场景 JS 直接重渲即生效，不再因忘记合并而渲染旧场景。
- 文档明确：工程目录里早期拷贝的旧版 `compose.py` 等脚本副本不要再用，一律调 `$SK/scripts/`。

### 规范
- SKILL.md 升 V2.6：新增铁律 17（收尾全自动 `run_all.py`，禁止在已覆盖环节手敲散命令/未过 QA 手工拷成片）、铁律 12 注明 `run_all` 自动 pull；Step 0/7/10 与验收门控改为「`run_all.py` 退出码 0」；README / pipeline-details（Step 13.0 一键、13.1 分步、踩坑 3 条）同步。
- `references/agent-onboarding.md`：第三方 AI 客户端提示词加「出成片/收尾用 run_all.py」一条命令；三端限制表更新。

### 验证（001 最终成片 final_v9）
- 用 `run_all.py --build --audio final_audio_raw.wav --out final_v9.mp4 --deliver ... --push ...` 实际跑通（总耗时 290s，全量重合成 15 段含 9 处转场，15/15 成功）：三 QA 全 PASS（13＋9＋3）→ 归档 01/06/07 → skill 推送 `2191251`。
- final_v9：154,898,522 字节｜MD5 `f185c6821e8c44690d34699d234df3df`｜4339 帧｜144.652s｜−15.4 LUFS / TP −1.2 dBFS｜首帧=封面（平均绝对差 2.35/255）；`qa_visual`：60 采样 / 2,849 文本元素 / 越界 0 / 裁切 0 / 同层重叠 0 / 正文最小 14px / 字幕手机 17.0px / 无黑帧 / 无 ≥2.5s 长静帧；`check_data_consistency`：口播 29=字幕 29，18 项白名单。
- 已知现象（非脚本逻辑错误，如实记录）：ffmpeg 8.1 的 `-ss` seek ＋ PNG 序列 overlay 在并发/高负载下偶发多/少走 1~3 帧（33~100ms 口型级差，三 QA 全过、肉眼不可辨）。**不要用两次成片的解码帧哈希是否一致来判断有没有 bug，交付以三 QA 为准。**

## V2.5 — 2026-12-22（观感 QA 自动化 + 三向数据一致性）

### 新增
- `scripts/qa_visual.py`：观感自动验收 9 项——场景 JS 报错、文字越出 1080×1920、被容器裁切、同层文字重叠（跨层整屏浮层不算）、正文最小字号（<13px FAIL；<18px 辅助标注仅统计）、字幕缩到 390px 宽后有效字号、黑帧（blackdetect）、≥2.5s 长静帧（freezedetect -55dB）、手机宽度联系表 `qa/qa_visual_mobile.jpg`。
- `scripts/check_data_consistency.py`：数字+量词归一化（两个=2个、四周=四周、50 %=50%、两张=2张）后做口播↔字幕双向严格比对；演示场景末段可见文字里的带量词数字逐个对照口播，未命中者必须列入人工确认的白名单 `data_consistency_allow.json`，画面改数即 FAIL；`--write-allow` 生成待复核清单。

### 规范
- SKILL.md 新增铁律 15（观感 QA 必跑）/16（三向数据一致性必跑）；Step 10 与验收门控改为「qa_check + qa_visual + check_data_consistency」三关；README/流水线文档同步。

### 验证（001 / final_v8）
- `qa_visual.py`：15 场景 × 4 时刻 = 60 次采样、3,241 个可见文本元素，越界 0 / 裁切 0 / 同层重叠 0 / 正文最小 14px / 字幕手机 17.0px / 无黑帧 / 无 ≥2.5s 静帧 → 9 项 PASS（辅助小字 353 处为设计允许的页眉/角标，仅统计）。
- `check_data_consistency.py`：口播 29 个数字 = 字幕 29 个（双向 0 差）；10 个演示场景 18 个画面专有数字（6盒/18支/7盒/5人/26条/50%/51盒 等）人工复核进白名单 → 3 项 PASS。
- 负向测试：字幕 56盒→58盒 → 双向 FAIL；场景「上月 56 盒」→58 盒 → 画面 FAIL（58盒 未在白名单）；字幕缩小到 10px 且左移 → 越界 + 最小字号 + 手机字号 3 项 FAIL。

## V2.4 — 2026-12-22（001 开场钩子前置 + 场景模板库）

### 001 基线（视觉，第五轮）
- `s0`（0–4.2s）新增开场钩子：主题问题双卡（与封面同句「店里都缺货了」/「还要少进货？」＋小字主张）＋身份条 0.15s 前置（s2 自我介绍段仍保留），文字带投影。
- 仅重渲 s0（126 帧）→ 清 `seg/clean/_last_s0.png` → `compose.py s0 s1` → concat+封面首帧 → final_v8：154,847,591 字节 / MD5 `4820ab0a653ec226e026425b50c9f7a7` / 4339 帧 / 144.652s；qa_check 13 项 PASS；对比图 `10_开场钩子前置对比_V2.3_vs_V2.4.jpg`。

### 工具（场景模板库）
- 新增 `scripts/new_scene.py`：`--list / --print-example / --type / --id / --data(或 --example) / --fa --fb --frames / --scenes / --out / --register`；自动注入 `t0/dur`（数据里时间均为场景内相对秒）；`--register` 追加 scene_frames.json 并在 app.js 登记 case。
- 新增 `assets/scene-templates/`：`chat`（群聊+AI 分析）、`bars`（柱状对比+结论卡）、`table`（数据表+高亮行+合计）、`calendar`（月历状态网格）、`kpi`（数字卡组+结论条）、`steps`（步骤清单+结论条）。
- 文档：新增 `references/scene-templates.md`；SKILL.md 新增铁律 13（开场钩子前置）/14（模板库优先）；visual-spec 增 §12；pipeline-details 增模板库用法；001 baseline 更新。

### 验证
- 6 类模板用内置样例各生成 300 帧场景，从 /tmp 副本用 playwright 逐类渲染一帧检查通过；预览拼图见交付 07 `场景模板库_六类预览.jpg`。

## V2.3.3 — 2026-12-22（第三方 AI 客户端接入提示词）

- 新增 `references/agent-onboarding.md`：给豆包（本机/Mac mini/云电脑）与其他 AI 客户端的三段可复制提示词（A 首次安装、B 每次开工前拉最新、C 改后推送），以及三端能力差异表（云电脑 Linux 不能跑 macOS 专属渲染链、只能改文案/脚本；无法执行命令的客户端退路）。
- README「其他软件如何调用」加指引；SKILL.md 版本头同步。

## V2.3.2 — 2026-12-22（开工先拉最新 + 改后必推：多软件协同规范）

### 新增
- `scripts/sync_pull.sh`：开工前拉取 GitHub 最新 skill。落后自动 `pull --ff-only --autostash` 快进并列出本次更新；本地有未提交改动先列出提醒；本地领先 exit 3（先推）、分叉 exit 4（先 rebase）、非 git 仓库 exit 2、网络失败 exit 1。
- `scripts/sync_github.sh`：改写为「push 前自动 fetch，远端有新提交先 `pull --rebase` 再推」，避免其他软件先推后本机 push 被拒；working tree clean 时也报告远端状态。

### 规范变更（SKILL.md）
- 铁律 11 改写为双向同步：改完必推（任何软件/任何机器）、只改本地不推送=违规。
- 新增铁律 12：开工前必须 `sync_pull.sh`，非绿灯先处理再开工，不得带旧版剪辑；06 记录 `skill V<版本> @ <短 commit>`。
- Step 0 加入 `sync_pull.sh`；验收门控加「skill 版本」一项。

### 验证（临时 clone 上）
- 落后 1 个提交 → 自动快进并列更新 ✅
- 落后 + 本地 dirty → autostash 快进，dirty 保留 ✅
- 本地领先 1 个提交 → 提示 + exit 3 ✅

## V2.3.1 — 2026-12-22（其他软件 / 其他机器调用兼容修复）

### 修复
- `make_cover.py` / `make_kit.py`：模板里写死的 `file:///Users/apple/Library/Fonts/` 改为运行时解析本机字体目录（`~/Library/Fonts` → `/Library/Fonts` → `assets/fonts` → `/System/Library/Fonts`），换机器/换用户不用改模板；本机渲染封面与交付 02 逐像素一致。
- `rename_item.py --verify`：`--dir` 扫不到任何工程文件时不再假 PASS，改为 WARN + exit 2（防误指空目录/skill 目录）。
- `references/pipeline-details.md`：示例代码中的绝对路径改为 `os.path.join(SK,'scripts/build_edl.py')`。

### 验证（从 GitHub 全新 clone 模拟另一台机器）
- `git clone` 到 `/tmp` → `check_env.py` 17 项全绿（从非仓库 cwd 调用）。
- 从 `/tmp` 调用 clone 内 `make_cover.py` / `make_kit.py` 渲染 1080×1920 成功（字体正常、无缺字）；封面与交付 02 PIXEL-IDENTICAL。
- `rename_item.py --verify`：空目录 exit 2 WARN、clone 目录（无 ui/）exit 2 WARN、真实工程目录 exit 0 PASS（扫描 13 文件）。

## V2.3 — 2026-12-22（001 期品项改名 + 标准化 + GitHub 托管）

### 基线变更
- 001 期品项：`水光针头 9pin` → **`玻尿酸 1ml`**（画面文字层；口播原声未说品项名，音轨零改动）。
  - 顶栏 `EP_MODULE='库存管理|玻尿酸 1ml'`；`EP_AI='库存分析助手'`（9 个 demo 场景全量重渲）
  - 群聊：「姐，玻尿酸只剩 6 盒了」「周六还有 18 支玻尿酸」；导入 pill「模拟数据 · 玻尿酸 1ml · 连续两个月」；品项卡「玻尿酸（1ml · 1 支装）」＋图标「玻」；表头「玻尿酸 · 9 月」；日历副标题「· 玻尿酸 · 28 天」
  - 单位保留「盒」（与口播「56 盒 / 28 盒」一致，音字不矛盾）
- 交付：`01_成片` 替换为 v7（9 demo 场景重渲 → compose → concat → 封面首帧封装 → `qa_check.py` 13 项 PASS）；06 交付说明新增 V2.3 记录并更新 MD5/大小。

### 工具
- 新增 `scripts/rename_item.py`：品项/术语全局替换（dry-run/apply）、旧词残留校验（`--verify`）、自动计算需重渲场景（改 `data.js` → 全部 demo 场景；改 `scenes_sX.js` → 仅 sX）。
- 新增 `scripts/sync_github.sh`：skill 更新后一键 commit+push 到 GitHub（`yangfu20171212-hue/ai-restructure-video`）。
- 新增 `references/term-replacement.md`：改名 SOP（先确认口播是否提到 → 单位以口播为准 → 替换/重渲/合成/校验/同步 → 踩坑表）。

### 文档
- `SKILL.md`：新增铁律 10（品项替换标准化）、11（skill 变更必须实时同步 GitHub）；修复两处误写入的字面 `\n`；新增「品项/术语替换」章节与验收项「术语一致性」。
- 全部参考文档示例值更新为玻尿酸 1ml；`assets/example-001/` 同步为玻尿酸版场景与交付说明。
- 新增 `README.md`（仓库首页：定位/目录/快速开始/其他软件调用/GitHub 同步规则）、`.gitignore`。
- 仓库初始化并推送到 GitHub，作为「固定标准」的唯一真源。

## V2.2 — 2026-12-22（001 期动效升级）
- 字幕**逐字点亮**：`cap_timing.py` 由 whisper 词级时间戳生成 76 条 `ct[]`（0 条退回线性）；`common.js` 的 `capTokens/capLit/capHTML` 逐字渲染——未说到的字 36% 暗显、说到即亮（0.09s）、彩色关键词亮起带 16px 柔光、尾字在 `b−0.12` 前全亮。
- 场景**缓出溶解转场**：`compose.py` 的 `apply_trans()` 对 9 处类型变化边界（full↔demo、full→end）做 5 帧 `(1−u)²` 淡出叠层（`geq` 逐帧 alpha）；5 处 demo→demo 保持硬切；`seg/clean/` 存原始段防重复叠加；`--no-trans` / `--trans N` 可调。
- 新增 `scripts/plan_scenes.py`：按字幕停顿/转折/时长自动起草分镜（001 上 18 场草稿 demo 74% / full 24%）。
- 001：全量重渲 15 场景 → compose → concat → 封装 → `qa_check.py` 13 项 PASS；新增 09 动效对比图。

## V2.1 — 2026-12-22（001 期视觉精修）
- 「医疗美学工作台」视觉：顶栏 `AI 经营工作台 ｜ 模块 · 对象 ｜ ✦ AI 助手 ｜ SIMULATION`（`EP_MODULE/EP_AI` 来自 `data.js`）、舞台内发光、进程条薄荷 ✓ 完成态、店长/咨询师双角色群聊、SKU 语境、8 月日历副标题修正。
- 新增 `scripts/build_data.py`（含 ct 长度校验、`--module/--ai` 写入）与 `scripts/check_env.py`、`scripts/suggest_edl.py`、`scripts/audio_kit.py`、`scripts/make_audio.py`、`scripts/qa_check.py`（13 项）。
- 001：9 个 demo 场景重渲；`qa_check.py` 13 项 PASS；新增 08 视觉对比图。

## V2.0 — 2026-12-22（首版固化）
- 端到端流水线：转写 → 自动 EDL 建议 → 人声母带 → 调色裁剪 → 人脸跟踪 PIP → HTML/CSS 逐帧 Playwright 渲染 → ffmpeg 合成 → 原创合成音效（事件表）→ 浅色产品摄影封面并写入成片第 1 帧 → 视频号发布包 → 资料卡自动起草 → 13 项机器验收 → 01–07 交付。
- 001 期《医美备货》成套交付 + `assets/example-001/` 基线；skill 目录化（scripts/assets/references）。
