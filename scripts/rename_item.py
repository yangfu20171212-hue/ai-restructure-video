#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""品项 / 术语全局替换 + 残留校验 + 重渲范围计算。

用于「把片中的 X 改成 Y」这类改字需求（如 001 期：水光针头 9pin → 玻尿酸 1ml）。
只改工程目录中的文本层（ui/data.js、ui/scenes_s*.js、ui/scenes_full.js、kit.json、
captions*.json、05_发布文案.md、06_交付说明*.md），不动音轨与剪辑。

用法：
  # 1) 先 dry-run 看命中
  python3 rename_item.py --dir . --map "水光针头 9pin=>玻尿酸 1ml" --map "水光针头=>玻尿酸"

  # 2) 确认后写入（--apply），并打印必须重渲的场景
  python3 rename_item.py --dir . --apply --map "水光针头 9pin=>玻尿酸 1ml" --map "水光针头=>玻尿酸"

  # 3) 改完 + 重渲后校验残留（退出码 1 = 仍有旧词残留）
  python3 rename_item.py --dir . --verify --old "水光针头" --old "9pin"

规则：
  - --map 按给到顺序依次替换，长串务必排在前面（先 "水光针头 9pin" 再 "水光针头"）。
  - 若 ui/data.js 被改（EP_MODULE/EP_AI 顶栏）→ 所有 type=demo 且含 demoShell 的场景全部重渲。
  - 若 ui/scenes_sX.js 被改 → 仅该 sX 重渲。
  - 写完后按「重渲 → compose → concat → 封装 → qa_check」顺序复跑。
"""
import argparse
import glob
import json
import os
import re
import sys


def scene_type_map(d):
    p = os.path.join(d, 'scene_frames.json')
    if not os.path.exists(p):
        return {}
    try:
        arr = json.load(open(p, encoding='utf-8'))
        return {s['id']: s.get('type', '') for s in arr}
    except Exception:
        return {}


def demo_scenes(d, stypes):
    ids = []
    for f in sorted(glob.glob(os.path.join(d, 'ui', 'scenes_s*.js'))):
        sid = re.sub(r'^scenes_(s\d+)\.js$', r'\1', os.path.basename(f))
        if 'demoShell' in open(f, encoding='utf-8').read():
            ids.append(sid)
    if not ids and stypes:
        ids = [k for k, v in stypes.items() if v == 'demo']
    return sorted(set(ids), key=lambda x: int(x[1:]) if x[1:].isdigit() else 0)


def target_files(d):
    fs = []
    for rel in ('ui/data.js', 'ui/scenes_full.js', 'kit.json',
                'captions.json', 'captions_plain.json', 'captions_src.json'):
        p = os.path.join(d, rel)
        if os.path.exists(p):
            fs.append(p)
    fs += sorted(glob.glob(os.path.join(d, 'ui', 'scenes_s*.js')))
    for pat in ('05_发布文案*.md', '06_交付说明*.md', '资料卡*.json'):
        fs += sorted(glob.glob(os.path.join(d, pat)))
    seen, out = set(), []
    for p in fs:
        rp = os.path.realpath(p)
        if rp not in seen:
            seen.add(rp)
            out.append(p)
    return out


def uniq_keep_order(xs):
    seen, out = set(), []
    for x in xs:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def report(rerender, apply=True, stypes=None):
    stypes = stypes or {}
    demo = demo_scenes(os.getcwd(), stypes)
    if rerender:
        print('\n需重渲场景（%d 个）：%s' % (len(rerender), ', '.join(rerender)))
        full = [s for s in rerender if stypes.get(s) != 'demo' and s not in demo]
        if full:
            print('  ⚠ 其中非 demo 场景（full/end 段，页面不带顶栏）：%s' % ', '.join(full))
        print('后续步骤：')
        if demo:
            print('  1) cd ui && for s in %s; do :; done  # 用 render_scene.py 并行重渲上述场景' % ' '.join(rerender))
        print('  2) python3 $SK/scripts/compose.py   # 重新合成受影响段（含类型变化边界转场）')
        print('  3) concat → 封装 embed_cover → qa_check.py → 更新 06 交付说明（MD5/大小/版本记录）')
    else:
        print('\n无需重渲。')


def main():
    ap = argparse.ArgumentParser(description='品项/术语全局替换 + 残留校验 + 重渲范围')
    ap.add_argument('--dir', default='.')
    ap.add_argument('--map', action='append', default=[], metavar='旧=>新', help='可多次；按顺序应用')
    ap.add_argument('--apply', action='store_true', help='写入（不加则只报告）')
    ap.add_argument('--verify', action='store_true', help='只检查 --old 词是否仍有残留')
    ap.add_argument('--old', action='append', default=[], help='verify 模式下要检查的旧词')
    a = ap.parse_args()
    d = a.dir
    stypes = scene_type_map(d)

    if a.verify:
        olds = a.old or [m.split('=>')[0] for m in a.map if '=>' in m]
        if not olds:
            print('verify 需要 --old 或 --map'); sys.exit(2)
        hits = 0
        for f in target_files(d):
            txt = open(f, encoding='utf-8').read()
            for w in olds:
                n = txt.count(w)
                if n:
                    hits += n
                    print('残留 %-44s  %-12s x%d' % (os.path.relpath(f, d), w, n))
        if hits:
            print('\nFAIL：仍有 %d 处旧词残留，需全部替换后再渲染' % hits)
            sys.exit(1)
        tf = target_files(d)
        if not tf:
            print('WARN：--dir 未发现任何可校验文件（ui/data.js、ui/scenes_s*.js、captions*.json、05/06 等）')
            print('      请确认 --dir 指向当期工程目录（含 ui/），而不是空目录或 skill 目录')
            sys.exit(2)
        print('PASS：无旧词残留（%d 个词，扫描 %d 个文件）' % (len(olds), len(tf)))
        sys.exit(0)

    maps = []
    for m in a.map:
        if '=>' not in m:
            print('--map 需为 "旧=>新"，收到：%r' % m); sys.exit(2)
        o, n = m.split('=>', 1)
        maps.append((o, n))
    if not maps:
        print('需要 --map "旧=>新"（或 --verify）'); sys.exit(2)

    rerender, total = [], 0
    for f in target_files(d):
        txt = open(f, encoding='utf-8').read()
        new = txt
        detail = []
        for o, n in maps:
            c = new.count(o)
            if c:
                new = new.replace(o, n)
                detail.append('%s×%d' % (o[:16], c))
                total += c
        if new != txt:
            base = os.path.basename(f)
            if base == 'data.js':
                rerender += demo_scenes(d, stypes)
            m = re.match(r'scenes_(s\d+)\.js$', base)
            if m:
                rerender.append(m.group(1))
            print('%-44s %s' % (os.path.relpath(f, d), '  '.join(detail)))
            if a.apply:
                open(f, 'w', encoding='utf-8').write(new)

    rerender = uniq_keep_order(rerender)
    for s in sorted(set(stypes) - set(rerender)):
        pass
    print('\n%s：共命中 %d 处。' % ('已写入' if a.apply else 'DRY-RUN（加 --apply 才写入）', total))
    if not a.apply and rerender:
        print('如应用，需重渲：%s' % ', '.join(rerender))
    if a.apply:
        report(rerender, True, stypes)
        print('\n完成后务必执行残留校验：')
        print('  python3 %s --dir %s --verify %s' % (
            os.path.abspath(__file__), d, ' '.join('--old "%s"' % m[0] for m in maps)))


if __name__ == '__main__':
    main()
