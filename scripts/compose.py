#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐场景合成 MP4 片段：demo=透明 UI 层 + PIP + 圆环；full=base_cut 真人 + 透明图形层；end=纯 UI。

工作目录（在 workdir 下运行）需有:
  scene_frames.json  gfx/<sid>/xxxxx.png（render_scene.py 产出）  pip/<sid>/xxxxx.png（pip_extract.py 产出）
  ring.png（assets/ring.png 复制）  base_cut.mp4（仅 full 场景需要）

用法:
  python3 compose.py            # 全部场景（含转场）
  python3 compose.py s3 s9      # 只重做指定场景（含转场）
  python3 compose.py --no-trans # 不做场景转场（纯硬切）
  python3 compose.py --trans 5  # 转场帧数（默认 5 帧≈0.167s 缓出溶解）
产出: seg/<sid>.mp4 与 segs.txt（按 scene_frames.json 顺序，供 concat）；seg/clean/<sid>.mp4 为未加转场的原始合成段
转场规则: 仅当相邻场景类型变化（full↔demo、full→end）时在 B 的首 N 帧做「A 尾帧淡出」缓出溶解；
          同类型（demo→demo）保持硬切，避免两屏文字叠影。
局部重做自动处理（V2.6）:
  - 指定场景重建后自动删除其尾帧缓存 seg/clean/_last_<sid>.png，下游转场改用新尾帧（不必手工清缓存）；
  - 若指定场景的下一场类型变化（转场落在下一场首帧），自动把下一场一并加入重做列表并打印提示。
"""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

SCENES = json.load(open("scene_frames.json", encoding="utf-8"))
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30',
       '-g', '60', '-keyint_min', '60', '-sc_threshold', '0', '-profile:v', 'high', '-level', '4.2',
       '-x264-params', 'keyint=60:min-keyint=60:scenecut=0:bframes=2',
       '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart']


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        print("FAIL", " ".join(cmd[:10]), r.stderr[-800:])
        raise SystemExit(1)


def build(s):
    sid, fa, fb, typ = s["id"], s["fa"], s["fb"], s["type"]
    n = fb - fa
    out = f"seg/{sid}.mp4"
    if typ == "demo":
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'gfx/{sid}/%05d.png',
               '-framerate', '30', '-i', f'pip/{sid}/%05d.png', '-loop', '1', '-framerate', '30', '-i', 'ring.png',
               '-filter_complex',
               "[0:v][1:v]overlay=700:1142:format=auto[t];[t][2:v]overlay=646:1088:format=auto,format=yuv420p[v]",
               '-map', '[v]', '-frames:v', str(n)] + ENC + [out]
    elif typ == "full":
        ss = max(0.0, fa / 30.0 - 0.2)          # 快进 seek，再按帧偏移精确 trim（避免长片 trim 只出 1 帧）
        bf = round(ss * 30); off = fa - bf
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.4f}', '-i', 'base_cut.mp4',
               '-framerate', '30', '-i', f'gfx/{sid}/%05d.png',
               '-filter_complex',
               f"[0:v]trim=start_frame={off}:end_frame={off + n},setpts=PTS-STARTPTS[b];"
               "[b][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
               '-map', '[v]', '-frames:v', str(n)] + ENC + [out]
    else:  # end
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'gfx/{sid}/%05d.png'] + ENC + [out]
    t0 = time.time(); run(cmd)
    print(sid, "ok", n, "frames", round(time.time() - t0, 1), "s", flush=True)


def extract_last(sid, n, out):
    """从 seg/<sid>.mp4 取最后一帧为 PNG。"""
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', f'seg/{sid}.mp4',
           '-vf', f'select=eq(n\\,{n - 1})', '-frames:v', '1', out]
    run(cmd)


def apply_trans(prev_id, sid, n, k):
    """把 prev 的尾帧淡出叠在 sid 的前 k 帧上（缓出平方曲线），重编码 seg/<sid>.mp4。"""
    prev_last = f'seg/clean/_last_{prev_id}.png'
    pn = next(s['fb'] - s['fa'] for s in SCENES if s['id'] == prev_id)
    if not os.path.exists(prev_last):
        extract_last(prev_id, pn, prev_last)
    D = k / 30.0 * 1.08           # 淡出总时长
    aexpr = f"255*pow(max(0\\,1-(T+0.0333)/{D:.4f})\\,2)"
    fc = (f"[0:v]format=rgba[b];[1:v]format=rgba,"
          f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{aexpr}'[ov];"
          f"[b][ov]overlay=0:0:format=auto,format=yuv420p[v]")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', f'seg/clean/{sid}.mp4',
           '-loop', '1', '-framerate', '30', '-i', prev_last,
           '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n)] + ENC + [f'seg/{sid}.mp4']
    t0 = time.time(); run(cmd)
    print(sid, 'trans', k, 'f', round(time.time() - t0, 1), 's', flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    trans = 5
    if '--no-trans' in args:
        trans = 0; args = [x for x in args if x != '--no-trans']
    if '--trans' in args:
        i = args.index('--trans'); trans = int(args[i + 1]); args = args[:i] + args[i + 2:]
    ids = args
    if ids:
        # V2.6: 类型变化的转场落在「下一场」首帧 —— 指定场景重做时自动把它后面那个不同类型场景一并重做，
        # 否则下游仍嵌着旧尾帧的转场（以前靠人记「改 s0 要 compose s0 s1」，现在自动补）。
        wanted = set(ids)
        for i, s in enumerate(SCENES):
            if s['id'] in ids and i + 1 < len(SCENES) and SCENES[i + 1]['type'] != s['type']:
                nxt = SCENES[i + 1]['id']
                if nxt not in wanted:
                    print(f"自动补做转场场景: {nxt}（{s['id']}→{nxt} 类型变化）", flush=True)
                    wanted.add(nxt)
        ids = [s['id'] for s in SCENES if s['id'] in wanted]
    os.makedirs('seg/clean', exist_ok=True)
    todo = [s for s in SCENES if (not ids or s['id'] in ids)]
    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(build, todo))
    # 同步 clean 副本（未加转场的原始段）并清掉本轮重做场景的旧尾帧缓存
    for s in todo:
        sid = s['id']
        shutil.copyfile(f"seg/{sid}.mp4", f"seg/clean/{sid}.mp4")
        cache = f"seg/clean/_last_{sid}.png"
        if os.path.exists(cache):
            os.remove(cache)
    # 转场：仅类型变化的边界（full↔demo / full→end）
    for i in range(1, len(SCENES)):
        cur = SCENES[i]
        if todo and cur['id'] not in [x['id'] for x in todo]:
            continue
        if trans <= 0 or cur['type'] == SCENES[i - 1]['type']:
            continue
        apply_trans(SCENES[i - 1]['id'], cur['id'], cur['fb'] - cur['fa'], trans)
    with open("segs.txt", "w") as f:
        for s in SCENES:
            f.write(f"file 'seg/{s['id']}.mp4'\n")
    print("segs.txt written", len(SCENES))
