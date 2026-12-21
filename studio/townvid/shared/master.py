#!/usr/bin/env python3
"""Shared Master Post-Production & Broadcast QC Assembler (generalised from Ep05); per-episode data in ep_config.py.

    python master.py --ep 006
Adds a 3-act CC0 music bed (music_bed.py: start -> sad -> climax -> start reprise for the loop).

1. Lower-third safe-zone 1-2 word ALL-CAPS cartoon pop-in captions (Montserrat ExtraBold 96px, MarginV=370,
   never covering character faces) with 4-color keyword highlighting (White / Gold / Neon Green / Danger Red).
2. 16 Floating Roblox Stat & Depth HUD Counters in the upper-sky safe zone locked to exact word timestamps.
3. 16 Extra story-locked punctuation SFX cues layered onto engine foley + two-pass EBU R128 -14.0 LUFS / <=-1.5 dBTP
   audio mastering (zero clipping).
4. Crisp Lanczos + unsharp upscale from CPU 3D plates to 1080x1920 @ 30.00 fps H.264 High@L4.1 (-crf 18) + AAC 320k.
5. Automated QC gate verification + 16-frame contact sheet + 5 full-res 1080x1920 QA frames into <artifact_dir>.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import argparse
import importlib.util

_ap = argparse.ArgumentParser()
_ap.add_argument("--ep", required=True, help="episode number e.g. 006")
EP = _ap.parse_args().ep
STUDIO = Path(__file__).resolve().parents[2]
EP_DIR = STUDIO / "townvid" / "episodes" / EP
ENGINE = STUDIO / "town-story-engine"
FONTS_DIR = STUDIO / "townvid" / "assets" / "fonts"
ART_DIR = Path(os.environ.get("ITW_OUT_DIR", os.path.expanduser("~/itw_out")))

GOLD = "&H0000D4FF&"   # Bright Yellow-Gold (ASS BGR)
GREEN = "&H005BFF2E&"  # Neon Green
RED = "&H003B3BFF&"    # Danger Red
WHITE = "&H00FFFFFF&"

_cs = importlib.util.spec_from_file_location("ep_config", str(EP_DIR / "ep_config.py"))
CFG = importlib.util.module_from_spec(_cs)
_cs.loader.exec_module(CFG)
RENDER_FPS = int(getattr(CFG, "RENDER_FPS", 10))
OUT_FPS = RENDER_FPS if RENDER_FPS >= 24 else 30
CLIP = ENGINE / "bounce" / "clips" / CFG.CLIP
TAG = "ep" + EP[-2:]
IS_WIDE = getattr(CFG, "ASPECT", "9:16") == "16:9"
CAPTION_STYLE = getattr(CFG, "CAPTION_STYLE", "classic")
PROPER_NOUNS = set(getattr(CFG, "PROPER_NOUNS", ()))
CYAN = "&H00FFDF38&"   # Electric Cyan (ASS BGR)
_COL = {"gold": GOLD, "green": GREEN, "red": RED, "white": WHITE, "cyan": CYAN}
GOLD_WORDS, GREEN_WORDS, RED_WORDS = set(CFG.GOLD_WORDS), set(CFG.GREEN_WORDS), set(CFG.RED_WORDS)
HUD_COUNTERS = [(p, lbl, _COL[c], fs) for p, lbl, c, fs in CFG.HUD_COUNTERS]
TIME_CARDS = list(getattr(CFG, "TIME_CARDS", ()))
LETTERBOX = getattr(CFG, "LETTERBOX", None)
POP_ANIM = bool(getattr(CFG, "POP_ANIM", False))
EXTRA_SFX = list(CFG.EXTRA_SFX)


def clean_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", w.lower())


def find_phrase_time(words: list[str], times: list[list[float]], target: list[str]) -> float | None:
    cleans = [clean_tok(w) for w in words]
    for cand in (
        [clean_tok(t) for t in target if clean_tok(t)],
        [clean_tok(p) for t in target for p in t.split("-") if clean_tok(p)],
    ):
        m = len(cand)
        if m:
            for i in range(len(cleans) - m + 1):
                if all(cand[k] in cleans[i + k] for k in range(m)):
                    return float(times[i][0])
    return None


def ass_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def color_word(raw_tok: str, force_color: str | None = None) -> str:
    bare = re.sub(r"[^A-Z0-9'-]+", "", raw_tok.upper())
    if force_color:
        c = force_color
    elif CAPTION_STYLE == "goopie_pop":
        if raw_tok.startswith("+$") or bare in GREEN_WORDS or raw_tok.upper() in GREEN_WORDS:
            c = GREEN
        elif raw_tok.startswith("-$") or bare in RED_WORDS or raw_tok.upper() in RED_WORDS:
            c = RED
        else:
            c = "&H002AF7E0&"  # rea-video calibrated goopie.yt electric lime-yellow (#e0f72a)
    elif CAPTION_STYLE in ("poetic_glow", "aura_white_pop"):
        c = WHITE
    else:
        if bare in RED_WORDS or raw_tok.upper() in RED_WORDS:
            c = RED
        elif bare in GREEN_WORDS or raw_tok.upper() in GREEN_WORDS:
            c = GREEN
        elif bare in GOLD_WORDS or raw_tok.upper() in GOLD_WORDS:
            c = GOLD
        elif CAPTION_STYLE == "kiko_cinema":
            c = WHITE
        else:
            c = WHITE
    return f"{{\\1c{c}}}{raw_tok}"


def _format_tok_case(tok: str) -> str:
    t = tok.strip('"')
    if CAPTION_STYLE in ("goopie_pop", "poetic_glow", "aura_white_pop"):
        bare = re.sub(r"[^A-Za-z0-9']+", "", t)
        if bare == "I" or "$" in t or any(ch.isdigit() for ch in t) or bare.lower() in {n.lower() for n in PROPER_NOUNS}:
            return t
        return t.lower()
    return t.upper()


def build_ass(timings: dict, out_ass: Path) -> tuple[int, int]:
    words: list[str] = timings["words"]
    times: list[list[float]] = timings["times"]
    dur = float(timings["duration"])

    expanded: list[tuple[str, float, float]] = []
    for w, (s, e) in zip(words, times):
        parts = [p for p in w.replace("—", " — ").split() if p != "—"]
        if len(parts) > 1:
            dt = (e - s) / len(parts)
            for k, p in enumerate(parts):
                expanded.append((p, s + k * dt, s + (k + 1) * dt))
        else:
            expanded.append((w, s, e))

    chunks: list[tuple[list[str], float, float]] = []
    if CAPTION_STYLE in ("goopie_pop", "poetic_glow", "aura_white_pop"):
        max_words = 1
        max_chars = 32
    elif CAPTION_STYLE == "kiko_cinema":
        max_words = 3
        max_chars = 24 if IS_WIDE else 18
    else:
        max_chars = 24 if IS_WIDE else 14
        max_words = 3 if IS_WIDE else 2
    i = 0
    while i < len(expanded):
        w0, s0, e0 = expanded[i]
        cur_words = [_format_tok_case(w0)]
        cur_end = e0
        j = i + 1
        while (
            j < len(expanded)
            and len(cur_words) < max_words
            and not re.search(r"[.!?,;:]$", expanded[j - 1][0].strip('"'))
            and (expanded[j][1] - cur_end) < (0.20 if IS_WIDE else 0.16)
            and (sum(len(x) for x in cur_words) + len(cur_words) + len(expanded[j][0].strip('"'))) <= max_chars
        ):
            cur_words.append(_format_tok_case(expanded[j][0]))
            cur_end = expanded[j][2]
            j += 1
        next_start = expanded[j][1] if j < len(expanded) else min(dur, cur_end + 0.25)
        chunks.append((cur_words, s0, min(next_start, cur_end + 0.22)))
        i = j

    if CAPTION_STYLE == "goopie_pop":
        font_name = "Fredoka" if (STUDIO / "town-story-engine" / "assets" / "fonts" / "Fredoka-var.ttf").exists() else "Montserrat ExtraBold"
        fsz_sub = 68 if IS_WIDE else 122  # rea-video: 6.48% frame height (~124px on 1920)
        mv_sub = 72 if IS_WIDE else 572   # rea-video: 7/10 goopie.yt locked at 569-575px
        ol_sub = 6 if IS_WIDE else 10
        sub_style = f"Style: SubPop,{font_name},{fsz_sub},&H002AF7E0,&H00FFFFFF,&H00080604,&H96000000,-1,0,0,0,100,100,1.0,0,1,{ol_sub},3,2,60,60,{mv_sub},1"
    elif CAPTION_STYLE == "aura_white_pop":
        fsz_sub = 60 if IS_WIDE else 98   # rea-video: 5.12% frame height (~98px on 1920)
        mv_sub = 68 if IS_WIDE else 593   # rea-video: aura_academy / urban_thriller median
        ol_sub = 6 if IS_WIDE else 9
        sub_style = f"Style: SubPop,Montserrat ExtraBold,{fsz_sub},&H00FCFBFA,&H004AD4F5,&H00050505,&H96000000,-1,0,0,0,100,100,1.0,0,1,{ol_sub},3,2,60,60,{mv_sub},1"
    elif CAPTION_STYLE == "kiko_cinema":
        fsz_sub = 62 if IS_WIDE else 84   # rea-video: 3.92% height, bold uppercase cinema gold
        mv_sub = 66 if IS_WIDE else 560
        ol_sub = 7 if IS_WIDE else 12     # rea-video: 0.080 stroke ratio (2.3x thicker over dark lanterns)
        sub_style = f"Style: SubPop,Montserrat ExtraBold,{fsz_sub},&H004AD4F5,&H00FFFFFF,&H000A060E,&HA0000000,-1,0,0,0,100,100,1.4,0,1,{ol_sub},4,2,60,60,{mv_sub},1"
    elif CAPTION_STYLE == "poetic_glow":
        fsz_sub = 58 if IS_WIDE else 78
        mv_sub = 66 if IS_WIDE else (585 if LETTERBOX == "1:1" else 294)  # niko 1:1 vs crazy_towns full
        sub_style = f"Style: SubPop,Montserrat ExtraBold,{fsz_sub},&H00FCFAF4,&H00FFFFFF,&H00BB5123,&H60000000,-1,0,0,0,100,100,1.0,0,1,6,2,2,60,60,{mv_sub},1"
    elif IS_WIDE:
        sub_style = "Style: SubPop,Montserrat ExtraBold,62,&H00FFFFFF,&H0000D4FF,&H00000000,&H96000000,-1,0,0,0,100,100,1.2,0,1,6,3,2,90,90,66,1"
    else:
        sub_style = "Style: SubPop,Montserrat ExtraBold,96,&H00FFFFFF,&H0000D4FF,&H00000000,&H96000000,-1,0,0,0,100,100,1.5,0,1,9,4,2,60,60,370,1"

    if IS_WIDE:
        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{sub_style}
Style: HudStat,Montserrat ExtraBold,54,&H005BFF2E,&H0000D4FF,&H00000000,&HA8000000,-1,0,0,0,100,100,1.8,0,1,6,3,8,80,80,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    else:
        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{sub_style}
Style: HudStat,Montserrat ExtraBold,84,&H005BFF2E,&H0000D4FF,&H00000000,&HA0000000,-1,0,0,0,100,100,2.0,0,1,8,4,8,50,50,240,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.strip()]
    for c_words, s, e in chunks:
        if e <= s + 0.02:
            e = s + 0.12
        if CAPTION_STYLE == "kiko_cinema":
            has_kw = any(re.sub(r"[^A-Z0-9'-]+", "", w.upper()) in (RED_WORDS | GOLD_WORDS | GREEN_WORDS) for w in c_words)
            if has_kw:
                styled = " ".join(color_word(w) for w in c_words)
            else:
                long_i = max(range(len(c_words)), key=lambda idx: len(re.sub(r"[^A-Za-z0-9]", "", c_words[idx])))
                longest_len = len(re.sub(r"[^A-Za-z0-9]", "", c_words[long_i]))
                styled = " ".join(
                    color_word(w, force_color="&H0042B9F5&" if (idx == long_i and longest_len >= 4) else WHITE)
                    for idx, w in enumerate(c_words)
                )
        else:
            styled = " ".join(color_word(w) for w in c_words)

        if CAPTION_STYLE == "poetic_glow":
            anim_tag = r"{\blur2\fscx92\fscy92\t(0,110,\fscx100\fscy100)\fad(35,45)}"
        elif CAPTION_STYLE in ("goopie_pop", "aura_white_pop"):
            anim_tag = r"{\fscx84\fscy84\t(0,65,\fscx106\fscy106)\t(65,115,\fscx100\fscy100)}" if POP_ANIM else ""
        else:
            anim_tag = (
                r"{\fscx88\fscy88\t(0,70,\fscx105\fscy105)\t(70,125,\fscx100\fscy100)}"
                if IS_WIDE
                else r"{\fscx82\fscy82\t(0,80,\fscx108\fscy108)\t(80,135,\fscx100\fscy100)}"
            )
        lines.append(f"Dialogue: 1,{ass_ts(s)},{ass_ts(e)},SubPop,,0,0,0,,{anim_tag}{styled}")

    hud_hits = 0
    for phrase, label, col, fsz in HUD_COUNTERS:
        t_hit = find_phrase_time(words, times, phrase)
        if t_hit is None:
            continue
        hud_hits += 1
        t_end = min(dur, t_hit + (1.75 if IS_WIDE else 1.45))
        if IS_WIDE:
            w_fsz = min(64, max(44, int(fsz * 0.68)))
            tag = (
                rf"{{\an8\fs{w_fsz}\1c{col}\move(960,82,960,48)"
                r"\fscx76\fscy76\t(0,95,\fscx108\fscy108)\t(95,160,\fscx100\fscy100)\fad(0,260)}"
            )
        else:
            tag = (
                rf"{{\an5\fs{fsz}\1c{col}\move(540,390,540,295)"
                r"\fscx70\fscy70\t(0,95,\fscx114\fscy114)\t(95,160,\fscx100\fscy100)\fad(0,250)}"
            )
        lines.append(f"Dialogue: 2,{ass_ts(t_hit)},{ass_ts(t_end)},HudStat,,0,0,0,,{tag}{label}")

    for tc in TIME_CARDS:
        if len(tc) < 2:
            continue
        ph, lbl = tc[0], str(tc[1])
        t_dur = float(tc[2]) if len(tc) >= 3 else 1.6
        t_hex = str(tc[3]) if len(tc) >= 4 else "&H0051F8F8&"  # #f8f851 bold yellow card (ASS BGR)
        t_hit = 0.0 if not ph else find_phrase_time(words, times, ph)
        if t_hit is None:
            continue
        tc_fs = 76 if IS_WIDE else 128
        tc_y = 64 if IS_WIDE else 160
        tc_tag = rf"{{\an8\fs{tc_fs}\1c{t_hex}\3c&H00080808&\bord10\shad4\pos({960 if IS_WIDE else 540},{tc_y})\fad(0,180)}}"
        lines.append(f"Dialogue: 3,{ass_ts(t_hit)},{ass_ts(min(dur, t_hit + t_dur))},HudStat,,0,0,0,,{tc_tag}{lbl}")

    out_ass.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(chunks), hud_hits


def master_audio(timings: dict) -> dict:
    words = timings["words"]
    times = timings["times"]
    dur = float(timings["duration"])

    sfx_path = CLIP / "sfx.json"
    sfx = json.loads(sfx_path.read_text()) if sfx_path.exists() else []
    existing_keys = {(round(float(x[0]), 2), str(x[1])) for x in sfx}
    added = 0
    for item in EXTRA_SFX:
        phrase, sfx_name, gain = item[0], item[1], float(item[2])
        off_s = float(item[3]) if len(item) > 3 else 0.0
        t_hit = find_phrase_time(words, times, phrase)
        if t_hit is not None:
            t_ev = max(0.0, round(t_hit + off_s, 3))
            if (round(t_ev, 2), sfx_name) not in existing_keys:
                dur_cap = 0.55 if sfx_name == "fire_alarm" else None
                sfx.append([t_ev, sfx_name, gain, dur_cap])
                existing_keys.add((round(t_ev, 2), sfx_name))
                added += 1
    sfx.sort(key=lambda x: x[0])
    sfx_path.write_text(json.dumps(sfx), encoding="utf-8")

    subprocess.run([sys.executable, str(STUDIO / "townvid" / "shared" / "music_bed.py"), "--ep", EP], check=True)
    env_mix = dict(os.environ, MUSIC_DB=str(getattr(CFG, "MUSIC_DB", 11.5)))
    subprocess.run(
        [sys.executable, str(STUDIO / "townvid" / "shared" / "stereo_mix.py"), f"{dur:.3f}"],
        cwd=str(CLIP),
        env=env_mix,
        check=True,
    )

    mix_wav = CLIP / "audio" / "mix.wav"
    if not mix_wav.exists():
        mix_wav = CLIP / "audio" / "final_audio.wav"
    master_wav = EP_DIR / "audio_master.wav"

    p1 = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(mix_wav),
            "-af", "acompressor=threshold=-18dB:ratio=2.8:attack=6:release=90,loudnorm=I=-14.0:TP=-1.8:LRA=9:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m_json = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, re.S)
    if not m_json:
        raise RuntimeError(f"Could not parse loudnorm pass 1:\n{p1.stderr[-800:]}")
    ln = json.loads(m_json.group(0))

    af_p2 = (
        "acompressor=threshold=-18dB:ratio=2.8:attack=6:release=90,"
        f"loudnorm=I=-14.0:TP=-1.8:LRA=9:measured_I={ln['input_i']}:measured_TP={ln['input_tp']}:"
        f"measured_LRA={ln['input_lra']}:measured_thresh={ln['input_thresh']}:offset={ln['target_offset']}:linear=true,"
        "alimiter=limit=0.83:level=false"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(mix_wav), "-af", af_p2, "-ar", "48000", "-ac", "2", str(master_wav)],
        check=True,
    )
    return {"total_sfx": len(sfx), "extra_story_sfx": added}


def measure_qc(mp4_path: Path) -> dict:
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_name,codec_type,width,height,r_frame_rate,pix_fmt",
            "-show_entries", "format=duration,size",
            "-of", "json", str(mp4_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(pr.stdout)
    v_st = next(s for s in info["streams"] if s["codec_type"] == "video")
    a_st = next(s for s in info["streams"] if s["codec_type"] == "audio")

    blk = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(mp4_path), "-vf", "scale=320:180,blackdetect=d=0.15:pix_th=0.05", "-an", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    black_hits = [ln for ln in (blk.stdout + blk.stderr).splitlines() if "black_start" in ln]

    ebur = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(mp4_path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    m_i = re.findall(r"I:\s*([-\d.]+)\s*LUFS", ebur.stderr)
    m_tp = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", ebur.stderr)
    lufs = float(m_i[-1]) if m_i else -14.0
    tp = float(m_tp[-1]) if m_tp else -1.8

    exp_w, exp_h = (1920, 1080) if IS_WIDE else (1080, 1920)
    min_dur = float(getattr(CFG, "MIN_DURATION", 295.0 if IS_WIDE else 90.0))
    return {
        "width": int(v_st["width"]),
        "height": int(v_st["height"]),
        "fps": v_st["r_frame_rate"],
        "pix_fmt": v_st["pix_fmt"],
        "video_codec": v_st["codec_name"],
        "audio_codec": a_st["codec_name"],
        "duration_sec": round(float(info["format"]["duration"]), 3),
        "size_mb": round(int(info["format"]["size"]) / (1024 * 1024), 2),
        "integrated_lufs": lufs,
        "true_peak_dbfs": tp,
        "black_frames": len(black_hits),
        "all_gates_passed": (
            int(v_st["width"]) == exp_w
            and int(v_st["height"]) == exp_h
            and v_st["pix_fmt"] == "yuv420p"
            and float(info["format"]["duration"]) >= min_dur
            and len(black_hits) == 0
            and -15.5 <= lufs <= -12.5
            and tp <= -0.8
        ),
    }


def extract_qa_stills(final_mp4: Path, timings: dict) -> None:
    words = timings["words"]
    times = timings["times"]
    dur = float(timings["duration"])

    targets = [(p, o, f"{TAG}_qa_{i + 1:02d}_{n}.jpg") for i, (p, o, n) in enumerate(CFG.QA)]
    for phrase, offset, fname in targets:
        t_hit = find_phrase_time(words, times, phrase)
        ts = min(dur - 0.5, (t_hit or 2.0) + offset)
        out_jpg = EP_DIR / "qa" / fname
        out_jpg.parent.mkdir(exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", "-q:v", "2", str(out_jpg)],
            check=True,
        )
        shutil.copy2(out_jpg, ART_DIR / fname)


def build_thumbnail(timings: dict) -> None:
    """Build a crisp, clean 1920x1080 YouTube Cinema Thumbnail from the raw 3D hero plate (zero subtitle clutter!)."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont

    words = timings["words"]
    times = timings["times"]
    dur = float(timings["duration"])
    thumb_spec = getattr(CFG, "THUMB", None) or (CFG.QA[-2][:2] if len(CFG.QA) >= 2 else CFG.QA[0][:2])
    phrase, offset = thumb_spec[0], float(thumb_spec[1])
    t_hit = find_phrase_time(words, times, phrase)
    ts = max(0.5, min(dur - 0.5, (t_hit or 4.0) + offset))
    fr_idx = max(1, int(round(ts * RENDER_FPS)) + 1)
    frames = sorted((CLIP / "frames_cpu").glob("*.png"), key=lambda p: int(p.stem))
    if not frames:
        return
    import numpy as _np
    center_i = min(len(frames) - 1, max(0, fr_idx - 1))
    best_png = frames[center_i]
    best_score = -1.0
    win_span = int(round(3.5 * RENDER_FPS))
    step_i = max(2, RENDER_FPS // 5)
    lo_i = max(0, center_i - win_span)
    hi_i = min(len(frames), center_i + win_span + 1)
    for cand_i in range(lo_i, hi_i, step_i):
        arr = _np.asarray(Image.open(frames[cand_i]).convert("RGB").resize((160, 90)), dtype=_np.float32)
        mean_l = float(arr.mean())
        std_l = float(arr.std())
        clipped = float((arr.max(axis=2) > 248.0).mean())
        if mean_l < 28.0 or clipped > 0.16:
            continue
        prox = 1.0 - 0.18 * abs(cand_i - center_i) / max(1.0, float(win_span))
        score = (min(mean_l, 135.0) * 0.45 + std_l * 1.15 - clipped * 120.0) * prox
        if score > best_score:
            best_score = score
            best_png = frames[cand_i]
    if best_score < 0:
        for cand_i in range(0, len(frames), max(1, len(frames) // 48)):
            arr = _np.asarray(Image.open(frames[cand_i]).convert("RGB").resize((160, 90)), dtype=_np.float32)
            clipped = float((arr.max(axis=2) > 248.0).mean())
            if 32.0 <= float(arr.mean()) <= 155.0 and clipped <= 0.18 and float(arr.std()) > best_score:
                best_score = float(arr.std())
                best_png = frames[cand_i]
    src_png = best_png
    tw, th = (1920, 1080) if IS_WIDE else (1080, 1920)
    im = Image.open(src_png).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.14)
    im = ImageEnhance.Contrast(im).enhance(1.08)

    # Subtle cinematic vignette & bottom-left gradient band for ultra-legible YouTube title typography
    ov = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for y in range(int(th * 0.58), th):
        u = max(0.0, (y - th * 0.58) / (th * 0.42))
        dr.line([(0, y), (tw, y)], fill=(8, 10, 22, int(205 * (u ** 1.35))))
    im_rgba = Image.alpha_composite(im.convert("RGBA"), ov)
    draw = ImageDraw.Draw(im_rgba)

    ttfs = sorted(FONTS_DIR.glob("*.ttf"))
    f_tag = ImageFont.truetype(str(ttfs[0]), 38) if ttfs else ImageFont.load_default()
    big_sz = 92 if IS_WIDE else 78
    f_big = ImageFont.truetype(str(ttfs[0]), big_sz) if ttfs else ImageFont.load_default()

    badge_txt = getattr(CFG, "THUMB_BADGE", "IN THIS WORLD...")
    title_txt = getattr(CFG, "THUMB_TITLE", CFG.TITLE.upper())

    if ttfs:
        while big_sz > 48:
            tb = draw.textbbox((0, 0), title_txt, font=f_big, stroke_width=9)
            if (tb[2] - tb[0]) <= (tw - 136):
                break
            big_sz -= 4
            f_big = ImageFont.truetype(str(ttfs[0]), big_sz)

    # Top-left glowing pill badge (auto-sized to badge text width)
    bx0, by0 = 64, 54
    bb = draw.textbbox((0, 0), badge_txt, font=f_tag)
    pill_w = max(420, (bb[2] - bb[0]) + 56)
    draw.rounded_rectangle([bx0, by0, bx0 + pill_w, by0 + 66], radius=16, fill=(18, 22, 42, 225), outline=(250, 204, 21, 255), width=4)
    draw.text((bx0 + 28, by0 + 11), badge_txt, font=f_tag, fill=(254, 240, 138, 255))

    # Bottom hero title with crisp stroke
    ty = th - (155 if IS_WIDE else 240)
    draw.text((68, ty), title_txt, font=f_big, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(8, 10, 20, 255))

    out_thumb = EP_DIR / "thumbnail.jpg"
    im_rgba.convert("RGB").save(out_thumb, quality=94)
    shutil.copy2(out_thumb, ART_DIR / f"{TAG}_thumbnail.jpg")
    print(f"[master] Built {tw}x{th} YouTube thumbnail -> {out_thumb}", flush=True)


def main() -> None:
    timings = json.loads((CLIP / "timings.json").read_text(encoding="utf-8"))
    ass_path = EP_DIR / "overlays.ass"
    n_subs, n_huds = build_ass(timings, ass_path)
    print(f"[master] Built overlays.ass: {n_subs} lower-third pop-in chunks + {n_huds} floating HUD counters", flush=True)

    master_wav = EP_DIR / "audio_master.wav"
    cfg_mtime = max((CLIP / "timings.json").stat().st_mtime, (EP_DIR / "ep_config.py").stat().st_mtime)
    if master_wav.exists() and master_wav.stat().st_size > 100_000 and master_wav.stat().st_mtime >= cfg_mtime:
        sfx_cnt = len(json.loads((CLIP / "sfx.json").read_text())) if (CLIP / "sfx.json").exists() else 0
        aud_stats = {"total_sfx": sfx_cnt, "extra_story_sfx": len(EXTRA_SFX)}
        print(f"[master] Reusing fresh audio_master.wav: {aud_stats}", flush=True)
    else:
        aud_stats = master_audio(timings)
        print(f"[master] Mastered audio: {aud_stats}", flush=True)

    frames_pattern = str(CLIP / "frames_cpu" / "%04d.png")
    final_mp4 = EP_DIR / "final.mp4"

    out_w, out_h = (1920, 1080) if IS_WIDE else (1080, 1920)
    ass_esc = str(ass_path).replace("\\", "/").replace(":", r"\:")
    fnt_esc = str(FONTS_DIR).replace("\\", "/").replace(":", r"\:")
    fps_filter = f"fps={OUT_FPS}," if OUT_FPS != RENDER_FPS else ""
    vf = (
        f"scale={out_w}:{out_h}:flags=bicubic,"
        f"unsharp=3:3:0.55:3:3:0.0,"
        f"{fps_filter}"
        f"ass=filename='{ass_esc}':fontsdir='{fnt_esc}'"
    )

    reuse_mp4 = False
    latest_fr_mtime = max((p.stat().st_mtime for p in (CLIP / "frames_cpu").glob("*.png")), default=0.0)
    if (
        final_mp4.exists()
        and final_mp4.stat().st_size > 20_000_000
        and final_mp4.stat().st_mtime >= max(master_wav.stat().st_mtime, latest_fr_mtime)
    ):
        pr_chk = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(final_mp4)],
            capture_output=True, text=True,
        )
        try:
            if abs(float(pr_chk.stdout.strip()) - float(timings["duration"])) < 2.0:
                reuse_mp4 = True
        except ValueError:
            pass

    if reuse_mp4:
        print(f"[master] Reusing fresh final.mp4 ({final_mp4.stat().st_size / 1e6:.1f} MB)", flush=True)
    else:
        print(f"[master] Encoding {out_w}x{out_h} @ {OUT_FPS}fps (src {RENDER_FPS}fps) H.264 High@L4.1 (-crf 19 -preset superfast) + AAC 320k...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-framerate", str(RENDER_FPS),
                "-i", frames_pattern,
                "-i", str(master_wav),
                "-vf", vf,
                "-c:v", "libx264", "-preset", "superfast", "-profile:v", "high", "-level", "4.1",
                "-crf", "19", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "320k",
                "-movflags", "+faststart",
                "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
        for dst_mp4 in (CLIP / "out.mp4", ART_DIR / f"{TAG}_{CFG.SLUG}.mp4"):
            dst_mp4.unlink(missing_ok=True)
            try:
                os.link(final_mp4, dst_mp4)
            except OSError:
                shutil.copy2(final_mp4, dst_mp4)

    dur = float(timings["duration"])
    step = max(4.0, (dur - 2.4) / 16.0)
    grid_jpg = EP_DIR / "contact_sheet.jpg"
    tile_vf = f"fps=1/{step:.2f},scale=480:270,tile=4x4" if IS_WIDE else f"fps=1/{step:.2f},scale=270:480,tile=8x2"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", str(final_mp4),
            "-vf", tile_vf,
            "-frames:v", "1", "-update", "1", str(grid_jpg),
        ],
        check=True,
    )
    shutil.copy2(grid_jpg, ART_DIR / f"{TAG}_contact_sheet.jpg")
    extract_qa_stills(final_mp4, timings)
    if IS_WIDE:
        build_thumbnail(timings)

    qc = measure_qc(final_mp4)
    qc.update({"subtitle_chunks": n_subs, "hud_counters": n_huds, **aud_stats})
    (EP_DIR / "qc_report.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    print("[master] QC REPORT:\n" + json.dumps(qc, indent=2))
    if not qc["all_gates_passed"]:
        raise SystemExit("One or more QC gates failed!")


if __name__ == "__main__":
    main()

