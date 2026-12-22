#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""口播剪辑表 EDL：把「保留区间」算出来并生成源时间→成片时间的映射。

用法:
  python3 build_edl.py --dur 148.90 --start 0.28 --end 148.10 \
      --removals "13.60-13.82,19.19-19.54,45.12-48.18" [--out edl.json] [--pad 0.0]

removals = 要删掉的源时间区间（重录口误段 + 停顿压缩段），逗号分隔。
start/end = 首尾裁剪（去掉首尾杂音）。
产出 edl.json: {"total": 成片秒数, "segs":[{"start","end","src_in","src_out","dur"}]}
"""
import argparse, json


def build(dur, start, end, removals, pad=0.0):
    segs, cur = [], start
    for a, b in sorted(removals):
        a, b = max(start, a), min(end, b)
        if b <= a:
            continue
        if a > cur:
            segs.append((cur, a))
        cur = max(cur, b)
    if cur < end:
        segs.append((cur, end))
    out, t = [], 0.0
    for a, b in segs:
        d = b - a
        out.append({"start": round(t + pad, 3), "end": round(t + pad + d, 3),
                    "src_in": round(a, 3), "src_out": round(b, 3), "dur": round(d, 3)})
        t += d + pad
    return {"total": round(t, 3), "segs": out}


def src2final(segs, ts):
    for s in segs:
        if s["src_in"] - 1e-6 <= ts <= s["src_out"] + 1e-6:
            return round(s["start"] + (ts - s["src_in"]), 3)
    best = min(segs, key=lambda s: min(abs(ts - s["src_in"]), abs(ts - s["src_out"])))
    return best["start"] if ts < best["src_in"] else best["end"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--removals", default="")
    ap.add_argument("--pad", type=float, default=0.0)
    ap.add_argument("--out", default="edl.json")
    ap.add_argument("--keys", default="", help="可选：逗号分隔源时间点，打印映射结果")
    a = ap.parse_args()
    end = a.end if a.end is not None else a.dur
    rem = []
    for part in a.removals.replace(" ", "").split(","):
        if not part:
            continue
        x, y = part.split("-")
        rem.append((float(x), float(y)))
    edl = build(a.dur, a.start, end, rem, pad=a.pad)
    json.dump(edl, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("TOTAL", edl["total"], "segments", len(edl["segs"]))
    for s in edl["segs"]:
        print(s)
    for k in [x for x in a.keys.split(",") if x.strip()]:
        print(f"src {float(k):6.2f} -> final {src2final(edl['segs'], float(k)):6.2f}")
