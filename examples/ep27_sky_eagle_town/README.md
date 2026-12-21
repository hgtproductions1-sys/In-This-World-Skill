# Episode 027 — *Sky-Eagle Town* (`9:16` Classic Roblox *In This World*)

Reference production episode for the **9:16 vertical portrait**, **2-minute (`129.133s`)**, `bright_blox_simulator` archetype. Passed all **12 automated QA gates (`PASS=12 WARN=0 FAIL=0`)**.

## Spec Summary

| Field | Value |
|---|---|
| Format | `1080x1920` (`9:16` Portrait) @ `30/1 fps`, H.264 / AAC |
| Runtime | `129.133s` (`2.15 min`, 36 segments, `239.28 MB` final master) |
| Audio Master | `-14.0 LUFS` / True Peak `-1.6 dBFS` (`0` black frames) |
| Narration | `433` words (`201.5 WPM`), CC BY 4.0 `huss_cc_0..2.wav` cold open & loop callback, `0.75s` pre-twist silence drop at Beat 24 |
| Camera / FX | `111` cuts (`51.6/min`), `18` upper-sky HUD counters, `187` SFX cues (`33` story-locked extra cues) |
| Luma Floor | `min=88.9`, `median=142.6` (floor `75.0`), `0` true black / crushed frames |
| Caption Style | `goopie_pop` (`MarginV=620` portrait safe zone) |
| Sets Used | `sky_eagle_town`, `sky_eagle_wingtip` (under `studio/engine_overlay/town-story-engine/bounce/render/setlib/`) |

## 4-Pillar Script Structure

1. **Pillar 1 — The Stake (B00–B06):** Cold-open `Huss! Huss! Huss!` on a two-mile Golden Eagle at 30,000 ft; Feather Weight hierarchy; broke Milo on Feather Nine with Grandma's rusted brass sky-winch.
2. **Pillar 2 — The Big Question (B07–B14):** Left wing drops 500 ft; Mayor Sterling locks the Crown Gate and doubles taxes; Captain Jax demands 50 gold coins by sunset.
3. **Pillar 3 — The Fakeout (B15–B23):** Milo and Lily discover Sterling's private golden blimp and a ten-ton iron shackle; Milo smashes it and the town cheers as altitude jumps +2,000 ft.
4. **Pillar 4 — The Re-Hook & Climax (B24–B35):** `0.75s` silence drop before *"Wait. Nothing calmed down."* — the chain was a **brake**. Iron Poacher Airship holds a crying Baby Eaglet; Mother Eagle launches a 300 mph dive; Milo locks golden wind-shields across Feather Nine; sunrise reprise at 40,000 ft with loop callback `Huss! Huss! Huss!`.

## Included Files (Lightweight Only)

- `ep_config.py` — aspect, FPS, captions, HUD counters, `EXTRA_SFX`, 4-phase CC0 music bed, QA keyframes
- `script.txt`, `script.md` — full narration and beat-by-beat set/look breakdown
- `build_voice_ep27.py` — ElevenLabs + `edge-tts` fallback narration builder with `huss_cc_0..2.wav` splicing and `0.75s` Beat 24 drop
- `build_ep27.py` — 36-segment scene builder (`sky_eagle_town` / `sky_eagle_wingtip` + custom sky-eagle assets)
- `bake_and_check_ep27.py` — bake + geometry/camera check pass
- `apply_transitions_ep27.py` — post-render transition pass
- `music_credits.md`, `music_sections.json` — CC0 OpenGameArt music attribution & phase markers
- `polish_report.json`, `qc_report.json` — 12-gate audit and broadcast master QC results
- `contact_sheet.jpg` — episode visual contact sheet

*(Large media binaries such as `final.mp4`, `audio_master.wav`, and `voice_cache/` are intentionally excluded from this skill repository.)*

## Custom Assets

Sky-eagle Forma GLBs (`baby_golden_eaglet.glb`, `wing_shackle_chain.glb`, `brass_wrench.glb`, `brass_compass.glb`, etc.) are built by `studio/townvid/shared/build_forma_eagle.py` and mirrored in `assets/models_3d/forma/`. Custom eagle SFX are built by `studio/townvid/shared/build_eagle_sfx.py`.

## Reproduction Commands (Local GPU or Colab)

```bash
# 1. Setup studio + bootstrap GLB vault (set ITW_STUDIO first if custom)
bash scripts/setup_studio.sh --bootstrap-assets

# 2. Build voice (ElevenLabs/edge fallback or local GPU runner)
python3 "$ITW_STUDIO/townvid/episodes/027/build_voice_ep27.py"
# OR local GPU voice runner:
python3 "$ITW_STUDIO/townvid/shared/local_gpu_voice.py" --ep 027 --script "$ITW_STUDIO/townvid/episodes/027/script.txt" --engine qwen3 --archetype bright_blox_simulator

# 3. Bake & check all 36 segments
python3 "$ITW_STUDIO/townvid/episodes/027/bake_and_check_ep27.py"

# 4. Render 9:16 portrait frames on local GPU (auto-resumes per frame)
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" --ep 027 --res 1080x1920 --workers 3 --samples 4 --dof 0 --proof-grid --join
# Smoke check a few segments first:
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" --ep 027 --res 720x1280 --smoke --segs 0,14,21,24,34

# 5. Apply transitions, master audio/captions, and audit
python3 "$ITW_STUDIO/townvid/episodes/027/apply_transitions_ep27.py"
python3 "$ITW_STUDIO/townvid/shared/master.py" --ep 027
python3 "$ITW_STUDIO/townvid/shared/polish_and_audit.py" --ep 027
```
