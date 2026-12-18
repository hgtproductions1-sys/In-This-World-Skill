# 03. Story Architecture, Visible-Verb Script Writing & `ep_config.py`

> **Purpose:** Complete storytelling blueprint and Python configuration manual for authoring **`64`-beat long-form `"In This World..."` scripts (`script.md` + `script.txt`)** paired with `ep_config.py` (`VOICE_ACTS`, `GOLD/GREEN/RED_WORDS`, `HUD_COUNTERS`, `EXTRA_SFX`, `QA`, `THUMB`, and `9`-phase `MUSIC`).
> **Canonical Sources:** [`SKILL.md`](../SKILL.md), [`templates/ep_config.py`](../templates/ep_config.py), [`script.md`](../studio/townvid/episodes/026/script.md), and [`ep_config.py`](../studio/townvid/episodes/026/ep_config.py).

---

## 1. The Locked Narrative Formula (`10` Beat Story Engine)

Every viral *"In This World..."* action-fantasy script hits **ten exact narrative beats** over **`5.5 – 9.0` minutes** (`MIN_DURATION = 330.0 s`; Ep26 v5 measured **`467.25 s` / `7m 47s`**, **`1,356` words**):

1. **Cold-Open Kinetic Hook (`Beat 0`, `< 1.0 s`):** Launch mid-action with licensed `"Huss! Huss! Huss!"` bursts (`0.07 s / 0.30 s / 0.53 s`) slicing air *before* `"In this world..."` begins at `0.885 s`.
2. **Quantified Unfair World Law (`Beats 1–3`):** One unforgettable visual mechanic floating overhead in 3D (`0 MANA - NO SPONSOR` vs `SSS - SUN APOSTLE`) alongside relentless secret grinding.
3. **Underdog Public Humiliation (`Beats 4–12`):** Rival (`Baek Tae-Min`) unleashes flashy borrowed Constellation magic (`18 m Solar Judgment`) and mocks the hero in front of the guild citadel cast (`16` actors).
4. **Respected Mentor Hint (`Beats 13–16`):** Veteran (`Guildmaster Kang`) or loyal shieldmate (`Seo Yeon`) quietly notes the hero's calloused balance and hidden endurance.
5. **Catastrophe & Borrowed Power Collapse (`Beats 17–24`):** Dimensional Red Gate / Crimson Severance (`28 m` Fresnel dome) severs every Constellation link (`ERROR: ALL SPONSOR LINKS SEVERED!`), panicking SSS elites whose borrowed spears shatter.
6. **Abandonment on the Crimson Bridge (`Beats 25–30`):** Arrogant rival flees across the collapsing span leaving hero and loyal ally isolated facing S-Rank `Abyss Knight Kaelos`.
7. **Darkest Hour & Immunity Reveal (`Beats 31–37`):** Mortal strength built without sponsors stays **100% immune** to the Constellation curse; beat counter ticks relentlessly `999,997 → 999,998 → 999,999`.
8. **Round-Number Milestone Awakening (`Beats 38–44`):** Silence drop (`-1.34 s` `tension_riser_cut`, `-0.68 s` `heartbeat_double`) → **`1,000,000`th swing** transforms chipped steel into the golden `sovereign_hwandudaedo` backed by `16` orbiting golden greatswords!
9. **Two-Phase Sakuga Boss Duel (`Beats 45–56`):** Phase 1 blitz against `Kaelos` (`dread_knight`) → Phase 2 heavy clash vs `Myth-Rank Abyssal Monarch Vaelkor`, ending in a `35 m` `heaven_sever` sky-splitting finisher.
10. **Dawn Resolution & Loop Callback (`Beats 57–63`):** Sunrise restores `kr_hunter_citadel`, heals allies, reverses rank scorn cleanly, and closes on a crisp final kata swing echoing the Beat `0` hook (`"Huss!"`).

---

## 2. Format & Prose Laws (`script.md` → `script.txt`)

### 2.1 File Syntax (`script.md`)

Group `64` beats (`00..63`) under `[set_name]` bracket tags matching [`bounce/render/setlib/`](../studio/engine_overlay/town-story-engine/bounce/render/setlib/):

```markdown
[kr_hunter_citadel]

00: Huss! Huss! Huss! In this world, a glowing Constellation Rank floats in 3D above every hunter's head.
01: While SSS-rank prodigies sparred beneath golden holograms, nineteen-year-old Kang Seo-Jin swung a dull black iron greatsword with ZERO mana.
02: "You think sweat beats a god's blessing?" Baek Tae-Min sneered, summoning a blinding pillar of solar flame across the courtyard.
...
[kr_crimson_gate_bridge]
17: Suddenly the citadel sky tore open, and a scarlet warning screamed across every guild visor—[SYSTEM] ERROR: LINK SEVERED!
...
[kr_monarch_sanctum]
38: Nine hundred ninety-nine thousand, nine hundred ninety-nine swings echoed through the dark hall—and then my millionth mortal blade fell.
```

### 2.2 Non-Negotiable Authoring Rules (`SKILL.md` §3 Step 1)

| Rule | Exact Specification | Why |
|---|---|---|
| **Exact beat count** | **`64` beats** (`00..63`) | Matches `plan.json`, `64`-tile contact sheet, and Colab batching |
| **One sentence per beat** | `15 – 33` words (`mean ≈ 21` words; total **`~1,356` words**) | Keeps camera cuts brisk (`4–8 s`) while hitting `>= 330.0 s` runtime |
| **Visible-verb rule** | **Every sentence must contain a filmable physical action** | Pure internal exposition leaves R6 puppets staring idly! Rewrite *"He felt sad"* → *"He gripped the scarred hilt until his knuckles turned white."* |
| **Double-quoted dialogue** | Wrap spoken lines strictly in `"..."` | Automatically drives speaker turn, `lip_sync.py` 4-viseme mouth animation, and `DIALOGUE_STYLE` TTS lift |
| **TTS-safe pronunciation** | Test `[SYSTEM]`, `3D`, `ALL-CAPS` tokens | Avoid un-styled `ALL-CAPS` (`>3` chars) in spoken voice prompts (causes tokenizer spelling/garbling like `"Akeyved"`); write `three-D`, spell tricky fantasy names phonetically for TTS while locking `script.txt` text |
| **Freeze before voicing** | Zero word edits after VO runs | `write_plan()` aborts if a single token differs between `script.txt` and `plan.json`! |

---

## 3. Complete `ep_config.py` Reference Specification

Copy [`templates/ep_config.py`](../templates/ep_config.py) to `studio/townvid/episodes/NNN/ep_config.py`. Every variable below is read directly by [`cpu_render.py`](../studio/townvid/shared/cpu_render.py), [`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py), [`music_bed.py`](../studio/townvid/shared/music_bed.py), and [`master.py`](../studio/townvid/shared/master.py):

### 3.1 Master Identity, Resolution & Act Boundaries

```python
ASPECT = "16:9"
CINEMA_HQ = True
RENDER_FPS = 24
RENDER_RES = "1280x720"   # GPU plate render res; master.py Lanczos+unsharp upscales to 1920x1080
RENDER_SAMPLES = 4
MIN_DURATION = 330.0      # Hard master.py fail gate if VO falls below 5.5 minutes

CLIP = "ep027_my_story"
SLUG = "My_Episode_Title"
TITLE = "My Episode Title"
THUMB_BADGE = "0 POWER -> LEVEL #1,000,000"
THUMB_TITLE = "MY EPISODE TITLE!"
MUSIC_DB = 9.0            # dB below active voice RMS (louder dramatic presence than 11.5 default)

VOICE_ACTS = {
    "hook": (0, 3),
    "world": (4, 16),
    "crisis": (17, 30),
    "low": (31, 37),
    "climax": (38, 56),
    "ending": (57, 63),
}
```

### 3.2 Lower-Third Keyword Colorizing (`GOLD_WORDS`, `GREEN_WORDS`, `RED_WORDS`)

`master.py` extracts exact word timestamps from `timings.json` (`~550` compact 1–2 word ASS lower-third pop-in chunks, `Montserrat ExtraBold`) and colorizes matching uppercase tokens using BGR ASS color codes:

```python
GOLD_WORDS = {
    "HUSS!", "HUSS!!", "WORLD,", "SYSTEM", "[SYSTEM]", "MILLION", "MILLIONTH",
    "SOVEREIGN", "SOVEREIGN!", "HIDDEN", "PIECE", "DAWN!", "GOLDEN", "CROWN",
}
GREEN_WORDS = {
    "YOURS.", "IMMUNE", "MORTAL", "ALIVE", "RESTORED!", "SAVED!", "TOGETHER", "SUNRISE", "FIRST",
}
RED_WORDS = {
    "WORTHLESS.", "SHATTERED", "ZERO", "MYTH-RANK", "ECLIPSE", "SEVERED!", "ERROR:",
    "ABANDONED", "BETRAYED", "CRACKED", "BLOOD",
}
```

### 3.3 Top-Safe Floating HUD Counters (`HUD_COUNTERS`)

Up to **17 banners** anchored safely in the upper sky/border (`never overlapping R6 faces!`), formatted strictly as 4-tuples `(phrase_tokens, banner_text, color_key, font_size)`:

```python
HUD_COUNTERS = [
    (["huss", "in", "this", "world"], "MORTAL SWINGS: 100,000 / 1,000,000", "gold", 72),
    (["zero", "mana", "greatsword"],  "RANK: [0 MANA • NO SPONSOR]",        "red",  68),
    (["error", "link", "severed"],    "CURSE: ALL SPONSOR LINKS SEVERED!",  "red",  76),
    (["nine", "hundred", "ninety"],   "SWING COUNTER: 999,999 / 1,000,000", "cyan", 74),
    (["one", "millionth", "swing"],   "AWAKENING: #1,000,000 SOVEREIGN!",   "gold", 78),
]
```
*(Allowed `color_key` values: `"gold"`, `"red"`, `"green"`, `"cyan"`, `"white"`.)*

### 3.4 Story-Locked Punctuation SFX (`EXTRA_SFX`), `QA` Stills & `THUMB`

`EXTRA_SFX` triggers `48 kHz` WAV cues cleanly from spoken phrases, supporting optional negative float offsets (`sec`) to place rising anticipation or heartbeats directly inside pre-drop silence gaps:

```python
EXTRA_SFX = [
    (["in", "this", "world"],     "trailer_braaam_hit",  0.96, -0.02),
    (["error", "link", "severed"],"kr_system_error",     0.98),
    (["one", "millionth", "swing"],"tension_riser_cut",  0.90, -1.34),  # builds up into silence drop!
    (["one", "millionth", "swing"],"heartbeat_double",   0.94, -0.68),  # lub-dub inside dead air!
    (["one", "millionth", "swing"],"kr_sovereign_awaken",0.98),         # lands on word "one"!
]

QA = [
    ("01_hook",      ["huss", "world"]),
    ("02_setup",     ["solar", "flame"]),
    ("03_betrayal",  ["error", "severed"]),
    ("04_awakening", ["millionth", "swing"]),
    ("05_climax",    ["monarch", "vaelkor"]),
    ("06_ending",    ["golden", "dawn"]),
]
THUMB = {"phrase": ["millionth", "swing"], "offset": 0.15}
```

---

## 4. Complete Episode 26 Beat-by-Beat Architecture (`00` → `63`)

Use this structural pacing map (`script.md`) when designing any new 64-beat action-fantasy story:

| Beats | Set Tag | Dramatic Function | Key Visual / Audio Beats |
|---|---|---|---|
| `00–03` | `[kr_hunter_citadel]` | **Hook (`hook`)** | `0.07/0.30/0.53 s` `huss_cc_0..2` blade flash, `"In this world"` rule drop + `trailer_braaam_hit` |
| `04–12` | `[kr_hunter_citadel]` | **Humiliation (`world`)** | Tae-Min casts `18 m` Solar Judgment pillar; crowd scoffs at Seo Jin's `[0 MANA]` iron sword |
| `13–16` | `[kr_hunter_citadel]` | **Craft Hint (`world`)** | Guildmaster Kang & Seo-Yeon notice Seo Jin's calloused balance & silent midnight kata |
| `17–24` | `[kr_crimson_gate_bridge]` | **Catastrophe (`crisis`)** | Crimson gate tears open (`28 m` Fresnel dome), `[SYSTEM] ERROR: LINK SEVERED!`, spears flicker dead |
| `25–30` | `[kr_crimson_gate_bridge]` | **Betrayal (`crisis`)** | Tae-Min runs away across span; Seo Jin & Seo-Yeon draw iron & Aegis Shield against Kaelos |
| `31–37` | `[kr_monarch_sanctum]` | **Immunity (`low`)** | Darkness falls; mortal training stays immune; counter climbs loudly `999,997 -> 999,999` |
| `38–44` | `[kr_monarch_sanctum]` | **Awakening (`climax`)** | Silence drop + `heartbeat_double` + **#1,000,000 swing** -> `sovereign_hwandudaedo` & `16` swords |
| `45–56` | `[kr_monarch_sanctum]` | **Monarch Duel (`climax`)** | Blitz vs Kaelos -> Heavy clash vs Vaelkor Monarch -> `35 m Heaven Sever` sky-splitting finisher |
| `57–63` | `[kr_hunter_citadel]` | **Dawn & Loop (`ending`)** | Sunrise fills citadel, allies cheer, ranks flip cleanly, closing kata echoes Beat `0` `"Huss!"` |

---

## 5. Complete `MUSIC` 9-Phase Config Example (`ep_config.py`)

Wire `music_longform()` directly inside `ep_config.py`:

```python
MUSIC, MUSIC_CREDITS = music_longform([
    {"role": "act1_kata",     "key": "m_pursuit",       "at": None,                        "gain_db": 0.0,  "xfade": 0.8},
    {"role": "citadel",       "key": "m_magic_town",    "at": ["silver", "floating"],      "gain_db": -1.5, "xfade": 1.2},
    {"role": "apostle",       "key": "m_ghosts_heroes", "at": ["solar", "flame"],          "gain_db": 0.5,  "xfade": 1.0},
    {"role": "crimson_gate",  "key": "m_evil_approach", "at": ["sky", "tore", "open"],     "gain_db": 0.0,  "xfade": 1.2, "silence_drop": 0.45},
    {"role": "bridge_betray", "key": "m_heavy_dungeon", "at": ["link", "severed"],         "gain_db": 0.5,  "xfade": 0.6},
    {"role": "awakening",     "key": "m_the_rush",      "at": ["millionth", "swing"],      "gain_db": 1.0,  "xfade": 0.4, "silence_drop": 0.65},
    {"role": "sanctum",       "key": "m_orch_battle",   "at": ["abyssal", "monarch"],      "gain_db": 0.5,  "xfade": 1.0},
    {"role": "climax_metal",  "key": "m_symph_metal",   "at": ["heaven", "severing"],      "gain_db": 1.8,  "xfade": 0.4},
    {"role": "dawn_finale",   "key": "m_rising_moon",   "at": ["golden", "dawn"],          "gain_db": -0.5, "xfade": 1.6},
], cold_open_drop=["in", "this", "world"])
```

---

## 6. Pre-Voice Phrase & Tokenizer Verification One-Liner

Before running expensive GPU synthesis in Step 4, test that EVERY phrase anchor defined across `HUD_COUNTERS`, `EXTRA_SFX`, `QA`, `THUMB`, and `MUSIC` exists cleanly inside `script.txt`!

```python
import re, importlib.util
toks = [re.sub(r"[^a-z0-9']+", "", w.lower()) for w in open("script.txt").read().split()]
cfg = importlib.util.spec_from_file_location("cfg", "ep_config.py")
m = importlib.util.module_from_spec(cfg); cfg.loader.exec_module(m)

all_cues = (
    [(p, "HUD") for p, *_ in m.HUD_COUNTERS]
    + [(p, "SFX") for p, *_ in m.EXTRA_SFX]
    + [(p, f"QA:{nm}") for nm, p in m.QA]
    + [(m.THUMB["phrase"], "THUMB")]
    + [(s["at"], f"MUS:{s['role']}") for s in m.MUSIC.get("sections", []) if s.get("at")]
)
for phrase, tag in all_cues:
    want = [re.sub(r"[^a-z0-9']+", "", t.lower()) for t in phrase]
    hit = any(all(want[k] in toks[i + k] for k in range(len(want))) for i in range(len(toks) - len(want) + 1))
    assert hit, f"Missing phrase anchor in script.txt -> {tag}: {phrase}"
print(f"[OK] Verified all {len(all_cues)} phrase triggers exist in script.txt")
```

> **Guarantee:** Passing this assertion **before** calling `colab_viral_voice.py` prevents wasted GPU voice runs caused by simple typos between `script.md` and `ep_config.py`.

→ Next: read [`04_characters_sets_assets.md`](./04_characters_sets_assets.md) to assemble all 16 cast rigs, 108 face decals, Forma weapons, KayKit/Kenney CC0 kits, and collidable 3D sets.
