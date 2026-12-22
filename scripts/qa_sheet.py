#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抽帧拼 QA 联系表（检查场景衔接、字幕、构图）。

用法: python3 qa_sheet.py <video> <t1,t2,...> <name> [cols=4]
产出: qa/<name>.jpg
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw


def main():
    if len(sys.argv) < 4:
        sys.exit("用法: python3 qa_sheet.py <video> <t1,t2,...> <name> [cols=4]")
    video, ts, name = sys.argv[1], [float(x) for x in sys.argv[2].split(",")], sys.argv[3]
    cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    os.makedirs("qa", exist_ok=True)
    ims = []
    for i, t in enumerate(ts):
        p = f"qa/{name}_{i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video,
                        "-frames:v", "1", "-vf", "scale=300:533", p], check=True)
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 86, 22], fill=(0, 0, 0)); d.text((4, 4), f"{t:.1f}s", fill=(255, 255, 0))
        ims.append(im)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 300, rows * 533), (10, 10, 10))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 300, (i // cols) * 533))
    sheet.save(f"qa/{name}.jpg", quality=88)
    print("sheet", name, len(ts))


if __name__ == "__main__":
    main()
