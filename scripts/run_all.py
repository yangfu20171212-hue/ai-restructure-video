#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一条命令跑完成片收尾（V2.6）：人不用记任何命令。

顺序（每步自动，失败即停）:
  0. 拉最新 skill（sync_pull.sh）
  1. 重渲（可选 --render）—— render_scene.py 自动重建 ui/scenes.js
  2. 合成（--compose）—— compose.py 自动清旧尾帧缓存、自动补下游转场场景 → concat → 混入音轨 → 封面写首帧
  3. 三 QA：qa_check（13 项）＋ qa_visual（9 项）＋ check_data_consistency（3 项）
  4. 推送 skill 到 GitHub（可选 --push "说明"）
  5. 归档交付（--deliver）：01 成片、06 自动更新参数与构建记录、07 重打 skill zip、手机联系表
  6. 写 qa/qa_summary.json，打印汇总

用法（在当期工程目录下）:
  SK=~/.workbuddy/skills/ai-restructure-video
  # 只是重新合成 + 三 QA + 交付 + 推送（全量重合成，不重渲）
  python3 "$SK/scripts/run_all.py" --compose all --audio final_audio_raw.wav --out final_v9.mp4 \
      --deliver "../AI重构医美_001_xxx" --push "提交说明"

  # 改了某几个场景 JS：自动重建 scenes.js → 只重渲这几个 → 自动补合成下游转场 → 三 QA → 交付
  python3 "$SK/scripts/run_all.py" --render s0,s1 --audio final_audio_raw.wav --out final_v9.mp4 \
      --deliver "../AI重构医美_001_xxx"

  # 已有成片，只跑三 QA + 交付归档
  python3 "$SK/scripts/run_all.py" --video final_v9.mp4 --deliver "../AI重构医美_001_xxx"

退出码: 0 全部通过并完成；1 某步失败（QA FAIL / 命令报错）；2 参数或文件缺失。
"""
import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
SCRIPTS = SK / "scripts"


class StageFail(Exception):
    pass


def log(msg, mark=""):
    print(("  " + mark + " " if mark else "") + msg, flush=True)


def stage_head(n, total, title):
    print(f"\n{'=' * 64}\n[{n}/{total}] {title}\n{'=' * 64}", flush=True)


def run_cmd(cmd, cwd=None, timeout=None, quiet=False):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True, timeout=timeout)
    if not quiet and p.returncode != 0:
        tail = ((p.stdout or "") + "\n" + (p.stderr or "")).strip()[-1500:]
        print(tail, flush=True)
    return p, round(time.time() - t0, 1)


def must(cmd, cwd=None, timeout=None, what=""):
    p, sec = run_cmd(cmd, cwd=cwd, timeout=timeout)
    if p.returncode != 0:
        raise StageFail(f"{what or cmd[0]} 失败（exit {p.returncode}）")
    return p, sec


def resolve_any(p, workdir):
    """相对路径：先按当前目录，其次按 workdir；返回绝对 Path（不要求存在）。"""
    if not p:
        return None
    q = Path(p).expanduser()
    if q.is_absolute():
        return q
    if q.exists():
        return q.resolve()
    w = workdir / q
    if w.exists():
        return w.resolve()
    return q.resolve()


def md5_file(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def skill_info():
    """返回 (版本号, 短 commit, 是否 dirty)。"""
    ver, commit = "?", "?"
    try:
        txt = (SK / "SKILL.md").read_text(encoding="utf-8")
        m = re.search(r"版本\s*\*\*(V[\d.]+)\*\*", txt)
        if m:
            ver = m.group(1)
    except Exception:
        pass
    try:
        p = subprocess.run(["git", "-C", str(SK), "rev-parse", "--short", "HEAD"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if p.returncode == 0:
            commit = p.stdout.strip()
    except Exception:
        pass
    return ver, commit


def fmt_ts(sec):
    mm = int(sec // 60)
    ss = sec - mm * 60
    return f"{mm:02d}:{ss:05.2f}"


def find_cover(workdir, deliver, given):
    if given:
        p = resolve_any(given, workdir)
        if not p.exists():
            raise StageFail(f"封面不存在: {p}")
        return p
    cands = []
    for d in (workdir, deliver):
        if d and Path(d).is_dir():
            cands += sorted(Path(d).glob("02_封面*.png"))
    if cands:
        return cands[0].resolve()
    return None


def find_audio(workdir, given):
    if given:
        p = resolve_any(given, workdir)
        if not p.exists():
            raise StageFail(f"音轨不存在: {p}")
        return p
    for n in ("final_audio.wav", "final_audio_raw.wav"):
        p = workdir / n
        if p.exists():
            return p
    raise StageFail("未找到音轨：请用 --audio 指定（final_audio.wav / final_audio_raw.wav，未做封面静音偏移的那一版）")


def rebuild_scenes_js(workdir):
    """同 render_scene.py 的逻辑：scenes_full.js + scenes_s*.js → scenes.js（结果有变化才写）。"""
    ui = workdir / "ui"
    full = ui / "scenes_full.js"
    if not full.exists():
        return None
    parts = sorted(ui.glob("scenes_s*.js"), key=lambda p: (int(re.sub(r"\D", "", p.stem) or 0), p.name))
    if not parts:
        return None
    merged = "".join(p.read_text(encoding="utf-8") for p in [full] + parts)
    out = ui / "scenes.js"
    old = out.read_text(encoding="utf-8") if out.exists() else None
    if old != merged:
        out.write_text(merged, encoding="utf-8")
        return f"ui/scenes.js 已重建（scenes_full.js + {len(parts)} 个 scenes_s*.js）"
    return None


def do_pull():
    r = subprocess.run(["bash", str(SCRIPTS / "sync_pull.sh")], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
    out = (r.stdout + r.stderr).strip()
    for line in out.splitlines():
        log(line)
    if r.returncode == 0:
        return True, out
    if r.returncode == 3:
        log("本地 skill 有尚未推送的提交；按本地版本继续（收尾可加 --push 推送）", "⚠️")
    elif r.returncode == 2:
        log("当前 skill 目录不是 git 仓库；按本地文件继续（无法同步 GitHub）", "⚠️")
    else:
        log(f"拉取失败（exit {r.returncode}）；按本地版本继续", "⚠️")
    return False, out


def render_scenes(workdir, ids, jobs):
    bad = []
    def one(sid):
        p, sec = run_cmd([sys.executable, str(SCRIPTS / "render_scene.py"), sid], cwd=workdir)
        out = (p.stdout or "").strip()
        err = ("JSERR" in out) or ("Error" in (p.stderr or ""))
        log(f"render {sid}: exit {p.returncode}  {sec}s  {out.splitlines()[-1] if out else ''}",
            "✅" if (p.returncode == 0 and not err) else "❌")
        if p.returncode != 0 or err:
            bad.append(sid)
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        list(ex.map(one, ids))
    if bad:
        raise StageFail(f"渲染失败/JS 报错场景: {', '.join(bad)}")


def compose_and_build(workdir, compose_mode, ids, audio, cover, out_path, jobs):
    if compose_mode == "all" or not ids:
        cmd = [sys.executable, str(SCRIPTS / "compose.py")]
    else:
        cmd = [sys.executable, str(SCRIPTS / "compose.py")] + ids
    p, sec = run_cmd(cmd, cwd=workdir)
    for line in (p.stdout or "").strip().splitlines():
        log(line)
    if p.returncode != 0:
        raise StageFail("compose.py 失败")
    log(f"compose 完成（{sec}s）", "✅")

    track = workdir / "video_track_auto.mp4"
    must(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "segs.txt",
          "-c", "copy", str(track)], cwd=workdir, what="concat 拼接")
    log("video_track 拼接完成", "✅")

    nocover = workdir / "final_nocover.mp4"
    must(["ffmpeg", "-v", "error", "-y", "-i", str(track), "-i", str(audio),
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
          "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
          "-movflags", "+faststart", str(nocover)], cwd=workdir, what="混入音轨")
    log("音轨混流完成", "✅")

    if out_path:
        out_path = resolve_any(str(out_path), workdir)
        if out_path.exists() and out_path.suffix != ".mp4":
            raise StageFail(f"--out 必须是 .mp4: {out_path}")
    else:
        out_path = workdir / "final_auto.mp4"
    p, sec = run_cmd([sys.executable, str(SCRIPTS / "embed_cover.py"),
                      "--video", str(nocover), "--cover", str(cover), "--out", str(out_path)],
                     cwd=workdir)
    if p.returncode != 0:
        raise StageFail("embed_cover.py 失败")
    log(f"封面写入第 1 帧 → {out_path.name}（{sec}s）", "✅")
    return out_path


def do_qa(workdir, video, cover, json_dir, print_all=False):
    qa_dir = json_dir or (workdir / "qa")
    qa_dir.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("qa_check（机器验收 13 项）",
         [sys.executable, str(SCRIPTS / "qa_check.py"), "--video", str(video),
          "--scenes", "scene_frames.json"] +
         (["--cover", str(cover)] if cover else []) +
         ["--json", str(qa_dir / "qa_report.json")],
         qa_dir / "qa_report.json", "qa_report.log"),
        ("qa_visual（观感 9 项＋手机联系表）",
         [sys.executable, str(SCRIPTS / "qa_visual.py"), "--video", str(video),
          "--scenes", "scene_frames.json", "--json", str(qa_dir / "qa_visual.json")],
         qa_dir / "qa_visual.json", "qa_visual.log"),
        ("check_data_consistency（三向数据 3 项）",
         [sys.executable, str(SCRIPTS / "check_data_consistency.py"),
          "--json", str(qa_dir / "qa_consistency.json")],
         qa_dir / "qa_consistency.json", "qa_consistency.log"),
    ]
    results = []
    for title, cmd, jf, logname in jobs:
        print(f"\n---- {title} ----", flush=True)
        p, sec = run_cmd(cmd, cwd=workdir)
        full = (p.stdout or "") + ("\n" + p.stderr if p.stderr else "")
        (qa_dir / logname).write_text(full, encoding="utf-8")
        show = full.splitlines() if print_all else [
            l for l in full.splitlines() if l.startswith(("[FAIL]", "[WARN]", "结果", "==")) or "未通过" in l]
        for l in show[-14:]:
            print("  " + l, flush=True)
        data = {}
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            pass
        passed = data.get("passed", [])
        failed = data.get("failed", [])
        rec = {"title": title, "exit": p.returncode, "passed": passed, "failed": failed,
               "warn": data.get("warnings", []), "sec": sec,
               "json": str(jf.relative_to(workdir)) if str(jf).startswith(str(workdir)) else str(jf)}
        if jf.name == "qa_report.json":
            rec.update({"frames": data.get("frames"), "duration": data.get("duration"),
                        "lufs": data.get("lufs"), "tp": data.get("tp")})
        if jf.name == "qa_visual.json":
            rec["dom"] = data.get("dom", {})
        if jf.name == "qa_consistency.json":
            rec["speech_tokens"] = data.get("speech_tokens")
            rec["caption_tokens"] = data.get("caption_tokens")
            rec["scene"] = {k: data.get(k) for k in ("speech_only", "caption_only")}
        results.append(rec)
        mark = "✅" if p.returncode == 0 else "❌"
        log(f"{title}: PASS {len(passed)} / FAIL {len(failed)}（{sec}s）", mark)
    return results


def print_qa_table(results):
    print("\n" + "-" * 64)
    print(f"{'QA 项':<36}{'通过':>5}{'失败':>5}  结果")
    print("-" * 64)
    all_ok = True
    for r in results:
        ok = (r["exit"] == 0 and not r["failed"])
        all_ok = all_ok and ok
        print(f"{r['title']:<34}{len(r['passed']):>6}{len(r['failed']):>6}  {'✅ PASS' if ok else '❌ FAIL'}")
        for f in r["failed"]:
            print(f"    ✗ {f}")
    print("-" * 64)
    return all_ok


def build_skill_zip(zip_path):
    """把 skill 当前工作树（git 跟踪的文件，含未提交改动）打成 zip，根目录 ai-restructure-video/。"""
    files = None
    p = subprocess.run(["git", "-C", str(SK), "-c", "core.quotepath=false", "ls-files", "-z"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode == 0 and p.stdout:
        files = [f for f in p.stdout.decode("utf-8").split("\0") if f]
    if not files:
        skip_dirs = {".git", "__pycache__", ".workbuddy", "qa"}
        files = []
        for root, dirs, fs in os.walk(SK):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for f in fs:
                if f.endswith((".pyc", ".DS_Store")) or f.endswith((".mp4", ".wav", ".log", ".zip")):
                    continue
                files.append(str(Path(root, f).relative_to(SK)))
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(files):
            fp = SK / rel
            if fp.is_file():
                z.write(fp, "ai-restructure-video/" + rel.replace(os.sep, "/"))
                n += 1
    return n


def update_06(md_path, info):
    """只改 06 顶部参数表中会随成片变化的 4 项（文件大小/帧数/响度/时长），并追加一行构建记录。"""
    txt = md_path.read_text(encoding="utf-8")
    orig = txt
    changed = []
    size = info["size"]
    frames = info.get("frames")
    dur = info.get("duration")
    lufs = info.get("lufs"); tp = info.get("tp")

    new, k = re.subn(r"\| 文件大小 \| 约 \d+ MB（[\d,]+ 字节） \|",
                     f"| 文件大小 | 约 {round(size / 1024 / 1024)} MB（{size:,} 字节） |", txt)
    if k: txt = new; changed.append("文件大小")
    if frames:
        new, k = re.subn(r"\| 帧数 \| \d+ 帧＝封面第 1 帧＋正片 \d+ 帧 \|",
                         f"| 帧数 | {frames} 帧＝封面第 1 帧＋正片 {frames - 1} 帧 |", txt)
        if k: txt = new; changed.append("帧数")
    if lufs is not None and tp is not None:
        new, k = re.subn(r"\| 响度 \| 约 [−-]?[\d.]+ LUFS，True Peak [−-]?[\d.]+ dBFS \|",
                         f"| 响度 | 约 {str(lufs).replace('-', '−')} LUFS，True Peak {str(tp).replace('-', '−')} dBFS |", txt)
        if k: txt = new; changed.append("响度")
    if dur:
        new, k = re.subn(r"(\| 时长 \| )\d+:\d+\.\d+（[\d.]+ 秒；", lambda m: f"{m.group(1)}{fmt_ts(dur)}（{dur:.2f} 秒；", txt)
        if k: txt = new; changed.append("时长")

    qa_txt = "＋".join(f"{x} 项" for x in info.get("qa_counts", []))
    mark = "## 自动构建记录（run_all.py）"
    if mark not in txt:
        txt += f"\n\n---\n\n{mark}\n\n"
    line = (f"- {info['time']}｜`{info['video_name']}`｜MD5 `{info['md5']}`｜{size:,} 字节｜"
            f"{frames} 帧 / {dur}s｜{lufs} LUFS / TP {tp}｜skill {info['skill_ver']} @ {info['skill_commit']}｜"
            f"三 QA 全 PASS（{qa_txt}）\n")
    txt = txt.rstrip("\n") + "\n" + line
    if txt != orig:
        md_path.write_text(txt, encoding="utf-8")
    return changed


def deliver_all(deliver, video, cover, workdir, info, qa_dir):
    deliver = Path(deliver).resolve()
    if not deliver.is_dir():
        raise StageFail(f"交付目录不存在: {deliver}")
    out = {"deliver": str(deliver)}
    # 01 成片：覆盖交付目录已有的 01_成片_*.mp4
    existing = sorted(deliver.glob("01_成片*.mp4"))
    if existing:
        dst = existing[0]
    else:
        dst = deliver / "01_成片.mp4"
    if dst.resolve() != Path(video).resolve():
        shutil.copy2(video, dst)
        log(f"01 成片已更新 → {dst.name}（{dst.stat().st_size:,} 字节）", "✅")
    else:
        log(f"01 成片即当前成片（源=目标）：{dst.name}")
    out["video_01"] = str(dst)

    # 06 交付说明
    m06 = sorted(deliver.glob("06_*.md"))
    if m06:
        info = dict(info)
        info["video_name"] = dst.name
        changed = update_06(m06[0], info)
        log(f"06 交付说明已更新（{', '.join(changed) if changed else '参数无变化'}；追加构建记录）", "✅")
        out["doc_06"] = str(m06[0])

    # 07：重打 skill zip + 同步手机联系表 + 验收汇总
    d07 = sorted(deliver.glob("07_*"))
    if d07:
        d07 = d07[0]
        zp = d07 / "ai-restructure-video_skill.zip"
        n = build_skill_zip(zp)
        log(f"07 skill zip 已重打（{n} 个文件，{zp.stat().st_size:,} 字节）", "✅")
        out["zip"] = str(zp)
        sheet = qa_dir / "qa_visual_mobile.jpg"
        if sheet.exists():
            old = sorted(d07.glob("QA_手机宽度联系表*.jpg"))
            sdst = old[0] if old else (d07 / "QA_手机宽度联系表_390px.jpg")
            shutil.copy2(sheet, sdst)
            log(f"07 手机联系表已更新 → {sdst.name}", "✅")
            out["mobile_sheet"] = str(sdst)
    else:
        log("交付目录没有 07_* 子目录，跳过 zip/联系表归档", "⚠️")
    return out


def main():
    ap = argparse.ArgumentParser(description="一条命令跑完成片收尾（同步→渲染→合成→三 QA→推送→交付）",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--workdir", default=".", help="当期工程目录（默认当前目录）")
    ap.add_argument("--video", default="", help="已有成片（不重新合成时用）")
    ap.add_argument("--out", default="", help="重新合成时的成片输出（默认 final_auto.mp4）")
    ap.add_argument("--render", default="", help="重渲场景：all 或 s0,s1（隐含重新合成）")
    ap.add_argument("--build", action="store_true", help="全量重新合成（等价 --compose all）")
    ap.add_argument("--compose", default="", help="重新合成：all 或 none（配合 --render 默认只合成受影响场景）")
    ap.add_argument("--audio", default="", help="音轨 wav（默认找 final_audio.wav / final_audio_raw.wav）")
    ap.add_argument("--cover", default="", help="封面 PNG（默认在工程/交付目录找 02_封面*.png）")
    ap.add_argument("--deliver", default="", help="交付目录（归档 01/06/07）")
    ap.add_argument("--push", default="", help="把 skill 改动推送到 GitHub（值为提交说明）")
    ap.add_argument("--jobs", type=int, default=4, help="渲染并发（默认 4）")
    ap.add_argument("--skip-pull", action="store_true", help="跳过开工前 sync_pull")
    ap.add_argument("--skip-qa", action="store_true", help="跳过三 QA（不推荐）")
    ap.add_argument("--verbose-qa", action="store_true", help="QA 逐条打印全部输出")
    a = ap.parse_args()

    workdir = Path(a.workdir).expanduser().resolve()
    if not (workdir / "scene_frames.json").exists():
        sys.exit(f"❌ {workdir} 不是工程目录（缺少 scene_frames.json）")
    deliver = Path(a.deliver).expanduser().resolve() if a.deliver else None

    t_start = time.time()
    print(f"▶ run_all.py ｜ 工程 {workdir}")
    ver, commit = skill_info()
    print(f"   skill {ver} @ {commit} ｜ {SK}")

    TOTAL = 6
    summary = {"time": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "workdir": str(workdir)}

    try:
        # ---- 1 拉最新 skill ----
        stage_head(1, TOTAL, "同步 skill（开工前拉最新）")
        if a.skip_pull:
            log("已按 --skip-pull 跳过")
            summary["pull"] = "skipped"
        else:
            ok, _ = do_pull()
            summary["pull"] = "ok" if ok else "warn"
        ver, commit = skill_info()
        log(f"当前 skill：{ver} @ {commit}")

        # ---- 2 场景脚本 ----
        stage_head(2, TOTAL, "场景脚本与渲染")
        built = rebuild_scenes_js(workdir)
        log(built or "ui/scenes.js 已是最新", "✅" if built else "·")
        render_ids = []
        if a.render:
            if a.render.strip() == "all":
                render_ids = [s["id"] for s in json.loads((workdir / "scene_frames.json").read_text(encoding="utf-8"))]
            else:
                render_ids = [x.strip() for x in a.render.split(",") if x.strip()]
            known = {s["id"] for s in json.loads((workdir / "scene_frames.json").read_text(encoding="utf-8"))}
            miss = [x for x in render_ids if x not in known]
            if miss:
                raise StageFail(f"scene_frames.json 中不存在: {miss}")
            log(f"重渲 {len(render_ids)} 个场景: {', '.join(render_ids)}（并发 {a.jobs}）", "▶")
            render_scenes(workdir, render_ids, a.jobs)

        # ---- 3 合成与封装 ----
        stage_head(3, TOTAL, "合成 / 拼接 / 混音 / 封面首帧")
        cover = find_cover(workdir, deliver, a.cover)
        video = None
        if a.render or a.compose or a.build:
            if not cover:
                raise StageFail("重新合成需要封面：用 --cover 指定，或让 02_封面*.png 在工程/交付目录下")
            audio = find_audio(workdir, a.audio)
            log(f"音轨: {audio.name} ｜ 封面: {cover.name}")
            mode = a.compose.strip().lower() if a.compose else ""
            if mode == "none":
                raise StageFail("--compose none 与重新合成冲突；已有成片请直接 --video")
            if a.build and not mode:
                mode = "all"
            if not mode:
                mode = "all" if not render_ids else "partial"
            video = compose_and_build(workdir, mode, render_ids, audio, cover, a.out or "", a.jobs)
        else:
            if not a.video:
                raise StageFail("需要 --video（已有成片）或 --compose all / --render sX（重新合成）")
            video = resolve_any(a.video, workdir)
            if not video.exists():
                raise StageFail(f"成片不存在: {video}")
            log(f"使用已有成片: {video}")
        if cover:
            log(f"封面: {cover}")
        else:
            log("未找到 02_封面*.png：qa_check 将跳过首帧比对（建议用 --cover 指定）", "⚠️")

        # ---- 4 三 QA ----
        stage_head(4, TOTAL, "三 QA 验收（qa_check + qa_visual + check_data_consistency）")
        qa_dir = workdir / "qa"
        qa_results = []
        all_ok = True
        if a.skip_qa:
            log("已按 --skip-qa 跳过（不推荐：不通过 QA 不应交付）", "⚠️")
        else:
            qa_results = do_qa(workdir, video, cover, qa_dir, print_all=a.verbose_qa)
            all_ok = print_qa_table(qa_results)

        size = video.stat().st_size
        md5 = md5_file(video)
        q0 = next((r for r in qa_results if r["json"].endswith("qa_report.json")), {})
        info = {
            "time": summary["time"], "video": str(video), "video_name": video.name,
            "size": size, "md5": md5,
            "frames": q0.get("frames"), "duration": q0.get("duration"),
            "lufs": q0.get("lufs"), "tp": q0.get("tp"),
            "skill_ver": ver, "skill_commit": commit,
            "qa_counts": [len(r["passed"]) for r in qa_results],
            "qa_ok": all_ok,
        }
        summary.update(info)
        summary["qa"] = [{k: v for k, v in r.items() if k not in ("dom", "scene")} for r in qa_results]

        if not all_ok:
            (qa_dir / "qa_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
            raise StageFail("三 QA 未全部 PASS：已停止，未归档、未推送")

        # ---- 5 推送 skill ----
        stage_head(5, TOTAL, "推送 skill 到 GitHub")
        if a.push:
            log(f"提交说明: {a.push}")
            p, sec = run_cmd(["bash", str(SCRIPTS / "sync_github.sh"), a.push], cwd=SK)
            print((p.stdout or "").strip())
            if p.returncode != 0:
                raise StageFail("sync_github.sh 失败（见上：网络 / rebase 冲突需处理）")
            ver, commit = skill_info()
            info["skill_commit"] = commit; summary["skill_commit"] = commit
            log(f"已推送，当前 skill {ver} @ {commit}（{sec}s）", "✅")
        else:
            dirty = subprocess.run(["git", "-C", str(SK), "status", "--porcelain"],
                                   stdout=subprocess.PIPE, text=True).stdout.strip()
            if dirty:
                log("skill 有未提交改动，但未传 --push：本次只出成片，不推送 GitHub", "⚠️")
            else:
                log("skill 无改动，跳过推送")

        # ---- 6 归档交付 ----
        stage_head(6, TOTAL, "归档交付（01 / 06 / 07）")
        if deliver:
            out = deliver_all(deliver, video, cover, workdir, info, qa_dir)
            summary.update(out)
        else:
            log("未给 --deliver：只出成片与 QA 报告，不改交付目录")

        sj = qa_dir / "qa_summary.json"
        sj.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
        # 验收汇总先落盘再复制到交付 07（V2.6.1 修：原先在写盘前复制，首次运行永远缺这个文件）
        if deliver:
            d07s = sorted(deliver.glob("07_*"))
            if d07s:
                shutil.copy2(sj, d07s[0] / "QA_验收汇总.json")
                print(f"   验收汇总已复制: {d07s[0] / 'QA_验收汇总.json'}")

        print(f"\n{'=' * 64}")
        print(f"✅ 全部完成（{round(time.time() - t_start, 1)}s）")
        print(f"   成片: {video}")
        print(f"   大小: {size:,} 字节 ｜ MD5: {md5}")
        if info.get("frames"):
            print(f"   帧数: {info['frames']} ｜ 时长: {info['duration']}s ｜ 响度: {info['lufs']} LUFS ｜ TP: {info['tp']} dBFS")
        print(f"   skill: {ver} @ {commit}")
        print(f"   验收汇总: {qa_dir / 'qa_summary.json'}")
        print("=" * 64)
        return 0
    except StageFail as e:
        print(f"\n❌ 失败：{e}", flush=True)
        try:
            (workdir / "qa" / "qa_summary.json").write_text(
                json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception:
            pass
        return 1


if __name__ == "__main__":
    sys.exit(main())
