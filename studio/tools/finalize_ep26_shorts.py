#!/usr/bin/env python3
"""Render Ep26 9:16 Black Poster Shorts end-to-end: loudnorm -14 LUFS, QC report, 12-panel contact sheet & post copy."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

STUDIO = Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio")
RAW_DIR = STUDIO / "out/ep26_shorts"
FINAL_DIR = STUDIO / "townvid/episodes/026/shorts_9x16"
MANIFEST = json.loads((STUDIO / "src/data/ep26-shorts.json").read_text(encoding="utf-8"))
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")
FONT_BOLD = str(STUDIO / "public/fonts/ArchivoBlack.ttf")
FONT_MONO = str(STUDIO / "public/fonts/JetBrainsMono.ttf")


def measure_loudnorm(mp4: Path) -> dict[str, str]:
    r = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(mp4),
            "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{[\s\S]*\"input_i\"[\s\S]*\}", r.stderr)
    if not m:
        raise RuntimeError(f"loudnorm JSON missing for {mp4}:\n{r.stderr[-600:]}")
    return json.loads(m.group(0))


def normalize_audio(raw_mp4: Path, out_mp4: Path) -> dict[str, float]:
    stats = measure_loudnorm(raw_mp4)
    af = (
        f"loudnorm=I=-14.0:TP=-1.5:LRA=11:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_mp4),
            "-map", "0:v:0", "-map", "0:a:0",
            "-c:v", "copy",
            "-af", af,
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    after = measure_loudnorm(out_mp4)
    return {
        "integrated_lufs": round(float(after["input_i"]), 2),
        "true_peak_dbfs": round(float(after["input_tp"]), 2),
        "lra": round(float(after["input_lra"]), 2),
    }


def probe_mp4(mp4: Path) -> dict:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,nb_frames",
            "-show_entries", "format=duration,size",
            "-of", "json",
            str(mp4),
        ],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(r.stdout)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = next(s for s in info["streams"] if s["codec_type"] == "audio")
    return {
        "width": int(vs["width"]),
        "height": int(vs["height"]),
        "vcodec": vs["codec_name"],
        "fps": vs["r_frame_rate"],
        "nb_frames": int(vs.get("nb_frames", 0)),
        "acodec": aus["codec_name"],
        "sample_rate": int(aus["sample_rate"]),
        "duration_s": round(float(info["format"]["duration"]), 3),
        "size_mb": round(int(info["format"]["size"]) / (1024 * 1024), 2),
    }


def build_contact_sheet(final_files: list[tuple[dict, Path]], out_jpg: Path) -> None:
    cols, rows = 3, 4
    tw, th = 360, 640
    pad = 18
    hdr = 96
    W = cols * tw + (cols + 1) * pad
    H = hdr + rows * (th + 38) + (rows + 1) * pad
    im = Image.new("RGB", (W, H), (5, 7, 13))
    dr = ImageDraw.Draw(im)
    f_title = ImageFont.truetype(FONT_BOLD, 28)
    f_sub = ImageFont.truetype(FONT_MONO, 16)
    f_lbl = ImageFont.truetype(FONT_MONO, 14)

    dr.text((pad, 20), "EPISODE 26 • 4-PART 9:16 BLACK POSTER SHORTS QC", fill=(248, 250, 252), font=f_title)
    dr.text((pad, 58), "Remotion 1080x1920 @ 24fps  |  Start / Mid-Action / Cliffhanger End-Card", fill=(245, 196, 81), font=f_sub)

    tmp_dir = FINAL_DIR / "_tmp_thumbs"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for ri, (part, mp4) in enumerate(final_files):
        dur = float(part["durationSec"])
        samples = [
            ("START (0.8s)", 0.8),
            (f"MID ({dur * 0.50:.1f}s)", dur * 0.50),
            (f"CLIFF ({max(1.0, dur - 1.5):.1f}s)", max(1.0, dur - 1.5)),
        ]
        for ci, (lbl, ts) in enumerate(samples):
            jpg = tmp_dir / f"p{part['partNumber']}_{ci}.jpg"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{ts:.3f}", "-i", str(mp4),
                    "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                    str(jpg),
                ],
                check=True,
            )
            tile = Image.open(jpg).convert("RGB")
            x = pad + ci * (tw + pad)
            y = hdr + pad + ri * (th + 38 + pad)
            dr.text((x + 4, y), f"PART {part['partNumber']}/4 • {lbl}", fill=(226, 232, 240), font=f_lbl)
            im.paste(tile, (x, y + 24))
            dr.rectangle([x, y + 24, x + tw, y + 24 + th], outline=(245, 196, 81), width=1)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    im.save(out_jpg, "JPEG", quality=92)


def write_post_copy(qc_rows: list[dict], out_md: Path) -> None:
    lines = [
        "# Episode 26 — 4-Part 9:16 Black Poster Shorts Post Copy",
        "",
        "Format: `1080x1920` (`9:16` Vertical), `24 fps`, `-14.0 LUFS`, pure black Mondo poster background with Episode/Part numbering, live mortal swing tracker, and cliffhanger end cards.",
        "",
        "## Recommended Posting Cadence",
        "- Space parts **6–12 hours apart** (or 1 part/day at peak Shorts/TikTok traffic, 6:00 PM–9:00 PM PH time).",
        "- Pin a comment linking to the next part (or looping Part 4 back to Part 1).",
        "- Upload each MP4 natively to YouTube Shorts, TikTok, and Instagram Reels (zero watermark cross-posts).",
        "",
        "---",
        "",
    ]
    copy_meta = [
        (
            "Zero Mana vs SSS-Rank God-Skills (Ep. 26 Part 1/4)",
            "In a world where gods sponsor hunters, he trained 1,000,000 mortal swings with ZERO mana. Watch what happens when an SSS-Rank Apostle tries to humiliate him before the war horns blow...",
            "Part 2/4 drops next: Myth-Rank Crimson Gate opens!",
            "#inthisworld #robloxstory #animefantasy #shorts #manhwa",
        ),
        (
            "When Every God-Skill Gets Locked (Ep. 26 Part 2/4)",
            "A 13-meter Myth-Rank Crimson Gate rips open the bridge. Monarch Vaelkor severs EVERY Constellation skill, and the SSS-Rank hero runs away leaving the Saintess to fall alone...",
            "Part 3/4 drops next: Swing #1,000,000 awakens!",
            "#inthisworld #robloxstory #darkfantasy #shorts #manhwa",
        ),
        (
            "Swing #1,000,000 Awakens a Sovereign (Ep. 26 Part 3/4)",
            "Zero mana means zero chains to cut! Catching an execution blade bare-handed leads straight into Swing #999,998, #999,999, and the golden Sovereign Hwandudaedo awakening...",
            "Part 4/4 (FINALE) drops next: Heaven-Severing Dawn!",
            "#inthisworld #robloxstory #sakuga #shorts #overpowered",
        ),
        (
            "Heaven-Severing Dawn FINALE (Ep. 26 Part 4/4)",
            "\"One million swings wasn't the finish line... it was Swing Number One.\" Sixteen golden blades erupt into the eclipse sky for the final clash against Myth-Rank Monarch Vaelkor!",
            "Rewatch Part 1/4 from the start for the full story!",
            "#inthisworld #robloxstory #epicfinale #shorts #manhwa",
        ),
    ]
    for row, (title, desc, cta, tags) in zip(qc_rows, copy_meta):
        lines += [
            f"## Part {row['part']} / 4 — `{row['file']}` (`{row['duration_s']:.1f}s` | `{row['integrated_lufs']} LUFS`)",
            f"- **Title**: {title}",
            f"- **Caption**: {desc} {cta}",
            f"- **Hashtags**: {tags}",
            "",
        ]
    lines += [
        "---",
        "",
        "## Required Credits (Paste in Description)",
        "- **Sound Effect**: \"Huss Huss Huss Sound Effect\" — Free Sounds Library (CC BY 4.0): https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/",
        "- **Music**: CC0 1.0 Universal OpenGameArt score (see `music_credits.md` in Episode 26 Drive folder).",
        "- **Voice / 3D Engine**: Faceless Video Studio (Blender 4.0.2 + Remotion 4.0.484).",
    ]
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    qc_rows: list[dict] = []
    final_pairs: list[tuple[dict, Path]] = []

    for part in MANIFEST["parts"]:
        pn = part["partNumber"]
        raw_mp4 = RAW_DIR / f"raw_part{pn}.mp4"
        if not raw_mp4.exists():
            raise FileNotFoundError(f"Missing raw Remotion render: {raw_mp4}")
        out_mp4 = FINAL_DIR / f"Ep26_Part{pn}_of_4_9x16.mp4"
        print(f"[qc] Normalizing Part {pn} -> {out_mp4.name}")
        audio_qc = normalize_audio(raw_mp4, out_mp4)
        meta = probe_mp4(out_mp4)
        dur_diff = abs(meta["duration_s"] - float(part["durationSec"]))
        passed = (
            meta["width"] == 1080
            and meta["height"] == 1920
            and meta["fps"] == "24/1"
            and meta["vcodec"] == "h264"
            and meta["acodec"] == "aac"
            and meta["sample_rate"] == 48000
            and dur_diff <= 0.10
            and -14.6 <= audio_qc["integrated_lufs"] <= -13.4
            and audio_qc["true_peak_dbfs"] <= -1.0
        )
        row = {
            "part": pn,
            "file": out_mp4.name,
            "expected_duration_s": part["durationSec"],
            "dur_diff_s": round(dur_diff, 3),
            **meta,
            **audio_qc,
            "passed": passed,
        }
        print(f"   Part {pn}: {'PASS' if passed else 'FAIL'} | {meta['width']}x{meta['height']} @ {meta['fps']} | {meta['duration_s']}s (diff {dur_diff:.3f}s) | {audio_qc['integrated_lufs']} LUFS / {audio_qc['true_peak_dbfs']} dBFS | {meta['size_mb']} MB")
        qc_rows.append(row)
        final_pairs.append((part, out_mp4))

    sheet_jpg = FINAL_DIR / "ep26_shorts_9x16_contact_sheet.jpg"
    build_contact_sheet(final_pairs, sheet_jpg)
    print(f"[qc] Built contact sheet -> {sheet_jpg}")

    post_md = FINAL_DIR / "shorts_post_copy.md"
    write_post_copy(qc_rows, post_md)
    print(f"[qc] Built post copy -> {post_md}")

    report = {
        "episode": 26,
        "format": "9:16 (1080x1920 @ 24fps)",
        "renderer": "Remotion 4.0.484 + FFmpeg EBU R128 loudnorm",
        "all_passed": all(r["passed"] for r in qc_rows),
        "parts": qc_rows,
    }
    report_p = FINAL_DIR / "qc_shorts_report.json"
    report_p.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"[qc] Wrote report -> {report_p} (all_passed={report['all_passed']})")

    # Stage into artifact directory
    for _, mp4 in final_pairs:
        shutil.copy2(mp4, ART_DIR / mp4.name)
    shutil.copy2(sheet_jpg, ART_DIR / sheet_jpg.name)
    print(f"[qc] Staged 4 MP4s + contact sheet into artifact dir")

    if not report["all_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
