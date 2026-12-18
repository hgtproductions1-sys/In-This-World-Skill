#!/usr/bin/env python3
"""
Google Colab T4 GPU Headless Blender 4.0.2 Render Bridge for Faceless Video Studio.

Subcommands:
  1. Render a .blend file on Colab's T4 GPU:
       python3 tools/colab_blender.py render-blend scene.blend --out public/renders/shot.png --engine CYCLES --samples 64
  2. Render a custom Blender .py script on Colab's T4 GPU:
       python3 tools/colab_blender.py render-script my_scene.py --out public/renders/custom.png
  3. Render all 50 frames (4 turnarounds + 46 1080x1920 shots) of Roblox R6 Anime Ep 1 on one warm Colab T4 session:
       python3 tools/colab_blender.py render-roblox-ep1
  4. Render multi-episode town-story-engine 3D batches (e.g. Ep013-Ep015) on one warm Colab T4 session:
       python3 tools/colab_blender.py render-townvid --eps 013 014 015
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parents[1]
COLAB_BIN = Path.home() / ".local" / "bin" / "colab"
COLAB_PY = Path.home() / ".local" / "share" / "uv" / "tools" / "google-colab-cli" / "bin" / "python"

BLENDER_URL = "https://download.blender.org/release/Blender4.0/blender-4.0.2-linux-x64.tar.xz"
REMOTE_BLENDER = "/content/blender-4.0.2-linux-x64/blender"


def log(msg: str) -> None:
    print(f"[Colab-Blender {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def ensure_colab_auth() -> None:
    """Verify cached colab-cli OAuth token or exchange new $COLAB_OAUTH_CODE_V* once into keyring."""
    if not COLAB_BIN.exists() or not COLAB_PY.exists():
        raise RuntimeError(
            "google-colab-cli is not installed. Run: /opt/pipx/bin/uv tool install google-colab-cli"
        )
    helper = r'''
import hashlib, json, os, sys
from importlib import resources
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from colab_cli.auth import (
    PUBLIC_SCOPES,
    REMOTE_REDIRECT_URI,
    _get_token_from_keyring,
    _save_token_to_keyring,
)

raw = (
    os.environ.get("COLAB_OAUTH_CODE_V6", "").strip()
    or os.environ.get("COLAB_OAUTH_CODE_V5", "").strip()
    or os.environ.get("COLAB_OAUTH_CODE_V4", "").strip()
    or os.environ.get("COLAB_OAUTH_CODE_V3", "").strip()
    or os.environ.get("COLAB_OAUTH_CODE_V2", "").strip()
    or os.environ.get("COLAB_OAUTH_AUTH_CODE", "").strip()
)
stamp_path = os.path.expanduser("~/.config/colab-cli/active_code_sha256.txt")
code_hash = hashlib.sha256(raw.encode()).hexdigest()[:16] if raw else ""
stamp_matches = (not raw) or (os.path.exists(stamp_path) and open(stamp_path).read().strip() == code_hash)

if stamp_matches:
    tok_str = _get_token_from_keyring()
    if tok_str:
        try:
            creds = Credentials.from_authorized_user_info(json.loads(tok_str))
            if creds.valid:
                print("AUTH_READY_CACHED")
                sys.exit(0)
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
                _save_token_to_keyring(creds.to_json())
                print("AUTH_READY_REFRESHED")
                sys.exit(0)
        except Exception:
            pass

if not raw:
    print("ERR_NO_CODE")
    sys.exit(2)

sess_file = os.path.expanduser("~/.config/colab-cli/sessions.json")
if os.path.exists(sess_file) and not stamp_matches:
    os.remove(sess_file)

if raw.startswith("{"):
    creds = Credentials.from_authorized_user_info(json.loads(raw))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    _save_token_to_keyring(creds.to_json())
    os.makedirs(os.path.dirname(stamp_path), exist_ok=True)
    open(stamp_path, "w").write(code_hash)
    print("AUTH_READY_JSON")
    sys.exit(0)

vpath = os.path.expanduser("~/.config/colab-cli/pkce_verifier.txt")
verifier = open(vpath).read().strip() if os.path.exists(vpath) else None

cfg = json.loads(resources.files("colab_cli").joinpath("oauth_config.json").read_text())
flow = InstalledAppFlow.from_client_config(
    cfg, PUBLIC_SCOPES, code_verifier=verifier, autogenerate_code_verifier=False
)
flow.redirect_uri = REMOTE_REDIRECT_URI
flow.oauth2session.scope = None
token = flow.fetch_token(code=raw)
flow.oauth2session.scope = token.get("scope")
_save_token_to_keyring(flow.credentials.to_json())
os.makedirs(os.path.dirname(stamp_path), exist_ok=True)
open(stamp_path, "w").write(code_hash)
print("AUTH_READY_EXCHANGED")
'''
    r = subprocess.run([str(COLAB_PY), "-c", helper], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(
            f"Colab OAuth authentication failed ({r.stderr.splitlines()[-1] if r.stderr else r.stdout.strip()}). "
            "Save a fresh code minted from this VM's PKCE link into COLAB_OAUTH_CODE_V6."
        )
    log(f"OAuth verified ({r.stdout.strip()})")


class ColabBlenderSession:
    def __init__(self, session: str = "blender", gpu: str = "T4", keep_alive: bool = True, require_gpu: bool = False) -> None:
        self.session = session
        self.gpu = gpu
        self.keep_alive = keep_alive
        self.require_gpu = require_gpu
        self.has_gpu = False

    def _run_colab(
        self, args: list[str], input_text: str | None = None, check: bool = True, timeout: int | None = 360
    ) -> subprocess.CompletedProcess:
        cmd = [str(COLAB_BIN)] + args
        return subprocess.run(cmd, input=input_text, capture_output=True, text=True, check=check, timeout=timeout)

    def __enter__(self) -> "ColabBlenderSession":
        ensure_colab_auth()
        sess = self._run_colab(["sessions"], check=False, timeout=30)
        sess_out = sess.stdout or ""
        if self.session not in sess_out:
            if "colab_w1" in sess_out and self.session == "blender":
                self.session = "colab_w1"
                log("Reusing active Colab session 'colab_w1'")
            else:
                log(f"Allocating warm Colab {self.gpu} GPU runtime (session='{self.session}')...")
                r = self._run_colab(["new", "-s", self.session, "--gpu", self.gpu], check=False, timeout=90)
                if r.returncode != 0:
                    if self.require_gpu:
                        raise RuntimeError(f"Colab {self.gpu} GPU allocation failed (--require-gpu set): {r.stderr or r.stdout}")
                    log(f"{self.gpu} GPU currently on quota cooldown; allocating warm Colab CPU runtime '{self.session}'...")
                    r_cpu = self._run_colab(["new", "-s", self.session], check=False, timeout=90)
                    if r_cpu.returncode != 0:
                        raise RuntimeError(f"colab new failed:\n{r.stderr}\n{r_cpu.stderr}")
        else:
            log(f"Reusing active Colab session '{self.session}'")

        self.bootstrap_blender()
        if self.require_gpu and not self.has_gpu:
            raise RuntimeError("Colab session did not allocate a GPU (--require-gpu set)")
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if not self.keep_alive:
            log(f"Stopping Colab runtime '{self.session}'...")
            self._run_colab(["stop", "-s", self.session], check=False, timeout=30)
        else:
            log(f"Keeping warm Colab session '{self.session}' alive for future renders.")

    def exec_py(self, code: str, timeout: int = 320) -> str:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf:
            tf.write(code)
            tf_path = tf.name
        try:
            for att in range(3):
                try:
                    r = self._run_colab(
                        ["exec", "-s", self.session, "--timeout", str(timeout), "-f", tf_path],
                        check=False,
                        timeout=timeout + 20,
                    )
                    if r.returncode == 0:
                        return r.stdout
                    err_msg = f"colab exec failed (rc={r.returncode}):\n{r.stdout}\n{r.stderr}"
                except subprocess.TimeoutExpired as exc:
                    err_msg = f"colab exec timed out after {timeout}s: {exc}"
                if att == 2:
                    raise RuntimeError(err_msg)
                log(f"exec_py retry ({att + 1}/3): {err_msg.splitlines()[0]}")
                time.sleep(3)
            return ""
        finally:
            os.unlink(tf_path)

    def _upload_one(self, local_path: Path, remote_path: str) -> None:
        sz_mb = local_path.stat().st_size / (1024 * 1024)
        up_to = max(60, int(sz_mb * 4) + 60)
        for att in range(3):
            try:
                r = self._run_colab(["upload", "-s", self.session, str(local_path), remote_path], check=False, timeout=up_to)
                if r.returncode == 0:
                    return
                err_msg = f"colab upload failed:\n{r.stdout}\n{r.stderr}"
            except subprocess.TimeoutExpired as exc:
                err_msg = f"colab upload timed out after {up_to}s: {exc}"
            if att == 2:
                raise RuntimeError(err_msg)
            log(f"upload retry ({att + 1}/3) for {local_path.name}")
            time.sleep(3)

    def upload(self, local_path: Path, remote_path: str) -> None:
        sz_bytes = local_path.stat().st_size
        sz_mb = sz_bytes / (1024 * 1024)
        log(f"Uploading {local_path.name} ({sz_mb:.1f} MB) -> {remote_path}")
        chunk_bytes = 35 * 1024 * 1024
        if sz_bytes <= 38 * 1024 * 1024:
            self._upload_one(local_path, remote_path)
            return
        with tempfile.TemporaryDirectory() as utd:
            utd_p = Path(utd)
            data_b = local_path.read_bytes()
            rparts: list[str] = []
            for ci, off in enumerate(range(0, sz_bytes, chunk_bytes)):
                cp = utd_p / f"up_{ci:03d}.part"
                cp.write_bytes(data_b[off : off + chunk_bytes])
                rp = f"/content/_up_part_{ci:03d}"
                self._upload_one(cp, rp)
                rparts.append(rp)
            self.exec_py(
                f'import os, subprocess; subprocess.run(["bash", "-c", "cat /content/_up_part_* > {remote_path} && rm -f /content/_up_part_*"], check=True); print("UPLOAD_JOINED", os.path.getsize({json.dumps(remote_path)}))',
                timeout=45,
            )

    def download(self, remote_path: str, local_path: Path) -> None:
        local_path.parent.mkdir(parents=True, exist_ok=True)
        log(f"Downloading {remote_path} -> {local_path}")
        r = self._run_colab(["download", "-s", self.session, remote_path, str(local_path)], check=False, timeout=120)
        if r.returncode != 0:
            raise RuntimeError(f"colab download failed:\n{r.stdout}\n{r.stderr}")

    def bootstrap_blender(self) -> None:
        log("Ensuring headless Blender 4.0.2 + Mesa/EGL on Colab VM...")
        out = self.exec_py(
            f"""
import json, os, pathlib, shutil, subprocess
if not os.path.exists("{REMOTE_BLENDER}"):
    subprocess.run(["apt-get", "update", "-qq"], check=True)
    subprocess.run([
        "apt-get", "install", "-y", "-qq",
        "libegl1", "libgl1", "libgl1-mesa-dri", "libxi6", "libxkbcommon0", "libsm6",
        "libxrender1", "libxfixes3", "libxxf86vm1", "xz-utils"
    ], check=True)
    subprocess.run([
        "bash", "-c",
        "curl -sL {BLENDER_URL} | tar -xJ -C /content"
    ], check=True)
if os.path.exists("/usr/lib64-nvidia/libEGL_nvidia.so.0"):
    os.makedirs("/usr/share/glvnd/egl_vendor.d", exist_ok=True)
    pathlib.Path("/usr/share/glvnd/egl_vendor.d/10_nvidia.json").write_text(json.dumps({{
        "file_format_version": "1.0.0",
        "ICD": {{"library_path": "/usr/lib64-nvidia/libEGL_nvidia.so.0"}},
    }}))
    pathlib.Path("/etc/ld.so.conf.d/00-nvidia.conf").write_text("/usr/lib64-nvidia\\n")
    subprocess.run(["ldconfig"], check=False)
gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True) if shutil.which("nvidia-smi") else None
gtxt = gpu.stdout.strip() if (gpu and gpu.returncode == 0) else ""
print("COLAB_HW:", gtxt if gtxt else f"CPU ({{os.cpu_count()}} vCPUs)")
""",
            timeout=180,
        )
        for line in out.splitlines():
            if "COLAB_HW:" in line:
                log(line.strip())
                self.has_gpu = ("MiB" in line) or ("Tesla" in line) or ("NVIDIA" in line)


def cmd_render_blend(args: argparse.Namespace) -> None:
    blend_in = Path(args.blend_file).resolve()
    out_png = Path(args.out).resolve()
    if not blend_in.exists():
        raise FileNotFoundError(f"Blend file not found: {blend_in}")

    with ColabBlenderSession(session=args.session, keep_alive=args.keep_alive) as colab:
        colab.upload(blend_in, "/content/input_scene.blend")
        driver = f"""
import bpy
scene = bpy.context.scene
scene.render.engine = {json.dumps(args.engine)}
if scene.render.engine == "CYCLES":
    scene.cycles.samples = {int(args.samples)}
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            if any(d.type == dev_type for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                break
        except Exception:
            pass
    scene.cycles.device = "GPU"
else:
    scene.eevee.taa_render_samples = {int(args.samples)}
scene.frame_set({int(args.frame)})
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "/content/rendered_out.png"
bpy.ops.render.render(write_still=True)
print("RENDER_BLEND_OK")
"""
        out = colab.exec_py(
            f"""
import pathlib, subprocess
pathlib.Path("/content/_driver.py").write_text({json.dumps(driver)})
r = subprocess.run(["{REMOTE_BLENDER}", "-b", "/content/input_scene.blend", "--python", "/content/_driver.py"], capture_output=True, text=True)
print(r.stdout[-1500:])
if r.returncode != 0 or "RENDER_BLEND_OK" not in r.stdout:
    raise RuntimeError(r.stderr[-1500:])
"""
        )
        log(out.strip().splitlines()[-1] if out.strip() else "Rendered")
        colab.download("/content/rendered_out.png", out_png)
    log(f"Saved GPU render -> {out_png}")


def cmd_render_script(args: argparse.Namespace) -> None:
    script_in = Path(args.script_file).resolve()
    out_png = Path(args.out).resolve()
    if not script_in.exists():
        raise FileNotFoundError(f"Blender script not found: {script_in}")

    with ColabBlenderSession(session=args.session, keep_alive=args.keep_alive) as colab:
        colab.upload(script_in, "/content/user_scene.py")
        wrapper = f"""
import os, runpy, bpy
os.environ["COLAB_OUT_PATH"] = "/content/rendered_script_out.png"
runpy.run_path("/content/user_scene.py", run_name="__main__")
if not os.path.exists("/content/rendered_script_out.png"):
    scene = bpy.context.scene
    if {json.dumps(bool(args.engine))}:
        scene.render.engine = {json.dumps(args.engine or "BLENDER_EEVEE")}
    if {int(args.samples or 0)} > 0:
        if scene.render.engine == "CYCLES":
            scene.cycles.samples = {int(args.samples or 64)}
        else:
            scene.eevee.taa_render_samples = {int(args.samples or 16)}
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "/content/rendered_script_out.png"
    bpy.ops.render.render(write_still=True)
print("RENDER_SCRIPT_OK")
"""
        colab.exec_py(
            f"""
import pathlib, subprocess
pathlib.Path("/content/_wrap.py").write_text({json.dumps(wrapper)})
r = subprocess.run(["{REMOTE_BLENDER}", "-b", "--factory-startup", "--python", "/content/_wrap.py"], capture_output=True, text=True)
if r.returncode != 0 or "RENDER_SCRIPT_OK" not in r.stdout:
    raise RuntimeError(r.stdout[-1500:] + "\\n" + r.stderr[-1500:])
print("COLAB_SCRIPT_DONE")
"""
        )
        colab.download("/content/rendered_script_out.png", out_png)
    log(f"Saved GPU script render -> {out_png}")


def cmd_render_roblox_ep1(args: argparse.Namespace) -> None:
    rbx_root = STUDIO_ROOT / "in-this-world-roblox-anime"
    sys.path.insert(0, str(rbx_root / "src" / "blender_mcp"))
    sys.path.insert(0, str(rbx_root / "src" / "physics_rapier"))
    from build_r6_avatars import BLENDER_AVATAR_LIB, generate_all_decals  # type: ignore
    from build_town_scenes import BLENDER_SCENE_LIB  # type: ignore
    from bake_rapier_trajectories import bake_all as bake_rapier_all  # type: ignore

    local_decals = generate_all_decals()
    rapier_data = bake_rapier_all()
    ep_manifest = json.loads((rbx_root / "src" / "episodes" / "ep01_embarrassment_power.json").read_text())

    remote_decals = {k: f"/content/rbx_ep1/decals/{Path(v).name}" for k, v in local_decals.items()}
    chars = ["eli", "grandma", "kevin", "shadow_ninja"]
    shots = [(int(s["shotNumber"]), s["scene"], s["id"]) for s in ep_manifest["shots"]]

    driver_py = f"""
import os, time, bpy
os.makedirs("/content/rbx_out/chars", exist_ok=True)
os.makedirs("/content/rbx_out/shots", exist_ok=True)
{BLENDER_AVATAR_LIB}
{BLENDER_SCENE_LIB}
decals = {repr(remote_decals)}
rapier_data = {repr(rapier_data)}

for c in {repr(chars)}:
    t0 = time.time()
    build_turnaround_scene(c, decals)
    bpy.context.scene.render.filepath = f"/content/rbx_out/chars/{{c}}_turnaround_ref.png"
    bpy.ops.render.render(write_still=True)
    print(f"[T4] Turnaround {{c}} -> {{time.time()-t0:.2f}}s", flush=True)

for snum, sc, sid in {repr(shots)}:
    t0 = time.time()
    build_shot_scene(snum, sc, decals, rapier_data)
    bpy.context.scene.render.filepath = f"/content/rbx_out/shots/{{sid}}.png"
    bpy.ops.render.render(write_still=True)
    print(f"[T4] Shot {{snum:02d}}/46 ({{sc}}) -> {{time.time()-t0:.2f}}s", flush=True)
print("RBX_EP1_ALL_50_DONE")
"""

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        bundle = td_path / "rbx_ep1_bundle.tar.gz"
        with tarfile.open(bundle, "w:gz") as tf:
            for p in local_decals.values():
                tf.add(p, arcname=f"decals/{Path(p).name}")
            drv_file = td_path / "driver.py"
            drv_file.write_text(driver_py, encoding="utf-8")
            tf.add(drv_file, arcname="driver.py")

        with ColabBlenderSession(session=args.session, keep_alive=args.keep_alive) as colab:
            colab.upload(bundle, "/content/rbx_ep1_bundle.tar.gz")
            out = colab.exec_py(
                f"""
import subprocess
subprocess.run(["bash", "-c", "rm -rf /content/rbx_ep1 /content/rbx_out && mkdir -p /content/rbx_ep1 && tar -xzf /content/rbx_ep1_bundle.tar.gz -C /content/rbx_ep1"], check=True)
r = subprocess.run(["{REMOTE_BLENDER}", "-b", "--factory-startup", "--python", "/content/rbx_ep1/driver.py"], capture_output=True, text=True)
print(r.stdout[-3000:])
if r.returncode != 0 or "RBX_EP1_ALL_50_DONE" not in r.stdout:
    raise RuntimeError(r.stderr[-2000:])
subprocess.run(["tar", "-czf", "/content/rbx_ep1_out.tar.gz", "-C", "/content/rbx_out", "."], check=True)
"""
            )
            log(out[-1200:])
            out_tar = td_path / "rbx_ep1_out.tar.gz"
            colab.download("/content/rbx_ep1_out.tar.gz", out_tar)
            extract_dir = td_path / "extracted"
            extract_dir.mkdir()
            with tarfile.open(out_tar, "r:gz") as tf:
                tf.extractall(extract_dir)
            for c in chars:
                dst = rbx_root / "assets" / "characters" / c / "turnaround_ref.png"
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(extract_dir / "chars" / f"{c}_turnaround_ref.png", dst)
            shots_dir = rbx_root / "assets" / "shots" / "ep01"
            shots_dir.mkdir(parents=True, exist_ok=True)
            for _snum, _sc, sid in shots:
                shutil.copy2(extract_dir / "shots" / f"{sid}.png", shots_dir / f"{sid}.png")
    log("All 50 Roblox R6 Anime Ep 1 frames rendered on Colab T4 GPU!")


def cmd_render_townvid(args: argparse.Namespace) -> None:
    ensure_colab_auth()
    import importlib
    import re as _re
    engine = STUDIO_ROOT / "town-story-engine"
    for sub in ("core", "moves", "camera", "tools"):
        p = str(engine / "bounce" / sub)
        if p not in sys.path:
            sys.path.insert(0, p)

    jobs_manifest: list[dict] = []
    any_wide = False
    for ep in args.eps:
        ep_dir = STUDIO_ROOT / "townvid" / "episodes" / ep
        cs = importlib.util.spec_from_file_location(f"ep_cfg_{ep}", str(ep_dir / "ep_config.py"))
        cfg = importlib.util.module_from_spec(cs)
        cs.loader.exec_module(cfg)
        ep_fps = int(getattr(cfg, "RENDER_FPS", 10))
        os.environ["BOUNCE_FPS"] = str(ep_fps)
        is_wide = getattr(cfg, "ASPECT", "9:16") == "16:9"
        if is_wide:
            any_wide = True
            os.environ["TSE_ASPECT"] = "16:9"
        else:
            os.environ.pop("TSE_ASPECT", None)
        import anim  # type: ignore
        import shots as _shots_mod  # type: ignore
        import shot_check as _shot_check_mod  # type: ignore
        import plan_story as _ps_mod  # type: ignore
        importlib.reload(_shots_mod)
        importlib.reload(_shot_check_mod)
        importlib.reload(anim)
        importlib.reload(_ps_mod)

        clip_name = cfg.CLIP
        clip_dir = engine / "bounce" / "clips" / clip_name
        src_mtime = max(
            p.stat().st_mtime
            for p in (clip_dir / "plan.json", clip_dir / "timings.json", clip_dir / "audio" / "timings.json", clip_dir / "audio" / "vo.wav")
            if p.exists()
        )

        ss = importlib.util.spec_from_file_location(f"story_{clip_name}", str(clip_dir / "story.py"))
        story = importlib.util.module_from_spec(ss)
        ss.loader.exec_module(story)

        want_pre: set[int] | None = None
        if args.seg_range:
            want_pre = set()
            for part_rng in args.seg_range.split(","):
                part_rng = part_rng.strip()
                if not part_rng:
                    continue
                if "-" in part_rng:
                    sa, sb = [int(x) for x in part_rng.split("-", 1)]
                    want_pre.update(range(sa, sb + 1))
                else:
                    want_pre.add(int(part_rng))

        for idx, (seg_name, s0, s1, _set_name, _fn) in enumerate(story.SEGMENTS):
            if want_pre is not None and idx not in want_pre:
                continue
            f0, f1 = story.frames_of(s0, s1)
            expected = max(1, f1 - f0)
            seg_dir = clip_dir / "segs_cpu" / str(idx)
            fdir = seg_dir / "frames"
            seg_dir.mkdir(parents=True, exist_ok=True)
            fdir.mkdir(parents=True, exist_ok=True)
            bake_path = seg_dir / "bake.json"

            if not (bake_path.exists() and bake_path.stat().st_size > 256 and bake_path.stat().st_mtime >= src_mtime):
                sc = story.build(idx)
                anim.save(sc.bake(ep_fps), str(bake_path))

            for p in glob.glob(str(fdir / "*.png")):
                if os.path.getsize(p) < 1024:
                    os.remove(p)
            start_fr = 1
            while start_fr <= expected and (fdir / f"{start_fr:04d}.png").exists():
                start_fr += 1
            if start_fr <= expected:
                jobs_manifest.append({
                    "ep": ep,
                    "clip": clip_name,
                    "idx": idx,
                    "name": seg_name,
                    "fps": ep_fps,
                    "wide": is_wide,
                    "cinema_hq": bool(getattr(cfg, "CINEMA_HQ", False)),
                    "cinema_res": getattr(cfg, "RENDER_RES", "1280x720" if is_wide else "720x1280"),
                    "cinema_samples": int(getattr(cfg, "RENDER_SAMPLES", 3)),
                    "start_fr": start_fr,
                    "expected": expected,
                    "bake_rel": f"bounce/clips/{clip_name}/segs_cpu/{idx}/bake.json",
                    "frames_rel": f"bounce/clips/{clip_name}/segs_cpu/{idx}/frames",
                })

    if not jobs_manifest:
        log("All requested townvid segments already have complete frames locally!")
        return

    any_cinema_hq = any(j.get("cinema_hq") for j in jobs_manifest)
    render_res = args.res
    if render_res == "auto":
        if any_cinema_hq:
            render_res = next(j["cinema_res"] for j in jobs_manifest if j.get("cinema_hq"))
        else:
            render_res = "1280x720" if any_wide else "720x1280"

    total_frames = sum(j["expected"] - j["start_fr"] + 1 for j in jobs_manifest)
    log(f"Prepared {len(jobs_manifest)} segments ({total_frames} frames @ {render_res}) across episodes {args.eps} for Colab T4 GPU")

    # Collect curated fantasy_cc0 GLBs/glTFs (+ companion .bin & .png textures) referenced by setlib/*.py & world_vista.py
    used_fcc0: set[str] = set()
    scan_py = list(glob.glob(str(engine / "bounce" / "render" / "setlib" / "*.py"))) + [
        str(engine / "bounce" / "render" / "world_vista.py"),
    ]
    for sp in scan_py:
        if not os.path.exists(sp):
            continue
        txt = Path(sp).read_text(encoding="utf-8")
        for m in _re.findall(r'"((?:castle_kit|kaykit_dungeon|kaykit_medieval|crystals|kaykit_halloween|kaykit_adventurers|kaykit_skeletons)/[^"]+)"', txt):
            used_fcc0.add(m)
            fp_full = engine / "assets" / "fantasy_cc0" / m
            if fp_full.suffix.lower() == ".gltf" and fp_full.parent.exists():
                bin_cand = fp_full.with_suffix(".bin")
                if bin_cand.exists():
                    used_fcc0.add(str(bin_cand.relative_to(engine / "assets" / "fantasy_cc0")))
                for tex_p in fp_full.parent.glob("*.png"):
                    used_fcc0.add(str(tex_p.relative_to(engine / "assets" / "fantasy_cc0")))

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        with ColabBlenderSession(
            session=args.session,
            keep_alive=args.keep_alive,
            require_gpu=getattr(args, "require_gpu", False),
        ) as colab:
            probe = colab.exec_py(
                'import os; print("TSE_CACHED_KR_NOVEL_V4" if os.path.exists("/content/tse/assets/forma/sovereign_hwandudaedo.glb") '
                'and os.path.exists("/content/tse/assets/avatars_classic/seo_jin/avatar.json") '
                'and os.path.exists("/content/tse/assets/fonts/Montserrat-900.ttf") else "TSE_COLD")',
                timeout=35,
            )
            is_cached = "TSE_CACHED_KR_NOVEL_V4" in probe
            bundle_tar = td_path / ("townvid_bakes.tar.gz" if is_cached else "townvid_colab_bundle.tar.gz")
            always_tex_dirs = [
                "bounce/core",
                "bounce/moves",
                "bounce/camera",
                "bounce/render",
                "assets/fonts",
                "assets/generated/faces",
                "assets/avatars_classic",
                "assets/fantasy_cc0/castle_kit/Models/GLB format/Textures",
                "assets/fantasy_cc0/castle_kit/Models/Textures",
                "assets/fantasy_cc0/crystals/Textures",
                "assets/kenney_holiday/Models/GLB format/Textures",
            ]
            include_dirs = (
                always_tex_dirs
                if is_cached
                else always_tex_dirs + [
                    "blender",
                    "assets/cache",
                    "assets/forma",
                    "assets/generated",
                    "assets/kenney_holiday/Models/GLB format",
                    "assets/models",
                    "assets/textures",
                ]
            )
            with tarfile.open(bundle_tar, "w:gz") as tf:
                for rel in include_dirs:
                    p = engine / rel
                    if p.exists():
                        tf.add(p, arcname=rel)
                if not is_cached:
                    for frel in sorted(used_fcc0):
                        fp = engine / "assets" / "fantasy_cc0" / frel
                        if fp.exists():
                            tf.add(fp, arcname=f"assets/fantasy_cc0/{frel}")
                for j in jobs_manifest:
                    tf.add(engine / j["bake_rel"], arcname=j["bake_rel"])
                manifest_file = td_path / "jobs.json"
                manifest_file.write_text(json.dumps(jobs_manifest, indent=2), encoding="utf-8")
                tf.add(manifest_file, arcname="jobs.json")

            colab.upload(bundle_tar, "/content/townvid_upload.tar.gz")
            active_clips = sorted(set(j["clip"] for j in jobs_manifest))
            needed_rels = sorted(set(f"/content/tse/bounce/clips/{j['clip']}/segs_cpu/{j['idx']}" for j in jobs_manifest))
            colab.exec_py(
                f'import glob, os, shutil, subprocess; '
                f'[shutil.rmtree(p, ignore_errors=True) for p in glob.glob("/content/tse/bounce/clips/*/segs_cpu") if os.path.basename(os.path.dirname(p)) not in {repr(active_clips)}]; '
                f'[shutil.rmtree(p, ignore_errors=True) for p in glob.glob("/content/tse/bounce/clips/*/segs_cpu/*") if {repr(not bool(args.seg_range))} and p not in set({repr(needed_rels)})]; '
                f'[os.remove(p) for p in glob.glob("/content/tv_part_*")]; '
                f'subprocess.run(["bash", "-c", "mkdir -p /content/tse && tar -xzf /content/townvid_upload.tar.gz -C /content/tse"], check=True); print("UNPACK_OK")',
                timeout=60,
            )

            if args.seg_range:
                want_idx: set[int] = set()
                for part_rng in args.seg_range.split(","):
                    part_rng = part_rng.strip()
                    if not part_rng:
                        continue
                    if "-" in part_rng:
                        sa, sb = [int(x) for x in part_rng.split("-", 1)]
                        want_idx.update(range(sa, sb + 1))
                    else:
                        want_idx.add(int(part_rng))
                run_jobs = [j for j in jobs_manifest if j["idx"] in want_idx]
            elif args.part == 1:
                run_jobs = [j for j in jobs_manifest if j["idx"] < 14]
            elif args.part == 2:
                run_jobs = [j for j in jobs_manifest if j["idx"] >= 14]
            else:
                run_jobs = jobs_manifest

            if getattr(args, "force", False) and run_jobs:
                wipe_rels = [j["frames_rel"] for j in run_jobs]
                colab.exec_py(
                    f'import glob, os, shutil; '
                    f'[shutil.rmtree(os.path.join("/content/tse", r), ignore_errors=True) for r in {repr(wipe_rels)}]; '
                    f'[os.remove(p) for p in glob.glob("/content/tv_part_*")]; '
                    f'print("FORCE_WIPED", {len(wipe_rels)})',
                    timeout=35,
                )

            if colab.has_gpu:
                eff_res = render_res
                max_cfg_smp = max(int(j.get("cinema_samples", 1)) for j in run_jobs) if run_jobs else 1
                eff_samples = str(max(int(args.samples), max_cfg_smp))
                eff_dof = "0"
            elif any_cinema_hq:
                c_job = next(j for j in jobs_manifest if j.get("cinema_hq"))
                eff_res = c_job.get("cinema_res", render_res)
                c_smp = int(c_job.get("cinema_samples", 1))
                eff_samples = str(c_smp)
                eff_dof = "0" if c_smp > 1 else "-1"
            else:
                eff_res = "960x540" if any_wide else "540x960"
                eff_samples = "1"
                eff_dof = "-1"
            chunk_size = 8 if colab.has_gpu else (1 if any_cinema_hq else 2)
            n_workers = min(4, max(1, int(args.workers))) if colab.has_gpu else 1
            hw_tag = "GPU" if colab.has_gpu else ("COLAB-CINEMA-HQ" if any_cinema_hq else "COLAB-CPU")
            for c_start in range(0, len(run_jobs), chunk_size):
                c_end = min(len(run_jobs), c_start + chunk_size)
                sub_pairs = [(j["ep"], j["idx"]) for j in run_jobs[c_start:c_end]]
                log(f"Colab {hw_tag} rendering {len(sub_pairs)} segs {[p[1] for p in sub_pairs]} (workers={n_workers}, res={eff_res}, samples={eff_samples})...")
                chunk_runner = f"""
import concurrent.futures, json, os, subprocess, time

t0 = time.time()
all_jobs = json.loads(open("/content/tse/jobs.json").read())
want = set(tuple(x) for x in {repr(sub_pairs)})
jobs = [j for j in all_jobs if (j["ep"], j["idx"]) in want]
has_gpu = {repr(bool(colab.has_gpu))}

def run_one(j):
    ts = time.time()
    bpath = os.path.join("/content/tse", j["bake_rel"])
    fdir = os.path.join("/content/tse", j["frames_rel"])
    os.makedirs(fdir, exist_ok=True)
    expected = int(j["expected"])
    s_fr = int(j["start_fr"])
    while s_fr <= expected:
        fp = os.path.join(fdir, f"{{s_fr:04d}}.png")
        if os.path.exists(fp) and os.path.getsize(fp) > 1024:
            s_fr += 1
        else:
            break
    if s_fr > expected:
        return j["ep"], j["idx"], 0, 0.0
    env = dict(
        os.environ,
        SEG=str(j["idx"]),
        BOUNCE_FPS=str(j.get("fps", 10)),
        TSE_ASPECT=("16:9" if j.get("wide") else "9:16"),
    )
    if has_gpu:
        env["GPU_HQ"] = "1"
        env["LD_LIBRARY_PATH"] = "/usr/lib64-nvidia:" + os.environ.get("LD_LIBRARY_PATH", "")
        env["__EGL_VENDOR_LIBRARY_FILENAMES"] = "/usr/share/glvnd/egl_vendor.d/10_nvidia.json"
    elif j.get("cinema_hq"):
        env["CINEMA_HQ"] = "1"
        env["LP_NUM_THREADS"] = "2"
        env["OMP_NUM_THREADS"] = "2"
    else:
        env["CPU_FAST"] = "1"
        env["LP_NUM_THREADS"] = "2"
        env["OMP_NUM_THREADS"] = "2"
    cmd = [
        "{REMOTE_BLENDER}", "-b", "--factory-startup", "-noaudio",
        "--python", "/content/tse/bounce/render/blender_render.py",
        "--", bpath, fdir,
        "--res", {json.dumps(eff_res)}, "--samples", {json.dumps(eff_samples)},
        "--frames", f"{{s_fr}}-{{expected}}",
        "--blur", "0.0", "--dof", {json.dumps(eff_dof)}, "--quality", "preview",
    ]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        raise RuntimeError(f"Seg {{j['clip']}}/{{j['idx']}} failed:\\n{{r.stdout[-1200:]}}\\n{{r.stderr[-1200:]}}")
    return j["ep"], j["idx"], expected - s_fr + 1, time.time() - ts

with concurrent.futures.ThreadPoolExecutor(max_workers={n_workers}) as ex:
    for ep, idx, nfr, dt in ex.map(run_one, jobs):
        tag = "cached" if nfr == 0 else f"{{nfr}} fr in {{dt:.1f}}s"
        print(f"[{hw_tag}] ep={{ep}} seg={{idx:02d}} ({{tag}})", flush=True)
print(f"CHUNK_DONE in {{time.time()-t0:.1f}}s", flush=True)
"""
                for attempt in range(3):
                    try:
                        out = colab.exec_py(chunk_runner, timeout=540)
                        for line in out.splitlines()[-16:]:
                            log(line)
                        if "CHUNK_DONE" in out:
                            break
                    except Exception as exc:
                        log(f"Chunk {[p[1] for p in sub_pairs]} connection retry ({attempt + 1}/3): {exc}")
                        if attempt == 2:
                            raise
                        time.sleep(4)

            if args.part == 1 or (args.seg_range and not args.download):
                log(f"Finished remote GPU range ({args.seg_range or 'part 1'}) for episodes {args.eps} (frames cached on Colab VM)!")
                return

            dl_cache = Path(f"/tmp/colab_dl_{'_'.join(args.eps)}")
            dl_cache.mkdir(parents=True, exist_ok=True)
            pack_out = colab.exec_py(
                'import glob, json, os, subprocess; '
                '[os.remove(p) for p in glob.glob("/content/tv_part_*")]; '
                'jobs = json.loads(open("/content/tse/jobs.json").read()); '
                'eps = sorted(set(j["clip"] for j in jobs)); '
                'tar_paths = " ".join(f"bounce/clips/{c}/segs_cpu" for c in eps if os.path.exists(f"/content/tse/bounce/clips/{c}/segs_cpu")); '
                'subprocess.run(["bash", "-c", f"tar -cf - -C /content/tse {tar_paths} | (command -v pigz >/dev/null && pigz -1 -p 2 || gzip -1) | split -a 4 -b 45M -d - /content/tv_part_"], check=True); '
                'parts = sorted(glob.glob("/content/tv_part_*")); '
                'sizes = [os.path.getsize(p) for p in parts]; '
                'print("TOWNVID_PARTS_JSON:" + json.dumps(list(zip(parts, sizes))))',
                timeout=90,
            )
            m_parts = _re.search(r"TOWNVID_PARTS_JSON:(\[.*\])", pack_out)
            if not m_parts:
                raise RuntimeError(f"Packing frames failed:\n{pack_out}")
            remote_parts: list[list] = json.loads(m_parts.group(1))
            log(f"Downloading {len(remote_parts)} gzip-1 archive chunks (<=45 MB each, 2x parallel) from Colab VM...")

            def _fetch_part(item: tuple[int, list]) -> Path:
                idx_p, (rpart, rsize) = item
                p_dst = dl_cache / f"part_{idx_p:04d}"
                if p_dst.exists() and p_dst.stat().st_size == int(rsize):
                    return p_dst
                p_tmp = dl_cache / f"part_{idx_p:04d}.tmp"
                for d_att in range(4):
                    try:
                        colab.download(rpart, p_tmp)
                        if p_tmp.stat().st_size == int(rsize):
                            p_tmp.replace(p_dst)
                            return p_dst
                        raise RuntimeError(f"size mismatch {p_tmp.stat().st_size} != {rsize}")
                    except Exception as exc:
                        if d_att == 3:
                            raise
                        log(f"Retry chunk {rpart} ({d_att + 1}/4): {exc}")
                        time.sleep(2 + d_att)
                return p_dst

            import concurrent.futures as _cf
            with _cf.ThreadPoolExecutor(max_workers=2) as pool:
                part_files = list(pool.map(_fetch_part, enumerate(remote_parts)))

            extract_proc = subprocess.Popen(["tar", "-xzmf", "-", "-C", str(engine)], stdin=subprocess.PIPE)
            assert extract_proc.stdin is not None
            for pf in part_files:
                extract_proc.stdin.write(pf.read_bytes())
                pf.unlink(missing_ok=True)
            extract_proc.stdin.close()
            if extract_proc.wait() != 0:
                raise RuntimeError("tar extraction of downloaded Colab GPU frames failed")
            shutil.rmtree(dl_cache, ignore_errors=True)

            try:
                colab.exec_py(
                    'import glob, json, shutil, os; jobs = json.loads(open("/content/tse/jobs.json").read()); '
                    '[shutil.rmtree(f"/content/tse/bounce/clips/{c}/segs_cpu", ignore_errors=True) for c in set(j["clip"] for j in jobs)]; '
                    '[os.remove(p) for p in glob.glob("/content/tv_part_*")]; '
                    'print("REMOTE_CLEAN_OK")',
                    timeout=45,
                )
            except Exception as exc:
                log(f"Non-fatal post-download remote cleanup skipped: {exc}")

    log(f"Extracted all Colab GPU rendered frames for episodes {args.eps} into {engine}/bounce/clips/*/segs_cpu/")


def main() -> None:
    ap = argparse.ArgumentParser(description="Google Colab T4 GPU Blender Render Bridge")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for p in (
        (p_blend := sub.add_parser("render-blend", help="Render a .blend file on Colab GPU")),
        (p_scr := sub.add_parser("render-script", help="Render a custom Blender .py script on Colab GPU")),
        (p_rbx := sub.add_parser("render-roblox-ep1", help="Render all 50 Roblox R6 Anime Ep 1 frames on one Colab T4 session")),
        (p_tv := sub.add_parser("render-townvid", help="Render townvid episodes (e.g. 021) on one Colab T4 session")),
    ):
        p.add_argument("--session", default="blender")
        p.add_argument("--keep-alive", dest="keep_alive", action="store_true", default=True, help="Keep warm Colab GPU session open after render (default)")
        p.add_argument("--stop", dest="keep_alive", action="store_false", help="Stop Colab GPU session after render")

    p_blend.add_argument("blend_file")
    p_blend.add_argument("--out", required=True)
    p_blend.add_argument("--engine", default="CYCLES", choices=["CYCLES", "BLENDER_EEVEE"])
    p_blend.add_argument("--samples", type=int, default=64)
    p_blend.add_argument("--frame", type=int, default=1)
    p_blend.set_defaults(func=cmd_render_blend)

    p_scr.add_argument("script_file")
    p_scr.add_argument("--out", required=True)
    p_scr.add_argument("--engine", default="")
    p_scr.add_argument("--samples", type=int, default=0)
    p_scr.set_defaults(func=cmd_render_script)

    p_rbx.set_defaults(func=cmd_render_roblox_ep1)

    p_tv.add_argument("--eps", nargs="+", required=True)
    p_tv.add_argument("--workers", type=int, default=3)
    p_tv.add_argument("--res", default="auto", help="'auto' = 1280x720 for 16:9 or 720x1280 for 9:16")
    p_tv.add_argument("--samples", type=int, default=6)
    p_tv.add_argument("--part", type=int, default=0, choices=[0, 1, 2], help="Legacy 2-part split")
    p_tv.add_argument("--seg-range", default="", help="Inclusive segment range(s) A-B,C-D (e.g. 0-15,58-64)")
    p_tv.add_argument("--force", action="store_true", help="Force re-render of selected segments on Colab VM")
    p_tv.add_argument("--download", action="store_true", help="Pack & download all rendered segments for the episode after this range")
    p_tv.add_argument("--require-gpu", action="store_true", help="Fail instead of falling back to slow CPU if GPU quota is unavailable")
    p_tv.set_defaults(func=cmd_render_townvid)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

