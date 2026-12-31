#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据一致性校验（V2.5）：口播 ↔ 字幕 ↔ 画面 三向数字比对。

用法（在当期工程目录下运行）:
  python3 check_data_consistency.py [--workdir .] \
      [--words audio_words.json] [--captions captions.json] \
      [--scenes scene_frames.json] [--ui ui/index.html] \
      [--allow data_consistency_allow.json] \
      [--json qa_data_consistency.json] [--no-scene]

规则:
  1. 口播数字 ↔ 字幕数字：双向严格一致（数字+量词归一化：两个=2个、四周=4周、
     四星期=4周、50 %=50%）。多/少任何一个 → FAIL，并给出上下文。
  2. 画面数字 ↔ 口播：演示场景逐场景取末段可见文字，抽出带量词的数字
     （盒/支/天/周/个月/%/人/条/位）。
       · 在口播里出现 → OK（口径一致）
       · 不在口播 → 必须在 --allow 白名单（画面专有模拟细节，人工确认过）→ 否则 FAIL
  3. --write-allow：按当前画面把「画面专有数字」写入白名单（需人工复核后再跑正式校验）。
     allow 文件里不再出现的条目只提示 WARN，不阻断。

退出码: 0 全过；1 有不一致。
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

CN_DIGIT = "零一二三四五六七八九"
ALL_UNITS = ["个月", "盒", "支", "天", "周", "次", "年", "人", "家", "台", "条",
             "倍", "成", "步", "张", "份", "位", "期", "遍", "岁", "个", "%"]
SCENE_UNITS = {"盒", "支", "天", "周", "个月", "%", "人", "条", "位"}
UNIT_CANON = {"星期": "周", "礼拜": "周", "％": "%", "": "个"}


def cn2int(s):
    if s == "两":
        return 2
    if "百" in s:
        a, b = s.split("百", 1)
        v = (CN_DIGIT.index(a) if a in CN_DIGIT and a else 1) * 100
        if b.startswith("十"):
            rest = b[1:]
            v += 10 + (CN_DIGIT.index(rest[0]) if rest and rest[0] in CN_DIGIT else 0)
        elif b:
            v += CN_DIGIT.index(b[0]) * 10 if len(b) > 1 and b[0] in CN_DIGIT else 0
            v += CN_DIGIT.index(b[-1]) if b[-1] in CN_DIGIT else 0
        return v
    if "十" in s:
        a, b = s.split("十", 1)
        t = (CN_DIGIT.index(a) if a in CN_DIGIT and a else 1) * 10
        u = CN_DIGIT.index(b) if b in CN_DIGIT else 0
        return t + u
    if len(s) == 1:
        return CN_DIGIT.index(s) if s in CN_DIGIT else None
    return None


def canon_text(text):
    """中文数字+量词 / 同义量词 → 阿拉伯数字+规范量词；去数字与量词间空白。"""
    t = text
    t = t.translate(str.maketrans("０１２３４５６７８９％", "0123456789%"))
    num = r"[一二两三四五六七八九十百]+"
    unit_alt = "|".join(sorted(ALL_UNITS, key=len, reverse=True))

    def repl(m):
        v = cn2int(m.group(1))
        if v is None:
            return m.group(0)
        u = m.group(2) or "个"
        if u in ("星期", "礼拜"):
            u = "周"
        if u == "":
            u = "个"
        return f"{v}{u}"

    # 四个星期 / 两盒 / 一个月 / 14 天（数字与量词间允许空白）
    t = re.sub(r"(" + num + r")\s*(?:个)?\s*(个月|星期|礼拜|" + unit_alt + r")", repl, t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s+(?=(?:个月|星期|礼拜|" + unit_alt + r"))", r"\1", t)
    return t


TOKEN_RE = re.compile(r"(\d+(?:\.\d+)?)(个月|盒|支|天|周|次|年|人|家|台|条|倍|成|步|张|份|位|期|遍|岁|个|%)")


def num_str(s):
    f = float(s)
    return str(int(round(f))) if abs(f - round(f)) < 1e-9 else ("%g" % f)


def extract_tokens(text, units=None):
    """返回 [{token, num, unit, pos, ctx}]，token 例：56盒 / 4周 / 50%。"""
    t = canon_text(text)
    out = []
    for m in TOKEN_RE.finditer(t):
        n, u = num_str(m.group(1)), m.group(2)
        if u not in ALL_UNITS:
            continue
        if units is not None and u not in units:
            continue
        if u == "支" and t[m.end():m.end() + 1] == "装":
            continue  # 「1 支装」是规格，不是数量口径
        tok = n + u
        a, b = max(0, m.start() - 8), min(len(t), m.end() + 8)
        out.append({"token": tok, "num": n, "unit": u, "pos": m.start(),
                    "ctx": t[a:b].replace("\n", " ")})
    return out


def strip_caption(html):
    h = re.sub(r"\{[^{}]*?:([^{}]*)\}", r"\1", html)
    h = re.sub(r"<br\s*/?>", " ", h)
    h = re.sub(r"<[^>]+>", "", h)
    return h


def load_speech(workdir, words_path):
    p = Path(words_path)
    if not p.is_absolute():
        p = Path(workdir) / p
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and "text" in d:
            return d["text"]
        if isinstance(d, list):
            if d and "w" in d[0]:
                # 扁平表 [{w,s,e}]（audio_words.json）：按词拼接口播全文
                return "".join(x.get("w", "") for x in d)
            return "".join(x.get("text", "") for x in d)
    w = Path(workdir) / "words.txt"
    if w.exists():
        segs = []
        for line in open(w, encoding="utf-8"):
            if line.startswith("##"):
                segs.append(line.split(" ", 2)[-1].strip())
            elif line.strip():
                segs.append(re.sub(r"\[[\d.\-]+\]", "", line).strip())
        return "".join(segs)
    raise FileNotFoundError(f"找不到词级文本：{p} 或 words.txt")


def load_captions(workdir, cap_path):
    p = Path(cap_path)
    if not p.is_absolute():
        p = Path(workdir) / p
    d = json.load(open(p, encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("captions") or d.get("items") or []
    txt = []
    for c in d:
        txt.append(strip_caption(c.get("html") or c.get("text") or ""))
    return "".join(txt)


SCENE_TEXT_JS = r"""
(t) => {
  window.renderFrame(t);
  const root = document.getElementById('root');
  function effVis(el){
    let p = el, op = 1;
    while (p && p !== document.documentElement){
      const c = getComputedStyle(p);
      if (c.display === 'none' || c.visibility === 'hidden') return 0;
      op *= parseFloat(c.opacity || '1');
      p = p.parentElement;
    }
    return op;
  }
  const BLOCK = new Set(['DIV','P','TR','LI','SECTION','H1','H2','H3','H4','BR','TABLE','THEAD','TBODY','UL','OL']);
  let acc = '';
  function walk(node){
    if (node.nodeType === 3){
      const s = node.textContent.replace(/\s+/g, ' ');
      if (s.trim() && effVis(node.parentElement) > 0.2 && node.parentElement.getBoundingClientRect().width > 1) acc += s;
      return;
    }
    if (node.nodeType !== 1) return;
    const tag = node.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE') return;
    for (const ch of node.childNodes) walk(ch);
    if (BLOCK.has(tag)) acc += ' ';
  }
  walk(root);
  return acc.replace(/\s+/g, ' ').trim();
}
"""


def scene_texts(workdir, scenes_path, ui_path):
    from playwright.sync_api import sync_playwright
    scenes = json.load(open(Path(workdir) / scenes_path, encoding="utf-8"))
    ui = Path(workdir) / ui_path
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True,
                              args=["--force-color-profile=srgb", "--disable-lcd-text"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(ui.resolve().as_uri())
        pg.evaluate("document.fonts.ready.then(()=>true)")
        pg.wait_for_timeout(300)
        for sc in scenes:
            if sc.get("type") == "full":
                continue
            fa, fb = sc["fa"], sc["fb"]
            t = (fa + (fb - fa) * 0.96) / 30.0
            out[sc["id"]] = pg.evaluate(SCENE_TEXT_JS, round(t, 5))
        b.close()
    return out


def main():
    ap = argparse.ArgumentParser(description="口播↔字幕↔画面 三向数字一致性校验")
    ap.add_argument("--workdir", default=".")
    ap.add_argument("--words", default="audio_words.json")
    ap.add_argument("--captions", default="captions.json")
    ap.add_argument("--scenes", default="scene_frames.json")
    ap.add_argument("--ui", default="ui/index.html")
    ap.add_argument("--allow", default="data_consistency_allow.json")
    ap.add_argument("--write-allow", action="store_true")
    ap.add_argument("--no-scene", action="store_true")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    W = Path(a.workdir)
    passed, failed, warns = [], [], []

    speech = load_speech(W, a.words)
    caps = load_captions(W, a.captions)
    sp_toks = extract_tokens(speech)
    cp_toks = extract_tokens(caps)
    c_sp = Counter(x["token"] for x in sp_toks)
    c_cp = Counter(x["token"] for x in cp_toks)
    sp_only = list((c_sp - c_cp).elements())
    cp_only = list((c_cp - c_sp).elements())

    def ctx_for(toks, tokens):
        res = []
        for tok in tokens:
            for x in toks:
                if x["token"] == tok:
                    res.append({"token": tok, "ctx": x["ctx"]})
                    break
        return res[:20]

    report = {
        "speech_tokens": len(sp_toks), "caption_tokens": len(cp_toks),
        "speech_only": ctx_for(sp_toks, sp_only), "caption_only": ctx_for(cp_toks, cp_only),
        "scene": {},
    }
    print("== 口播 ↔ 字幕（数字+量词归一化双向比对）==")
    print(f"   口播 {len(sp_toks)} 个数字 / 字幕 {len(cp_toks)} 个数字")
    ok1 = not sp_only
    print(("[PASS] " if ok1 else "[FAIL] ") + "口播里的数字都在字幕中" +
          ("" if ok1 else f"  缺 {len(sp_only)}：{sp_only[:8]}"))
    ok2 = not cp_only
    print(("[PASS] " if ok2 else "[FAIL] ") + "字幕里的数字都来自口播" +
          ("" if ok2 else f"  多 {len(cp_only)}：{cp_only[:8]}"))
    (passed if ok1 else failed).append("口播数字→字幕")
    (passed if ok2 else failed).append("字幕数字→口播")
    if sp_only:
        print("   缺失上下文：" + " | ".join(f"{x['token']}（{x['ctx']}）" for x in ctx_for(sp_toks, sp_only)[:5]))
    if cp_only:
        print("   多余上下文：" + " | ".join(f"{x['token']}（{x['ctx']}）" for x in ctx_for(cp_toks, cp_only)[:5]))

    if not a.no_scene:
        texts = scene_texts(W, a.scenes, a.ui)
        narrated = set(c_sp.keys())
        allow_path = Path(a.allow)
        if not allow_path.is_absolute():
            allow_path = W / allow_path
        allow_raw = []
        allow_note = ""
        if allow_path.exists():
            d = json.load(open(allow_path, encoding="utf-8"))
            allow_raw = d.get("allow", []) if isinstance(d, dict) else d
            allow_note = d.get("note", "") if isinstance(d, dict) else ""
        allow_toks = set()
        for s in allow_raw:
            ts = extract_tokens(s, units=SCENE_UNITS)
            allow_toks |= {x["token"] for x in ts}
        by_scene = {}
        scene_only = set()
        unknown = []
        for sid, txt in texts.items():
            toks = extract_tokens(txt, units=SCENE_UNITS)
            uniq = []
            for x in toks:
                if x["token"] not in uniq:
                    uniq.append(x["token"])
            narr = sorted(t for t in uniq if t in narrated)
            extra = sorted(t for t in uniq if t not in narrated)
            allowed = [t for t in extra if t in allow_toks]
            bad = [t for t in extra if t not in allow_toks]
            scene_only |= set(extra)
            by_scene[sid] = {"tokens": uniq, "narrated": narr, "allowed": allowed, "unknown": bad}
            for t in bad:
                hit = next(x for x in toks if x["token"] == t)
                unknown.append({"scene": sid, "token": t, "ctx": hit["ctx"]})
        stale = sorted(t for t in allow_toks if t not in scene_only)
        report["scene"] = {"by_scene": by_scene, "unknown": unknown,
                          "allow_count": len(allow_toks), "stale_allow": stale}
        print("== 画面 ↔ 口播（演示场景末段可见文字，带量词数字）==")
        print(f"   演示场景 {len(texts)} 个；画面数字去重 {len(scene_only | (set(allow_toks) & scene_only))} 个"
              f"（口播命中 {sum(len(v['narrated']) for v in by_scene.values())} 次去重后）")
        if a.write_allow:
            data = {
                "note": "画面专有（模拟演示细节）数字白名单：口播/字幕未提及，已人工确认。画面若把这些数字改成别的值，校验会 FAIL。",
                "allow": sorted(scene_only - narrated),
            }
            json.dump(data, open(allow_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"[WRITE] 已写入 {allow_path}：{len(data['allow'])} 项 -> {data['allow']}")
            print("          请人工复核这批「画面专有数字」，确认后重新运行正式校验。")
            sys.exit(0)
        if not allow_path.exists() and (scene_only - narrated):
            print(f"[WARN] 未找到白名单 {allow_path}，先按 --write-allow 生成并人工复核")
        ok3 = not unknown
        print(("[PASS] " if ok3 else "[FAIL] ") + "画面数字均来自口播或已确认白名单" +
              ("" if ok3 else f"  未声明 {len(unknown)}：{unknown[:6]}"))
        (passed if ok3 else failed).append("画面数字→口播/白名单")
        if stale:
            warns.append(f"白名单有 {len(stale)} 项在当前画面未出现（可清理）：{stale[:8]}")
            print(f"[WARN] 白名单有 {len(stale)} 项未出现：{stale[:8]}")
        report["allow_path"] = str(allow_path)
        report["allow_note"] = allow_note
        report["narrated_tokens"] = sorted(narrated)

    report.update({"passed": passed, "failed": failed, "warnings": warns})
    if a.json:
        json.dump(report, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n== 数据一致性：PASS {len(passed)} / FAIL {len(failed)} / WARN {len(warns)} ==")
    sys.exit(0 if not failed else 1)


if __name__ == "__main__":
    main()
