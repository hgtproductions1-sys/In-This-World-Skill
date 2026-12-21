# Episode 027 — "Sky-Eagle Town" Audio & Asset Credits

All background music, narration voiceovers, sound effects, and 3D assets used in Episode 027 (*Sky-Eagle Town*, `1080x1920 @ 30.00 fps`) are cleared for public posting on YouTube Shorts, Instagram Reels, and TikTok with the attributions listed below.

## Background Music (100% CC0 1.0 Universal — OpenGameArt.org)

| Story Phase | Title | Author | License | Source URL |
| :--- | :--- | :--- | :--- | :--- |
| `stake_cruise` (B00–B07) & `sunrise_reprise` (B35) | **JRPG Pack 1 Exploration - Grasslands** (`s_grass`) | Juhani Junkala (subspaceaudio) | CC0 1.0 Universal | https://opengameart.org/content/jrpg-pack-1-exploration |
| `mystery_sneak` (B08–B23) | **Breves dies hominis** (`d_breves`) | ceninan | CC0 1.0 Universal | https://opengameart.org/content/breves-dies-hominis |
| `rehook_dive_climax` (B24–B34, preceded by `0.75s` silence drop) | **Fast fight / battle music** (`c_fight`) | bonsaiheldin | CC0 1.0 Universal | https://opengameart.org/content/fast-fight-battle-music |

- Cold-open mute (`cold_open_drop=["in", "this", "world"]`) silences music under the opening `"Huss! Huss! Huss!"` vocal signature.
- Pre-twist silence drop (`silence_drop=0.75s`) silences music right before Beat 24 (`"Wait. Nothing calmed down..."`).

## Signature Cold-Open & Loop Callback SFX (CC BY 4.0 Attribution Required)

- **"Huss! Huss! Huss!" Martial Vocal Bursts (`huss_cc_0.wav`, `huss_cc_1.wav`, `huss_cc_2.wav`)**:
  - **Credit**: Free Sounds Library — Martial Arts "Huss" Vocal Exertion
  - **License**: Creative Commons Attribution 4.0 International (**CC BY 4.0**)
  - **Note**: Used in place of copyrighted viral TikTok audio; properly credited per CC BY 4.0 terms.

## Custom Synthesized Eagle & Sky Sound Effects (Original / Royalty-Free)

Procedurally synthesized in-studio (`townvid/shared/build_eagle_sfx.py`, 24 kHz mono PCM_16):
- `eagle_cry.wav`
- `sky_wind_gust.wav`
- `chain_snap_clang.wav`
- `harness_bell_toll.wav`
- `winch_ratchet.wav`
- `supersonic_dive_whoosh.wav`

## Narration & Character Voices

- Fast energetic creator narration (`201.5 WPM`, `129.14s`, `433` words) plus character dialogue voices (`jax`, `lily`, `grandma`) generated via **ElevenLabs** API (cached in `townvid/episodes/027/voice_cache/`).
