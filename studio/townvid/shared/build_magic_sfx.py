#!/usr/bin/env python3
"""Build & install 22 high-impact Anime/Manhwa Action & Magic SFX + Spatial Ambience beds
into town-story-engine/assets/sfx/ (48 kHz 16-bit WAV).

Combines verified CC0 OpenGameArt RPG/Magic/Sword samples (townvid/assets/cc0_magic_sfx_raw/)
with physical-modeled anime transient & sub-bass synthesis (JoJo time-stop warp, domain shatter,
mana pillar awakening, grimoire page burn, chrono pocketwatch tick, and 3 spatial ambience loops).
"""
from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np

STUDIO = Path(__file__).resolve().parents[2]
RAW = STUDIO / "townvid" / "assets" / "cc0_magic_sfx_raw"
SFX_DIR = STUDIO / "town-story-engine" / "assets" / "sfx"
SR = 48000


def save_wav(path: Path, x: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ch = 1 if x.ndim == 1 else x.shape[1]
    pcm = (np.clip(x, -0.98, 0.98) * 32767).astype(np.int16).tobytes()
    with wave.open(str(path), "w") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def norm_peak(x: np.ndarray, peak: float = 0.88) -> np.ndarray:
    m = float(np.abs(x).max()) + 1e-9
    return (x / m * peak).astype(np.float32)


def lp_box(x: np.ndarray, win: int) -> np.ndarray:
    if win <= 1:
        return x
    k = np.ones(win, dtype=np.float32) / win
    return np.convolve(x, k, mode="same")


def hp(x: np.ndarray, win: int) -> np.ndarray:
    return x - lp_box(x, win)


def bp(x: np.ndarray, lo_win: int, hi_win: int) -> np.ndarray:
    return lp_box(hp(x, lo_win), hi_win)


def load_cc0(rel: str, max_dur: float = 2.6) -> np.ndarray:
    candidates = list(RAW.rglob(rel))
    if not candidates:
        raise FileNotFoundError(f"Missing CC0 sample matching {rel} under {RAW}")
    src = sorted(candidates)[0]
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(src), "-t", f"{max_dur:.2f}", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    nz = np.where(np.abs(a).max(axis=1) > 2e-3)[0]
    if len(nz):
        a = a[nz[0]: nz[-1] + min(int(0.08 * SR), len(a) - nz[-1])]
    fade = min(int(0.05 * SR), len(a) // 4)
    if fade > 4:
        a[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]
    return norm_peak(a, 0.88)


def build_cc0_cues() -> list[str]:
    built = []
    # Multi-variant sword clashes & slashes so consecutive parries never machine-gun
    for i, fn in enumerate(("sword_clash.1.ogg", "sword_clash.3.ogg", "sword_clash.6.ogg", "sword_clash.9.ogg")):
        a = load_cc0(fn, 1.4)
        # Add subtle sub-transient punch so parries feel anime-heavy
        n = len(a)
        t = np.arange(n, dtype=np.float32) / SR
        punch = (np.sin(2 * np.pi * np.cumsum(150.0 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.055) * 0.28)[:, None]
        out = norm_peak(a + punch, 0.90)
        save_wav(SFX_DIR / f"sword_clash_{i}.wav", out)
        if i == 0:
            save_wav(SFX_DIR / "sword_clash.wav", out)
        built.append(f"sword_clash_{i}.wav")

    for i, fn in enumerate(("sword.1.ogg", "sword.4.ogg", "sword.7.ogg", "sword.10.ogg")):
        a = load_cc0(fn, 1.2)
        n = len(a)
        t = np.arange(n, dtype=np.float32) / SR
        rng = np.random.RandomState(500 + i)
        air = bp(rng.randn(n).astype(np.float32), 24, 5) * np.exp(-((t - 0.055) / 0.048) ** 2) * 0.32
        out = norm_peak(a + air[:, None], 0.88)
        save_wav(SFX_DIR / f"sword_slash_{i}.wav", out)
        if i == 0:
            save_wav(SFX_DIR / "sword_slash.wav", out)
        built.append(f"sword_slash_{i}.wav")

    # Magic spell casts, fire bursts, shield block, monster roar, rune chime, stone petrify
    cues = [
        ("magic_cast.wav", "magical_1.ogg", 2.2),
        ("magic_beam.wav", "magical_4.ogg", 2.4),
        ("portal_hum.wav", "magical_6.ogg", 2.6),
        ("fireball_burst.wav", "spell_fire_03.ogg", 2.0),
        ("monster_roar.wav", "creature_roar_01.ogg", 2.4),
        ("rune_chime.wav", "item_gem_01.ogg", 1.5),
        ("stone_petrify.wav", "stones_02.ogg", 1.8),
        ("shield_ring.wav", "metal-ringing.wav", 1.6),
    ]
    for dst, src_pat, md in cues:
        try:
            a = load_cc0(src_pat, md)
        except FileNotFoundError:
            a = load_cc0("spell_01.ogg", md)
        save_wav(SFX_DIR / dst, a)
        built.append(dst)

    # Shield block = shield_ring + heavy resonant barrier thump
    ring = load_cc0("metal-ringing.wav", 1.3)
    n = len(ring)
    t = np.arange(n, dtype=np.float32) / SR
    thump = np.sin(2 * np.pi * np.cumsum(185.0 * np.exp(-t / 0.08)) / SR) * np.exp(-t / 0.09) * 0.65
    hex_hum = np.sin(2 * np.pi * 440.0 * t) * np.exp(-t / 0.24) * 0.25
    blk = norm_peak(ring * 0.72 + (thump + hex_hum)[:, None], 0.90)
    save_wav(SFX_DIR / "shield_block.wav", blk)
    built.append("shield_block.wav")
    return built


def make_anime_signature_sfx() -> list[str]:
    built = []

    # 1. time_stop_warp.wav — iconic anime Chrono-Freeze bass warp + clock halt!
    dur = 1.45
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # Upward metallic zip (0..0.16s) -> deep sub-bass decelerating pitch drop (0.14..1.35s)
    f_curve = np.where(t < 0.16, 180.0 + 1450.0 * (t / 0.16) ** 2, 420.0 * np.exp(-(t - 0.16) / 0.22) + 34.0)
    phase = 2 * np.pi * np.cumsum(f_curve) / SR
    warp_l = (np.sin(phase) + 0.42 * np.tanh(2.4 * np.sin(phase * 1.505))) * np.exp(-np.maximum(0, t - 0.16) / 0.55)
    warp_r = (np.sin(phase + 0.35) + 0.42 * np.tanh(2.4 * np.sin(phase * 1.495))) * np.exp(-np.maximum(0, t - 0.16) / 0.55)
    # Crisp gear stop click at t=0.16s
    clk = bp(np.random.RandomState(24).randn(n).astype(np.float32), 16, 3) * np.exp(-((t - 0.16) / 0.012) ** 2) * 0.85
    stereo = norm_peak(np.stack([warp_l + clk, warp_r + clk], axis=1), 0.92)
    save_wav(SFX_DIR / "time_stop_warp.wav", stereo)
    built.append("time_stop_warp.wav")

    # 2. sub_bass_drop.wav — cinematic anime impact / villain pressure wave
    dur = 1.30
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f_sub = 128.0 * np.exp(-t / 0.22) + 36.0
    sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * np.exp(-t / 0.65) * np.minimum(1.0, t / 0.005)
    crack = bp(np.random.RandomState(91).randn(n).astype(np.float32), 28, 5) * np.exp(-t / 0.035) * 0.45
    save_wav(SFX_DIR / "sub_bass_drop.wav", norm_peak(np.stack([sub + crack, sub + crack * 0.92], axis=1), 0.90))
    built.append("sub_bass_drop.wav")

    # 3. barrier_shatter.wav — crystalline domain / mana shield shattering into glass-like shards
    dur = 1.25
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.RandomState(303)
    L = bp(rng.randn(n).astype(np.float32), 16, 3) * np.exp(-t / 0.09) * 0.8
    R = bp(rng.randn(n).astype(np.float32), 16, 3) * np.exp(-t / 0.09) * 0.8
    freqs = [1760.0, 2217.0, 2637.0, 3136.0, 3729.0, 4435.0, 5274.0]
    for k_idx in range(18):
        onset = 0.005 + rng.uniform(0.0, 0.34) ** 1.4
        i0 = int(onset * SR)
        if i0 >= n:
            continue
        tb = np.arange(n - i0, dtype=np.float32) / SR
        f0 = freqs[k_idx % len(freqs)] * rng.uniform(0.96, 1.05)
        shard = (np.sin(2 * np.pi * f0 * tb) + 0.45 * np.sin(2 * np.pi * f0 * 2.41 * tb)) * np.exp(-tb / 0.16) * 0.32
        pan = rng.uniform(0.15, 0.85)
        L[i0:] += shard * math.cos(pan * math.pi / 2)
        R[i0:] += shard * math.sin(pan * math.pi / 2)
    save_wav(SFX_DIR / "barrier_shatter.wav", norm_peak(np.stack([L, R], axis=1), 0.90))
    built.append("barrier_shatter.wav")

    # 4. mana_awaken.wav — rising harmonic choir-shimmer + power pillar eruption
    dur = 1.95
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sweep = 1.0 + 0.50 * (1.0 - np.exp(-t / 0.55))
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)
    for idx, f_base in enumerate((220.0, 329.63, 440.0, 659.25, 880.0, 1318.5)):
        ph = 2 * np.pi * np.cumsum(f_base * sweep) / SR
        env = np.minimum(1.0, t / 0.14) * np.exp(-np.maximum(0.0, t - 0.65) / 0.72)
        pan = 0.2 + 0.6 * ((idx % 3) / 2.0)
        sig = np.sin(ph) * env * (0.45 / (1 + 0.25 * idx))
        L += sig * math.cos(pan * math.pi / 2)
        R += sig * math.sin(pan * math.pi / 2)
    whoosh = bp(np.random.RandomState(412).randn(n).astype(np.float32), 34, 6) * np.exp(-((t - 0.24) / 0.18) ** 2) * 0.45
    save_wav(SFX_DIR / "mana_awaken.wav", norm_peak(np.stack([L + whoosh, R + whoosh], axis=1), 0.89))
    built.append("mana_awaken.wav")

    # 5. page_burn.wav — crisp parchment ignition + arcane ember sizzle (Ep21 Grimoire pages!)
    dur = 0.95
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.RandomState(21)
    flare = bp(rng.randn(n).astype(np.float32), 45, 7) * np.exp(-((t - 0.12) / 0.11) ** 2) * 0.75
    sizzle = hp(rng.randn(n).astype(np.float32), 8) * np.exp(-t / 0.42) * 0.28
    chime = np.sin(2 * np.pi * 1174.66 * t) * np.exp(-t / 0.25) * 0.18
    sig = norm_peak(flare + sizzle + chime, 0.86)
    save_wav(SFX_DIR / "page_burn.wav", sig)
    built.append("page_burn.wav")

    # 6. clock_tick.wav — crisp mechanical brass pocketwatch escapement double-tick (Ep24!)
    dur = 0.42
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.RandomState(47)
    tick1 = (np.sin(2 * np.pi * 2480.0 * t) * np.exp(-t / 0.014) + bp(rng.randn(n).astype(np.float32), 14, 3) * np.exp(-t / 0.008) * 0.7)
    t2 = np.maximum(0.0, t - 0.20)
    mask2 = (t >= 0.20).astype(np.float32)
    tick2 = mask2 * (np.sin(2 * np.pi * 1960.0 * t2) * np.exp(-t2 / 0.016) + bp(rng.randn(n).astype(np.float32), 16, 3) * np.exp(-t2 / 0.009) * 0.6) * 0.78
    save_wav(SFX_DIR / "clock_tick.wav", norm_peak(tick1 + tick2, 0.86))
    built.append("clock_tick.wav")

    # 7. Spatial 12s Ambience Beds: amb_dungeon.wav, amb_sanctum.wav, amb_sky.wav
    amb_dur = 12.0
    na = int(amb_dur * SR)
    ta = np.arange(na, dtype=np.float32) / SR
    rng = np.random.RandomState(777)

    # amb_dungeon: deep cavern rumble + subtle abyssal mana hum
    rumble = lp_box(rng.randn(na).astype(np.float32), 380) * (0.7 + 0.3 * np.sin(2 * np.pi * ta / 6.0))
    drone = 0.14 * np.sin(2 * np.pi * 55.0 * ta) + 0.08 * np.sin(2 * np.pi * 82.41 * ta)
    save_wav(SFX_DIR / "amb_dungeon.wav", norm_peak(rumble + drone, 0.55))
    built.append("amb_dungeon.wav")

    # amb_sanctum: crystalline arcane library resonance + soft torch air
    air = bp(rng.randn(na).astype(np.float32), 120, 24) * 0.35
    pad = 0.12 * np.sin(2 * np.pi * 220.0 * ta) * (0.65 + 0.35 * np.sin(2 * np.pi * ta / 4.0)) + 0.07 * np.sin(2 * np.pi * 329.63 * ta)
    save_wav(SFX_DIR / "amb_sanctum.wav", norm_peak(air + pad, 0.48))
    built.append("amb_sanctum.wav")

    # amb_sky: high-altitude celestial wind + distant wind-chime harmonic
    wind = bp(rng.randn(na).astype(np.float32), 95, 16) * (0.55 + 0.45 * np.sin(2 * np.pi * ta / 6.0))
    halo = 0.06 * np.sin(2 * np.pi * 523.25 * ta) * (0.5 + 0.5 * np.cos(2 * np.pi * ta / 3.0))
    save_wav(SFX_DIR / "amb_sky.wav", norm_peak(wind + halo, 0.52))
    built.append("amb_sky.wav")

    return built


def main() -> None:
    c1 = build_cc0_cues()
    c2 = make_anime_signature_sfx()
    all_cues = c1 + c2
    print(f"[OK] Installed {len(all_cues)} Action & Magic SFX / Ambience cues -> {SFX_DIR}")
    print("     " + ", ".join(all_cues))


if __name__ == "__main__":
    main()
