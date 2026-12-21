#!/usr/bin/env python3
"""Turnkey Kaggle Free-GPU (T4 x2) Blender 4.0.2 EEVEE renderer for In-This-World episodes.

Uses Kaggle CLI >= 2.2.5 to:
  1. Normalize auth cleanly (supports KAGGLE_API_TOKEN=KGAT_..., ~/.kaggle/access_token,
     legacy KAGGLE_USERNAME/KAGGLE_KEY or ~/.kaggle/kaggle.json, OAuth credentials.json,
     and even legacy JSON or username:key pasted into KAGGLE_API_TOKEN without leaking secrets).
  2. Package a 2-tier PRIVATE Kaggle Dataset layout:
       - Tier 1 (<user>/itw-tse-assets): reusable engine assets (smart setlib filter +
         forma, cc0_jjk, avatars_classic, avatars, generated, fonts, models, textures, blender).
       - Tier 2 (<user>/itw-ep<NNN>-bakes): tiny ~2-5 MB per-run bundle with latest bounce/
         code overrides, plan.json, story.py, timings.json, target bake.json files, and job_spec.json.
  3. Push & execute a headless Blender 4.0.2 EEVEE kernel on Kaggle's free NvidiaTeslaT4 (T4 x2,
     ~30 hrs/week) with /tmp/itw_work staging (keeping /kaggle/working clean under the 20 GB cap),
     chunked <= 150 MB output tarballs, all_scenes_proof.jpg, luma_report.json, and 11.2h checkpointing.
  4. Poll status, stream logs, pull & safely unpack frames into local segs_cpu/<i>/frames/,
     and optionally join into raw.mp4 via ffmpeg.

Examples:
    python3 kaggle_gpu_render.py --check-auth
    python3 kaggle_gpu_render.py --ep 028 --segs 0,1 --smoke --dry-run --kaggle-user myuser
    python3 kaggle_gpu_render.py --ep 028 --segs 0,14,24 --smoke
    python3 kaggle_gpu_render.py --ep 028 --workers 4 --res 1280x720 --samples 4 --dof 0 --join
    python3 kaggle_gpu_render.py --ep 028 --segs 29,38,39,41,44 --update-assets
    python3 kaggle_gpu_render.py --ep 028 --status | --logs | --pull --join
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path
from typing import Any

BLENDER_VER = "4.0.2"
BLENDER_URL = f"https://download.blender.org/release/Blender4.0/blender-{BLENDER_VER}-linux-x64.tar.xz"
MAX_TAR_BYTES = 150 * 1024 * 1024


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "itw-job"


def _find_studio_root() -> Path:
    env_studio = os.environ.get("ITW_STUDIO", "").strip()
    if env_studio and Path(env_studio).exists():
        return Path(env_studio).expanduser().resolve()
    here = Path(__file__).resolve()
    if (here.parents[2] / "town-story-engine").exists():
        return here.parents[2]
    if (here.parents[2] / "engine_overlay" / "town-story-engine").exists():
        return here.parents[2]
    return here.parents[2]


def _find_engine_root(studio: Path) -> Path:
    for cand in (
        studio / "town-story-engine",
        studio / "engine_overlay" / "town-story-engine",
    ):
        if (cand / "bounce" / "render" / "blender_render.py").exists():
            return cand
    return studio / "town-story-engine"


def _find_kaggle_bin() -> str:
    cands = [
        shutil.which("kaggle") or "",
        str(Path.home() / ".local" / "bin" / "kaggle"),
        "/opt/pipx/bin/kaggle",
        str(Path(sys.executable).parent / "kaggle"),
    ]
    for c in cands:
        if c and Path(c).exists():
            return c
    return "kaggle"


def _load_ep_config(ep_dir: Path) -> Any | None:
    cfg_path = ep_dir / "ep_config.py"
    if not cfg_path.exists():
        return None
    spec = importlib.util.spec_from_file_location("ep_config_kaggle_gpu", str(cfg_path))
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_segs(spec: str, available: list[int]) -> list[int]:
    if not spec.strip():
        return available
    want: set[int] = set()
    avail_set = set(available)
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a_s, b_s = part.split("-", 1)
            a, b = int(a_s), int(b_s)
            for i in range(min(a, b), max(a, b) + 1):
                if i in avail_set:
                    want.add(i)
        else:
            idx = int(part)
            if idx in avail_set:
                want.add(idx)
    return sorted(want)


def _find_segs_root(clip_dir: Path) -> Path:
    for name in ("segs_cpu", "segs"):
        d = clip_dir / name
        if d.exists() and any(c.is_dir() and c.name.isdigit() for c in d.iterdir()):
            return d
    return clip_dir / "segs_cpu"


def _resolve_ep_and_clip(args: argparse.Namespace, studio: Path, engine: Path) -> tuple[str, Any | None, Path | None, Path]:
    cfg = None
    ep_dir: Path | None = None
    ep_id = ""
    if args.ep:
        cand_ep = Path(args.ep)
        ep_dir = cand_ep if cand_ep.is_dir() else (studio / "townvid" / "episodes" / args.ep)
        ep_id = ep_dir.name if ep_dir.exists() else str(args.ep)
        cfg = _load_ep_config(ep_dir)
    if args.clip:
        clip_dir = Path(args.clip).expanduser().resolve()
        if not ep_id:
            ep_id = clip_dir.name
    elif cfg is not None and hasattr(cfg, "CLIP"):
        clip_dir = engine / "bounce" / "clips" / str(cfg.CLIP)
    else:
        raise SystemExit(
            f"Could not determine clip dir for --ep {args.ep!r} (missing ep_config.py or CLIP); pass --clip explicitly."
        )
    ep_tag = re.sub(r"[^a-z0-9]+", "", ep_id.lower()) or "job"
    return ep_tag, cfg, ep_dir, clip_dir


# ---------------------------------------------------------------------------
# Auth normalization (zero secret leakage)
# ---------------------------------------------------------------------------

def _kaggle_dir() -> Path:
    d = Path(os.environ.get("KAGGLE_CONFIG_DIR", str(Path.home() / ".kaggle"))).expanduser()
    d.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(d, 0o700)
    except OSError:
        pass
    return d


def _prepare_kaggle_auth() -> tuple[dict[str, str], str]:
    """Return (child_env, auth_source_label) without ever printing secret values."""
    env = dict(os.environ)
    kdir = _kaggle_dir()
    kjson = kdir / "kaggle.json"
    atoken = kdir / "access_token"
    oauth = kdir / "credentials.json"

    raw_tok = env.get("KAGGLE_API_TOKEN", "").strip()
    if raw_tok:
        # Fallback if legacy {"username":"...","key":"..."} JSON was pasted into KAGGLE_API_TOKEN
        if raw_tok.startswith("{"):
            try:
                parsed = json.loads(raw_tok)
                u = str(parsed.get("username", "")).strip()
                k = str(parsed.get("key", "")).strip()
                if u and k:
                    kjson.write_text(json.dumps({"username": u, "key": k}), encoding="utf-8")
                    os.chmod(kjson, 0o600)
                    env["KAGGLE_USERNAME"] = u
                    env["KAGGLE_KEY"] = k
                    env.pop("KAGGLE_API_TOKEN", None)
                    return env, "legacy_json_from_KAGGLE_API_TOKEN"
            except Exception:
                pass
        # Fallback if "username:legacy_hex_key" was pasted into KAGGLE_API_TOKEN
        elif ":" in raw_tok and not raw_tok.upper().startswith(("KGAT_", "KGRT_")):
            u, k = raw_tok.split(":", 1)
            u, k = u.strip(), k.strip()
            if u and k and re.fullmatch(r"[0-9a-fA-F]{32}", k):
                kjson.write_text(json.dumps({"username": u, "key": k}), encoding="utf-8")
                os.chmod(kjson, 0o600)
                env["KAGGLE_USERNAME"] = u
                env["KAGGLE_KEY"] = k
                env.pop("KAGGLE_API_TOKEN", None)
                return env, "legacy_pair_from_KAGGLE_API_TOKEN"
        return env, "env:KAGGLE_API_TOKEN"

    if atoken.is_file() and atoken.stat().st_size > 0:
        try:
            os.chmod(atoken, 0o600)
        except OSError:
            pass
        return env, f"file:{atoken}"

    if env.get("KAGGLE_USERNAME", "").strip() and env.get("KAGGLE_KEY", "").strip():
        return env, "env:KAGGLE_USERNAME+KAGGLE_KEY"

    if kjson.is_file() and kjson.stat().st_size > 0:
        try:
            os.chmod(kjson, 0o600)
        except OSError:
            pass
        return env, f"file:{kjson}"

    if oauth.is_file() and oauth.stat().st_size > 0:
        return env, f"file:{oauth}"

    return env, "missing"


def _run_kaggle(args: list[str], env: dict[str, str], check: bool = True, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    kbin = _find_kaggle_bin()
    cmd = [kbin, *args]
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
    if check and proc.returncode != 0:
        detail = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()[-1000:]
        raise RuntimeError(f"kaggle {' '.join(args)} failed (rc={proc.returncode}): {detail}")
    return proc


def _resolve_username(env: dict[str, str], explicit_user: str = "") -> str:
    if explicit_user.strip():
        return explicit_user.strip()
    if env.get("KAGGLE_USERNAME", "").strip():
        return env["KAGGLE_USERNAME"].strip()

    kdir = _kaggle_dir()
    kjson = kdir / "kaggle.json"
    if kjson.is_file():
        try:
            u = str(json.loads(kjson.read_text(encoding="utf-8")).get("username", "")).strip()
            if u:
                return u
        except Exception:
            pass

    cache = kdir / "access_token_cache.json"
    if cache.is_file():
        try:
            u = str(json.loads(cache.read_text(encoding="utf-8")).get("username", "")).strip()
            if u:
                return u
        except Exception:
            pass

    # Query CLI config view first (works without network for legacy/OAuth)
    try:
        r = _run_kaggle(["config", "view"], env, check=False, timeout=30)
        m = re.search(r"username\s*[:=]\s*([^\s,]+)", (r.stdout or ""), re.IGNORECASE)
        if m and m.group(1).lower() not in ("none", "null"):
            return m.group(1).strip()
    except Exception:
        pass

    # Trigger token introspection cache via lightweight read-only call
    for probe in (["kernels", "list", "--mine", "--page-size", "1"], ["quota"]):
        try:
            _run_kaggle(probe, env, check=False, timeout=45)
        except Exception:
            pass
        if cache.is_file():
            try:
                u = str(json.loads(cache.read_text(encoding="utf-8")).get("username", "")).strip()
                if u:
                    return u
            except Exception:
                pass

    return ""


def _check_auth_cmd(env: dict[str, str], src: str, explicit_user: str) -> int:
    log(f"Kaggle CLI binary : {_find_kaggle_bin()}")
    log(f"Auth source       : {src}")
    if src == "missing":
        log("[FAIL] No Kaggle credentials found. Set KAGGLE_API_TOKEN (KGAT_...) or ~/.kaggle/access_token or ~/.kaggle/kaggle.json.")
        return 1
    vr = _run_kaggle(["--version"], env, check=False, timeout=20)
    log(f"CLI version       : {(vr.stdout or vr.stderr or '').strip()}")
    qr = _run_kaggle(["quota"], env, check=False, timeout=45)
    if qr.returncode != 0:
        log("[FAIL] Kaggle rejected credentials on `kaggle quota`:")
        log(((qr.stdout or "") + "\n" + (qr.stderr or "")).strip()[-600:])
        return 1
    user = _resolve_username(env, explicit_user)
    log(f"Active username   : {user or '(check kaggle config view)'}")
    log("Weekly quota      :")
    for line in (qr.stdout or "").strip().splitlines():
        log(f"  {line}")
    return 0


# ---------------------------------------------------------------------------
# 2-Tier private Kaggle Dataset packaging
# ---------------------------------------------------------------------------

def _collect_fantasy_cc0_used(engine: Path) -> set[str]:
    used: set[str] = set()
    fcc0 = engine / "assets" / "fantasy_cc0"
    if not fcc0.exists():
        return used
    scan_files = glob.glob(str(engine / "bounce" / "render" / "setlib" / "*.py"))
    wv = engine / "bounce" / "render" / "world_vista.py"
    if wv.exists():
        scan_files.append(str(wv))
    pat = re.compile(
        r'"((?:castle_kit|kaykit_dungeon|kaykit_medieval|crystals|kaykit_halloween|kaykit_adventurers|kaykit_skeletons)/[^"]+)"'
    )
    for sp in scan_files:
        try:
            txt = Path(sp).read_text(encoding="utf-8")
        except Exception:
            continue
        for m in pat.findall(txt):
            used.add(m)
            fp = fcc0 / m
            if fp.suffix.lower() == ".gltf" and fp.parent.exists():
                b = fp.with_suffix(".bin")
                if b.exists():
                    used.add(str(b.relative_to(fcc0)))
                for tex in fp.parent.glob("*.png"):
                    used.add(str(tex.relative_to(fcc0)))
    return used


def _tar_filter(ti: tarfile.TarInfo) -> tarfile.TarInfo | None:
    if "__pycache__" in ti.name or ti.name.endswith(".pyc") or "/clips/" in ti.name:
        return None
    return ti


def _build_assets_bundle(engine: Path, stage_dir: Path, user: str, slug: str) -> Path:
    ds_dir = stage_dir / "assets_ds"
    ds_dir.mkdir(parents=True, exist_ok=True)
    tar_path = ds_dir / "tse_assets.tar.gz"
    dirs = [
        "bounce/core",
        "bounce/moves",
        "bounce/camera",
        "bounce/render",
        "bounce/tools",
        "blender",
        "assets/fonts",
        "assets/generated",
        "assets/avatars_classic",
        "assets/avatars",
        "assets/cache",
        "assets/forma",
        "assets/cc0_jjk",
        "assets/kenney_holiday/Models/GLB format",
        "assets/models",
        "assets/textures",
        "assets/fantasy_cc0/castle_kit/Models/GLB format/Textures",
        "assets/fantasy_cc0/castle_kit/Models/Textures",
        "assets/fantasy_cc0/crystals/Textures",
        "assets/kenney_holiday/Models/GLB format/Textures",
    ]
    used_fcc0 = _collect_fantasy_cc0_used(engine)
    seen_arc: set[str] = set()
    with tarfile.open(tar_path, "w:gz", compresslevel=3) as tf:
        for rel in dirs:
            p = engine / rel
            if p.exists():
                for item in sorted(p.rglob("*")):
                    if "__pycache__" in item.parts or item.suffix == ".pyc":
                        continue
                    arc = str(item.relative_to(engine))
                    if "/clips/" in f"/{arc}/" or arc in seen_arc:
                        continue
                    seen_arc.add(arc)
                    tf.add(item, arcname=arc, recursive=False)
        fcc0 = engine / "assets" / "fantasy_cc0"
        for rel in sorted(used_fcc0):
            fp = fcc0 / rel
            arc = f"assets/fantasy_cc0/{rel}"
            if fp.exists() and arc not in seen_arc:
                seen_arc.add(arc)
                tf.add(fp, arcname=arc, recursive=False)

    meta = {
        "title": slug,
        "id": f"{user}/{slug}",
        "licenses": [{"name": "other"}],
    }
    (ds_dir / "dataset-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log(f"[BUNDLE] Tier-1 assets -> {tar_path} ({tar_path.stat().st_size / 1e6:.1f} MB, {len(used_fcc0)} fcc0 refs)")
    return ds_dir


def _build_bakes_bundle(
    engine: Path,
    clip_dir: Path,
    segs_root: Path,
    selected: list[int],
    stage_dir: Path,
    user: str,
    slug: str,
    job_spec: dict[str, Any],
) -> Path:
    ds_dir = stage_dir / "bakes_ds"
    if ds_dir.exists():
        shutil.rmtree(ds_dir)
    ds_dir.mkdir(parents=True, exist_ok=True)
    tar_path = ds_dir / "ep_code_bakes.tar.gz"
    clip_rel = f"bounce/clips/{clip_dir.name}"

    with tarfile.open(tar_path, "w:gz", compresslevel=6) as tf:
        # Latest bounce/ code overrides Tier-1 cleanly so code edits skip re-uploading assets
        for rel in ("bounce/core", "bounce/moves", "bounce/camera", "bounce/render", "bounce/tools"):
            p = engine / rel
            if p.exists():
                tf.add(p, arcname=rel, filter=_tar_filter)
        for fn in ("plan.json", "story.py", "timings.json"):
            fp = clip_dir / fn
            if fp.exists():
                tf.add(fp, arcname=f"{clip_rel}/{fn}")
        for idx in selected:
            bp = segs_root / str(idx) / "bake.json"
            if bp.exists():
                tf.add(bp, arcname=f"{clip_rel}/segs_cpu/{idx}/bake.json")
        # Embed job_spec.json inside the archive as well
        js_bytes = json.dumps(job_spec, indent=2).encode("utf-8")
        info = tarfile.TarInfo(name="job_spec.json")
        info.size = len(js_bytes)
        info.mtime = int(time.time())
        import io
        tf.addfile(info, io.BytesIO(js_bytes))

    meta = {
        "title": slug,
        "id": f"{user}/{slug}",
        "licenses": [{"name": "other"}],
    }
    (ds_dir / "dataset-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log(f"[BUNDLE] Tier-2 bakes  -> {tar_path} ({tar_path.stat().st_size / 1e6:.2f} MB, {len(selected)} segs)")
    return ds_dir


def _dataset_exists(ds_ref: str, env: dict[str, str]) -> bool:
    r = _run_kaggle(["datasets", "status", ds_ref], env, check=False, timeout=45)
    if r.returncode != 0:
        return False
    out = (r.stdout or "").lower()
    return "error" not in out and ("ready" in out or "pending" in out or "processing" in out or "queued" in out)


def _wait_dataset_ready(ds_ref: str, env: dict[str, str], max_wait_s: int = 600) -> None:
    t0 = time.time()
    transient_403_404 = 0
    while time.time() - t0 < max_wait_s:
        r = _run_kaggle(["datasets", "status", ds_ref], env, check=False, timeout=45)
        txt = ((r.stdout or "") + " " + (r.stderr or "")).strip().lower()
        if "ready" in txt:
            log(f"[DATASET] {ds_ref} is READY")
            return
        if ("403" in txt or "404" in txt or "not found" in txt or "forbidden" in txt) and transient_403_404 < 12:
            transient_403_404 += 1
            log(f"[DATASET] Waiting for {ds_ref} to propagate (attempt {transient_403_404}/12)...")
            time.sleep(6)
            continue
        if ("error" in txt and "client error" not in txt) or "failed" in txt:
            raise RuntimeError(f"Dataset {ds_ref} failed: {txt}")
        log(f"[DATASET] Waiting for {ds_ref}: {txt[:120]}")
        time.sleep(8)
    raise TimeoutError(f"Dataset {ds_ref} did not become ready within {max_wait_s}s")


def _publish_dataset(ds_dir: Path, ds_ref: str, env: dict[str, str], force_version: bool, message: str) -> None:
    exists = _dataset_exists(ds_ref, env)
    if exists and not force_version:
        log(f"[DATASET] Reusing existing private dataset {ds_ref}")
        return
    if exists:
        log(f"[DATASET] Updating {ds_ref} (new version, pruning old)...")
        _run_kaggle(["datasets", "version", "-p", str(ds_dir), "-m", message, "-t", "-r", "skip", "-d"], env, check=True, timeout=900)
    else:
        log(f"[DATASET] Creating private dataset {ds_ref}...")
        _run_kaggle(["datasets", "create", "-p", str(ds_dir), "-t", "-r", "skip"], env, check=True, timeout=900)
    _wait_dataset_ready(ds_ref, env)


# ---------------------------------------------------------------------------
# Generated Kaggle Kernel Worker Script (runs on Kaggle T4 x2)
# ---------------------------------------------------------------------------

WORKER_TEMPLATE = r'''#!/usr/bin/env python3
"""Headless Blender __BLENDER_VER__ EEVEE worker executed inside Kaggle GPU T4 x2."""
import concurrent.futures
import glob
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile
import threading
import time

T0 = time.time()
WORK = pathlib.Path("/tmp/itw_work")
TSE = WORK / "tse"
BL_DIR = WORK / "blender-__BLENDER_VER__-linux-x64"
BL_BIN = BL_DIR / "blender"
OUT = pathlib.Path("/kaggle/working")
LOG_FILE = OUT / "render.log"
BLENDER_URL = "__BLENDER_URL__"
MAX_TAR_BYTES = __MAX_TAR_BYTES__
_LOG_LOCK = threading.Lock()


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    with _LOG_LOCK:
        print(line, flush=True)
        try:
            with LOG_FILE.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass


def find_input(filename: str) -> pathlib.Path | None:
    for root in (pathlib.Path("/kaggle/input"),):
        if not root.exists():
            continue
        for p in root.rglob(filename):
            if p.is_file():
                return p
    return None


def find_input_dir(marker_rel: str) -> pathlib.Path | None:
    root = pathlib.Path("/kaggle/input")
    if not root.exists():
        return None
    for p in root.rglob(pathlib.Path(marker_rel).name):
        if p.exists():
            # Walk up relative parts count to recover dataset root
            rel_parts = len(pathlib.Path(marker_rel).parts)
            cand = p
            for _ in range(rel_parts):
                cand = cand.parent
            if (cand / marker_rel).exists():
                return cand
    return None


def overlay_tree(src: pathlib.Path, dst: pathlib.Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-a", f"{src}/.", str(dst)], check=True)


def safe_extract(tar_path: pathlib.Path, dest: pathlib.Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    base = dest.resolve()
    with tarfile.open(tar_path, "r:*") as tf:
        for m in tf.getmembers():
            target = (base / m.name).resolve()
            if not str(target).startswith(str(base)):
                raise RuntimeError(f"Unsafe tar member skipped: {m.name}")
        tf.extractall(dest)


def install_blender_and_egl() -> list[str]:
    if not BL_BIN.exists():
        log("Installing headless EGL/X11 libs...")
        pkgs = [
            "libegl1", "libgl1", "libgl1-mesa-dri", "libxi6", "libxkbcommon0",
            "libsm6", "libice6", "libxrender1", "libxfixes3", "libxxf86vm1", "xz-utils",
        ]
        subprocess.run(["apt-get", "update", "-qq"], check=False)
        subprocess.run(["apt-get", "install", "-y", "-qq", *pkgs], check=False)
        log(f"Downloading Blender __BLENDER_VER__ into {WORK} (not /kaggle/working)...")
        WORK.mkdir(parents=True, exist_ok=True)
        subprocess.run(["bash", "-c", f"curl -fsSL '{BLENDER_URL}' | tar -xJ -C '{WORK}'"], check=True)

    # Auto-discover NVIDIA EGL library & configure ICD vendor JSON if present
    egl_candidates = [
        "/usr/local/nvidia/lib64/libEGL_nvidia.so.0",
        "/usr/lib64-nvidia/libEGL_nvidia.so.0",
        "/usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0",
        "/usr/lib/x86_64-linux-gnu/nvidia/libEGL_nvidia.so.0",
    ]
    egl_lib = next((c for c in egl_candidates if os.path.exists(c)), "")
    if not egl_lib:
        hits = glob.glob("/usr/**/libEGL_nvidia.so*", recursive=True)
        egl_lib = sorted(hits)[0] if hits else ""

    nv_dirs: list[str] = []
    if egl_lib:
        nv_dir = os.path.dirname(egl_lib)
        nv_dirs.append(nv_dir)
        os.makedirs("/usr/share/glvnd/egl_vendor.d", exist_ok=True)
        icd = pathlib.Path("/usr/share/glvnd/egl_vendor.d/10_nvidia.json")
        if not icd.exists() or egl_lib not in icd.read_text(encoding="utf-8", errors="ignore"):
            icd.write_text(json.dumps({
                "file_format_version": "1.0.0",
                "ICD": {"library_path": egl_lib},
            }), encoding="utf-8")
        try:
            pathlib.Path("/etc/ld.so.conf.d/00-itw-nvidia.conf").write_text("\n".join(nv_dirs) + "\n", encoding="utf-8")
            subprocess.run(["ldconfig"], check=False)
        except Exception:
            pass
        log(f"NVIDIA EGL configured: {egl_lib}")
    else:
        log("WARNING: libEGL_nvidia.so.0 not found; Blender will fall back to default EGL/Mesa.")
    return nv_dirs


def probe_gpu(nv_dirs: list[str]) -> int:
    n_gpus = 0
    if shutil.which("nvidia-smi"):
        r = subprocess.run(["nvidia-smi", "--query-gpu=index,name,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            lines = [ln.strip() for ln in r.stdout.strip().splitlines() if ln.strip()]
            n_gpus = len(lines)
            for ln in lines:
                log(f"GPU: {ln}")
    env = dict(os.environ)
    if os.path.exists("/usr/share/glvnd/egl_vendor.d/10_nvidia.json"):
        env["__EGL_VENDOR_LIBRARY_FILENAMES"] = "/usr/share/glvnd/egl_vendor.d/10_nvidia.json"
    if nv_dirs:
        cur = env.get("LD_LIBRARY_PATH", "")
        env["LD_LIBRARY_PATH"] = ":".join(nv_dirs) + (f":{cur}" if cur else "")
    probe_py = "import gpu; print('BLENDER_GPU', gpu.platform.vendor_get(), gpu.platform.renderer_get(), gpu.platform.version_get())"
    pr = subprocess.run([str(BL_BIN), "-b", "--factory-startup", "--python-expr", probe_py], env=env, capture_output=True, text=True, timeout=60)
    for ln in ((pr.stdout or "") + "\n" + (pr.stderr or "")).splitlines():
        if "BLENDER_GPU" in ln or "EGL" in ln or "Error" in ln:
            log(f"PROBE: {ln}")
    return max(1, n_gpus)


def missing_ranges(total: int, cached: set[int]) -> list[tuple[int, int]]:
    todo = [f for f in range(1, total + 1) if f not in cached]
    if not todo:
        return []
    ranges: list[tuple[int, int]] = []
    s = p = todo[0]
    for f in todo[1:]:
        if f == p + 1:
            p = f
        else:
            ranges.append((s, p))
            s = p = f
    ranges.append((s, p))
    return ranges


def pack_chunked_tars(clip_dir: pathlib.Path, segs: list[int], smoke: bool) -> list[str]:
    sub = "smoke_frames" if smoke else "frames"
    files: list[tuple[pathlib.Path, str]] = []
    for idx in sorted(segs):
        fdir = clip_dir / "segs_cpu" / str(idx) / sub
        if not fdir.exists():
            continue
        for fp in sorted(fdir.glob("*.png")):
            if fp.stat().st_size > 1024:
                files.append((fp, f"segs_cpu/{idx}/{sub}/{fp.name}"))
    if not files:
        log("WARNING: No rendered PNG files found to pack.")
        return []
    batches: list[str] = []
    bi = 0
    tf: tarfile.TarFile | None = None
    cur_bytes = 0
    cur_name = ""
    for fp, arc in files:
        sz = fp.stat().st_size
        if tf is None or (cur_bytes > 0 and cur_bytes + sz > MAX_TAR_BYTES):
            if tf is not None:
                tf.close()
                batches.append(cur_name)
                bi += 1
            cur_name = f"frames_batch_{bi:03d}.tar"
            tf = tarfile.open(OUT / cur_name, "w")
            cur_bytes = 0
        tf.add(fp, arcname=arc)
        cur_bytes += sz
    if tf is not None:
        tf.close()
        batches.append(cur_name)
    log(f"Packed {len(files)} PNGs into {len(batches)} tar batch(es) in {OUT}")
    return batches


def build_proof_and_luma(clip_dir: pathlib.Path, segs: list[int], smoke: bool) -> tuple[dict, list[int]]:
    sub = "smoke_frames" if smoke else "frames"
    luma_report: dict[str, dict] = {}
    low_segs: list[int] = []
    thumbs: list[tuple[int, pathlib.Path]] = []
    try:
        import numpy as np
        from PIL import Image, ImageDraw
    except Exception as exc:
        log(f"Skipping proof/luma (missing PIL/numpy): {exc}")
        return luma_report, low_segs

    for idx in sorted(segs):
        fdir = clip_dir / "segs_cpu" / str(idx) / sub
        pngs = sorted(p for p in fdir.glob("*.png") if p.stat().st_size > 1024) if fdir.exists() else []
        if not pngs:
            continue
        mid = pngs[len(pngs) // 2]
        thumbs.append((idx, mid))
        sample_pngs = [pngs[0], mid, pngs[-1]] if len(pngs) >= 3 else pngs
        vals = []
        for sp in sample_pngs:
            arr = np.asarray(Image.open(sp).convert("RGB"), dtype=np.float32)
            y = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
            vals.append(y.reshape(-1))
        cat = np.concatenate(vals)
        mean_y = float(cat.mean())
        p10_y = float(np.percentile(cat, 10))
        p90_y = float(np.percentile(cat, 90))
        flagged = mean_y < 40.0
        if flagged:
            low_segs.append(idx)
        luma_report[str(idx)] = {
            "mean": round(mean_y, 2),
            "p10": round(p10_y, 2),
            "p90": round(p90_y, 2),
            "low_luma": flagged,
            "frames": len(pngs),
        }

    (OUT / "luma_report.json").write_text(json.dumps(luma_report, indent=2) + "\n", encoding="utf-8")

    if thumbs:
        sample_im = Image.open(thumbs[0][1]).convert("RGB")
        tw = 320
        th = max(120, int(round(tw * sample_im.height / max(1, sample_im.width))))
        cols = min(6, max(1, int(math.ceil(math.sqrt(len(thumbs))))))
        rows = int(math.ceil(len(thumbs) / cols))
        grid = Image.new("RGB", (cols * tw, rows * th), (16, 18, 22))
        draw = ImageDraw.Draw(grid)
        for pos, (idx, p) in enumerate(thumbs):
            r, c = divmod(pos, cols)
            im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            grid.paste(im, (c * tw, r * th))
            draw.rectangle((c * tw + 4, r * th + 4, c * tw + 112, r * th + 24), fill=(0, 0, 0))
            ml = luma_report.get(str(idx), {}).get("mean", 0.0)
            col = (255, 110, 110) if ml < 40.0 else (255, 230, 120)
            draw.text((c * tw + 10, r * th + 8), f"S{idx:03d} Y={ml:.0f}", fill=col)
        grid.save(OUT / "all_scenes_proof.jpg", quality=92)
        log(f"Saved all_scenes_proof.jpg ({len(thumbs)} tiles, low_luma={low_segs})")

    return luma_report, low_segs


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    log("=== ITW Kaggle Blender __BLENDER_VER__ Worker Starting ===")
    assets_tar = find_input("tse_assets.tar.gz")
    if assets_tar:
        log(f"Unpacking Tier-1 assets tar: {assets_tar}")
        safe_extract(assets_tar, TSE)
    else:
        assets_dir = find_input_dir("assets/forma") or find_input_dir("bounce/render/blender_render.py")
        if not assets_dir:
            raise FileNotFoundError("Neither tse_assets.tar.gz nor auto-unpacked assets/ found under /kaggle/input")
        log(f"Overlaying auto-unpacked Tier-1 assets dir: {assets_dir}")
        overlay_tree(assets_dir, TSE)

    bakes_tar = find_input("ep_code_bakes.tar.gz")
    if bakes_tar:
        log(f"Unpacking Tier-2 bakes tar: {bakes_tar}")
        safe_extract(bakes_tar, TSE)
    else:
        bakes_dir = find_input_dir("job_spec.json")
        if not bakes_dir:
            raise FileNotFoundError("Neither ep_code_bakes.tar.gz nor auto-unpacked job_spec.json found under /kaggle/input")
        log(f"Overlaying auto-unpacked Tier-2 bakes dir: {bakes_dir}")
        overlay_tree(bakes_dir, TSE)

    spec = json.loads((TSE / "job_spec.json").read_text(encoding="utf-8"))
    clip_dir = TSE / "bounce" / "clips" / spec["clip_name"]
    segs = [int(i) for i in spec["segs"]]
    smoke = bool(spec.get("smoke", False))
    res = str(spec["res"])
    samples = int(spec["samples"])
    blur = float(spec["blur"])
    dof = int(spec["dof"])
    quality = str(spec["quality"])
    fps = int(spec["fps"])
    aspect = str(spec["aspect"])
    req_workers = int(spec["workers"])
    max_hours = float(spec.get("max_hours", 11.2))
    cached_map = {int(k): set(int(x) for x in v) for k, v in spec.get("already_cached_frames", {}).items()}

    nv_dirs = install_blender_and_egl()
    n_gpus = probe_gpu(nv_dirs)
    workers = max(1, min(req_workers, max(1, n_gpus * 2), len(segs)))
    log(f"Config: clip={spec['clip_name']} segs={len(segs)} smoke={smoke} res={res} samples={samples} dof={dof} workers={workers} (n_gpus={n_gpus})")

    # Longest-first by bake.json size for optimal multi-GPU packing
    segs.sort(key=lambda i: -(clip_dir / "segs_cpu" / str(i) / "bake.json").stat().st_size)

    render_py = str(TSE / "bounce" / "render" / "blender_render.py")
    slot_lock = threading.Lock()
    slot_counter = [0]
    done_segs: list[int] = []
    skipped_segs: list[int] = []
    err_segs: list[int] = []
    checkpointed_segs: list[int] = []
    frames_rendered = [0]
    results_lock = threading.Lock()

    def run_seg(idx: int) -> None:
        elapsed_h = (time.time() - T0) / 3600.0
        if elapsed_h >= max_hours:
            log(f"[CHECKPOINT] Skipping seg={idx:03d} (elapsed {elapsed_h:.2f}h >= {max_hours:.2f}h)")
            with results_lock:
                checkpointed_segs.append(idx)
            return

        with slot_lock:
            slot = slot_counter[0]
            slot_counter[0] += 1
        gpu_id = slot % max(1, n_gpus)

        bake_path = clip_dir / "segs_cpu" / str(idx) / "bake.json"
        total_fr = max(1, len(json.loads(bake_path.read_text(encoding="utf-8")).get("frames", [])))
        sub = "smoke_frames" if smoke else "frames"
        fdir = clip_dir / "segs_cpu" / str(idx) / sub
        fdir.mkdir(parents=True, exist_ok=True)

        if smoke:
            mid = max(1, int(round(total_fr * 0.5)))
            ranges = [(mid, mid)]
        else:
            ranges = missing_ranges(total_fr, cached_map.get(idx, set()))
            if not ranges:
                log(f"[CACHED] seg={idx:03d} (all {total_fr} frames already local)")
                with results_lock:
                    skipped_segs.append(idx)
                return

        env = dict(os.environ)
        env["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
        env["SEG"] = str(idx)
        env["BOUNCE_FPS"] = str(fps)
        env["TSE_ASPECT"] = aspect
        env["GPU_HQ"] = "1"
        env["CINEMA_HQ"] = "1"
        env["PAINTED"] = "1"
        if os.path.exists("/usr/share/glvnd/egl_vendor.d/10_nvidia.json"):
            env["__EGL_VENDOR_LIBRARY_FILENAMES"] = "/usr/share/glvnd/egl_vendor.d/10_nvidia.json"
        if nv_dirs:
            cur = env.get("LD_LIBRARY_PATH", "")
            env["LD_LIBRARY_PATH"] = ":".join(nv_dirs) + (f":{cur}" if cur else "")

        t_seg = time.time()
        seg_fr = 0
        for a, b in ranges:
            ok = False
            for att in range(1, 4):
                cmd = [
                    str(BL_BIN), "-b", "--factory-startup", "-noaudio",
                    "--python", render_py, "--",
                    str(bake_path), str(fdir),
                    "--res", res,
                    "--samples", str(samples),
                    "--frames", f"{a}-{b}",
                    "--blur", str(blur),
                    "--dof", str(dof),
                    "--quality", quality,
                ]
                r = subprocess.run(cmd, env=env, capture_output=True, text=True)
                if r.returncode == 0 and "RENDERED" in (r.stdout or ""):
                    seg_fr += (b - a + 1)
                    ok = True
                    break
                err_txt = ((r.stdout or "")[-2500:] + "\n---\n" + (r.stderr or "")[-2500:])
                (OUT / f"err_seg_{idx:03d}.txt").write_text(err_txt, encoding="utf-8")
                log(f"[RETRY] seg={idx:03d} gpu={gpu_id} range={a}-{b} att={att}/3 rc={r.returncode}")
            if not ok:
                log(f"[ERR] seg={idx:03d} failed on range {a}-{b}")
                with results_lock:
                    err_segs.append(idx)
                return

        log(f"[DONE] seg={idx:03d} gpu={gpu_id} frames={seg_fr} dt={time.time() - t_seg:.1f}s")
        with results_lock:
            done_segs.append(idx)
            frames_rendered[0] += seg_fr

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(run_seg, i) for i in segs]
        for f in concurrent.futures.as_completed(futs):
            try:
                f.result()
            except Exception as exc:
                log(f"[EXC] {exc!r}")

    batches = pack_chunked_tars(clip_dir, done_segs, smoke=smoke)
    _, low_segs = build_proof_and_luma(clip_dir, done_segs, smoke=smoke)

    summary = {
        "clip_name": spec["clip_name"],
        "smoke": smoke,
        "res": res,
        "samples": samples,
        "dof": dof,
        "fps": fps,
        "aspect": aspect,
        "n_gpus": n_gpus,
        "workers": workers,
        "done_segs": sorted(done_segs),
        "skipped_segs": sorted(skipped_segs),
        "err_segs": sorted(err_segs),
        "checkpointed_segs": sorted(checkpointed_segs),
        "low_luma_segs": low_segs,
        "frames_rendered": frames_rendered[0],
        "batches": batches,
        "elapsed_s": round(time.time() - T0, 1),
    }
    (OUT / "render_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    log(f"=== SUMMARY done={len(done_segs)} skipped={len(skipped_segs)} err={len(err_segs)} checkpointed={len(checkpointed_segs)} frames={frames_rendered[0]} dt={summary['elapsed_s']}s ===")
    return 1 if (err_segs and not done_segs) else 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _write_kernel_bundle(
    stage_dir: Path,
    user: str,
    kernel_slug: str,
    assets_ref: str,
    bakes_ref: str,
    accelerator: str,
) -> Path:
    kdir = stage_dir / "kernel"
    if kdir.exists():
        shutil.rmtree(kdir)
    kdir.mkdir(parents=True, exist_ok=True)
    worker_py = (
        WORKER_TEMPLATE
        .replace("__BLENDER_VER__", BLENDER_VER)
        .replace("__BLENDER_URL__", BLENDER_URL)
        .replace("__MAX_TAR_BYTES__", str(MAX_TAR_BYTES))
    )
    worker_path = kdir / "kaggle_blender_worker.py"
    worker_path.write_text(worker_py, encoding="utf-8")

    # Pitfall guard: Kaggle derives URL slug from title -> keep title identical to kernel_slug
    safe_slug = _slugify(kernel_slug)
    meta = {
        "id": f"{user}/{safe_slug}",
        "title": safe_slug,
        "code_file": "kaggle_blender_worker.py",
        "language": "python",
        "kernel_type": "script",
        "is_private": True,
        "enable_gpu": True,
        "enable_internet": True,
        "machine_shape": accelerator,
        "dataset_sources": [assets_ref, bakes_ref],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    (kdir / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log(f"[KERNEL] Prepared {kdir} (id={user}/{safe_slug}, accel={accelerator})")
    return kdir


def _safe_extract_tar(tar_path: Path, dest: Path) -> int:
    base = dest.resolve()
    count = 0
    with tarfile.open(tar_path, "r:*") as tf:
        for m in tf.getmembers():
            target = (base / m.name).resolve()
            if not str(target).startswith(str(base)):
                raise RuntimeError(f"Blocked unsafe archive path: {m.name}")
            if m.isfile():
                count += 1
        tf.extractall(dest)
    return count


def _pull_outputs(kernel_ref: str, clip_dir: Path, ep_dir: Path | None, env: dict[str, str], dl_dir: Path) -> int:
    dl_dir.mkdir(parents=True, exist_ok=True)
    log(f"[PULL] Downloading output from {kernel_ref} -> {dl_dir}")
    _run_kaggle(["kernels", "output", kernel_ref, "-p", str(dl_dir), "--force", "--page-size", "100"], env, check=True, timeout=1800)

    sum_path = dl_dir / "render_summary.json"
    if not sum_path.exists():
        log("[WARN] render_summary.json not found in kernel output; check `kaggle kernels logs`.")
    else:
        summary = json.loads(sum_path.read_text(encoding="utf-8"))
        log(f"[PULL] Summary: done={len(summary.get('done_segs', []))} err={len(summary.get('err_segs', []))} "
            f"checkpointed={len(summary.get('checkpointed_segs', []))} frames={summary.get('frames_rendered', 0)} "
            f"elapsed={summary.get('elapsed_s', '?')}s")
        if summary.get("low_luma_segs"):
            log(f"[LUMA] Dark segments (<40.0) for Pass-2 --segs: {','.join(str(x) for x in summary['low_luma_segs'])}")

    extracted = 0
    for tb in sorted(dl_dir.glob("frames_batch_*.tar")):
        n = _safe_extract_tar(tb, clip_dir)
        log(f"[UNPACK] {tb.name} -> {n} files")
        extracted += n

    for aux in ("all_scenes_proof.jpg", "luma_report.json", "render_summary.json", "render.log"):
        src = dl_dir / aux
        if src.exists():
            shutil.copy2(src, clip_dir / aux)
            if ep_dir and ep_dir.exists() and aux in ("all_scenes_proof.jpg", "luma_report.json"):
                shutil.copy2(src, ep_dir / aux)
    log(f"[PULL] Total extracted frame files: {extracted}")
    return 0


def _join_raw_mp4(clip_dir: Path, segs_root: Path, fps: int) -> None:
    try:
        import local_gpu_render as lgr  # type: ignore
        avail = sorted(int(d.name) for d in segs_root.iterdir() if d.is_dir() and d.name.isdigit() and (d / "bake.json").exists())
        lgr._join_to_raw_mp4(clip_dir, segs_root, avail, fps=fps)
        return
    except Exception:
        pass
    avail = sorted(int(d.name) for d in segs_root.iterdir() if d.is_dir() and d.name.isdigit() and (d / "bake.json").exists())
    frames: list[Path] = []
    for i in avail:
        fdir = segs_root / str(i) / "frames"
        if fdir.exists():
            frames.extend(sorted(p for p in fdir.glob("*.png") if p.stat().st_size > 1024))
    if not frames:
        log("[WARN] No PNG frames available for --join.")
        return
    concat_file = clip_dir / "_concat_raw.txt"
    lines = [f"file '{p.resolve()}'\nduration {1.0 / max(1, fps):.6f}" for p in frames]
    lines.append(f"file '{frames[-1].resolve()}'")
    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    dest = clip_dir / "raw.mp4"
    try:
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-vsync", "cfr", "-r", str(fps),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            str(dest),
        ], check=True)
    finally:
        concat_file.unlink(missing_ok=True)
    log(f"[JOIN] Wrote {dest} ({len(frames)} PNG frames @ {fps}fps)")


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Turnkey Kaggle Free-GPU (T4 x2) Blender 4.0.2 EEVEE renderer.")
    ap.add_argument("--ep", default="", help="Episode number/dir under townvid/episodes/ (e.g. 028)")
    ap.add_argument("--clip", default="", help="Explicit clip directory path (overrides --ep lookup)")
    ap.add_argument("--check-auth", action="store_true", help="Verify Kaggle credentials & print weekly GPU/TPU quota")
    ap.add_argument("--dry-run", action="store_true", help="Stage bundles + metadata locally without contacting Kaggle API")
    ap.add_argument("--segs", default="", help="Comma-separated segment IDs/ranges (e.g. 0,4,12-15)")
    ap.add_argument("--smoke", action="store_true", help="Render 1 mid-frame per selected segment for fast GPU verification")
    ap.add_argument("--res", default="", help="Render resolution WxH (default: 1280x720 for 16:9, 720x1280 for 9:16)")
    ap.add_argument("--samples", type=int, default=4, help="EEVEE TAA render samples (default: 4)")
    ap.add_argument("--blur", type=float, default=0.0, help="Motion blur shutter (default: 0.0)")
    ap.add_argument("--dof", type=int, default=0, help="DOF mode: 0=auto from LOOK['dof'], >0 fixed f-stop, <0 off (default: 0)")
    ap.add_argument("--quality", default="preview", help="Quality preset for blender_render.py (default: preview)")
    ap.add_argument("--fps", type=int, default=0, help="Override BOUNCE_FPS (default: ep_config.RENDER_FPS or 24)")
    ap.add_argument("--workers", type=int, default=4, help="Concurrent Blender workers on T4 x2 (default: 4)")
    ap.add_argument("--accelerator", default="NvidiaTeslaT4", help="Kaggle machine_shape (default: NvidiaTeslaT4)")
    ap.add_argument("--timeout", type=int, default=14400, help="Kaggle kernel run timeout seconds, max 43200 (default: 14400)")
    ap.add_argument("--max-hours", type=float, default=11.2, help="Graceful checkpoint hour cap before 12h limit (default: 11.2)")
    ap.add_argument("--assets-slug", default="itw-tse-assets", help="Tier-1 reusable assets dataset slug")
    ap.add_argument("--update-assets", action="store_true", help="Force uploading a new version of Tier-1 assets dataset")
    ap.add_argument("--skip-assets", action="store_true", help="Skip creating/updating Tier-1 assets dataset")
    ap.add_argument("--bakes-slug", default="", help="Tier-2 episode bakes dataset slug (default: itw-ep<NNN>-bakes)")
    ap.add_argument("--kernel-slug", default="", help="Kaggle kernel slug (default: itw-blender-render-ep<NNN>)")
    ap.add_argument("--kaggle-user", default="", help="Explicit Kaggle username (auto-resolved when omitted)")
    ap.add_argument("--no-wait", action="store_true", help="Push kernel and return without polling until complete")
    ap.add_argument("--poll-sec", type=int, default=25, help="Status polling interval in seconds (default: 25)")
    ap.add_argument("--status", action="store_true", help="Check status of <user>/<kernel-slug>")
    ap.add_argument("--logs", action="store_true", help="Print logs of <user>/<kernel-slug>")
    ap.add_argument("--pull", action="store_true", help="Download and unpack outputs from <user>/<kernel-slug>")
    ap.add_argument("--join", action="store_true", help="Concatenate local frames into raw.mp4 via ffmpeg after --pull")
    return ap


def main() -> int:
    ap = build_arg_parser()
    args = ap.parse_args()

    env, auth_src = _prepare_kaggle_auth()
    if args.check_auth:
        return _check_auth_cmd(env, auth_src, args.kaggle_user)

    if not args.ep and not args.clip:
        ap.error("Specify --check-auth, or at least one of --ep / --clip.")

    studio = _find_studio_root()
    engine = _find_engine_root(studio)
    ep_tag, cfg, ep_dir, clip_dir = _resolve_ep_and_clip(args, studio, engine)
    bakes_slug = _slugify(args.bakes_slug or f"itw-ep{ep_tag}-bakes")
    kernel_slug = _slugify(args.kernel_slug or f"itw-blender-render-ep{ep_tag}")
    assets_slug = _slugify(args.assets_slug)

    aspect = os.environ.get("TSE_ASPECT", "").strip() or (str(getattr(cfg, "ASPECT", "16:9")) if cfg else "16:9")
    if aspect not in ("16:9", "9:16"):
        aspect = "16:9"
    fps = args.fps or (int(getattr(cfg, "RENDER_FPS", 24)) if cfg else 24)
    res = args.res.strip() or ("720x1280" if aspect == "9:16" else "1280x720")

    user = _resolve_username(env, args.kaggle_user) if args.dry_run else ""
    if not args.dry_run:
        if auth_src == "missing":
            raise SystemExit("No Kaggle credentials found. Set KAGGLE_API_TOKEN or ~/.kaggle/access_token, then retry.")
        user = _resolve_username(env, args.kaggle_user)
        if not user:
            raise SystemExit("Could not determine Kaggle username. Run `kaggle config view` or pass --kaggle-user.")
    elif not user:
        user = "your-kaggle-user"

    kernel_ref = f"{user}/{kernel_slug}"
    assets_ref = f"{user}/{assets_slug}"
    bakes_ref = f"{user}/{bakes_slug}"
    segs_root = _find_segs_root(clip_dir)
    stage_dir = Path(f"/tmp/itw_kaggle_ep{ep_tag}")
    dl_dir = stage_dir / "output"

    if args.status:
        r = _run_kaggle(["kernels", "status", kernel_ref], env, check=False, timeout=45)
        print((r.stdout or r.stderr or "").strip())
        return r.returncode

    if args.logs:
        r = _run_kaggle(["kernels", "logs", kernel_ref], env, check=False, timeout=60)
        print((r.stdout or r.stderr or "").strip())
        return r.returncode

    if args.pull:
        rc = _pull_outputs(kernel_ref, clip_dir, ep_dir, env, dl_dir)
        if rc == 0 and args.join and not args.smoke:
            _join_raw_mp4(clip_dir, segs_root, fps=fps)
        return rc

    if not segs_root.exists():
        raise SystemExit(f"Segment directory not found: {segs_root}")
    available = sorted(int(d.name) for d in segs_root.iterdir() if d.is_dir() and d.name.isdigit() and (d / "bake.json").exists())
    if not available:
        raise SystemExit(f"No segments with bake.json found under {segs_root}")
    selected = _parse_segs(args.segs, available)
    if not selected:
        raise SystemExit(f"No matching segments for --segs {args.segs!r} (available: {available[0]}..{available[-1]})")

    # Skip frames already rendered locally (>1024 B)
    already_cached: dict[str, list[int]] = {}
    if not args.smoke:
        for idx in selected:
            fdir = segs_root / str(idx) / "frames"
            if fdir.exists():
                done_fr = [int(p.stem) for p in sorted(fdir.glob("*.png")) if p.stem.isdigit() and p.stat().st_size > 1024]
                if done_fr:
                    already_cached[str(idx)] = done_fr

    job_spec = {
        "clip_name": clip_dir.name,
        "ep": ep_tag,
        "segs": selected,
        "smoke": args.smoke,
        "res": res,
        "samples": args.samples,
        "blur": args.blur,
        "dof": args.dof,
        "quality": args.quality,
        "fps": fps,
        "aspect": aspect,
        "workers": args.workers,
        "max_hours": args.max_hours,
        "already_cached_frames": already_cached,
    }

    stage_dir.mkdir(parents=True, exist_ok=True)
    assets_ds_dir = None
    if not args.skip_assets:
        assets_ds_dir = _build_assets_bundle(engine, stage_dir, user, assets_slug)
    bakes_ds_dir = _build_bakes_bundle(engine, clip_dir, segs_root, selected, stage_dir, user, bakes_slug, job_spec)
    kernel_dir = _write_kernel_bundle(stage_dir, user, kernel_slug, assets_ref, bakes_ref, args.accelerator)

    if args.dry_run:
        log("[DRY-RUN] Staging complete. Exact commands that would run:")
        if assets_ds_dir is not None:
            log(f"  kaggle datasets create -p {assets_ds_dir} -t -r skip   # or `version -m ... -d` if exists")
            log(f"  kaggle datasets status {assets_ref}")
        log(f"  kaggle datasets create -p {bakes_ds_dir} -t -r skip   # or `version -m ... -d` if exists")
        log(f"  kaggle datasets status {bakes_ref}")
        log(f"  kaggle kernels push -p {kernel_dir} -t {min(43200, args.timeout)} --accelerator {args.accelerator}")
        log(f"  kaggle kernels status {kernel_ref}")
        log(f"  kaggle kernels output {kernel_ref} -p {dl_dir} --force --page-size 100")
        return 0

    if assets_ds_dir is not None:
        _publish_dataset(assets_ds_dir, assets_ref, env, force_version=args.update_assets, message=f"ITW engine assets sync ({time.strftime('%Y-%m-%d %H:%M')})")
    _publish_dataset(bakes_ds_dir, bakes_ref, env, force_version=True, message=f"ep{ep_tag} bakes ({len(selected)} segs, smoke={args.smoke})")

    timeout_s = max(300, min(43200, args.timeout))
    log(f"[PUSH] Pushing kernel {kernel_ref} (accelerator={args.accelerator}, timeout={timeout_s}s)...")
    pr = _run_kaggle(["kernels", "push", "-p", str(kernel_dir), "-t", str(timeout_s), "--accelerator", args.accelerator], env, check=True, timeout=180)
    push_txt = ((pr.stdout or "") + "\n" + (pr.stderr or "")).strip()
    if push_txt:
        log(f"[PUSH] {push_txt}")
    if "kernel push error" in push_txt.lower() or ("error:" in push_txt.lower() and "successfully pushed" not in push_txt.lower()):
        raise RuntimeError(f"Kaggle rejected kernel push (CLI exited 0): {push_txt}")
    log(f"[PUSH] Submitted {kernel_ref}")

    if args.no_wait:
        log(f"Run later: python3 {Path(__file__).name} --ep {args.ep or ep_tag} --status | --logs | --pull")
        return 0

    transient_404 = 0
    while True:
        time.sleep(max(5, args.poll_sec))
        sr = _run_kaggle(["kernels", "status", kernel_ref], env, check=False, timeout=45)
        st = ((sr.stdout or "") + " " + (sr.stderr or "")).strip()
        log(f"[STATUS] {st}")
        low = st.lower()
        if "complete" in low:
            break
        if ("404" in low or "not found" in low) and transient_404 < 6:
            transient_404 += 1
            log(f"[STATUS] Waiting for kernel propagation ({transient_404}/6)...")
            continue
        if ("error" in low and "client error" not in low) or "cancel" in low or ("404" in low and transient_404 >= 6):
            log("[ERR] Kernel ended abnormally. Fetching tail of logs:")
            lr = _run_kaggle(["kernels", "logs", kernel_ref], env, check=False, timeout=60)
            print(((lr.stdout or "") + "\n" + (lr.stderr or ""))[-2500:])
            return 1

    rc = _pull_outputs(kernel_ref, clip_dir, ep_dir, env, dl_dir)
    if rc == 0 and args.join and not args.smoke:
        _join_raw_mp4(clip_dir, segs_root, fps=fps)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
