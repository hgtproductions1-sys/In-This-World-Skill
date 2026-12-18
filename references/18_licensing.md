# 18. Licensing, Copyright Safety & Mandatory Attribution Guide

> **Purpose:** Complete legal and compliance manual separating **open-source Python pipeline code (`MIT`)**, **third-party upstream engines/TTS (`MIT` / `Apache-2.0`)**, **external standalone binaries (`GPL`)**, **public-domain `CC0` 3D kits & music**, **attributed `CC BY 4.0` sound effects (`huss_cc_*`)**, and **Roblox donor asset boundaries**—ensuring every published video clears automated Content ID cleanly.
> **Canonical Sources:** [`LICENSE`](../LICENSE), [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), [`LICENSE.upstream-MIT`](../studio/engine_overlay/town-story-engine/LICENSE.upstream-MIT), [`assets_sfx_LICENSES.md`](../studio/engine_overlay/town-story-engine/assets_sfx_LICENSES.md), and [`music_credits.md`](../studio/townvid/episodes/026/music_credits.md).

---

## 1. Master License & Dependency Boundary Table (`THIRD_PARTY_NOTICES.md`)

| Component / Source | License | Vendored in Repo? | Legal Terms & Practical Rule |
|---|---|---|---|
| **In This World Skill Code & Overlay** (`studio/**`, `scripts/`, `templates/`, `references/`, `SKILL.md`) | **MIT License** | Yes | Free commercial use, fork, and modification (`LICENSE`). Preserve MIT copyright notice |
| **Town Story Engine** (`github.com/CocajolaOffical/town-story-engine`, commit `709befb`) | **MIT License** | Cloned by `setup_studio.sh` | Upstream notice preserved at [`LICENSE.upstream-MIT`](../studio/engine_overlay/town-story-engine/LICENSE.upstream-MIT) |
| **Chatterbox TTS 500M** (Resemble AI) | **MIT License** | Installed at runtime | Commercial AI voice output allowed cleanly without royalty fees |
| **Kokoro-82M (`kokoro-onnx`)** | **Apache License 2.0** | Installed optionally | Permissive open-weights CPU neural TTS |
| **Blender `4.0.2` & FFmpeg / ffprobe** | **GNU GPL / LGPL** | Downloaded by `setup_studio.sh` / `apt` | Standalone CLI subprocesses (`blender -b`, `ffmpeg`). Rendered PNG/MP4 videos carry zero GPL obligations |
| **Forma / `sculta`** (`github.com/wrong-nebula/forma`) | **GNU GPL-3.0** | **NOT vendored** | Strictly optional external `.glb` mesh tool; easily replaceable with pure Blender `.glb` exports |
| **OpenGameArt Music Library** (`music_lib.py` — `50+` tracks) | **CC0 1.0 Universal** | Downloaded at runtime (`~/music_cc0/`) | Public domain; monetizable globally with zero Content ID claims (credited cleanly in `music_credits.md`) |
| **Kenney 3D & Audio Kits** (`kenney.nl` — Castle, Holiday, Impact, RPG, Interface) | **CC0 1.0 Universal** | External download (`fantasy_cc0/`) | Public domain commercial use allowed |
| **KayKit 3D Packs** (`kaylousberg.itch.io` — Dungeon, Medieval, Forest, Halloween, Adventurers, Skeletons) | **CC0 1.0 Universal** | External download (`fantasy_cc0/`) | Public domain commercial use allowed |
| **BigSoundBank Foley** (`bigsoundbank.com`, Joseph Sardin) | **Royalty-Free Commercial** | External download | Monetizable inside rendered mixes. **Never re-host or redistribute raw isolated WAV/MP3 samples** |
| **Free Sounds Library `"Huss Huss Huss Sound Effect"`** (`huss_cc_0..2`, `huss_cc_3x`) | **CC BY 4.0** | External download + sliced via `huss_cut.py` | Commercial use allowed, **MUST credit Free Sounds Library + URL + CC BY 4.0 + note edits in every video description** |
| **Procedural Synth & VFX (`build_kr_sfx.py`, `blender_vfx.py`)** | **MIT / Original** | Yes | 100% procedural Python/DSP (`0` third-party copyrighted samples) |

---

## 2. CRITICAL RULE: The Viral `"Huss!"` Audio Rule (`Rule #8`)

**NEVER scrape or use the creator-owned viral TikTok `"huss"` original audio clip**, which triggers manual copyright strikes!

Always use one of two clean legal options:
1. **Verified CC BY 4.0 Option (`Ep26 Benchmark`):** Download **Free Sounds Library — "Huss Huss Huss Sound Effect"** (`https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/`), slice via [`huss_cut.py`](../studio/colab/huss_cut.py) (`380 Hz` 4th-order HP + envelope noise gate + `[0.42–0.655, 0.665–0.855, 0.85–1.045]` burst cuts), and include the mandatory CC BY 4.0 credit in `music_credits.md`!
2. **100% Zero-Attribution Option (`Pure Procedural`):** Replace `huss_cc_*` cues with procedural Klatt formant boxer-exhale tokens (`huss_strike_0..2.wav`) synthesized directly by [`build_kr_sfx.py`](../studio/townvid/shared/build_kr_sfx.py).

---

## 3. Keeping Forks Lightweight & Legally Compliant (`.gitignore` Rules)

Notice why `In-This-World-Skill` excludes external `.wav`, `.mp3`, `.glb`, `.blend`, and Roblox donor caches from Git:
1. **BigSoundBank Re-Distribution Clause:** BigSoundBank authorizes commercial video mixes freely, *except* redistributing raw standalone sound stems in public repositories (`assets_sfx_LICENSES.md`). Always run `bounce/tools/build_sfx_lib.py <kenney_dir> <bigsoundbank_dir>` locally into `.gitignore`-d folders.
2. **GPL Cleanroom Separation:** Because Forma (`sculta`) is `GPL-3.0` and Blender is `GPL`, keeping both unvendored outside Git preserves clean **MIT** licensing on your entire Python orchestration codebase.
3. **Roblox Donor Accessory Catalog Boundary (`build_kr_avatars.py`):** Avatar meshes generate into `$ITW_STUDIO/town-story-engine/assets/` locally via `build_kr_avatars.py` and recolored `body.png` UVs—never check raw donor textures into Git.

Standard `.gitignore` exclusions recommended for downstream forks:
```gitignore
*.mp4
*.mkv
*.wav
*.mp3
*.ogg
*.flac
*.blend
*.blend1
*.tar
*.tar.gz
*.zip
segs_cpu/
segs_rendered/
assets/avatars*/
assets/fantasy_cc0/
assets/generated/
assets/sfx/
music_cc0/
.venv/
__pycache__/
```

---

## 4. Copy-Paste YouTube Description Attribution Block (`music_credits.md`)

[`zip_episode.py`](../studio/townvid/shared/zip_episode.py) compiles `music_credits.md` automatically from `MUSIC_CREDITS` (`music_lib.music_longform()`) and `VOICE_CREDIT` (`templates/ep_config.py`). Paste the verified Ep26 credit block directly into YouTube's video description:

```markdown
Audio, Music & Voice Credits — One Million Mortal Swings (Ep26 v5)

Voice & Narration:
Chatterbox 500M (Resemble AI, MIT) zero-shot cloning on GPU, every take Whisper-verified,
Edge-neural reference prompts, viral "In this world" narrator lift (1.04-1.12x):
Narrator / Seo-Jin (AndrewMultilingual prompt), Seo-Yeon (AvaMultilingual prompt),
Tae-Min (EricNeural prompt), Guildmaster Kang (GuyNeural prompt),
Monarch Vaelkor (ChristopherNeural prompt), [SYSTEM] (JennyNeural prompt).

Sound Effects:
- "Huss Huss Huss Sound Effect" by Free Sounds Library
  (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/)
  Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
  Changes made: sliced first triple into single bursts (huss_cc_0..2.wav), 380 Hz high-pass filter, envelope noise gate.
- Foley & Ambient: Kenney (https://kenney.nl, CC0 1.0), BigSoundBank (https://bigsoundbank.com, Royalty-Free),
  and procedural 48 kHz synthesis via build_kr_sfx.py.

Background Music (CC0 1.0 Universal Public Domain — OpenGameArt.org):
- "Determined Pursuit" — Tozan (https://opengameart.org/content/determined-pursuit-epic-orchestra-loop)
- "Magic Town" — 53jxrl (https://opengameart.org/content/magic-town)
- "Ghosts & Heroes" — odigoalves (https://opengameart.org/content/ghosts-heroes)
- "Evil Approach" — TheBlackSword (https://opengameart.org/content/evil-approach)
- "Heavy Dungeon" — OpenGameArt CC0 Author (https://opengameart.org/content/heavy-dungeon)
- "The Rush" — tebruno99 (https://opengameart.org/content/the-rush)
- "QaziJamJam" — looneybits (https://opengameart.org/content/qazijamjam-orchestral-battle-theme)
- "Boss Battle #2 [Symphonic Metal]" — AntumDeluge (https://opengameart.org/content/boss-battle-2-symphonic-metal)
- "Fantasy: Rising Moon" — kicknbrit (https://opengameart.org/content/fantasy-rising-moon)
```

---

## 5. Automated Pre-Commit Security & Compliance Scans

Run these checks before every public commit/push:

```bash
# 1. Confirm ZERO hardcoded home/user paths or conversation IDs leaked into docs or scripts:
git grep -n -E '(/home/[a-zA-Z0-9_-]+|C:\\Users\\)' -- '*.py' '*.md' '*.sh' || true

# 2. Confirm ZERO leaked API keys or OAuth client secrets:
git grep -n -E '(AIza|sk-[a-zA-Z0-9]{20}|rp_[a-zA-Z0-9]{16}|GOCSPX-|refresh_token)' -- '*.py' '*.md' '*.json' || true

# 3. Confirm no files > 5 MB slip past .gitignore:
find . -not -path './.git/*' -type f -size +5M
```

---

## 6. Third-Party Redistribution Boundaries & `zip_episode.py` Credit Generator

### 6.1 What Must Stay Out of Public Repositories (`assets_sfx_LICENSES.md` + `THIRD_PARTY_NOTICES.md`)

| Asset Category | Allowed in Rendered `.mp4` / Video Mix | Allowed to Commit Into Public Git Repo? | Why / Upstream License Boundary |
|---|---|---|---|
| **OpenGameArt CC0 Music (`music_cc0/`)** | Yes (monetizable) | Keep external (`~/music_cc0/`) | Avoids 100+ MB Git blobs; `music_credits.md` stores canonical URLs |
| **BigSoundBank Foley (`bigsoundbank.com`)** | Yes (monetizable) | **NO (`FORBIDDEN`)** | License grants commercial video mix rights only, prohibiting standalone stem redistribution (`assets_sfx_LICENSES.md`) |
| **Kenney / KayKit (`CC0`)** | Yes (monetizable) | Keep external (`fantasy_cc0/`) | Downloaded cleanly into `$ITW_STUDIO` during setup |
| **Free Sounds Library `"Huss!"` (`CC BY 4.0`)** | Yes (with mandatory credit) | Keep cut WAVs local (`sfx/`) | **Must credit** `"Huss Huss Huss Sound Effect"` + Free Sounds Library URL + CC BY 4.0 in every YouTube description |
| **Forma / `sculta` (`GPL-3.0`)** | N/A (exports plain `.glb`) | **NO (`unvendored`)** | Keeps your Python pipeline `100% MIT` with zero copyleft contagion |
| **Roblox Catalog Donor Textures** | Yes (avatar UV recolors) | **NO (`.gitignore` `assets/avatars*/`)** | Built reproducibly from donor catalog IDs via `build_kr_avatars.py` on user machine |
| **Chatterbox 500M / Kokoro-82M Weights** | Yes (`MIT` / `Apache-2.0`) | **NO (fetched at runtime)** | Cached in HuggingFace / `~/.cache/kokoro` outside Git |

### 6.2 How `zip_episode.py` Auto-Assembles Legal Credits (`Lines 37–56`)

Every verified release automatically generates `music_credits.md` from `cfg.MUSIC_CREDITS` before zipping:

```python
# Excerpt from studio/townvid/shared/zip_episode.py:
for role, c in cfg.MUSIC_CREDITS.items():
    when = sec.get(role, {})
    span = f" ({when.get('from')}s - {when.get('to')}s)" if when else ""
    lines.append(f"- **{role.upper()}**{span}: \"{c['title']}\" by {c['author']} - {c['url']} - {CC0}")
```

**Important Reminder:** `zip_episode.py` appends generic CC0/procedural lines by default—whenever an episode uses **Free Sounds Library CC BY 4.0 `huss_cc_*`** samples (as Ep26 does), always verify the `CC BY 4.0` attribution lines (Section 4 above) appear inside `music_credits.md` and your final YouTube upload description!

### 6.3 Full Pre-Push Repository Hygiene Script

Run this complete check script before publishing any update to `In-This-World-Skill` or your studio fork:

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "[check] Scanning for leaked home paths or session IDs..."
if git grep -n -E '(/home/[a-zA-Z0-9_-]+|C:\\Users\\)' -- '*.py' '*.md' '*.sh' '*.json'; then
  echo "ERROR: Remove local filesystem paths above!"; exit 1
fi

echo "[check] Scanning for credentials / tokens..."
if git grep -n -E '(AIza|sk-[a-zA-Z0-9]{20}|rp_[a-zA-Z0-9]{16}|GOCSPX-|refresh_token|hf_[a-zA-Z0-9]{20})'; then
  echo "ERROR: Potential credential leak detected!"; exit 1
fi

echo "[check] Checking for oversized binary blobs (> 5 MB)..."
BIG=$(find . -not -path './.git/*' -type f -size +5M)
if [ -n "$BIG" ]; then
  echo "ERROR: Move large binaries outside Git:" && echo "$BIG"; exit 1
fi

echo "[check] All repository licensing & security checks PASSED."
```

---

## 7. Episode 26 Exact 9-Phase CC0 Track Attributions (`music_credits.md`)

For full transparency, the published Episode 26 v5 release (`studio/townvid/episodes/026/music_credits.md`) pairs these exact verified `CC0 1.0 Universal` tracks across its 9 dramatic phases (zero legal attribution required, credited cleanly by habit):

1. **Cold Open:** *The Rush* — `tebruno99` (`https://opengameart.org/content/the-rush`)
2. **Citadel Assembly:** *Fantasy: Rising Moon* — `kicknbrit` (`https://opengameart.org/content/fantasy-rising-moon`)
3. **SSS Solar Trial:** *QaziJamJam* — `looneybits` (`https://opengameart.org/content/qazijamjam-orchestral-battle-theme`)
4. **Bandaged Hands:** *First Light Particles* — `Yoiyami` (`https://opengameart.org/content/first-light-particles-%E2%80%93-cc0-atmospheric-pianoambient-track`)
5. **Crimson Gate:** *Evil Approach* — `TheBlackSword` (`https://opengameart.org/content/evil-approach`)
6. **Shattered Aegis:** *A rain of tears in the soul* — `ShggothSlave` (`https://opengameart.org/content/a-rain-of-tears-in-the-soul`)
7. **Millionth Awakening:** *Determined Pursuit* — `Tozan` (`https://opengameart.org/content/determined-pursuit-epic-orchestra-loop`)
8. **16-Swords Climax:** *Boss Battle #2 [Symphonic Metal]* — `AntumDeluge` (`https://opengameart.org/content/boss-battle-2-symphonic-metal`)
9. **Golden Dawn:** *At Home - Orchestral* — `Wolfgang_` (`https://opengameart.org/content/at-home-orchestral`)

Plus mandatory **upstream license preservation**: keep [`LICENSE`](../LICENSE) (`In This World Skill` MIT), [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), [`LICENSE.upstream-MIT`](../studio/engine_overlay/town-story-engine/LICENSE.upstream-MIT), and [`upstream_changes.diff`](../studio/engine_overlay/upstream_changes.diff) intact in all public forks so attribution to upstream `town-story-engine` (`CocajolaOffical`, commit `709befb`) always remains traceable.

---

## 8. Matching `music_credits.md` Wording to Your Chosen `"Huss!"` Audio Path

Be extra careful when `upload_folder_episode.py` (`write_docs()`, lines `138–149`) or `zip_episode.py` auto-generates `music_credits.md`:
- **If you chose Path B (Pure Procedural Klatt Synth via `build_kr_sfx.py`):** Default `write_docs()` output accurately documents *"Original Studio 286-BPM 'HUSS! HUSS! HUSS!' Combat, Trailer & Weather Foley (`build_kr_sfx.py`)"* — zero third-party sound attribution required!
- **If you chose Path A (Free Sounds Library `huss_cut.py` `CC BY 4.0` — Ep26 v5 Standard):** Always update the SFX section of `music_credits.md` (exactly as shown in [`studio/townvid/episodes/026/music_credits.md`](../studio/townvid/episodes/026/music_credits.md) line 22) to explicitly state:
  ```text
  - "Huss Huss Huss Sound Effect" (Free Sounds Library): https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/
    Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: high-passed & sliced into huss_cc_0..2.wav.
  ```

Mismatching these lines—either claiming CC0 on a CC BY 4.0 cut OR publishing without credit—is the #1 avoidable copyright documentation slip in faceless automation. Always check `music_credits.md` cleanly in Phase 9 before pasting into YouTube!

→ Return to [`SKILL.md`](../SKILL.md) or browse [`20_external_references_repos_and_assets.md`](./20_external_references_repos_and_assets.md).



