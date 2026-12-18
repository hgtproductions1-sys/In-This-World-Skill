#!/usr/bin/env python3
"""Build a 3-act CC0 music bed for an episode: START theme -> SAD theme -> CLIMAX theme -> START reprise (loop).

    python music_bed.py --ep 006

Reads townvid/episodes/<ep>/ep_config.py:
    MUSIC = {
        "start":  {"file": "~/music_cc0/s_town.mp3", "offset": 0.0, "gain_db": 0.0},
        "sad":    {"file": "~/music_cc0/d_next.mp3", "offset": 0.0, "gain_db": -1.0},
        "climax": {"file": "~/music_cc0/c_battleA.mp3", "offset": 0.0, "gain_db": 1.5},
        "sad_at": ["phrase", "words"], "climax_at": [...], "reprise_at": [...],
    }
and the clip's timings.json (word times). Every section is decoded, loudness-levelled (RMS), looped if short,
cross-faded (1.4 s into the sad part, 0.45 s punch into the climax, 1.0 s into the reprise) and written to
<clip>/audio/music.wav at the exact narration length. mix.py then ducks it under the voice.
The reprise replays the start theme from its first bar, so when the Short loops the music returns home too.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np

SR = 44100
STUDIO = Path(__file__).resolve().parents[2]


def load(path: str, offset: float = 0.0) -> np.ndarray:
    p = os.path.expanduser(path)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{offset:.3f}", "-i", p, "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    nz = np.where(np.abs(a).max(axis=1) > 1e-3)[0]
    if len(nz):
        a = a[nz[0]:]
    return a


def level(a: np.ndarray, target_db: float) -> np.ndarray:
    r = float(np.sqrt(np.mean(a ** 2)) + 1e-9)
    return a * (10 ** (target_db / 20) / r)


def fit(a: np.ndarray, n: int) -> np.ndarray:
    if len(a) >= n:
        return a[:n]
    reps = 1 + n // max(1, len(a))
    return np.concatenate([a] * reps)[:n]


def clean(w: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", w.lower())


def phrase_time(words, times, target) -> float:
    c = [clean(w) for w in words]
    for cand in (
        [clean(t) for t in target if clean(t)],
        [clean(p) for t in target for p in t.split("-") if clean(p)],
    ):
        if cand:
            for i in range(len(c) - len(cand) + 1):
                if all(cand[k] in c[i + k] for k in range(len(cand))):
                    return float(times[i][0])
    raise SystemExit(f"music cue phrase not found: {target}")


def build(cfg_music: dict, timings: dict, out: Path) -> dict:
    words, times, dur = timings["words"], timings["times"], float(timings["duration"])
    n = int(round(dur * SR))
    bed = np.zeros((n, 2), dtype=np.float32)
    base_db = -18.0
    report = {}

    if "sections" in cfg_music:
        raw_secs = cfg_music["sections"]
        cold_drop = cfg_music.get("cold_open_drop", 0.0)
        if isinstance(cold_drop, (list, tuple)):
            cold_drop = max(0.0, phrase_time(words, times, cold_drop) - 0.03)
        else:
            cold_drop = float(cold_drop or 0.0)
        starts = []
        for idx, s in enumerate(raw_secs):
            if idx == 0 or not s.get("at"):
                starts.append(cold_drop if idx == 0 else 0.0)
            else:
                sdrop = float(s.get("silence_drop", 0.0))
                lead_s = 0.0 if sdrop > 0.05 else float(s.get("lead", 0.25))
                t_cue = max(0.2, phrase_time(words, times, s["at"]) - lead_s)
                starts.append(t_cue)
        for idx in range(len(starts) - 1):
            assert starts[idx] < starts[idx + 1] < dur, (idx, starts, dur)
        for idx, s in enumerate(raw_secs):
            name = s["role"]
            s0 = starts[idx]
            s1 = starts[idx + 1] if idx + 1 < len(starts) else dur
            sdrop_here = float(s.get("silence_drop", 0.0))
            nxt_sdrop = float(raw_secs[idx + 1].get("silence_drop", 0.0)) if idx + 1 < len(raw_secs) else 0.0
            xf = (0.04 if cold_drop > 0.05 else 0.0) if idx == 0 else (0.04 if sdrop_here > 0.05 else float(s.get("xfade", 1.2)))
            nxt_xf = float(raw_secs[idx + 1].get("xfade", 1.2)) if idx + 1 < len(raw_secs) else 0.0
            a = load(s["file"], float(s.get("offset", 0.0)))
            a = level(a, base_db + float(s.get("gain_db", 0.0)))
            i0 = max(0, int((s0 if (idx == 0 or sdrop_here > 0.05) else (s0 - xf / 2)) * SR))
            if idx + 1 < len(raw_secs) and nxt_sdrop > 0.05:
                s1_eff = max(s0 + 0.3, s1 - nxt_sdrop)
                i1 = min(n, int(s1_eff * SR))
            else:
                s1_eff = s1
                i1 = min(n, int((s1 + max(0.7, nxt_xf / 2 + 0.1)) * SR)) if idx + 1 < len(raw_secs) else n
            seg = fit(a, max(1, i1 - i0)).copy()
            fi = int(xf * SR)
            if fi > 0 and (idx > 0 or cold_drop > 0.05):
                fi = min(fi, len(seg))
                seg[:fi] *= np.linspace(0, 1, fi)[:, None]
            if idx + 1 < len(raw_secs):
                if nxt_sdrop > 0.05:
                    choke = min(int(0.14 * SR), len(seg) // 3)
                    if choke > 2:
                        seg[-choke:] *= np.linspace(1, 0, choke)[:, None]
                else:
                    fo_len = int(nxt_xf * SR)
                    fo_start = max(0, int((s1 - nxt_xf / 2) * SR) - i0)
                    fo_end = min(len(seg), fo_start + fo_len)
                    if fo_end > fo_start:
                        seg[fo_start:fo_end] *= np.linspace(1, 0, fo_end - fo_start)[:, None]
                    seg[fo_end:] = 0
            bed[i0:i0 + len(seg)] += seg
            report[name] = {
                "file": os.path.basename(s["file"]),
                "from": round(s0, 2),
                "to": round(s1_eff, 2),
                "silence_drop_before_sec": round(sdrop_here, 2),
            }
    else:
        t_sad = phrase_time(words, times, cfg_music["sad_at"]) - 0.4
        t_cl = phrase_time(words, times, cfg_music["climax_at"]) - 0.15
        t_rep = phrase_time(words, times, cfg_music["reprise_at"]) - 0.3
        assert 0 < t_sad < t_cl < t_rep < dur, (t_sad, t_cl, t_rep, dur)
        secs = [("start", 0.0, t_sad, 0.0), ("sad", t_sad, t_cl, 1.4), ("climax", t_cl, t_rep, 0.45),
                ("reprise", t_rep, dur, 1.0)]
        for name, s0, s1, xf in secs:
            key = "start" if name == "reprise" else name
            m = cfg_music[key]
            a = load(m["file"], m.get("offset", 0.0) if name != "reprise" else m.get("reprise_offset", m.get("offset", 0.0)))
            a = level(a, base_db + m.get("gain_db", 0.0))
            i0 = max(0, int((s0 - xf / 2) * SR))
            i1 = min(n, int((s1 + 0.7) * SR)) if name != "reprise" else n
            seg = fit(a, i1 - i0).copy()
            fi = int(xf * SR)
            if fi > 0 and name != "start":
                seg[:fi] *= np.linspace(0, 1, fi)[:, None]
            if name != "reprise":
                nxt = {"start": 1.4, "sad": 0.45, "climax": 1.0}[name]
                fo_len = int(nxt * SR)
                fo_start = max(0, int((s1 - nxt / 2) * SR) - i0)
                fo_end = min(len(seg), fo_start + fo_len)
                seg[fo_start:fo_end] *= np.linspace(1, 0, fo_end - fo_start)[:, None]
                seg[fo_end:] = 0
            bed[i0:i0 + len(seg)] += seg
            report[name] = {"file": os.path.basename(m["file"]), "from": round(s0, 2), "to": round(s1, 2)}

    peak = float(np.abs(bed).max())
    if peak > 0.98:
        bed *= 0.98 / peak
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(bed, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", str(out)],
                   input=pcm, check=True)
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    a = ap.parse_args()
    ep_dir = STUDIO / "townvid" / "episodes" / a.ep
    spec = importlib.util.spec_from_file_location("ep_config", str(ep_dir / "ep_config.py"))
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    clip = STUDIO / "town-story-engine" / "bounce" / "clips" / cfg.CLIP
    timings = json.loads((clip / "timings.json").read_text())
    rep = build(cfg.MUSIC, timings, clip / "audio" / "music.wav")
    (ep_dir / "music_sections.json").write_text(json.dumps(rep, indent=2))
    print("[music] " + json.dumps(rep))


if __name__ == "__main__":
    main()
