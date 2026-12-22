# 给豆包等第三方 AI 客户端的接入与更新提示词

任何 AI（豆包本机客户端 / Mac mini 上的豆包 / 豆包云电脑 / 其他软件）都用同一份 GitHub 仓库：

- 仓库：`https://github.com/yangfu20171212-hue/ai-restructure-video`（公开，main）
- 本机安装路径（三端统一）：`~/.workbuddy/skills/ai-restructure-video`
- 规范入口：`SKILL.md`（唯一规范）＋ `references/`

## 四条规则（与 SKILL.md 铁律 11/12/17 一致）

1. **开工前必拉**：`bash scripts/sync_pull.sh` —— 落后自动快进并列出更新；exit 0 才开工。
2. **改完必推**：`bash scripts/sync_github.sh "说明"`（或 `run_all.py ... --push "说明"`）—— 任何软件/任何机器改了 skill 都要推回 GitHub；推送前会自动 rebase 远端新提交（冲突会报错要求手工解决）。**只改本地不推 = 违规**。
3. **汇报版本**：每次开工先报「skill 版本（SKILL.md 头部）+ `git log -1 --oneline`」。
4. **收尾只记一条命令**：出成片/重合成/跑 QA/归档交付，一律 `python3 ~/.workbuddy/skills/ai-restructure-video/scripts/run_all.py ...`（V2.6，内部自动完成 拉最新→重渲→合成→封装→三 QA→推送→归档，任一 QA FAIL 即停）。**不要背/不要手敲** `compose.py`、`embed_cover.py`、`qa_check.py`、`qa_visual.py`、`check_data_consistency.py` 那些分步命令；只有调试单个场景时才用分步命令。

## 提示词 A · 首次安装 / 接入（贴给豆包一次）

```
你是我的《AI重构医美》视频剪辑助手。请按下面步骤接入官方剪辑技能（唯一规范）：

1) 安装或更新到最新：
   if [ -d ~/.workbuddy/skills/ai-restructure-video/.git ]; then
     bash ~/.workbuddy/skills/ai-restructure-video/scripts/sync_pull.sh
   else
     mkdir -p ~/.workbuddy/skills && git clone https://github.com/yangfu20171212-hue/ai-restructure-video.git ~/.workbuddy/skills/ai-restructure-video
   fi

2) 环境自检：python3 ~/.workbuddy/skills/ai-restructure-video/scripts/check_env.py
   （缺什么先告诉我，我同意后再安装；不要自行改动系统环境）

3) 读完 ~/.workbuddy/skills/ai-restructure-video/SKILL.md 与 references/ 后，把 SKILL.md 当作唯一规范。

4) 最后向我汇报三件事：
   - skill 版本（SKILL.md 开头 Vx.y.z 那行）
   - 当前 commit：git -C ~/.workbuddy/skills/ai-restructure-video log -1 --oneline
   - check_env 是否「全部就绪」

如果你当前不能执行终端命令，请直接说明「我无法执行命令」，并告诉我需要我手动跑哪几条；不要假装装好了。
如果旧目录存在但不是 git 仓库：先把它改名备份（加 .bak_日期 后缀）再 clone。
```

## 提示词 B · 每次开工前（日常，建议固定放在每次新对话第一句）

```
开工前先更新 skill：
(bash ~/.workbuddy/skills/ai-restructure-video/scripts/sync_pull.sh || { mkdir -p ~/.workbuddy/skills && git clone https://github.com/yangfu20171212-hue/ai-restructure-video.git ~/.workbuddy/skills/ai-restructure-video && bash ~/.workbuddy/skills/ai-restructure-video/scripts/sync_pull.sh; })
然后先报告：SKILL.md 的版本号 + git log -1 --oneline；sync_pull exit 0 才开工，非 0 按它给的提示先处理。
之后严格按 SKILL.md 十步流水线执行。
```

## 提示词 C · 改了 skill 之后（任何客户端）

```
你改动过 ~/.workbuddy/skills/ai-restructure-video 下任何文件，必须立即执行：
bash ~/.workbuddy/skills/ai-restructure-video/scripts/sync_github.sh "用一句话说明改了什么"
然后把 git log -1 --oneline 的结果告诉我。不推送=违规（其他机器/软件会拿旧版）。
```

## 提示词 D · 出成片 / 重新合成 / 只做验收归档（V2.6 一键，只记这一条）

```
收尾只用一条命令，不要手敲分步命令：
# 重新合成到新成片 + 三 QA + 归档交付 + 推送 skill（把路径换成实际值）
python3 ~/.workbuddy/skills/ai-restructure-video/scripts/run_all.py \
  --workdir "<工程目录>" --build --audio final_audio_raw.wav --out final_NN.mp4 \
  --cover "<交付目录>/02_封面_xxx.png" --deliver "<交付目录>" --push "本次改动说明"
# 改了某几个场景 JS：把 --build 换成 --render s0,s1（自动重建 scenes.js、自动补下游转场）
# 已有成片只验收归档：把 --build 换成 --video final_v9.mp4（并且去掉 --audio/--out）
要求：退出码 0 才算完成（三 QA 全 PASS + 已归档 + 已推送）；把返回的成片路径、MD5、字节数、帧数、三 QA 结果、
skill 版本 commit 原样报给我；退出码非 0 就停下把失败项贴给我，不要手工绕过。
```

## 三端差异与限制（重要，别踩坑）

| 环境 | 能否拉取/更新 | 能否跑完整成片流水线 | 说明 |
|---|---|---|---|
| 本机豆包（MacBook Air，若是 Agent 模式能执行命令） | ✅ 同上命令 | ✅（本机环境已全绿） | 与 WorkBuddy 共用同一目录 `~/.workbuddy/skills/ai-restructure-video`；两边改前都先 sync_pull |
| Mac mini 上的豆包 | ✅ | ✅（另有 whisper/ffmpeg 等需 check_env 验证） | 同一路径 clone 即可；Mac mini 之前手工拷的旧目录不是 git 仓库 → 按提示词 A 第 4 条改名备份后 clone |
| 豆包云电脑（通常 Linux / 非 Apple Silicon） | ✅（git + 网络） | ❌ 基本不能：脚本依赖 macOS 专属（swift Vision 人脸跟踪、系统 Chrome、`mlx_whisper` Apple Silicon、Apple 字体、ffprobe/ffmpeg） | 云电脑只用来：读规范、写分镜/文案/发布包、改脚本；**成片渲染回 Mac 做**。check_env 会直接暴露缺什么 |

## 更新是"实时"的边界

- 真·实时只能靠每次开工命令里的 `sync_pull.sh`（拉取 GitHub 最新 commit）；GitHub 上最新即各端下次 sync 时同步。
- 豆包若**不能执行命令**：无法自动同步。退路：在豆包对话里先让我（WorkBuddy/用户）把最新 `SKILL.md` 文本贴进去；或给豆包下载 zip（仓库页面 → Code → Download ZIP）。不要依赖它记忆里的旧规范。
- 提醒：sync_pull 只快进不改本地未提交文件（有冲突会退出并提示）；若某端有未推送改动，先 `sync_github.sh` 推送再开工。

## V2.8 补充：术语/仪器/产品配图
- 口播出现专业术语、仪器、产品时按铁律 18 配图：`python3 $SK/scripts/term_assets.py scan --captions captions.json` → 机制类用 image_gen 出无字插画、仪器/产品/品牌只用官方授权图或机构实拍 → `python3 $SK/scripts/make_term_card.py --spec term_assets/terms.json` → 需要进画面用 `new_scene.py --type term` → `python3 $SK/scripts/term_assets.py check --dir .`。规范见 `references/term-visual-spec.md`。
