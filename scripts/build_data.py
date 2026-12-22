#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合成 ui/data.js：EP 标识（工作台模块 / AI 助手段位）+ CAPS 字幕 + SCENES 场景帧表。

用法:
  python3 build_data.py --captions captions.json --scenes scene_frames.json --out ui/data.js \
      [--module "库存管理|玻尿酸 1ml"] [--ai "库存分析助手"]

说明:
  captions.json = [{"a":起始秒,"b":结束秒,"html":"文案 {t:蓝}{y:黄}{a:琥珀}{m:薄荷}{r:红}<br>"}]
  scene_frames.json = [{"id","type":"full|demo|end","fa","fb"}]  fa/fb 为成片帧号
  --module 用 | 分隔两段：第一段=模块名（高亮），第二段=当前对象/品项（如 玻尿酸 1ml）
  输出格式保持 "const CAPS=...;\nconst SCENES=...;"，make_srt.py 依赖该分隔。
"""
import argparse, json, sys


def plain_chars(html):
    """字幕 html 去标签后的字符列表（与 common.js capTokens 一致）。"""
    import re
    out = []
    for m in re.finditer(r"\{\s*(\w?)\s*:\s*([^}]*)\}|<br\s*/?>|([^<{]+)", html):
        if m.group(0).startswith("<br"):
            continue
        seg = m.group(2) if m.group(1) is not None else m.group(3)
        if seg:
            out.extend(list(seg))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--captions", required=True)
    ap.add_argument("--scenes", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--module", default="")
    ap.add_argument("--ai", default="")
    a = ap.parse_args()
    caps = json.load(open(a.captions, encoding="utf-8"))
    scenes = json.load(open(a.scenes, encoding="utf-8"))

    # --- 校验 ---
    errs, warns = [], []
    caps = sorted(caps, key=lambda c: c["a"])
    for i, c in enumerate(caps):
        if not ("a" in c and "b" in c and "html" in c):
            errs.append(f"字幕 #{i} 缺字段 a/b/html")
            continue
        if c["b"] <= c["a"]:
            errs.append(f"字幕 #{i} b<=a: {c}")
        if i > 0 and c["a"] < caps[i - 1]["b"] - 0.011:
            warns.append(f"字幕 #{i-1}→#{i} 重叠 {caps[i-1]['b']:.2f} > {c['a']:.2f}（画面会叠显）")
    scenes = sorted(scenes, key=lambda s: s["fa"])
    t = 0
    for s in scenes:
        if s["fa"] != t:
            errs.append(f"场景 {s['id']} 起点 {s['fa']} ≠ 上一场景末帧 {t}（帧不连续）")
        if s["fb"] <= s["fa"]:
            errs.append(f"场景 {s['id']} fb<=fa")
        t = s["fb"]
    last_t = t / 30.0
    for i, c in enumerate(caps):
        # 字幕末条不能超过成片末（片尾是 UI）
        if c["b"] > last_t + 0.05:
            warns.append(f"字幕 #{i} 结束 {c['b']:.2f} 超过正片末 {last_t:.2f}")
    # 逐字时间 ct 校验（可选字段：有则长度必须等于字幕字符数）
    for i, c in enumerate(caps):
        if "ct" in c:
            nch = len(plain_chars(c["html"]))
            if len(c["ct"]) != nch:
                warns.append(f"字幕 #{i} ct 长度 {len(c['ct'])} ≠ 字符数 {nch}（该条会退回线性点亮）")
    if errs:
        print("ERROR:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    for w in warns:
        print("WARN:", w)

    out = ""
    if a.module or a.ai:
        out += "var EP_MODULE=%s;var EP_AI=%s;\n" % (json.dumps(a.module, ensure_ascii=False), json.dumps(a.ai, ensure_ascii=False))
    out += "const CAPS=%s;\nconst SCENES=%s;\n" % (
        json.dumps(caps, ensure_ascii=False), json.dumps(scenes, ensure_ascii=False))
    open(a.out, "w", encoding="utf-8").write(out)
    print(f"data.js OK  caps={len(caps)} scenes={len(scenes)} total={last_t:.2f}s -> {a.out}"
          + (f" ({len(warns)} 条 WARN)" if warns else ""))


if __name__ == "__main__":
    main()
