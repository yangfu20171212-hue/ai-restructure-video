#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原创音效 + 环境铺底合成库（《AI重构医美》声音系统）。

被 make_audio.py 调用；也可单独 import：
  from audio_kit import SfxBank, build_bed
  bank = SfxBank(duration, sr=48000, seed=7)
  bank.play("msg", 4.55); bank.save("sfx.wav")
  bed = build_bed(duration)          # 默认 Dm9→Bbmaj7→Fmaj9→C → D 解决
全部为原创合成（正弦/三角/带通噪声/和弦），无外部素材，无版权问题。
"""
import wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


class SfxBank:
    def __init__(self, dur, sr=SR, seed=7):
        self.sr = sr
        self.dur = float(dur)
        self.rng = np.random.default_rng(seed)
        self.buf = np.zeros((int(dur * sr), 2))

    # ---------- 基础音源 ----------
    def tone(self, freq, dur, decay=0.12, attack=0.004, kind="sine"):
        sr = self.sr
        n = int(sr * dur); t = np.arange(n) / sr
        ph = 2 * np.pi * freq * t
        if kind == "sine":
            y = np.sin(ph)
        elif kind == "tri":
            y = 2 / np.pi * np.arcsin(np.sin(ph))
        else:
            y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
        return y * np.minimum(t / attack, 1) * np.exp(-t / decay)

    def noise(self, dur, lp=None, hp=None, bp=None):
        sr = self.sr
        n = int(sr * dur); y = self.rng.standard_normal(n)
        if bp:
            y = sosfilt(butter(2, bp, "bp", fs=sr, output="sos"), y)
        if hp:
            y = sosfilt(butter(2, hp, "hp", fs=sr, output="sos"), y)
        if lp:
            y = sosfilt(butter(2, lp, "lp", fs=sr, output="sos"), y)
        return y

    @staticmethod
    def addmix(a, b, gb=1.0):
        n = max(len(a), len(b)); y = np.zeros(n)
        y[:len(a)] += a; y[:len(b)] += b * gb
        return y

    def place(self, sig, t, gain=1.0, pan=0.0):
        sr = self.sr
        i = int(t * sr)
        if i >= self.buf.shape[0] or i < 0:
            return
        n = min(len(sig), self.buf.shape[0] - i)
        l = gain * min(1.0, 1.0 - pan); r = gain * min(1.0, 1.0 + pan)
        self.buf[i:i + n, 0] += sig[:n] * l
        self.buf[i:i + n, 1] += sig[:n] * r

    # ---------- 业务音效（名称与事件 JSON 的 k 对应） ----------
    def msg(self, t, f1=660, f2=990, g=0.16, pan=0.1):
        self.place(self.addmix(self.tone(f1, 0.07, 0.035), self.tone(f2, 0.09, 0.05), 0.6), t, g, pan)

    def click(self, t, g=0.12):
        y = self.addmix(self.tone(1500, 0.03, 0.012) * 0.5, self.noise(0.02, hp=1800) * 0.15)
        self.place(y, t, g, 0.0)

    def tick(self, t, f=1760, g=0.11, pan=0.05):
        self.place(self.tone(f, 0.045, 0.02), t, g, pan)

    def chime(self, t, notes=(659.25, 987.77), g=0.13):
        y = sum(self.tone(f, 0.42, 0.16) for f in notes) / len(notes)
        self.place(y, t, g, 0.0)

    def confirm(self, t, g=0.15, notes=(523.25, 659.25, 783.99, 1046.5)):
        sr = self.sr
        y = np.zeros(int(sr * 0.85))
        for k, f in enumerate(notes):
            s = self.tone(f, 0.45, 0.18); i = int(k * 0.07 * sr)
            seg = y[i:i + len(s)]
            seg += s[:len(seg)] * 0.5
        self.place(y, t, g, 0.0)

    def warn(self, t, g=0.14, f=196):
        y = self.addmix(self.tone(f, 0.45, 0.2, attack=0.02, kind="tri"),
                        self.tone(f * 1.5, 0.45, 0.18, attack=0.02, kind="tri"), 0.5)
        y = sosfilt(butter(2, 700, "lp", fs=self.sr, output="sos"), y)
        self.place(y, t, g, 0.0)

    def thud(self, t, g=0.22, f=58):
        sr = self.sr
        n = int(sr * 0.45); tt = np.arange(n) / sr
        fr = f * (1 + 0.6 * np.exp(-tt * 22)); ph = 2 * np.pi * np.cumsum(fr) / sr
        y = np.sin(ph) * np.exp(-tt * 6.5) + self.noise(0.45, lp=120)[:n] * 0.15 * np.exp(-tt * 20)
        self.place(y, t, g, 0.0)

    def whoosh(self, t, g=0.055, dur=0.4):
        sr = self.sr
        n = int(sr * dur); tt = np.arange(n) / sr
        y = sosfilt(butter(2, [350, 1400], "bp", fs=sr, output="sos"), self.rng.standard_normal(n))
        self.place(y * np.sin(np.pi * tt / dur) ** 2, t, g, 0.0)

    def shimmer(self, t, g=0.05, dur=0.5, base=880):
        sr = self.sr
        n = int(sr * dur); tt = np.arange(n) / sr
        y = np.zeros(n)
        for i, f in enumerate([base, base * 1.5, base * 2.0]):
            y += np.sin(2 * np.pi * f * tt + i) * np.exp(-tt * 7) * 0.35
        self.place(y, t, g, 0.0)

    def play(self, k, t, **kw):
        fn = getattr(self, k, None)
        if fn is None or k in ("tone", "noise", "place", "play", "save", "buf"):
            raise KeyError("未知音效类型: %s" % k)
        fn(t, **kw)

    def save(self, path):
        x = np.clip(self.buf, -1, 1)
        w = wave.open(str(path), "wb")
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(self.sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()


DEFAULT_CHORDS = [
    [38, 45, 53, 60, 64, 69],   # Dm9   D2 A2 F3 C4 E4 A4
    [34, 41, 50, 57, 60, 65],   # Bbmaj7
    [41, 48, 57, 64, 67, 72],   # Fmaj9
    [36, 43, 52, 60, 62, 67],   # C(add9)
]
DEFAULT_RESOLVE = [38, 45, 54, 57, 64, 69, 74]   # D 大调解决


def build_bed(dur, sr=SR, seed=7, chords=None, resolve=None, seg=8.0, xfade=3.0,
              level_db=-34.0, lpf=1100, air=0.012, fade_in=1.5, fade_out=2.2):
    """环境铺底：暖色 Pad 和弦（左右微失谐+慢 LFO）→ 低通 → 气声层 → 归一化到 level_db RMS。"""
    rng = np.random.default_rng(seed + 1)
    chords = chords or DEFAULT_CHORDS
    resolve = resolve or DEFAULT_RESOLVE
    N = int(dur * sr); t = np.arange(N) / sr
    bed = np.zeros((N, 2))

    def midi(m): return 440 * 2 ** ((m - 69) / 12)

    # 和弦起点：0, 8, 16 … 最后 ~3.2s 留给解决和弦
    resolve_at = max(0.0, dur - 3.2) if resolve else dur
    starts = list(np.arange(0.0, max(0.0, resolve_at - seg * 0.5), seg))
    for idx, st in enumerate(starts):
        ch = chords[idx % len(chords)]
        n = int(sr * min(seg + xfade, dur - st)); tt = np.arange(n) / sr
        L = np.zeros(n); R = np.zeros(n)
        for k, m in enumerate(ch):
            f = midi(m)
            for det, arr in [(-0.0018, L), (0.0018, R)]:
                ph = 2 * np.pi * f * (1 + det) * tt + rng.uniform(0, 6.28)
                lfo = 0.6 + 0.4 * np.sin(2 * np.pi * (0.06 + 0.011 * k) * tt + rng.uniform(0, 6.28))
                arr += (np.sin(ph) + 0.18 * np.sin(2 * ph)) * lfo * (0.34 if k > 2 else 0.52)
        a = int(min(2.6, (dur - st) * 0.3) * sr); r = int(min(3.2, (dur - st) * 0.35) * sr)
        env = np.ones(n)
        if a > 0: env[:a] = np.linspace(0, 1, a) ** 1.5
        if r > 0: env[-r:] = np.linspace(1, 0, r) ** 1.3
        i = int(st * sr); m = min(n, N - i)
        if m > 0:
            bed[i:i + m, 0] += (L * env)[:m] * 0.1
            bed[i:i + m, 1] += (R * env)[:m] * 0.1
    # 末尾解决和弦（D 大调收束）
    st = resolve_at if resolve else dur
    if st < dur:
        n = int(sr * (dur - st)); tt = np.arange(n) / sr
        L = np.zeros(n); R = np.zeros(n)
        for k, m in enumerate(resolve):
            f = midi(m)
            for det, arr in [(-0.0018, L), (0.0018, R)]:
                ph = 2 * np.pi * f * (1 + det) * tt + rng.uniform(0, 6.28)
                arr += np.sin(ph) * (0.5 if k < 2 else 0.32) * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * tt))
        env = np.ones(n); a = int(min(1.2, dur - st) * sr); env[:a] = np.linspace(0, 1, a) ** 1.4
        f0 = int(min(1.1, dur - st) * sr); env[-f0:] = np.linspace(1, 0, f0) ** 1.5
        i = int(st * sr); m = min(n, N - i)
        bed[i:i + m, 0] += (L * env)[:m] * 0.1
        bed[i:i + m, 1] += (R * env)[:m] * 0.1
    sos = butter(2, lpf, "lp", fs=sr, output="sos")
    bed[:, 0] = sosfilt(sos, bed[:, 0]); bed[:, 1] = sosfilt(sos, bed[:, 1])
    if air > 0:
        a = sosfilt(butter(2, [2500, 7000], "bp", fs=sr, output="sos"),
                    rng.standard_normal(N) * 0.5) * air * (0.6 + 0.4 * np.sin(2 * np.pi * 0.045 * t))
        bed[:, 0] += a; bed[:, 1] += np.roll(a, 311)
    rms = np.sqrt((bed ** 2).mean())
    bed *= (10 ** (level_db / 20)) / max(rms, 1e-9)
    fi = int(fade_in * sr); fo = int(fade_out * sr)
    if fi > 0: bed[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo > 0: bed[-fo:] *= (np.linspace(1, 0, fo) ** 1.3)[:, None]
    return bed


def save_wav(path, arr, sr=SR):
    x = np.clip(arr, -1, 1)
    w = wave.open(str(path), "wb")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
