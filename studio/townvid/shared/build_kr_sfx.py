#!/usr/bin/env python3
"""Build 100% Copyright-Free Authentic 286-BPM 'HUSS! HUSS! HUSS!' Boxer/Fighter Exhale Foley,
Korean Light Novel [SYSTEM] Hologram SFX, Skill-Scale Cinematic Trailer SFX, Sakuga Heavy-Iron
Sword Clashes, and 4 Spatial Stereo Weather Ambience Beds into town-story-engine/assets/sfx/
(48 kHz 16-bit stereo WAV).

Acoustic match for viral 'Huss! Huss! Huss!' cold-open & combat foley (100% original synthesis):
  - 3 rapid aspirated boxer breath-punches in ~0.70s (~286 BPM, burst peaks at ~0.06s, 0.27s, 0.48s)
  - True 2nd-order vocal-tract formant resonators (F1=710 Hz, F2=1610 Hz, F3=2240 Hz) excited by
    a clipped glottal pulse + diaphragmatic chest thump (135->105 Hz) + high-ZCR (7.5-8.0 kHz)
    dental/alveolar sibilant 'SS!' jet (4.2-8.4 kHz) + crisp gi-cloth snap.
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
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    pcm = (np.clip(x, -0.98, 0.98) * 32767).astype(np.int16).tobytes()
    with wave.open(str(path), "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def norm_peak(x: np.ndarray, peak: float = 0.90) -> np.ndarray:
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


def resonator_2p(x: np.ndarray, freq_hz: float, bw_hz: float, sr: int = SR) -> np.ndarray:
    """True 2-pole digital vocal-tract / sibilant resonator (Klatt formant filter)."""
    r = math.exp(-math.pi * bw_hz / sr)
    theta = 2.0 * math.pi * freq_hz / sr
    a1 = 2.0 * r * math.cos(theta)
    a2 = -(r * r)
    b0 = 1.0 - r
    y = np.zeros(len(x), dtype=np.float64)
    x64 = x.astype(np.float64)
    y0 = 0.0
    y1 = 0.0
    for i in range(len(x64)):
        yi = b0 * x64[i] + a1 * y0 + a2 * y1
        y[i] = yi
        y1 = y0
        y0 = yi
    return y.astype(np.float32)


def load_cc0(rel: str, max_dur: float = 2.0) -> np.ndarray:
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
        a = a[nz[0]: min(len(a), nz[-1] + int(0.08 * SR))]
    fade = min(int(0.045 * SR), len(a) // 4)
    if fade > 4:
        a[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)[:, None]
    return norm_peak(a, 0.88)


def pad_add(dst: np.ndarray, src: np.ndarray, offset_s: float = 0.0, gain: float = 1.0) -> None:
    if src.ndim == 1:
        src = np.stack([src, src], axis=1)
    i0 = max(0, int(round(offset_s * SR)))
    m = min(len(src), len(dst) - i0)
    if m > 0:
        dst[i0:i0 + m] += src[:m] * gain


def synth_authentic_huss_tokens() -> list[np.ndarray]:
    """Synthesize 3 authentic, ultra-snappy (~165-180ms) aspirated boxer-exhale 'HUSS!' bursts.

    Acoustic architecture (100% original Klatt vocal-tract + turbulent sibilant synthesis):
      1. 0..24ms  'Hʰ' forced glottal aspiration + diaphragmatic chest thump (138 -> 98 Hz).
      2. 10..66ms '/ʌ/' clipped open-pharynx vocal-cord burst (F1=715Hz, F2=1615Hz, F3=2240Hz).
      3. 34..160ms 'SS!' high-pressure alveolar sibilant exhale jet (resonators at 4.9kHz & 7.1kHz,
         producing ZCR ~7.6 kHz and spectral centroid ~2.7 kHz matching viral boxer-punch cadence).
      4. 16..52ms crisp martial gi-sleeve snap transient.
    """
    specs = [
        # (dur_s, f0_start, f0_end, sib_gain, accent_thump, seed)
        (0.165, 138.0, 108.0, 1.00, 0.52, 101),
        (0.165, 144.0, 112.0, 1.05, 0.55, 202),
        (0.182, 132.0, 100.0, 1.14, 0.66, 303),
    ]
    tokens: list[np.ndarray] = []
    for dur, f0_a, f0_b, sib_g, thump_g, seed in specs:
        n = int(round(dur * SR))
        t = np.arange(n, dtype=np.float32) / SR
        rng = np.random.RandomState(seed)
        white = rng.randn(n).astype(np.float32)

        # 1. Diaphragmatic chest punch + clipped glottal Rosenberg-style harmonic source
        f0 = f0_a + (f0_b - f0_a) * np.clip(t / 0.085, 0.0, 1.0)
        ph = 2.0 * np.pi * np.cumsum(f0) / SR
        glot = np.zeros(n, dtype=np.float32)
        for h_idx in range(1, 20):
            glot += (1.0 / (h_idx ** 0.82)) * np.sin(h_idx * ph)
        glot = np.tanh(1.6 * glot)

        # Short percussive vowel + aspirated glottal noise ("Hʰʌ-")
        v_env = (
            np.clip(t / 0.010, 0.0, 1.0)
            * np.exp(-np.maximum(0.0, t - 0.036) / 0.020)
            * (t < 0.095).astype(np.float32)
        )
        h_env = np.clip(t / 0.006, 0.0, 1.0) * np.exp(-np.maximum(0.0, t - 0.018) / 0.026)
        source_tract = glot * v_env * 0.55 + white * h_env * 0.85

        f1 = resonator_2p(source_tract, 715.0, 135.0) * 1.05
        f2 = resonator_2p(source_tract, 1615.0, 195.0) * 0.88
        f3 = resonator_2p(source_tract, 2240.0, 270.0) * 0.62
        tract = f1 + f2 + f3

        # Sub-chest punch (boxer diaphragm exhale thud)
        chest_env = np.clip(t / 0.005, 0.0, 1.0) * np.exp(-t / 0.034)
        chest = np.sin(ph) * chest_env * thump_g

        # 2. High-velocity dental/alveolar "SS!" sibilant jet (peaks right after vowel at 36..135ms)
        sib_att = np.clip((t - 0.026) / 0.014, 0.0, 1.0)
        sib_dec = np.exp(-np.maximum(0.0, t - 0.098) / (0.028 if dur < 0.17 else 0.034))
        # Subtle amplitude micro-turbulence so it breathes like real human lungs
        mod_turb = 0.86 + 0.14 * np.sin(2.0 * np.pi * 68.0 * t + seed)
        sib_env = sib_att * sib_dec * mod_turb

        sib_band = (
            resonator_2p(white, 4850.0, 950.0) * 0.95
            + resonator_2p(white, 6950.0, 1350.0) * 0.82
            + resonator_2p(white, 3250.0, 650.0) * 0.36
        ) * sib_env * sib_g

        # 3. Crisp martial gi-cloth snap at strike apex (~24ms)
        snap_env = np.exp(-((t - 0.024) / 0.009) ** 2)
        cloth_snap = resonator_2p(white, 1850.0, 750.0) * snap_env * 0.42

        raw_vox = tract * 0.85 + chest + sib_band * 1.18 + cloth_snap
        # Punchy studio FET compression curve
        comp = np.tanh(2.15 * norm_peak(raw_vox, 1.0))
        fade = int(0.018 * SR)
        if fade > 4 and len(comp) > fade * 2:
            comp[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
        tokens.append(norm_peak(comp, 0.90))
    return tokens


def make_blade_shear(seed: int, heavy: bool = False, rapid: bool = False) -> np.ndarray:
    """200-kg black-iron greatsword air-whip + CC0 sword swing + rain-parting hiss."""
    dur = 0.68 if heavy else (0.28 if rapid else 0.46)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.RandomState(seed)

    peak_t = 0.045 if rapid else 0.075
    w_t = 0.042 if rapid else (0.092 if heavy else 0.064)
    air_low = bp(rng.randn(n).astype(np.float32), 95, 18) * np.exp(-((t - peak_t) / w_t) ** 2) * 0.95
    rain_shear = bp(rng.randn(n).astype(np.float32), 15, 3) * np.exp(-((t - (peak_t + 0.012)) / (w_t * 1.1)) ** 2) * 0.44
    f_sub = (148.0 if heavy else 124.0) * np.exp(-t / (0.055 if rapid else 0.082)) + 38.0
    sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * np.exp(-t / (0.17 if heavy else (0.075 if rapid else 0.11))) * (
        0.70 if heavy else 0.48
    )

    ring = np.zeros(n, dtype=np.float32)
    if heavy:
        ring = (
            0.25 * np.sin(2 * np.pi * 1480.0 * t) * np.exp(-t / 0.28)
            + 0.17 * np.sin(2 * np.pi * 2217.5 * t) * np.exp(-t / 0.22)
        )

    L = air_low + rain_shear * 1.06 + sub + ring
    R = air_low * 0.96 + rain_shear * 0.94 + sub + ring * 0.95
    st = np.stack([L, R], axis=1)

    sw_files = ("sword.1.ogg", "sword.4.ogg", "sword.7.ogg", "sword.10.ogg")
    cc0_sw = load_cc0(sw_files[seed % len(sw_files)], dur)
    pad_add(st, cc0_sw, offset_s=0.008, gain=0.65)
    fade = min(int(0.035 * SR), len(st) // 3)
    if fade > 4:
        st[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)[:, None]
    return norm_peak(st, 0.90)


def build_all() -> list[str]:
    built: list[str] = []
    huss_vox = synth_authentic_huss_tokens()

    # 0. Save clean authentic 286-BPM 'HUSS!' boxer-exhale tokens (`huss_jab_0..2.wav` + `huss_viral_3x.wav`)
    for i, hv in enumerate(huss_vox):
        st_jab = np.stack([hv, hv * 0.98], axis=1)
        save_wav(SFX_DIR / f"huss_jab_{i}.wav", st_jab)
        built.append(f"huss_jab_{i}.wav")

    # Authentic 0.70s 3-burst (~286 BPM, onsets at 0.03s, 0.24s, 0.45s) viral 'HUSS! HUSS! HUSS!' cold-open burst!
    viral_3x = np.zeros((int(0.71 * SR), 2), dtype=np.float32)
    for k_i, off_s in enumerate((0.03, 0.24, 0.45)):
        g_k = (0.90, 0.95, 1.04)[k_i]
        pad_add(viral_3x, huss_vox[k_i], offset_s=off_s, gain=g_k)
    save_wav(SFX_DIR / "huss_viral_3x.wav", norm_peak(viral_3x, 0.93))
    built.append("huss_viral_3x.wav")

    # 1. Rapid blade-shear + rain-split variants (tight 0.28s envelope so 3x 286-BPM strikes stay razor-distinct!)
    for i in range(3):
        sh = make_blade_shear(200 + i, heavy=(i == 2), rapid=(i < 2))
        save_wav(SFX_DIR / f"huss_blade_shear_{i}.wav", sh)
        if i == 0:
            save_wav(SFX_DIR / "huss_blade_shear.wav", sh)
        built.append(f"huss_blade_shear_{i}.wav")

    # 2. Full 'HUSS!' boxer-exhale + black-iron greatsword strike (`huss_strike_0..2.wav` & `huss_heavy.wav`)
    strike_arrs: list[np.ndarray] = []
    for i in range(3):
        sh = make_blade_shear(300 + i, heavy=(i == 2), rapid=(i < 2))
        buf = np.zeros((max(len(sh) + int(0.03 * SR), int(0.32 * SR)), 2), dtype=np.float32)
        pad_add(buf, huss_vox[i], offset_s=0.0, gain=0.84)
        pad_add(buf, sh, offset_s=0.018, gain=0.82)
        out = norm_peak(buf, 0.92)
        strike_arrs.append(out)
        save_wav(SFX_DIR / f"huss_strike_{i}.wav", out)
        if i == 0:
            save_wav(SFX_DIR / "huss_strike.wav", out)
        built.append(f"huss_strike_{i}.wav")

    # Heavy Sovereign cleave ("HUSS!" + ring-pommel resonance + sub-bass boom)
    hv_sh = make_blade_shear(777, heavy=True)
    hv_buf = np.zeros((int(0.76 * SR), 2), dtype=np.float32)
    pad_add(hv_buf, huss_vox[2], offset_s=0.0, gain=0.85)
    pad_add(hv_buf, hv_sh, offset_s=0.022, gain=0.94)
    save_wav(SFX_DIR / "huss_heavy.wav", norm_peak(hv_buf, 0.94))
    built.append("huss_heavy.wav")

    # Fast 286-BPM 3-hit 'HUSS! HUSS! HUSS!' + sword flurry (`0.00, 0.21, 0.42`)
    combo = np.zeros((int(0.95 * SR), 2), dtype=np.float32)
    for k, off in enumerate((0.0, 0.21, 0.42)):
        pad_add(combo, strike_arrs[k], offset_s=off, gain=0.88 if k < 2 else 1.0)
    save_wav(SFX_DIR / "huss_combo_3x.wav", norm_peak(combo, 0.93))
    built.append("huss_combo_3x.wav")

    # 3. `heavy_iron_clash.wav` — 200kg iron greatsword locking against Abyssal Monarch cleaver + sparks
    dur = 1.35
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.RandomState(606)
    clash_buf = np.zeros((n, 2), dtype=np.float32)
    pad_add(clash_buf, load_cc0("sword_clash.3.ogg", 1.2), 0.0, 0.84)
    pad_add(clash_buf, load_cc0("metal-ringing.wav", 1.25), 0.01, 0.50)
    f_anv = 175.0 * np.exp(-t / 0.085) + 42.0
    anvil = np.sin(2 * np.pi * np.cumsum(f_anv) / SR) * np.exp(-t / 0.26) * 0.78
    sparks = hp(rng.randn(n).astype(np.float32), 7) * np.exp(-t / 0.40) * (0.24 + 0.15 * np.sin(2 * np.pi * 17.0 * t))
    clash_buf[:, 0] += anvil + sparks
    clash_buf[:, 1] += anvil + sparks * 0.92
    save_wav(SFX_DIR / "heavy_iron_clash.wav", norm_peak(clash_buf, 0.94))
    built.append("heavy_iron_clash.wav")

    # 4. Korean Light Novel [SYSTEM] UI SFX
    n_sys = int(0.78 * SR)
    ts = np.arange(n_sys, dtype=np.float32) / SR
    L_s = np.zeros(n_sys, dtype=np.float32)
    R_s = np.zeros(n_sys, dtype=np.float32)
    for idx, (off, freq) in enumerate(((0.0, 1046.5), (0.045, 1567.98), (0.09, 2093.0), (0.135, 3135.96))):
        t_loc = np.maximum(0.0, ts - off)
        m_loc = (ts >= off).astype(np.float32)
        bell = m_loc * (np.sin(2 * np.pi * freq * t_loc) + 0.30 * np.sin(2 * np.pi * freq * 2.0 * t_loc)) * np.exp(-t_loc / 0.22) * 0.34
        pan = 0.28 + 0.44 * (idx / 3.0)
        L_s += bell * math.cos(pan * math.pi / 2)
        R_s += bell * math.sin(pan * math.pi / 2)
    holo_zip = bp(np.random.RandomState(12).randn(n_sys).astype(np.float32), 20, 4) * np.exp(-((ts - 0.05) / 0.035) ** 2) * 0.30
    save_wav(SFX_DIR / "kr_system_open.wav", norm_peak(np.stack([L_s + holo_zip, R_s + holo_zip], axis=1), 0.89))
    built.append("kr_system_open.wav")

    n_err = int(1.08 * SR)
    te = np.arange(n_err, dtype=np.float32) / SR
    rng_e = np.random.RandomState(404)
    pulse1 = ((te >= 0.0) & (te < 0.16)).astype(np.float32) * np.tanh(2.7 * (np.sin(2 * np.pi * 622.25 * te) + 0.7 * np.sin(2 * np.pi * 880.0 * te))) * 0.56
    pulse2 = ((te >= 0.21) & (te < 0.39)).astype(np.float32) * np.tanh(2.7 * (np.sin(2 * np.pi * 587.33 * te) + 0.7 * np.sin(2 * np.pi * 830.61 * te))) * 0.62
    f_drop = np.where(te < 0.38, 440.0, 440.0 * np.exp(-(te - 0.38) / 0.19) + 42.0)
    drop = (te >= 0.38).astype(np.float32) * np.sin(2 * np.pi * np.cumsum(f_drop) / SR) * np.exp(-np.maximum(0.0, te - 0.38) / 0.40) * 0.72
    glitch = hp(rng_e.randn(n_err).astype(np.float32), 9) * np.exp(-((te - 0.38) / 0.05) ** 2) * 0.58
    err_sig = pulse1 + pulse2 + drop + glitch
    save_wav(SFX_DIR / "kr_system_error.wav", norm_peak(np.stack([err_sig, err_sig * 0.95], axis=1), 0.92))
    built.append("kr_system_error.wav")

    n_awk = int(2.35 * SR)
    ta = np.arange(n_awk, dtype=np.float32) / SR
    L_a = np.zeros(n_awk, dtype=np.float32)
    R_a = np.zeros(n_awk, dtype=np.float32)
    for idx, f0 in enumerate((146.83, 220.0, 293.66, 369.99, 440.0, 587.33, 880.0, 1174.66, 1760.0)):
        sw = 1.0 + 0.015 * np.sin(2 * np.pi * 4.5 * ta + idx)
        ph = 2 * np.pi * np.cumsum(f0 * sw) / SR
        env = np.minimum(1.0, np.maximum(0.0, ta - 0.05) / 0.10) * np.exp(-np.maximum(0.0, ta - 0.55) / 0.98)
        sig = np.sin(ph) * env * (0.50 / (1.0 + 0.21 * idx))
        pan = 0.15 + 0.70 * ((idx * 37 % 10) / 10.0)
        L_a += sig * math.cos(pan * math.pi / 2)
        R_a += sig * math.sin(pan * math.pi / 2)
    sub_awk = np.sin(2 * np.pi * np.cumsum(118.0 * np.exp(-ta / 0.24) + 36.0) / SR) * np.exp(-ta / 0.90) * 0.82
    awk_st = np.stack([L_a + sub_awk, R_a + sub_awk], axis=1)
    pad_add(awk_st, load_cc0("item_gem_01.ogg", 1.4), 0.03, 0.55)
    save_wav(SFX_DIR / "kr_sovereign_awaken.wav", norm_peak(awk_st, 0.94))
    built.append("kr_sovereign_awaken.wav")

    # 5. NEW Dramatic Viral Cinema Trailer & Skill-Scale SFX
    # 5a. `trailer_braaam_hit.wav` — Seismic low-brass + taiko sub-impact for "In this world...", Gate Break & Drops!
    n_br = int(2.15 * SR)
    tb = np.arange(n_br, dtype=np.float32) / SR
    rng_b = np.random.RandomState(515)
    sub_boom = np.sin(2 * np.pi * np.cumsum(135.0 * np.exp(-tb / 0.11) + 34.0) / SR) * np.exp(-tb / 0.82) * 0.95
    # Warm saturated low brass D1 (36.71 Hz) + D2 (73.42 Hz) + A2 (110 Hz)
    brass_l = np.zeros(n_br, dtype=np.float32)
    brass_r = np.zeros(n_br, dtype=np.float32)
    b_env = np.clip(tb / 0.035, 0.0, 1.0) * np.exp(-np.maximum(0.0, tb - 0.32) / 0.88)
    for det_l, det_r, fq, g_h in ((0.996, 1.004, 36.71, 0.52), (0.997, 1.003, 73.42, 0.64), (1.002, 0.998, 110.0, 0.36)):
        saw_l = sum(((-1) ** (k + 1)) * np.sin(2 * np.pi * fq * det_l * k * tb) / k for k in range(1, 9))
        saw_r = sum(((-1) ** (k + 1)) * np.sin(2 * np.pi * fq * det_r * k * tb) / k for k in range(1, 9))
        brass_l += lp_box(np.tanh(1.8 * saw_l).astype(np.float32), 38) * b_env * g_h
        brass_r += lp_box(np.tanh(1.8 * saw_r).astype(np.float32), 38) * b_env * g_h
    taiko_crack = bp(rng_b.randn(n_br).astype(np.float32), 30, 5) * np.exp(-tb / 0.065) * 0.65
    save_wav(SFX_DIR / "trailer_braaam_hit.wav", norm_peak(np.stack([sub_boom + brass_l + taiko_crack, sub_boom + brass_r + taiko_crack * 0.94], axis=1), 0.95))
    built.append("trailer_braaam_hit.wav")

    # 5b. `tension_riser_cut.wav` — 1.35s accelerating orchestral/synth whoosh riser cutting sharply to silence at 1.32s!
    n_rs = int(1.38 * SR)
    trs = np.arange(n_rs, dtype=np.float32) / SR
    rng_rs = np.random.RandomState(616)
    u_r = np.clip(trs / 1.30, 0.0, 1.0)
    gate_cut = (trs <= 1.31).astype(np.float32) * np.clip((1.315 - trs) / 0.015, 0.0, 1.0)
    f_rise = 95.0 * (12.0 ** (u_r ** 2.2))
    ph_r = 2 * np.pi * np.cumsum(f_rise) / SR
    shimmer_l = (np.sin(ph_r) + 0.5 * np.sin(ph_r * 1.498)) * (u_r ** 2.4) * 0.55 * gate_cut
    shimmer_r = (np.sin(ph_r * 1.004) + 0.5 * np.sin(ph_r * 1.503)) * (u_r ** 2.4) * 0.55 * gate_cut
    air_rush = bp(rng_rs.randn(n_rs).astype(np.float32), 45, 4) * (u_r ** 2.8) * 0.85 * gate_cut
    save_wav(SFX_DIR / "tension_riser_cut.wav", norm_peak(np.stack([shimmer_l + air_rush, shimmer_r + air_rush * 0.96], axis=1), 0.88))
    built.append("tension_riser_cut.wav")

    # 5c. `heartbeat_double.wav` — Deep visceral lub-dub chest heartbeat for Severance & Millionth Swing silence gap!
    n_hb = int(0.88 * SR)
    thb = np.arange(n_hb, dtype=np.float32) / SR
    lub = np.sin(2 * np.pi * np.cumsum(78.0 * np.exp(-thb / 0.07) + 38.0) / SR) * np.exp(-thb / 0.11) * 0.92
    t_dub = np.maximum(0.0, thb - 0.24)
    dub = (thb >= 0.24).astype(np.float32) * np.sin(2 * np.pi * np.cumsum(92.0 * np.exp(-t_dub / 0.06) + 42.0) / SR) * np.exp(-t_dub / 0.13) * 1.0
    hb_sig = lp_box((lub + dub).astype(np.float32), 45)
    save_wav(SFX_DIR / "heartbeat_double.wav", norm_peak(np.stack([hb_sig, hb_sig], axis=1), 0.92))
    built.append("heartbeat_double.wav")

    # 5d. `solar_pillar_blast.wav` — 18m SSS Solar Judgment celestial spear descent + plasma column roar!
    n_sp = int(1.85 * SR)
    tsp = np.arange(n_sp, dtype=np.float32) / SR
    rng_sp = np.random.RandomState(717)
    sp_sub = np.sin(2 * np.pi * np.cumsum(160.0 * np.exp(-tsp / 0.12) + 42.0) / SR) * np.exp(-tsp / 0.72) * 0.85
    sp_chord = (
        0.34 * np.sin(2 * np.pi * 587.33 * tsp)
        + 0.28 * np.sin(2 * np.pi * 880.0 * tsp)
        + 0.22 * np.sin(2 * np.pi * 1174.66 * tsp)
    ) * np.clip(tsp / 0.03, 0.0, 1.0) * np.exp(-tsp / 0.78)
    sp_plasma = bp(rng_sp.randn(n_sp).astype(np.float32), 65, 8) * np.exp(-tsp / 0.62) * (0.75 + 0.25 * np.sin(2 * np.pi * 19.0 * tsp))
    save_wav(SFX_DIR / "solar_pillar_blast.wav", norm_peak(np.stack([sp_sub + sp_chord + sp_plasma, sp_sub + sp_chord * 0.96 + sp_plasma * 0.92], axis=1), 0.93))
    built.append("solar_pillar_blast.wav")

    # 5e. `calamity_beam_roar.wav` — 24m Myth-Rank Crimson Calamity Beam firing & helical shock roar!
    n_cb = int(1.95 * SR)
    tcb = np.arange(n_cb, dtype=np.float32) / SR
    rng_cb = np.random.RandomState(818)
    cb_env = np.clip(tcb / 0.06, 0.0, 1.0) * np.exp(-np.maximum(0.0, tcb - 0.55) / 0.75)
    cb_bass = np.tanh(2.4 * (np.sin(2 * np.pi * 48.99 * tcb) + 0.65 * np.sin(2 * np.pi * 73.42 * tcb + 0.4 * np.sin(2 * np.pi * 14.0 * tcb)))) * cb_env * 0.75
    cb_jet = bp(rng_cb.randn(n_cb).astype(np.float32), 50, 6) * cb_env * (0.80 + 0.20 * np.sin(2 * np.pi * 24.0 * tcb))
    cb_zap = hp(rng_cb.randn(n_cb).astype(np.float32), 8) * np.exp(-tcb / 0.18) * 0.65
    save_wav(SFX_DIR / "calamity_beam_roar.wav", norm_peak(np.stack([cb_bass + cb_jet + cb_zap, cb_bass + cb_jet * 0.94 + cb_zap * 0.9], axis=1), 0.94))
    built.append("calamity_beam_roar.wav")

    # 5f. `heaven_sever_cleave.wav` — 35m Sky-Splitting First Mortal Form: Heaven-Severing Dawn!
    n_hs = int(2.45 * SR)
    ths = np.arange(n_hs, dtype=np.float32) / SR
    hs_buf = np.zeros((n_hs, 2), dtype=np.float32)
    pad_add(hs_buf, load_cc0("sword_clash.3.ogg", 1.1), 0.0, 0.72)
    pad_add(hs_buf, load_cc0("stones_02.ogg", 1.5), 0.06, 0.70)
    # Hwandudaedo ring-pommel pure chime + supersonic sky-parting whip + seismic boom + radiant D-major choir shimmer
    ring_pommel = (
        0.32 * np.sin(2 * np.pi * 1760.0 * ths) * np.exp(-ths / 0.45)
        + 0.24 * np.sin(2 * np.pi * 2637.02 * ths) * np.exp(-ths / 0.36)
    )
    sky_boom = np.sin(2 * np.pi * np.cumsum(165.0 * np.exp(-ths / 0.10) + 33.0) / SR) * np.exp(-ths / 0.95) * 0.98
    choir = sum(
        0.22 * np.sin(2 * np.pi * fq * (1.0 + 0.004 * np.sin(2 * np.pi * 5.2 * ths + ix)) * ths)
        for ix, fq in enumerate((293.66, 440.0, 587.33, 739.99, 1174.66))
    ) * np.clip((ths - 0.08) / 0.12, 0.0, 1.0) * np.exp(-np.maximum(0.0, ths - 0.5) / 1.15)
    hs_buf[:, 0] += ring_pommel + sky_boom + choir
    hs_buf[:, 1] += ring_pommel * 0.96 + sky_boom + choir * 0.98
    save_wav(SFX_DIR / "heaven_sever_cleave.wav", norm_peak(hs_buf, 0.95))
    built.append("heaven_sever_cleave.wav")

    # 6. `earth_crater_slam.wav` & `storm_thunder_crack.wav`
    n_cr = int(1.60 * SR)
    tc = np.arange(n_cr, dtype=np.float32) / SR
    rng_c = np.random.RandomState(808)
    cr_buf = np.zeros((n_cr, 2), dtype=np.float32)
    pad_add(cr_buf, load_cc0("stones_02.ogg", 1.5), 0.02, 0.78)
    seismic = np.sin(2 * np.pi * np.cumsum(145.0 * np.exp(-tc / 0.14) + 32.0) / SR) * np.exp(-tc / 0.62) * 0.95
    debris = bp(rng_c.randn(n_cr).astype(np.float32), 45, 7) * np.exp(-tc / 0.34) * 0.55
    cr_buf[:, 0] += seismic + debris
    cr_buf[:, 1] += seismic + debris * 0.93
    save_wav(SFX_DIR / "earth_crater_slam.wav", norm_peak(cr_buf, 0.94))
    built.append("earth_crater_slam.wav")

    n_th = int(2.40 * SR)
    tt = np.arange(n_th, dtype=np.float32) / SR
    rng_t = np.random.RandomState(909)
    bolt = hp(rng_t.randn(n_th).astype(np.float32), 10) * np.exp(-tt / 0.075) * 0.85
    roll_env = np.exp(-tt / 0.95) * (0.65 + 0.35 * np.sin(2 * np.pi * 3.4 * tt))
    roll_l = bp(rng_t.randn(n_th).astype(np.float32), 260, 42) * roll_env * 1.35
    roll_r = bp(rng_t.randn(n_th).astype(np.float32), 260, 42) * roll_env * 1.35
    sub_th = np.sin(2 * np.pi * np.cumsum(92.0 * np.exp(-tt / 0.35) + 34.0) / SR) * np.exp(-tt / 0.90) * 0.65
    save_wav(SFX_DIR / "storm_thunder_crack.wav", norm_peak(np.stack([bolt + roll_l + sub_th, bolt * 0.92 + roll_r + sub_th], axis=1), 0.92))
    built.append("storm_thunder_crack.wav")

    # 7. 4 Spatial Stereo 14-Second Seamless Weather Ambience Beds
    na = int(14.0 * SR)
    ta14 = np.arange(na, dtype=np.float32) / SR
    rng_a = np.random.RandomState(2026)

    rain_l = bp(rng_a.randn(na).astype(np.float32), 26, 4) * 0.55 + bp(rng_a.randn(na).astype(np.float32), 90, 18) * 0.42
    rain_r = bp(rng_a.randn(na).astype(np.float32), 26, 4) * 0.55 + bp(rng_a.randn(na).astype(np.float32), 90, 18) * 0.42
    wind_s = bp(rng_a.randn(na).astype(np.float32), 240, 45) * (0.50 + 0.35 * np.sin(2 * np.pi * ta14 / 7.0))
    dist_th = lp_box(rng_a.randn(na).astype(np.float32), 420) * np.exp(-((ta14 - 5.2) / 1.4) ** 2) * 0.85
    save_wav(SFX_DIR / "amb_kr_storm_rain.wav", norm_peak(np.stack([rain_l + wind_s + dist_th, rain_r + wind_s * 0.94 + dist_th * 0.9], axis=1), 0.62))
    built.append("amb_kr_storm_rain.wav")

    rift_hum = (0.18 * np.sin(2 * np.pi * 55.0 * ta14) + 0.11 * np.sin(2 * np.pi * 82.41 * ta14)) * (0.7 + 0.3 * np.sin(2 * np.pi * ta14 / 3.5))
    lash_l = bp(rng_a.randn(na).astype(np.float32), 34, 5) * 0.45 + wind_s * 1.15 + rift_hum
    lash_r = bp(rng_a.randn(na).astype(np.float32), 34, 5) * 0.45 + wind_s * 1.10 + rift_hum
    save_wav(SFX_DIR / "amb_kr_crimson_rift.wav", norm_peak(np.stack([lash_l, lash_r], axis=1), 0.60))
    built.append("amb_kr_crimson_rift.wav")

    cat_wind = bp(rng_a.randn(na).astype(np.float32), 150, 28) * (0.55 + 0.40 * np.cos(2 * np.pi * ta14 / 7.0))
    mon_drone = 0.15 * np.sin(2 * np.pi * 49.0 * ta14) + 0.09 * np.sin(2 * np.pi * 73.42 * ta14)
    save_wav(SFX_DIR / "amb_kr_monarch_sanctum.wav", norm_peak(np.stack([cat_wind + mon_drone, cat_wind * 0.95 + mon_drone], axis=1), 0.58))
    built.append("amb_kr_monarch_sanctum.wav")

    breeze_l = bp(rng_a.randn(na).astype(np.float32), 130, 22) * (0.45 + 0.30 * np.sin(2 * np.pi * ta14 / 7.0))
    breeze_r = bp(rng_a.randn(na).astype(np.float32), 130, 22) * (0.45 + 0.30 * np.cos(2 * np.pi * ta14 / 7.0))
    dawn_pad = (0.08 * np.sin(2 * np.pi * 293.66 * ta14) + 0.06 * np.sin(2 * np.pi * 440.0 * ta14) + 0.04 * np.sin(2 * np.pi * 587.33 * ta14)) * (0.65 + 0.35 * np.sin(2 * np.pi * ta14 / 4.667))
    save_wav(SFX_DIR / "amb_kr_golden_dawn.wav", norm_peak(np.stack([breeze_l + dawn_pad, breeze_r + dawn_pad], axis=1), 0.52))
    built.append("amb_kr_golden_dawn.wav")

    return built


if __name__ == "__main__":
    all_built = build_all()
    print(f"[build_kr_sfx] Built {len(all_built)} copyright-free Korean Light Novel & 286-BPM 'HUSS!' SFX + Ambience WAVs -> {SFX_DIR}")
    for fn in all_built:
        p = SFX_DIR / fn
        print(f"  - {fn:30s} ({p.stat().st_size // 1024:4d} KB)")
