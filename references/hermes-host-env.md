# Hermes 主机（本机 macOS）跑这两条口播流水线的执行环境

本机系统自带的 `python3` 是 3.9 且一个库都没有；所有 `scripts/*.py` 一律用专用环境跑：

```bash
VENV=~/.hermes/video-venv          # Python 3.11（源：~/.local/bin/python3.11）
$VENV/bin/python "$SK/scripts/xxx.py" ...
# bash 脚本里把 ffmpeg/ffprobe 写成 ~/.local/bin/ffmpeg（不在 /usr/bin）
```

建环境（换机重建时照抄）：

```bash
~/.local/bin/python3.11 -m venv ~/.hermes/video-venv
~/.hermes/video-venv/bin/pip install numpy scipy pillow playwright mlx-whisper
# 转写模型预下载（首次 1.5–3GB，别等到跑流水线时才发现在下）
~/.hermes/video-venv/bin/python -c "from huggingface_hub import snapshot_download as d; print(d('mlx-community/whisper-large-v3-turbo'))"
# 思源黑体 SC 四字重（本机原本只有思源宋体）
cd ~/Library/Fonts && for w in Regular Medium Bold Heavy; do curl -sL -o SourceHanSansSC-$w.otf \
  https://github.com/adobe-fonts/source-han-sans/raw/release/OTF/SimplifiedChinese/SourceHanSansSC-$w.otf; done
```

依赖自检：`$VENV/bin/python $SK/scripts/check_env.py` 必须「全部就绪」；playwright 用 `channel='chrome'`（系统 Chrome，不必 `playwright install`）。

## 脚本兼容性（已在本机修掉，别人机器上若报同样错照此改）
- `transcribe.py`：`python -m mlx_whisper` 在本机报「is a package and cannot be directly executed」→ 已改为优先走 `import mlx_whisper` 的 Python API（`path_or_hf_repo=模型, language, word_timestamps=True`），缺包才退回命令行。
- `suggest_edl.py`：`load_words()` 原先只读 whisper 原始 JSON 的 `segments[].words`，读 `audio_words.json` 的扁平 `[{w,s,e}]` 会报「没有读到词级时间戳」→ 已加扁平表分支。
- `cap_timing.py`：`load_words()` 同样不认扁平词表 → 逐字时间全退回线性（`fallback(linear)=21`）；已加扁平分支，修好应为 `fallback=0`。
- `check_data_consistency.py`：`load_speech()` 读扁平 `audio_words.json` 时取不到 `text` → 口播数字统计成 0，报「字幕里的数字都来自口播 多 6」；已加 `"w"` 扁平分支（按词拼全文）。
- 模板场景动画跑完就静止 → `qa_visual` 报「≥2.5s 长静帧」：在 `scenes_sX.js` 里加一条按本场景时长推进的进度条（`width:${Math.min(100,(u/Math.max(1,D.dur))*100)}%`），既解决静帧也提示进度。改完只重渲该场景 + `compose.py sX` + concat。

## 手上没有真原片时怎么验证流水线（测试样片）

本机没有李刚原片时，不要空转也不要伪造交付，做一条**标注清楚的测试样片**跑通全流程（验证脚本可用性），交付说明里写明是测试样片：

1. 文案取自 `assets/example-001/` 的真实口播文字（约 190 字 ≈ 41s）。
2. 语音：macOS 自带 `say`
   ```bash
   say -v Tingting --file-format=WAVE --data-format=LEI16@48000 -f text.txt -o tts.wav
   timeout 60 say ...   # say 会写完文件后卡住，用 timeout 收尾，文件是完整的（ffprobe 能读出时长即可用）
   ```
   中文普通话音色用 Tingting（`say -v '?' | grep zh_CN` 查）。
3. 画面：`~/Desktop/remotion-broll/public/口播_正脸_A.png`（1080×1920）＋缓慢推近，切勿静态图硬套——两条流水线的观感验收都有「≥2.5s 静帧」检测，静止画面必挂：
   ```bash
   ffmpeg -loop 1 -i 口播_正脸_A.png -i tts.wav -filter_complex \
     "[0:v]scale=1620:2880,zoompan=z='1+0.00018*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p[v]" \
     -map "[v]" -map 1:a -t <时长> -r 30 -c:v libx264 -preset fast -crf 18 -profile:v high \
     -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart src_test.mov
   ```

## 推 GitHub 的前置

`sync_github.sh` 用 https 远端推送；本机没有 `gh` 登录、没有设置 `git config --global user.email` 时 commit/push 会失败。跑完要推送前先确认凭据，没有就如实告诉用户「改在本地了但推不上去」，不要假装推过。
