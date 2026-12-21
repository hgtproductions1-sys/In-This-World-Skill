#!/usr/bin/env python3
"""Synthesize 7 bespoke non-copyrighted JJK Anime SFX WAVs (48 kHz mono PCM) into assets/sfx/."""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

STUDIO = Path(__file__).resolve().parents[2]
SFX_DIR = STUDIO / "town-story-engine" / "assets" / "sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000


def _save(name: str, sig: np.ndarray, peak: float = 0.90) -> None:
    sig = np.nan_to_num(sig.astype(np.float64))
    m = np.max(np.abs(sig)) or 1.0
    sig = sig / m * peak
    pcm = (np.clip(sig, -1.0, 1.0) * 32767.0).astype(np.int16)
    out = SFX_DIR / f"{name}.wav"
    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"[build_jjk_sfx] Wrote {out.name:28s} ({len(pcm)/SR:.2f}s)")


def _env(t: np.ndarray, atk: float, dec: float) -> np.ndarray:
    a = np.clip(t / max(atk, 1e-4), 0.0, 1.0)
    d = np.exp(-np.maximum(0.0, t - atk) / max(dec, 1e-4))
    return a * d


def build_all() -> None:
    rng = np.random.default_rng(28028)

    # 1. Black Flash Thunder — vacuum drop + whip-crack spatial snap + thunder tail
    t = np.linspace(0, 1.45, int(SR * 1.45), endpoint=False)
    sub_f = 95.0 * np.exp(-t * 4.5) + 32.0
    sub = np.sin(2 * np.pi * np.cumsum(sub_f) / SR) * _env(t, 0.008, 0.42)
    snap = rng.standard_normal(len(t)) * _env(t, 0.002, 0.032)
    crack_lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 42.0 * t)
    thunder = np.convolve(rng.standard_normal(len(t)), np.ones(48) / 48.0, mode="same") * crack_lfo * _env(t, 0.012, 0.48)
    _save("black_flash_thunder", np.tanh(1.8 * (sub * 1.15 + snap * 1.1 + thunder * 0.9)))

    # 2. Cursed Energy Surge — rising dark harmonic flame whoosh
    t = np.linspace(0, 1.25, int(SR * 1.25), endpoint=False)
    noise = np.convolve(rng.standard_normal(len(t)), np.ones(24) / 24.0, mode="same")
    sweep = np.sin(2 * np.pi * np.cumsum(110.0 + 260.0 * (t / 1.25) ** 1.4) / SR)
    wobble = 0.65 + 0.35 * np.sin(2 * np.pi * 16.0 * t)
    _save("cursed_energy_surge", (noise * 1.0 + sweep * 0.45) * wobble * _env(t, 0.14, 0.55))

    # 3. Domain Expansion Bell — deep Kyoto temple bronze bonsho bell + omen sub
    t = np.linspace(0, 3.20, int(SR * 3.20), endpoint=False)
    bell = (
        1.00 * np.sin(2 * np.pi * 65.4 * t) * np.exp(-t * 0.72)
        + 0.65 * np.sin(2 * np.pi * 131.2 * t + 0.4) * np.exp(-t * 0.95)
        + 0.42 * np.sin(2 * np.pi * 196.8 * t + 1.1) * np.exp(-t * 1.25)
        + 0.28 * np.sin(2 * np.pi * 278.5 * t) * np.exp(-t * 1.80)
        + 0.18 * np.sin(2 * np.pi * 415.0 * t) * np.exp(-t * 2.40)
    )
    beat = 0.85 + 0.15 * np.sin(2 * np.pi * 2.1 * t)
    strike = rng.standard_normal(len(t)) * _env(t, 0.004, 0.06) * 0.45
    _save("domain_expansion_bell", (bell * beat + strike) * np.clip(t / 0.015, 0.0, 1.0))

    # 4. Talisman Seal Rip — crisp paper tear + crystalline ward shatter
    t = np.linspace(0, 0.85, int(SR * 0.85), endpoint=False)
    rip = np.diff(rng.standard_normal(len(t) + 1)) * _env(t, 0.01, 0.09)
    chime = sum(np.sin(2 * np.pi * f * t) * _env(t, 0.02, 0.22) for f in (1480, 2210, 2960, 3520)) * 0.18
    _save("talisman_seal_rip", rip * 0.85 + chime)

    # 5. Shadow Wolf Howl — eerie resonant Shikigami spirit howl + mist
    t = np.linspace(0, 1.65, int(SR * 1.65), endpoint=False)
    pitch = 320.0 + 210.0 * np.sin(np.pi * np.clip(t / 1.3, 0.0, 1.0)) ** 0.7 - 80.0 * (t / 1.65)
    vib = 6.5 * np.sin(2 * np.pi * 5.2 * t)
    ph = 2 * np.pi * np.cumsum(pitch + vib) / SR
    howl = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * _env(t, 0.18, 0.65)
    mist = np.convolve(rng.standard_normal(len(t)), np.ones(40) / 40.0, mode="same") * 0.35 * _env(t, 0.10, 0.60)
    _save("shadow_wolf_howl", howl + mist)

    # 6. Resonance Nail Crack — steel anvil ping + electric crack
    t = np.linspace(0, 0.72, int(SR * 0.72), endpoint=False)
    ping = (
        np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 8.5)
        + 0.65 * np.sin(2 * np.pi * 2440 * t) * np.exp(-t * 11.0)
        + 0.40 * np.sin(2 * np.pi * 3810 * t) * np.exp(-t * 14.0)
    )
    spark = rng.standard_normal(len(t)) * _env(t, 0.002, 0.045) * 0.9
    _save("resonance_nail_crack", np.tanh(1.5 * (ping + spark)))

    # 7. Shrine Cleave Slash — supersonic blade shear + stone split
    t = np.linspace(0, 0.92, int(SR * 0.92), endpoint=False)
    raw = rng.standard_normal(len(t))
    sw = np.sin(2 * np.pi * np.cumsum(1900.0 * np.exp(-t * 3.8) + 180.0) / SR)
    thud = np.sin(2 * np.pi * 58.0 * t) * _env(t, 0.015, 0.25)
    _save("shrine_cleave_slash", (raw * _env(t, 0.008, 0.16) * 0.7 + sw * _env(t, 0.006, 0.22) * 0.6 + thud * 0.9))


if __name__ == "__main__":
    build_all()
