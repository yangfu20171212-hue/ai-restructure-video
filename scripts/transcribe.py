#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抽取音频并用 mlx_whisper 转写（中文，词级时间戳）。

用法:
  python3 transcribe.py <video_or_audio> [--workdir .] [--lang zh]

产出（workdir 下）:
  audio.wav        16kHz 单声道
  audio.json       whisper 原始 JSON（含 segments/words）
  audio_words.json [{w, s, e}] 纯词表
  words.txt        每行 "start end word"
"""
import argparse, json, os, subprocess, sys
from pathlib import Path


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        sys.exit(f"命令失败: {' '.join(map(str, cmd))}")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--workdir", default=".")
    ap.add_argument("--lang", default="zh")
    ap.add_argument("--model", default="mlx-community/whisper-large-v3-turbo")
    a = ap.parse_args()
    wd = Path(a.workdir).resolve(); wd.mkdir(parents=True, exist_ok=True)
    wav = wd / "audio.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
    js_path = wd / "audio.json"
    try:
        # 走 Python API（部分环境 `python -m mlx_whisper` 不可用：报 is a package and cannot be directly executed）
        import mlx_whisper
        r = mlx_whisper.transcribe(str(wav), path_or_hf_repo=a.model, language=a.lang, word_timestamps=True)
        json.dump(r, open(js_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except ImportError:
        run([sys.executable, "-m", "mlx_whisper", str(wav), "--model", a.model, "--language", a.lang,
             "--output-dir", str(wd), "--output-format", "json", "--word-timestamps", "True"])
    # mlx_whisper 输出文件名跟随输入：audio.json
    js = json.load(open(js_path, encoding="utf-8"))
    words, lines = [], []
    for seg in js.get("segments", []):
        for w in seg.get("words", []) or []:
            words.append({"w": w.get("word", "").strip(), "s": round(w.get("start", 0), 2), "e": round(w.get("end", 0), 2)})
    json.dump(words, open(wd / "audio_words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    with open(wd / "words.txt", "w", encoding="utf-8") as f:
        for w in words:
            f.write(f"{w['s']:7.2f} {w['e']:7.2f} {w['w']}\n")
    print(f"OK words={len(words)} -> {wd/'audio_words.json'}")
    print(js.get("text", "")[:400])


if __name__ == "__main__":
    main()
