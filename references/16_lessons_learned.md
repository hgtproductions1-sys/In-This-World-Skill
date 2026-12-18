# 16 — Lessons Learned: v1 → v5 Evolution & Troubleshooting Reference

Every automated check and rule in this skill exists because skipping it caused a visible defect in an earlier Ep26 iteration.

---

## 1. Quality Evolution (User Feedback Iterations: v1 → v5)

| Version | Problem Found | Root Cause | Permanent Engineering Fix |
|---|---|---|---|
| **v1 → v2** | Characters stood frozen when narration wasn't strictly fighting; poses looked robotic and stuttered | Missing ambient holds; naive sinusoidal loops; flat tiny 1 m sparkles on Myth spells | Built `r6_alive.py` (Potemer `47/71/89`-frame moving holds, pelvis counter-twist preventing scissor legs, weapon guards, clause-locked speaking) + `blender_vfx.py` skill-scaled VFX |
| **v2 → v3** | Mouths didn't match dialogue; angry characters looked worried (`/` `\` inverted brows) | Legacy face decals lacked talking visemes and proper brow slant | Built `build_expressive_faces.py` (`18 emotions × 6 states = 108` 1024×1024 decals) + RMS-gated syllable `lip_sync.py` with natural eye blinks |
| **v3 → v4** | Fight scenes looked confusing: fighters didn't face each other, overlapped/passed through, cameras felt static | Conflicting `root.yaw` keys in slow-mo; un-clamped advance distances; no hitstop; flat camera cuts | Built `sakuga_combat.py` (`_unwrap_yaw`, `_face_xy`, `MIN_COMBAT_STANDOFF=1.56`, 2-fr `nospring` hitstop + damped recoil, Coulomb skids), `_enforce_duel_facing`, duel spectator midpoint orientation, `zoom_inout`, `bullet_cam`, and atomic `transitions.py` |
| **v4 → v5** | Voice occasionally sounded flat/spelled ALL-CAPS words; synthetic huss wasn't authentic enough; `BLOCK 26 / SETBLOCK 10 / CLUTTER 17` framing issues; Crisis/Sanctum beats looked too dark (`luma 20–35`) | Tokenizer spelled ALL-CAPS `[SYSTEM]` text; pre-motion checks missed post-kick positions; EEVEE shadow fill starved in dark crimson/storm looks | Built `colab_viral_voice.py` (Chatterbox 500M + faster-whisper ASR loop + `_decap` fix), Free Sounds Library **CC BY 4.0** `"Huss Huss Huss"` bursts, `export_collide.py` + post-motion `shot_tuner.py` (`0/0/0`), B56 single-shot split, thin aura pillars (`×0.62` rad), and `looks_v5` readability lighting lift (`luma 45–100`) |

---

## 2. Concrete Operational Bugs & Exact Fixes (Lookup Table)

Use this lookup whenever a script errors or produces unexpected output:

| # | Symptom / Failure | Root Cause | Exact Fix |
|---|---|---|---|
| 1 | `spring_at` raises TypeError or behaves unexpectedly | Argument order confusion | Signature is **`a.spring_at(t, joints_list, spec)`** — time first, joints list second (`(0.16, 0.36)` or `"std"`). |
| 2 | Sawtooth head/body snapping inside `0.16×` bullet-time slow-mo | Two actions writing competing `root.yaw` keys in the same time window, or wrapping `±180°` | Enforce **one `root.yaw` writer per time window** and unwrap angles via `_unwrap_yaw(cur, tgt)`. |
| 3 | Combatants miss each other or pass right through torsos | No minimum melee standoff or missing target look-at | Always pair fighters via `exchange_flurry`/`blitz_strike`/`blade_clash` (`MIN_COMBAT_STANDOFF = 1.56` studs, `audit_ep26` enforces `>= 1.25 m`, `dot >= 0.78`). |
| 4 | Spectators stare blankly away from a fight | Placed spectators with raw `yaw = 0.0` | Set spectator `place` yaw using `_face(x, y, duel_mid_x, duel_mid_y)`; verify with `audit_ep26.py` (`mean_dot >= 0.35`). |
| 5 | Lone character shot faces away even though `az` looks right (e.g. Ep26 B31) | Single-subject `one()` interprets `az` relative to actor `yaw`, not world axes | Add **`world_az=True`** whenever passing world-space azimuth to a single-actor shot. |
| 6 | `shot_tuner.py` modifies the wrong shot cut in a beat | Early warning attribution matched any cut in the beat | Attribute warnings by timestamp against cut start times: `own = max([j for j, w in enumerate(wins) if w[0] <= a + 0.08])`. |
| 7 | `shot_tuner.py` prints `no better` on cramped two-shot (e.g. Ep26 B56) | Two characters flanked tightly by narrow set pillars leave no clear two-shot angle | Restage cramped two-shots into **two clean reaction singles** (`one` + `snap_close`) or widen actor spacing. |
| 8 | Hero face unreadable inside glowing aura pillar or barrier dome | Dense glowing cones/domes occlude face decals or catch camera rays | Scale `bvfx_aura_pillar` thin (**×0.62 radius, ×0.80 height**) and keep `use_backface_culling = True` on `bvfx_severance_dome`. |
| 9 | Dark crisis/sanctum beats look muddy even after `grade.py` | EEVEE renders with near-zero pixel values have no signal left to lift in post | Fix in `sets.py` **lighting/looks** (`exposure=0.42`, `ambient >= 1.15`, `sun >= 4.1`, `lift`) so graded mean luma is **`>= ~40 / 255`**, then re-render affected beats (`colab_pass2.py`). |
| 10 | `grade.grade()` produces washed-out white/black image | Passed `uint8 (0..255)` image array | `bounce/tools/grade.py` expects **`float32` RGB normalized `[0.0, 1.0]`**. |
| 11 | Importing `bounce/render/sets.py` outside Blender fails (`No module named 'bpy'`) | `sets.py` imports Blender API at top level | Parse/patch `LOOKS` as text outside Blender or run probes inside headless Blender (`blender -b --python ...`). |
| 12 | `export_collide.py` crashes or leaks objects across sets | Building multiple heavy sets sequentially in one Blender process | Invoke **`export_collide.py` once per set in its own Blender process**. |
| 13 | Chatterbox on Colab fails with `RuntimeError: operator torchvision::nms does not exist` | Colab `torch` / `torchvision` wheel ABI mismatch | Run **`pip uninstall -y torchvision`** in the Colab session before executing `colab_viral_voice.py`. |
| 14 | `faster-whisper` throws PyAV container/demux error on WAV slice | Passing short WAV paths or incompatible file handles | Pass resampled **`float32` 16 kHz numpy arrays** directly to `asr.transcribe(a16, ...)`. |
| 15 | Neural TTS spells out ALL-CAPS words (`"SEVERED"` → `"S-E-V..."`) | English TTS tokenizers treat uppercase words as acronyms | Run token-level **`_decap(tok)`** to title-case `>= 3`-letter uppercase tokens while sparing hyphenated ranks (`SSS-Rank`). |
| 16 | ElevenLabs API rejects auth (`401`) or hits long-form quota wall | Wrong auth header (`Authorization: Bearer` vs `xi-api-key`) and high per-character retry volume | Pass **`xi-api-key: $ELEVENLABS_API_KEY`**; prefer GPU Chatterbox 500M for metered-free long-form multi-retry synthesis. |
| 17 | `audit_ep26.py` fails looking up clip path from shared module | Ambiguous relative import resolution | Load `story.py` directly via `importlib.util.spec_from_file_location` from `CLIP_DIR / "story.py"`. |
| 18 | `cpu_render.py --join-only` exceeds 600 s tool timeout | Grading `11,000+` 720p PNGs sequentially at the very end | Run rolling **`OMP_NUM_THREADS=1 pregrade.py`** inside `loops.sh` while Colab renders; final join drops to **~1.9 min**. |
| 19 | Re-running `--join-only` fails with `FileNotFoundError` on `.tmp.png` | Interrupted atomic write left orphan `*.tmp.png` inside `frames_cpu/` | Run `find .../frames_cpu -name '*.tmp.png' -delete` before retrying `--join-only`. |
| 20 | Long pull/render job silently dies after ~10–25 min | Agent shell or session command timeout cleans up child processes | Launch long workers completely detached: **`setsid nohup <cmd> > log 2>&1 & disown`**. |
| 21 | `pgrep -f ep26_v5_daemon.py` returns true even when daemon is dead | `pgrep -f` matches its own `bash -c "pgrep -f ..."` subshell command line | Always wrap first char in brackets: **`pgrep -f '[e]p26_v5_daemon.py'`**. |
| 22 | Inline `bash` heredoc `cat <<EOF` corrupts Python f-strings, `$vars`, or `\n` | Unquoted heredoc expands shell variables and backslashes | Always single-quote heredoc delimiter: **`cat <<'EOF'`**. |
| 23 | `ModuleNotFoundError: No module named 'soundfile'` / `'cv2'` | Invoked system `python3` instead of studio venv | Always invoke **`"$ITW_STUDIO/.venv/bin/python"`**. |
| 24 | Colab CLI transient `503`, `SSL EOF`, or runtime idle reset | Cloud transport flake or Colab timeout | Wrap `colab` CLI calls in retry with backoff + verify `HAVE_ASSETS` idempotently (`colab_setup_start.py`). Never manually kill an active `blender` session. |
| 25 | `ENOSPC` (No space left on device) during post/mastering | Raw PNG sequences (`segs_cpu/*/frames` + `frames_cpu`) pile up across episodes | Clean raw `segs_cpu/*/frames/*.png` and `/tmp/*.tar*` after `frames_cpu` grading and `final.mp4` QC pass. |
| 26 | Hardlink step raises `SameFileError` / `'same file'` warning | Linking destination path that already resolves to source path | Check `if target != local_path` (handled safely in `upload_folder_episode.py`) or fall back to `shutil.copy2`. |
