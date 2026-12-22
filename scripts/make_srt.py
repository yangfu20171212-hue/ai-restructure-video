#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 ui/data.js 的 CAPS 生成 SRT 字幕。

用法: python3 make_srt.py [out.srt]
"""
import json
import re
import sys

CAPS = json.loads(open("ui/data.js", encoding="utf-8").read().split("const CAPS=")[1].split(";\nconst SCENES=")[0])


def clean(h):
    h = re.sub(r"<br\s*/?>", "\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = re.sub(r"\{\s*\w?\s*:\s*([^}]+)\}", r"\1", h)
    return h.strip()


def ts(t):
    ms = int(round(t * 1000))
    h = ms // 3600000; ms %= 3600000
    m = ms // 60000; ms %= 60000
    sec = ms // 1000; ms %= 1000
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else "out_subtitles.srt"
    out = []
    for i, c in enumerate(CAPS):
        out.append(f"{i + 1}\n{ts(c['a'])} --> {ts(c['b'])}\n{clean(c['html'])}\n")
    open(out_path, "w", encoding="utf-8").write("\n".join(out))
    print("srt ok", len(out), "->", out_path)
