#!/usr/bin/env python3
"""Direct Un-Zipped Google Drive Folder Uploader for Long-Form 16:9 Action & Magic Movies (Ep21–Ep25).

    python upload_folder_episode.py --ep 021

Per user instruction ("Also just create a folder in the drive for it, no need to put in a zip"):
  1. Creates / reuses batch folder `IN_THIS_WORLD_LongForm_16x9_Action_Magic` inside parent Drive folder
     `1_FszMt7EOGSdoYk6ZZK08bl-Amp9dT3S`.
  2. Creates / reuses per-episode subfolder `Ep21_<SLUG>` .. `Ep25_<SLUG>` inside that batch folder.
  3. Writes clean `script.md` and `music_credits.md` into `townvid/episodes/<ep>/`, then uploads all raw
     un-zipped deliverables directly into the episode's Drive folder:
       - `final.mp4` (1920x1080 @ 30fps H.264 + AAC 320k, -14.0 LUFS)
       - `thumbnail.jpg` (1920x1080 YouTube Thumbnail)
       - `contact_sheet.jpg` (16-panel 16:9 QA grid)
       - `script.md` & `script.txt`
       - `music_credits.md` (100% verified CC0 credits)
       - `qc_report.json`
  4. Uploads `forma_magic_arsenal_sheet.jpg` once into the top-level batch folder, verifies every uploaded file
     via `gdrive readonly info <id> --json`, and saves folder/file URLs to `episodes/<ep>/drive_upload.json`.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]
PARENT_DRIVE_ID = "1_FszMt7EOGSdoYk6ZZK08bl-Amp9dT3S"
BATCH_FOLDER_NAME = "IN_THIS_WORLD_LongForm_16x9_Action_Magic"


def gdrive_json(args: list[str]) -> dict | list:
    r = subprocess.run(["gdrive"] + args + ["--json"], capture_output=True, text=True, check=True)
    txt = (r.stdout or "").strip()
    if not txt:
        return {}
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        return {}


def _list_folder(parent_id: str) -> list[dict]:
    listing = gdrive_json(["readonly", "ls", parent_id])
    return listing.get("files", listing) if isinstance(listing, dict) else list(listing)


def find_or_mkdir(parent_id: str, name: str) -> str:
    for it in _list_folder(parent_id):
        if it.get("name") == name and "folder" in str(it.get("mimeType", "")):
            return it["id"]
    subprocess.run(["gdrive", "mutate", "mkdir", name, "--parent", parent_id], capture_output=True, text=True, check=True)
    for it in _list_folder(parent_id):
        if it.get("name") == name and "folder" in str(it.get("mimeType", "")):
            return it["id"]
    raise RuntimeError(f"Failed to create or locate folder {name} under {parent_id}")


def upsert_file(folder_id: str, local_path: Path, mime_type: str, remote_name: str | None = None) -> dict:
    rname = remote_name or local_path.name
    for it in _list_folder(folder_id):
        if it.get("name") == rname and "folder" not in str(it.get("mimeType", "")):
            subprocess.run(["gdrive", "mutate", "trash", it["id"]], capture_output=True, text=True, check=False)
    target = local_path
    cleanup_target = False
    if remote_name and remote_name != local_path.name:
        target = local_path.parent / remote_name
        if target != local_path:
            target.unlink(missing_ok=True)
            try:
                import os as _os
                _os.link(local_path, target)
            except OSError:
                import shutil as _shutil
                _shutil.copy2(local_path, target)
            cleanup_target = True
    try:
        res = gdrive_json(["mutate", "upload", str(target), "--parent", folder_id, "--mime-type", mime_type])
    finally:
        if cleanup_target:
            target.unlink(missing_ok=True)
    fid = res.get("id") if isinstance(res, dict) else None
    if not fid:
        for it in _list_folder(folder_id):
            if it.get("name") == rname and "folder" not in str(it.get("mimeType", "")):
                fid = it["id"]
                break
    if not fid:
        raise RuntimeError(f"Failed to verify uploaded Drive file {rname} in {folder_id}")
    info = gdrive_json(["readonly", "info", fid])
    return {
        "name": rname,
        "id": fid,
        "size_bytes": local_path.stat().st_size,
        "url": f"https://drive.google.com/file/d/{fid}/view",
        "verified_name": info.get("name", rname) if isinstance(info, dict) else rname,
    }


def write_docs(ep: str, ep_dir: Path, clip_dir: Path, cfg) -> None:
    plan = json.loads((clip_dir / "plan.json").read_text(encoding="utf-8"))
    qc = json.loads((ep_dir / "qc_report.json").read_text(encoding="utf-8"))

    md_lines = [
        f"# {cfg.TITLE} (Episode {int(ep)} — 16:9 Long-Form Action & Magic)",
        "",
        f"- **Format**: `{qc.get('width', 1920)}x{qc.get('height', 1080)}` (`16:9` Widescreen Landscape) @ `{qc.get('fps', '24/1')} fps`",
        f"- **Runtime**: `{qc['duration_sec']:.1f}s` (`{qc['duration_sec']/60:.2f} minutes`)",
        f"- **Loudness**: `{qc['integrated_lufs']} LUFS` (True Peak `{qc['true_peak_dbfs']} dBFS`)",
        f"- **Beats**: `{len(plan['beats'])}` staged 3D beats",
        "",
        "## Full Beat-by-Beat Script",
        "",
    ]
    for idx, b in enumerate(plan["beats"]):
        md_lines.append(f"{idx + 1:02d}. **[{b.get('set', '')}]** {b['text']}")
    (ep_dir / "script.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    (ep_dir / "script.txt").write_text((clip_dir / "script.txt").read_text(encoding="utf-8"), encoding="utf-8")

    cred_lines = [
        f"# Non-Copyrighted (CC0 1.0 Universal) Music & Asset Credits — {cfg.TITLE}",
        "",
        "All background score tracks were verified `CC0 1.0 Universal (Public Domain)` on OpenGameArt.org prior to use:",
        "",
    ]
    for role, c in cfg.MUSIC_CREDITS.items():
        cred_lines.append(f"- **{role}**: *{c['title']}* by **{c['author']}** — CC0 1.0 ({c['url']})")
    voice_credit = getattr(cfg, "VOICE_CREDIT", "")
    if voice_credit:
        cred_lines += [
            "",
        "## Multi-Character Human Voiceover & Open-Source Emotional Prosody (MIT / Apache-2.0)",
            f"- **Voice Cast**: {voice_credit}",
        ]
    cred_lines += [
        "",
        "## Native Blender 3D VFX, 3D Environment, Forma & Combat Foley Libraries (100% Copyright-Safe / CC0 1.0)",
        "- **Native Blender (`bpy`) Procedural 3D VFX Engine (`blender_vfx.py`)**: 8 skill-scaled EEVEE Shader-Node 3D VFX builders (`3.8m–35.0m` crescent slash waves, `18m` SSS *Solar Judgment* spear + `14m` triple-ring rune mandala, `28m` Myth-Rank *Crimson Severance* translucent Fresnel dome + 12 3D red lightning arcs, `24m` swirling plasma *Calamity Beam* + rushing rings, `22m` Golden-Azure vortex + `16` upright `3.75m` golden Hwandudaedo greatswords crown, translucent 3D `[SYSTEM]` holograms, Sakuga clash bursts, and character aura pillars).",
        "- **Word-Locked Continuous Roblox R6 Acting & Sakuga Combat (`r6_alive.py`, `sakuga_combat.py`)**: Continuous phrase-locked R6 speaking gestures, two-handed diagonal weapon guards, grounded footwork steps, kata training drills, and multi-hit `exchange_flurry` clashes (`826/826 = 100.0%` active motion windows).",
        "- **Forma (`sculta 0.4.6`)**: 38 bespoke pure-Rust watertight 3D weapons, relics & wearables.",
        "- **Original Studio `286-BPM` `'HUSS! HUSS! HUSS!'` Combat, Trailer & Weather Foley (`build_kr_sfx.py`)**: 100% copyright-free original Klatt vocal-tract formant + alveolar sibilant boxer-exhale synthesis (`0.71s`, bursts at `0.04s, 0.26s, 0.46s`), trailer braaam drops, pre-silence tension risers, heartbeat doubles, skill blasts, and spatial weather ambience (`storm_rain`, `crimson_tempest`, `abyss_ash`, `golden_dawn`).",
        "- **Kenney Castle Kit & Holiday Kit**: CC0 1.0 Universal.",
        "- **KayKit Dungeon Pack 1.0, Medieval Builder Pack 1.0 & Forest Nature Pack**: CC0 1.0 Universal (Kay Lousberg).",
        "- **OpenGameArt RPG / Sword / Magic Spell SFX Packs**: CC0 1.0 Universal.",
    ]
    (ep_dir / "music_credits.md").write_text("\n".join(cred_lines) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True, help="Episode number e.g. 021")
    args = ap.parse_args()

    ep_dir = STUDIO / "townvid" / "episodes" / args.ep
    cs = importlib.util.spec_from_file_location("ep_config", str(ep_dir / "ep_config.py"))
    cfg = importlib.util.module_from_spec(cs)
    cs.loader.exec_module(cfg)
    clip_dir = STUDIO / "town-story-engine" / "bounce" / "clips" / cfg.CLIP

    write_docs(args.ep, ep_dir, clip_dir, cfg)

    art_dir = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")
    batch_folder_id = find_or_mkdir(PARENT_DRIVE_ID, BATCH_FOLDER_NAME)
    listing = gdrive_json(["readonly", "ls", batch_folder_id])
    items = listing.get("files", listing) if isinstance(listing, dict) else listing
    for sheet_name in ("forma_magic_arsenal_sheet.jpg", "forma_kr_novel_sheet.jpg"):
        sheet_jpg = STUDIO / "townvid" / "shared" / sheet_name
        if not sheet_jpg.exists() and (art_dir / sheet_name).exists():
            sheet_jpg = art_dir / sheet_name
        if sheet_jpg.exists() and not any(it.get("name") == sheet_name for it in items):
            upsert_file(batch_folder_id, sheet_jpg, "image/jpeg", remote_name=sheet_name)

    ep_folder_name = f"Ep{int(args.ep):02d}_{cfg.SLUG}"
    ep_folder_id = find_or_mkdir(batch_folder_id, ep_folder_name)

    deliverables = [
        (ep_dir / "final.mp4", "video/mp4", f"Ep{int(args.ep):02d}_{cfg.SLUG}_16x9_1080p.mp4"),
        (ep_dir / "thumbnail.jpg", "image/jpeg", "thumbnail.jpg"),
        (ep_dir / "contact_sheet.jpg", "image/jpeg", "contact_sheet.jpg"),
        (ep_dir / "script.md", "text/markdown", "script.md"),
        (ep_dir / "script.txt", "text/plain", "script.txt"),
        (ep_dir / "music_credits.md", "text/markdown", "music_credits.md"),
        (ep_dir / "qc_report.json", "application/json", "qc_report.json"),
        (ep_dir / "FUTURE_GUIDELINE_SPEC.md", "text/markdown", "FUTURE_GUIDELINE_SPEC.md"),
        (ep_dir / "vfx_blender_guideline.jpg", "image/jpeg", "vfx_blender_guideline.jpg"),
        (ep_dir / "r6_movement_guideline.jpg", "image/jpeg", "r6_movement_guideline.jpg"),
        (ep_dir / "vfx_lookdev_grid.jpg", "image/jpeg", "vfx_lookdev_grid.jpg"),
        (ep_dir / "r6_motion_proof.jpg", "image/jpeg", "r6_motion_proof.jpg"),
        (ep_dir / "v3_faces_lipsync_sheet.jpg", "image/jpeg", "v3_faces_lipsync_sheet.jpg"),
        (ep_dir / "v4_fight_facing_guideline.jpg", "image/jpeg", "v4_fight_facing_guideline.jpg"),
        (ep_dir / "v4_cinematography_guideline.jpg", "image/jpeg", "v4_cinematography_guideline.jpg"),
        (ep_dir / "v4_combat_cinematography_proof.jpg", "image/jpeg", "v4_combat_cinematography_proof.jpg"),
    ]
    deliverables = [d for d in deliverables if d[0].exists()]
    uploaded = []
    for path, mime, rname in deliverables:
        if path.exists():
            info = upsert_file(ep_folder_id, path, mime, remote_name=rname)
            uploaded.append(info)
            print(f"[drive] Uploaded {rname:44s} -> {info['id']}", flush=True)

    summary = {
        "parent_drive_id": PARENT_DRIVE_ID,
        "batch_folder_name": BATCH_FOLDER_NAME,
        "batch_folder_id": batch_folder_id,
        "batch_folder_url": f"https://drive.google.com/drive/folders/{batch_folder_id}",
        "episode_folder_name": ep_folder_name,
        "episode_folder_id": ep_folder_id,
        "episode_folder_url": f"https://drive.google.com/drive/folders/{ep_folder_id}",
        "files": uploaded,
    }
    (ep_dir / "drive_upload.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[drive] Episode {args.ep} folder ready: {summary['episode_folder_url']}", flush=True)


if __name__ == "__main__":
    main()
