#!/usr/bin/env python3
"""Slice Ep26 16:9 24fps master into 4 cliffhanger 1080x608 clips & build Remotion manifest."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

STUDIO = Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio")
SRC_MP4 = STUDIO / "townvid/episodes/026/final.mp4"
CLIP_DIR = STUDIO / "town-story-engine/bounce/clips/ep26_mortal_sovereign"
OUT_DIR = STUDIO / "public/ep26_shorts"
MANIFEST_OUT = STUDIO / "src/data/ep26-shorts.json"

FPS = 24

PARTS_SPEC: list[dict[str, Any]] = [
    {
        "partNumber": 1,
        "beatStart": 0,
        "beatEnd": 16,
        "chapterLabel": "ACT I • ZERO MANA, 3 SWINGS LEFT",
        "accentPrimary": "#F5C451",
        "accentSecondary": "#38BDF8",
        "cliffhangerCta": "NEXT: EP. 26 PART 2 / 4  →  CRIMSON GATE",
        "tailAudioFadeS": 0.035,
        "statusRules": [
            (0, "SWING #999,997 / 1,000,000", "0 MANA • NO SPONSOR", "IMPERIAL HUNTER CITADEL", False, False),
            (4, "SWING #999,997 / 1,000,000", "18-CAST CITADEL TRIAL", "IMPERIAL HUNTER CITADEL", False, False),
            (9, "PARRY: SSS-RANK TAE-MIN", "0 MANA • RAW IRON", "CITADEL COURTYARD", False, False),
            (14, "SWING #999,997 COUNTED", "3 SWINGS REMAINING", "BRAZIER COURTYARD", False, False),
            (16, "MYTH-RANK ALARM SPIKING", "WAR HORNS ECHO", "NORTHERN WALL BREACH", True, False),
        ],
    },
    {
        "partNumber": 2,
        "beatStart": 17,
        "beatEnd": 32,
        "chapterLabel": "ACT II • ALL GOD-SKILLS SEVERED",
        "accentPrimary": "#F43F5E",
        "accentSecondary": "#F5C451",
        "cliffhangerCta": "NEXT: EP. 26 PART 3 / 4  →  SWING #1,000,000",
        "tailAudioFadeS": 0.015,
        "statusRules": [
            (17, "SWING #999,997 / 1,000,000", "MYTH-RANK CRIMSON GATE", "NORTHERN FORTRESS BRIDGE", True, False),
            (20, "THREAT: MONARCH VAELKOR", "MYTH-RANK BOSS EMERGES", "NORTHERN FORTRESS BRIDGE", True, False),
            (24, "SYSTEM: LINK SEVERED", "ALL GOD-SKILLS LOCKED", "CRIMSON SEVERANCE CURSE", True, False),
            (28, "SSS-RANK TAE-MIN FLEES", "SAINTESS HOLDS THE LINE", "SHATTERED BRIDGE", True, False),
            (31, "AEGIS SHIELD SHATTERED", "ZERO MANA STANDOFF", "RAIN-SLICK STONES", True, False),
        ],
    },
    {
        "partNumber": 3,
        "beatStart": 33,
        "beatEnd": 49,
        "chapterLabel": "ACT III • SWING #1,000,000 AWAKENS",
        "accentPrimary": "#FACC15",
        "accentSecondary": "#A855F7",
        "cliffhangerCta": "NEXT: EP. 26 PART 4 / 4  →  FINALE DAWN",
        "tailAudioFadeS": 0.035,
        "statusRules": [
            (33, "PARRY: EXECUTION BLADE", "0 MANA • IMMUNE", "NORTHERN FORTRESS BRIDGE", False, False),
            (36, "SWING #999,998", "KAELOS HURLED BACK", "NORTHERN FORTRESS BRIDGE", False, False),
            (37, "SWING #999,999", "GOLDEN FRACTURES BLAZE", "NORTHERN FORTRESS BRIDGE", False, True),
            (38, "SWING #1,000,000 ★", "MORTAL SWORD SOVEREIGN", "HWANDUDAEDO AWAKENED", False, True),
            (41, "SWING #1,000,000 ★", "SANCTUM BREACHED", "SKY-CATHEDRAL SANCTUM", False, True),
            (46, "SOVEREIGN VS MONARCH", "BLADE LOCK • SHOCKWAVE", "SKY-CATHEDRAL SANCTUM", False, True),
            (49, "CALAMITY BEAM INCOMING", "BLOOD-ECLIPSE OVERLOAD", "SKY-CATHEDRAL SANCTUM", True, False),
        ],
    },
    {
        "partNumber": 4,
        "beatStart": 50,
        "beatEnd": 63,
        "chapterLabel": "FINALE • HEAVEN-SEVERING DAWN",
        "accentPrimary": "#FBBF24",
        "accentSecondary": "#FB923C",
        "cliffhangerCta": "WATCH PART 1 / 4  →  LOOP EPISODE 26",
        "tailAudioFadeS": 0.015,
        "statusRules": [
            (50, "SWING #1,000,000 ★", "HOLDING THE BEAM", "SKY-CATHEDRAL SANCTUM", True, True),
            (53, "SWING NUMBER ONE", "16-SWORD GOLDEN HALO", "BLOOD-ECLIPSE SKY", False, True),
            (55, "HEAVEN-SEVERING DAWN", "ECLIPSE SKY CLEAVED", "MYTH-RANK FINISHER", False, True),
            (57, "RIFT COLLAPSED", "CITADEL RESTORED", "GOLDEN DAWN CITADEL", False, True),
            (63, "SWING #1,000,001 ★", "NEW DAWN • HUSS!", "GOLDEN DAWN CITADEL", False, True),
        ],
    },
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)

    segs = sorted(
        [d for d in (CLIP_DIR / "segs_cpu").iterdir() if d.is_dir() and d.name.isdigit()],
        key=lambda d: int(d.name),
    )
    beat_frame_starts: list[int] = []
    beat_frame_counts: list[int] = []
    cur = 0
    for s in segs:
        bk = json.loads((s / "bake.json").read_text(encoding="utf-8"))
        n = len(bk["frames"])
        beat_frame_starts.append(cur)
        beat_frame_counts.append(n)
        cur += n
    print(f"[prepare] Total baked beats={len(segs)}, total frames={cur} ({cur / FPS:.3f}s)")

    manifest_parts: list[dict[str, Any]] = []
    for spec in PARTS_SPEC:
        b0, b1 = spec["beatStart"], spec["beatEnd"]
        f_start = beat_frame_starts[b0]
        f_end_excl = beat_frame_starts[b1] + beat_frame_counts[b1]
        n_frames = f_end_excl - f_start
        t_start = f_start / FPS
        t_dur = n_frames / FPS
        pn = spec["partNumber"]
        out_mp4 = OUT_DIR / f"part{pn}_source.mp4"
        tail_fade = float(spec["tailAudioFadeS"])
        fade_out_st = max(0.0, t_dur - tail_fade)

        af = f"afade=t=in:st=0:d=0.015,afade=t=out:st={fade_out_st:.4f}:d={tail_fade:.4f}"
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{t_start:.6f}",
            "-i", str(SRC_MP4),
            "-frames:v", str(n_frames),
            "-vf", "scale=1080:608:flags=lanczos",
            "-r", str(FPS),
            "-af", af,
            "-t", f"{t_dur:.6f}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-g", "24", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-movflags", "+faststart",
            str(out_mp4),
        ]
        print(f"[prepare] Part {pn}: B{b0:02d}-B{b1:02d} frames {f_start}..{f_end_excl - 1} ({n_frames}f = {t_dur:.3f}s) -> {out_mp4.name}")
        subprocess.run(cmd, check=True)

        pr = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate",
                "-show_entries", "format=duration",
                "-of", "json",
                str(out_mp4),
            ],
            capture_output=True, text=True, check=True,
        )
        info = json.loads(pr.stdout)
        v_stream = next(s for s in info["streams"] if s["codec_type"] == "video")
        a_stream = next(s for s in info["streams"] if s["codec_type"] == "audio")
        got_frames = int(v_stream.get("nb_frames", 0))
        if got_frames != n_frames:
            raise RuntimeError(f"Part {pn} nb_frames mismatch: got {got_frames}, expected {n_frames}")
        print(
            f"   OK {v_stream['width']}x{v_stream['height']} @ {v_stream['r_frame_rate']} "
            f"nb_frames={got_frames} dur={float(info['format']['duration']):.3f}s "
            f"audio={a_stream['codec_name']}@{a_stream['sample_rate']}Hz"
        )

        status_timeline = []
        for bi, swing_txt, rank_txt, loc_txt, is_alert, is_awaken in spec["statusRules"]:
            rel_f = max(0, beat_frame_starts[bi] - f_start)
            status_timeline.append({
                "startFrame": rel_f,
                "swingCountText": swing_txt,
                "rankBadgeText": rank_txt,
                "locationText": loc_txt,
                "isAlert": is_alert,
                "isAwakened": is_awaken,
            })

        manifest_parts.append({
            "episodeNumber": 26,
            "partNumber": pn,
            "totalParts": 4,
            "compositionId": f"Ep26ShortPart{pn}",
            "videoSrc": f"ep26_shorts/part{pn}_source.mp4",
            "fps": FPS,
            "startFrameInMaster": f_start,
            "durationInFrames": n_frames,
            "durationSec": round(t_dur, 3),
            "chapterLabel": spec["chapterLabel"],
            "accentPrimary": spec["accentPrimary"],
            "accentSecondary": spec["accentSecondary"],
            "cliffhangerCta": spec["cliffhangerCta"],
            "statusTimeline": status_timeline,
        })

    MANIFEST_OUT.write_text(
        json.dumps({"episode": 26, "title": "One Million Mortal Swings", "fps": FPS, "totalFrames": cur, "parts": manifest_parts}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[prepare] Wrote manifest -> {MANIFEST_OUT}")


if __name__ == "__main__":
    main()
