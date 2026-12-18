#!/usr/bin/env python3
"""Natural, Emotional Local Human Multi-Character Voice Acting Pipeline (Ep26+ Benchmark).

    /path/to/.venv/bin/python kr_human_voice.py --ep 026

Why this sounds genuinely human & emotional (zero robotic/chipmunk TTS):
  1. Powered 100% locally by Kokoro-82M v1.0 (`kokoro-onnx`, StyleTTS2 adversarial human prosody)
     across 54 studio voice embeddings — ZERO `asetrate` pitch-warping and ZERO +22% sped-up cloud TTS.
  2. Natural human speaking speeds (`0.89x - 1.04x`) with dynamic per-act StyleTTS2 emotion vector morphing:
       - `hook` (0-5s):     `0.62*am_liam + 0.38*am_fenrir`, `speed=1.02` (gritty martial focus on "Huss! Huss! Huss!")
       - `world` (Act 1):   `0.70*am_liam + 0.20*am_michael + 0.10*af_heart`, `speed=0.98` (warm human storyteller)
       - `crisis` (Act 2):  `0.64*am_liam + 0.36*am_fenrir`, `speed=1.03` (urgent raid tension)
       - `low` (Act 3):     `0.70*am_liam + 0.30*af_heart`, `speed=0.91` + soft human breath cues (raw vulnerability)
       - `climax` (Act 4):  `0.56*am_liam + 0.44*am_fenrir`, `speed=1.04` (commanding Sovereign conviction)
       - `ending` (Act 5):  `0.72*am_liam + 0.18*am_michael + 0.10*af_heart`, `speed=0.95` (earned golden-dawn peace)
  3. 8 Distinct Character Voices (`narrator`, `hero`, `heroine`, `rival`, `mentor`, `ally`, `mage_ally`, `villain`, `system`).
  4. Sentence-by-sentence human phrasing + subtle diaphragmatic breath inhalations + O(N) per-beat PocketSphinx
     word alignment (`timings.json`) + warm studio condenser EQ/optical compression -> `audio/vo.wav` (48 kHz).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
KOKORO_DIR = Path.home() / ".cache" / "kokoro"
SR = 24000

ACT_CFG = {
    # act_name: (base_speed, inter_beat_gap_sec, intra_sentence_gap_sec)
    "hook": (1.02, 0.16, 0.09),
    "world": (0.98, 0.24, 0.12),
    "crisis": (1.03, 0.19, 0.10),
    "low": (0.91, 0.34, 0.18),
    "climax": (1.04, 0.18, 0.10),
    "ending": (0.95, 0.28, 0.15),
}


def make_soft_breath(sr: int = SR, dur: float = 0.13, gain: float = 0.032, seed: int = 7) -> np.ndarray:
    """Subtle, natural human inhalation breath before vulnerable or dramatic lines (never harsh)."""
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float32) / sr
    rng = np.random.RandomState(seed)
    noise = rng.randn(n).astype(np.float32)
    # Smooth bandpass ~500-2400 Hz vocal tract breath resonance
    k_lo = np.ones(42, dtype=np.float32) / 42.0
    k_hi = np.ones(9, dtype=np.float32) / 9.0
    tract = np.convolve(noise - np.convolve(noise, k_lo, mode="same"), k_hi, mode="same")
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.6
    return (tract * env * gain).astype(np.float32)


def trim_chunk(a: np.ndarray, sr: int = SR) -> np.ndarray:
    nz = np.where(np.abs(a) > 0.008)[0]
    if not len(nz):
        return a
    i0 = max(0, int(nz[0]) - int(0.018 * sr))
    i1 = min(len(a), int(nz[-1]) + int(0.045 * sr))
    out = a[i0:i1].copy()
    f = min(int(0.010 * sr), len(out) // 4)
    if f > 2:
        out[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
        out[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    return out


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'\u201c\[])", text)
    return [p.strip() for p in parts if p.strip()]


def split_beat_spans(text: str, quote_role: str) -> list[tuple[str, str]]:
    """Split a beat line into [(sub_text, role), ...] separating narrator prose from quoted dialogue."""
    out: list[tuple[str, str]] = []
    pos = 0
    for m in re.finditer(r'"([^"]+)"', text):
        before = text[pos:m.start()].strip()
        if before:
            out.append((before, "narrator"))
        q = m.group(1).strip()
        if q:
            r = "system" if q.lstrip().startswith("[") or "CONSTELLATION" in q.upper() and "ERROR" in q.upper() else quote_role
            out.append((q, r))
        pos = m.end()
    after = text[pos:].strip()
    if after:
        out.append((after, "narrator"))
    return out or [(text, "narrator")]


def infer_quote_role(beat_text: str, explicit_role: str | None) -> str:
    valid = {"narrator", "hero", "heroine", "rival", "mentor", "ally", "mage_ally", "villain", "system"}
    if explicit_role and explicit_role in valid:
        return explicit_role
    low = beat_text.lower()
    if "[system]" in low or "notification" in low or "hidden piece" in low:
        return "system"
    if any(k in low for k in ("vaelkor", "monarch", "kaelos", "dread knight", "abyss")):
        return "villain"
    if any(k in low for k in ("seo-yeon", "saintess", "she whispered", "she cried", "she smiled")):
        return "heroine"
    if any(k in low for k in ("tae-min", "sun apostle", "sneered", "scoffed", "laughed")):
        return "rival"
    if any(k in low for k in ("guildmaster", "kang", "commander")):
        return "mentor"
    if any(k in low for k in ("yu-na", "arch-mage", "star weaver")):
        return "mage_ally"
    if any(k in low for k in ("jin-woo", "lancer")):
        return "ally"
    return "hero"


def act_for_beat(idx: int, total: int, act_map: dict[str, tuple[int, int]] | None) -> str:
    if act_map:
        for act_name, (a, b) in act_map.items():
            if a <= idx <= b:
                return act_name
    if idx <= 3:
        return "hook"
    u = idx / max(1, total - 1)
    if u < 0.27:
        return "world"
    if u < 0.50:
        return "crisis"
    if u < 0.66:
        return "low"
    if u < 0.90:
        return "climax"
    return "ending"


def build_style_bank(k) -> dict:
    avail = set(k.get_voices())

    def vs(name: str, fallback: str = "am_liam") -> np.ndarray:
        return k.get_voice_style(name if name in avail else fallback).astype(np.float32)

    liam = vs("am_liam")
    fenrir = vs("am_fenrir", "am_onyx")
    michael = vs("am_michael", "am_adam")
    heart = vs("af_heart")
    bella = vs("af_bella", "af_heart")
    eric = vs("am_eric", "am_puck")
    puck = vs("am_puck", "am_liam")
    george = vs("bm_george", "am_michael")
    adam = vs("am_adam", "am_liam")
    echo = vs("am_echo", "am_liam")
    kore = vs("af_kore", "af_sarah")
    nova = vs("af_nova", "af_bella")
    onyx = vs("am_onyx", "am_fenrir")
    lewis = vs("bm_lewis", "am_michael")
    nicole = vs("af_nicole", "af_kore")
    emma = vs("bf_emma", "af_heart")

    return {
        "narrator_by_act": {
            "hook": (0.62 * liam + 0.38 * fenrir).astype(np.float32),
            "world": (0.70 * liam + 0.20 * michael + 0.10 * heart).astype(np.float32),
            "crisis": (0.64 * liam + 0.36 * fenrir).astype(np.float32),
            "low": (0.70 * liam + 0.30 * heart).astype(np.float32),
            "climax": (0.56 * liam + 0.44 * fenrir).astype(np.float32),
            "ending": (0.72 * liam + 0.18 * michael + 0.10 * heart).astype(np.float32),
        },
        "hero_by_act": {
            "hook": (0.58 * liam + 0.42 * fenrir).astype(np.float32),
            "world": (0.68 * liam + 0.22 * michael + 0.10 * heart).astype(np.float32),
            "crisis": (0.60 * liam + 0.40 * fenrir).astype(np.float32),
            "low": (0.68 * liam + 0.32 * heart).astype(np.float32),
            "climax": (0.50 * liam + 0.50 * fenrir).astype(np.float32),
            "ending": (0.70 * liam + 0.20 * michael + 0.10 * heart).astype(np.float32),
        },
        "roles": {
            "heroine": (0.72 * heart + 0.28 * bella).astype(np.float32),
            "rival": (0.66 * eric + 0.34 * puck).astype(np.float32),
            "mentor": (0.65 * george + 0.35 * michael).astype(np.float32),
            "ally": (0.68 * adam + 0.32 * echo).astype(np.float32),
            "mage_ally": (0.74 * kore + 0.26 * nova).astype(np.float32),
            "villain": (0.74 * onyx + 0.26 * lewis).astype(np.float32),
            "system": (0.65 * nicole + 0.35 * emma).astype(np.float32),
        },
        "role_speed_offset": {
            "narrator": 0.00,
            "hero": 0.00,
            "heroine": -0.02,
            "rival": +0.03,
            "mentor": -0.05,
            "ally": +0.01,
            "mage_ally": 0.00,
            "villain": -0.09,
            "system": -0.02,
        },
    }


def clean_for_tts(s: str) -> str:
    say = s.replace("\u2014", ", ").replace("--", ", ").replace("...", ", ")
    say = re.sub(r"\[SYSTEM\]", "System,", say, flags=re.IGNORECASE)
    say = say.replace("[", "").replace("]", "")
    return say.strip()


def synth_all_beats_kokoro(beats: list[dict], act_map: dict | None) -> list[tuple[np.ndarray, float]]:
    from kokoro_onnx import Kokoro

    k = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
    bank = build_style_bank(k)
    n_beats = len(beats)
    out: list[tuple[np.ndarray, float]] = []

    for b_idx, b in enumerate(beats):
        act = act_for_beat(b_idx, n_beats, act_map)
        base_spd, beat_gap, intra_gap = ACT_CFG[act]
        q_role = infer_quote_role(b["text"], b.get("speaker"))
        spans = split_beat_spans(b["text"], q_role)
        beat_parts: list[np.ndarray] = []

        # Subtle soft breath inhalation at the start of emotional low-point beats or resolute turns
        if act == "low" and b_idx % 2 == 0:
            beat_parts.append(make_soft_breath(SR, dur=0.13, gain=0.028, seed=100 + b_idx))
            beat_parts.append(np.zeros(int(0.04 * SR), dtype=np.float32))

        for s_idx, (sub_txt, role) in enumerate(spans):
            if role == "narrator":
                style_vec = bank["narrator_by_act"][act]
            elif role == "hero":
                style_vec = bank["hero_by_act"][act]
            else:
                style_vec = bank["roles"][role]

            role_off = bank["role_speed_offset"].get(role, 0.0)
            sents = split_sentences(sub_txt)
            for j_idx, sent in enumerate(sents):
                spd = base_spd + role_off
                if sent.endswith("!") and act in ("hook", "crisis", "climax"):
                    spd += 0.02
                elif "..." in sent or act == "low":
                    spd -= 0.02
                spd = float(np.clip(spd, 0.86, 1.07))

                say = clean_for_tts(sent)
                if not say:
                    continue
                audio, sr_k = k.create(say, voice=style_vec, speed=spd, lang="en-us")
                arr = trim_chunk(np.asarray(audio, dtype=np.float32), sr_k)

                # Villain chest resonance subtly thickens Vaelkor / Kaelos without robotic pitch warp
                if role == "villain" and len(arr) > 32:
                    low_body = np.convolve(arr, np.ones(28, dtype=np.float32) / 28.0, mode="same")
                    arr = np.clip(arr + 0.24 * low_body, -0.98, 0.98).astype(np.float32)

                beat_parts.append(arr)
                if j_idx < len(sents) - 1:
                    # Short crisp cadence between consecutive "Huss! Huss! Huss!" tokens
                    g_s = 0.06 if sent.lower().strip("!") == "huss" else intra_gap
                    beat_parts.append(np.zeros(int(g_s * SR), dtype=np.float32))

            if s_idx < len(spans) - 1:
                beat_parts.append(np.zeros(int(0.12 * SR), dtype=np.float32))

        joined = np.concatenate(beat_parts) if beat_parts else np.zeros(int(0.2 * SR), dtype=np.float32)
        out.append((joined, beat_gap))
        roles_str = "+".join(dict.fromkeys(r for _, r in spans))
        print(
            f"[kr_human_voice] b{b_idx:02d} [{act:6s}] roles={roles_str:16s} dur={len(joined)/SR:4.2f}s | {b['text'][:66]}",
            flush=True,
        )
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True, help="Episode number e.g. 026")
    args = ap.parse_args()

    sys.path.insert(0, str(ENGINE / "audio_tools"))
    import narrate as N  # noqa: E402

    ep_dir = STUDIO / "townvid" / "episodes" / args.ep
    cs = importlib.util.spec_from_file_location("ep_config", str(ep_dir / "ep_config.py"))
    cfg = importlib.util.module_from_spec(cs)
    cs.loader.exec_module(cfg)

    clip_dir = ENGINE / "bounce" / "clips" / cfg.CLIP
    plan = json.loads((clip_dir / "plan.json").read_text(encoding="utf-8"))
    beats = plan["beats"]
    act_map = getattr(cfg, "VOICE_ACTS", None)

    beat_takes = synth_all_beats_kokoro(beats, act_map)

    align = N.aligner()
    lead = 0.05
    chunks: list[np.ndarray] = [np.zeros(int(lead * SR), dtype=np.float32)]
    all_words: list[str] = []
    all_times: list[list[float]] = []
    pos = lead
    unaligned = 0

    for b_idx, (b, (b_arr, beat_gap)) in enumerate(zip(beats, beat_takes)):
        b_clean = N.tidy(b_arr, SR, max_pause=0.34)
        fade = min(int(0.008 * SR), len(b_clean) // 4)
        if fade > 2:
            b_clean[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
            b_clean[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
        b_dur = len(b_clean) / float(SR)
        b_toks = b["text"].split()
        raw_T = align(b_clean, b_toks)
        unaligned += sum(1 for x in raw_T if x is None)
        filled_T = N.fill(raw_T, b_toks, b_dur)
        for tok, (s0, e0) in zip(b_toks, filled_T):
            all_words.append(tok)
            all_times.append([round(pos + s0, 3), round(pos + e0, 3)])
        chunks.append(b_clean)
        gap_s = beat_gap if b_idx < len(beats) - 1 else 0.45
        chunks.append(np.zeros(int(gap_s * SR), dtype=np.float32))
        pos += b_dur + gap_s

    for i in range(1, len(all_times)):
        all_times[i][0] = max(all_times[i][0], round(all_times[i - 1][0] + 0.034, 3))
        all_times[i][1] = max(all_times[i][1], round(all_times[i][0] + 0.022, 3))

    script_words = (clip_dir / "script.txt").read_text(encoding="utf-8").split()
    if all_words != script_words:
        raise RuntimeError(f"Word mismatch between plan ({len(all_words)}) and script.txt ({len(script_words)})")

    raw = np.concatenate(chunks)
    total_dur = round(len(raw) / float(SR), 3)
    aud_dir = clip_dir / "audio"
    aud_dir.mkdir(parents=True, exist_ok=True)
    dry_wav = aud_dir / "vo_dry.wav"
    raw_wav = aud_dir / "vo_raw.wav"
    vo_wav = aud_dir / "vo.wav"
    sf.write(str(dry_wav), raw, SR)

    # Warm human studio condenser chain — ZERO pitch/tempo warp (`asetrate` strictly forbidden!)
    af = (
        "highpass=f=75,"
        "equalizer=f=155:t=q:w=1.1:g=1.6,"
        "equalizer=f=310:t=q:w=1.2:g=-1.8,"
        "equalizer=f=3300:t=q:w=1.2:g=2.0,"
        "equalizer=f=6900:t=q:w=2.0:g=-1.4,"
        "equalizer=f=10500:t=q:w=1.0:g=1.2,"
        "acompressor=threshold=-20dB:ratio=2.2:attack=10:release=125:makeup=1.8,"
        "alimiter=limit=0.93"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dry_wav), "-af", af, "-ar", "48000", "-ac", "1", str(vo_wav)], check=True)
    subprocess.run(["cp", "-f", str(vo_wav), str(raw_wav)], check=True)

    (clip_dir / "timings.json").write_text(
        json.dumps({"words": all_words, "times": all_times, "duration": total_dur}),
        encoding="utf-8",
    )
    print(
        f"[kr_human_voice] Aligned {len(all_words)} words across {len(beats)} beats (unaligned={unaligned}) -> "
        f"final runtime {total_dur:.2f}s ({total_dur/60:.2f} min) via Local Kokoro-82M v1.0 StyleTTS2 Human Cast",
        flush=True,
    )


if __name__ == "__main__":
    main()
