#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《AI重构医美》「本期带走」资料卡渲染器（04 文件）

用法：
  python3 make_kit.py --spec kit.json --out 04_附赠资料_xxx.png
  cat kit.json | python3 make_kit.py --spec - --out 04_附赠资料_xxx.png

kit.json 结构（字段都有默认，最少只需 title + cards + foot）：
{
  "ep": "002", "total": 100,
  "tag": "002 / 100 · 本期带走",          // 可省略，按 ep/total 自动生成
  "brand_title": "AI重构医美",            // 可省略
  "brand_sub": "用 AI 重做一家医美机构",   // 可省略
  "title": "排班分析提示词<br><span class=\"t\">＋</span> <span class=\"y\">人效测算表</span>",
  "sub": "把「忙闲不均」和「人效不足」分开算 · 李刚 / 漾肤轻医美",
  "cards": [
    {"kind": "prompt", "num": "01", "title": "直接复制的 AI 提示词", "side": "同时上传 3 张表",
     "body": "你是一名……<br><span class=\"hl\">1.</span> ……"},
    {"kind": "table", "num": "02", "title": "人效测算表 · 6 个关键字段", "side": "示例：本期模拟数据",
     "headers": ["字段", "怎么算", "本期示例"], "widths": [190, 0, 220],
     "rows": [["日接待量", "预约表按日计数", "14 人/天"], ["*人效", "出库 ÷ 到岗工时", "*1.8 单/时"]]},
    {"kind": "list", "num": "03", "title": "使用步骤", "side": "3 步",
     "items": ["把表格字段名<b>改成你自己的</b>", "先跑一家门店、一个岗位", "……"]}
  ],
  "tip": "<b>使用提醒：</b>……",
  "foot": "评论区回复「<span class=\"kw\">排班</span>」领取可打印版 · 下期《AI盘点》见"
}

约定：
- table 行首列用 * 开头 → 该行第三列按暖黄重点色（.f）渲染。
- 渲染后 JS 自动按 1920 高度收缩字号（--fs 1.0 → 0.72），仍溢出会打印警告。
"""
import argparse, json, sys, tempfile
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920


def esc_cards(cards):
    out = []
    for c in cards or []:
        kind = c.get("kind", "prompt")
        head = (
            '<div class="card-h">'
            '<span class="num">%s</span>'
            '<span class="ct">%s</span>'
            '<span class="cs">%s</span>'
            '</div>'
        ) % (c.get("num", ""), c.get("title", ""), c.get("side", ""))
        if kind == "prompt":
            body = '<div class="prompt">%s</div>' % c.get("body", "")
        elif kind == "list":
            lis = []
            for i, it in enumerate(c.get("items", []), 1):
                lis.append('<div class="li"><span class="ln">%02d</span><span class="lt">%s</span></div>' % (i, it))
            body = '<div class="list">%s</div>' % "".join(lis)
        elif kind == "table":
            hs = c.get("headers", ["字段", "怎么算", "本期示例"])
            ws = c.get("widths", [190, 0, 220])
            th = ['<th style="width:%s">%s</th>' % (ws[0], hs[0]),
                  '<th>%s</th>' % hs[1],
                  '<th style="width:%s;text-align:right">%s</th>' % (ws[2], hs[2])]
            trs = ["<tr>%s</tr>" % "".join(th)]
            for row in c.get("rows", []):
                f = row[0]
                hl = f.startswith("*")
                if hl:
                    f = f[1:]
                last = row[2] if len(row) > 2 else ""
                if last.startswith("*"):
                    last = last[1:]
                    hl = True
                cls = ' class="f"' if hl else ""
                trs.append('<tr><td>%s</td><td>%s</td><td%s>%s</td></tr>' % (f, row[1] if len(row) > 1 else "", cls, last))
            body = "<table>%s</table>" % "".join(trs)
        else:
            raise SystemExit("未知卡片类型: %s（支持 prompt / table / list）" % kind)
        out.append('<div class="card">%s%s</div>' % (head, body))
    return "\n".join(out)


def fix_font_dir(tpl):
    """模板里思源黑体写死 file:///Users/<用户>/Library/Fonts/ —— 其他机器/软件调用时按本机真实字体目录替换。"""
    for d in (Path.home() / "Library/Fonts", Path("/Library/Fonts"),
              HERE.parent / "assets" / "fonts", Path("/System/Library/Fonts")):
        if (d / "SourceHanSansSC-Regular.otf").exists() or (d / "SourceHanSansSC-Heavy.otf").exists():
            return re.sub(r"file:///Users/[^/\"']+/Library/Fonts/", "file://%s/" % d, tpl)
    return tpl


def build_html(spec):
    tpl = fix_font_dir((HERE / "kit_template.html").read_text(encoding="utf-8"))
    ep = str(spec.get("ep", "001"))
    total = str(spec.get("total", 100))
    rep = {
        "{{BRAND_TITLE}}": spec.get("brand_title", "AI重构医美"),
        "{{BRAND_SUB}}": spec.get("brand_sub", "用 AI 重做一家医美机构"),
        "{{TAG}}": spec.get("tag", "%s / %s · 本期带走" % (ep, total)),
        "{{TITLE}}": spec["title"],
        "{{SUB}}": spec.get("sub", ""),
        "{{CARDS}}": esc_cards(spec["cards"]),
        "{{TIP}}": spec.get("tip", ""),
        "{{FOOT}}": spec["foot"],
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    return tpl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True, help="kit.json 路径，或 - 表示 stdin")
    ap.add_argument("--out", required=True)
    ap.add_argument("--html", default="", help="可选：另存 HTML 便于调试")
    a = ap.parse_args()
    raw = sys.stdin.read() if a.spec == "-" else Path(a.spec).read_text(encoding="utf-8")
    spec = json.loads(raw)
    for must in ("title", "cards", "foot"):
        if not spec.get(must):
            sys.exit("kit.json 缺少必填字段: " + must)
    html = build_html(spec)
    tmp = Path(tempfile.mkdtemp(prefix="kit_")) / "index.html"
    tmp.write_text(html, encoding="utf-8")
    if a.html:
        Path(a.html).write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    out = Path(a.out).resolve()
    try: out.parent.mkdir(parents=True, exist_ok=True)
    except FileExistsError: pass
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(tmp.as_uri())
        pg.wait_for_function("window.__kitReady === true", timeout=30000)
        info = pg.evaluate("({fs: window.__kitFS, h: window.__kitH})")
        pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    from PIL import Image
    print("OK", out, Image.open(out).size, "fs=", info["fs"], "contentH=", info["h"])
    if info["fs"] <= 0.72 and info["h"] > H:
        print("WARN 内容过长：字号已缩到最小值仍溢出，请精简文案（提示词/表格行数/提醒）")


if __name__ == "__main__":
    main()
