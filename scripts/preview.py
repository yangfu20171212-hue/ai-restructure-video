#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""快速预览若干时间点的画面（PNG 到 preview/ 下），用于设计阶段即时看效果。

用法: python3 preview.py 4.2 13.3 41.0 [--bg '#0A1C22']
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    bg = "#1b1b1b"
    for a in sys.argv[1:]:
        if a.startswith("--bg="):
            bg = a.split("=", 1)[1]
    times = [float(x) for x in args]
    try: Path("preview").mkdir(exist_ok=True)
    except FileExistsError: pass
    url = Path("ui/index.html").resolve().as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        msgs = []
        pg.on("console", lambda m: msgs.append(m.text))
        pg.on("pageerror", lambda e: msgs.append("PAGEERR " + str(e)))
        pg.goto(url)
        pg.evaluate("document.fonts.ready.then(()=>true)")
        pg.wait_for_timeout(500)
        for t in times:
            sid = pg.evaluate(f"renderFrame({t})")
            pg.evaluate(f"document.body.style.background='{bg}'")
            out = f"preview/t_{t:06.2f}.png"
            pg.screenshot(path=out, omit_background=False)
            print("shot", t, sid, out)
        for m in msgs[:10]:
            print("CONSOLE:", m)
        b.close()


if __name__ == "__main__":
    main()
