#!/usr/bin/env python3
"""Multi-Character & 5-Act Emotional Long-Form Voice Pipeline (Ep21–Ep25 Action & Magic Movies).

    python magic_voice.py --ep 021

Features:
  1. Reads `plan.json` beats directly (guaranteeing 1-to-1 alignment with `script.txt`!) plus `ep_config.py`
     emotional act ranges (`VOICE_ACTS`) and per-beat dialogue speaker roles (` beat.get("speaker") ` or auto-detected).
  2. Splits quoted `"..."` character dialogue out of narrator prose so EVERY character speaks with a distinct voice:
       - Narrator / Hero (`narrator`, `hero`): `en-US-AndrewMultilingualNeural` (expressive youthful shonen storyteller)
       - Villain (`villain`):                  `en-US-ChristopherNeural` (`pitch="-9Hz"`, deep commanding resonance)
       - Heroine (`heroine`):                  `en-US-AriaNeural` (`pitch="+3Hz"`, fierce & warm heroine)
       - Little Sister (`sister`):             `en-US-AvaMultilingualNeural` (`pitch="+8Hz"`, tender & bright)
       - Mentor (`mentor`):                    `en-US-GuyNeural` (`pitch="-6Hz"`, weathered Sword-Saint gravitas)
       - Rival (`rival`):                      `en-US-EricNeural` (`pitch="+3Hz"`, sharp arrogant academy rival)
  3. Shapes prosody dynamically across 5 long-form cinema acts:
       - `hook` (0-5s opening):      `rate="+26%"`, `pitch="+4Hz"`, tight `0.14s` breath -> instant 2-second hook!
       - `world` (lore & stakes):    `rate="+20%"`, `pitch="+2Hz"`, `0.20s` breath
       - `crisis` (escalation/raid): `rate="+25%"`, `pitch="+3Hz"`, `0.18s` breath
       - `low` (tragic turn/resolve):`rate="+8%"`,  `pitch="-2Hz"`, `0.30s` breath -> genuine emotional weight!
       - `climax` (shonen battle!):  `rate="+29%"`, `pitch="+5Hz"`, `0.15s` breath
       - `ending` (resonant close):  `rate="+14%"`, `pitch="+1Hz"`, `0.24s` breath
  4. Broadcast studio vocal chain (80 Hz HPF -> chest warmth -> mud cut -> 3.6 kHz presence -> de-ess -> optical comp)
     + `vo_prep.py` (`faster-whisper` word alignment with `target = raw_dur + 45.0`, `speed = 1.000` zero time-crush!).
"""
from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
KOKORO_DIR = Path.home() / ".cache" / "kokoro"
SR = 24000

VOICE_BANK = {
    "narrator": ("en-US-AndrewMultilingualNeural", 0),
    "hero": ("en-US-AndrewMultilingualNeural", 4),
    "villain": ("en-US-ChristopherNeural", -9),
    "heroine": ("en-US-AriaNeural", 3),
    "sister": ("en-US-AvaMultilingualNeural", 8),
    "mentor": ("en-US-GuyNeural", -6),
    "rival": ("en-US-EricNeural", 3),
}

import hashlib

ACT_PROSODY = {
    "hook": (18, 3, 0.15),
    "world": (13, 2, 0.20),
    "crisis": (17, 3, 0.18),
    "low": (2, -2, 0.28),
    "climax": (22, 5, 0.16),
    "ending": (11, 1, 0.24),
}


def decode_to_mono_f32(path: str, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
        capture_output=True,
        check=True,
    ).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    nz = np.where(np.abs(a) > 0.007)[0]
    if len(nz):
        i0 = max(0, int(nz[0]) - int(0.020 * sr))
        i1 = min(len(a), int(nz[-1]) + int(0.048 * sr))
        a = a[i0:i1]
        f = min(int(0.012 * sr), len(a) // 4)
        if f > 2:
            a[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
            a[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    return a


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
            out.append((q, quote_role))
        pos = m.end()
    after = text[pos:].strip()
    if after:
        out.append((after, "narrator"))
    return out or [(text, "narrator")]


def infer_quote_role(beat_text: str, explicit_role: str | None) -> str:
    if explicit_role and explicit_role in VOICE_BANK:
        return explicit_role
    low = beat_text.lower()
    if any(k in low for k in ("inquisitor", "varian", "malakor", "sovereign", "zephyr", "commander", "colossus")):
        return "villain"
    if any(k in low for k in ("seraphina", "lyra", "she ", "her ")):
        return "heroine"
    if any(k in low for k in ("mira", "little sister")):
        return "sister"
    if any(k in low for k in ("elder", "rowan", "master", "saint")):
        return "mentor"
    if any(k in low for k in ("raiden", "rival", "laughed", "mocked", "sneered")):
        return "rival"
    return "hero"


def act_for_beat(idx: int, total: int, act_map: dict[str, tuple[int, int]] | None) -> str:
    if act_map:
        for act_name, (a, b) in act_map.items():
            if a <= idx <= b:
                return act_name
    if idx <= 3:
        return "hook"
    u = idx / max(1, total - 1)
    if u < 0.26:
        return "world"
    if u < 0.52:
        return "crisis"
    if u < 0.70:
        return "low"
    if u < 0.91:
        return "climax"
    return "ending"


async def synth_all_beats(beats: list[dict], act_map: dict | None) -> list[tuple[np.ndarray, float]]:
    import edge_tts

    sem = asyncio.Semaphore(2)
    tasks_spec: list[tuple[int, int, str, str, str, str, str, str, float]] = []
    n_beats = len(beats)
    beat_gaps: list[float] = []
    for b_idx, b in enumerate(beats):
        act = act_for_beat(b_idx, n_beats, act_map)
        base_rate, base_pitch, beat_gap = ACT_PROSODY[act]
        beat_gaps.append(beat_gap)
        q_role = infer_quote_role(b["text"], b.get("speaker"))
        spans = split_beat_spans(b["text"], q_role)
        for s_idx, (sub_txt, role) in enumerate(spans):
            v_name, role_pitch = VOICE_BANK[role]
            r_val = base_rate + (3 if sub_txt.endswith("!") else 0) - (4 if role in ("villain", "mentor") else 0)
            p_val = (base_pitch if role == "narrator" else 0) + role_pitch
            rate_str = f"{r_val:+d}%"
            pitch_str = f"{p_val:+d}Hz"
            inner_gap = 0.0 if s_idx == len(spans) - 1 else 0.08
            say = sub_txt.replace("\u2014", ", ").replace("--", ", ")
            if b_idx == n_beats - 1 and s_idx == len(spans) - 1 and say.endswith(":"):
                say = say[:-1] + ","
            tasks_spec.append((b_idx, s_idx, say, v_name, rate_str, pitch_str, role, act, inner_gap))

    results: list[tuple[int, np.ndarray, float]] = [None] * len(tasks_spec)  # type: ignore
    cache_dir = "/tmp/magic_voice_cache"
    os.makedirs(cache_dir, exist_ok=True)
    kokoro_box: dict = {}

    def _kokoro_span(say_txt: str, role_k: str, act_k: str) -> np.ndarray:
        if "k" not in kokoro_box:
            from kokoro_onnx import Kokoro
            kk = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
            kokoro_box["k"] = kk
            kokoro_box["styles"] = {
                "narrator": (0.50 * kk.get_voice_style("am_liam") + 0.38 * kk.get_voice_style("am_puck") + 0.12 * kk.get_voice_style("af_heart")).astype(np.float32),
                "hero": kk.get_voice_style("am_puck").astype(np.float32),
                "villain": kk.get_voice_style("am_onyx").astype(np.float32) if "am_onyx" in kk.get_voices() else kk.get_voice_style("am_adam").astype(np.float32),
                "heroine": kk.get_voice_style("af_heart").astype(np.float32),
                "sister": kk.get_voice_style("af_bella").astype(np.float32),
                "mentor": kk.get_voice_style("am_michael").astype(np.float32),
                "rival": kk.get_voice_style("am_fenrir").astype(np.float32) if "am_fenrir" in kk.get_voices() else kk.get_voice_style("am_liam").astype(np.float32),
            }
        sp_map = {"hook": 1.12, "world": 1.08, "crisis": 1.11, "low": 0.99, "climax": 1.15, "ending": 1.05}
        audio, _sr = kokoro_box["k"].create(say_txt, voice=kokoro_box["styles"].get(role_k, kokoro_box["styles"]["narrator"]), speed=sp_map[act_k], lang="en-us")
        return np.asarray(audio, dtype=np.float32)

    async def _run(k: int, spec: tuple[int, int, str, str, str, str, str, str, float]) -> None:
        b_idx, s_idx, say, v_name, rate_str, pitch_str, role_k, act_k, inner_gap = spec
        key = hashlib.md5(f"{v_name}|{rate_str}|{pitch_str}|{say}".encode("utf-8")).hexdigest()
        mp3 = os.path.join(cache_dir, f"{key}.mp3")
        arr = None
        if not (os.path.exists(mp3) and os.path.getsize(mp3) > 256):
            async with sem:
                if not (os.path.exists(mp3) and os.path.getsize(mp3) > 256):
                    tmp_mp3 = f"{mp3}.{os.getpid()}.{k}.tmp"
                    for att in range(4):
                        try:
                            comm = edge_tts.Communicate(say, voice=v_name, rate=rate_str, pitch=pitch_str)
                            await comm.save(tmp_mp3)
                            if os.path.exists(tmp_mp3) and os.path.getsize(tmp_mp3) > 256:
                                os.replace(tmp_mp3, mp3)
                                break
                        except Exception:
                            if att == 3:
                                arr = _kokoro_span(say, role_k, act_k)
                                break
                            await asyncio.sleep(1.2 * (att + 1))
        if arr is None:
            arr = decode_to_mono_f32(mp3, SR)
        results[k] = (b_idx, arr, inner_gap)
        if s_idx == 0 or v_name != VOICE_BANK["narrator"][0]:
            short_v = v_name.replace("en-US-", "").replace("Neural", "")
            print(f"[magic_voice] b{b_idx:02d}.{s_idx} {short_v:18s} rate={rate_str:4s} pitch={pitch_str:4s} | {say[:62]}", flush=True)

    await asyncio.gather(*(_run(k, sp) for k, sp in enumerate(tasks_spec)))

    by_beat: list[list[np.ndarray]] = [[] for _ in range(n_beats)]
    for b_idx, arr, inner_gap in results:
        by_beat[b_idx].append(arr)
        if inner_gap > 0:
            by_beat[b_idx].append(np.zeros(int(inner_gap * SR), dtype=np.float32))
    return [(np.concatenate(parts), beat_gaps[i]) for i, parts in enumerate(by_beat)]


def synth_kokoro_fallback(beats: list[dict], act_map: dict | None) -> list[tuple[np.ndarray, float]]:
    from kokoro_onnx import Kokoro

    k = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
    styles = {
        "narrator": (0.50 * k.get_voice_style("am_liam") + 0.38 * k.get_voice_style("am_puck") + 0.12 * k.get_voice_style("af_heart")).astype(np.float32),
        "hero": k.get_voice_style("am_puck").astype(np.float32),
        "villain": k.get_voice_style("am_onyx").astype(np.float32) if "am_onyx" in k.get_voices() else k.get_voice_style("am_adam").astype(np.float32),
        "heroine": k.get_voice_style("af_heart").astype(np.float32),
        "sister": k.get_voice_style("af_bella").astype(np.float32),
        "mentor": k.get_voice_style("am_michael").astype(np.float32),
        "rival": k.get_voice_style("am_fenrir").astype(np.float32) if "am_fenrir" in k.get_voices() else k.get_voice_style("am_liam").astype(np.float32),
    }
    out: list[tuple[np.ndarray, float]] = []
    n_beats = len(beats)
    for b_idx, b in enumerate(beats):
        act = act_for_beat(b_idx, n_beats, act_map)
        sp_map = {"hook": 1.09, "world": 1.03, "crisis": 1.07, "low": 0.96, "climax": 1.11, "ending": 1.01}
        _, _, beat_gap = ACT_PROSODY[act]
        q_role = infer_quote_role(b["text"], b.get("speaker"))
        spans = split_beat_spans(b["text"], q_role)
        parts: list[np.ndarray] = []
        for s_idx, (sub_txt, role) in enumerate(spans):
            audio, sr = k.create(sub_txt.replace("\u2014", ", "), voice=styles.get(role, styles["narrator"]), speed=sp_map[act], lang="en-us")
            parts.append(np.asarray(audio, dtype=np.float32))
            if s_idx < len(spans) - 1:
                parts.append(np.zeros(int(0.08 * sr), dtype=np.float32))
        out.append((np.concatenate(parts), beat_gap))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True, help="Episode number e.g. 021")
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

    used_engine = "edge_tts Multi-Character 5-Act Neural Cast"
    try:
        beat_takes = asyncio.run(synth_all_beats(beats, act_map))
    except Exception as exc:
        print(f"[magic_voice] edge_tts unavailable ({exc}); using multi-voice Kokoro fallback...", flush=True)
        used_engine = "Kokoro-82M Multi-Character Cast"
        beat_takes = synth_kokoro_fallback(beats, act_map)

    # Per-beat pause tidying + O(N) per-beat PocketSphinx word alignment (~1.5s total, zero cross-beat drift!)
    align = N.aligner()
    lead = 0.04
    chunks: list[np.ndarray] = [np.zeros(int(lead * SR), dtype=np.float32)]
    all_words: list[str] = []
    all_times: list[list[float]] = []
    pos = lead
    unaligned = 0

    for b_idx, (b, (b_arr, beat_gap)) in enumerate(zip(beats, beat_takes)):
        b_clean = N.tidy(b_arr, SR, max_pause=0.28)
        fade = min(int(0.006 * SR), len(b_clean) // 4)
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
        gap_s = beat_gap if b_idx < len(beats) - 1 else 0.35
        chunks.append(np.zeros(int(gap_s * SR), dtype=np.float32))
        pos += b_dur + gap_s

    for i in range(1, len(all_times)):
        all_times[i][0] = max(all_times[i][0], round(all_times[i - 1][0] + 0.034, 3))
        all_times[i][1] = max(all_times[i][1], round(all_times[i][0] + 0.020, 3))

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

    af = (
        "highpass=f=80,"
        "equalizer=f=165:t=q:w=1.1:g=1.8,"
        "equalizer=f=310:t=q:w=1.2:g=-2.0,"
        "equalizer=f=3600:t=q:w=1.15:g=2.4,"
        "equalizer=f=6800:t=q:w=2.0:g=-1.5,"
        "equalizer=f=10500:t=q:w=1.0:g=1.4,"
        "acompressor=threshold=-20dB:ratio=2.4:attack=8:release=110:makeup=2.0,"
        "alimiter=limit=0.93"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dry_wav), "-af", af, "-ar", "48000", "-ac", "1", str(vo_wav)], check=True)
    subprocess.run(["cp", "-f", str(vo_wav), str(raw_wav)], check=True)

    (clip_dir / "timings.json").write_text(
        json.dumps({"words": all_words, "times": all_times, "duration": total_dur}),
        encoding="utf-8",
    )
    print(
        f"[magic_voice] Aligned {len(all_words)} words across {len(beats)} beats (unaligned={unaligned}) -> "
        f"final runtime {total_dur:.2f}s ({total_dur/60:.2f} min) via {used_engine}",
        flush=True,
    )


if __name__ == "__main__":
    main()
