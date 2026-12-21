#!/usr/bin/env python3
"""Upgraded 4-Act Expressive Storyteller Voice Pipeline for Christmas Yearning Love Stories (Ep16+).

    python xmas_voice.py <clip_dir> [--voice en-US-AndrewMultilingualNeural] [--sad 11-17] [--climax 20-26]

Improvements over legacy kokoro_voice.py:
  1. Uses Microsoft Neural `edge_tts` (`en-US-AndrewMultilingualNeural` — warm, youthful, emotionally expressive US male
     storyteller) synthesized sentence-by-sentence with 4-act emotional prosody:
       - Hook & Act 1 (Festive Christmas yearning):  rate="+8%", pitch="+2Hz", breath=0.20s
       - Act 2 (Heartbreak & snowy winter middle):   rate="-5%", pitch="-2Hz", breath=0.34s
       - Act 3 (Christmas Eve confession & reunion): rate="+9%", pitch="+3Hz", breath=0.20s
       - Final Loop sentence (ends in ':'):          spoken ending on ',' at rate="+4%" so pitch stays suspended upward
         and flows seamlessly back into Beat 0 ("In this world, ...")!
  2. Automatic zero-downtime fallback to 256-dim vector-blended Kokoro v1.0 (`0.48*am_liam + 0.40*am_puck + 0.12*af_heart`)
     with ZERO phase-smearing `asetrate`/`atempo` pitch-hack.
  3. Warm broadcast studio vocal chain: 80 Hz HPF -> +1.8 dB warm chest @ 165 Hz -> -2.0 dB mud cut @ 310 Hz ->
     +2.4 dB clarity presence @ 3.6 kHz -> gentle de-ess @ 6.8 kHz -> +1.4 dB air @ 10.5 kHz -> smooth 2.4:1 optical
     compressor -> peak limiter -> <clip_dir>/audio/vo_raw.wav.
  4. Runs `vo_prep.py` with `target=140.0` and `max_pause=0.38` so `vo_prep.py` NEVER speed-crushes the natural emotional
     pacing (`speed=1.000`) while still force-aligning every single word into `timings.json`!
"""
from __future__ import annotations

import argparse
import asyncio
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


def parse_ranges(spec: str) -> set[int]:
    out: set[int] = set()
    for part in filter(None, (p.strip() for p in (spec or "").split(","))):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r'(?<=[.!?:])\s+(?=[A-Z"\u201c])|(?<=[.!?]["\u201d])\s+(?=[A-Z"\u201c])', text)
    return [p.strip() for p in parts if p.strip()]


def decode_to_mono_f32(path: str, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
        capture_output=True,
        check=True,
    ).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    nz = np.where(np.abs(a) > 0.008)[0]
    if len(nz):
        i0 = max(0, int(nz[0]) - int(0.025 * sr))
        i1 = min(len(a), int(nz[-1]) + int(0.055 * sr))
        a = a[i0:i1]
        # Smooth 12ms micro-fades to prevent sentence boundary clicks
        f = min(int(0.012 * sr), len(a) // 4)
        if f > 2:
            a[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
            a[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    return a


async def synth_edge_sentences(
    sents: list[str], voice: str, sad_set: set[int], climax_set: set[int], base_gap: float
) -> list[np.ndarray]:
    import edge_tts

    sem = asyncio.Semaphore(3)
    results: list[tuple[np.ndarray, float]] = [None] * len(sents)  # type: ignore

    with tempfile.TemporaryDirectory() as td:
        async def _one(i: int, s: str) -> None:
            is_last_loop = (i == len(sents) - 1) and s.endswith(":")
            say = s.replace("\u2014", ", ").replace("--", ", ")
            if is_last_loop:
                say = say[:-1] + ","
                rate, pitch, gap = "+26%", "+3Hz", 0.10
            elif i in sad_set:
                rate, pitch, gap = "+19%", "-2Hz", 0.26
            elif i in climax_set or s.rstrip('"\u201d').endswith("!"):
                rate, pitch, gap = "+39%", "+4Hz", base_gap
            else:
                rate, pitch, gap = "+35%", "+3Hz", base_gap

            mp3_path = os.path.join(td, f"s_{i:02d}.mp3")
            async with sem:
                for att in range(4):
                    try:
                        comm = edge_tts.Communicate(say, voice=voice, rate=rate, pitch=pitch)
                        await comm.save(mp3_path)
                        if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 256:
                            break
                    except Exception:
                        if att == 3:
                            raise
                        await asyncio.sleep(0.5 * (att + 1))
            arr = decode_to_mono_f32(mp3_path, SR)
            results[i] = (arr, gap)
            print(f"[xmas_voice:edge] {i:02d} rate={rate:4s} pitch={pitch:4s} gap={gap:.2f}s | {s[:68]}", flush=True)

        await asyncio.gather(*(_one(i, s) for i, s in enumerate(sents)))

    chunks: list[np.ndarray] = []
    for arr, gap in results:
        chunks.append(arr)
        chunks.append(np.zeros(int(gap * SR), dtype=np.float32))
    return chunks


def synth_kokoro_blend_sentences(
    sents: list[str], sad_set: set[int], climax_set: set[int], base_gap: float
) -> list[np.ndarray]:
    from kokoro_onnx import Kokoro

    k = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
    style = (
        0.48 * k.get_voice_style("am_liam")
        + 0.40 * k.get_voice_style("am_puck")
        + 0.12 * k.get_voice_style("af_heart")
    ).astype(np.float32)

    chunks: list[np.ndarray] = []
    for i, s in enumerate(sents):
        is_last_loop = (i == len(sents) - 1) and s.endswith(":")
        say = s.replace("\u2014", ", ").replace("--", ", ")
        if is_last_loop:
            say = say[:-1] + ","
            sp, gap = 1.08, 0.14
        elif i in sad_set:
            sp, gap = 0.99, 0.34
        elif i in climax_set or s.rstrip('"\u201d').endswith("!"):
            sp, gap = 1.15, base_gap
        else:
            sp, gap = 1.11, base_gap

        audio, sr = k.create(say, voice=style, speed=sp, lang="en-us")
        arr = np.asarray(audio, dtype=np.float32)
        nz = np.where(np.abs(arr) > 0.008)[0]
        if len(nz):
            arr = arr[max(0, int(nz[0]) - int(0.025 * sr)): min(len(arr), int(nz[-1]) + int(0.055 * sr))]
        chunks.append(arr)
        chunks.append(np.zeros(int(gap * sr), dtype=np.float32))
        print(f"[xmas_voice:kokoro_blend] {i:02d} sp={sp:.2f} gap={gap:.2f}s | {s[:68]}", flush=True)
    return chunks


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", help="Path to bounce/clips/<clip_name>")
    ap.add_argument("--voice", default="en-US-AndrewMultilingualNeural")
    ap.add_argument("--sad", default="12-18", help="0-based inclusive sentence ranges for heartbroken winter act")
    ap.add_argument("--climax", default="20-26", help="0-based inclusive sentence ranges for warm Christmas reunion")
    ap.add_argument("--gap", type=float, default=0.20, help="Natural breath pause between normal sentences (seconds)")
    ap.add_argument("--align", action="store_true", default=True, help="Run vo_prep.py word alignment immediately")
    args = ap.parse_args()

    clip_dir = Path(args.clip).resolve()
    script_path = clip_dir / "script.txt"
    text = script_path.read_text(encoding="utf-8")
    sents = split_sentences(text)
    sad_set = parse_ranges(args.sad)
    climax_set = parse_ranges(args.climax)

    used_engine = f"edge_tts ({args.voice})"
    try:
        chunks = asyncio.run(synth_edge_sentences(sents, args.voice, sad_set, climax_set, args.gap))
    except Exception as exc:
        print(f"[xmas_voice] edge_tts unavailable ({exc}); falling back to 256-dim blended Kokoro...", flush=True)
        used_engine = "Kokoro-82M 256-dim blend (am_liam + am_puck + af_heart)"
        chunks = synth_kokoro_blend_sentences(sents, sad_set, climax_set, args.gap)

    raw = np.concatenate(chunks)
    aud_dir = clip_dir / "audio"
    aud_dir.mkdir(parents=True, exist_ok=True)
    dry_wav = aud_dir / "vo_dry.wav"
    out_wav = aud_dir / "vo_raw.wav"
    sf.write(str(dry_wav), raw, SR)

    # Warm broadcast vocal processing chain (zero phase-vocoder pitch/tempo distortion!)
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
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(dry_wav), "-af", af, "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
    )
    dur = len(raw) / SR
    print(f"[xmas_voice] {used_engine} | sentences={len(sents)} | dur={dur:.2f}s -> {out_wav}", flush=True)

    if args.align:
        # Pass target=max(140.0, dur+10) and max_pause=0.38 so vo_prep NEVER crushes pauses or speeds up voice!
        subprocess.run(
            [
                sys.executable,
                str(ENGINE / "bounce" / "tools" / "vo_prep.py"),
                str(clip_dir),
                str(script_path),
                f"{max(140.0, dur + 10.0):.1f}",
                "0.38",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
