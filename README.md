# ai-restructure-video

《AI重构医美》栏目的**口播原片 → 可发布成片**端到端流水线（WorkBuddy Skill / 纯本地 CLI）。

> 版本 **V2.8**（2026-12-22）｜维护：李刚（yangfu20171212-hue）｜变更见 [CHANGELOG.md](CHANGELOG.md)

输入一条李刚出镜的竖屏口播原片（.mov/.mp4），输出成套交付：成片（封面写入第 1 帧）、封面 PNG、SRT、附赠资料卡、视频号发布包、交付说明、模板副本。

## 能力一览

| 环节 | 做什么 |
|---|---|
| 剪辑 | whisper 词级转写 → 自动建议重录/长停顿/首尾静音 → EDL 去口误 → 保留真人原声 + 响度归一（−15.4 LUFS） |
| 视觉 | 9:16 1080×1920 / 30fps；真人全屏 ~24% + 「AI 经营工作台」演示 ~74%（顶栏 `模块 · 对象 ｜ ✦ AI 助手 ｜ SIMULATION`）+ 片尾；右下**人脸跟踪圆形画中画**（Vision 逐帧跟踪） |
| 动效 | 字幕**逐字点亮**（词级时间戳 → `ct[]`，未说到 36% 暗显、彩色词柔光）；**类型变化边界 5 帧缓出溶解转场**；数字滚动/弹入/柱状图/日历展开 |
| 声音 | 原创合成音效（事件表驱动：消息/点击/分析/数字/异常/确认/whoosh）+ D 调氛围铺底，无版权素材 |
| 封面 | 浅色产品摄影版式（固定版式：系列名 + 期数金线 + 两行大标题），自动写入成片第 1 帧，另出 PNG |
| 发布 | 视频号发布包：标题 3 选 1（≤20 字）、描述 120–220 字、6–8 个标签（固定 `#AI重构医美`）、置顶评论、发布设置 |
| 资料卡 | 李刚没给资料内容时**按主题自动起草**（提示词 + 测算字段表 + 提醒 + 领取关键词），出 04 PNG |
| 片尾 CTA | `new_scene.py --type cta` 生成 2~3 秒片尾卡：品牌收束＋本期资料卡＋「评论区回复『关键词』」呼吸按钮（可选下期预告），关键词与 04 资料卡 / 05 置顶评论同源 |
| 术语配图（V2.8） | 口播出现**专业术语 / 仪器 / 产品**时「一术语一张」：`term_assets.py scan` 扫字幕命中 30 条词库 → AI 出无字机制示意插画（仪器/产品/品牌只用官方授权图或机构实拍，绝不 AI 冒充）→ `make_term_card.py` 脚本叠字出 1080×1920 术语卡（蒂芙尼蓝、关键词着色、合规声明）→ `new_scene.py --type term` 工作台内「左图右文」术语图卡场景；`term_assets.py check` 交付前校验缺图/尺寸/实物合规 |
| 验收 | `qa_check.py` 13 项机器验收（规格/帧数/解码/faststart/响度/首帧=封面等）+ `qa_visual.py` 观感验收（越界/裁切/重叠/最小字号/黑帧/静帧/390px 手机联系表）+ `check_data_consistency.py` 口播↔字幕↔画面三向数字一致性 + 术语一致性校验 |
| 一键收尾 | `run_all.py`（V2.6）：一条命令自动完成「拉最新 skill → 重建 scenes.js → 重渲 → 合成（自动清尾帧缓存/补下游转场）→ concat+mux+封面首帧 → 三 QA → 推送 GitHub → 归档 01/06/07」；任一 QA FAIL 即停不交付 |

## 目录结构

```
ai-restructure-video/
├── SKILL.md                     # 唯一规范入口：铁律、十步流水线、分镜设计法、验收门控（agent 先读它）
├── README.md / CHANGELOG.md
├── scripts/                     # 可独立 CLI 调用的脚本
│   ├── check_env.py  transcribe.py  suggest_edl.py  build_edl.py  track.swift  pip_extract.py
│   ├── plan_scenes.py  cap_timing.py  build_data.py  render_scene.py  preview.py
│   ├── compose.py  audio_kit.py  make_audio.py  make_srt.py  qa_sheet.py  qa_check.py
│   ├── make_cover.py  cover_template.html  make_kit.py  kit_template.html  embed_cover.py
│   ├── rename_item.py           # 品项/术语替换 + 残留校验 + 重渲范围
│   ├── new_scene.py             # V2.4 场景模板生成器（chat/bars/table/calendar/kpi/steps/cta/term）
│   ├── make_term_card.py        # V2.8 术语/仪器/产品配图卡：无字底图＋脚本叠字 → 1080×1920 PNG
│   ├── term_assets.py           # V2.8 术语配图清单：scan 扫字幕命中词库 / check 校验配图与合规
│   ├── qa_visual.py             # V2.5 观感 QA：排版/字号/重叠/黑帧/静帧/手机联系表
│   ├── check_data_consistency.py# V2.5 口播↔字幕↔画面三向数字一致性
│   ├── run_all.py               # V2.6 一键收尾：同步→重渲→合成→三 QA→推送→归档（只需记这一条）
│   ├── sync_pull.sh             # 开工前拉最新 skill
│   └── sync_github.sh           # 变更后推送到本仓库
├── assets/
│   ├── scene-templates/         # V2.4 场景模板库（8 类：chat/bars/table/calendar/kpi/steps/cta/term）＋字段说明 references/scene-templates.md
│   ├── term-library/            # V2.8 术语/仪器/产品词库 terms.json（30 条）＋示例清单
│   ├── ui/                      # 工作台 UI 基座（style.css / common.js / app.js / index.html）
│   ├── ring.png                 # PIP 外环
│   └── example-001/             # 001 期完整基线（玻尿酸版）：15 场景 JS、data.js、captions、events、kit、05/06
└── references/
    ├── visual-spec-v2.md        # 视觉/声音/节奏规范（V2.0 + V2.1 + V2.2）
    ├── pipeline-details.md      # 逐步命令、代码片段、踩坑表
    ├── cover-and-publish-spec.md# 封面版式 + 视频号发布包 + 标签池
    ├── kit-card-spec.md         # 资料卡三段结构 + 自动起草规则
    ├── term-replacement.md      # 品项/术语替换 SOP
    ├── term-visual-spec.md      # V2.8 术语/仪器/产品配图规范（何时配/三分法/版式/terms.json/验收）
    └── episode-001-baseline.md  # 001 实战基线（参数、EDL、分镜帧表）
```

## 快速开始

```bash
# 1) 安装到 WorkBuddy skill 目录（其他设备/软件调用同一份）
git clone https://github.com/yangfu20171212-hue/ai-restructure-video.git \
  ~/.workbuddy/skills/ai-restructure-video

# 2) 环境自检（ffmpeg / Python 包 / Playwright Chrome / whisper / 字体）
python3 ~/.workbuddy/skills/ai-restructure-video/scripts/check_env.py

# 3) 交给 WorkBuddy：把口播原片路径发过去（触发「做一期AI重构医美 / 给我完整成片」），
#    按 SKILL.md 十步流水线自动出 01–07 交付。
```

### 其他软件 / 脚本如何调用

- **一键收尾（V2.6，首选）**：`python3 scripts/run_all.py --build --audio final_audio_raw.wav --out final_v9.mp4 --cover <封面png> --deliver <交付目录> [--push "说明"]` —— 自动同步 skill、合成封装、跑完三 QA（FAIL 即停）、归档 01/06/07、可选推送 GitHub；`--render s0,s1` 自动重建 `scenes.js` 并重渲重合成；`--video <成片>` 只做三 QA + 归档。详见 SKILL.md 铁律 17 与 `references/pipeline-details.md` Step 13.0。
- **开工前先拉最新（必做）**：`bash scripts/sync_pull.sh` —— 落后自动快进并列出更新；exit 0 才开工；exit 3=本地领先先推、exit 4=分叉先 `git pull --rebase`、exit 1=网络/冲突。
- **改完必须推（必做）**：`bash scripts/sync_github.sh "说明"` —— 任何软件/任何机器改了 skill 都要推回 GitHub（只改本地不推送 = 违规）；推送前自动 fetch，远端有新提交则先 `pull --rebase` 再推。
- **豆包 / 云电脑 / 第三方 AI 客户端**：见 [`references/agent-onboarding.md`](references/agent-onboarding.md)（含可直接复制的「首次安装 / 每次开工前 / 改后推送」三段提示词与三端限制）。
- **规范入口**：`SKILL.md`（agent 读它执行全流程）+ `references/*`。
- **脚本级调用**：`scripts/*.py` 均为独立 CLI，按 `references/pipeline-details.md` 的命令顺序串起来即可（无 WorkBuddy 依赖，只需 Python3 + ffmpeg + Chrome + Swift）。
- **基线复用**：新一期从 `assets/example-001/` 复制场景 JS 改业务内容；`assets/ui/` 为各期共用外壳。
- **改词不改剪**：`scripts/rename_item.py` 统一替换片中品项/术语，并给出需重渲场景。
- **术语配图**：`python3 scripts/term_assets.py scan --captions captions.json` → 出图 → `python3 scripts/make_term_card.py --spec term_assets/terms.json` → `python3 scripts/new_scene.py --type term …` → `python3 scripts/term_assets.py check --dir .`；规范见 `references/term-visual-spec.md`。
- **字体路径自动适配**：`cover_template.html` / `kit_template.html` 里的思源黑体引用在运行时由 `make_cover.py` / `make_kit.py` 自动替换为本机字体目录（`~/Library/Fonts` → `/Library/Fonts` → `assets/fonts`），换机器不用改模板。
- **校验防呆**：`rename_item.py --verify` 在 `--dir` 扫不到工程文件（空目录/误指 skill 目录）时输出 WARN 并以 exit 2 退出，不会假 PASS。

## 固定标准（每次改动必须遵守）

1. `SKILL.md` 铁律 1–18 全程不可违反（不改人物/数据模拟/封面版式/发布包/合规/工作台顶栏/逐字字幕+转场/资料卡自动起草/present_files/品项替换标准化/GitHub 双向同步/开场钩子/模板库/观感 QA/三向数据一致性/收尾全自动 `run_all.py`/术语·仪器·产品必配图）。
2. 验收门控全过才交付：一条命令 `run_all.py` 退出码 0（`qa_check.py` 13 项 PASS + `qa_visual.py` 9 项 PASS + `check_data_consistency.py` 3 项 PASS 并自动归档）+ 抽帧复核 + `rename_item.py --verify` 零残留 + `term_assets.py check` PASS。
3. **双向同步**：每次开工先 `bash scripts/sync_pull.sh` 拉最新；任何确认后的本地改动立即 `bash scripts/sync_github.sh "说明"` 推回本仓库（其他软件/其他机器同规则）；推送前 `git status --short` 只应含本次改动。
4. 版本号、`CHANGELOG.md`、`assets/example-001/` 基线三者同步更新。

## License

内部项目，仅供李刚（漾肤/焰雨）团队使用。
