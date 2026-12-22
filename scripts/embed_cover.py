#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把封面 PNG 作为成片第 1 帧写入视频（视频轨无损 copy，音频前补 1 帧静音保持同步）。

这样发布页「从视频选取封面」的第一张就是成品封面，平台自动抓首帧也不会抓到黑屏/半截人脸。

用法:
  python3 embed_cover.py --video final.mp4 --cover cover.png --out final_with_cover.mp4

说明:
  - 源视频需为恒定 30fps（与本栏目成片一致），编码 H.264/yuv420p。
  - 第 1 帧=封面（1/30s，观感不可见），原第 1 帧变成第 2 帧；音频整体后移 1600 采样(33.333ms)，音画同步。
  - 视频轨用 concat demuxer + -c copy（不二次编码）；音频重编码 AAC 256k。
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-r', '30', '-g', '60', '-keyint_min', '60',
       '-sc_threshold', '0', '-profile:v', 'high', '-level', '4.2',
       '-x264-params', 'keyint=60:min-keyint=60:scenecut=0:bframes=2',
       '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart']


def sh(cmd, capture=False):
    r = subprocess.run(cmd, stdout=subprocess.PIPE if capture else None, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit("命令失败: " + " ".join(map(str, cmd)) + "\n" + (r.stderr or "")[-800:])
    return r.stdout or ""


def probe(video):
    out = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
              "stream=width,height,r_frame_rate,nb_frames,duration", "-of", "json", video], capture=True)
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"]), s.get("nb_frames")


def count_frames(video):
    out = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
              "stream=nb_read_frames", "-of", "json", video], capture=True)
    return int(json.loads(out)["streams"][0]["nb_read_frames"])


def esc(p):
    return str(Path(p).resolve()).replace("'", "'\\''")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--cover", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep", action="store_true", help="保留临时目录")
    a = ap.parse_args()
    if not Path(a.video).exists() or not Path(a.cover).exists():
        sys.exit("video / cover 不存在")
    W, H, nf = probe(a.video)
    nf0 = count_frames(a.video)
    tmp = Path(tempfile.mkdtemp(prefix="embed_cover_"))
    try:
        cseg = tmp / "cover.mp4"
        sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", a.cover, "-frames:v", "1",
            "-vf", f"scale={W}:{H}:flags=lanczos:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1"]
           + ENC + [str(cseg)])
        lst = tmp / "list.txt"
        lst.write_text(f"file '{esc(cseg)}'\nfile '{esc(a.video)}'\n", encoding="utf-8")
        vt = tmp / "video_track.mp4"
        sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vt)])
        # 音频：原音轨 -> 前置 1 帧静音
        aw = tmp / "a.wav"
        sh(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(aw)])
        nsamp = round(48000 / 30)
        ash = tmp / "aud_shift.wav"
        sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{nsamp / 48000:.8f}", "-i", "anullsrc=r=48000:cl=stereo",
            "-i", str(aw), "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1", "-c:a", "pcm_s16le", str(ash)])
        # 合成并输出
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(vt), "-i", str(ash), "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", a.out])
        nf1 = count_frames(a.out)
        print(f"OK {a.out}  frames {nf0} -> {nf1} (expect {nf0 + 1})  size={Path(a.out).stat().st_size}")
        if nf1 != nf0 + 1:
            sys.exit(f"帧数异常: {nf1} != {nf0 + 1}")
        # 首帧校验提示
        print("校验建议: ffmpeg -i out -vf \"select=eq(n\\,0)\" -frames:v 1 f0.png 与封面比对；第 2 帧应等于原视频第 1 帧")
    finally:
        if a.keep:
            print("临时目录保留:", tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
