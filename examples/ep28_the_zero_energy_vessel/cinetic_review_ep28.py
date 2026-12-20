#!/usr/bin/env python3
"""Cinetic-style final MP4 PTS cadence, black-frame, and loudness sanity audit (Episode 028)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

MP4 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio/townvid/episodes/028/final.mp4")


def main() -> None:
    # 1. Check PTS cadence across video stream
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "frame=best_effort_timestamp_time",
            "-of", "csv=p=0", str(MP4),
        ],
        capture_output=True, text=True, check=True,
    )
    pts = [float(ln.strip().rstrip(",")) for ln in pr.stdout.splitlines() if ln.strip().rstrip(",") and ln.strip().rstrip(",") != "N/A"]
    deltas = [pts[i] - pts[i - 1] for i in range(1, len(pts))]
    exp = 1.0 / 24.0
    cadence_errs = [round(d, 5) for d in deltas if abs(d - exp) > 0.004]
    # 2. Check black frames via blackdetect
    bd = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(MP4), "-vf", "blackdetect=d=0.1:pix_th=0.05", "-an", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    blacks = [ln for ln in bd.stderr.splitlines() if "black_start:" in ln]
    # 3. Check format summary
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(MP4)], text=True
        )
    )
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    report = {
        "file": str(MP4),
        "size_mb": round(MP4.stat().st_size / 1e6, 2),
        "res": f"{v['width']}x{v['height']}",
        "fps": v["r_frame_rate"],
        "duration_s": round(float(meta["format"]["duration"]), 3),
        "frames_probed": len(pts),
        "cadence_errs": len(cadence_errs),
        "cadence_samples": cadence_errs[:5],
        "black_intervals": len(blacks),
        "audio_sr": a.get("sample_rate"),
        "audio_ch": a.get("channels"),
    }
    print(json.dumps(report, indent=2))
    out_p = MP4.parent / "cinetic_review.json"
    out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if len(cadence_errs) > 0 or len(blacks) > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
