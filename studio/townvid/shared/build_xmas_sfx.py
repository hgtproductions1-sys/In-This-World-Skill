#!/usr/bin/env python3
"""Synthesize high-craft tactile Christmas & Winter Romance foley, story SFX, and ambience beds
into town-story-engine/assets/sfx/ (48 kHz 16-bit WAV, Walter Murch layered physical-modeling approach).

Assets generated:
  Footsteps:
    step_snow_0.wav .. step_snow_3.wav   crisp dry-powder snow crunch footsteps (4 distinct variations)
  Story Punctuation SFX:
    sleigh_bells.wav      multi-bell brass sleigh-bell rhythmic jingle
    music_box_chime.wav   plucked steel-tine music-box / celesta arpeggio
    church_bell.wav       deep resonant midnight Christmas Eve bronze church bell
    gift_unwrap.wav       crisp wrapping-paper rustle + satin bow pop + warm bell glint
    hearth_crackle.wav    cozy fireplace ember pop & crackle burst
    magical_shimmer.wav   crystalline Christmas fairy-light & starlight cascade
    warm_heartbeat.wav    intimate double lub-dub confession heartbeat
    winter_wind.wav       wistful snowy gust swell (for heartbreak turns)
  Looping Spatial Ambience Beds (12 s seamless loops):
    amb_winter.wav        gentle outdoor winter breeze + faint snow crystal air
    amb_hearth.wav        warm indoor fireplace crackle + cozy room tone
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

STUDIO = Path(__file__).resolve().parents[2]
SFX_DIR = STUDIO / "town-story-engine" / "assets" / "sfx"
SR = 48000


def save_wav(path: Path, x: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if x.ndim == 1:
        ch = 1
        pcm = (np.clip(x, -0.98, 0.98) * 32767).astype(np.int16).tobytes()
    else:
        ch = x.shape[1]
        pcm = (np.clip(x, -0.98, 0.98) * 32767).astype(np.int16).tobytes()
    with wave.open(str(path), "w") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def lp_box(x: np.ndarray, win: int) -> np.ndarray:
    if win <= 1:
        return x
    k = np.ones(win, dtype=np.float32) / win
    return np.convolve(x, k, mode="same")


def hp(x: np.ndarray, win: int) -> np.ndarray:
    return x - lp_box(x, win)


def bp(x: np.ndarray, lo_win: int, hi_win: int) -> np.ndarray:
    return lp_box(hp(x, lo_win), hi_win)


def norm_peak(x: np.ndarray, peak: float = 0.88) -> np.ndarray:
    m = float(np.abs(x).max()) + 1e-9
    return (x / m * peak).astype(np.float32)


def make_snow_steps() -> None:
    """4 crisp dry-snow crunch footsteps: heel impact + micro-crystal crackle grains + toe compression."""
    for idx in range(4):
        rng = np.random.RandomState(400 + idx * 31)
        dur = 0.24 + 0.02 * (idx % 2)
        n = int(dur * SR)
        t = np.arange(n, dtype=np.float32) / SR

        # Low thump of boot compressing snowpack
        thump_f = 135.0 - 55.0 * (t / dur)
        thump = np.sin(2 * np.pi * np.cumsum(thump_f) / SR) * np.exp(-t / 0.038) * 0.42

        # Mid-high crystalline ice-grain fracture (modulated burst envelope)
        raw_n = rng.randn(n).astype(np.float32)
        crunch_band = bp(raw_n, 22, 4)  # ~1.1kHz - 6kHz crisp snow squeak/crunch
        # Two-stage heel -> toe pressure envelope with micro-grain spikes
        heel = np.exp(-((t - 0.028) / 0.026) ** 2)
        toe = 0.72 * np.exp(-((t - (0.095 + 0.01 * idx)) / 0.045) ** 2)
        grains = 0.55 + 0.45 * np.clip(lp_box(np.abs(rng.randn(n).astype(np.float32)) ** 2.6, 45), 0, 2.5)
        crackle = crunch_band * (heel + toe) * grains * 1.15

        # High dry powder air sparkle
        sparkle = hp(rng.randn(n).astype(np.float32), 7) * (heel * 0.8 + toe * 0.6) * 0.25
        step = norm_peak(thump + crackle + sparkle, 0.86)
        save_wav(SFX_DIR / f"step_snow_{idx}.wav", step)


def bell_partial(t: np.ndarray, f0: float, decay: float, amp: float = 1.0) -> np.ndarray:
    """Inharmonic metallic bell partials for realistic brass/silver bell timbre."""
    ratios = [1.0, 2.0, 2.41, 2.98, 4.17, 5.43]
    amps = [1.0, 0.55, 0.42, 0.28, 0.18, 0.10]
    decays = [1.0, 0.82, 0.65, 0.52, 0.36, 0.25]
    out = np.zeros_like(t)
    att = np.minimum(1.0, t / 0.0025)
    for r, a, d in zip(ratios, amps, decays):
        out += a * np.sin(2 * np.pi * (f0 * r) * t) * np.exp(-t / (decay * d))
    return out * att * amp


def make_sleigh_bells() -> None:
    """Rhythmic brass sleigh-bell jingle (3 shakes + shimmering tail, stereo)."""
    dur = 1.35
    n = int(dur * SR)
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)
    rng = np.random.RandomState(1225)
    shake_centers = [0.02, 0.24, 0.47, 0.70]
    base_freqs = [2637.0, 2960.0, 3322.0, 3729.0, 4186.0, 4698.0]
    for s_idx, sc in enumerate(shake_centers):
        gain_s = 1.0 if s_idx < 3 else 0.78
        for b_idx, bf in enumerate(base_freqs):
            onset = sc + rng.uniform(0.0, 0.038)
            i0 = int(onset * SR)
            if i0 >= n:
                continue
            rem = n - i0
            tb = np.arange(rem, dtype=np.float32) / SR
            # Sleigh bells have internal pellet rattle (AM flutter at 28-42 Hz)
            flutter = 0.72 + 0.28 * np.sin(2 * np.pi * rng.uniform(28.0, 42.0) * tb)
            sig = bell_partial(tb, bf * rng.uniform(0.992, 1.008), 0.26, gain_s * 0.22) * flutter
            pan = 0.25 + 0.5 * (b_idx / (len(base_freqs) - 1))
            L[i0:] += sig * math.cos(pan * math.pi / 2)
            R[i0:] += sig * math.sin(pan * math.pi / 2)
    stereo = norm_peak(np.stack([L, R], axis=1), 0.86)
    save_wav(SFX_DIR / "sleigh_bells.wav", stereo)


def make_music_box_chime() -> None:
    """Delicate plucked steel-tine Christmas music-box / celesta motif (stereo)."""
    dur = 1.65
    n = int(dur * SR)
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)
    # Warm major-9th music box arpeggio: C6, E6, G6, B6, D7, G7
    notes = [
        (0.00, 1046.50, 0.85, 0.35),
        (0.14, 1318.51, 0.82, 0.55),
        (0.28, 1567.98, 0.88, 0.42),
        (0.42, 1975.53, 0.90, 0.62),
        (0.57, 2349.32, 0.94, 0.48),
        (0.74, 3135.96, 1.00, 0.52),
    ]
    for onset, f0, vel, pan in notes:
        i0 = int(onset * SR)
        rem = n - i0
        t = np.arange(rem, dtype=np.float32) / SR
        att = np.minimum(1.0, t / 0.0018)
        # Mechanical tine click + pure bell fundamental + 3rd/5th chime overtone
        click = np.sin(2 * np.pi * (f0 * 5.2) * t) * np.exp(-t / 0.007) * 0.18
        body = (
            np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.62)
            + 0.32 * np.sin(2 * np.pi * (f0 * 2.0) * t) * np.exp(-t / 0.35)
            + 0.14 * np.sin(2 * np.pi * (f0 * 3.98) * t) * np.exp(-t / 0.18)
        )
        sig = (body + click) * att * vel
        L[i0:] += sig * math.cos(pan * math.pi / 2)
        R[i0:] += sig * math.sin(pan * math.pi / 2)
    stereo = norm_peak(np.stack([L, R], axis=1), 0.85)
    save_wav(SFX_DIR / "music_box_chime.wav", stereo)


def make_church_bell() -> None:
    """Deep warm midnight Christmas Eve bronze church bell toll (stereo)."""
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f0 = 440.0  # Warm A4 strike note with hum octave at A3 (220 Hz)
    att = np.minimum(1.0, t / 0.004)
    hum = 0.65 * np.sin(2 * np.pi * (f0 * 0.5) * t) * np.exp(-t / 1.9)
    prime = 1.00 * np.sin(2 * np.pi * f0 * t) * np.exp(-t / 1.35)
    tierce = 0.48 * np.sin(2 * np.pi * (f0 * 1.189) * t) * np.exp(-t / 0.95)
    quint = 0.28 * np.sin(2 * np.pi * (f0 * 1.498) * t) * np.exp(-t / 0.70)
    nominal = 0.55 * np.sin(2 * np.pi * (f0 * 2.0) * t) * np.exp(-t / 0.55)
    clapper = bp(np.random.RandomState(88).randn(n).astype(np.float32), 30, 6) * np.exp(-t / 0.022) * 0.45
    sig_l = (hum + prime + tierce * 1.05 + quint + nominal + clapper) * att
    sig_r = (hum + prime * 0.98 + tierce * 0.95 + quint * 1.04 + nominal * 1.02 + clapper) * att
    fade = int(0.25 * SR)
    sig_l[-fade:] *= np.linspace(1, 0, fade)
    sig_r[-fade:] *= np.linspace(1, 0, fade)
    save_wav(SFX_DIR / "church_bell.wav", norm_peak(np.stack([sig_l, sig_r], axis=1), 0.85))


def make_gift_unwrap() -> None:
    """Crisp wrapping-paper rustle + ribbon pop + warm golden bell glint."""
    dur = 0.78
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.RandomState(77)
    paper = bp(rng.randn(n).astype(np.float32), 18, 3)
    env_p = (
        np.exp(-((t - 0.08) / 0.055) ** 2)
        + 0.85 * np.exp(-((t - 0.21) / 0.065) ** 2)
        + 0.60 * np.exp(-((t - 0.34) / 0.05) ** 2)
    )
    rustle = paper * env_p * 0.85
    # Ribbon pop at 0.36s + bell glint
    pop = np.zeros(n, dtype=np.float32)
    ip = int(0.35 * SR)
    tp = np.arange(n - ip, dtype=np.float32) / SR
    pop[ip:] = (
        np.sin(2 * np.pi * (420 * tp + 1800 * tp ** 2)) * np.exp(-tp / 0.035) * 0.55
        + bell_partial(tp, 2093.0, 0.28, 0.38)
    )
    save_wav(SFX_DIR / "gift_unwrap.wav", norm_peak(rustle + pop, 0.85))


def make_magical_shimmer() -> None:
    """Crystalline Christmas fairy-light & starlight cascade (stereo)."""
    dur = 1.45
    n = int(dur * SR)
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)
    freqs = [1567.98, 1975.53, 2349.32, 2637.02, 3135.96, 3951.07, 4698.63, 5274.04]
    for i, f0 in enumerate(freqs):
        i0 = int((0.045 * i) * SR)
        rem = n - i0
        tb = np.arange(rem, dtype=np.float32) / SR
        att = np.minimum(1.0, tb / 0.003)
        sig = (
            np.sin(2 * np.pi * f0 * tb) * np.exp(-tb / 0.45)
            + 0.35 * np.sin(2 * np.pi * (f0 * 2.003) * tb) * np.exp(-tb / 0.25)
        ) * att
        pan = 0.15 + 0.7 * ((i % 2) * 0.7 + 0.3 * (i / len(freqs)))
        L[i0:] += sig * math.cos(pan * math.pi / 2)
        R[i0:] += sig * math.sin(pan * math.pi / 2)
    save_wav(SFX_DIR / "magical_shimmer.wav", norm_peak(np.stack([L, R], axis=1), 0.84))


def make_warm_heartbeat() -> None:
    """Soft emotional lub-dub confession heartbeat."""
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    lub = np.sin(2 * np.pi * (68.0 - 18.0 * np.clip(t / 0.16, 0, 1)) * t) * np.exp(-((t - 0.07) / 0.048) ** 2)
    dub_t = np.maximum(0.0, t - 0.24)
    dub = 0.78 * np.sin(2 * np.pi * (82.0 - 22.0 * np.clip(dub_t / 0.14, 0, 1)) * dub_t) * np.exp(-((t - 0.30) / 0.042) ** 2)
    save_wav(SFX_DIR / "warm_heartbeat.wav", norm_peak(lub + dub, 0.84))


def make_winter_wind_and_hearth() -> None:
    """Short winter_wind.wav swell, hearth_crackle.wav burst, plus 12 s looping amb_winter.wav & amb_hearth.wav."""
    rng = np.random.RandomState(2026)

    # 1. winter_wind.wav (1.8 s wistful snowy gust)
    n_w = int(1.8 * SR)
    tw = np.arange(n_w, dtype=np.float32) / SR
    env_w = np.sin(np.pi * tw / 1.8) ** 1.4
    gust_l = bp(rng.randn(n_w).astype(np.float32), 140, 32) * env_w
    gust_r = bp(rng.randn(n_w).astype(np.float32), 130, 28) * env_w
    whistle = 0.16 * np.sin(2 * np.pi * (510 + 75 * np.sin(2 * np.pi * 0.7 * tw)) * tw) * env_w ** 2
    save_wav(SFX_DIR / "winter_wind.wav", norm_peak(np.stack([gust_l + whistle, gust_r + whistle * 0.9], axis=1), 0.80))

    # 2. hearth_crackle.wav (1.2 s fireplace pop & crackle)
    n_h = int(1.2 * SR)
    th = np.arange(n_h, dtype=np.float32) / SR
    rumble = lp_box(rng.randn(n_h).astype(np.float32), 220) * np.sin(np.pi * th / 1.2) * 0.55
    pops = np.zeros(n_h, dtype=np.float32)
    for pt in (0.08, 0.23, 0.31, 0.54, 0.72, 0.91):
        ip = int(pt * SR)
        ln = min(int(0.035 * SR), n_h - ip)
        tp = np.arange(ln, dtype=np.float32) / SR
        pops[ip:ip + ln] += bp(rng.randn(ln).astype(np.float32), 20, 4) * np.exp(-tp / 0.008) * rng.uniform(0.6, 1.0)
    save_wav(SFX_DIR / "hearth_crackle.wav", norm_peak(rumble + pops, 0.84))

    # 3. amb_winter.wav (12 s seamless outdoor winter night air + soft breeze)
    n_aw = int(12.0 * SR)
    taw = np.arange(n_aw, dtype=np.float32) / SR
    mod1 = 0.55 + 0.45 * np.sin(2 * np.pi * taw / 6.0)
    mod2 = 0.55 + 0.45 * np.cos(2 * np.pi * taw / 4.0)
    aw_l = bp(rng.randn(n_aw).astype(np.float32), 180, 40) * mod1
    aw_r = bp(rng.randn(n_aw).astype(np.float32), 170, 38) * mod2
    save_wav(SFX_DIR / "amb_winter.wav", norm_peak(np.stack([aw_l, aw_r], axis=1), 0.65))

    # 4. amb_hearth.wav (12 s seamless cozy indoor fireplace warmth + gentle ember snaps)
    n_ah = int(12.0 * SR)
    ah_l = lp_box(rng.randn(n_ah).astype(np.float32), 240) * 0.45
    ah_r = lp_box(rng.randn(n_ah).astype(np.float32), 240) * 0.45
    for _ in range(38):
        ip = rng.randint(int(0.1 * SR), n_ah - int(0.05 * SR))
        ln = int(0.028 * SR)
        tp = np.arange(ln, dtype=np.float32) / SR
        snap = bp(rng.randn(ln).astype(np.float32), 22, 5) * np.exp(-tp / 0.006) * rng.uniform(0.18, 0.48)
        pan = rng.uniform(0.25, 0.75)
        ah_l[ip:ip + ln] += snap * math.cos(pan * math.pi / 2)
        ah_r[ip:ip + ln] += snap * math.sin(pan * math.pi / 2)
    save_wav(SFX_DIR / "amb_hearth.wav", norm_peak(np.stack([ah_l, ah_r], axis=1), 0.68))


def main() -> None:
    make_snow_steps()
    make_sleigh_bells()
    make_music_box_chime()
    make_church_bell()
    make_gift_unwrap()
    make_magical_shimmer()
    make_warm_heartbeat()
    make_winter_wind_and_hearth()
    print("[xmas_sfx] Generated all Christmas footsteps, story SFX, and stereo ambience beds in", SFX_DIR)


if __name__ == "__main__":
    main()
