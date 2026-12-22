#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2.8 术语/仪器/产品配图卡生成器（1080×1920 竖版 PNG）。

把「无字底图（AI 机制示意插画 / 机构实拍 / 官方授权图）」+ 中文标题/一句话说明/合规声明
合成为一张可直接发布的术语卡。**文字全部由脚本渲染，不让 AI 在图里写汉字。**

两种用法：
  1) 批量：python3 make_term_card.py --spec term_assets/terms.json [--only 01,02] [--out-dir term_assets]
  2) 单张：python3 make_term_card.py --bg raw/01.png --tag "术语配图 01 · 玻尿酸" \
              --title "**玻尿酸**：交联成网，物理占位" --sub "非交联偏补水、维持短；交联成网状 → 物理占位" \
              --out term_assets/01_玻尿酸.png

spec（terms.json）字段见 references/term-visual-spec.md。
- title：用 **关键词** 包住的部分显示为蒂芙尼绿（#0E8F85），其余深墨色；自动缩字号保证不超宽（76→48px）。
- source_type：ai_illustration（默认，底部「科普示意 · 非临床治疗图」）｜official_photo / self_photo / authorized_photo / icon
  （实物类，页脚改为「实物/官方图片 · 仅作科普展示」，并显示 credit 图源）。
"""
import argparse, json, re, sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception as e:  # pragma: no cover
    sys.exit("ERROR: 需要 Pillow（pip3 install Pillow）：%s" % e)

W, H = 1080, 1920
INK = (6, 27, 28, 255)
TEAL = (14, 143, 133, 255)
SUB = (40, 74, 72, 255)
PILL = (129, 216, 208, 255)
TAG_TXT = (4, 63, 59, 255)
BG_TOP = (250, 253, 252)

SOURCE_TYPES = ("ai_illustration", "icon", "official_photo", "self_photo", "authorized_photo")
FOOT = {
    "ai": "科普示意 · 非临床治疗图 · 不构成医疗建议",
    "real": "实物/官方图片 · 仅作科普展示 · 不构成医疗建议",
}
FOOT2 = {
    "ai": "机制为简化示意，具体方案以医生面诊为准",
    "real": "具体方案以医生面诊为准",
}

# 字重 → 候选字体文件（按顺序找第一个存在的）
_FONT_CANDS = {
    "Regular": ["~/Library/Fonts/SourceHanSansSC-Regular.otf", "/Library/Fonts/SourceHanSansSC-Regular.otf",
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"],
    "Medium": ["~/Library/Fonts/SourceHanSansSC-Medium.otf", "/Library/Fonts/SourceHanSansSC-Medium.otf",
               "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
               "/usr/share/fonts/opentype/noto/NotoSansCJK-DemiLight.ttc"],
    "Bold": ["~/Library/Fonts/SourceHanSansSC-Bold.otf", "/Library/Fonts/SourceHanSansSC-Bold.otf",
             "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"],
    "Black": ["~/Library/Fonts/SourceHanSansSC-Heavy.otf", "/Library/Fonts/SourceHanSansSC-Heavy.otf",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"],
}
_FONT_CACHE = {}


def find_font(weight, size):
    key = (weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    for c in _FONT_CANDS.get(weight, []):
        p = Path(c).expanduser()
        if p.exists():
            try:
                f = ImageFont.truetype(str(p), size, index=2) if p.suffix == ".ttc" else ImageFont.truetype(str(p), size)
            except Exception:
                f = ImageFont.truetype(str(p), size)
            _FONT_CACHE[key] = (f, str(p))
            return _FONT_CACHE[key]
    sys.exit("ERROR: 找不到中文字体（需要 SourceHanSansSC-*.otf 或 NotoSansCJK-*.ttc）。"
             "macOS 可安装思源黑体到 ~/Library/Fonts；Linux: apt install fonts-noto-cjk")


def parse_title(markup):
    """'**关键词** 其余' → [(text,color), ...]；markdown 风格太脆，只认 **粗体=强调色**。"""
    parts = []
    for i, seg in enumerate(re.split(r"\*\*", markup or "")):
        if not seg:
            continue
        parts.append((seg, TEAL if i % 2 == 1 else INK))
    return parts or [("", INK)]


def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        if draw.textlength(cur + ch, font=font) <= maxw:
            cur += ch
        else:
            # 行首不留标点
            if ch in "，。、；：！？）》」』”’%" and cur:
                lines.append(cur + ch); cur = ""
            else:
                lines.append(cur); cur = ch
    if cur:
        lines.append(cur)
    return lines


def cover_crop(base):
    w, h = base.size
    if abs(w / h - W / H) < 1e-3:
        return base.resize((W, H), Image.LANCZOS)
    if w / h > W / H:
        nw = int(round(h * W / H)); l = (w - nw) // 2
        base = base.crop((l, 0, l + nw, h))
    else:
        nh = int(round(w * H / W)); t = (h - nh) // 2
        base = base.crop((0, t, w, t + nh))
    return base.resize((W, H), Image.LANCZOS)


def gradient_mask(y0, y1, a0, a1, power):
    """竖直 alpha 渐变：y0 处 alpha=a0 → y1 处 alpha=a1（超出范围截断）。"""
    m = Image.new("L", (1, H), 0)
    px = m.load()
    for y in range(H):
        if y <= min(y0, y1) and y0 < y1:
            a = a0
        elif y >= max(y0, y1):
            a = a1
        else:
            p = (y - y0) / float(y1 - y0)
            a = a0 + (a1 - a0) * (p ** power)
        px[0, y] = max(0, min(255, int(a)))
    return m.resize((W, H))


def render_card(bg_path, out_path, tag, title_markup, sub, source_type="ai_illustration", foot=None, foot2=None,
                credit=None, top_h=520, bottom_y=1640, strict=True):
    is_ai = source_type in ("ai_illustration", "icon")
    base = Image.open(bg_path).convert("RGB")
    if base.size != (W, H):
        base = cover_crop(base)
    im = base.convert("RGBA")

    # ① 顶部白衬底：上实下透（保证深色字在浅色插画上也可读）
    top = Image.new("RGBA", (W, H), BG_TOP + (0,))
    top.putalpha(gradient_mask(0, top_h, 228, 0, 1.15))
    im = Image.alpha_composite(im, top)
    # ② 底部白衬底：上透下实（放免责声明）
    bot = Image.new("RGBA", (W, H), BG_TOP + (0,))
    bot.putalpha(gradient_mask(bottom_y, H, 0, 232, 1.1))
    im = Image.alpha_composite(im, bot)
    d = ImageDraw.Draw(im)

    # 顶部 tag pill
    ftag = find_font("Bold", 28)[0]
    tag = tag or ""
    if tag:
        tw = d.textlength(tag, font=ftag)
        x0, y0 = 70, 70
        d.rounded_rectangle([x0, y0, x0 + tw + 48, y0 + 54], radius=27, fill=PILL)
        d.text((x0 + 24, y0 + 9), tag, font=ftag, fill=TAG_TXT)

    # 主标题（关键词着色 + 自适应缩字号）
    parts = parse_title(title_markup)
    size = 76
    while size > 48:
        f = find_font("Black", size)[0]
        if sum(d.textlength(t, font=f) for t, _ in parts) <= 940:
            break
        size -= 2
    fti = find_font("Black", size)[0]
    x, ty = 70, 146
    for t, col in parts:
        d.text((x, ty), t, font=fti, fill=col)
        x += d.textlength(t, font=fti)

    # 一句话说明（最多 3 行；避开行尾孤字：优先挑末行 ≥4 字的字号）
    sub = sub or ""
    sy = ty + size + 26
    fs, lines, fallback = None, [], None
    for fsz in (33, 32, 31, 30, 29):
        f = find_font("Medium", fsz)[0]
        ls = wrap(d, sub, f, 940)
        if len(ls) <= 3:
            if fallback is None:
                fallback = (f, ls)
            if len(ls) == 1 or len(ls[-1]) >= 4:
                fs, lines = f, ls
                break
    if fs is None:
        fs, lines = fallback if fallback else (find_font("Medium", 29)[0], wrap(d, sub, find_font("Medium", 29)[0], 940))
    for ln in lines[:3]:
        d.text((70, sy), ln, font=fs, fill=SUB)
        sy += int(fs.size * 1.52)

    # 底部合规声明
    f1 = foot or (FOOT["ai"] if is_ai else FOOT["real"])
    f2 = foot2 or (FOOT2["ai"] if is_ai else (("图源：" + credit + "｜" + FOOT2["real"]) if credit else FOOT2["real"]))
    w1 = d.textlength(f1, font=find_font("Bold", 27)[0])
    d.text(((W - w1) / 2, 1792), f1, font=find_font("Bold", 27)[0], fill=(48, 82, 80, 255))
    for s2 in (24, 22, 20):
        ff2 = find_font("Regular", s2)[0]
        if d.textlength(f2, font=ff2) <= 1000:
            break
    w2 = d.textlength(f2, font=ff2)
    d.text(((W - w2) / 2, 1840), f2, font=ff2, fill=(100, 128, 126, 255))

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(str(out_path), optimize=True)

    # 字数体检（只警告不拦，供出图后快速发现排版隐患）
    plain = "".join(t for t, _ in parts)
    warns = []
    if len(plain) > 20: warns.append("title %d 字（建议 ≤20）" % len(plain))
    if len(lines) > 3: warns.append("sub 超过 3 行被截断")
    if len(sub) > 46: warns.append("sub %d 字（建议 ≤46，2 行内）" % len(sub))
    return {"out": str(out_path), "title_px": size, "sub_lines": len(lines), "warns": warns}


def main():
    ap = argparse.ArgumentParser(description="V2.8 术语/仪器/产品配图卡生成器（1080×1920）")
    ap.add_argument("--spec", help="terms.json 路径（批量）")
    ap.add_argument("--only", default="", help="只出指定 id，逗号分隔，如 01,03")
    ap.add_argument("--out-dir", default=None, help="输出目录（默认 spec 所在目录）")
    ap.add_argument("--bg", help="单张：无字底图路径")
    ap.add_argument("--tag", default="", help="单张：顶部系列标签，如「术语配图 01 · 玻尿酸」")
    ap.add_argument("--title", default="", help="单张：主标题，**关键词** 为蒂芙尼绿")
    ap.add_argument("--sub", default="", help="单张：一句话说明")
    ap.add_argument("--source-type", default="ai_illustration", choices=SOURCE_TYPES, help="配图来源类型")
    ap.add_argument("--credit", default="", help="实物图来源/授权说明（official_photo / self_photo / authorized_photo 必填）")
    ap.add_argument("--out", help="单张：输出 PNG")
    a = ap.parse_args()

    if a.bg:
        if not a.out:
            sys.exit("ERROR: 单张模式需要 --out")
        r = render_card(a.bg, a.out, a.tag, a.title, a.sub, a.source_type, credit=a.credit)
        print("OK", r["out"], "title %dpx / sub %d 行" % (r["title_px"], r["sub_lines"]), ("WARN: " + "；".join(r["warns"])) if r["warns"] else "")
        return

    if not a.spec:
        sys.exit("ERROR: 需要 --spec terms.json（批量）或 --bg/--out（单张）")
    spec_path = Path(a.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base_dir = spec_path.parent
    out_dir = Path(a.out_dir).resolve() if a.out_dir else base_dir
    only = set(x.strip() for x in a.only.split(",") if x.strip())
    items = spec.get("items") or []
    if not items:
        sys.exit("ERROR: %s 里没有 items" % spec_path)
    ok = 0
    for it in items:
        iid = str(it.get("id") or "").zfill(2)
        if only and iid not in only:
            continue
        bg = it.get("bg")
        if not bg:
            print("SKIP", iid, it.get("term"), "— 缺 bg 底图")
            continue
        bgp = Path(bg) if Path(bg).is_absolute() else (base_dir / bg)
        if not bgp.exists():
            print("SKIP", iid, it.get("term"), "— 底图不存在:", bgp)
            continue
        out = out_dir / (it.get("img") or ("%s_%s.png" % (iid, re.sub(r"[\\/:*?\"<>|\\s]+", "_", it.get("term", "term")))))
        st = it.get("source_type") or "ai_illustration"
        tag = it.get("tag") or ("术语配图 %s · %s" % (iid, it.get("term", "")))
        r = render_card(bgp, out, tag, it.get("title") or it.get("term") or "", it.get("sub") or "", st,
                        foot=it.get("foot"), foot2=it.get("foot2"), credit=it.get("credit") or it.get("source") or "")
        ok += 1
        print("OK", r["out"], "| title %dpx / sub %d 行" % (r["title_px"], r["sub_lines"]), ("| WARN: " + "；".join(r["warns"])) if r["warns"] else "")
    print("完成：%d 张 → %s" % (ok, out_dir))
    if ok == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()