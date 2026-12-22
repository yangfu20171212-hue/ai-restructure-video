#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""成片自动验收（机器门控）：规格 / 帧数 / 解码 / faststart / 响度 / 首帧=封面。

用法:
  python3 qa_check.py --video "01_成片_....mp4" --scenes scene_frames.json \
      --cover "02_封面_....png" [--source ORIGINAL.MOV] [--expect-lufs -15.4] \
      [--json qa_report.json]

检查项（任一 FAIL 则退出码 1）:
  1. 规格：1080×1920、30fps、H.264 High、yuv420p、AAC 48k 立体声、BT.709
  2. 帧数 = 正片帧数 + 1（封面第 1 帧）且 = scene_frames 末帧 fb + 1；时长 = 帧数/30 ±0.1s
  3. 全片解码无错误；moov 前置（faststart）
  4. 响度：Integrated LUFS 在 expect±0.6；True Peak ≤ -1.0 dBFS
  5. 第 1 帧 ≈ 封面 PNG（平均绝对差 ≤ 8/255）
  6. 可选 --source：第 2 帧 ≈ 原片第 1 帧（默认覆盖场景下）
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

OK, BAD = [], []


def chk(cond, name, detail=""):
    (OK if cond else BAD).append((name, detail))
    print(("[PASS] " if cond else "[FAIL] ") + name + (("  " + detail) if detail else ""))


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def probe(v):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", v])
    return json.loads(r.stdout)


def frame_png(v, idx, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"select=eq(n\\,{idx})", "-frames:v", "1", out])


def mean_diff(a, b):
    ia = np.array(Image.open(a).convert("RGB")).astype(np.int16)
    ib = np.array(Image.open(b).convert("RGB")).astype(np.int16)
    if ia.shape != ib.shape:
        ib = np.array(Image.open(b).convert("RGB").resize((ia.shape[1], ia.shape[0]))).astype(np.int16)
    return float(np.abs(ia - ib).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--scenes", default="", help="scene_frames.json（算期望帧数/时长）")
    ap.add_argument("--cover", default="", help="封面 PNG（核对第 1 帧）")
    ap.add_argument("--source", default="", help="原片路径（核对第 2 帧 = 原片第 1 帧）")
    ap.add_argument("--expect-lufs", type=float, default=-15.4)
    ap.add_argument("--lufs-tol", type=float, default=0.6)
    ap.add_argument("--pix-diff", type=float, default=8.0)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    v = a.video
    tmp = Path(tempfile.mkdtemp(prefix="qac_"))
    info = probe(v)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = [s for s in info["streams"] if s["codec_type"] == "audio"]
    fmt = info["format"]

    # 1. 规格
    chk(vs["width"] == 1080 and vs["height"] == 1920, "分辨率 1080×1920", f"{vs['width']}×{vs['height']}")
    chk(vs["r_frame_rate"] in ("30/1", "30"), "帧率 30fps", vs["r_frame_rate"])
    chk(vs["codec_name"] == "h264" and vs.get("profile") == "High", "视频 H.264 High", f"{vs['codec_name']} {vs.get('profile')}")
    chk(vs.get("pix_fmt") == "yuv420p", "像素格式 yuv420p", str(vs.get("pix_fmt")))
    chk(vs.get("color_space") == "bt709", "色彩空间 bt709", str(vs.get("color_space")))
    if aus:
        au = aus[0]
        chk(au["codec_name"] == "aac" and int(au["sample_rate"]) == 48000 and au["channels"] == 2,
            "音频 AAC 48k 立体声", f"{au['codec_name']} {au['sample_rate']}Hz {au['channels']}ch")
    else:
        chk(False, "音频轨道存在", "未找到音频流")

    # 2. 帧数 / 时长
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=nb_read_frames", "-of", "default=nw=1:nk=1", v])
    try:
        nf = int(r.stdout.strip().splitlines()[-1])
    except Exception:
        nf = int(vs.get("nb_frames", 0) or 0)
    exp = None
    if a.scenes:
        sc = json.load(open(a.scenes, encoding="utf-8"))
        body = max(s["fb"] for s in sc) - min(s["fa"] for s in sc)
        exp = body + 1
        chk(nf == exp, "帧数 = 正片 + 1 封面帧", f"{nf} vs 期望 {exp}")
    else:
        print(f"[INFO] 帧数 {nf}（未给 --scenes，跳过期望比对）")
    dur = float(fmt["duration"])
    chk(abs(dur - nf / 30.0) <= 0.1, "时长 = 帧数 / 30", f"{dur:.3f}s vs {nf/30.0:.3f}s")

    # 3. 解码 + faststart
    r = run(["ffmpeg", "-v", "error", "-i", v, "-f", "null", "-"])
    chk(r.stderr.strip() == "", "全片解码无错误", (r.stderr.strip()[:120] if r.stderr.strip() else "clean"))
    head = open(v, "rb").read(2_000_000)
    mo, md = head.find(b"moov"), head.find(b"mdat")
    chk(mo > 0 and (md < 0 or mo < md), "faststart（moov 前置）", f"moov@{mo} mdat@{md}")

    # 4. 响度
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    mI = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", r.stderr)
    mP = re.findall(r"Peak:\s*(-?[\d.]+)\s*dBFS", r.stderr)
    lufs = float(mI[-1]) if mI else None
    tp = float(mP[-1]) if mP else None
    if lufs is not None:
        chk(abs(lufs - a.expect_lufs) <= a.lufs_tol, f"响度 ≈ {a.expect_lufs} LUFS", f"I = {lufs} LUFS")
    else:
        chk(False, "响度可测", "ebur128 未返回 I")
    chk(tp is not None and tp <= -1.0, "True Peak ≤ -1.0 dBFS", f"TP = {tp} dBFS")

    # 5. 首帧 = 封面
    f0, f1 = tmp / "f0.png", tmp / "f1.png"
    frame_png(v, 0, str(f0))
    if a.cover:
        d0 = mean_diff(str(f0), a.cover)
        chk(d0 <= a.pix_diff, "第 1 帧 = 封面", f"平均绝对差 {d0:.2f}/255（阈 {a.pix_diff}）")
    else:
        print("[INFO] 未给 --cover，跳过首帧比对")
    # 6. 第 2 帧 = 原片首帧
    if a.source:
        frame_png(v, 1, str(f1))
        s0 = tmp / "s0.png"
        run(["ffmpeg", "-v", "error", "-y", "-i", a.source, "-frames:v", "1",
             "-vf", "scale=1080:1920:flags=lanczos", str(s0)])
        if s0.exists() and f1.exists():
            d1 = mean_diff(str(f1), str(s0))
            print(f"[INFO] 第 2 帧 vs 原片首帧平均绝对差 {d1:.2f}/255（调色差异属正常，参考值）")

    print(f"\n结果：{len(OK)} 项通过，{len(BAD)} 项未通过")
    if a.json:
        json.dump({"video": v, "frames": nf, "duration": dur, "lufs": lufs, "tp": tp,
                   "passed": [k for k, _ in OK], "failed": [k for k, _ in BAD]},
                  open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(0 if not BAD else 1)


if __name__ == "__main__":
    main()
