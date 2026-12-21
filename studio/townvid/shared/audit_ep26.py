#!/usr/bin/env python3
"""Thorough Quantitative Bake, Continuous-Motion, VFX & Phrase-Cue Audit for Episode 026 v2."""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"

VALID_BVFX = {
    "bvfx_slash_wave",
    "bvfx_solar_judgment",
    "bvfx_severance_dome",
    "bvfx_calamity_beam",
    "bvfx_sovereign_halo",
    "bvfx_system_holo",
    "bvfx_clash_burst",
    "bvfx_aura_pillar",
    "bvfx_black_flash",
    "bvfx_cursed_aura",
    "bvfx_domain_barrier",
}

_G_STORY = None
_G_PLAN = None


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _init_worker(clip_dir_s: str, aspect: str, render_fps: int) -> None:
    global _G_STORY, _G_PLAN, _G_FPS
    _G_FPS = int(render_fps)
    os.environ["BOUNCE_FPS"] = str(_G_FPS)
    if aspect == "16:9":
        os.environ["TSE_ASPECT"] = "16:9"
    sys.path[:0] = [
        str(ENGINE / "bounce" / "core"),
        str(ENGINE / "bounce" / "moves"),
        str(ENGINE / "bounce" / "camera"),
        str(ENGINE / "bounce" / "tools"),
        str(STUDIO / "townvid" / "shared"),
    ]
    cd = Path(clip_dir_s)
    _G_STORY = _load_mod("story_ep", cd / "story.py")
    import plan_story  # noqa: E402
    _G_PLAN = plan_story.Plan(str(cd)).p


def _audit_one_seg(idx: int) -> dict:
    import plan_story  # noqa: E402

    fps = int(_G_FPS)
    sc = _G_STORY.build(idx)
    data = sc.bake(fps)
    frames = data["frames"]
    n_fr = len(frames)
    assert n_fr >= 5, f"Seg {idx} has too few frames ({n_fr})"

    b_plan = _G_PLAN["beats"][idx]
    place_map = b_plan.get("place") or b_plan.get("where") or {}
    present_chars = list(frames[0]["actors"].keys()) if frames else list(place_map.keys())
    focus_char = b_plan.get("focus") or (present_chars[0] if present_chars else "")
    if focus_char not in present_chars and present_chars:
        focus_char = present_chars[0]
    still_set = set(b_plan.get("still_actors") or [])
    mode = str(b_plan.get("mode") or "")

    seg_vfx = [e for e in data.get("effects", []) if str(e.get("kind", "")).startswith("bvfx_")]
    vfx_errors: list[str] = []
    seg_dur = n_fr / float(fps)
    for vi, vx in enumerate(seg_vfx):
        kind = vx.get("kind", "")
        if kind not in VALID_BVFX:
            vfx_errors.append(f"Seg {idx:02d} vfx[{vi}]: invalid kind '{kind}'")
        t_at = float(vx.get("t", vx.get("at", 0.0)))
        v_dur = float(vx.get("dur", 0.5))
        if v_dur <= 0.05:
            vfx_errors.append(f"Seg {idx:02d} vfx[{vi}] ({kind}): too short dur={v_dur}")
        if t_at > seg_dur + 0.2:
            vfx_errors.append(f"Seg {idx:02d} vfx[{vi}] ({kind}): starts at {t_at:.2f}s > seg_dur {seg_dur:.2f}s")

    # Fight facing, zero pass-through, and spectator spatial clarity checks
    facing_errors: list[str] = []
    standoff_errors: list[str] = []
    spectator_errors: list[str] = []
    f0_seg, _ = _G_STORY.frames_of(b_plan["_t0"], b_plan["_t1"])
    t0_seg = f0_seg / float(fps)

    combat_verbs = []
    duel_pairs: set[tuple[str, str]] = set()
    combatants: set[str] = set()
    for d in b_plan.get("do", []):
        kind_d = d.get("do")
        if kind_d in ("exchange_flurry", "blitz_strike", "blade_clash", "parry_counter"):
            a_id = d.get("who", "")
            b_id = d.get("target") or d.get("attacker") or ""
            if a_id in present_chars and b_id in present_chars and a_id != b_id:
                t_v = max(0.0, float(plan_story._at(b_plan, d.get("at", 0.0), t0_seg)))
                if kind_d == "exchange_flurry":
                    vdur = int(d.get("exchanges", 2)) * float(d.get("gap", 0.42)) + 0.12
                elif kind_d == "blade_clash":
                    vdur = float(d.get("hold", 1.5)) + 0.20
                elif kind_d == "blitz_strike":
                    vdur = float(d.get("dur", 0.25)) + 0.35
                else:
                    vdur = float(d.get("delay", 0.20)) + 0.40
                combat_verbs.append((a_id, b_id, t_v, min(seg_dur - 0.04, t_v + vdur)))
                duel_pairs.add(tuple(sorted((a_id, b_id))))
                combatants.update((a_id, b_id))

    for vi, (a_id, b_id, t_v0, t_v1) in enumerate(combat_verbs):
        # Clamp engagement check before actor switches to a different opponent
        t_end = t_v1
        for a2, b2, tv2, _ in combat_verbs[vi + 1 :]:
            if a2 == a_id and b2 != b_id:
                t_end = min(t_end, max(t_v0 + 0.12, tv2 - 0.05))
                break
        dots_ok = 0
        dots_tot = 0
        min_d_ab = 999.0
        min_d_dot = 1.0
        for fr in frames:
            tf = float(fr["t"])
            if tf < t_v0 + 0.08 or tf > t_end:
                continue
            pa = fr["actors"].get(a_id)
            pb = fr["actors"].get(b_id)
            if not pa or not pb or not pa.get("vis", True) or not pb.get("vis", True):
                continue
            dx = float(pb["loc"][0]) - float(pa["loc"][0])
            dy = float(pb["loc"][1]) - float(pa["loc"][1])
            dist = math.hypot(dx, dy)
            min_d_ab = min(min_d_ab, dist)
            if dist < 1e-3:
                continue
            ux, uy = dx / dist, dy / dist
            ya = float(pa.get("yaw", 0.0))
            yb = float(pb.get("yaw", 0.0))
            da = (-math.sin(ya)) * ux + math.cos(ya) * uy
            db = (-math.sin(yb)) * (-ux) + math.cos(yb) * (-uy)
            min_d_dot = min(min_d_dot, da, db)
            dots_tot += 1
            if da >= 0.78 and db >= 0.78:
                dots_ok += 1
        if dots_tot >= 2 and (dots_ok / float(dots_tot)) < 0.90:
            facing_errors.append(
                f"Seg {idx:02d} ({a_id}<->{b_id} [{t_v0:.2f}..{t_end:.2f}s]): "
                f"only {dots_ok}/{dots_tot} frames mutually facing (min_dot={min_d_dot:.2f})"
            )
        if min_d_ab < 1.25:
            standoff_errors.append(f"Seg {idx:02d} ({a_id}<->{b_id}): pass-through dist={min_d_ab:.2f}m < 1.25m")

    if mode == "duel":
        for a_id, b_id in sorted(duel_pairs):
            min_beat_dist = 999.0
            for fr in frames:
                pa, pb = fr["actors"].get(a_id), fr["actors"].get(b_id)
                if pa and pb and pa.get("vis", True) and pb.get("vis", True):
                    d_fr = math.hypot(float(pb["loc"][0]) - float(pa["loc"][0]), float(pb["loc"][1]) - float(pa["loc"][1]))
                    min_beat_dist = min(min_beat_dist, d_fr)
            if min_beat_dist < 1.25:
                msg = f"Seg {idx:02d} full-beat ({a_id}<->{b_id}): min standoff={min_beat_dist:.2f}m < 1.25m"
                if msg not in standoff_errors:
                    standoff_errors.append(msg)

        if not combatants:
            if "seo_jin" in present_chars and "vaelkor" in present_chars:
                combatants = {"seo_jin", "vaelkor"}
            elif focus_char:
                combatants = {focus_char}

        if combatants:
            specs = [c for c in present_chars if c not in combatants and not (idx == 28 and c == "tae_min")]
            for sp in specs:
                sp_dots: list[float] = []
                for fr in frames[1::max(1, fps // 6)]:
                    ps = fr["actors"].get(sp)
                    if not ps or not ps.get("vis", True):
                        continue
                    c_pts = [
                        fr["actors"][c]["loc"]
                        for c in combatants
                        if c in fr["actors"] and fr["actors"][c].get("vis", True)
                    ]
                    if not c_pts:
                        continue
                    mx = sum(float(p[0]) for p in c_pts) / len(c_pts)
                    my = sum(float(p[1]) for p in c_pts) / len(c_pts)
                    dx = mx - float(ps["loc"][0])
                    dy = my - float(ps["loc"][1])
                    dist = math.hypot(dx, dy)
                    if dist < 0.35:
                        continue
                    ys = float(ps.get("yaw", 0.0))
                    sp_dots.append((-math.sin(ys)) * (dx / dist) + math.cos(ys) * (dy / dist))
                if sp_dots:
                    mean_d = sum(sp_dots) / len(sp_dots)
                    if mean_d < 0.35:
                        spectator_errors.append(
                            f"Seg {idx:02d} spectator '{sp}' facing away from duel: mean_dot={mean_d:.2f} (<0.35)"
                        )

    win = max(6, int(round(0.8 * fps)))
    step = max(4, int(round(0.6 * fps)))
    starts = list(range(0, max(1, n_fr - win + 1), step))
    tot_w = 0
    mov_w = 0
    still_w: list[str] = []
    for f0 in starts:
        f1 = min(n_fr, f0 + win)
        if f1 - f0 < max(4, fps // 3):
            continue
        tot_w += 1
        best_deg_focus = 0.0
        best_disp_focus = 0.0
        best_deg_any = 0.0
        best_disp_any = 0.0

        for ch_id in present_chars:
            poses = [
                fr["actors"][ch_id]
                for fr in frames[f0:f1]
                if ch_id in fr.get("actors", {}) and fr["actors"][ch_id].get("vis", True)
            ]
            if len(poses) < 2:
                continue
            xs = [p["loc"][0] for p in poses]
            ys = [p["loc"][1] for p in poses]
            zs = [p["loc"][2] for p in poses]
            disp = math.sqrt((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2 + (max(zs) - min(zs)) ** 2)
            max_j = 0.0
            for jk in poses[0].get("joints", {}).keys():
                vals = [p["joints"][jk] for p in poses if jk in p.get("joints", {})]
                if vals:
                    for d in range(len(vals[0])):
                        col = [math.degrees(float(vv[d])) for vv in vals]
                        max_j = max(max_j, max(col) - min(col))
            yaws = [math.degrees(float(p.get("yaw", 0.0))) for p in poses]
            max_j = max(max_j, max(yaws) - min(yaws))

            best_deg_any = max(best_deg_any, max_j)
            best_disp_any = max(best_disp_any, disp)
            if ch_id == focus_char:
                best_deg_focus = max_j
                best_disp_focus = disp

        has_talk = any(
            "_talk_" in str(fr["actors"].get(ch_id, {}).get("face", ""))
            for fr in frames[f0:f1]
            for ch_id in present_chars
        )
        if focus_char in still_set or best_deg_focus >= 1.6 or best_disp_focus >= 0.08 or best_deg_any >= 3.5 or best_disp_any >= 0.14 or has_talk:
            mov_w += 1
        else:
            still_w.append(
                f"Seg {idx:02d} [{f0/fps:.1f}s..{f1/fps:.1f}s] focus={focus_char}: "
                f"focus_deg={best_deg_focus:.1f}°, focus_disp={best_disp_focus:.2f}m, any_deg={best_deg_any:.1f}°"
            )
    talk_visemes = {
        str(fr["actors"][ch_id].get("face", ""))
        for fr in frames
        for ch_id in present_chars
        if "_talk_" in str(fr["actors"].get(ch_id, {}).get("face", ""))
    }
    whole_deg_focus = 0.0
    whole_disp_focus = 0.0
    if focus_char and frames:
        fposes = [fr["actors"][focus_char] for fr in frames if focus_char in fr.get("actors", {}) and fr["actors"][focus_char].get("vis", True)]
        if len(fposes) >= 2:
            xs = [p["loc"][0] for p in fposes]
            ys = [p["loc"][1] for p in fposes]
            zs = [p["loc"][2] for p in fposes]
            whole_disp_focus = math.sqrt((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2 + (max(zs) - min(zs)) ** 2)
            for jk in fposes[0].get("joints", {}).keys():
                vals = [p["joints"][jk] for p in fposes if jk in p.get("joints", {})]
                if vals:
                    for d in range(len(vals[0])):
                        col = [math.degrees(float(vv[d])) for vv in vals]
                        whole_deg_focus = max(whole_deg_focus, max(col) - min(col))
    return {
        "idx": idx,
        "n_fr": n_fr,
        "vfx_count": len(seg_vfx),
        "vfx_errors": vfx_errors,
        "facing_errors": facing_errors,
        "standoff_errors": standoff_errors,
        "spectator_errors": spectator_errors,
        "tot_w": tot_w,
        "mov_w": mov_w,
        "still_w": still_w,
        "talk_visemes": sorted(talk_visemes),
        "has_slowmo": bool(data.get("slowmo")),
        "t_act_end_err": abs(float(frames[-1].get("t_act", frames[-1]["t"])) - float(frames[-1]["t"])),
        "whole_deg_focus": whole_deg_focus,
        "whole_disp_focus": whole_disp_focus,
        "is_still_actor": focus_char in still_set,
    }


def _norm_tok(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


def _match_phrase(words: list[dict], phrase: list[str]) -> float | None:
    norm_p = [_norm_tok(x) for x in phrase if _norm_tok(x)]
    if not norm_p:
        return None
    norm_w = [_norm_tok(w.get("word", "")) for w in words]
    n = len(norm_p)
    for i in range(len(norm_w) - n + 1):
        if norm_w[i : i + n] == norm_p:
            return float(words[i]["start"])
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", default="026")
    ap.add_argument("--wipe-segs", action="store_true")
    args = ap.parse_args()

    ep_dir = STUDIO / "townvid" / "episodes" / args.ep
    cfg = _load_mod("ep_config", ep_dir / "ep_config.py")
    clip_dir = ENGINE / "bounce" / "clips" / cfg.CLIP
    aspect = getattr(cfg, "ASPECT", "9:16")

    bvfx_src = (ENGINE / "bounce" / "render" / "blender_vfx.py").read_text(encoding="utf-8")
    for k in VALID_BVFX:
        assert k in bvfx_src, f"Missing builder {k} in blender_vfx.py!"

    plan = json.loads((clip_dir / "plan.json").read_text(encoding="utf-8"))
    timings = json.loads((clip_dir / "timings.json").read_text(encoding="utf-8"))
    raw_words = timings.get("words", [])
    raw_times = timings.get("times", [])
    words = (
        [{"word": w, "start": float(t[0]), "end": float(t[1])} for w, t in zip(raw_words, raw_times)]
        if raw_words and isinstance(raw_words[0], str)
        else raw_words
    )

    render_fps = int(getattr(cfg, "RENDER_FPS", 24))
    n_segs = len(plan["beats"])
    print(f"[audit_ep26] Auditing {n_segs} segments @ {render_fps}fps for {cfg.CLIP} (VO duration={timings.get('duration', 0):.2f}s)...", flush=True)
    assert n_segs == 64, f"Expected 64 segments, got {n_segs}"

    b0_words = words[:7]
    print("  [Cold-Open Word Timestamps]:", [(w["word"], round(w["start"], 3), round(w["end"], 3)) for w in b0_words], flush=True)
    if len(b0_words) >= 4:
        h_span = float(b0_words[2]["end"]) - float(b0_words[0]["start"])
        in_start = float(b0_words[3]["start"])
        print(f"  [Cold-Open Huss Span]: 3x HUSS span={h_span:.3f}s, 'In' drops at {in_start:.3f}s", flush=True)
    print("  [Beat 63 Tail Timestamps]:", [(w["word"], round(w["start"], 3), round(w["end"], 3)) for w in words[-6:]], flush=True)

    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 2), initializer=_init_worker, initargs=(str(clip_dir), aspect, render_fps)) as ex:
        results = list(ex.map(_audit_one_seg, range(n_segs)))

    total_frames = sum(r["n_fr"] for r in results)
    total_vfx = sum(r["vfx_count"] for r in results)
    total_windows = sum(r["tot_w"] for r in results)
    moving_windows = sum(r["mov_w"] for r in results)
    vfx_errors = [e for r in results for e in r["vfx_errors"]]
    facing_errors = [e for r in results for e in r["facing_errors"]]
    standoff_errors = [e for r in results for e in r["standoff_errors"]]
    spectator_errors = [e for r in results for e in r["spectator_errors"]]
    still_warnings = [w for r in results for w in r["still_w"]]
    slowmo_segs = [r["idx"] for r in results if r["has_slowmo"]]
    slowmo_errs = [(r["idx"], r["t_act_end_err"]) for r in results if r["t_act_end_err"] > 1e-3]

    # Check quoted dialogue lip-sync visemes vs [SYSTEM] silent beats
    lip_errors: list[str] = []
    whole_still_errors: list[str] = []
    for r in results:
        idx = r["idx"]
        b_i = plan["beats"][idx]
        txt = b_i["text"]
        vis_n = len(r["talk_visemes"])
        if str(b_i.get("speaker") or "").lower() == "system":
            if vis_n > 0:
                lip_errors.append(f"Seg {idx:02d} ([SYSTEM] beat) unexpectedly had human _talk_ visemes: {r['talk_visemes']}")
        elif '"' in txt:
            if vis_n < 2:
                lip_errors.append(f"Seg {idx:02d} quoted dialogue has insufficient _talk_ visemes ({vis_n}: {r['talk_visemes']})")
        if not r["is_still_actor"] and r["whole_deg_focus"] < 5.0 and r["whole_disp_focus"] < 0.18:
            whole_still_errors.append(
                f"Seg {idx:02d} whole-beat focus frozen: deg={r['whole_deg_focus']:.1f}°, disp={r['whole_disp_focus']:.2f}m"
            )

    # Audit Phrase Cues in ep_config.py
    missing_phrases: list[str] = []
    for qa_item in getattr(cfg, "QA", []):
        ph, label = qa_item[0], qa_item[2]
        if _match_phrase(words, ph) is None:
            missing_phrases.append(f"QA[{label}]: {ph}")
    thumb = getattr(cfg, "THUMB", None)
    if isinstance(thumb, (list, tuple)) and thumb:
        if _match_phrase(words, thumb[0]) is None:
            missing_phrases.append(f"THUMB: {thumb[0]}")
    elif isinstance(thumb, dict) and "phrase" in thumb:
        if _match_phrase(words, thumb["phrase"]) is None:
            missing_phrases.append(f"THUMB: {thumb['phrase']}")
    for sfx_item in getattr(cfg, "EXTRA_SFX", []):
        ph, sfx_name = sfx_item[0], sfx_item[1]
        if _match_phrase(words, ph) is None:
            missing_phrases.append(f"EXTRA_SFX[{sfx_name}]: {ph}")
        sfx_wav = ENGINE / "assets" / "sfx" / f"{sfx_name}.wav"
        if not sfx_wav.exists():
            missing_phrases.append(f"EXTRA_SFX_WAV_MISSING: {sfx_wav}")
    for hc in getattr(cfg, "HUD_COUNTERS", []):
        ph = hc["phrase"] if isinstance(hc, dict) else hc[0]
        label_h = hc.get("text") if isinstance(hc, dict) else hc[1]
        if _match_phrase(words, ph) is None:
            missing_phrases.append(f"HUD_COUNTERS[{label_h}]: {ph}")
    music_spec = getattr(cfg, "MUSIC", {})
    cod = music_spec.get("cold_open_drop")
    if isinstance(cod, list) and _match_phrase(words, cod) is None:
        missing_phrases.append(f"MUSIC.cold_open_drop: {cod}")
    for mi, sec in enumerate(music_spec.get("sections", [])):
        if sec.get("at") and _match_phrase(words, sec["at"]) is None:
            missing_phrases.append(f"MUSIC.sections[{mi}]: {sec['at']}")

    pct = 100.0 * moving_windows / max(1, total_windows)
    print(f"[audit_ep26] Total Baked Frames (@ {render_fps}fps): {total_frames}", flush=True)
    print(f"[audit_ep26] Motion Windows Active: {moving_windows}/{total_windows} ({pct:.1f}%)", flush=True)
    print(f"[audit_ep26] Slow-Mo Bullet-Time Beats ({len(slowmo_segs)}): {slowmo_segs}, drift_errs={slowmo_errs}", flush=True)
    print(f"[audit_ep26] Fight Facing={len(facing_errors)} errs | Standoff={len(standoff_errors)} errs | Spectators={len(spectator_errors)} errs", flush=True)
    print(f"[audit_ep26] Dialogue Beats w/ Lip-Sync Visemes: {sum(1 for r in results if r['talk_visemes'])} (lip_errors={len(lip_errors)})", flush=True)
    print(f"[audit_ep26] Native Blender 3D VFX Baked: {total_vfx} items, errors={len(vfx_errors)}", flush=True)
    print(f"[audit_ep26] Phrase & SFX Cues Missing: {len(missing_phrases)}", flush=True)

    if facing_errors:
        print("  FIGHT FACING ERRORS:", flush=True)
        for fe in facing_errors:
            print("   -", fe, flush=True)
    if standoff_errors:
        print("  STANDOFF / PASS-THROUGH ERRORS:", flush=True)
        for se in standoff_errors:
            print("   -", se, flush=True)
    if spectator_errors:
        print("  SPECTATOR FACING ERRORS:", flush=True)
        for spe in spectator_errors:
            print("   -", spe, flush=True)
    if lip_errors:
        print("  LIP-SYNC ERRORS:", flush=True)
        for le in lip_errors:
            print("   -", le, flush=True)
    if whole_still_errors:
        print("  WHOLE-BEAT STILL ERRORS:", flush=True)
        for wse in whole_still_errors:
            print("   -", wse, flush=True)
    if vfx_errors:
        print("  VFX ERRORS:", flush=True)
        for e in vfx_errors:
            print("   -", e, flush=True)
    if missing_phrases:
        print("  MISSING PHRASES / WAVS:", flush=True)
        for m in missing_phrases:
            print("   -", m, flush=True)
    if still_warnings:
        print(f"  STILL WINDOWS ({len(still_warnings)}):", flush=True)
        for sw in still_warnings[:25]:
            print("   -", sw, flush=True)

    if args.wipe_segs:
        segs_root = clip_dir / "segs_cpu"
        wiped = 0
        if segs_root.exists():
            for sd in sorted(segs_root.iterdir()):
                if sd.is_dir():
                    shutil.rmtree(sd)
                    wiped += 1
        frames_cpu = clip_dir / "frames_cpu"
        if frames_cpu.exists():
            shutil.rmtree(frames_cpu)
        print(f"[audit_ep26] Wiped {wiped} stale segment directories in {segs_root} + {frames_cpu}", flush=True)

    exp_frames = round(float(timings.get("duration", 0.0)) * render_fps)
    assert abs(total_frames - exp_frames) <= len(results) + 2, f"Expected ~{exp_frames} baked frames (VO x fps), got {total_frames}"
    assert len(slowmo_segs) >= 15, f"Expected >= 15 slow-motion beats, got {len(slowmo_segs)}: {slowmo_segs}"
    if vfx_errors or missing_phrases or slowmo_errs or lip_errors or whole_still_errors or facing_errors or standoff_errors or spectator_errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
