#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从逐句字幕自动起草分镜：切场景 + 判 full/demo + 抽数字/品项线索 → 分镜草稿。

用法:
  python3 plan_scenes.py --captions captions.json --out-scenes scene_frames.draft.json \
      --out-md storyboard.md [--fps 30] [--target 9.0] [--min 4.5] [--max 13.5] \
      [--hook 4.2] [--end 2.3] [--demo-ratio 0.72]

思路（是草稿不是定稿，最终由设计者改）：
  1) 按字幕间隙/提示词/时长把 76 条字幕聚成 8–16 个场景；
  2) 每场按「证据词 vs 判断词」初判 demo/full，再强制：首场 full、末场 full、不连续 full，
     并按目标 demo 时长占比微调；
  3) 输出 scene_frames.draft.json（与 scene_frames.json 同结构，可直接给 render/compose）
     与 storyboard.md（时间码、字幕文本、要点数字、建议标题），供逐场写 scenes_s*.js。
"""
import argparse
import json
import re


def plain(html):
    out = []
    for m in re.finditer(r"\{\s*(\w?)\s*:\s*([^}]*)\}|<br\s*/?>|([^<{]+)", html):
        if m.group(0).startswith("<br"):
            continue
        seg = m.group(2) if m.group(1) is not None else m.group(3)
        if seg:
            out.append(seg)
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--captions", required=True)
    ap.add_argument("--out-scenes", default="scene_frames.draft.json")
    ap.add_argument("--out-md", default="storyboard.md")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--target", type=float, default=8.2)
    ap.add_argument("--min", dest="mn", type=float, default=4.2)
    ap.add_argument("--max", dest="mx", type=float, default=11.0)
    ap.add_argument("--hook", type=float, default=4.2)
    ap.add_argument("--end", type=float, default=2.3)
    ap.add_argument("--demo-ratio", type=float, default=0.72)
    a = ap.parse_args()

    caps = sorted(json.load(open(a.captions, encoding="utf-8")), key=lambda c: c["a"])
    texts = [plain(c["html"]) for c in caps]
    n = len(caps)
    content_end = round(caps[-1]["b"], 3)

    CUES = ("那", "但是", "但", "其实", "先说", "第二", "第一", "为什么", "怎么办", "接下来",
            "所以", "记住", "最后", "另外", "我们", "你看", "关键", "问题", "好，" , "好,")
    DEMO_KW = ("表", "数据", "算", "库存", "出库", "方案", "对比", "时间轴", "笔", "盒", "天", "周",
               "月", "条", "单", "类", "数字", "%", "份", "期", "记录", "清单", "核对", "算下来")
    FULL_KW = ("我认为", "我觉得", "判断", "其实", "不是", "而是", "记住", "说白了", "所以", "真正",
               "我的经验", "问题不在", "根本", "反而", "恰恰", "关键", "光看", "下不了", "结论",
               "对错", "真相", "不行了", "重构", "流程", "带走")

    # ---------- 1) 切场景（DP：句级边界，时长贴近目标、优先落在语气停顿/转折处） ----------
    def t_end(j):
        return content_end if j == n - 1 else caps[j]["b"]

    def bscore(k):
        """在 caption k 之前切一刀的代价（越小越自然）。"""
        gap = caps[k]["a"] - caps[k - 1]["b"]
        if gap >= 0.10:
            return 0.0
        if texts[k].startswith(CUES):
            return 0.35
        if texts[k - 1][-1:] in "？?！!" or texts[k - 1][-1:] in "。":
            return 0.6
        return 1.0

    INF = 1e9
    dp = [INF] * (n + 1)
    pre = [-1] * (n + 1)
    dp[0] = 0.0
    for j in range(n):                       # 段 [i..j]
        for i in range(j, -1, -1):
            dur = t_end(j) - (0.0 if i == 0 else caps[i]["a"])
            if i > 0 and dur > a.mx + 1.5:
                continue
            if i == 0:
                tgt, mx = min(a.target, a.hook), a.hook + 2.2
            elif j == n - 1:
                tgt, mx = a.target, a.mx + 1.2
            else:
                tgt, mx = a.target, a.mx
            c = ((dur - tgt) / tgt) ** 2 * 5.0
            if dur < a.mn:
                c += (a.mn - dur) ** 2 * 6.0
            if dur > mx:
                c += (dur - mx) ** 2 * 8.0
            if j < n - 1:
                c += bscore(j + 1)
            if dp[i] + c < dp[j + 1]:
                dp[j + 1] = dp[i] + c
                pre[j + 1] = i
    groups = []
    k = n
    while k > 0:
        i = pre[k]
        if i < 0:
            i = 0
        groups.append((i, k - 1))
        k = i
    groups.reverse()

    # ---------- 2) full / demo ----------
    def scores(s0, s1):
        t = "".join(texts[s0:s1 + 1])
        d = sum(t.count(k) for k in DEMO_KW)
        f = sum(t.count(k) for k in FULL_KW)
        return d, f

    types = []
    for i, (s0, s1) in enumerate(groups):
        d, f = scores(s0, s1)
        types.append("full" if f >= 2 and f > d * 0.6 else "demo")
    types[0] = "full"
    for i in range(len(groups)):
        s0, s1 = groups[i]
        dur = caps[s1]["b"] - caps[s0]["a"]
        if dur <= 6.5 and any(k in texts[s0] for k in ("大家好", "我是李刚", "我是")):
            types[i] = "full"
    if len(types) > 1:
        types[-1] = "full"
    # 不连续 full（除首尾外，中间 full 之间至少隔一个 demo）
    for i in range(1, len(types) - 1):
        if types[i] == "full" and types[i - 1] == "full":
            types[i] = "demo"
    # 中间 full 每场限长（观点句一般短），超 7.5s 改 demo
    for i in range(1, len(types) - 1):
        dur = caps[groups[i][1]]["b"] - caps[groups[i][0]]["a"]
        if types[i] == "full" and dur > 7.5:
            types[i] = "demo"
    # 按目标占比微调（demo 时长 / 正片时长）
    def ratio():
        d = sum(caps[groups[i][1]]["b"] - caps[groups[i][0]]["a"] for i, ty in enumerate(types) if ty == "demo")
        tot = sum(caps[g1]["b"] - caps[g0]["a"] for g0, g1 in groups)
        return d / max(1e-6, tot)

    for _ in range(30):
        r = ratio()
        if r < a.demo_ratio - 0.04:
            # 把最长的单个 full 中段翻成 demo
            cand = [(caps[groups[i][1]]["b"] - caps[groups[i][0]]["a"], i)
                    for i in range(1, len(types) - 1) if types[i] == "full"]
            if not cand:
                break
            types[max(cand)[1]] = "demo"
        elif r > a.demo_ratio + 0.06:
            cand = [(caps[groups[i][1]]["b"] - caps[groups[i][0]]["a"], i)
                    for i in range(1, len(types) - 1) if types[i] == "demo"]
            if not cand:
                break
            _, i = min(cand)          # 最短的 demo 提为 full
            types[i] = "full"
        else:
            break

    # ---------- 3) 输出 ----------
    fps = a.fps
    scenes = []
    t_prev = 0
    for i, (s0, s1) in enumerate(groups):
        t0 = caps[s0]["a"] if i > 0 else 0.0
        t1 = caps[s1]["b"] if i < len(groups) - 1 else content_end
        fa = round(t0 * fps); fb = round(t1 * fps)
        if i == 0:
            fa = 0
        if fa < t_prev:
            fa = t_prev
        seg_txt = "".join(texts[s0:s1 + 1])
        nums = re.findall(r"\d+(?:\.\d+)?\s*(?:%|盒|天|条|台|人|家|笔|周|月|次|个|万|元)?", seg_txt)
        nums = [x.strip() for x in nums if x.strip()][:6]
        head = texts[s0].replace("？", "").replace("，", "·").replace("。", "")
        scenes.append({
            "id": f"s{i}", "type": types[i], "fa": fa, "fb": fb,
            "a": round(t0, 2), "b": round(t1, 2),
            "caps": [s0, s1],
            "overline": head[:14],
            "numbers": nums,
        })
        t_prev = fb

    # 片尾 end
    if a.end > 0:
        fa = scenes[-1]["fb"]; fb = fa + round(a.end * fps)
        scenes.append({"id": f"s{len(scenes)}", "type": "end", "fa": fa, "fb": fb,
                       "a": round(fa / fps, 2), "b": round(fb / fps, 2),
                       "caps": [], "overline": "片尾 · 资料领取", "numbers": []})

    json.dump([{k: s[k] for k in ("id", "type", "fa", "fb")} for s in scenes],
              open(a.out_scenes, "w", encoding="utf-8"), ensure_ascii=False)

    total = scenes[-1]["fb"] / fps
    demo_t = sum(s["fb"] - s["fa"] for s in scenes if s["type"] == "demo") / fps
    full_t = sum(s["fb"] - s["fa"] for s in scenes if s["type"] == "full") / fps

    md = ["# 分镜草稿（plan_scenes.py 自动生成，需人工/设计者改定）", "",
          f"- 正片 {total:.2f}s ／ {len(scenes)} 场：demo {demo_t:.1f}s（{demo_t / total * 100:.0f}%）、"
          f"full {full_t:.1f}s（{full_t / total * 100:.0f}%）",
          f"- 场景表：`{a.out_scenes}`", "",
          "| 场 | 类型 | 时间码 | 时长 | 字幕区间 | 建议标题（overline） | 数字线索 |", "|---|---|---|---|---|---|---|"]
    for s in scenes:
        md.append(f"| {s['id']} | {s['type']} | {s['a']:.2f}–{s['b']:.2f} | {s['b'] - s['a']:.1f}s | "
                  f"#{s['caps'][0] if s['caps'] else '-'}–#{s['caps'][1] if s['caps'] else '-'} | "
                  f"{s['overline']} | {' / '.join(s['numbers']) or '-'} |")
    md += ["", "## 逐场台词", ""]
    for s in scenes:
        if not s["caps"]:
            continue
        md.append(f"### {s['id']} · {s['type']} · {s['a']:.2f}–{s['b']:.2f}s")
        for k in range(s["caps"][0], s["caps"][1] + 1):
            md.append(f"- `{caps[k]['a']:.2f}` {texts[k]}")
        md.append("")
    open(a.out_md, "w", encoding="utf-8").write("\n".join(md))
    print(f"plan OK scenes={len(scenes)} demo={demo_t:.1f}s full={full_t:.1f}s -> {a.out_scenes} / {a.out_md}")


if __name__ == "__main__":
    main()
