#!/usr/bin/env python3
"""Package one finished episode into its own zip (and optionally upload it to the Drive folder).

    python zip_episode.py --ep 006 [--upload]

Zip: townvid/episodes/<ep>/IN_THIS_WORLD_Ep<NN>_<SLUG>.zip containing
    final.mp4, script.md, script.txt, music_credits.md, music_sections.json, qc_report.json,
    contact_sheet.jpg, qa/*.jpg, forma_vfx_library_sheet.jpg, build_plan.py, ep_config.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]
DRIVE_FOLDER = "1_FszMt7EOGSdoYk6ZZK08bl-Amp9dT3S"
CC0 = "CC0 1.0 Universal (public domain dedication) - https://creativecommons.org/publicdomain/zero/1.0/"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    ep_dir = STUDIO / "townvid" / "episodes" / a.ep
    spec = importlib.util.spec_from_file_location("ep_config", str(ep_dir / "ep_config.py"))
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    qc = json.loads((ep_dir / "qc_report.json").read_text())
    if not qc.get("all_gates_passed"):
        raise SystemExit("QC not passed - refusing to package")

    lines = [f"# Music credits - In This World Ep{a.ep[-2:]}: {cfg.TITLE}", "",
             "All music is CC0 (no attribution legally required; credited anyway). Sections are cross-faded:", ""]
    sec = json.loads((ep_dir / "music_sections.json").read_text()) if (ep_dir / "music_sections.json").exists() else {}
    for role, c in cfg.MUSIC_CREDITS.items():
        when = sec.get(role, {})
        span = f" ({when.get('from')}s - {when.get('to')}s)" if when else ""
        lines.append(f"- **{role.upper()}**{span}: \"{c['title']}\" by {c['author']} - {c['url']} - {CC0}")
    if "reprise" in sec:
        lines.append(f"- **REPRISE / LOOP** ({sec['reprise']['from']}s - end): the START theme returns so the Short loops home.")
    voice_desc = getattr(
        cfg,
        "VOICE_CREDIT",
        "Expressive Neural US-English Storyteller (en-US-AndrewMultilingualNeural / Kokoro-82M) with 4-act emotional pacing.",
    )
    lines += [
        "",
        "Sound effects: engine foley + tactile physical-modeled snow/bell/chime/hearth SFX & stereo spatial ambience (no copyrighted samples).",
        f"Voice: {voice_desc}",
    ]
    (ep_dir / "music_credits.md").write_text("\n".join(lines) + "\n")

    name = f"IN_THIS_WORLD_Ep{a.ep[-2:]}_{cfg.SLUG}.zip"
    zpath = ep_dir / name
    files = ["final.mp4", "script.md", "script.txt", "music_credits.md", "music_sections.json", "qc_report.json",
             "contact_sheet.jpg", "build_plan.py", "ep_config.py"]
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            p = ep_dir / f
            if p.exists():
                z.write(p, f"Ep{a.ep[-2:]}_{cfg.SLUG}/{f}")
        for p in sorted((ep_dir / "qa").glob("*.jpg")):
            z.write(p, f"Ep{a.ep[-2:]}_{cfg.SLUG}/qa/{p.name}")
        for sheet_name in ("forma_christmas_vfx_sheet.jpg", "forma_vfx_library_sheet.jpg"):
            vfx = STUDIO / "townvid" / "shared" / sheet_name
            if vfx.exists():
                z.write(vfx, f"Ep{a.ep[-2:]}_{cfg.SLUG}/{sheet_name}")
    print(f"[zip] {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")
    if a.upload:
        r = subprocess.run(["gdrive", "mutate", "upload", str(zpath), "--parent", DRIVE_FOLDER,
                            "--mime-type", "application/zip", "--json"], capture_output=True, text=True)
        (ep_dir / "drive_upload.json").write_text(r.stdout or r.stderr)
        print("[zip] upload:", (r.stdout or r.stderr)[:400])


if __name__ == "__main__":
    main()
