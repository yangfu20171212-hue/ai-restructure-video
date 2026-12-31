#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给每条字幕补「逐字时间」ct[]（成片时间），供逐字点亮字幕使用。

用法:
  python3 cap_timing.py --captions captions.json --words audio_words.json --edl edl.json
                        [--out captions_timed.json] [--inplace]

- captions.json : [{"a":..,"b":..,"html":"..."}]
- audio_words.json : mlx_whisper --word-timestamps 的输出（segments[].words[{start,end,word}]，源时间）
- edl.json : {"total":..,"segs":[{"start","end","src_in","src_out","dur"}]} 成片时间→源时间映射
做法: 把字幕时间窗内的口播词按时间顺序取出，按其字符数把字幕文本的字符按比例分给各词，
      每个字的时间 = 所在词内按字数线性插值；无词命中时退回窗内线性分布。
产出: 每条字幕加 "ct": [t0, t1, ...]（字符级时间，与 html 去标签后的字符序列一一对应）。
"""
import argparse
import json
import re
import sys


def final2src(segs, t):
    for s in segs:
        if s["start"] - 1e-6 <= t <= s["end"] + 1e-6:
            return s["src_in"] + (t - s["start"])
    return None


def src2final(segs, t):
    for s in segs:
        if s["src_in"] - 1e-6 <= t <= s["src_out"] + 1e-6:
            return s["start"] + (t - s["src_in"])
    return None


def plain(html):
    """字幕 html → 显示字符序列（与 JS capTokens 的切分一致：去 {x:..} 标签、<br> 保留为换行不计字）。"""
    out = []
    for m in re.finditer(r"\{\s*(\w?)\s*:\s*([^}]*)\}|<br\s*/?>|([^<{]+)", html):
        if m.group(0).startswith("<br"):
            continue
        seg = m.group(2) if m.group(1) is not None else m.group(3)
        if seg:
            out.extend(list(seg))
    return out


def load_words(path):
    w = json.load(open(path, encoding="utf-8"))
    if isinstance(w, list) and w and "w" in w[0]:
        # 扁平表 [{w,s,e}]（audio_words.json）
        out = [{"s": float(x["s"]), "e": float(x["e"]), "w": (x.get("w") or "").strip()}
               for x in w if (x.get("w") or "").strip()]
        out.sort(key=lambda x: x["s"])
        return out
    segs = w["segments"] if isinstance(w, dict) else w
    out = []
    for s in segs:
        for x in s.get("words", []):
            t = x.get("word", "").strip()
            if t:
                out.append({"s": float(x["start"]), "e": float(x["end"]), "w": t})
    out.sort(key=lambda x: x["s"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--captions", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--edl", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--inplace", action="store_true")
    ap.add_argument("--min-char-dur", type=float, default=0.065)
    a = ap.parse_args()

    caps = json.load(open(a.captions, encoding="utf-8"))
    segs = json.load(open(a.edl, encoding="utf-8"))["segs"]
    words = load_words(a.words)

    # 口播词 → 成片时间
    fwords = []
    for w in words:
        fs, fe = src2final(segs, w["s"]), src2final(segs, w["e"])
        if fs is None:
            fs = src2final(segs, w["s"] + 0.01)
        if fe is None:
            fe = src2final(segs, w["e"] - 0.01)
        if fs is None or fe is None:
            continue
        fwords.append({"s": fs, "e": max(fs + 0.04, fe), "w": w["w"]})

    miss = 0
    for i, c in enumerate(caps):
        chars = plain(c["html"])
        n = len(chars)
        if n == 0:
            c["ct"] = []
            continue
        a0, b0 = c["a"], c["b"]
        sel = [w for w in fwords if w["e"] > a0 - 0.05 and w["s"] < b0 + 0.05]
        ct = [None] * n
        if sel:
            tot = sum(len(list(w["w"])) for w in sel)
            cum = 0
            for w in sel:
                wl = len(list(w["w"]))
                ws, we = max(a0, w["s"]), min(b0, w["e"])
                for k in range(wl):
                    # 该字对应字幕里的字符序号（按总字数比例映射）
                    idx = int((cum + k + 0.5) / tot * n)
                    if 0 <= idx < n and ct[idx] is None:
                        t = ws + (we - ws) * ((k + 0.5) / wl)
                        ct[idx] = t
                cum += wl
        # 填充未命中的字符：在窗内线性插值（以已知点为锚）
        known = [k for k in range(n) if ct[k] is not None]
        if not known:
            spread = max(0.2, (b0 - a0) - 0.12)
            ct = [a0 + 0.02 + spread * k / max(1, n) for k in range(n)]
            miss += 1
        else:
            # 首尾外推
            for k in range(0, known[0]):
                ct[k] = max(a0, ct[known[0]] - 0.07 * (known[0] - k))
            for k in range(known[-1] + 1, n):
                ct[k] = min(b0 - 0.05, ct[known[-1]] + 0.07 * (k - known[-1]))
            for p in range(len(known) - 1):
                k1, k2 = known[p], known[p + 1]
                for k in range(k1 + 1, k2):
                    ct[k] = ct[k1] + (ct[k2] - ct[k1]) * (k - k1) / (k2 - k1)
        # 尾部压缩：最后一个字最迟在 b-0.12 点亮，留出整句可读时间
        hi = b0 - 0.12
        mx = max(ct)
        if mx > hi and mx > a0:
            k = (hi - a0) / (mx - a0)
            k = max(0.55, k)
            ct = [a0 + (x - a0) * k for x in ct]
        # 单调 + 限幅
        ct = [max(a0, min(b0 - 0.08, x)) for x in ct]
        for k in range(1, n):
            if ct[k] < ct[k - 1]:
                ct[k] = ct[k - 1]
        c["ct"] = [round(x, 3) for x in ct]

    out = a.captions if a.inplace else (a.out or "captions_timed.json")
    json.dump(caps, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"cap_timing OK  caps={len(caps)} words={len(fwords)} fallback(linear)={miss} -> {out}")


if __name__ == "__main__":
    main()
