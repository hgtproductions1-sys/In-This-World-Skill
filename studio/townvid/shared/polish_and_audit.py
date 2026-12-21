#!/usr/bin/env python3
"""12-Gate Autonomous Opus-Grade Polishing & Finalization Auditor.

Eliminates manual reliance on external Opus models for polishing & finalization by turning every
quality improvement discovered across Ep26 v1->v5 and the 23-video "In This Town" reference study
into deterministic, machine-verifiable gates with exact auto-remediation recipes.

Usage:
    python polish_and_audit.py --ep 026 --archetype kr_longform_sakuga
    python polish_and_audit.py --ep 006 --archetype bright_blox_simulator --write-report
    python polish_and_audit.py --clip /path/to/clip_dir --archetype aura_academy_awakening
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[1]
ENGINE = STUDIO / "town-story-engine"
sys.path.insert(0, str(HERE))
import town_archetypes as TA  # noqa: E402


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _norm_words(timings: dict[str, Any]) -> list[dict[str, Any]]:
    rw = timings.get("words", [])
    rt = timings.get("times", [])
    if rw and isinstance(rw[0], str):
        return [{"word": w, "start": float(t[0]), "end": float(t[1])} for w, t in zip(rw, rt)]
    return [
        {"word": str(w.get("word", "")), "start": float(w.get("start", 0.0)), "end": float(w.get("end", 0.0))}
        for w in rw
    ]


def _map_beat_words(
    plan: dict[str, Any],
    words: list[dict[str, Any]],
) -> tuple[list[list[tuple[str, float, float]]], list[float]]:
    beat_rel: list[list[tuple[str, float, float]]] = []
    beat_starts: list[float] = []
    ci = 0
    last_t = 0.0
    n_w = len(words)
    for bt in plan.get("beats", []):
        tokens = re.findall(r"[A-Za-z0-9'-]+", str(bt.get("text", "")))
        matched: list[tuple[str, float, float]] = []
        for tok in tokens:
            wl = re.sub(r"[^a-z0-9]", "", tok.lower())
            if not wl:
                continue
            limit = min(n_w, ci + 6)
            found_idx = None
            for k in range(ci, limit):
                tl = re.sub(r"[^a-z0-9]", "", words[k]["word"].lower())
                if tl == wl or (wl and tl and (wl in tl or tl in wl)):
                    found_idx = k
                    break
            if found_idx is not None:
                wobj = words[found_idx]
                matched.append((wobj["word"], float(wobj["start"]), float(wobj["end"])))
                ci = found_idx + 1
                last_t = float(wobj["end"])
        b0 = matched[0][1] if matched else last_t
        beat_starts.append(b0)
        beat_rel.append([(w, s - b0, e - b0) for w, s, e in matched])
    return beat_rel, beat_starts


def _resolve_at(at_val: Any, rel_words: list[tuple[str, float, float]]) -> float:
    if isinstance(at_val, (int, float)):
        return float(at_val)
    s = str(at_val or "0.0").strip()
    m = re.match(r"^w(\d+)([+-]\d+(?:\.\d+)?)?$", s)
    if m:
        idx = int(m.group(1))
        off = float(m.group(2)) if m.group(2) else 0.0
        base = rel_words[min(idx, len(rel_words) - 1)][1] if rel_words else 0.0
        return max(0.0, base + off)
    try:
        return float(s)
    except ValueError:
        return 0.0


def _seg_dirs(clip_dir: Path) -> list[Path]:
    for name in ("segs_cpu", "segs"):
        root = clip_dir / name
        if root.is_dir():
            dirs = [d for d in root.iterdir() if d.is_dir() and d.name.isdigit() and (d / "bake.json").exists()]
            if dirs:
                return sorted(dirs, key=lambda p: int(p.name))
    return []


def _check_gate_01_cold_open_hook(words: list[dict], bakes: list[dict], plan: dict, arch: dict) -> dict:
    if not words:
        return {"gate": "01_cold_open_hook", "status": "FAIL", "detail": "No aligned words in timings.json", "fix": "Run voice stage first."}
    fw = words[0]["start"]
    wmax = float(arch["hook_first_word_max_s"])
    # Measure first-second motion or active VFX from bake 0
    max_move = 0.0
    b0_vfx = 0
    b0_frames = bakes[0].get("frames", []) if bakes else []
    if b0_frames:
        fps = float(bakes[0].get("fps", arch["fps"]))
        end_i = min(len(b0_frames), max(2, int(round(fps * 1.1))))
        fr0 = b0_frames[0].get("actors", {})
        for aname, a0 in fr0.items():
            p0 = a0.get("loc", [0, 0, 0])
            for fr in b0_frames[:end_i]:
                ap = fr.get("actors", {}).get(aname)
                if ap:
                    d = math.dist(p0, ap.get("loc", p0))
                    max_move = max(max_move, d)
        b0_vfx = sum(
            1 for ef in bakes[0].get("effects", [])
            if str(ef.get("kind", "")).startswith(("bvfx_", "sparkle", "impact", "wave"))
            and float(ef.get("t", ef.get("at", 9.9))) <= 1.2
        )
    # Also count prop paths or action verbs in beat 0 plan
    b0_do = plan.get("beats", [{}])[0].get("do", [])
    b0_props = plan.get("beats", [{}])[0].get("props", [])
    visual_hook_ok = (max_move >= 1.5 or b0_vfx >= 1 or len(b0_props) >= 1 or len(b0_do) >= 2)
    hook_word_ok = fw <= (wmax + 0.05)
    status = "PASS" if (hook_word_ok and visual_hook_ok) else ("WARN" if (hook_word_ok or visual_hook_ok) else "FAIL")
    return {
        "gate": "01_cold_open_hook",
        "status": status,
        "detail": f"first_word_s={fw:.3f}s (max {wmax}s), b0_max_move={max_move:.2f}st, b0_early_vfx={b0_vfx}",
        "fix": "Trim leading VO silence to <=0.12s (or place huss_cc_0..2 before 'In') and trigger Beat 0 action/VFX at w0.",
    }


def _check_gate_02_pacing_and_twist_pause(words: list[dict], timings: dict, arch: dict) -> dict:
    if len(words) < 5:
        return {"gate": "02_pacing_and_twist_pause", "status": "FAIL", "detail": "Insufficient words", "fix": "Regenerate VO."}
    dur = float(timings.get("duration") or words[-1]["end"])
    speech_span = max(0.2, words[-1]["end"] - words[0]["start"])
    wpm = len(words) / (speech_span / 60.0)
    gaps = [words[i + 1]["start"] - words[i]["end"] for i in range(len(words) - 1)]
    back_gaps = gaps[len(gaps) // 2 :] if len(gaps) > 8 else gaps
    max_gap = max(gaps) if gaps else 0.0
    max_back_gap = max(back_gaps) if back_gaps else 0.0
    wlo, whi = arch["wpm_range"]
    wpm_ok = (wlo - 10.0) <= wpm <= (whi + 10.0)
    twist_ok = max_back_gap >= 0.30
    status = "PASS" if (wpm_ok and twist_ok and max_gap <= 3.5) else "WARN"
    return {
        "gate": "02_pacing_and_twist_pause",
        "status": status,
        "detail": f"WPM={wpm:.1f} (target {arch['wpm_target']}, wps_ref={arch.get('rate_wps_target', 'n/a')}), max_back_half_gap={max_back_gap:.2f}s, dur={dur:.2f}s",
        "fix": "Adjust resample lift / speech rate and insert 0.65-1.15s pause before the twist cue.",
    }


def _check_gate_03_cut_density_and_shot_length(bakes: list[dict], plan: dict, dur_s: float, arch: dict) -> dict:
    total_cuts = 0
    long_shots: list[str] = []
    plan_beats = plan.get("beats", [])
    if bakes:
        for bi, bk in enumerate(bakes):
            frs = bk.get("frames", [])
            n_fr = len(frs)
            fps = float(bk.get("fps", arch["fps"]))
            bdur = n_fr / max(fps, 1.0)
            pts: list[float] = []
            if frs and "cut" in frs[0]:
                starts = [0] + [fi for fi in range(1, n_fr) if frs[fi].get("cut") != frs[fi - 1].get("cut")] + [n_fr]
                pts = [s / max(fps, 1.0) for s in starts]
            elif bk.get("cuts"):
                cuts = bk.get("cuts", [])
                pts = sorted({float(c.get("t", c[0]) if isinstance(c, (dict, list, tuple)) else 0.0) for c in cuts} | {0.0, bdur})
            else:
                b_shots = plan_beats[bi].get("shots", []) if bi < len(plan_beats) else []
                n_s = max(1, len(b_shots))
                pts = [bdur * i / n_s for i in range(n_s + 1)]
            total_cuts += max(1, len(pts) - 1)
            for a, b in zip(pts[:-1], pts[1:]):
                if (b - a) > (arch["max_shot_s"] + 1.5) and not bk.get("slowmo"):
                    long_shots.append(f"B{bi:02d}:{b - a:.1f}s")
    else:
        for bi, bt in enumerate(plan_beats):
            total_cuts += max(1, len(bt.get("shots", [])))
    cpm = total_cuts / max(dur_s / 60.0, 0.05)
    min_cpm = arch["cuts_per_min_target"] * 0.65
    status = "PASS" if (cpm >= min_cpm and len(long_shots) <= 4) else ("WARN" if cpm >= min_cpm * 0.7 else "FAIL")
    return {
        "gate": "03_cut_density_and_shot_length",
        "status": status,
        "detail": f"cuts={total_cuts} ({cpm:.1f}/min vs floor {min_cpm:.1f}/min), long_static_shots={len(long_shots)}",
        "fix": "Add reaction punch-ins / OTS shots so every beat has >= 2 shots or continuous dolly/orbit motion.",
    }


def _check_gate_04_zero_statue_windows(bakes: list[dict], plan: dict, arch: dict) -> dict:
    if not bakes:
        return {"gate": "04_zero_statue_windows", "status": "WARN", "detail": "No baked segments found on disk to measure", "fix": "Bake segments first."}
    tot_w = 0
    mov_w = 0
    still_examples: list[str] = []
    beats = plan.get("beats", [])
    for bi, bk in enumerate(bakes):
        frames = bk.get("frames", [])
        if not frames:
            continue
        fps = int(bk.get("fps", arch["fps"]))
        b_meta = beats[bi] if bi < len(beats) else {}
        still_set = set(b_meta.get("still_actors") or [])
        present = list(frames[0].get("actors", {}).keys())
        focus = b_meta.get("focus") or (present[0] if present else "")
        win = max(6, int(round(0.8 * fps)))
        step = max(4, int(round(0.6 * fps)))
        for f0 in range(0, max(1, len(frames) - win + 1), step):
            f1 = min(len(frames), f0 + win)
            if f1 - f0 < max(4, fps // 3):
                continue
            tot_w += 1
            best_deg, best_disp = 0.0, 0.0
            has_talk = False
            for ch_id in present:
                poses = [fr["actors"][ch_id] for fr in frames[f0:f1] if ch_id in fr.get("actors", {}) and fr["actors"][ch_id].get("vis", True)]
                if len(poses) < 2:
                    continue
                disp = math.sqrt(
                    (max(p["loc"][0] for p in poses) - min(p["loc"][0] for p in poses)) ** 2
                    + (max(p["loc"][1] for p in poses) - min(p["loc"][1] for p in poses)) ** 2
                    + (max(p["loc"][2] for p in poses) - min(p["loc"][2] for p in poses)) ** 2
                )
                max_j = 0.0
                for jk in poses[0].get("joints", {}).keys():
                    vals = [p["joints"][jk] for p in poses if jk in p.get("joints", {})]
                    if vals:
                        for d in range(len(vals[0])):
                            col = [math.degrees(float(vv[d])) for vv in vals]
                            max_j = max(max_j, max(col) - min(col))
                yaws = [math.degrees(float(p.get("yaw", 0.0))) for p in poses]
                max_j = max(max_j, max(yaws) - min(yaws))
                best_deg = max(best_deg, max_j)
                best_disp = max(best_disp, disp)
                if any("_talk_" in str(p.get("face", "")) for p in poses):
                    has_talk = True
            if focus in still_set or best_deg >= 1.4 or best_disp >= 0.07 or has_talk:
                mov_w += 1
            else:
                still_examples.append(f"B{bi:02d}[{f0/fps:.1f}s]")
    pct = 100.0 * mov_w / max(1, tot_w)
    status = "PASS" if pct >= 95.0 else ("WARN" if pct >= 85.0 else "FAIL")
    return {
        "gate": "04_zero_statue_windows",
        "status": status,
        "detail": f"active_windows={mov_w}/{tot_w} ({pct:.1f}%), still_samples={still_examples[:6]}",
        "fix": "Ensure r6_alive living_hold_layer + speaking gestures cover all beats.",
    }


def _check_gate_05_combat_facing_and_standoff(
    bakes: list[dict],
    plan: dict,
    arch: dict,
    beat_words: list[list[tuple[str, float, float]]] | None = None,
) -> dict:
    if not bakes:
        return {"gate": "05_combat_facing_and_standoff", "status": "WARN", "detail": "No baked segments found", "fix": "Bake segments first."}
    combat_checked = 0
    bad_facing: list[str] = []
    bad_standoff: list[str] = []
    bad_spec: list[str] = []
    beats = plan.get("beats", [])
    combat_verbs = ("exchange_flurry", "blitz_strike", "blade_clash", "parry_counter", "slap")
    loc_verbs = ("walk", "run", "sprint", "move_to")
    for bi, bk in enumerate(bakes):
        b_meta = beats[bi] if bi < len(beats) else {}
        rel_words = beat_words[bi] if (beat_words and bi < len(beat_words)) else []
        combat_events: list[tuple[str, str, float, float]] = []
        loc_events: list[tuple[str, float]] = []
        combatants: set[str] = set()
        for d in b_meta.get("do", []):
            verb = str(d.get("do", ""))
            t_v0 = _resolve_at(d.get("at", 0.0), rel_words)
            if verb in combat_verbs:
                a_id = str(d.get("who", ""))
                b_id = str(d.get("target") or d.get("attacker") or "")
                if a_id and b_id and a_id != b_id:
                    if verb == "exchange_flurry":
                        v_dur = float(d.get("exchanges", 3)) * float(d.get("gap", 0.44)) + 0.50
                    elif verb in ("blade_clash", "parry_counter"):
                        v_dur = float(d.get("dur", 0.7)) + 0.35
                    else:
                        v_dur = float(d.get("dur", 0.28)) + 0.45
                    combat_events.append((a_id, b_id, t_v0, v_dur))
                    combatants.update((a_id, b_id))
            elif verb in loc_verbs:
                who_loc = str(d.get("who", ""))
                if who_loc:
                    loc_events.append((who_loc, t_v0))
        if not combat_events:
            continue
        combat_checked += 1
        frames = bk.get("frames", [])
        fps = max(1, int(bk.get("fps", arch["fps"])))
        bdur = len(frames) / fps
        for idx, (a_id, b_id, t_v0, v_dur) in enumerate(combat_events):
            t_end = min(bdur, t_v0 + v_dur)
            for idx2, (a2, b2, tv2, _) in enumerate(combat_events):
                if idx2 != idx and tv2 > t_v0 + 0.05:
                    if (a2 == a_id and b2 != b_id) or (a2 == b_id and b2 != a_id):
                        t_end = min(t_end, tv2 - 0.05)
            for who_loc, t_loc in loc_events:
                if who_loc in (a_id, b_id) and t_loc > t_v0 + 0.20:
                    t_end = min(t_end, t_loc - 0.05)
            f0 = max(0, int(round((t_v0 + 0.08) * fps)))
            f1 = min(len(frames), int(round(max(t_v0 + 0.20, t_end) * fps)))
            min_d = 999.0
            dots_ok, dots_tot = 0, 0
            for fr in frames[f0:f1]:
                pa, pb = fr.get("actors", {}).get(a_id), fr.get("actors", {}).get(b_id)
                if not (pa and pb and pa.get("vis", True) and pb.get("vis", True)):
                    continue
                dx = float(pb["loc"][0]) - float(pa["loc"][0])
                dy = float(pb["loc"][1]) - float(pa["loc"][1])
                d_ab = math.hypot(dx, dy)
                min_d = min(min_d, d_ab)
                if d_ab >= 1e-3:
                    ux, uy = dx / d_ab, dy / d_ab
                    ya, yb = float(pa.get("yaw", 0.0)), float(pb.get("yaw", 0.0))
                    da = (-math.sin(ya)) * ux + math.cos(ya) * uy
                    db = (-math.sin(yb)) * (-ux) + math.cos(yb) * (-uy)
                    dots_tot += 1
                    if da >= 0.72 and db >= 0.72:
                        dots_ok += 1
            pair_lbl = "<->".join(sorted((a_id, b_id)))
            if min_d < 1.25:
                bad_standoff.append(f"B{bi:02d}:{pair_lbl}={min_d:.2f}st")
            if dots_tot >= 4 and (dots_ok / dots_tot) < 0.80:
                bad_facing.append(f"B{bi:02d}:{pair_lbl}={dots_ok}/{dots_tot}")
        if str(b_meta.get("mode", "")) == "duel" and frames and combatants:
            present = list(frames[0].get("actors", {}).keys())
            for sp in [c for c in present if c not in combatants]:
                sp_dots: list[float] = []
                for fr in frames[1::max(1, fps // 6)]:
                    ps = fr.get("actors", {}).get(sp)
                    if not ps or not ps.get("vis", True):
                        continue
                    c_pts = [fr["actors"][c]["loc"] for c in combatants if c in fr["actors"] and fr["actors"][c].get("vis", True)]
                    if not c_pts:
                        continue
                    mx = sum(float(p[0]) for p in c_pts) / len(c_pts)
                    my = sum(float(p[1]) for p in c_pts) / len(c_pts)
                    dx, dy = mx - float(ps["loc"][0]), my - float(ps["loc"][1])
                    dist = math.hypot(dx, dy)
                    if dist >= 0.4:
                        ys = float(ps.get("yaw", 0.0))
                        sp_dots.append((-math.sin(ys)) * (dx / dist) + math.cos(ys) * (dy / dist))
                if sp_dots and (sum(sp_dots) / len(sp_dots)) < 0.30:
                    bad_spec.append(f"B{bi:02d}:{sp}")
    status = "PASS" if (not bad_standoff and len(bad_facing) <= 1 and len(bad_spec) <= 1) else "FAIL"
    return {
        "gate": "05_combat_facing_and_standoff",
        "status": status,
        "detail": f"combat_beats={combat_checked}, facing_errs={len(bad_facing)} {bad_facing[:3]}, standoff_errs={len(bad_standoff)} {bad_standoff[:3]}, spec_errs={len(bad_spec)}",
        "fix": "Run r6_alive._enforce_duel_facing and clamp MIN_COMBAT_STANDOFF = 1.62 in sakuga_combat.py.",
    }


def _check_gate_06_camera_framing_and_obstruction(clip_dir: Path, ep_dir: Path | None) -> dict:
    sc_paths = [
        STUDIO / "colab" / "shotcheck.json",
        clip_dir / "shotcheck.json",
    ]
    if ep_dir:
        sc_paths.insert(0, ep_dir / "shotcheck.json")
    found = next((p for p in sc_paths if p.exists()), None)
    if found:
        data = json.loads(found.read_text(encoding="utf-8"))
        # Ignore benign MILD BACK/TINY counts if BLOCK/SETBLOCK/CLUTTER/CHECKFAIL == 0
        hard_errs = []
        for seg_k, msgs in data.items():
            if not isinstance(msgs, list):
                continue
            for m in msgs:
                if any(tag in str(m) for tag in ("BLOCK", "SETBLOCK", "CLUTTER", "INSIDE", "CHECKFAIL")):
                    hard_errs.append(f"B{seg_k}:{str(m)[:80]}")
        status = "PASS" if not hard_errs else "FAIL"
        return {
            "gate": "06_camera_framing_and_obstruction",
            "status": status,
            "detail": f"source={found.name}, hard_obstruction_errs={len(hard_errs)} {hard_errs[:4]}",
            "fix": "Run shot_tuner.py to emit shot_fix_vN.json, rebuild episode, and verify with shotcheck_all.py.",
        }
    return {
        "gate": "06_camera_framing_and_obstruction",
        "status": "WARN",
        "detail": "No cached shotcheck.json found (run shotcheck_all.py to populate)",
        "fix": "Run shotcheck_all.py and resolve any BLOCK/SETBLOCK/CLUTTER errors with shot_tuner.py.",
    }


def _check_gate_07_dialogue_lipsync_and_faces(bakes: list[dict], plan: dict) -> dict:
    if not bakes:
        return {"gate": "07_dialogue_lipsync_and_faces", "status": "WARN", "detail": "No bakes available", "fix": "Bake scene first."}
    lip_errs: list[str] = []
    dialogue_beats = 0
    beats = plan.get("beats", [])
    for bi, bk in enumerate(bakes):
        b_meta = beats[bi] if bi < len(beats) else {}
        txt = str(b_meta.get("text", ""))
        spk = str(b_meta.get("speaker", "")).lower()
        visemes = {
            str(a.get("face", ""))
            for fr in bk.get("frames", [])
            for a in fr.get("actors", {}).values()
            if "_talk_" in str(a.get("face", ""))
        }
        if spk == "system":
            if visemes:
                lip_errs.append(f"B{bi:02d} [SYSTEM] flapped lips: {sorted(visemes)}")
        elif '"' in txt and any(b_meta.get(k) for k in ("speaker", "dialogue_actor", "dialogue")):
            dialogue_beats += 1
            if len(visemes) < 2:
                lip_errs.append(f"B{bi:02d} dialogue missing multi-viseme lipsync ({len(visemes)})")
    status = "PASS" if not lip_errs else "FAIL"
    return {
        "gate": "07_dialogue_lipsync_and_faces",
        "status": status,
        "detail": f"voiced_dialogue_beats={dialogue_beats}, lip_errors={len(lip_errs)} {lip_errs[:4]}",
        "fix": "Apply lip_sync.py RMS-gated talk visemes strictly on quoted dialogue spans (never [SYSTEM]).",
    }


def _check_gate_08_vfx_readability(bakes: list[dict], plan: dict) -> dict:
    vfx_tot = 0
    oversized: list[str] = []
    for bi, bk in enumerate(bakes):
        for ef in bk.get("effects", []):
            kind = str(ef.get("kind", ""))
            if kind.startswith("bvfx_"):
                vfx_tot += 1
                if kind == "bvfx_aura_pillar" and float(ef.get("radius", 1.0)) > 2.05:
                    oversized.append(f"B{bi:02d}:aura_pillar_r={ef.get('radius')}")
    if vfx_tot == 0:
        for bi, bt in enumerate(plan.get("beats", [])):
            vfx_tot += len(bt.get("vfx", [])) + sum(1 for p in bt.get("props", []) if str(p.get("style", "")).startswith("fx_"))
    status = "PASS" if not oversized else "WARN"
    return {
        "gate": "08_vfx_readability",
        "status": status,
        "detail": f"total_vfx={vfx_tot}, oversized_face_occluders={len(oversized)} {oversized[:4]}",
        "fix": "Clamp aura pillar radius <= 1.6-2.0 and use hollow fresnel_dome_mat (use_backface_culling=True).",
    }


def _sample_luma_stats_from_frames_or_mp4(
    frames_dir: Path | None,
    mp4_path: Path | None,
    samples_n: int,
) -> list[tuple[int, float, float]]:
    """Return list of (sample_idx, mean_luma, p90_luma) without requiring cv2."""
    results: list[tuple[int, float, float]] = []
    try:
        import cv2  # type: ignore
        import numpy as np  # type: ignore
        has_cv2 = True
    except ImportError:
        cv2 = None
        np = None
        has_cv2 = False

    if frames_dir is not None:
        pngs = sorted(frames_dir.glob("*.png"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0)
        step = max(1, len(pngs) // 48)
        for bi, p in enumerate(pngs[::step]):
            if has_cv2:
                im = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
                if im is not None:
                    results.append((bi, float(im.mean()), float(np.percentile(im, 90))))
            else:
                from PIL import Image
                im = Image.open(p).convert("L").resize((160, 90))
                px = sorted(im.getdata())
                results.append((bi, sum(px) / len(px), float(px[int(0.9 * (len(px) - 1))])))
        return results

    if mp4_path is None:
        return results

    if has_cv2:
        cap = cv2.VideoCapture(str(mp4_path))
        n_tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        for si in range(samples_n):
            fidx = min(n_tot - 2, max(1, int((si + 0.5) * n_tot / samples_n)))
            cap.set(cv2.CAP_PROP_POS_FRAMES, fidx)
            ok, fr = cap.read()
            if ok:
                gray = cv2.cvtColor(cv2.resize(fr, (160, 90)), cv2.COLOR_BGR2GRAY)
                results.append((si, float(gray.mean()), float(np.percentile(gray, 90))))
        cap.release()
        return results

    import subprocess
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
            str(mp4_path),
        ],
        capture_output=True, text=True, check=False,
    )
    dur_sec = float(pr.stdout.strip() or 60.0)
    fps_sample = max(0.05, samples_n / max(dur_sec, 1.0))
    ff = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(mp4_path),
            "-vf", f"fps={fps_sample:.5f},scale=160:90,format=gray",
            "-frames:v", str(samples_n), "-f", "rawvideo", "-",
        ],
        capture_output=True, check=False,
    )
    frame_bytes = 160 * 90
    raw = ff.stdout
    for si in range(len(raw) // frame_bytes):
        chunk = sorted(raw[si * frame_bytes : (si + 1) * frame_bytes])
        results.append((si, sum(chunk) / frame_bytes, float(chunk[int(0.9 * (frame_bytes - 1))])))
    return results


def _check_gate_09_mobile_luma_floor(clip_dir: Path, ep_dir: Path | None, bakes: list[dict], arch: dict) -> dict:
    floor = float(arch["luma_floor"])
    mp4_cands = []
    if ep_dir and (ep_dir / "final.mp4").exists():
        mp4_cands.append(ep_dir / "final.mp4")
    if (clip_dir / "out.mp4").exists():
        mp4_cands.append(clip_dir / "out.mp4")

    frames_dir = None
    for dn in ("frames_cpu", "frames"):
        if (clip_dir / dn).is_dir() and any((clip_dir / dn).glob("*.png")):
            frames_dir = clip_dir / dn
            break

    samples_n = min(64, max(16, len(bakes) or 32))
    stats = _sample_luma_stats_from_frames_or_mp4(
        frames_dir, mp4_cands[0] if mp4_cands else None, samples_n
    )
    if not stats:
        return {
            "gate": "09_mobile_luma_floor",
            "status": "WARN",
            "detail": f"No rendered frames or MP4 found yet (target hero floor >= {floor}/255)",
            "fix": "After GPU render or pregrade, re-run polish_and_audit to verify zero dark segments < floor.",
        }

    sample_lumas = [m for _, m, _ in stats]
    true_black = sum(1 for _, m, _ in stats if m < 3.0)
    crushed_dark = [(si, round(m, 1)) for si, m, p90 in stats if m < 14.0 and p90 < 35.0]
    dark_beats = [(si, round(m, 1)) for si, m, _ in stats if m < floor]
    min_l = min(sample_lumas)
    med_l = sorted(sample_lumas)[len(sample_lumas) // 2]

    # Atmospheric night/storm beats with readable rim/VFX highlights (p90 >= 40) are allowed
    # in moody/cinema archetypes (floor <= 50) as long as episode median >= floor and zero frames are crushed.
    rim_contrast_ok = all(p90 >= 40.0 for _, m, p90 in stats if m < floor)
    dark_ratio = len(dark_beats) / len(stats)
    if true_black == 0 and len(crushed_dark) == 0 and med_l >= floor and (
        len(dark_beats) == 0 or (floor <= 50.0 and rim_contrast_ok and dark_ratio <= 0.30)
    ):
        status = "PASS"
    elif true_black == 0 and len(crushed_dark) <= 1 and med_l >= floor * 0.85 and dark_ratio <= 0.35:
        status = "WARN"
    else:
        status = "FAIL"

    return {
        "gate": "09_mobile_luma_floor",
        "status": status,
        "detail": (
            f"min_luma={min_l:.1f}, median_luma={med_l:.1f}, floor={floor}, "
            f"true_black={true_black}, crushed={len(crushed_dark)}, below_floor={dark_beats[:5]}"
        ),
        "fix": "Lift set look exposure/ambient (looks_v5.py / sets.py) and re-render dark segments via colab_pass2.py.",
    }


def _check_gate_10_sfx_density_and_music_dynamics(clip_dir: Path, cfg: Any, dur_s: float, arch: dict) -> dict:
    sfx_p = clip_dir / "sfx.json"
    sfx_n = len(json.loads(sfx_p.read_text(encoding="utf-8"))) if sfx_p.exists() else len(getattr(cfg, "EXTRA_SFX", []))
    per_10s = sfx_n / max(dur_s / 10.0, 0.1)
    has_music = bool(getattr(cfg, "MUSIC", None)) or (clip_dir / "audio" / "music.wav").exists() or (clip_dir / "audio" / "music.mp3").exists()
    target = float(arch["sfx_per_10s_target"])
    ok_sfx = per_10s >= target * 0.60
    status = "PASS" if (ok_sfx and has_music) else "WARN"
    return {
        "gate": "10_sfx_density_and_music_dynamics",
        "status": status,
        "detail": f"sfx_events={sfx_n} ({per_10s:.1f}/10s vs total {target:.1f}/10s | BandIt_ref={arch.get('sfx_isolated_target', 'n/a')}/10s), music_configured={has_music}",
        "fix": "Add transition/impact/UI SFX cues to EXTRA_SFX and configure music phases + silence_drop in ep_config.py.",
    }


def _check_gate_11_captions_safe_zone(ep_dir: Path | None, cfg: Any, arch: dict) -> dict:
    ass_p = (ep_dir / "overlays.ass") if ep_dir else None
    if ass_p and ass_p.exists():
        txt = ass_p.read_text(encoding="utf-8", errors="replace")
        m_sub = re.search(r"Style:\s*SubPop,[^,\n]*,\d+,.*?,(\d+),1\s*$", txt, re.MULTILINE)
        margin_v = int(m_sub.group(1)) if m_sub else 0
        dlg_lines = sum(1 for ln in txt.splitlines() if ln.startswith("Dialogue: 1,"))
        min_mv = 50 if arch["aspect"] == "16:9" else 320
        ok = (margin_v >= min_mv and dlg_lines >= 10)
        return {
            "gate": "11_captions_safe_zone",
            "status": "PASS" if ok else "FAIL",
            "detail": f"overlays.ass lines={dlg_lines}, MarginV={margin_v} (min {min_mv}, ref={arch.get('caption_margin_v_1920', 'n/a')}), style={getattr(cfg, 'CAPTION_STYLE', arch['caption_style'])}",
            "fix": "Run master.py build_ass() with safe MarginV (>=66 wide / >=370 portrait).",
        }
    return {
        "gate": "11_captions_safe_zone",
        "status": "WARN",
        "detail": f"overlays.ass not yet generated; configured CAPTION_STYLE={getattr(cfg, 'CAPTION_STYLE', arch['caption_style'])}",
        "fix": "Run master.py to burn safe-zone captions.",
    }


def _check_gate_12_broadcast_master_qc(ep_dir: Path | None, clip_dir: Path) -> dict:
    qc_p = (ep_dir / "qc_report.json") if ep_dir else None
    if qc_p and qc_p.exists():
        qc = json.loads(qc_p.read_text(encoding="utf-8"))
        ok = bool(qc.get("all_gates_passed")) and qc.get("black_frames", 0) == 0 and -15.5 <= float(qc.get("integrated_lufs", -99)) <= -12.5
        return {
            "gate": "12_broadcast_master_qc",
            "status": "PASS" if ok else "FAIL",
            "detail": (
                f"{qc.get('width')}x{qc.get('height')} @ {qc.get('fps')}, "
                f"dur={qc.get('duration_sec')}s, {qc.get('integrated_lufs')} LUFS / {qc.get('true_peak_dbfs')} dBFS, "
                f"black_frames={qc.get('black_frames')}, all_gates_passed={qc.get('all_gates_passed')}"
            ),
            "fix": "Re-run master.py two-pass loudnorm and check frames for black drops.",
        }
    return {
        "gate": "12_broadcast_master_qc",
        "status": "WARN",
        "detail": "qc_report.json not yet written (run master.py to generate final master & QC report)",
        "fix": "Run master.py --ep <EP> to produce final.mp4 + qc_report.json.",
    }


def audit_episode(
    ep: str | None = None,
    clip_path: str | None = None,
    ep_dir_path: str | None = None,
    archetype: str | None = None,
) -> dict[str, Any]:
    ep_dir: Path | None = Path(ep_dir_path) if ep_dir_path else (STUDIO / "townvid" / "episodes" / ep if ep else None)
    cfg = _load_mod("ep_config", ep_dir / "ep_config.py") if (ep_dir and (ep_dir / "ep_config.py").exists()) else None
    clip_dir = Path(clip_path) if clip_path else (ENGINE / "bounce" / "clips" / getattr(cfg, "CLIP", ""))
    if not clip_dir.exists():
        raise FileNotFoundError(f"Clip directory not found: {clip_dir}")

    arch_name = archetype or getattr(cfg, "ARCHETYPE", None)
    if not arch_name:
        aspect = getattr(cfg, "ASPECT", "9:16")
        arch_name = "kr_longform_sakuga" if aspect == "16:9" else "bright_blox_simulator"
    arch = TA.get_archetype(arch_name)

    plan = json.loads((clip_dir / "plan.json").read_text(encoding="utf-8")) if (clip_dir / "plan.json").exists() else {"beats": []}
    timings = json.loads((clip_dir / "timings.json").read_text(encoding="utf-8")) if (clip_dir / "timings.json").exists() else {}
    words = _norm_words(timings)
    dur_s = float(timings.get("duration") or (words[-1]["end"] if words else 60.0))

    bakes = [json.loads((d / "bake.json").read_text(encoding="utf-8")) for d in _seg_dirs(clip_dir)]
    beat_words, _ = _map_beat_words(plan, words)

    gates = [
        _check_gate_01_cold_open_hook(words, bakes, plan, arch),
        _check_gate_02_pacing_and_twist_pause(words, timings, arch),
        _check_gate_03_cut_density_and_shot_length(bakes, plan, dur_s, arch),
        _check_gate_04_zero_statue_windows(bakes, plan, arch),
        _check_gate_05_combat_facing_and_standoff(bakes, plan, arch, beat_words=beat_words),
        _check_gate_06_camera_framing_and_obstruction(clip_dir, ep_dir),
        _check_gate_07_dialogue_lipsync_and_faces(bakes, plan),
        _check_gate_08_vfx_readability(bakes, plan),
        _check_gate_09_mobile_luma_floor(clip_dir, ep_dir, bakes, arch),
        _check_gate_10_sfx_density_and_music_dynamics(clip_dir, cfg, dur_s, arch),
        _check_gate_11_captions_safe_zone(ep_dir, cfg, arch),
        _check_gate_12_broadcast_master_qc(ep_dir, clip_dir),
    ]
    fails = [g for g in gates if g["status"] == "FAIL"]
    warns = [g for g in gates if g["status"] == "WARN"]
    passes = [g for g in gates if g["status"] == "PASS"]
    return {
        "episode": ep,
        "clip": str(clip_dir),
        "archetype": arch_name,
        "baked_segments": len(bakes),
        "duration_s": round(dur_s, 2),
        "summary": {"pass": len(passes), "warn": len(warns), "fail": len(fails)},
        "gates": gates,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="12-Gate Autonomous Opus-Grade Polishing & Finalization Audit")
    ap.add_argument("--ep", help="Episode folder ID under townvid/episodes/ (e.g. 026 or 006)")
    ap.add_argument("--clip", help="Explicit bounce clip directory path")
    ap.add_argument("--ep-dir", help="Explicit episode directory containing ep_config.py / overlays.ass")
    ap.add_argument("--archetype", help="Target archetype preset name from town_archetypes.py")
    ap.add_argument("--write-report", action="store_true", help="Write polish_report.json to episode or clip folder")
    ap.add_argument("--json-out", help="Write report JSON to explicit path")
    args = ap.parse_args()

    if not args.ep and not args.clip:
        ap.error("Specify --ep <ID> or --clip <path>")

    rep = audit_episode(ep=args.ep, clip_path=args.clip, ep_dir_path=args.ep_dir, archetype=args.archetype)
    print(f"[polish_and_audit] ep={rep['episode']} archetype={rep['archetype']} baked_segs={rep['baked_segments']} dur={rep['duration_s']}s")
    print(f"[polish_and_audit] SUMMARY: PASS={rep['summary']['pass']} WARN={rep['summary']['warn']} FAIL={rep['summary']['fail']}")
    for g in rep["gates"]:
        print(f"  [{g['status']:4s}] {g['gate']:34s} | {g['detail']}")
        if g["status"] in ("FAIL", "WARN"):
            print(f"          FIX: {g['fix']}")

    if args.write_report:
        target_dir = Path(args.ep_dir) if args.ep_dir else (STUDIO / "townvid" / "episodes" / args.ep if args.ep else Path(rep["clip"]))
        out_p = target_dir / "polish_report.json"
        out_p.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"[polish_and_audit] Wrote {out_p}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"[polish_and_audit] Wrote {args.json_out}")

    if rep["summary"]["fail"] > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
