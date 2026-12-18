#!/usr/bin/env python3
"""Local teen-energetic US-male narration with Kokoro (kokoro-onnx, voice am_puck), no cloud TTS.

    python kokoro_voice.py <clip_dir> [--voice am_puck] [--speed 1.14] [--sad 18-22] [--pitch 1.03]

* Synthesises sentence by sentence so the emotional middle can be slower: sentences whose index is in --sad
  (0-based, inclusive ranges, comma separated) use --sad-speed (default 0.98); "!" sentences get +0.04.
* Youthful lift: tiny pitch raise (asetrate x --pitch, tempo restored) + presence/air EQ + gentle compression.
* Writes <clip_dir>/audio/vo_raw.wav (then run make_video.py voice <clip> --target <sec> for vo_prep/timings).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

KOKORO_DIR = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")


def ranges(spec: str) -> set[int]:
    out: set[int] = set()
    for part in filter(None, (p.strip() for p in (spec or "").split(","))):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def sentences(text: str) -> list[str]:
    """Split only where a sentence really ends: [.!?] (+ closing quote) followed by a capitalised word."""
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\u201c])|(?<=[.!?]["\u201d])\s+(?=[A-Z"\u201c])', text)
    return [p.strip() for p in parts if p.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--voice", default="am_puck")
    ap.add_argument("--speed", type=float, default=1.20)
    ap.add_argument("--sad", default="")
    ap.add_argument("--sad-speed", type=float, default=1.02)
    ap.add_argument("--pitch", type=float, default=1.03)
    ap.add_argument("--gap", type=float, default=0.06)
    a = ap.parse_args()

    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    text = open(os.path.join(a.clip, "script.txt"), encoding="utf8").read()
    sents = sentences(text)
    sad = ranges(a.sad)
    chunks = []
    sr = 24000
    for i, s in enumerate(sents):
        sp = a.sad_speed if i in sad else a.speed + (0.04 if s.rstrip('"\u201d').endswith("!") else 0.0)
        say = s.replace("\u2014", ", ").replace("--", ", ")
        if say.endswith(":"):          # loop line: keep the voice "up" so it flows into the opening sentence
            say = say[:-1] + ","
        audio, sr = k.create(say, voice=a.voice, speed=sp, lang="en-us")
        audio = np.asarray(audio, dtype=np.float32)
        # trim leading/trailing silence
        nz = np.where(np.abs(audio) > 0.01)[0]
        if len(nz):
            audio = audio[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.05 * sr)]
        chunks.append(audio)
        chunks.append(np.zeros(int((0.22 if i in sad else a.gap) * sr), dtype=np.float32))
        print("[kokoro] %2d sp=%.2f %s" % (i, sp, s[:70]), flush=True)
    raw = np.concatenate(chunks)
    os.makedirs(os.path.join(a.clip, "audio"), exist_ok=True)
    tmp = os.path.join(a.clip, "audio", "vo_kokoro_dry.wav")
    sf.write(tmp, raw, sr)
    out = os.path.join(a.clip, "audio", "vo_raw.wav")
    p = a.pitch
    af = (f"asetrate={int(sr * p)},aresample={sr},atempo={1.0 / p:.5f},"
          "highpass=f=85,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,"
          "equalizer=f=9000:t=q:w=1.0:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,"
          "alimiter=limit=0.95")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af, "-ar", "44100", "-ac", "1", out], check=True)
    dur = len(raw) / sr
    print(f"[kokoro] voice={a.voice} sentences={len(sents)} raw={dur:.1f}s -> {out}")


if __name__ == "__main__":
    sys.exit(main())
