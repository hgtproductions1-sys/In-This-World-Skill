# Third-Party Notices & Attributions

This repository distributes original studio scripts, beat/camera/VFX overlays, templates, and documentation under the **MIT License** (see `LICENSE`), and builds atop or integrates with the following third-party open-source projects and permissively licensed assets:

---

## 1. Engine & Software Dependencies

- **Town Story Engine** (`github.com/CocajolaOffical/town-story-engine`, pinned commit `709befb`)
  - License: **MIT License**
  - Upstream license text preserved at `studio/engine_overlay/town-story-engine/LICENSE.upstream-MIT`.
- **Chatterbox TTS 500M** (Resemble AI)
  - License: **MIT License**
  - Installed separately at runtime for GPU voice cloning (`colab_viral_voice.py`).
- **Kokoro-82M (`kokoro-onnx`)**
  - License: **Apache License 2.0**
  - Optional local CPU voice engine (`studio/townvid/shared/kokoro_voice.py`).
- **Blender (`4.0.2`)**
  - License: **GNU GPL**
  - External 3D rendering binary downloaded at setup time by `scripts/setup_studio.sh`; not vendored in this repository.
- **Forma / `sculta`** (`github.com/wrong-nebula/forma`)
  - License: **GNU GPL-3.0**
  - Optional external asset generation dependency (**not vendored in this repository**). Used only to export static `.glb` prop meshes into `assets/forma/`, or replaceable with standard Blender `.glb` exports.

---

## 2. Audio & 3D Asset Credits (External Downloads / Credits Required)

- **`"Huss Huss Huss Sound Effect"`** — **Free Sounds Library**
  - URL: https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/
  - License: **Creative Commons Attribution 4.0 International (CC BY 4.0)** (https://creativecommons.org/licenses/by/4.0/)
  - Modifications (`studio/colab/huss_cut.py`): sliced first triple into single bursts (`huss_cc_0..2.wav`), applied 380 Hz high-pass filter and envelope noise gate. Attribution is required in every video description using these files.
- **Kenney 3D & Audio Kits** (`kenney.nl` — Castle Kit, Holiday Kit, Impact Sounds, RPG Audio, Interface Sounds)
  - License: **CC0 1.0 Universal (Public Domain)**
- **KayKit 3D Packs** by Kay Lousberg (`kaylousberg.itch.io` — Dungeon, Medieval Builder, Forest Nature, Halloween, Adventurers, Skeletons)
  - License: **CC0 1.0 Universal (Public Domain)**
- **OpenGameArt CC0 Music Catalogue** (`studio/townvid/shared/music_lib.py`)
  - Authors include `tebruno99`, `kicknbrit`, `looneybits`, `Yoiyami`, `TheBlackSword`, `ShggothSlave`, `Tozan`, `AntumDeluge`, `Wolfgang_`, `cynicmusic`, `joth`, `pauliuw`, `mrpoly`, `omfgdude`, `Juhani Junkala`, `haeldb`, `kistol`, `ceninan`, `bonsaiheldin`, `cleytonkauffman`, `Pro Sensory`, `KiluaBoy`, `Tsorthan Grove`, `hothxcc`, `Bobjt`, and others listed in `music_lib.py` & `studio/townvid/episodes/026/music_credits.md`.
  - License: **CC0 1.0 Universal (Public Domain)**
- **BigSoundBank Foley** (Joseph Sardin, `bigsoundbank.com`)
  - License: **Royalty-Free Commercial Use** (raw samples must not be resold or redistributed standalone).
