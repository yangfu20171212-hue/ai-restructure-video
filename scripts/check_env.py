#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""开工前环境自检：ffmpeg / 编码器 / Python 库 / 字体 / Playwright Chrome / 语音识别。

用法: python3 check_env.py [--quiet]
退出码: 0 = 全通过；1 = 有缺失（打印修复建议）
"""
import importlib.util, os, shutil, subprocess, sys
from pathlib import Path

HOME = Path.home()
FONTS = [
    ("思源黑体 Regular", HOME / "Library/Fonts/SourceHanSansSC-Regular.otf"),
    ("思源黑体 Medium", HOME / "Library/Fonts/SourceHanSansSC-Medium.otf"),
    ("思源黑体 Bold", HOME / "Library/Fonts/SourceHanSansSC-Bold.otf"),
    ("思源黑体 Heavy", HOME / "Library/Fonts/SourceHanSansSC-Heavy.otf"),
    ("DIN Alternate Bold", Path("/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf")),
    ("DIN Condensed Bold", Path("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf")),
]
MODS = [
    ("numpy", "numpy"), ("scipy", "scipy"), ("Pillow", "PIL"), ("playwright", "playwright"),
    ("mlx_whisper（转写）", "mlx_whisper"),
]
HINTS = {
    "ffmpeg": "brew install ffmpeg",
    "playwright": "pip3 install playwright  # 用 channel='chrome'，无需 playwright install",
    "mlx_whisper": "pip3 install mlx-whisper  # Apple Silicon 专用",
}


def r(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def main():
    fails = []
    print("== 二进制 ==")
    for b in ("ffmpeg", "ffprobe", "swiftc"):
        p = shutil.which(b)
        if b == "swiftc" and not p:
            p = shutil.which("xcrun") and "xcrun swiftc"
        print(("  [OK] " if p else "  [MISS] ") + f"{b}: {p or '-'}")
        if not p:
            fails.append((b, "xcode-select --install 或 brew install ffmpeg"))
    rc, out = r(["ffmpeg", "-version"])
    if rc == 0:
        print("  ffmpeg", out.splitlines()[0].split(" Copyright")[0])
        rc2, enc = r(["ffmpeg", "-hide_banner", "-encoders"])
        for e in ("libx264", "aac"):
            ok = e in enc
            print(f"  [{'OK' if ok else 'MISS'}] encoder {e}")
            if not ok:
                fails.append(("encoder " + e, "重装带 libx264/aac 的 ffmpeg"))
    print("== Python 库 ==")
    for name, mod in MODS:
        ok = importlib.util.find_spec(mod) is not None
        hard = "mlx_whisper" not in mod
        print(f"  [{'OK' if ok else ('MISS' if hard else 'WARN')}] {name}")
        if not ok and hard:
            fails.append((name, f"pip3 install {mod}"))
    print("== 字体 ==")
    for name, p in FONTS:
        ok = p.exists()
        print(f"  [{'OK' if ok else 'MISS'}] {name}: {p.name}")
        if not ok:
            fails.append((name, "装入 ~/Library/Fonts（思源黑体 SC）+ 系统 Supplemental 的 DIN"))
    print("== Playwright + 系统 Chrome ==")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(channel="chrome", headless=True)
            v = b.version
            b.close()
        print(f"  [OK] chrome headless {v}")
    except Exception as e:
        print("  [MISS] ", str(e)[:120])
        fails.append(("playwright chrome", HINTS["playwright"]))
    print("== 语音识别 ==")
    try:
        import mlx_whisper  # noqa
        print("  [OK] mlx_whisper 可用（模型 mlx-community/whisper-large-v3-turbo 首次运行自动下载）")
    except Exception:
        print("  [WARN] mlx_whisper 不可用 → 需手动提供 audio.json / audio_words.json")
    print(f"\n结果：{'全部就绪 ✅' if not fails else str(len(fails)) + ' 项缺失'}")
    for n, h in fails:
        print(f"  - {n}: {h}")
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
