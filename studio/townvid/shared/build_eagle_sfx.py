#!/usr/bin/env python3
"""Generate crisp non-copyrighted procedural Sky-Eagle SFX WAVs (24 kHz mono) for Episode 27."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import soundfile as sf

STUDIO = Path(__file__).resolve().parents[2]
SFX_DIR = STUDIO / "town-story-engine" / "assets" / "sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)
SR = 24000


def _norm(x: np.ndarray, peak: float = 0.88) -> np.ndarray:
    m = float(np.max(np.abs(x))) or 1.0
    return (x / m * peak).astype(np.float32)


def _save(name: str, x: np.ndarray):
    out = SFX_DIR / f"{name}.wav"
    sf.write(str(out), _norm(x), SR, subtype="PCM_16")
    print(f"SFX {out.name}: {len(x)/SR:.2f}s", flush=True)


def make_eagle_cry():
    """High soaring golden eagle shriek (FM harmonic glide + airy wind grit)."""
    rng = np.random.default_rng(2701)
    dur = 1.45
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f0 = 2650.0 * np.exp(-0.42 * t) + 1450.0 * np.exp(-((t - 0.12) / 0.10) ** 2) * 0.25
    vib = 1.0 + 0.032 * np.sin(2 * math.pi * 17.0 * t)
    ph = 2 * math.pi * np.cumsum(f0 * vib) / SR
    sig = 0.65 * np.sin(ph) + 0.28 * np.sin(2.0 * ph + 0.4) + 0.12 * np.sin(3.0 * ph)
    # Breathy screech band noise
    n = rng.standard_normal(len(t))
    n = np.convolve(n, np.ones(5) / 5.0, mode="same") - np.convolve(n, np.ones(25) / 25.0, mode="same")
    sig += 0.22 * n
    env = np.clip(t / 0.06, 0, 1) * np.exp(-1.55 * np.maximum(0.0, t - 0.10))
    _save("eagle_cry", sig * env)


def make_sky_wind_gust():
    """Sweeping high-altitude wind whoosh across wing feathers."""
    rng = np.random.default_rng(2702)
    dur = 1.25
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    n = rng.standard_normal(len(t))
    low = np.convolve(n, np.ones(45) / 45.0, mode="same")
    mid = np.convolve(n, np.ones(11) / 11.0, mode="same") - low
    env = np.sin(math.pi * t / dur) ** 1.6
    swell = 0.65 + 0.35 * np.sin(2 * math.pi * 2.1 * t)
    _save("sky_wind_gust", (0.72 * low + 0.42 * mid) * env * swell)


def make_chain_snap_clang():
    """Heavy metallic shackle smash + ringing iron harmonic tail."""
    rng = np.random.default_rng(2703)
    dur = 1.15
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    hit = rng.standard_normal(len(t)) * np.exp(-28.0 * t)
    ring = (
        0.55 * np.sin(2 * math.pi * 640 * t) * np.exp(-4.8 * t)
        + 0.42 * np.sin(2 * math.pi * 1190 * t) * np.exp(-6.2 * t)
        + 0.28 * np.sin(2 * math.pi * 1840 * t) * np.exp(-8.5 * t)
        + 0.18 * np.sin(2 * math.pi * 2930 * t) * np.exp(-11.0 * t)
    )
    sub = 0.58 * np.sin(2 * math.pi * (145 * np.exp(-8 * t) + 52) * t) * np.exp(-9.0 * t)
    _save("chain_snap_clang", hit * 0.7 + ring + sub)


def make_harness_bell_toll():
    """Resonant brass town harness bell chime."""
    dur = 1.60
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    bell = (
        0.70 * np.sin(2 * math.pi * 520 * t) * np.exp(-2.1 * t)
        + 0.42 * np.sin(2 * math.pi * 1046 * t) * np.exp(-3.1 * t)
        + 0.28 * np.sin(2 * math.pi * 1568 * t) * np.exp(-4.5 * t)
        + 0.14 * np.sin(2 * math.pi * 2637 * t) * np.exp(-6.8 * t)
    )
    env = np.clip(t / 0.008, 0, 1)
    _save("harness_bell_toll", bell * env)


def make_winch_ratchet():
    """Rapid brass sky-winch crank clicks escalating in pitch."""
    rng = np.random.default_rng(2705)
    dur = 0.95
    x = np.zeros(int(SR * dur), dtype=np.float32)
    for k in range(8):
        pos = int((0.04 + k * 0.105) * SR)
        ln = int(0.055 * SR)
        tk = np.linspace(0, ln / SR, ln, endpoint=False)
        f = 720.0 + k * 95.0
        clk = (0.65 * np.sin(2 * math.pi * f * tk) + 0.35 * rng.standard_normal(ln)) * np.exp(-75.0 * tk)
        x[pos:pos + ln] += clk[: max(0, len(x) - pos)]
    _save("winch_ratchet", x)


def make_supersonic_dive_whoosh():
    """Dramatic falling jet-stream dive whoosh with Doppler pitch sweep."""
    rng = np.random.default_rng(2706)
    dur = 1.55
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    n = rng.standard_normal(len(t))
    jet = np.convolve(n, np.ones(14) / 14.0, mode="same") - np.convolve(n, np.ones(55) / 55.0, mode="same")
    f_sweep = 420.0 * np.exp(-0.95 * t) + 115.0
    ph = 2 * math.pi * np.cumsum(f_sweep) / SR
    tone = 0.42 * np.sin(ph) + 0.18 * np.sin(2 * ph)
    env = np.clip(t / 0.18, 0, 1) * np.exp(-1.1 * np.maximum(0.0, t - 0.35))
    _save("supersonic_dive_whoosh", (0.78 * jet + tone) * env)


def main():
    make_eagle_cry()
    make_sky_wind_gust()
    make_chain_snap_clang()
    make_harness_bell_toll()
    make_winch_ratchet()
    make_supersonic_dive_whoosh()


if __name__ == "__main__":
    main()
