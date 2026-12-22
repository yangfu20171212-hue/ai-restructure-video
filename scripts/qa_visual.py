#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""观感自动验收（V2.5）：把「人工抽帧看画面」前移到机器门控。

用法（在当期工程目录下运行）:
  python3 qa_visual.py --video final_v8.mp4 --scenes scene_frames.json \
      [--workdir .] [--ui ui/index.html] [--json qa_visual.json] \
      [--sheet qa/qa_visual_mobile.jpg] [--skip-dom] [--skip-video]

检查项（任一 FAIL 退出码 1）:
  A. DOM 排版（playwright 逐场景 4 个时刻：25% / 50% / 75% / 95%）
     1. 文本越界：任何可见文字 rect 超出 1080×1920 画面（>1px）
     2. 文本裁切：可见文字超出最近的 overflow!=visible 容器（>2px）
     3. 文本重叠：同一图层内两个文字块重叠 >30% 且面积 >60px²
        （不同层级的整屏浮层/过场大标题属有意叠化，不计入）
     4. 最小字号：< --min-font（默认 13px @1080）判 FAIL；
        < --warn-font（默认 18px，辅助标注类）仅统计告警不判 FAIL
     5. 字幕有效字号：47px 主字幕缩到手机宽度（默认 390）后 ≥ 9px
  B. 视频动态
     6. 黑帧：blackdetect d>=0.1s pix_th=0.10，任何黑帧判 FAIL
     7. 静帧：freezedetect -55dB d>=2.5s，任何长静帧判 FAIL
        （口播演示在讲表时会短暂静止 1~1.7s 属正常，故阈值 2.5s）
  C. 手机可读性抽检
     8. 均匀抽 --mobile-frames 帧缩到 390px 宽拼联系表，供人工一眼看完播观感
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OK, BAD, WARN = [], [], []


def chk(cond, name, detail=""):
    if cond:
        OK.append(name)
        print("[PASS] " + name + (("  " + detail) if detail else ""))
    else:
        BAD.append(name)
        print("[FAIL] " + name + (("  " + detail) if detail else ""))


def info(cond_ok, name, detail=""):
    """信息项：统计设计允许的小字数量，不判 PASS/FAIL，也不进 warnings。"""
    print("[INFO] " + name + (("  " + detail) if detail else ""))


DOM_JS = r"""
(args) => {
  const t = args.t, minFont = args.minFont, warnFont = args.warnFont;
  let rendered = '';
  try { rendered = window.renderFrame(t); } catch (e) { rendered = 'ERR ' + e.message; }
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
  function layer(el){
    let p = el.parentElement;
    while (p && p !== root && p !== document.body){
      const c = getComputedStyle(p);
      if (c.position !== 'static') return p;
      p = p.parentElement;
    }
    return root;
  }
  const vw = 1080, vh = 1920;
  const texts = [];
  for (const el of root.querySelectorAll('*')){
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length);
    if (!hasText) continue;
    const op = effVis(el);
    if (op < 0.18) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    const cs = getComputedStyle(el);
    const txt = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim().slice(0, 42);
    texts.push({el, txt, r, fs: parseFloat(cs.fontSize)});
  }
  const out = {rendered, n: texts.length, small: [], warnSmall: 0, minFs: 99, off: [], clipped: [], overlaps: [], cap: null};
  for (const x of texts){
    if (x.fs < out.minFs) out.minFs = x.fs;
    if (x.fs < minFont){
      if (out.small.length < 12) out.small.push({t: x.txt, fs: x.fs});
    } else if (x.fs < warnFont) out.warnSmall++;
    if (x.r.left < -1 || x.r.top < -1 || x.r.right > vw + 1 || x.r.bottom > vh + 1){
      if (out.off.length < 12) out.off.push({t: x.txt, box: [Math.round(x.r.left), Math.round(x.r.top), Math.round(x.r.right), Math.round(x.r.bottom)]});
    }
    let p = x.el.parentElement;
    while (p && p !== root.parentElement){
      const c = getComputedStyle(p);
      if (c.overflow !== 'visible' || c.overflowX !== 'visible' || c.overflowY !== 'visible'){
        const pr = p.getBoundingClientRect();
        if (x.r.right > pr.right + 2 || x.r.bottom > pr.bottom + 2 || x.r.left < pr.left - 2 || x.r.top < pr.top - 2){
          if (out.clipped.length < 12) out.clipped.push({t: x.txt, box: [Math.round(x.r.left), Math.round(x.r.top), Math.round(x.r.right), Math.round(x.r.bottom)], clip: [Math.round(pr.left), Math.round(pr.top), Math.round(pr.right), Math.round(pr.bottom)]});
        }
        break;
      }
      p = p.parentElement;
    }
  }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++){
    const a = texts[i], b = texts[j];
    if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
    if (layer(a.el) !== layer(b.el)) continue;   // 跨层整屏浮层=有意叠化
    const x1 = Math.max(a.r.left, b.r.left), x2 = Math.min(a.r.right, b.r.right);
    const y1 = Math.max(a.r.top, b.r.top), y2 = Math.min(a.r.bottom, b.r.bottom);
    if (x2 - x1 < 2 || y2 - y1 < 2) continue;
    const area = (x2 - x1) * (y2 - y1);
    const minA = Math.min(a.r.width * a.r.height, b.r.width * b.r.height);
    if (area > 0.30 * minA && area > 60){
      if (out.overlaps.length < 12) out.overlaps.push({a: a.txt, b: b.txt, frac: +(area / minA).toFixed(2)});
    }
  }
  const cap = root.querySelector('.cap-inner');
  if (cap){
    const cs = getComputedStyle(cap);
    const r = cap.getBoundingClientRect();
    out.cap = {fs: parseFloat(cs.fontSize), h: Math.round(r.height), w: Math.round(r.width), lh: parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.36};
  }
  return out;
}
"""


def run_dom(a, tmp):
    ui = Path(a.workdir) / a.ui
    if not ui.exists():
        chk(False, "DOM 排版检查", f"找不到 {ui}")
        return {}
    from playwright.sync_api import sync_playwright
    scenes = json.load(open(Path(a.workdir) / a.scenes, encoding="utf-8"))
    fracs = [0.25, 0.5, 0.75, 0.95]
    page_errs = []
    details = {"scenes": len(scenes), "samples": 0, "texts": 0, "min_fs": 99.0,
               "small": [], "off": [], "clipped": [], "overlaps": [], "warn_small": 0,
               "caption_fs": 0.0, "caption_max_lines": 0.0, "js_errors": []}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True,
                              args=["--force-color-profile=srgb", "--disable-lcd-text"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.on("pageerror", lambda e: page_errs.append(str(e)[:160]))
        pg.goto(ui.resolve().as_uri())
        pg.evaluate("document.fonts.ready.then(()=>true)")
        pg.wait_for_timeout(300)
        for sc in scenes:
            fa, fb = sc["fa"], sc["fb"]
            for fr in fracs:
                t = (fa + (fb - fa) * fr) / 30.0
                r = pg.evaluate(DOM_JS, {"t": round(t, 5), "minFont": a.min_font, "warnFont": a.warn_font})
                details["samples"] += 1
                details["texts"] += r["n"]
                if isinstance(r["rendered"], str) and r["rendered"].startswith("ERR"):
                    details["js_errors"].append(f"{sc['id']}@{t:.2f}: {r['rendered'][:120]}")
                if r["n"] > 0 and r["minFs"] < details["min_fs"]:
                    details["min_fs"] = r["minFs"]
                details["warn_small"] += r.get("warnSmall", 0)
                for x in r["small"]:
                    details["small"].append({"scene": sc["id"], "t": round(t, 2), **x})
                for x in r["off"]:
                    details["off"].append({"scene": sc["id"], "t": round(t, 2), **x})
                for x in r["clipped"]:
                    details["clipped"].append({"scene": sc["id"], "t": round(t, 2), **x})
                for x in r["overlaps"]:
                    details["overlaps"].append({"scene": sc["id"], "t": round(t, 2), **x})
                if r.get("cap"):
                    c = r["cap"]
                    details["caption_fs"] = max(details["caption_fs"], c["fs"])
                    details["caption_min_fs"] = min(details.get("caption_min_fs", 99), c["fs"])
                    lines = c["h"] / max(1.0, c["lh"])
                    details["caption_max_lines"] = max(details["caption_max_lines"], round(lines, 2))
        b.close()
    # 去重保留前 20 条
    for k in ("small", "off", "clipped", "overlaps"):
        details[k] = details[k][:20]
    details["js_errors"] = details["js_errors"][:10]
    details["caption_min_fs"] = round(details.get("caption_min_fs", 0), 1)
    details["caption_fs"] = round(details["caption_fs"], 1)
    details["min_fs"] = round(details["min_fs"], 1)
    details["page_errors"] = page_errs[:5]

    chk(not details["js_errors"], "场景脚本无 JS 报错",
        f"{len(details['js_errors'])} 处" if details["js_errors"] else f"{details['scenes']} 场景 × {len(fracs)} 时刻")
    chk(not details["off"], "文字不越出 1080×1920 画面",
        f"{len(details['off'])} 处" + (f"：{details['off'][0]}" if details["off"] else ""))
    chk(not details["clipped"], "文字不被容器裁切",
        f"{len(details['clipped'])} 处" + (f"：{details['clipped'][0]}" if details["clipped"] else ""))
    chk(not details["overlaps"], "同层文字不重叠",
        f"{len(details['overlaps'])} 处" + (f"：{details['overlaps'][0]}" if details["overlaps"] else ""))
    chk(not details["small"], f"正文最小字号 ≥ {a.min_font}px @1080",
        f"最小 {details['min_fs']}px" + (f"；违规 {details['small'][:3]}" if details["small"] else ""))
    details["warn_small_note"] = f"辅助标注（页眉/角标/轴标签）< {a.warn_font}px：{details['warn_small']} 处（设计允许，仅统计）"
    info(True, "辅助标注字号统计", details["warn_small_note"])
    eff = details["caption_fs"] * a.mobile_width / 1080.0
    chk(details["caption_fs"] >= 30 and eff >= a.min_mobile_font,
        f"字幕手机有效字号 ≥ {a.min_mobile_font}px @{a.mobile_width}宽",
        f"CSS {details['caption_fs']}px → 手机 {eff:.1f}px；最多 {details['caption_max_lines']} 行")
    details["caption_mobile_px"] = round(eff, 1)
    return details


def run_video(a, tmp):
    video = Path(a.workdir) / a.video
    if not video.exists():
        chk(False, "视频动态检查", f"找不到 {video}")
        return {}
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        stdout=subprocess.PIPE, text=True).stdout.strip() or 0)
    out = {"duration": round(dur, 2), "black": [], "freeze": []}
    # 黑帧
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video),
                        "-vf", f"blackdetect=d={a.black_dur}:pix_th=0.10", "-an", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", r.stderr):
        out["black"].append([round(float(m.group(1)), 2), round(float(m.group(2)), 2)])
    # 长静帧
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video),
                        "-vf", f"freezedetect=n=-55dB:d={a.freeze_dur}", "-an", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    st = None
    for line in r.stderr.splitlines():
        m = re.search(r"freeze_start: ([\d.]+)", line)
        if m:
            st = float(m.group(1)); continue
        m = re.search(r"freeze_end: ([\d.]+)", line)
        if m and st is not None:
            out["freeze"].append([round(st, 2), round(float(m.group(1)), 2)]); st = None
    if st is not None:
        out["freeze"].append([round(st, 2), round(dur, 2)])
    chk(not out["black"], "全片无黑帧", f"{out['black']}" if out["black"] else f"{out['duration']}s 扫描")
    chk(not out["freeze"], f"无 ≥{a.freeze_dur}s 长静帧",
        f"{out['freeze'][:4]}" if out["freeze"] else "freezedetect -55dB")
    return out


def run_mobile(a, tmp, dur):
    video = Path(a.workdir) / a.video
    sheet = Path(a.sheet)
    if not sheet.is_absolute():
        sheet = Path(a.workdir) / sheet
    try:
        sheet.parent.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        pass
    from PIL import Image, ImageDraw
    n = max(1, a.mobile_frames)
    w = a.mobile_width
    h = round(w * 1920 / 1080)
    cols = min(4, n)
    rows = (n + cols - 1) // cols
    ims = []
    # 跳过第 1 帧封面：取正片区间均匀分布
    start, end = 1.0, max(2.0, dur - 0.5)
    for i in range(n):
        t = start + (end - start) * (i + 0.5) / n
        p = tmp / f"m{i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", str(p)], check=True)
        im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 58, 20], fill=(0, 0, 0))
        d.text((4, 4), f"{t:.1f}s", fill=(255, 255, 0))
        ims.append(im)
    canvas = Image.new("RGB", (w * cols, h * rows), (8, 12, 14))
    for i, im in enumerate(ims):
        canvas.paste(im, ((i % cols) * w, (i // cols) * h))
    canvas.save(sheet, quality=88)
    chk(sheet.exists() and sheet.stat().st_size > 10000, f"手机宽度（{w}px）可读性联系表",
        str(sheet))
    return {"sheet": str(sheet), "frames": n, "width": w}


def main():
    ap = argparse.ArgumentParser(description="观感自动验收 V2.5")
    ap.add_argument("--workdir", default=".")
    ap.add_argument("--video", default="")
    ap.add_argument("--scenes", default="scene_frames.json")
    ap.add_argument("--ui", default="ui/index.html")
    ap.add_argument("--min-font", type=float, default=13.0)
    ap.add_argument("--warn-font", type=float, default=18.0)
    ap.add_argument("--min-mobile-font", type=float, default=9.0)
    ap.add_argument("--mobile-width", type=int, default=390)
    ap.add_argument("--mobile-frames", type=int, default=8)
    ap.add_argument("--sheet", default="qa/qa_visual_mobile.jpg")
    ap.add_argument("--black-dur", type=float, default=0.1)
    ap.add_argument("--freeze-dur", type=float, default=2.5)
    ap.add_argument("--skip-dom", action="store_true")
    ap.add_argument("--skip-video", action="store_true")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="qav_"))
    report = {"video": a.video, "passed": OK, "failed": BAD, "warnings": []}
    if not a.skip_dom:
        report["dom"] = run_dom(a, tmp)
    if not a.skip_video and a.video:
        report["motion"] = run_video(a, tmp)
        dur = report["motion"].get("duration", 0)
        if dur > 0:
            report["mobile"] = run_mobile(a, tmp, dur)
    report["warnings"] = WARN
    if a.json:
        p = Path(a.json)
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
        except FileExistsError:
            pass
        json.dump(report, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n== 观感验收：PASS {len(OK)} / FAIL {len(BAD)} / WARN {len(WARN)} ==")
    sys.exit(0 if not BAD else 1)


if __name__ == "__main__":
    main()
