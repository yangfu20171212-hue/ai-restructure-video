#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由事件表生成音效 + 环境铺底 + 人声母带 → 三轨混音 → 响度归一（两遍 loudnorm）。

用法:
  python3 make_audio.py --events events.json --voice voice_master.wav --out final_audio.wav \
      [--dur 144.6] [--lufs -15.5] [--sfx-out sfx.wav] [--bed-out bed.wav] [--no-loudnorm]

events.json:
{
  "duration": 144.6,
  "bed": {"level_db": -34, "seg": 8.0},          // 可省略；chords/resolve/seg/xfade/level_db...
  "events": [
     ["msg", 4.55], ["msg", 5.32], ["tick", 8.68, {"f": 880}], {"k": "thud", "t": 11.58, "g": 0.2},
     ...
  ]
}
事件类型：msg / click / tick / chime / confirm / warn / thud / whoosh / shimmer（见 audio_kit.SfxBank）。
全部原创合成；人声保持原声，只做电平混合。
"""
import argparse, json, re, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audio_kit import SfxBank, build_bed, save_wav, SR  # noqa: E402


def load_wav48(path, tmp):
    """读 wav → 48k 立体声 float32 (n,2)。非 48k/单声道先用 ffmpeg 规整。"""
    w = wave.open(str(path), "rb")
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    if sr != SR or ch != 2 or w.getsampwidth() != 2:
        w.close()
        p = Path(tmp) / "voice48.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-ar", str(SR), "-ac", "2",
                        "-c:a", "pcm_s16le", str(p)], check=True)
        w = wave.open(str(p), "rb"); sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    w.close()
    return x.reshape(-1, ch)


def loudnorm(src, dst, lufs, tp=-1.0, lra=11.0):
    """两遍 loudnorm（线性模式）。失败则回退到简单增益，不中断。"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
                        f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        print("WARN loudnorm 第一遍测量失败，跳过归一")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:a", "pcm_s16le", str(dst)], check=True)
        return False
    d = json.loads(m.group(0))
    flt = (f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={d['input_i']}:measured_TP={d['input_tp']}:"
           f"measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", flt, "-ar", str(SR), "-ac", "2",
                    "-c:a", "pcm_s16le", str(dst)], check=True)
    return True


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    mi = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", r.stderr)
    mp = re.findall(r"Peak:\s*(-?[\d.]+)\s*dBFS", r.stderr)
    return (float(mi[-1]) if mi else None), (float(mp[-1]) if mp else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dur", type=float, default=0.0)
    ap.add_argument("--lufs", type=float, default=-15.5)
    ap.add_argument("--no-loudnorm", action="store_true")
    ap.add_argument("--no-bed", action="store_true")
    ap.add_argument("--voice-gain", type=float, default=0.92)
    ap.add_argument("--sfx-out", default="sfx.wav")
    ap.add_argument("--bed-out", default="bed.wav")
    a = ap.parse_args()

    ev = json.loads(Path(a.events).read_text(encoding="utf-8"))
    dur = a.dur or ev.get("duration") or 0.0
    tmp = Path(tempfile.mkdtemp(prefix="audio_"))
    voice = load_wav48(a.voice, tmp)
    if dur <= 0:
        dur = len(voice) / SR
    N = int(round(dur * SR))

    # 1) 人声轨
    v = np.zeros((N, 2), dtype=np.float32)
    m = min(N, len(voice))
    v[:m] = voice[:m] * a.voice_gain

    # 2) 音效轨
    bank = SfxBank(dur, SR, seed=int(ev.get("seed", 7)))
    for e in ev.get("events", []):
        if isinstance(e, dict):
            e = dict(e); k = e.pop("k"); t = e.pop("t"); bank.play(k, float(t), **e)
        else:
            k, t = e[0], float(e[1]); kw = e[2] if len(e) > 2 else {}
            bank.play(k, t, **(kw or {}))
    sfx = bank.buf.astype(np.float32)
    if a.sfx_out:
        bank.save(a.sfx_out)

    # 3) 环境铺底
    bed_opts = dict(ev.get("bed") or {})
    bed = build_bed(dur, SR, seed=int(ev.get("seed", 7)), **bed_opts) if not a.no_bed else np.zeros((N, 2))
    bed = bed.astype(np.float32)[:N]
    if a.bed_out and not a.no_bed:
        save_wav(a.bed_out, bed)

    # 4) 混音 → 限幅
    mix = v + sfx + bed
    peak = float(np.abs(mix).max())
    if peak > 0.985:
        mix *= 0.985 / peak
    raw = Path(tmp) / "mixed.wav"
    save_wav(raw, mix)
    print(f"mix: dur={dur:.3f}s peak={np.abs(mix).max():.3f} rms={np.sqrt((mix**2).mean()):.4f} "
          f"voice={np.sqrt((v**2).mean()):.4f} sfx_peak={np.abs(sfx).max():.3f} bed_rms={np.sqrt((bed**2).mean()):.5f}")

    # 5) 响度归一
    out = Path(a.out)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        pass
    if a.no_loudnorm:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ar", str(SR), "-ac", "2",
                        "-c:a", "pcm_s16le", str(out)], check=True)
    else:
        loudnorm(raw, out, a.lufs)
    lufs, tp = measure(out)
    print(f"OK {out}  I={lufs} LUFS  TP={tp} dBFS")


if __name__ == "__main__":
    main()
