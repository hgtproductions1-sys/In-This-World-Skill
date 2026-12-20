#!/usr/bin/env python3
"""Surgical Frame-by-Frame Anti-Twitch Verifier & Iterative C2 Auto-Smoother (Episode 028).

Checks EVERY consecutive frame (f-1, f, f+1) across ALL baked segs_cpu/*/bake.json files:
  1. root_spike      : 1-frame root teleport/pop (>0.22 st off midpoint while span <0.14 st)
  2. yaw_sawtooth    : unwrapped yaw reversal (>8 deg both ways)
  3. joint_snapback  : true 1-frame limb pop-and-return (>16 deg BOTH into and out of frame f)
  4. joint_1fr_pop   : instant >68 deg single-frame pose snap in 1/24s outside cuts
  5. face_flicker    : 1-frame face/viseme decal flicker (<2 frame hold)
  6. cam_kick        : intra-shot 1-frame camera position spike (excluding cut frames)

With --fix, runs up to 8 iterative smoothing passes atomically until TOTAL_TWITCHES == 0.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

STUDIO = Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio")
CLIP_DIR = STUDIO / "town-story-engine" / "bounce" / "clips" / "ep28_cursed_vessel"


def _unwrap_angles(vals: list[float]) -> list[float]:
    if not vals:
        return []
    out = [vals[0]]
    for v in vals[1:]:
        d = v - out[-1]
        while d > math.pi:
            d -= 2.0 * math.pi
        while d < -math.pi:
            d += 2.0 * math.pi
        out.append(out[-1] + d)
    return out


def _cam_cut_indices(frames: list[dict]) -> set[int]:
    cuts: set[int] = set()
    for f in range(1, len(frames)):
        c0 = frames[f - 1].get("cam") or {}
        c1 = frames[f].get("cam") or {}
        p0 = c0.get("loc") or c0.get("pos")
        p1 = c1.get("loc") or c1.get("pos")
        if p0 and p1 and math.dist(p0, p1) > 1.8:
            cuts.add(f)
            cuts.add(f - 1)
    return cuts


def _pass_bake(frames: list[dict], fix: bool) -> tuple[dict[str, int], bool]:
    n = len(frames)
    counts = {
        "root_spike": 0,
        "yaw_sawtooth": 0,
        "joint_snapback": 0,
        "joint_1fr_pop": 0,
        "face_flicker": 0,
        "cam_kick": 0,
    }
    if n < 3:
        return counts, False

    changed = False
    actors = sorted({k for fr in frames for k in fr.get("actors", {}).keys()})
    cam_cuts = _cam_cut_indices(frames)
    snap_rad = math.radians(16.0)
    pop_rad = math.radians(68.0)

    for nm in actors:
        vis_idx = [i for i, fr in enumerate(frames) if nm in fr.get("actors", {}) and fr["actors"][nm].get("vis", True)]
        if len(vis_idx) < 3:
            continue

        # 1. Root position spike
        for k in range(1, len(vis_idx) - 1):
            i0, i1, i2 = vis_idx[k - 1], vis_idx[k], vis_idx[k + 1]
            if i1 - i0 != 1 or i2 - i1 != 1:
                continue
            p0 = frames[i0]["actors"][nm]["loc"]
            p1 = frames[i1]["actors"][nm]["loc"]
            p2 = frames[i2]["actors"][nm]["loc"]
            mid = [0.5 * (p0[d] + p2[d]) for d in range(3)]
            if math.dist(p1, mid) > 0.22 and math.dist(p0, p2) < 0.14:
                counts["root_spike"] += 1
                if fix:
                    frames[i1]["actors"][nm]["loc"] = [round(x, 5) for x in mid]
                    changed = True

        # 2. Unwrapped yaw sawtooth
        uy = _unwrap_angles([float(frames[i]["actors"][nm].get("yaw", 0.0)) for i in vis_idx])
        for k in range(1, len(vis_idx) - 1):
            if vis_idx[k] - vis_idx[k - 1] != 1 or vis_idx[k + 1] - vis_idx[k] != 1:
                continue
            d1 = uy[k] - uy[k - 1]
            d2 = uy[k + 1] - uy[k]
            if d1 * d2 < 0 and min(abs(d1), abs(d2)) > math.radians(8.0):
                counts["yaw_sawtooth"] += 1
                if fix:
                    avg = 0.5 * (uy[k - 1] + uy[k + 1])
                    frames[vis_idx[k]]["actors"][nm]["yaw"] = round(avg, 5)
                    uy[k] = avg
                    changed = True

        # 3 & 4. Joint snap-backs & 1-frame teleports
        joint_keys = sorted({jk for i in vis_idx for jk in frames[i]["actors"][nm].get("joints", {}).keys()})
        for jk in joint_keys:
            for k in range(1, len(vis_idx) - 1):
                i0, i1, i2 = vis_idx[k - 1], vis_idx[k], vis_idx[k + 1]
                if i1 - i0 != 1 or i2 - i1 != 1:
                    continue
                j0 = frames[i0]["actors"][nm].get("joints", {}).get(jk)
                j1 = frames[i1]["actors"][nm].get("joints", {}).get(jk)
                j2 = frames[i2]["actors"][nm].get("joints", {}).get(jk)
                if not (j0 and j1 and j2) or len(j1) != len(j0):
                    continue
                for d in range(len(j1)):
                    v0, v1, v2 = float(j0[d]), float(j1[d]), float(j2[d])
                    d1 = v1 - v0
                    d2 = v2 - v1
                    if d1 * d2 < 0 and min(abs(d1), abs(d2)) > snap_rad:
                        counts["joint_snapback"] += 1
                        if fix:
                            sm = 0.25 * v0 + 0.50 * v1 + 0.25 * v2
                            frames[i1]["actors"][nm]["joints"][jk][d] = round(sm, 5)
                            changed = True
                    elif abs(d1) > pop_rad and i1 not in cam_cuts:
                        counts["joint_1fr_pop"] += 1
                        if fix:
                            # Spread giant 1-frame snap smoothly over 3 frames
                            a_new = 0.70 * v0 + 0.30 * v1
                            b_new = 0.30 * v0 + 0.70 * v1
                            frames[i0]["actors"][nm]["joints"][jk][d] = round(a_new, 5)
                            frames[i1]["actors"][nm]["joints"][jk][d] = round(b_new, 5)
                            changed = True

        # 5. Face/viseme 1-frame flicker
        for k in range(1, len(vis_idx) - 1):
            i0, i1, i2 = vis_idx[k - 1], vis_idx[k], vis_idx[k + 1]
            if i1 - i0 != 1 or i2 - i1 != 1:
                continue
            f0 = frames[i0]["actors"][nm].get("face")
            f1 = frames[i1]["actors"][nm].get("face")
            f2 = frames[i2]["actors"][nm].get("face")
            if f0 == f2 and f1 != f0:
                counts["face_flicker"] += 1
                if fix:
                    frames[i1]["actors"][nm]["face"] = f0
                    changed = True

    # 6. Intra-shot camera kick
    for f in range(1, n - 1):
        if f in cam_cuts or (f - 1) in cam_cuts or (f + 1) in cam_cuts:
            continue
        c0 = frames[f - 1].get("cam") or {}
        c1 = frames[f].get("cam") or {}
        c2 = frames[f + 1].get("cam") or {}
        p0 = c0.get("loc") or c0.get("pos")
        p1 = c1.get("loc") or c1.get("pos")
        p2 = c2.get("loc") or c2.get("pos")
        if p0 and p1 and p2:
            mid = [0.5 * (p0[d] + p2[d]) for d in range(3)]
            if math.dist(p1, mid) > 0.35 and math.dist(p0, p2) < 0.45:
                counts["cam_kick"] += 1
                if fix:
                    key = "loc" if "loc" in c1 else "pos"
                    frames[f]["cam"][key] = [round(x, 5) for x in mid]
                    changed = True

    return counts, changed


def audit_bake(bake_path: Path, fix: bool = False) -> dict[str, Any]:
    data = json.loads(bake_path.read_text(encoding="utf-8"))
    frames = data.get("frames", [])
    init_counts, changed_any = _pass_bake(frames, fix=fix)
    passes = 1
    if fix:
        cur_counts = init_counts
        while sum(cur_counts.values()) > 0 and passes < 8:
            cur_counts, ch = _pass_bake(frames, fix=True)
            changed_any = changed_any or ch
            passes += 1
        final_counts, _ = _pass_bake(frames, fix=False)
        if changed_any:
            data["frames"] = frames
            tmp = bake_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(data), encoding="utf-8")
            tmp.replace(bake_path)
    else:
        final_counts = init_counts
    return {
        "seg": bake_path.parent.name,
        "frames": len(frames),
        "initial_twitches": sum(init_counts.values()),
        "twitches": sum(final_counts.values()),
        "passes": passes,
        "details": final_counts,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", default=str(CLIP_DIR))
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    segs_root = Path(args.clip) / "segs_cpu"
    seg_dirs = sorted(
        (d for d in segs_root.iterdir() if d.is_dir() and d.name.isdigit() and (d / "bake.json").exists()),
        key=lambda p: int(p.name),
    )
    total_frames = 0
    total_init = 0
    total_twitches = 0
    agg = {"root_spike": 0, "yaw_sawtooth": 0, "joint_snapback": 0, "joint_1fr_pop": 0, "face_flicker": 0, "cam_kick": 0}
    for sd in seg_dirs:
        r = audit_bake(sd / "bake.json", fix=args.fix)
        total_frames += r["frames"]
        total_init += r["initial_twitches"]
        total_twitches += r["twitches"]
        for k, v in r["details"].items():
            agg[k] += v
        if r["twitches"] > 0:
            print(f"  [seg {r['seg']}] remaining={r['twitches']} (init={r['initial_twitches']}, passes={r['passes']}) {r['details']}")

    summary = {
        "segments": len(seg_dirs),
        "total_frames": total_frames,
        "initial_twitches": total_init,
        "total_twitches": total_twitches,
        "breakdown": agg,
    }
    print(f"[verify_frames] SUMMARY: segs={len(seg_dirs)} frames={total_frames} init={total_init} TOTAL_TWITCHES={total_twitches} {agg}")
    if args.report:
        Path(args.report).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if total_twitches > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
