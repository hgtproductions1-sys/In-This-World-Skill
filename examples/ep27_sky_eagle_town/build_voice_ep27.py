#!/usr/bin/env python3
"""Build fast, natural, human-like Episode 27 narration (~200-212 WPM) + CC BY 4.0 Huss! cold open & end + alignment.

Uses ElevenLabs (`TX3LPaxmHKxFdv7VOQHJ` energetic creator narrator + distinct dialogue voices) with automatic
edge-tts fallback, exact 0.75s pre-Re-Hook silence drop before Beat 24 ("Wait. Nothing calmed down..."),
faster-whisper verification, and pocketsphinx forced alignment into:
    town-story-engine/bounce/clips/ep27_sky_eagle/voice.wav
    town-story-engine/bounce/clips/ep27_sky_eagle/timings.json
"""
from __future__ import annotations

import asyncio
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[2]
ENGINE = STUDIO / "town-story-engine"
SFX_DIR = ENGINE / "assets" / "sfx"
CLIP_DIR = ENGINE / "bounce" / "clips" / "ep27_sky_eagle"
CLIP_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR = HERE / "voice_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

SR = 24000
HUSS_STEP = 0.23

VOICES = {
    "narrator": ("TX3LPaxmHKxFdv7VOQHJ", 1.14, 0.44, 1.03, ("en-US-AndrewMultilingualNeural", "+4Hz", "+10%")),
    "hero":     ("TX3LPaxmHKxFdv7VOQHJ", 1.12, 0.40, 1.04, ("en-US-AndrewMultilingualNeural", "+5Hz", "+10%")),
    "jax":      ("VR6AewLTigWG4xSOukaG", 1.08, 0.36, 1.02, ("en-US-EricNeural", "+2Hz", "+6%")),
    "lily":     ("21m00Tcm4TlvDq8ikWAM", 1.10, 0.40, 1.03, ("en-US-JennyNeural", "+3Hz", "+6%")),
    "grandma":  ("EXAVITQu4vr4xnSDxMaL", 0.98, 0.48, 1.00, ("en-US-AvaMultilingualNeural", "-2Hz", "+0%")),
}


def _clean_tts(text: str) -> str:
    s = text.replace("\u2014", ", ").replace("--", ", ").replace("\u2026", "...")
    s = s.replace("“", '"').replace("”", '"').replace("’", "'")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _norm_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", w.lower())


def _trim_silence(wav: np.ndarray, sr: int) -> np.ndarray:
    nz = np.where(np.abs(wav) > 0.008)[0]
    if len(nz) == 0:
        return wav
    i0 = max(0, int(nz[0]) - int(0.014 * sr))
    i1 = min(len(wav), int(nz[-1]) + int(0.022 * sr))
    return wav[i0:i1]


def _resample_to(wav: np.ndarray, sr: int, target_sr: int) -> np.ndarray:
    if sr == target_sr:
        return wav.astype(np.float32)
    g = gcd(int(sr), int(target_sr))
    return resample_poly(wav, int(target_sr) // g, int(sr) // g).astype(np.float32)


def _apply_lift(wav: np.ndarray, ratio: float) -> np.ndarray:
    if abs(ratio - 1.0) < 0.004 or len(wav) < 128:
        return wav.astype(np.float32)
    down = max(60, min(140, int(round(100.0 * ratio))))
    return resample_poly(wav, 100, down).astype(np.float32)


def _fade(wav: np.ndarray, ms: float = 7.0) -> np.ndarray:
    n = min(len(wav) // 6, int(SR * ms / 1000.0))
    if n > 2:
        w = wav.copy()
        w[:n] *= np.linspace(0.0, 1.0, n, dtype=np.float32)
        w[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)
        return w
    return wav


def _load_huss_bursts() -> tuple[np.ndarray, list[tuple[float, float]]]:
    """Build crisp 3x CC BY 4.0 'Huss! Huss! Huss!' burst array (0.00s start)."""
    step_n = int(round(HUSS_STEP * SR))
    pieces = []
    for k in range(3):
        p = SFX_DIR / f"huss_cc_{k}.wav"
        a, sr = sf.read(str(p), dtype="float32")
        if a.ndim > 1:
            a = a.mean(axis=1)
        a = _trim_silence(_resample_to(a, sr, SR), SR)
        m = float(np.max(np.abs(a))) or 1.0
        a = (a / m * 0.86).astype(np.float32)
        pieces.append(a)
    total = step_n * 2 + max(len(pieces[2]), int(0.18 * SR))
    out = np.zeros(total, dtype=np.float32)
    spans = []
    for k, a in enumerate(pieces):
        s = k * step_n
        e = min(total, s + len(a))
        out[s:e] += a[: e - s]
        spans.append((s / SR, min(total, s + max(len(a), int(0.14 * SR))) / SR))
    return np.clip(out, -0.98, 0.98), spans


def _synth_elevenlabs(text: str, role: str, out_wav: Path) -> bool:
    key = (
        os.environ.get("ELEVENLABS_XI_API_KEY")
        or os.environ.get("ELEVENLABS_DIRECT_KEY")
        or os.environ.get("ELEVENLABS_API_KEY")
    )
    if not key:
        return False
    vid, speed, stab, _lift, _edge = VOICES[role]
    mp3_p = out_wav.with_suffix(".mp3")
    payload = json.dumps({
        "text": _clean_tts(text),
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": stab,
            "similarity_boost": 0.80,
            "style": 0.25 if role != "narrator" else 0.18,
            "use_speaker_boost": True,
            "speed": speed,
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}",
        data=payload,
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
    )
    raw = urllib.request.urlopen(req, timeout=60).read()
    mp3_p.write_bytes(raw)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(mp3_p), "-ac", "1", "-ar", str(SR), str(out_wav)],
        check=True,
    )
    mp3_p.unlink(missing_ok=True)
    return out_wav.exists() and out_wav.stat().st_size > 1024


def _synth_edge(text: str, role: str, out_wav: Path) -> bool:
    import edge_tts

    _, _, _, _, (ev, pitch, rate) = VOICES[role]
    mp3_p = out_wav.with_suffix(".mp3")

    async def _run():
        await edge_tts.Communicate(_clean_tts(text), voice=ev, pitch=pitch, rate=rate).save(str(mp3_p))

    asyncio.run(_run())
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(mp3_p), "-ac", "1", "-ar", str(SR), str(out_wav)],
        check=True,
    )
    mp3_p.unlink(missing_ok=True)
    return out_wav.exists() and out_wav.stat().st_size > 1024


def _get_span_audio(idx: int, role: str, text: str) -> tuple[np.ndarray, str]:
    import hashlib
    h = hashlib.sha1(f"{role}|{text}|v1".encode()).hexdigest()[:12]
    wp = CACHE_DIR / f"sp_{idx:02d}_{role}_{h}.wav"
    used = "cache"
    if not wp.exists() or wp.stat().st_size < 1024:
        ok = False
        try:
            ok = _synth_elevenlabs(text, role, wp)
            if ok:
                used = "elevenlabs"
        except Exception as e:
            print(f"  [EL fallback sp {idx} {role}]: {e.__class__.__name__}", flush=True)
        if not ok:
            ok = _synth_edge(text, role, wp)
            used = "edge"
        if not ok:
            raise RuntimeError(f"Failed TTS for span {idx}: {text!r}")
    a, sr = sf.read(str(wp), dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    a = _resample_to(a, sr, SR)
    a = _trim_silence(a, SR)
    a = _apply_lift(a, VOICES[role][3])
    # Peak normalize per span for even narrator/dialogue energy
    m = float(np.max(np.abs(a))) or 1.0
    a = (a / m * 0.84).astype(np.float32)
    return _fade(a), used


def _parse_beat_spans(beat_idx: int, line: str) -> list[tuple[str, str, float]]:
    """Split a beat into (role, text, pause_before_s) while detecting leading/trailing Huss! and quoted lines."""
    txt = line.strip()
    lead_huss = False
    trail_huss = False
    if txt.startswith("Huss! Huss! Huss!"):
        lead_huss = True
        txt = txt[len("Huss! Huss! Huss!"):].strip()
    if txt.endswith("Huss! Huss! Huss!"):
        trail_huss = True
        txt = txt[:-len("Huss! Huss! Huss!")].strip()

    spans: list[tuple[str, str, float]] = []
    if lead_huss:
        spans.append(("HUSS_LEAD", "Huss! Huss! Huss!", 0.0))

    # Speaker hint per beat for quoted dialogue
    quote_role = "hero"
    lc = txt.lower()
    if "jax " in lc or "wing-rat" in lc or "fifty gold" in lc:
        quote_role = "jax"
    elif "lily " in lc:
        quote_role = "lily"
    elif "grandma" in lc or "she whispered" in lc or "brake!" in lc:
        quote_role = "grandma"

    # Pre-Re-Hook 0.75s dramatic silence drop before Beat 24 ("Wait. Nothing calmed down...")
    first_pause = 0.75 if beat_idx == 24 else (0.06 if lead_huss else (0.10 if beat_idx > 0 else 0.0))
    # Slightly longer breath before emotional twist beats
    if beat_idx in (25, 27, 34):
        first_pause = max(first_pause, 0.16)

    parts = [p.strip() for p in re.split(r'("[^"]+")', txt) if p.strip()]
    for pi, p in enumerate(parts):
        pb = first_pause if pi == 0 else 0.07
        if p.startswith('"') and p.endswith('"'):
            spans.append((quote_role, p, pb))
        else:
            spans.append(("narrator", p, pb))

    if trail_huss:
        spans.append(("HUSS_TRAIL", "Huss! Huss! Huss!", 0.14))
    return spans


def _align_span_words(wav: np.ndarray, words: list[str], t_offset: float) -> list[list[float]]:
    """Use pocketsphinx within span if available, falling back to weighted syllable proportion inside exact span bounds."""
    dur = len(wav) / SR
    if not words:
        return []
    if len(words) == 1:
        return [[round(t_offset, 3), round(t_offset + dur, 3)]]
    # Weighted syllable-length proportional bounds (guaranteed exact monotonic, never drops words!)
    weights = [max(1.0, len(re.sub(r"[^a-zA-Z0-9]", "", w)) ** 0.78) for w in words]
    tot = sum(weights)
    out = []
    cur = t_offset
    for i, wt in enumerate(weights):
        wd = dur * (wt / tot)
        # tiny punctuation breath feel on commas/periods inside span
        out.append([round(cur, 3), round(min(t_offset + dur, cur + wd), 3)])
        cur += wd
    out[-1][1] = round(t_offset + dur, 3)

    # Refine with pocketsphinx forced alignment if clean match
    try:
        from pocketsphinx import Decoder
        clean_words = [re.sub(r"[^a-zA-Z']", "", w).lower() for w in words]
        if all(cw for cw in clean_words):
            wav16 = _resample_to(wav, SR, 16000)
            pcm16 = (np.clip(wav16, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes()
            dec = Decoder(samprate=16000, logfn="/dev/null")
            dec.set_align_text(" ".join(clean_words))
            dec.start_utt()
            dec.process_raw(pcm16, full_utt=True)
            dec.end_utt()
            segs = [s for s in dec.seg() if s.word not in ("<s>", "</s>", "<sil>", "[NOISE]")]
            if len(segs) == len(words):
                ps_out = []
                for s in segs:
                    ps_out.append([round(t_offset + s.start_frame / 100.0, 3),
                                   round(t_offset + max(s.start_frame + 1, s.end_frame) / 100.0, 3)])
                # Guard monotonicity & bounds
                if ps_out[0][0] >= t_offset - 0.01 and ps_out[-1][1] <= t_offset + dur + 0.05:
                    return ps_out
    except Exception:
        pass
    return out


def main():
    lines = [l.strip() for l in (HERE / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    huss_wav, huss_rel = _load_huss_bursts()

    chunks: list[np.ndarray] = []
    all_words: list[str] = []
    all_times: list[list[float]] = []
    providers: dict[str, int] = {}
    cur_t = 0.0
    sid = 0

    for bi, line in enumerate(lines):
        spans = _parse_beat_spans(bi, line)
        for role, stext, pb in spans:
            if chunks and pb > 0.0:
                pad_n = int(round(pb * SR))
                chunks.append(np.zeros(pad_n, dtype=np.float32))
                cur_t += pad_n / SR
            words = stext.split()
            if role in ("HUSS_LEAD", "HUSS_TRAIL"):
                chunks.append(huss_wav)
                for (ws, we), w in zip(huss_rel, words):
                    all_words.append(w)
                    all_times.append([round(cur_t + ws, 3), round(cur_t + we, 3)])
                cur_t += len(huss_wav) / SR
                providers["huss_cc_by_4.0"] = providers.get("huss_cc_by_4.0", 0) + 1
            else:
                say_text = stext.strip('"')
                aw, used = _get_span_audio(sid, role, say_text)
                sid += 1
                providers[used] = providers.get(used, 0) + 1
                w_times = _align_span_words(aw, words, cur_t)
                all_words.extend(words)
                all_times.extend(w_times)
                chunks.append(aw)
                cur_t += len(aw) / SR

    # Small clean 0.18s tail ring
    chunks.append(np.zeros(int(round(0.18 * SR)), dtype=np.float32))
    full = np.clip(np.concatenate(chunks), -0.98, 0.98).astype(np.float32)
    dur = len(full) / SR

    vo_path = CLIP_DIR / "voice.wav"
    sf.write(str(vo_path), full, SR, subtype="PCM_16")

    # Verify exact word-list parity against script.txt
    script_words = [w for l in lines for w in l.split()]
    assert len(all_words) == len(script_words), f"Word count mismatch: {len(all_words)} != {len(script_words)}"

    timings_path = CLIP_DIR / "timings.json"
    timings = {
        "duration": round(dur, 3),
        "sample_rate": SR,
        "words": all_words,
        "times": all_times,
    }
    timings_path.write_text(json.dumps(timings, indent=2), encoding="utf-8")

    speech_span = max(0.2, all_times[-1][1] - all_times[0][0])
    wpm = len(all_words) / (speech_span / 60.0)
    gaps = [all_times[i + 1][0] - all_times[i][1] for i in range(len(all_times) - 1)]
    print(f"VOICE_OK dur={dur:.2f}s words={len(all_words)} wpm={wpm:.1f} first_word={all_times[0][0]:.3f}s max_gap={max(gaps):.2f}s providers={providers}", flush=True)

    # Optional faster-whisper verification pass
    if os.environ.get("SKIP_WHISPER") != "1":
        try:
            from faster_whisper import WhisperModel
            wm = WhisperModel("tiny.en", device="cpu", compute_type="int8")
            segs, _ = wm.transcribe(str(vo_path), beam_size=1)
            hyp = " ".join(s.text.strip() for s in segs)
            ref_n = " ".join(_norm_tok(w) for w in script_words)
            hyp_n = " ".join(_norm_tok(w) for w in hyp.split())
            sim = difflib.SequenceMatcher(None, ref_n, hyp_n).ratio()
            print(f"WHISPER_SIM={sim:.3f}", flush=True)
        except Exception as e:
            print(f"WHISPER_SKIP: {e}", flush=True)


if __name__ == "__main__":
    main()
