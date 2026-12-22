# 流水线细节与命令（ai-restructure-video）

统一变量（下文命令都在 workdir 下执行）：

```bash
SK=~/.workbuddy/skills/ai-restructure-video
SRC=/path/to/口播原片.mov
WD=~/Downloads/wb_work_NNN          # 工程目录
mkdir -p "$WD" && cd "$WD"
cp -R "$SK/assets/ui/." ui_tmp && mkdir -p ui && cp -R "$SK/assets/ui/." ui/
cp "$SK/assets/ring.png" ring.png
```

依赖：`ffmpeg/ffprobe`、Python3（Pillow、numpy、scipy、playwright）、系统 Chrome、`mlx_whisper`（模型 `mlx-community/whisper-large-v3-turbo`）、Swift（Vision/AVFoundation）。字体：`~/Library/Fonts/SourceHanSansSC-{Regular,Medium,Bold,Heavy}.otf`、`/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf`。

---

## Step 0 环境自检与看片

```bash
bash "$SK/scripts/sync_pull.sh"        # 0) 拉最新 skill：落后自动快进；exit≠0 先处理（3=本地领先先推 / 4=分叉先 rebase）
python3 "$SK/scripts/check_env.py"     # 1) ffmpeg/编码器/Python库/字体/Chrome/whisper，缺失会打印修复命令
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,channels,sample_rate -of default=nw=1 "$SRC"
```

记下：源时长（EDL 的 `--dur`）、分辨率、帧率、音频参数。竖屏 2160×3840→输出 1080×1920；横屏需先做 9:16 重构图（居中裁切 + 必要时模糊底），并确认人物仍在画面中部。

## Step 1 转写（词级时间戳）

```bash
python3 "$SK/scripts/transcribe.py" "$SRC" --workdir .
# 产出 audio.wav / audio.json / audio_words.json / words.txt
```

- 用 `words.txt` 找：重录段、口误、句间停顿、口头禅。
- **不要**给 Whisper 加 `--initial-prompt`（本例会导致后半段重复幻觉）。
- Whisper 同音错字（如"少进一点"→"少近一点"）只用于对齐时间，字幕文本按语义人工校对。

## Step 2 剪辑表 EDL

```bash
# ① 先自动出候选（重录/重复开头、长停顿、首尾静音），只出建议不剪
python3 "$SK/scripts/suggest_edl.py" --whisper audio_words.json --wav audio.wav --out candidates.json
# ② 人工复核 candidates.json：重录段必须删；停顿按 0.28–0.4s 保留微停；语气词逐条判断
python3 "$SK/scripts/build_edl.py" --dur 148.90 --start 0.28 --end 148.10 \
  --removals "13.60-13.82,19.19-19.54,45.12-48.18,..." --out edl.json
```

- `removals` 两部分：① 重录/口误段整段删（本例保留后一次重录，删掉第一次 45.12–48.18）；② 停顿压缩（用能量/词间隔找 >0.6s 的空白，保留 0.28–0.4s）。
- 收尾检查：`TOTAL` 应比源时长短 5–8 秒；打印段数应为 10–15 段；每段 `dur` > 0.15s。
- `edl.json` → 后面所有步骤的时间基准（`src` 时间为源片时间，`start/end` 为成片时间）。

## Step 3 人声处理

```bash
ffmpeg -v error -y -i "$SRC" -vn -ac 2 -ar 48000 -c:a pcm_s16le audio48.wav
python3 - <<'EOF'
import json, wave, numpy as np
edl=json.load(open('edl.json'))
w=wave.open('audio48.wav'); sr=w.getframerate(); ch=w.getnchannels()
d=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,ch)
out=[]; f=int(0.012*sr)
for s in edl['segs']:
    seg=d[int(s['src_in']*sr):int(s['src_out']*sr)].astype(np.float32).copy()
    if len(seg)>2*f:
        r=np.linspace(0,1,f)[:,None]; seg[:f]*=r; seg[-f:]*=r[::-1]
    out.append(seg.astype(np.int16))
y=np.concatenate(out)
o=wave.open('voice_cut.wav','wb'); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.tobytes()); o.close()
print('voice_cut', round(len(y)/sr,3))
EOF
# 轻 EQ + 压缩（基线参数）
ffmpeg -v error -y -i voice_cut.wav -af "highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=180:makeup=2" -ar 48000 voice_proc.wav
# 两遍 loudnorm（目标 -15.5 LUFS / TP -1.5）
ffmpeg -hide_banner -nostats -i voice_proc.wav -af loudnorm=I=-15.5:TP=-1.5:LRA=9:print_format=json -f null - 2>&1 | tail -20   # 抄 measured_* 与 target_offset
ffmpeg -v error -y -i voice_proc.wav -af "loudnorm=I=-15.5:TP=-1.5:LRA=9:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true" -ar 48000 voice_master.wav
```

## Step 4 调色母版与剪辑母版

```bash
# ① 全片调色（一次编码，CRF16）
ffmpeg -v error -y -i "$SRC" -vf "scale=1080:1920:flags=lanczos,eq=contrast=1.08:brightness=-0.025:saturation=0.88:gamma=0.96,colorbalance=rs=-0.035:gs=-0.01:bs=0.045:rm=0.025:gm=0.005:bm=-0.02:rh=0.015:gh=0.0:bh=-0.035,vignette=angle=PI/4.4,noise=alls=4:allf=t,format=yuv420p" -r 30 -c:v libx264 -crf 16 -preset medium -an base_graded.mp4
# ② 按 EDL 帧号裁剪拼接（二编码，CRF15）
python3 - <<'EOF'
import json, subprocess
edl=json.load(open('edl.json')); segs=edl['segs']
parts=[f"[0:v]trim=start_frame={round(s['src_in']*30)}:end_frame={round(s['src_out']*30)},setpts=PTS-STARTPTS[v{i}]" for i,s in enumerate(segs)]
fc=';'.join(parts)+';'+''.join(f"[v{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=0[v]"
subprocess.run(['ffmpeg','-v','error','-y','-i','base_graded.mp4','-filter_complex',fc,'-map','[v]',
 '-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-r','30','-an','base_cut.mp4'],check=True)
EOF
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 base_cut.mp4
# 应 = round(edl.total*30)（001 示例：4270 帧 = 142.333s）
```

## Step 5 人脸跟踪与 PIP

```bash
swift "$SK/scripts/track.swift" "$SRC" face_track.json          # 每 0.5s 一个人脸框（归一化）
python3 "$SK/scripts/pip_extract.py" --track                   # 读 edl.json + face_track.json → pip_track.json
# 生成 demo 场景抽帧任务（NUL 分隔，避免 JSON 引号被 xargs 破坏）
python3 - <<'EOF'
import json
sc=json.load(open('scene_frames.json'))
jobs=[json.dumps({'fa':s['fa'],'fb':s['fb'],'out':f"pip/{s['id']}"}) for s in sc if s['type']=='demo']
open('pip_jobs.bin','wb').write(b'\0'.join(j.encode() for j in jobs)+b'\0')
EOF
cat pip_jobs.bin | xargs -0 -P 3 -n 1 python3 "$SK/scripts/pip_extract.py" > pip.log 2>&1
```

`pip_extract.py` 的常量：`OUT=292, CROP=900, PIP_LEFT=700, PIP_TOP=1142, RING_LEFT=646, RING_TOP=1088`，与 `compose.py` 合成位置一一对应，**两处必须同时改**。

## Step 6 分镜表、字幕、UI 场景（每期创作核心）

### 6.1 scene_frames.json（成片帧号，全局唯一时间基准）

```json
[{"id":"s0","type":"full","fa":0,"fb":126},
 {"id":"s1","type":"demo","fa":126,"fb":392},
 {"id":"s14","type":"end","fa":4270,"fb":4338}]
```
- 帧号 = 秒 × 30；场景首尾相接、无重叠；末帧 fb = 成片总帧数。
- `full` 场景 fa 必须落在某个 EDL 段落内（compose 用 `-ss`+offset 从 base_cut 取帧）。
- **起草工具**（先出草稿再人工改定）：
  ```bash
  python3 "$SK/scripts/plan_scenes.py" --captions captions.json --out-scenes scene_frames.draft.json --out-md storyboard.md
  # DP 按字幕停顿/转折词/时长(默认 target 8.2s, min 4.2, max 11)切场；按证据词/判断词判 demo/full，
  # 强制首场 full、末场 full、中间 full 不连续、demo 占比贴近 --demo-ratio 0.72；输出时间码/标题建议/数字线索
  ```
  草稿仅作脚手架：一般人工把边界挪到语义收口处（常见 ±0.3s），并把「老板判断/漏了什么」的场次定为 full。

### 6.2 字幕：先写源时间 `captions_src.py`，再映射成片时间

```python
# captions_src.py : (src_start, src_end, text)  标记：{t:}蓝 {y:}暖黄 {a:}琥珀 {m:}薄荷 {r:}红  <br>换行
C = [(0.30,1.58,"你们店里，有没有{ y:这样的情况}？"), ...]
```
映射脚本（用 build_edl 的 src2final）：

```python
import os, json, importlib.util
spec=importlib.util.spec_from_file_location('b', os.path.join(SK,'scripts/build_edl.py'))  # SK=~/.workbuddy/skills/ai-restructure-video（或你 clone 的路径）
b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
edl=json.load(open('edl.json')); C=importlib.import_module('captions_src').C
caps=[]
for s,e,txt in C:
    a=b.src2final(edl['segs'],s)+0.15; z=b.src2final(edl['segs'],e)+0.15
    caps.append({'a':round(a,2),'b':round(z,2),'html':txt})
# 修正：首条 a=0.02；相邻条 b=下一条 a；跨场景边界时上一条提前 0.1–0.2s 结束；人工核对断句
```
- 宁短勿长：单行 ≤ 18 字，最多两行；每条 1.2–3.2s。
- **逐字时间 ct[]（V2.2 必做）**：`captions.json` 写好（只有 a/b/html）后，
  ```bash
  python3 "$SK/scripts/cap_timing.py" --captions captions_src.json --words audio_words.json --edl edl.json --out captions.json
  # 按成片时间取窗内口播词，把字幕字符按字数比例对齐到词，输出每条 "ct":[...]（成片秒）；
  # 尾部自动压缩到 b-0.12 前点亮全部字符；无词命中时退回窗内线性（输出 fallback 计数应为 0 或极少）
  ```
  保留一份未加 ct 的 `captions_src.json` 作源；改文案后重跑 cap_timing 即可。
- 写进 `ui/data.js`：`python3 "$SK/scripts/build_data.py" --captions captions.json --scenes scene_frames.json --module "库存管理|玻尿酸 1ml" --ai "库存分析助手" --out ui/data.js`（自动校验字幕重叠/场景帧连续/ct 长度=字符数，并写入 `EP_MODULE/EP_AI`；`fmtCap` 负责把 `{y:..}` 变 `<span class="y">`）。
- 渲染层（`common.js` 的 `capTokens/capLit`）：逐字 `<span>`，`lit=clamp((t-ct[i])/0.09)`，未说到 `opacity 0.36`、说到 1.0；彩色类（t/m/a/y/r）在 `lit>0.35` 后叠加同色柔光 `0 0 16px rgba(...,.5)`；无 ct 自动退回按字数线性。不要求改各期场景 JS——`capHTML(t)` 全局生效。

### 6.3 UI 场景（`ui/scenes_sX.js`，每场景一个 `window.scene_sX(t)` 返回 HTML 字符串）

- 复用 `assets/ui/common.js`：`prog/eo/eio/back` 缓动、`rise/pop/cnt/vis` 动画样式串、`demoShell(t,{overline,h1,body,steps,active})`、`fullShell(t,{overlay})`、`header/stageBar/tracker/capHTML`、`fmtCap`。
- 场景函数只返回该场景**内部**的内容片段；外壳由 shell 生成。
- `demo` 内部分 Phase：用一个时间轴数组驱动（如 `const PH=[{t:0,id:'A'},...]`），Phase 切换用 `vis(t, inAt, dIn, outAt, dOut)`。
- `full` 场景的透明层（`.grad-top/.grad-bot/header/overlay/capHTML`）在 PNG 中只保留不透明部分（`omit_background=True`）。
- 把 `scenes_full.js scenes_s1.js ...` 按序 `cat > ui/scenes.js`（见 `assets/example-001/`）。
- 设计前先 `preview.py 4.2 13.3 ...` 看单帧；改动后只重渲相关场景。

```bash
# 逐场景渲染（4–5 并发，M4 16G 建议 4）。重渲时直接覆盖 gfx/<sid>/ 同名帧即可，不要 rm -rf 整个 gfx 目录
printf "s0\ns1\ns2\n...\n" | xargs -P 4 -I{} python3 "$SK/scripts/render_scene.py" {} > render.log 2>&1
grep -i "JSERR\|Error" render.log ; tail -3 render.log
```
- 只改某几个场景时，只重渲这几个 + `compose.py <ids>` 重合成对应 seg，其余 seg 保持不动即可 concat。

## Step 7 合成与拼接

```bash
python3 "$SK/scripts/compose.py"          # 逐场景 → seg/clean/<id>.mp4（原始）+ seg/<id>.mp4（含转场）；自动写 segs.txt
python3 "$SK/scripts/compose.py" s3 s9    # 只重做指定场景（同时刷新 clean 副本与转场）
python3 "$SK/scripts/compose.py" --no-trans   # 关闭转场（纯硬切）
ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy video_track.mp4
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 video_track.mp4
```
- `compose.py` 编码参数固定：H.264 High@4.2 / CRF15 / 30fps / GOP60 / BT.709 / faststart；各段参数一致才能 `-c copy` 直接拼接。
- **转场（V2.2，已内置）**：仅当相邻场景 `type` 变化（full↔demo、full→end）时，在新场景前 5 帧上叠「上一场尾帧」缓出溶解。
  实现：`seg/clean/<id>.mp4` 为无转场原始段；`apply_trans()` 用 `-loop 1 -i seg/clean/_last_<prev>.png` ＋ `geq=a='255*pow(max(0,1-(T+0.0333)/D),2)'` 生成 alpha 逐帧衰减的叠层，`overlay` 后重编码 `seg/<id>.mp4`（帧数不变，总时长不变，音轨不动）。
  规则理由：类型变化处是「真人与工作台」切换，柔化更高级；demo→demo 两屏 UI 直切，溶解会出现文字叠影，保持硬切。
  `compose.py sX` 局部重渲时也会重做该场的转场（依赖 `seg/clean/<prev>.mp4` 的尾帧；若 prev 也改了，一起传 `compose.py sPrev sX`）。
- **V2.6 自动处理（不用再记）**：
  1) `compose.py` 每重建一个场景就自动删除它的 `seg/clean/_last_<sid>.png` 尾帧缓存 → 下游转场永远重新抽新尾帧，不会再出现「转场首帧残留旧文字」；
  2) `compose.py <ids>` 会自动把「该场景之后、类型不同的下一场」一并加入重做（打印 `自动补做转场场景: sX`）→ 改 s0 只传 `compose.py s0` 也会自动重做 s1 的 s0→s1 转场；
  3) 改场景 JS 后直接跑 `run_all.py --render s0,s1`，不要手工逐条敲（见 Step 13 的 V2.6 一键收尾）。
- 注意：工程目录里**不要**再放旧版 `compose.py / render_scene.py` 等脚本副本（早期工程拷贝过 V2.0 版，会和 skill 版行为不一致）；所有命令都调 `$SK/scripts/...`。

## Step 8 声音设计与混音

1. 写 `events.json`（模板 `assets/example-001/events_001.json`，103 条事件）：
```json
{"duration": 144.6, "bed": {}, "events": [["msg",4.55],["tick",8.68,{"f":880,"g":0.1}],["thud",11.58,{"g":0.2,"f":52}], {"k":"confirm","t":50.18}]}
```
- 事件类型：`msg`（群消息双音）/`click`/`tick`（可带 `f` 频率、`g` 增益）/`chime`（`notes`）/`confirm`（上行四音）/`warn`（低频警示）/`thud`（重击）/`whoosh`（转场）/`shimmer`（揭示）。
- 写法：场景切换处 `whoosh`（提前 0.05s）；动画关键帧用 `tick/chime/confirm`；反转/重音用 `thud/warn`；关键判断留白。
- `bed` 可省略：默认 Dm9→Bbmaj7→Fmaj9→C → 末尾 D 大调解决，`-34 dBFS`。可改 `level_db/seg/xfade/chords/resolve`。
2. 一条命令出三轨＋混音＋两遍 loudnorm：
```bash
python3 "$SK/scripts/make_audio.py" --events events.json --voice voice_master.wav --out final_audio.wav --dur 144.6
# 产出 sfx.wav / bed.wav / final_audio.wav；打印 I=-15.5 LUFS TP=-1.3 dBFS
```
- 若只想单独看音效/铺底：`--sfx-out sfx.wav --bed-out bed.wav --no-loudnorm`。
- 人声轨只做电平混合（默认 0.92），不改音色；脚本为纯 numpy 混音，结果确定性（seed 固定）。

## Step 9 无封面成片（mux）

```bash
ffmpeg -v error -y -i video_track.mp4 -i final_audio.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart final.mp4
```
注意：此处音轨 142.33s（口播）与视频 144.6s（含片尾）→ `final_audio.wav` 应已含片尾 2.3s（bed/sfx 长度=DUR，amix duration=longest 自动补齐）。检查 `format.duration` 与两轨一致。

## Step 10 封面

1. 用 ImageGen 生成无字空镜（9:16，prompt 见 `references/cover-and-publish-spec.md` 第 2 节），存 `cover_bg.png`。
2. 渲染：
```bash
python3 "$SK/scripts/make_cover.py" --bg cover_bg.png \
  --line1 "店里都缺货了" --line2 "还要少进货？" --ep 001 --total 100 \
  --out "../AI重构医美_001_<主题>/02_封面_....png"
```

## Step 11 封面写入成片第 1 帧

```bash
python3 "$SK/scripts/embed_cover.py" --video final.mp4 --cover "02_封面_....png" --out "01_成片_....mp4"
# 视频轨无损 copy（封面 1 帧 + 原视频），音频前置 1/30s 静音后 AAC 256k
ffmpeg -v error -y -i 01_成片.mp4 -vf "select=eq(n\,0)" -frames:v 1 /tmp/f0.png     # 与封面肉眼/像素比对
ffmpeg -v error -y -i 01_成片.mp4 -vf "select=eq(n\,1)" -frames:v 1 /tmp/f1.png
ffmpeg -v error -y -i final.mp4 -vf "select=eq(n\,0)" -frames:v 1 /tmp/orig0.png   # f1 应与 orig0 一致
```

## Step 12 字幕、资料卡与文档

```bash
python3 "$SK/scripts/make_srt.py" out_subtitles.srt
```
- 资料卡（04）：**未给资料内容 → 按主题自动起草**（规范见 `references/kit-card-spec.md`，实例 `assets/example-001/kit_001.json`）。写 `kit.json` 后：
  ```bash
  python3 "$SK/scripts/make_kit.py" --spec kit.json --out "04_附赠资料_<资料名>.png"
  # 输出 OK ... fs=1.0 contentH=1920；fs 触底 0.72 仍有 WARN 就精简提示词/删一行表
  ```
  版式固定：品牌行＋大标题（蒂芙尼蓝「＋」＋暖黄资料名）＋01 提示词卡＋02 测算表卡（可加 03 list）＋提醒条＋吸底页脚（关键词）。表格行首列/末列 `*` 前缀 → 该行示例列暖黄重点。
- `05_发布文案.md`：直接套用 `references/cover-and-publish-spec.md` 第 4 节结构：视频号发布包（标题×3 / 描述 / 8 标签 / 置顶评论 / 发布设置）＋抖音短标题＋公众号标题。
- `06_交付说明_....md`：技术参数、口播剪辑、视觉体系、封面、发布包、分镜时间线、声音设计、文件清单、验收提示。
- `07_模板_封面与视频号发布包/`：把 `cover_template.html`、`make_cover.py`、`cover-and-publish-spec.md`、本期空镜 `背景NNN_空镜_无字.png` 复制进去。

## Step 13 QA 门控（全过才算交付）

### 13.0 一条命令（V2.6 起默认做法，人不用记命令）

```bash
SK=~/.workbuddy/skills/ai-restructure-video
# A. 全量重新合成 → 三 QA → 归档 → 推送 skill（输出 final_v9.mp4）
python3 "$SK/scripts/run_all.py" --build --audio final_audio_raw.wav --out final_v9.mp4 \
    --cover "../AI重构医美_001_xxx/02_封面_xxx.png" --deliver "../AI重构医美_001_xxx" \
    --push "feat(V2.6): ..."
# B. 改了场景 JS：自动重建 scenes.js → 只重渲这几个 → 自动补下游转场 → 三 QA → 归档
python3 "$SK/scripts/run_all.py" --render s0,s1 --audio final_audio_raw.wav --out final_v9.mp4 \
    --deliver "../AI重构医美_001_xxx"
# C. 已有成片：只跑三 QA + 归档
python3 "$SK/scripts/run_all.py" --video final_v9.mp4 \
    --cover "../AI重构医美_001_xxx/02_封面_xxx.png" --deliver "../AI重构医美_001_xxx"
```

脚本自动依次做：① `sync_pull.sh`（拉最新 skill，非绿灯只警告不中断）② 重建 `ui/scenes.js` → 重渲（若给 `--render`）③ `compose.py`（全量或受影响场景，自动清尾帧缓存＋自动补下游转场）→ concat → 混音 → `embed_cover.py` 写封面首帧 ④ 三 QA（日志与 JSON 写 `qa/`）⑤ `--push` 有值则 `sync_github.sh` 推 skill ⑥ `--deliver` 归档：覆盖 `01_成片_*.mp4`、更新 `06` 顶部参数（大小/帧数/响度/时长）并追加构建记录、重打 `07` 的 `ai-restructure-video_skill.zip`、同步手机联系表与 `QA_验收汇总.json` ⑦ 写 `qa/qa_summary.json`。
**任一 QA FAIL → 退出码 1、不归档、不推送。** 退出码 0 才算完成。
`--compose all` 与 `--build` 等价；不传 `--out` 默认输出 `final_auto.mp4`；音频按 `final_audio.wav` → `final_audio_raw.wav` 自动探测（必须是**未做封面静音偏移**的那版，`embed_cover.py` 会自己移 1 帧）。

### 13.1 分步命令（调试单场景时用）

```bash
V="01_成片_....mp4"
# ① 机器验收（13 项，任何一项 FAIL 退出码 1）
python3 "$SK/scripts/qa_check.py" --video "$V" --scenes scene_frames.json --cover "02_封面_....png"
# ①b 观感验收（9 项：JS 报错/越界/裁切/同层重叠/最小字号/字幕手机字号/黑帧/≥2.5s 静帧/手机联系表）
python3 "$SK/scripts/qa_visual.py" --video "$V" --scenes scene_frames.json --json qa_visual.json
# ①c 三向数据一致性（口播↔字幕双向 + 画面↔口播/白名单）
python3 "$SK/scripts/check_data_consistency.py" --json qa_consistency.json
#   首次/画面新增数字：先 --write-allow 生成候选 → 人工逐项复核 → 保留 data_consistency_allow.json
# ② 人工抽帧复核（另看 qa/qa_visual_mobile.jpg 手机宽度联系表）

ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,channels,sample_rate -of default=nw=1 "$V"
ffmpeg -v error -i "$V" -f null - && echo DECODE_OK
ffmpeg -hide_banner -nostats -i "$V" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
python3 -c "import sys;d=open('$V','rb').read(64);print('faststart', d.find(b'moov')>0)"
python3 "$SK/scripts/qa_sheet.py" "$V" 0.0,4.2,13.3,30,60,90,120,142 qa_final 4   # 看 qa/qa_final.jpg
# 抽 2 秒成片音轨再 whisper 一遍：核对无重复、无口误残留、片尾完整
ffmpeg -v error -y -i "$V" -vn -ac 1 -ar 16000 /tmp/chk.wav && python3 -m mlx_whisper /tmp/chk.wav --model mlx-community/whisper-large-v3-turbo --language zh --output-dir /tmp --output-format txt
```

逐项对照：帧数＝scene_frames 末 fb（+1 封面帧）；时长误差 ≤ 0.1s；响度 −15.4±0.5 LUFS；TP ≤ −1.0 dBFS；首帧=封面、第 2 帧=原视频首帧；无解码错误；moov 前置；qa 联系表无黑帧/字幕重叠/元素溢出；whisper 回读与文案一致；`qa_visual` 9 项全 PASS；`check_data_consistency` 3 项全 PASS（口播数字=字幕数字；画面数字来源可解释）。

## 踩坑记录（务必避免）

| 现象 | 原因 | 解法 |
|---|---|---|
| 明明别处改了 skill，本机却还是旧版 | 开工前没拉 | 铁律 12：Step 0 先 `bash $SK/scripts/sync_pull.sh`，绿灯才开工；别手工拷贝覆盖 |
| `git push` 被拒（non-fast-forward / 远端有新提交） | 其他软件/机器先推过 | `sync_github.sh` 已自动 fetch + `pull --rebase` 再推；若 rebase 冲突：解冲突 → `git rebase --continue` → `git push origin HEAD` |
| `sync_pull.sh` 返回 exit 3 | 本机有未推送提交（领先远端） | 先 `bash scripts/sync_github.sh "说明"` 推送，再开工 |
| `sync_pull.sh` 返回 exit 4 | 本地与远端分叉（各有多余提交） | `git pull --rebase origin main` 解冲突后 `git push`，再开工 |
| Swift `AVAssetReaderTrackOutput` 编译报错 | init 签名不匹配 | 改用 `AVAssetImageGenerator` 每 0.5s 取帧 + `VNDetectFaceRectanglesRequest`（track.swift 已如此） |
| Whisper 后半段大段重复幻觉 | 传了 `--initial-prompt` 领域提示 | 不加 prompt；字幕按语义人工校对 |
| Playwright `launch()` 报 Chromium 不存在 | 未下载内置浏览器 | `channel='chrome'` 用系统 Chrome |
| 页面报 `Identifier 'h1' has already been declared` | 同一场景脚本里 const 重名 | 改名（如 bh1/bh2），重渲该场景 |
| `trim=start_frame=2278` 长输入只输出 1 帧 | 输入 >4 分钟且 PNG 帧少时的 seek 行为 | 先 `-ss (fa/30-0.2)` 快进，再用 `trim=start_frame={fa-bf}`（compose.py 已实现） |
| ffmpeg 抽 jpg 报 "Non full-range YUV is non-standard" | 颜色范围警告 | 抽 PNG（或输出 `-pix_fmt yuvj420p`） |
| `xargs -I{}` 传 JSON 报 JSONDecodeError | 引号被剥 | 改 `-0` + NUL 分隔 tasks 文件 + `python3 pip_extract.py` 位置参数 |
| 音频合成 `ValueError` 数组长度不一致 / 越界 | tone 长度不同、混响缓冲小 | 统一 `addmix()` 对齐截断；缓冲 +0.3s |
| 字幕在场景边界串场/叠显 | 上一条 b 超过下一场景开始 | 上一条 b ≤ 下一场景首帧时间；scenes 切换时 `capHTML` 只在当前场景输出 |
| `Path.mkdir(exist_ok=True)` 在沙箱里抛 FileExistsError | 运行时 shim 的 broker 对已存在目录仍报 EEXIST | 关键脚本已 try/except FileExistsError；新脚本沿用 |
| 批量 `rm -rf gfx/s*` 被安全策略拦截 | 删除超过阈值文件需确认，任务直接失败 | 重渲覆盖同名帧即可，不需要先删 |
| 封面文字被自动缩小 | `scrollWidth` 在 block 元素上恒等于容器宽 | 用 `Range` 测文本宽（cover_template.html 已修正） |
| 模块 import 触发副 effects | `pip_extract.py` 顶层 `build_track()` | 顶层无副作用（001 版曾顶层导出，已重构） |
| 合成后音画差 33ms | 封面入片时只加视频帧未加静音 | 用 `embed_cover.py`（音频前置 1/30s 静音，1600 采样） |
| 资料卡表格出现字面 `*` | `*` 只作用于列值但写到了第三列/没被剥掉 | make_kit.py 已对首列与末列都剥 `*`；改文案时首列加 `*` 即可 |
| 转场 `geq` 表达式报错 | `-filter_complex` 里逗号未转义 | 表达式内逗号写 `\,`（如 `max(0\,1-...)`），见 compose.py `apply_trans` |
| 转场出现双重叠影/糊 | 对 demo→demo 也做溶解，两屏同位置文字错位 | 只对 type 变化的边界做；`--no-trans` 可对比 |
| 局部重渲后转场叠加两次发灰 | seg 文件已是转场版又被当原始段再次叠 | 原始段固定存 `seg/clean/`，转场永远从 clean 生成 |
| 逐字点亮字不亮/全亮 | captions.json 没带 ct 或 ct 与字符数不一致 | 跑 `cap_timing.py`；`build_data.py` 有 ct 长度 WARN；改文案后必须重跑 |
| 资料卡内容太长被裁 | 提示词超 300 字或表超 8 行 | 看 make_kit 输出 WARN；压提示词步骤、删表行，别缩 `fs` 下限 |
| 改名/改字后转场首帧仍是旧词 | `seg/clean/_last_<sid>.png` 缓存了上一轮尾帧 | V2.6 起 `compose.py` 重建场景后自动删除其尾帧缓存，无需手动清；若是旧工程/旧版脚本，先把 `seg/clean/_last_*.png` 移走再 compose |
| 改了 `scenes_sX.js` 渲染却没生效 | 渲染读的是合并文件 `ui/scenes.js`，手工合并漏了 | V2.6 起 `render_scene.py` / `run_all.py` 渲染前自动重建 `ui/scenes.js`（有变化才写）；旧版需手工 `cat scenes_full.js scenes_s*.js > scenes.js` |
| 只 `compose.py s0` 后 s0→s1 转场还是旧画面 | 转场叠在**下一场**首帧上，下一场没重做 | V2.6 起 `compose.py <ids>` 自动把类型变化的下游场景一起重做并打印；旧版需 `compose.py s0 s1` |
| 工程目录里的 `compose.py` 行为跟文档不一样 | 早期工程拷贝了旧版脚本副本 | 一律调用 `$SK/scripts/...`（或 `run_all.py`），不要用工程根目录的旧副本 |
| 顶栏改了但个别场景没变 | 顶栏来自 `ui/data.js` 的 `EP_MODULE`，全部 demo 场景共用 | 改 `data.js` 后重渲全部 demo 场景（`rename_item.py --apply` 会打印清单） |
| 改品项后字幕/画面「盒」「支」打架 | 口播说的是「盒」 | 单位以口播为准，只换品项名与规格词；详见 `references/term-replacement.md` |
| `qa_visual` 报「同层文字重叠」 | 新场景里两个文字块排到同一位置/行高压扁 | 看 JSON `dom.overlaps` 的 scene/t/a/b，改布局后只重渲该场景；跨层整屏浮层（有意叠化）不会报 |
| `qa_visual` 报越界/裁切 | 固定宽高容器里文字变长（换品项/改数字/改文案） | 看 `off`/`clipped` 的 box：缩短文案、降字号或放松容器；重渲该场景 |
| `qa_visual` 报长静帧 | 某段画面 2.5s+ 完全不动（少动画/漏了 Phase） | 看 freeze 起止时间对应场景，补数字滚动/进度或缩短该屏 |
| `check_data_consistency` 报口播/字幕数字差异 | 字幕手改了数字、或 whisper 听错数字 | 归一化后（两=2、四星期=4周）仍差：以口播为准改字幕；是转写错就把 `audio_words.json` 对应数字改对再跑 |
| `check_data_consistency` 报画面未声明数字 | 画面新增/改动数字不在口播与白名单里 | 确认是剧情模拟细节（如 6盒/18支）→ 重跑 `--write-allow` 并人工复核；若是口径数字→改回与口播一致 |
| 改了白名单但校验仍 FAIL | allow 文件里写的是「6 盒」，归一化后为「6盒」 | allow 条目用归一化 token（数字+量词无空格）；直接看 `--write-allow` 输出格式 |
| 两次合成同一 `full` 场景，解码帧哈希不一致（差 1~3 帧） | ffmpeg 8.1 的 `-ss` seek ＋ PNG 序列 overlay 在并发/高负载下偶发多/少走帧 | 已知环境现象：只影响全屏段口型 ≤100ms（33~100ms），三 QA 不受影响、肉眼不可辨；**交付判据是三 QA，不是两次成片逐帧哈希一致**。不要为此反复重跑 |
| 交付 07 里缺 `QA_验收汇总.json`（V2.6 首版） | `run_all.py` 在写 `qa/qa_summary.json` 之前就复制到 07 | 已修（V2.6.1：先写盘再复制）；旧版可手动复制 `qa/qa_summary.json` 到 07 并改名 |

## 场景模板库（V2.4 六类 + V2.7 片尾 cta）

```bash
python3 "$SK/scripts/new_scene.py" --list
python3 "$SK/scripts/new_scene.py" --type chat --print-example          # 看样例数据
python3 "$SK/scripts/new_scene.py" --type chat --id s5 --data chat.json \
  --scenes scene_frames.json --out ui/scenes_s5.js [--register]
```

- 7 类：chat / bars / table / calendar / kpi / steps（demo 场景）＋ cta（V2.7 片尾 end 场景：品牌收束＋资料卡＋呼吸 CTA 按钮＋可选下期预告，`--register` 自动登记 type=end）；数据里时间一律**场景内相对秒**（t0/dur 自动注入）。
- `--register`：追加 scene_frames.json（需已有 fa/fb 或 `--fa --frames`）＋在 app.js 加 case。
- 生成后：`build_data.py` 重建 data.js → `render_scene.py s5`（V2.6 起自动重建 `ui/scenes.js`）或直接 `run_all.py --render s5`（重渲→自动补下游转场→三 QA→归档）。
- 字段表：`references/scene-templates.md`。

## 视觉 V2.1 · 医疗美学工作台（2026-12-22 起）

在原 V2.0 基础上统一精修（全部在 `assets/ui/style.css` 末尾"V2.1 精修"段与 `common.js` 实现，各期场景无需重复写样式）：

| 部件 | 规范 |
|---|---|
| 工作台顶栏 | `dots + AI 经营工作台 + 模块名(薄荷 18px/700) · 对象(17px 灰) + ✦ AI 助手段位(青色描边 pill) + SIMULATION pill(琥珀)`；模块与对象来自 `ui/data.js` 的 `EP_MODULE='库存管理|玻尿酸 1ml'`，助手名来自 `EP_AI='库存分析助手'`；`demoShell(t,o)` 可传 `module/ai` 覆盖 |
| 舞台质感 | 顶栏渐变+分隔线；`.stage:after` 左上青色柔光+右下暗光（z-index 0，`stage-bar/body` z=1）；背景 `.bg-demo` 四层渐变含斜向光带 |
| 分析进程 | `.track-row` 46px 圆角 12：完成=薄荷绿✓、当前=高亮底+细描边+左侧青色竖条、未到=暗灰；步骤行距 2px |
| 医美语境 | 群聊带角色名与渐变方形头像（店长橙"店"/咨询师蓝"咨"/皮肤管理师绿"皮"）；机构群名如「漾肤 · 门店群（4）」；耗材/品项写具体 SKU（玻尿酸 1ml）；表格/图表/日历副标题带品项；不出现真实客户/医院名，全部模拟 |
| 自检 | `preview.py` 看 5.6 / 10.6 / 12.3 / 19.5 / 25 / 30.9 / 50.6 / 57 / 62.5 / 70.5 / 90.5 / 105 / 112.5 / 128 等关键帧；顶栏宽度：模块+对象+助手+SIM 合计 ≤ 924px，不得挤压或换行 |

## 每期交付命名

```
AI重构医美_NNN_<主题>/
├── 01_成片_AI重构医美NNN_<副标题>_1080x1920.mp4
├── 02_封面_AI重构医美NNN_<副标题>_1080x1920.png
├── 03_字幕_AI重构医美NNN.srt
├── 04_附赠资料_<资料名>.png
├── 05_发布文案.md
├── 06_交付说明_制作规范与分镜时间线.md
└── 07_模板_封面与视频号发布包/
```

## 术语 / 仪器 / 产品配图（V2.8，铁律 18）

口播里出现专业术语、仪器、产品时「一术语一张」配图，让机制看得见。完整规范：`references/term-visual-spec.md`；词库：`assets/term-library/terms.json`。

1. **扫词**：`python3 $SK/scripts/term_assets.py scan --captions captions.json [--write-draft term_assets/terms.json]`（按词库最长匹配；没命中但确属专业词的，往词库 `terms` 里补 `term/aliases/category/visual/caption` 再扫）。
2. **底图**：
   - `concept` / `material`：`image_gen` 出**无字** 9:16 浅色医疗插画（每批 ≤ 6 张；主体居中、上下留白；画面里不许出现任何字）；存 `term_assets/raw/NN.png`；拼 300×533 联系表先肉眼复核构图。
   - `device` / `product` / `brand`：只用厂商官方图 / 机构实拍 / 授权图，存 `raw/` 并写 `credit`；**不得 AI 生成外观**；没有图就不配。
3. **清单**：改定 `term_assets/terms.json`（`title` 用 `**关键词**` 上色、`sub` 一句话、`bg` 无字底图、`img` 输出名、`status` 改 `done`；实物图填 `source_type` 与 `credit`）。示例：`assets/term-library/example-四大材料.terms.json`。
4. **出卡**：`python3 $SK/scripts/make_term_card.py --spec term_assets/terms.json [--only 01,03]` → `term_assets/NN_xxx.png`（1080×1920，自动缩字号、避孤字、按来源切页脚）。
5. **进画面**：`python3 $SK/scripts/new_scene.py --type term --id s6 --scenes scene_frames.json --data term_s6.json --out ui/scenes_s6.js --register`；`img` 相对 `ui/index.html` 写 `../term_assets/xx.png`；字段见 `references/scene-templates.md`。
6. **校验**：`python3 $SK/scripts/term_assets.py check --dir . --json term_assets/check.json` 必须 PASS（无 todo、缺图、尺寸 1080×1920、无绝对化用语、实物类未被 AI 冒充、实物图有 credit）。改了术语名（`rename_item.py`）记得同步 `terms.json` 并重出卡片。

踩坑：
- `image_gen` 一次 `request_list` 最多 6 项，8 张要分 6+2 两批。
- AI 生图里写中文必然错字 → 只出无字插画，字全部 `make_term_card.py` 叠。
- `term` 模板里 `img` 写相对 `ui/index.html` 的 `../term_assets/...`，不是相对工程根目录。

