#!/usr/bin/env python3
"""True-Stereo Broadcast Film Sound Mixer for Townvid Episodes (Walter Murch 4-Layer Hierarchy).

    python stereo_mix.py [total_seconds]     (run inside <clip_dir>, drop-in replacement for audio_tools/mix.py)

Key upgrades over legacy 1-channel mono audio_tools/mix.py:
  1. True 2-Channel Stereo Mixing: preserves stereo width of CC0 Christmas/Romantic music (`audio/music.wav`),
     stereo ambience beds (`amb_winter.wav`, `amb_hearth.wav`, `amb_park.wav`, ...), and stereo bell/shimmer SFX,
     while anchoring dialogue (`audio/vo.wav`) dead-center for crystal-clear intelligibility.
  2. Clearly Hearable Background Music (`MUSIC_DB` default = 11.5 dB below active voice RMS, ~9-11 dB louder than
     legacy episodes!): uses smooth lookahead/release sidechain envelope ducking (-4.0 dB during speech, rising
     gracefully in sentence breaths and emotional transitions) + a subtle -2.2 dB dynamic speech-clarity pocket at
     2.5 kHz on the music stem so melodies & chords shine clearly without ever masking a single word.
  3. Full Spatial Ambience (`amb.json`) + Tactile Foley & Story SFX (`sfx.json`) with subtle stereo placement.
"""
from __future__ import annotations

import glob
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000


def load_audio(path: str, stereo: bool = True) -> np.ndarray:
    ch = 2 if stereo else 1
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    return a.reshape(-1, 2) if stereo else a


def save_stereo_wav(path: str, x: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    pcm = (np.clip(x, -0.99, 0.99) * 32767).astype(np.int16).tobytes()
    with wave.open(path, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def rms_db(x: np.ndarray) -> float:
    return float(20.0 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-9))


def smooth_1d(x: np.ndarray, win: int) -> np.ndarray:
    if win <= 1:
        return x
    k = np.ones(win, dtype=np.float32) / win
    return np.convolve(x, k, mode="same")


def pad_or_trim(x: np.ndarray, n: int) -> np.ndarray:
    if x.ndim == 1:
        if len(x) >= n:
            return x[:n]
        return np.pad(x, (0, n - len(x)))
    if len(x) >= n:
        return x[:n]
    return np.pad(x, ((0, n - len(x)), (0, 0)))


# Fallback procedural synth SFX for classic engine cues not in assets/sfx/*.wav
_RS = np.random.RandomState(7)
_T = lambda d: np.arange(int(d * SR), dtype=np.float32) / SR


def _env(d: float, a: float = 0.005, r: float | None = None) -> np.ndarray:
    t = _T(d)
    r = r or d
    return np.minimum(1.0, t / a) * np.exp(-t / (r / 4.0))


def _tone(f: float, d: float, a: float = 0.004, harm=(1.0, 0.3, 0.1)) -> np.ndarray:
    t = _T(d)
    return sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm)) * _env(d, a)


SYNTH_SFX = {
    "whoosh": lambda: smooth_1d(_RS.randn(int(0.34 * SR)).astype(np.float32), 60)
    * np.sin(np.pi * _T(0.34) / 0.34) ** 2
    * 5.0,
    "pop": lambda: np.sin(2 * np.pi * (520 * _T(0.09) + 2600 * _T(0.09) ** 2)) * _env(0.09, 0.002),
    "sparkle": lambda: sum(
        np.pad(_tone(f, 0.5, 0.002, (1.0, 0.2)), (int(i * 0.045 * SR), int((4 - i) * 0.045 * SR)))
        for i, f in enumerate([1568, 1976, 2349, 3136, 3951])
    )
    * 0.5,
    "ding": lambda: _tone(1760, 0.7, 0.002, (1.0, 0.4, 0.15)) * 0.7,
    "boing": lambda: np.sin(
        2 * np.pi * np.cumsum(180 + 240 * np.abs(np.sin(2 * np.pi * 7 * _T(0.38)))) / SR
    )
    * _env(0.38, 0.004),
    "thud": lambda: np.sin(2 * np.pi * np.cumsum(120 * np.exp(-_T(0.25) * 14) + 45) / SR) * _env(0.25, 0.002) * 1.4,
    "sad": lambda: np.concatenate([_tone(392, 0.28, 0.01, (1.0, 0.5)), _tone(311, 0.5, 0.01, (1.0, 0.5))]) * 0.6,
    "rise": lambda: np.sin(2 * np.pi * np.cumsum(300 + 900 * (_T(0.5) / 0.5) ** 2) / SR)
    * np.sin(np.pi * _T(0.5) / 0.5)
    * 0.6,
    "fall": lambda: np.sin(2 * np.pi * np.cumsum(1100 - 800 * (_T(0.5) / 0.5)) / SR)
    * np.sin(np.pi * _T(0.5) / 0.5)
    * 0.6,
    "tick": lambda: _tone(2400, 0.04, 0.001, (1.0,)) * 0.5,
}


def main() -> None:
    studio_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    sfx_dir = os.path.join(studio_root, "town-story-engine", "assets", "sfx")

    vo_mono = load_audio("audio/vo.wav", stereo=False)
    n = int(float(sys.argv[1]) * SR) if len(sys.argv) > 1 else len(vo_mono) + int(0.35 * SR)
    vo_mono = pad_or_trim(vo_mono, n)
    active_vo = vo_mono[np.abs(vo_mono) > 0.01]
    vr = rms_db(active_vo) if len(active_vo) else -18.0
    vo_st = np.stack([vo_mono, vo_mono], axis=1)

    # 1. Load stereo music bed with gentle 2.5 kHz vocal-presence pocket (-2.2 dB) + warm low shelf (+1.2 dB @ 110 Hz)
    mfile = next((f for f in sorted(glob.glob("audio/music.*"))), None)
    if mfile:
        raw_mus = subprocess.run(
            [
                "ffmpeg", "-v", "error", "-i", mfile,
                "-af", "equalizer=f=110:t=q:w=0.8:g=1.2,equalizer=f=2500:t=q:w=1.1:g=-2.2",
                "-f", "f32le", "-ac", "2", "-ar", str(SR), "-",
            ],
            capture_output=True,
            check=True,
        ).stdout
        mus = np.frombuffer(raw_mus, dtype=np.float32).reshape(-1, 2).copy()
        if len(mus) < n:
            reps = 1 + n // max(1, len(mus))
            mus = np.concatenate([mus] * reps, axis=0)
        mus = pad_or_trim(mus, n)
    else:
        mus = np.zeros((n, 2), dtype=np.float32)

    # 2. Load & place SFX events in stereo
    alias = {"thud": "hit_soft", "pop": "ui_pop", "tick": "ui_toggle", "whoosh": "whoosh"}
    cache: dict[str, list[np.ndarray]] = {}

    def get_sfx(name: str, t_ev: float) -> np.ndarray | None:
        nm = alias.get(name, name)
        if nm not in cache:
            fs = sorted(glob.glob(os.path.join(sfx_dir, nm + "_[0-9]*.wav"))) or sorted(
                glob.glob(os.path.join(sfx_dir, nm + ".wav"))
            )
            cache[nm] = [load_audio(f, stereo=True) for f in fs]
        arrs = cache[nm]
        if not arrs:
            return None
        return arrs[int(t_ev * 1000 + 7) % len(arrs)]

    K = 10.0 ** ((vr + 4.5) / 20.0) / 0.9
    sfx_st = np.zeros((n, 2), dtype=np.float32)
    sfx_events = json.load(open("sfx.json", encoding="utf-8")) if os.path.exists("sfx.json") else []
    for idx_ev, ev in enumerate(sfx_events):
        t_ev, name, gain = float(ev[0]), str(ev[1]), float(ev[2])
        x = get_sfx(name, t_ev)
        if x is None and name in SYNTH_SFX:
            m_arr = SYNTH_SFX[name]()
            m_arr = m_arr / (np.abs(m_arr).max() + 1e-9) * 0.9
            x = np.stack([m_arr, m_arr], axis=1)
        if x is None:
            continue
        x = x.copy()
        if len(ev) > 3 and ev[3]:
            L = int(float(ev[3]) * SR)
            if L < len(x):
                x = x[:L].copy()
                f = min(L // 2, int(0.25 * SR))
                x[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)[:, None]
        # Subtle natural stereo spread on footsteps & ambient foley without skewing center hits
        pan_shift = 0.08 * math.sin(idx_ev * 1.7) if name.startswith("step_") else 0.0
        gl = 1.0 - max(0.0, pan_shift)
        gr = 1.0 + min(0.0, pan_shift)
        i0 = int(max(0.0, t_ev) * SR)
        m = min(len(x), n - i0)
        if m > 0:
            sfx_st[i0:i0 + m, 0] += x[:m, 0] * (gain * K * gl)
            sfx_st[i0:i0 + m, 1] += x[:m, 1] * (gain * K * gr)

    # 3. Load & crossfade spatial stereo ambience beds (amb.json)
    amb_st = np.zeros((n, 2), dtype=np.float32)
    amb_events = json.load(open("amb.json", encoding="utf-8")) if os.path.exists("amb.json") else []
    for t0, t1, name, db_under in amb_events:
        x = get_sfx(str(name), 0.0)
        if x is None or len(x) == 0:
            continue
        i0, i1 = int(float(t0) * SR), min(n, int(float(t1) * SR))
        if i1 <= i0:
            continue
        off = int((float(t0) * 5.7 % (len(x) / SR)) * SR)
        reps = 2 + (i1 - i0 + off) // max(1, len(x))
        seg = np.concatenate([x] * reps, axis=0)[off:off + (i1 - i0)].copy()
        # Level ambience comfortably audible under voice (cap overly quiet 34 dB down to ~23-26 dB)
        eff_db = min(float(db_under), 25.0)
        seg *= 10.0 ** ((vr - eff_db - rms_db(x)) / 20.0)
        f = min(int(0.22 * SR), len(seg) // 2)
        if f > 2:
            seg[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)[:, None]
            seg[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)[:, None]
        amb_st[i0:i1] += seg

    # 4. Hearable Stereo Music Leveling + Smooth Musical Sidechain Ducking
    # Default MUSIC_DB = 11.5 dB under active voice RMS (was 20-22 dB!).
    # During speech, smooth 260ms envelope dips music by ~3.8 dB (0.64x), and swells back to 1.0x in every pause/breath!
    music_db = float(os.environ.get("MUSIC_DB", "11.5"))
    if mfile and np.abs(mus).max() > 1e-6:
        env_vo = smooth_1d(np.abs(vo_mono), int(0.24 * SR))
        norm_env = np.clip(env_vo / (np.percentile(env_vo[env_vo > 1e-4], 75) + 1e-9), 0.0, 1.0)
        norm_env = smooth_1d(norm_env, int(0.18 * SR))
        duck = (1.0 - 0.36 * norm_env)[:, None]  # -3.87 dB smooth duck under active speech
        mus *= 10.0 ** ((vr - music_db - rms_db(mus)) / 20.0)
        mus *= duck

    mix = vo_st + mus + sfx_st + amb_st
    fade = int(0.06 * SR)
    if fade < len(mix):
        mix[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)[:, None]

    # Soft headroom scaling before 2-pass EBU R128 loudnorm in master.py
    pk = float(np.abs(mix).max())
    if pk > 0.92:
        mix *= 0.92 / pk
    else:
        mix *= 0.85

    save_stereo_wav("audio/mix.wav", mix)
    print(
        json.dumps(
            {
                "seconds": round(n / SR, 2),
                "channels": 2,
                "voice_rms_db": round(vr, 1),
                "bed_rms_db": round(rms_db(mus), 1),
                "music_db_setting": music_db,
                "sfx_events": len(sfx_events),
                "sfx_rms_db": round(rms_db(sfx_st[np.abs(sfx_st) > 1e-4]) if np.abs(sfx_st).max() > 0 else -99.0, 1),
                "amb_segments": len(amb_events),
                "amb_rms_db": round(rms_db(amb_st) if np.abs(amb_st).max() > 1e-6 else -99.0, 1),
                "music": mfile or "none",
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
