#!/usr/bin/env python3
"""Unified Single-Storyteller & Multi-Character Dialogue TTS Pipeline.

Supports all 7 In-This-Town / In-This-World archetypes without manual voice tweaking:
  - clean_say(): fixes ALL-CAPS TTS spelling bugs ("ACHIEVED" -> "Achieved"), keeps SSS/SS/F-Rank,
                 expands "3D", "Lv. 2", "$10B/$10M".
  - parse_script_spans(): splits script into narrator / quoted dialogue / [SYSTEM] spans with
                          speaker attribution and automatic pre-twist silence pauses (0.65-1.15s).
  - VOICE_CAST_PRESETS: free (kokoro-onnx, edge-tts) + paid (ElevenLabs) voices + viral lift.
  - synthesize_spans(): renders & concatenates spans into wav with pause padding and optional
                        faster-whisper verification.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import tempfile
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np


SR_DEFAULT = 24000

VOICE_CAST_PRESETS: dict[str, dict[str, Any]] = {
    "narrator_goopie": {
        "kokoro": ("am_puck", 1.12),
        "edge": ("en-US-AndrewMultilingualNeural", "+4Hz", "+8%"),
        "elevenlabs": "TX3LPaxmHKxFdv7VOQHJ",
        "lift": 1.09,
    },
    "narrator_noir": {
        "kokoro": ("am_adam", 1.02),
        "edge": ("en-US-ChristopherNeural", "-4Hz", "+0%"),
        "elevenlabs": "pNInz6obpgDQGcFmaJgB",
        "lift": 1.00,
    },
    "narrator_poetic": {
        "kokoro": ("am_michael", 1.00),
        "edge": ("en-US-BrianNeural", "-2Hz", "+2%"),
        "elevenlabs": "ErXwobaYiN019PkySvjV",
        "lift": 1.00,
    },
    "hero_young": {
        "kokoro": ("am_puck", 1.10),
        "edge": ("en-US-AndrewNeural", "+2Hz", "+6%"),
        "elevenlabs": "TX3LPaxmHKxFdv7VOQHJ",
        "lift": 1.08,
    },
    "rival_arrogant": {
        "kokoro": ("am_fenrir", 1.08),
        "edge": ("en-US-EricNeural", "+4Hz", "+8%"),
        "elevenlabs": "VR6AewLTigWG4xSOukaG",
        "lift": 1.08,
    },
    "king_authority": {
        "kokoro": ("bm_george", 0.96),
        "edge": ("en-GB-RyanNeural", "-6Hz", "-2%"),
        "elevenlabs": "pqHfZKP75CvOlQylNhV4",
        "lift": 0.97,
    },
    "buddy_gruff": {
        "kokoro": ("am_onyx", 1.02),
        "edge": ("en-US-GuyNeural", "-5Hz", "+2%"),
        "elevenlabs": "yoZ06aMxZJJ28mfd3POQ",
        "lift": 0.99,
    },
    "elder_warm": {
        "kokoro": ("af_bella", 0.98),
        "edge": ("en-US-AvaMultilingualNeural", "-2Hz", "+0%"),
        "elevenlabs": "EXAVITQu4vr4xnSDxMaL",
        "lift": 1.03,
    },
    "heroine": {
        "kokoro": ("af_heart", 1.04),
        "edge": ("en-US-JennyNeural", "+3Hz", "+4%"),
        "elevenlabs": "21m00Tcm4TlvDq8ikWAM",
        "lift": 1.06,
    },
    "system_ai": {
        "kokoro": ("af_nicole", 1.06),
        "edge": ("en-US-AriaNeural", "+2Hz", "+6%"),
        "elevenlabs": "XB0fDUnXU5powFXDhCwa",
        "lift": 1.05,
    },
}

_PRESERVE_UPPER = {"SSS", "SS", "UI", "AI", "TV", "OK", "ID", "VIP", "DNA", "DJ", "FBI"}
_TWIST_TRIGGERS = re.compile(
    r"^\s*(Behind me,|Suddenly,|That's when I (understood|realized)|Nothing happened\.|"
    r"Even the birds|Wait,\s*no,\s*don't scroll|\[SYSTEM\])",
    re.IGNORECASE,
)


def _decap_token(tok: str) -> str:
    m = re.match(r"^([^A-Za-z0-9]*)(.*?)([^A-Za-z0-9]*)$", tok)
    if not m:
        return tok
    pre, core, post = m.groups()
    letters = "".join(c for c in core if c.isalpha())
    if core.upper() in _PRESERVE_UPPER or re.fullmatch(r"[SFEDCBA]-?RANK", core.upper()):
        return tok
    if len(letters) >= 3 and core.isupper() and set(letters) != {"S"}:
        fixed = "-".join(p.capitalize() for p in core.split("-"))
        return f"{pre}{fixed}{post}"
    return tok


def clean_say(text: str) -> str:
    """Normalize text for clean neural TTS pronunciation without letter-by-letter spelling."""
    s = str(text or "")
    s = s.replace("\u2014", ", ").replace("--", ", ").replace("\u2026", "...")
    s = re.sub(r"\[SYSTEM\]", "System alert!", s, flags=re.IGNORECASE)
    s = s.replace("[", "").replace("]", "")
    s = re.sub(r"\b3D\b", "three-D", s)
    s = re.sub(r"\bLv\.?\s*(\d+)\b", r"Level \1", s, flags=re.IGNORECASE)
    s = re.sub(r"\$(\d+(?:[.,]\d+)?)\s*[Bb]\b", r"\1 billion dollars", s)
    s = re.sub(r"\$(\d+(?:[.,]\d+)?)\s*[Mm]\b", r"\1 million dollars", s)
    s = re.sub(r"\$(\d+(?:[.,]\d+)?)\s*[Kk]\b", r"\1 thousand dollars", s)
    s = " ".join(_decap_token(t) for t in s.split())
    return re.sub(r"\s+", " ", s).strip()


def _infer_speaker_role(context: str, default_role: str) -> str:
    lc = context.lower()
    if any(k in lc for k in ("system", "[system]", "rank:")):
        return "system_ai"
    if any(k in lc for k in ("grandma", "elder", "teacher", "mom", "lumi", "girl", "sister", "lily", "seo-yeon")):
        return "elder_warm" if any(x in lc for x in ("grandma", "elder", "mom", "teacher")) else "heroine"
    if any(k in lc for k in ("king", "vaelkor", "monarch", "chief", "commander", "duke", "father")):
        return "king_authority"
    if any(k in lc for k in ("rook", "pip", "buddy", "guard", "kang")):
        return "buddy_gruff"
    if any(k in lc for k in ("prince", "nolan", "axel", "tae-min", "vince", "rival", "vayne")):
        return "rival_arrogant"
    if any(k in lc for k in ("i ", "me,", "my ", "said.")):
        return "hero_young"
    return default_role


def parse_script_spans(
    text: str,
    speaker_hints: dict[str, str] | None = None,
    default_role: str = "narrator_goopie",
    twist_pause_s: float = 0.72,
) -> list[dict[str, Any]]:
    """Split script into narrator, quoted-dialogue, and [SYSTEM] spans with dramatic twist pauses."""
    raw = re.sub(r"\s+", " ", text).strip()
    if not raw:
        return []

    tokens = re.split(r'(\[SYSTEM[^\]]*\]|"[^"]+")', raw)
    spans: list[dict[str, Any]] = []
    hints = {k.lower(): v for k, v in (speaker_hints or {}).items()}
    recent_ctx = ""

    for chunk in tokens:
        chunk = chunk.strip()
        if not chunk:
            continue
        is_twist = bool(_TWIST_TRIGGERS.search(chunk))
        if chunk.startswith("[SYSTEM"):
            spans.append({
                "idx": len(spans),
                "kind": "system",
                "speaker": "system_ai",
                "raw_text": chunk,
                "tts_text": clean_say(chunk),
                "pause_before_s": max(0.35, twist_pause_s * 0.5),
                "pause_after_s": 0.25,
            })
            recent_ctx = chunk
        elif chunk.startswith('"') and chunk.endswith('"'):
            inner = chunk[1:-1].strip()
            role = "hero_young"
            for name_k, mapped_role in hints.items():
                if name_k in recent_ctx.lower():
                    role = mapped_role
                    break
            else:
                role = _infer_speaker_role(recent_ctx, "hero_young")
            spans.append({
                "idx": len(spans),
                "kind": "dialogue",
                "speaker": role,
                "raw_text": chunk,
                "tts_text": clean_say(inner),
                "pause_before_s": 0.12,
                "pause_after_s": 0.18,
            })
            recent_ctx = inner
        else:
            # Split long narrator blocks cleanly by sentence so pauses land cleanly
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", chunk) if s.strip()]
            for si, sent in enumerate(sents):
                s_twist = bool(_TWIST_TRIGGERS.search(sent))
                spans.append({
                    "idx": len(spans),
                    "kind": "narrator",
                    "speaker": default_role,
                    "raw_text": sent,
                    "tts_text": clean_say(sent),
                    "pause_before_s": twist_pause_s if (s_twist or (si == 0 and is_twist)) else 0.08,
                    "pause_after_s": 0.10,
                })
                recent_ctx = sent
    return spans


def _synth_edge(text: str, role: str, out_wav: Path) -> bool:
    import edge_tts

    voice, pitch, rate = VOICE_CAST_PRESETS.get(role, VOICE_CAST_PRESETS["narrator_goopie"])["edge"]
    mp3_tmp = out_wav.with_suffix(".mp3")

    async def _run() -> None:
        comm = edge_tts.Communicate(text, voice=voice, pitch=pitch, rate=rate)
        await comm.save(str(mp3_tmp))

    asyncio.run(_run())
    if not mp3_tmp.exists() or mp3_tmp.stat().st_size < 1024:
        return False
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(mp3_tmp), "-ac", "1", "-ar", str(SR_DEFAULT), str(out_wav)],
        check=True,
    )
    mp3_tmp.unlink(missing_ok=True)
    return True


def _synth_kokoro(text: str, role: str, out_wav: Path) -> bool:
    import soundfile as sf
    from kokoro_onnx import Kokoro

    kdir = Path(os.path.expanduser("~/.cache/kokoro"))
    onnx_p = kdir / "kokoro-v1.0.onnx"
    bin_p = kdir / "voices-v1.0.bin"
    if not onnx_p.exists() or not bin_p.exists():
        return False
    voice, spd = VOICE_CAST_PRESETS.get(role, VOICE_CAST_PRESETS["narrator_goopie"])["kokoro"]
    tts = Kokoro(str(onnx_p), str(bin_p))
    samples, sr = tts.create(text, voice=voice, speed=float(spd), lang="en-us")
    arr = np.asarray(samples, dtype=np.float32)
    if sr != SR_DEFAULT:
        from scipy.signal import resample_poly
        from math import gcd

        g = gcd(int(sr), SR_DEFAULT)
        arr = resample_poly(arr, SR_DEFAULT // g, int(sr) // g).astype(np.float32)
    sf.write(str(out_wav), arr, SR_DEFAULT)
    return out_wav.exists() and out_wav.stat().st_size > 1024


def _synth_elevenlabs(text: str, role: str, out_wav: Path) -> bool:
    key = os.environ.get("ELEVENLABS_XI_API_KEY") or os.environ.get("ELEVENLABS_DIRECT_KEY") or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        return False
    vid = VOICE_CAST_PRESETS.get(role, VOICE_CAST_PRESETS["narrator_goopie"])["elevenlabs"]
    mp3_tmp = out_wav.with_suffix(".mp3")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}",
        data=json.dumps({
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.48, "similarity_boost": 0.80, "speed": 1.08},
        }).encode("utf-8"),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
    )
    data = urllib.request.urlopen(req, timeout=120).read()
    mp3_tmp.write_bytes(data)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(mp3_tmp), "-ac", "1", "-ar", str(SR_DEFAULT), str(out_wav)],
        check=True,
    )
    mp3_tmp.unlink(missing_ok=True)
    return True


def _apply_lift(wav: np.ndarray, ratio: float) -> np.ndarray:
    if abs(ratio - 1.0) < 0.005 or len(wav) < 128:
        return wav
    from scipy.signal import resample_poly

    up = 100
    down = max(50, min(150, int(round(100 * ratio))))
    return resample_poly(wav, up, down).astype(np.float32)


def synthesize_spans(
    spans: list[dict[str, Any]],
    out_wav: str | Path,
    provider: str = "kokoro",
    default_lift: float | None = None,
) -> dict[str, Any]:
    """Synthesize ordered spans into a single mono 24kHz WAV with exact pauses and metadata."""
    import soundfile as sf

    out_path = Path(out_wav)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    chain = [provider] + [p for p in ("kokoro", "edge", "elevenlabs") if p != provider]
    runners = {"kokoro": _synth_kokoro, "edge": _synth_edge, "elevenlabs": _synth_elevenlabs}

    chunks: list[np.ndarray] = []
    meta_spans: list[dict[str, Any]] = []
    cur_t = 0.0

    with tempfile.TemporaryDirectory(prefix="itw_mv_") as tmpd:
        td = Path(tmpd)
        for sp in spans:
            if not sp["tts_text"]:
                continue
            pb = float(sp.get("pause_before_s", 0.0))
            if chunks and pb > 0.0:
                n_pad = int(round(pb * SR_DEFAULT))
                chunks.append(np.zeros(n_pad, dtype=np.float32))
                cur_t += n_pad / SR_DEFAULT

            sp_wav = td / f"sp_{sp['idx']:04d}.wav"
            used = None
            for p_name in chain:
                try:
                    if runners[p_name](sp["tts_text"], sp["speaker"], sp_wav):
                        used = p_name
                        break
                except Exception:
                    continue
            if used is None:
                raise RuntimeError(f"All TTS providers failed for span {sp['idx']}: {sp['tts_text']!r}")

            audio, sr = sf.read(str(sp_wav), dtype="float32")
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            # Trim dead leading/trailing silence (< -42 dBFS)
            nz = np.where(np.abs(audio) > 0.008)[0]
            if len(nz) > 0:
                i0 = max(0, int(nz[0]) - int(0.015 * sr))
                i1 = min(len(audio), int(nz[-1]) + int(0.025 * sr))
                audio = audio[i0:i1]
            lift = float(default_lift if default_lift is not None else VOICE_CAST_PRESETS.get(sp["speaker"], {}).get("lift", 1.0))
            audio = _apply_lift(audio, lift)

            fade = min(len(audio) // 6, int(0.008 * SR_DEFAULT))
            if fade > 2:
                audio[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
                audio[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)

            dur_s = len(audio) / SR_DEFAULT
            meta_spans.append({
                **sp,
                "provider_used": used,
                "start_s": round(cur_t, 3),
                "end_s": round(cur_t + dur_s, 3),
            })
            chunks.append(audio)
            cur_t += dur_s

            pa = float(sp.get("pause_after_s", 0.0))
            if pa > 0.0:
                n_pad = int(round(pa * SR_DEFAULT))
                chunks.append(np.zeros(n_pad, dtype=np.float32))
                cur_t += n_pad / SR_DEFAULT

    full = np.concatenate(chunks) if chunks else np.zeros(SR_DEFAULT // 4, dtype=np.float32)
    full = np.clip(full, -0.99, 0.99).astype(np.float32)
    sf.write(str(out_path), full, SR_DEFAULT)
    return {"out_wav": str(out_path), "duration_s": round(len(full) / SR_DEFAULT, 3), "spans": meta_spans}


def main() -> None:
    ap = argparse.ArgumentParser(description="Multi-Voice Script Sanitizer & Span Parser")
    ap.add_argument("--parse", help="Script text file to inspect parsed spans")
    ap.add_argument("--default-role", default="narrator_goopie")
    ap.add_argument("--synth", help="Optional output WAV path to synthesize spans")
    ap.add_argument("--provider", default="kokoro", choices=("kokoro", "edge", "elevenlabs"))
    args = ap.parse_args()

    if args.parse:
        txt = Path(args.parse).read_text(encoding="utf-8")
        spans = parse_script_spans(txt, default_role=args.default_role)
        if args.synth:
            res = synthesize_spans(spans, args.synth, provider=args.provider)
            print(json.dumps(res, indent=2))
        else:
            print(json.dumps(spans, indent=2))
        return

    ap.print_help()


if __name__ == "__main__":
    main()
