#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐帧渲染某个场景的透明 PNG 图层（Playwright + 系统 Chrome）。

工作目录约定（在 workdir 下运行）:
  scene_frames.json   [{"id","type":"demo|full|end","fa","fb"}]  fa/fb 为成片帧号
  ui/index.html       由 assets/ui 复制，ui/data.js 定义 CAPS 与 SCENES，ui/scenes.js 为各期内容
  ring.png            由 assets/ring.png 复制

用法:
  python3 render_scene.py <sid> [off0 off1]
产出:
  gfx/<sid>/00001.png ...   （full 场景为透明图层；demo/end 为不透明整幅）
"""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    if len(sys.argv) < 2:
        sys.exit("用法: python3 render_scene.py <sid> [off0 off1]")
    sid = sys.argv[1]
    scenes = json.load(open("scene_frames.json", encoding="utf-8"))
    hit = [s for s in scenes if s["id"] == sid]
    if not hit:
        sys.exit(f"scene_frames.json 中没有 {sid}")
    sc = hit[0]
    fa, fb = sc["fa"], sc["fb"]
    full = sc["type"] == "full"
    off0, off1 = 0, fb - fa
    if len(sys.argv) > 3:
        off0, off1 = int(sys.argv[2]), int(sys.argv[3])
    outdir = Path(f"gfx/{sid}")
    try: outdir.mkdir(parents=True, exist_ok=True)
    except FileExistsError: pass
    url = Path("ui/index.html").resolve().as_uri()

    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True,
                              args=["--force-color-profile=srgb", "--disable-lcd-text"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url)
        pg.evaluate("document.fonts.ready.then(()=>true)")
        pg.wait_for_timeout(300)
        t0 = time.time()
        for i in range(off0, off1):
            t = (fa + i) / 30.0
            r = pg.evaluate(f"renderFrame({t:.5f})")
            if isinstance(r, str) and r.startswith("ERR"):
                errs.append(f"f{i}:{r}")
            pg.screenshot(path=str(outdir / f"{i + 1:05d}.png"), omit_background=full)
        print(sid, "done", off1 - off0, "frames in", round(time.time() - t0, 1), "s",
              ("JSERR: " + " | ".join(errs[:3])) if errs else "")
        b.close()


if __name__ == "__main__":
    main()
