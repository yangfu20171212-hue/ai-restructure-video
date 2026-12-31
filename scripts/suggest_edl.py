#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""口播 EDL 候选自动建议：重录/重复开头 + 长停顿 + 首尾空白（只出建议，不直接剪）。

输入：
  --whisper audio_words.json   transcribe.py 产出（segments[].words 词级时间戳）
  --wav audio.wav              可选：16k 单声道，用于首尾静音测量
  --dur 148.90                 可选：源片时长（默认取 wav 时长）

输出：控制台清单 + 可选 --out candidates.json
  重录/重复表述：同一句话后面又被重说（≥4 字公共前缀），前一遍整句标为候选删除
  长停顿：词间空隙 > --min-gap（默认 0.6s），删到保留 --pad（默认 0.16s）缓冲
  首尾空白：wav RMS 首次/末次超过阈值的点

用法：
  python3 suggest_edl.py --whisper audio_words.json --wav audio.wav --out candidates.json
  # 人工复核后把确认的区间填进 build_edl.py --removals
"""
import argparse, json, re, sys, wave
import numpy as np


def load_words(path):
    d = json.load(open(path, encoding="utf-8"))
    ws = []
    if isinstance(d, list) and d and "w" in d[0]:
        # 扁平表 [{w,s,e}]（audio_words.json）
        for w in d:
            t = (w.get("w") or "").strip()
            if t:
                ws.append({"w": t, "s": float(w["s"]), "e": float(w["e"])})
    else:
        segs = d.get("segments") if isinstance(d, dict) else d
        for s in segs:
            for w in s.get("words", []):
                t = (w.get("word") or "").strip()
                if t:
                    ws.append({"w": t, "s": float(w["start"]), "e": float(w["end"])})
    ws.sort(key=lambda x: x["s"])
    return ws


def wav_span(path, thresh_db=-28.0, win=0.02):
    w = wave.open(path, "rb")
    sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    step = max(1, int(sr * win))
    k = len(x) // step
    rms = np.sqrt((x[: k * step].reshape(k, step) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms + 1e-12)
    hot = np.where(db > thresh_db)[0]
    if len(hot) == 0:
        return None
    return hot[0] * win, min(len(x) / sr, (hot[-1] + 1) * win)


def repeated_takes(ws, min_chars=4, max_back=10.0, min_ratio=0.7, max_gap=2.6, max_dur=4.2):
    """找「同一句被重说」的候选：前一遍整句（到自然停顿为止）建议删除。"""
    text = "".join(x["w"] for x in ws)
    wpos, acc = [], 0
    for x in ws:
        wpos.append(acc); acc += len(x["w"])
    out, used = [], set()
    for i, x in enumerate(ws):
        if i in used:
            continue
        p = wpos[i]; best = None
        for j in range(i + 1, len(ws)):
            if ws[j]["s"] - ws[i]["s"] > max_back:
                break
            q = wpos[j]; l = 0
            while p + l < len(text) and q + l < len(text) and text[p + l] == text[q + l] and l < 40:
                l += 1
            if l < min_chars:
                continue
            last_char = p + l - 1
            k = i
            while k + 1 < len(ws) and wpos[k] + len(ws[k]["w"]) - 1 < last_char:
                k += 1
            # 顺延到这一遍说完（连续无 >=0.35s 停顿），但不越过下一遍起点
            while k + 1 < j and (ws[k + 1]["s"] - ws[k]["e"]) < 0.35:
                k += 1
            cand = {"type": "repeat", "a": round(max(0.0, ws[i]["s"] - 0.06), 2),
                    "b": round(ws[k]["e"] + 0.10, 2),
                    "first": text[p:p + l + 3], "second_at": round(ws[j]["s"], 2),
                    "second": text[q:q + l + 3]}
            earlier = text[p:wpos[k] + len(ws[k]["w"])]
            ratio = l / max(1, len(earlier))
            gap = ws[j]["s"] - ws[k]["e"]
            dur_ = ws[k]["e"] - ws[i]["s"]
            if ratio < min_ratio or gap > max_gap or dur_ > max_dur:
                continue
            if best is None or cand["b"] > best["b"]:
                best = cand
        if best and best["b"] - best["a"] >= 0.25:
            out.append(best)
            for k in range(i, len(ws)):
                if ws[k]["s"] < best["b"]:
                    used.add(k)
                else:
                    break
    return out


def silences(ws, dur, min_gap=0.6, pad=0.16, min_keep=0.12):
    out = []
    for k in range(len(ws) - 1):
        g0, g1 = ws[k]["e"], ws[k + 1]["s"]
        gap = g1 - g0
        if gap >= min_gap:
            a, b = g0 + pad, g1 - pad
            if b - a >= min_keep:
                out.append({"type": "gap", "a": round(a, 2), "b": round(b, 2),
                            "gap": round(gap, 2), "after": ws[k]["w"], "before": ws[k + 1]["w"]})
    return out


FILLERS = re.compile(r"^(嗯+|呃+|额+|啊+|哦+|唔+|唉+)$")


def fillers(ws):
    out = []
    for x in ws:
        if FILLERS.match(x["w"]) and (x["e"] - x["s"]) <= 0.55:
            out.append({"type": "filler", "a": round(max(0, x["s"] - 0.05), 2),
                        "b": round(x["e"] + 0.08, 2), "word": x["w"]})
    return out


def merge(rows, min_len=0.10):
    rows = sorted(rows, key=lambda r: (r["a"], r["b"]))
    out = []
    for r in rows:
        if out and r["a"] <= out[-1]["b"] + 0.02:
            prev = out[-1]
            prev["b"] = max(prev["b"], r["b"])
            if r["type"] != prev["type"]:
                prev["type"] = prev["type"] + "+" + r["type"]
            prev.setdefault("note", []).append(r.get("first") or r.get("word") or "")
            continue
        out.append(dict(r))
    return [r for r in out if r["b"] - r["a"] >= min_len]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--whisper", required=True)
    ap.add_argument("--wav", default="")
    ap.add_argument("--dur", type=float, default=0.0)
    ap.add_argument("--min-gap", type=float, default=0.45)
    ap.add_argument("--pad", type=float, default=0.15)
    ap.add_argument("--min-chars", type=int, default=4)
    ap.add_argument("--no-fillers", action="store_true")
    ap.add_argument("--wav-thresh", type=float, default=-28.0, help="首尾静音阈值 dBFS（默认 -28）")
    ap.add_argument("--out", default="candidates.json")
    a = ap.parse_args()

    ws = load_words(a.whisper)
    if not ws:
        sys.exit("没有读到词级时间戳（确认 whisper 输出带 words）")
    dur = a.dur
    head = tail = None
    if a.wav:
        sp = wav_span(a.wav, a.wav_thresh)
        if sp:
            dur = dur or sp[1]
            head, tail = sp
    dur = dur or ws[-1]["e"] + 0.3

    reps = repeated_takes(ws, a.min_chars)
    gaps = silences(ws, dur, a.min_gap, a.pad)
    fills = [] if a.no_fillers else fillers(ws)
    rows = merge(reps + gaps + fills)

    print(f"# 词数 {len(ws)} · 语音 {ws[0]['s']:.2f}–{ws[-1]['e']:.2f}s · 源片 {dur:.2f}s")
    if head is not None:
        print(f"# 首尾静音（{a.wav_thresh:.0f} dBFS）：建议 --start {max(0.0, head - 0.03):.2f} --end {min(dur, tail + 0.02):.2f}")
    kinds = {"repeat": "重录/重复", "gap": "长停顿", "filler": "语气词", "repeat+gap": "重复+停顿", "gap+repeat": "停顿+重复"}
    for i, r in enumerate(rows, 1):
        tag = kinds.get(r["type"], r["type"])
        extra = ""
        if "repeat" in r["type"]:
            extra = f" | 前遍「{r.get('second') or r.get('first','')}」→ 后遍@{r.get('second_at','')}"
        if "gap" in r["type"]:
            extra += f" | 空隙 {r.get('gap','')}s"
        print(f"[{i:02d}] {r['a']:7.2f} – {r['b']:7.2f}  ({r['b']-r['a']:.2f}s)  {tag}{extra}")

    rem = ",".join(f"{r['a']:.2f}-{r['b']:.2f}" for r in rows)
    total = sum(r["b"] - r["a"] for r in rows)
    print(f"\n共 {len(rows)} 段可删，合计 {total:.2f}s（源 {dur:.2f}s → 预计 {dur-total:.2f}s）")
    print(f'--removals "{rem}"')
    json.dump({"dur": round(dur, 2), "start": round(max(0.0, head - 0.03), 2) if head else 0.0,
               "end": round(min(dur, tail + 0.02), 2) if tail else round(dur, 2),
               "total_cut": round(total, 2), "candidates": rows},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("->", a.out)


if __name__ == "__main__":
    main()
