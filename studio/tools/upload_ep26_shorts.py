#!/usr/bin/env python3
"""Upload Ep26 4-part 9:16 Black Poster Shorts deliverables into Drive folder Shorts_9x16_4Parts."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

STUDIO = Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio")
SHORTS_DIR = STUDIO / "townvid/episodes/026/shorts_9x16"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")
EP26_DRIVE_ID = "1s-eJYnoZhxKUTFYdeYPUCL8gMyDdl832"
SUBFOLDER_NAME = "Shorts_9x16_4Parts"


def gdrive_json(args: list[str]) -> dict | list:
    r = subprocess.run(["gdrive"] + args + ["--json"], capture_output=True, text=True, check=True)
    txt = (r.stdout or "").strip()
    if not txt:
        return {}
    return json.loads(txt)


def list_folder(parent_id: str) -> list[dict]:
    res = gdrive_json(["readonly", "ls", parent_id])
    return res.get("files", res) if isinstance(res, dict) else list(res)


def find_or_mkdir(parent_id: str, name: str) -> str:
    for it in list_folder(parent_id):
        if it.get("name") == name and "folder" in str(it.get("mimeType", "")):
            return it["id"]
    subprocess.run(["gdrive", "mutate", "mkdir", name, "--parent", parent_id], capture_output=True, text=True, check=True)
    for it in list_folder(parent_id):
        if it.get("name") == name and "folder" in str(it.get("mimeType", "")):
            return it["id"]
    raise RuntimeError(f"Failed to create or locate Drive folder {name}")


def upsert(folder_id: str, local_path: Path, mime_type: str) -> dict:
    rname = local_path.name
    for it in list_folder(folder_id):
        if it.get("name") == rname and "folder" not in str(it.get("mimeType", "")):
            subprocess.run(["gdrive", "mutate", "trash", it["id"]], capture_output=True, text=True, check=False)
    res = gdrive_json(["mutate", "upload", str(local_path), "--parent", folder_id, "--mime-type", mime_type])
    fid = res.get("id") if isinstance(res, dict) else None
    if not fid:
        for it in list_folder(folder_id):
            if it.get("name") == rname and "folder" not in str(it.get("mimeType", "")):
                fid = it["id"]
                break
    if not fid:
        raise RuntimeError(f"Failed to verify upload for {rname}")
    info = gdrive_json(["readonly", "info", fid])
    return {
        "name": rname,
        "id": fid,
        "size_bytes": local_path.stat().st_size,
        "url": f"https://drive.google.com/file/d/{fid}/view",
        "verified_name": info.get("name", rname) if isinstance(info, dict) else rname,
    }


def main() -> None:
    folder_id = find_or_mkdir(EP26_DRIVE_ID, SUBFOLDER_NAME)
    deliverables = [
        (SHORTS_DIR / "Ep26_Part1_of_4_9x16.mp4", "video/mp4"),
        (SHORTS_DIR / "Ep26_Part2_of_4_9x16.mp4", "video/mp4"),
        (SHORTS_DIR / "Ep26_Part3_of_4_9x16.mp4", "video/mp4"),
        (SHORTS_DIR / "Ep26_Part4_of_4_9x16.mp4", "video/mp4"),
        (SHORTS_DIR / "ep26_shorts_9x16_contact_sheet.jpg", "image/jpeg"),
        (SHORTS_DIR / "shorts_post_copy.md", "text/markdown"),
        (SHORTS_DIR / "qc_shorts_report.json", "application/json"),
    ]
    uploaded = []
    for path, mime in deliverables:
        if not path.exists():
            raise FileNotFoundError(f"Missing deliverable: {path}")
        print(f"[drive] Uploading {path.name} ({path.stat().st_size / (1024*1024):.2f} MB)...")
        rec = upsert(folder_id, path, mime)
        print(f"   OK {rec['verified_name']} -> {rec['url']}")
        uploaded.append(rec)

    folder_url = f"https://drive.google.com/drive/folders/{folder_id}"
    manifest = {
        "parent_episode_folder_id": EP26_DRIVE_ID,
        "subfolder_name": SUBFOLDER_NAME,
        "subfolder_id": folder_id,
        "subfolder_url": folder_url,
        "files": uploaded,
    }
    out_json = SHORTS_DIR / "drive_upload_shorts.json"
    out_json.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    url_art = ART_DIR / "Ep26_Shorts_9x16_4Parts_Drive.url.json"
    url_art.write_text(
        json.dumps(
            {
                "url": folder_url,
                "title": "Ep26 One Million Mortal Swings — 4-Part 9:16 Black Poster Shorts",
                "description": "Four Remotion-rendered 1080x1920 @ 24fps (-14.0 LUFS) cliffhanger shorts with Episode/Part numbering, 12-panel contact sheet, QC report, and post copy.",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"[drive] Done! Folder: {folder_url}")


if __name__ == "__main__":
    main()
