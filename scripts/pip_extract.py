#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按人脸轨迹从 base_cut.mp4 抽取圆形画中画 PIP 帧（292x292 透明 PNG）。

前置（在 workdir 下）:
  base_cut.mp4      调色+按 EDL 剪辑后的真人母版（1080x1920, 30fps）
  edl.json          build_edl.py 产出
  face_track.json   track.swift 产出（原始时间，归一化坐标）
  scene_frames.json 场景帧表

用法:
  python3 pip_extract.py --track                     只生成 pip_track.json（平滑后的裁剪中心）
  python3 pip_extract.py '{"fa":126,"fb":392,"out":"pip/s1"}'
  # 批量：生成 NUL 分隔的 jobs 文件后  xargs -0 -P 3 -n 1 python3 pip_extract.py < pip_jobs.bin
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

OUT, CROP, SS = 292, 900, 4
RING_LEFT, RING_TOP = 646, 1088          # ring.png (400x400) 叠加位置，与 compose.py 对应
PIP_LEFT, PIP_TOP = 700, 1142            # 292x292 PIP 叠加位置，占画宽 27.0%


def smooth(y, sig=0.35, dt=0.05):
    k = int(sig * 4 / dt)
    g = np.exp(-0.5 * (np.arange(-k, k + 1) * dt / sig) ** 2)
    g /= g.sum()
    return np.convolve(np.pad(y, (k, k), mode="edge"), g, "valid")


def build_track(write=True):
    edl = json.load(open("edl.json", encoding="utf-8"))
    segs = edl["segs"]
    ft = [r for r in json.load(open("face_track.json", encoding="utf-8")) if r["x"] > 0]
    ts = np.array([r["t"] for r in ft])
    xs = np.array([r["x"] for r in ft]) * 1080
    ys = np.array([r["y"] for r in ft]) * 1920
    TF = np.arange(0, edl["total"], 0.05)

    def f2s(t):
        for s in segs:
            if s["start"] - 1e-9 <= t <= s["end"] + 1e-9:
                return s["src_in"] + (t - s["start"])
        for s in segs:
            if t < s["start"]:
                return s["src_in"]
        return segs[-1]["src_out"]

    srcT = np.array([f2s(t) for t in TF])
    cx = smooth(np.interp(srcT, ts, xs), 0.35)
    cy = smooth(np.interp(srcT, ts, ys), 0.35) + 52      # 裁剪中心略低于人脸中心
    tr = {"TF": TF.tolist(), "cx": cx.tolist(), "cy": cy.tolist()}
    if write:
        json.dump(tr, open("pip_track.json", "w", encoding="utf-8"))
    print("track total", edl["total"], "x", round(float(cx.min()), 1), "~", round(float(cx.max()), 1),
          "y", round(float(cy.min()), 1), "~", round(float(cy.max()), 1))
    return tr


def circular_mask():
    m = Image.new("L", (OUT * SS, OUT * SS), 0)
    ImageDraw.Draw(m).ellipse([0, 0, OUT * SS - 1, OUT * SS - 1], fill=255)
    return m.resize((OUT, OUT), Image.LANCZOS)


def extract(fa, fb, outdir, tr):
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        os.remove(os.path.join(outdir, f))
    n = fb - fa
    mask = circular_mask()
    TF = tr["TF"]; cx = np.array(tr["cx"]); cy = np.array(tr["cy"])
    cmd = ["ffmpeg", "-v", "error", "-i", "base_cut.mp4", "-vf",
           f"trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    for i in range(n):
        buf = p.stdout.read(1080 * 1920 * 3)
        if len(buf) < 1080 * 1920 * 3:
            raise RuntimeError(f"short frame {i}")
        img = Image.frombuffer("RGB", (1080, 1920), buf, "raw", "RGB", 0, 1)
        t = (fa + i) / 30.0
        X = float(np.interp(t, TF, cx)); Y = float(np.interp(t, TF, cy))
        left = int(round(X - CROP / 2)); top = int(round(Y - CROP / 2))
        left = max(0, min(1080 - CROP, left)); top = max(0, min(1920 - CROP, top))
        c = img.crop((left, top, left + CROP, top + CROP)).resize((OUT, OUT), Image.LANCZOS)
        c.putalpha(mask)
        c.save(os.path.join(outdir, f"{i + 1:05d}.png"))
    p.stdout.close(); p.wait()
    print("done", outdir, n)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    tr = build_track()
    if sys.argv[1] == "--track":
        sys.exit(0)
    params = json.loads(sys.argv[1])
    extract(params["fa"], params["fb"], params["out"], tr)
