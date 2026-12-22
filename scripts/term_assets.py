#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2.8 术语/仪器/产品配图清单工具：从字幕扫出该配图的词 → 生成草稿 terms.json → 校验配图与合规。

用法：
  # 1) 扫字幕：列出本期口播里命中的专业术语 / 仪器 / 产品（按术语库最长匹配，不重复计数）
  python3 term_assets.py scan --captions captions.json
  # 2) 扫完直接生成草稿清单（待补标题/底图/说明；check 会逐项提醒）
  python3 term_assets.py scan --captions captions.json --write-draft term_assets/terms.json
  # 3) 校验配图清单（交付前必过）：缺图 / 尺寸 / 实物类不得 AI 冒充 / 实物图必须有来源
  python3 term_assets.py check --dir <工程目录|term_assets 目录> [--json term_assets/check.json]

术语库：assets/term-library/terms.json（可增补；--library 可换）。
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LIB = HERE.parent / "assets" / "term-library" / "terms.json"
CATEGORIES = ("concept", "material", "device", "product", "brand")
SOURCE_TYPES = ("ai_illustration", "icon", "official_photo", "self_photo", "authorized_photo")
REAL_TYPES = ("official_photo", "self_photo", "authorized_photo")
REAL_CATS = ("device", "product", "brand")
W, H = 1080, 1920


def strip_markup(s):
    s = re.sub(r"<br\s*/?>", " ", s or "")
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\{\s*\w?\s*:\s*([^}]*)\}", r"\1", s)
    return s


def load_library(path):
    lib = json.loads(Path(path).read_text(encoding="utf-8"))
    terms = lib.get("terms") or []
    # 展开 (alias, term) 并按长度降序 —— 保证「玻尿酸酶」先于「玻尿酸」、「玻尿酸 1ml」先于「玻尿酸」
    alias_pairs = []
    for t in terms:
        names = [t["term"]] + list(t.get("aliases") or [])
        for al in names:
            al = al.strip()
            if al:
                alias_pairs.append((al, t))
    alias_pairs.sort(key=lambda x: -len(x[0]))
    return terms, alias_pairs


def scan_captions(captions, alias_pairs):
    hits = {}   # key -> {"term": obj, "count": n, "first": a, "samples": [..]}
    order = []
    for c in captions:
        text = strip_markup(c.get("html") or c.get("text") or "")
        low = text.lower()
        i, seen = 0, set()
        while i < len(text):
            matched = None
            for al, t in alias_pairs:
                if low.startswith(al.lower(), i):
                    matched = (al, t); break
            if matched:
                al, t = matched
                k = t["term"]
                if k not in hits:
                    hits[k] = {"term": t, "count": 0, "first": c.get("a", 0), "samples": []}
                    order.append(k)
                if k not in seen:
                    hits[k]["count"] += 1; seen.add(k)
                    if len(hits[k]["samples"]) < 2:
                        hits[k]["samples"].append(text.strip())
                    hits[k]["first"] = min(hits[k]["first"], c.get("a", 0))
                i += len(al)
            else:
                i += 1
    order.sort(key=lambda k: hits[k]["first"])
    return [hits[k] for k in order]


def cmd_scan(a):
    caps = json.loads(Path(a.captions).read_text(encoding="utf-8"))
    if isinstance(caps, dict):
        caps = caps.get("captions") or caps.get("items") or []
    terms, pairs = load_library(a.library)
    res = scan_captions(caps, pairs)
    if not res:
        print("未命中术语库词条（共 %d 条字幕）。可往 %s 里补词条后再扫。" % (len(caps), a.library))
        return
    print("命中 %d 个术语/仪器/产品（共 %d 条字幕）：\n" % (len(res), len(caps)))
    for idx, h in enumerate(res, 1):
        t = h["term"]
        print("%02d  %-14s [%s] 建议配图=%s  命中 %d 条  首次 %.1fs" % (
            idx, t["term"], t.get("category", "concept"), t.get("visual", "ai_illustration"), h["count"], h["first"]))
        print("     口径：%s" % t.get("caption", ""))
        if h["samples"]:
            print("     例：%s" % h["samples"][0][:40])
    if a.write_draft:
        items = []
        for idx, h in enumerate(res, 1):
            t = h["term"]
            cat = t.get("category", "concept")
            vis = t.get("visual", "ai_illustration" if cat in ("concept", "material") else "official_photo")
            source_type = vis if vis in SOURCE_TYPES else "ai_illustration"
            iid = "%02d" % idx
            cap = t.get("caption", "")
            items.append({
                "id": iid, "term": t["term"], "en": t.get("en", ""), "category": cat,
                "source_type": source_type,
                "status": "todo",
                "title": "**%s**：%s" % (t["term"], cap[:14] + ("…" if len(cap) > 14 else "")),
                "sub": cap,
                "bg": "raw/%s.png" % iid,
                "img": "",
                "credit": "" if source_type == "ai_illustration" else "待填：官方授权图 / 机构实拍（写清来源）",
                "scenes": [],
                "note": "由 term_assets.py scan 自动起草：请按 references/term-visual-spec.md 改定标题与一句话说明，补齐底图后跑 make_term_card.py",
            })
        out = Path(a.write_draft); out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"version": 1, "items": items}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("\n已写草稿清单：%s（%d 项，status=todo 待补）" % (out, len(items)))


def cmd_check(a):
    d = Path(a.dir)
    spec_path = d / "term_assets" / "terms.json" if (d / "term_assets" / "terms.json").exists() else d / "terms.json"
    fails, warns, rows = [], [], []
    if not spec_path.exists():
        fails.append("找不到 terms.json（%s 或 %s）" % (d / "term_assets" / "terms.json", d / "terms.json"))
        spec, base, items = {}, d, []
    else:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        base = spec_path.parent
        items = spec.get("items") or []
        if not items:
            fails.append("terms.json 的 items 为空")
    sf = None
    for cand in (base.parent / "scene_frames.json", d / "scene_frames.json"):
        if cand.exists():
            try: sf = {s["id"] for s in json.loads(cand.read_text(encoding="utf-8"))}; break
            except Exception: pass
    try:
        from PIL import Image
    except Exception:
        Image = None
    ids = set()
    for it in items:
        iid = str(it.get("id", "")).zfill(2)
        name = it.get("term") or iid
        errs, wrn = [], []
        if iid in ids: errs.append("id 重复 %s" % iid)
        ids.add(iid)
        if it.get("status") == "todo": errs.append("status=todo（尚未完成）")
        cat = it.get("category", "concept"); st = it.get("source_type", "ai_illustration")
        if cat not in CATEGORIES: errs.append("category 非法：%s" % cat)
        if st not in SOURCE_TYPES: errs.append("source_type 非法：%s" % st)
        if cat in REAL_CATS and st in ("ai_illustration", "icon"):
            errs.append("「%s」属 %s，实物类不得用 AI 插画/图标冒充外观；请用 official_photo/self_photo/authorized_photo（写清来源），"
                        "无授权图就不配这张，或改 category=concept 标注「非特定品牌示意」" % (name, cat))
        if st in REAL_TYPES:
            cred = (it.get("credit") or "").strip()
            if not cred or cred.startswith("待填"):
                errs.append("实物图必须在 credit 写明来源/授权（官方图/机构实拍/授权说明）")
        if not (it.get("title") or "").strip(): errs.append("缺 title")
        if not (it.get("sub") or "").strip(): errs.append("缺 sub（一句话口径）")
        if it.get("disclaimer") is False: errs.append("免责声明不可关闭（disclaimer 必须为 true/省略）")
        for k in ("title", "sub"):
            plain = re.sub(r"\*\*", "", it.get(k) or "")
            if k == "title" and len(plain) > 22: wrn.append("title %d 字（建议 ≤20）" % len(plain))
            if k == "sub" and len(plain) > 48: wrn.append("sub %d 字（建议 ≤46，2 行内）" % len(plain))
        for banned in ("永久", "根治", "最安全", "零风险", "100%", "百分百", "无副作用"):
            if banned in ((it.get("title") or "") + (it.get("sub") or "")):
                errs.append("出现绝对化/承诺性用语「%s」" % banned)
        img = it.get("img")
        if not img:
            errs.append("缺 img（未指定输出 PNG）")
        else:
            ip = Path(img) if Path(img).is_absolute() else (base / img)
            if not ip.exists():
                errs.append("缺图：%s" % ip)
            else:
                if Image is not None:
                    try:
                        with Image.open(ip) as im:
                            if im.size != (W, H): errs.append("尺寸 %s ≠ %dx%d" % (im.size, W, H))
                    except Exception as e:
                        errs.append("图片打不开：%s" % e)
                elif ip.stat().st_size < 50000:
                    errs.append("文件过小（%d 字节），疑似占位图" % ip.stat().st_size)
        for sid in (it.get("scenes") or []):
            if sf is not None and sid not in sf: wrn.append("scenes 里引用了不存在的场景 %s" % sid)
        rows.append({"id": iid, "term": name, "ok": not errs, "errors": errs, "warnings": wrn})
        fails += ["%s %s：%s" % (iid, name, e) for e in errs]
        warns += ["%s %s：%s" % (iid, name, w) for w in wrn]

    print("== term_assets check ==")
    print("清单：%s（%d 项）" % (spec_path, len(items)))
    for r in rows:
        print("  [%s] %s %s" % ("OK" if r["ok"] else "FAIL", r["id"], r["term"]))
        for e in r["errors"]: print("        ✗ " + e)
        for w in r["warnings"]: print("        ! " + w)
    print("\n结果：%s（FAIL %d 项 / WARN %d 条）" % ("PASS" if not fails else "FAIL", len(fails), len(warns)))
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps({"pass": not fails, "count": len(items), "fails": fails, "warns": warns, "items": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(0 if not fails else 1)


def main():
    ap = argparse.ArgumentParser(description="V2.8 术语/仪器/产品配图清单工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="扫字幕里命中的术语/仪器/产品")
    s.add_argument("--captions", required=True)
    s.add_argument("--library", default=str(DEFAULT_LIB))
    s.add_argument("--write-draft", default=None, help="输出草稿 terms.json 路径")
    s.set_defaults(fn=cmd_scan)
    c = sub.add_parser("check", help="校验 terms.json + 配图（交付前必过）")
    c.add_argument("--dir", default=".")
    c.add_argument("--json", default=None)
    c.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()