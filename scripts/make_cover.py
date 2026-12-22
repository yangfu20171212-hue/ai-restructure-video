#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《AI重构医美》统一封面模板渲染器（浅色产品摄影版式）

用法：
  python3 make_cover.py --bg bg.png \
      --line1 "店里都缺货了" --line2 "还要少进货？" \
      --ep 001 --total 100 \
      --out 02_封面.png

可选参数：
  --series    顶部系列名（默认：用 AI 重做一家医美机构）
  --line3     第三行主标题（可选，默认无；颜色沿用第一行深色）
  --title-size 主标题基准字号（默认 148；超宽时自动缩小，最小 92）
  --bg-pos    背景裁切锚点：center（默认）/ top / bottom
"""
import argparse, base64, io, os, re, sys, tempfile
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920

def prep_bg(path, anchor="center"):
    im = Image.open(path).convert("RGB")
    tr = W / H
    sr = im.width / im.height
    if sr > tr:  # 太宽，裁两侧
        nw = int(round(im.height * tr)); x = (im.width - nw) // 2
        im = im.crop((x, 0, x + nw, im.height))
    elif sr < tr:  # 太高，裁上下
        nh = int(round(im.width / tr))
        if anchor == "top": y = 0
        elif anchor == "bottom": y = im.height - nh
        else: y = (im.height - nh) // 2
        im = im.crop((0, y, im.width, y + nh))
    im = im.resize((W, H), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def fix_font_dir(tpl):
    """模板里思源黑体写死 file:///Users/<用户>/Library/Fonts/ —— 其他机器/软件调用时按本机真实字体目录替换。"""
    for d in (Path.home() / "Library/Fonts", Path("/Library/Fonts"),
              HERE.parent / "assets" / "fonts", Path("/System/Library/Fonts")):
        if (d / "SourceHanSansSC-Regular.otf").exists() or (d / "SourceHanSansSC-Heavy.otf").exists():
            return re.sub(r"file:///Users/[^/\"']+/Library/Fonts/", "file://%s/" % d, tpl)
    return tpl


def render_html(a, bg_uri):
    tpl = fix_font_dir((HERE / "cover_template.html").read_text(encoding="utf-8"))
    l3 = ""
    if a.line3:
        l3 = '<div class="tline l3">%s</div>' % a.line3
    rep = {
        "{{BG}}": bg_uri,
        "{{SERIES}}": a.series,
        "{{EP}}": a.ep,
        "{{TOTAL}}": str(a.total),
        "{{LINE1}}": a.line1,
        "{{LINE2}}": a.line2,
        "{{LINE3_BLOCK}}": l3,
        "{{TITLE_SIZE}}": str(a.title_size),
        "{{SERIES_TOP}}": "394",
        "{{EP_TOP}}": "500",
        "{{TITLE_TOP}}": "645",
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    return tpl

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", required=True)
    ap.add_argument("--line1", required=True)
    ap.add_argument("--line2", required=True)
    ap.add_argument("--line3", default="")
    ap.add_argument("--ep", default="001")
    ap.add_argument("--total", default="100")
    ap.add_argument("--series", default="用 AI 重做一家医美机构")
    ap.add_argument("--title-size", type=int, default=136)
    ap.add_argument("--bg-pos", default="center", choices=["center", "top", "bottom"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not Path(a.bg).exists():
        sys.exit("背景图不存在: " + a.bg)
    html = render_html(a, prep_bg(a.bg, a.bg_pos))
    tmp = Path(tempfile.mkdtemp(prefix="cover_")) / "index.html"
    tmp.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    out = Path(a.out).resolve()
    try: out.parent.mkdir(parents=True, exist_ok=True)
    except FileExistsError: pass
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_function("window.__coverReady === true", timeout=30000)
        pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    print("OK", out, Image.open(out).size)

if __name__ == "__main__":
    main()
