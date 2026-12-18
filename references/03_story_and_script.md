# 03 — Story Formula & 64-Beat Script Writing

Every "In This World" episode balances fast TikTok/Shorts hook pacing in the first 3 seconds with Korean action-fantasy escalation across a 6–9 minute runtime. Script quality determines animation quality: a purely expository line leaves characters with nothing visible to do.

---

## 1. Quantitative Script Targets (Locked Ep26 Benchmark)

| Metric | Target | Ep26 Measured |
|---|---|---|
| Beat count | **64** numbered beats (`0..63`) | 64 |
| Sentences per beat | **1** clean sentence per beat | 64 beats / 64 lines |
| Words per beat | **15–33** words (mean `~20–22`) | 15–33, mean `21.2` |
| Total word count | **1,250–1,450** words | 1,356 words |
| Final audio runtime | **330–540 s** (`MIN_DURATION = 330.0`) | `467.25 s` (7m 47s) |
| Sets per episode | **2–3** distinct sets, tagged `[set_name]` in `script.md` | 3 (`kr_hunter_citadel`, `kr_crimson_gate_bridge`, `kr_monarch_sanctum`) |
| Quoted dialogue beats | ~25–32 beats with `"..."` spoken lines | 29 lip-sync dialogue beats |

---

## 2. The 6-Act Structure (`VOICE_ACTS`)

In `ep_config.py`, `VOICE_ACTS` maps beat index ranges `(start, end)` inclusive to emotional TTS prosody (`ACT_STYLE` in `colab_viral_voice.py`):

| Act Key | Ep26 Beats | Story Job | Camera / Audio Mood |
|---|---|---|---|
| `hook` | `0–3` | Cold open (`Huss! Huss! Huss!` `< 1 s`) + `"In this world, <3D visible rule>..."` + protagonist's `0`-stat brand + gritty daily obsession | Fast rush track (`m_the_rush`), `cold_open_drop` braaam right on `"in this world"`, storm rain |
| `world` | `4–16` | Citadel/academy assembly, mentor warning, S-Rank peers show holographic `[SYSTEM]` powers, SSS-Rank rival shows off massive skill (`18 m`), public humiliation/parry (`w` = smirk), rival walks off, loyal ally tends protagonist's wounded hands | World intro (`m_rising_moon`) -> SSS battle sting (`m_orch_battle`) -> quiet atmospheric piano (`r_first_light`) |
| `crisis` | `17–30` | Sudden crimson lightning + war horns, transition to Set 2, Myth-Rank Gate Break (`28 m` dome), Monarch/Boss entrance, **Authority Severance** locking everyone's borrowed skills (`[SYSTEM] ERROR: LINK SEVERED!`), S-ranks knocked back, rival flees in panic, heroine defends fallen cadets alone | Silence drop -> dark dread (`m_evil_approach`), `tension_riser_cut` + `kr_system_error` + `heartbeat_double` |
| `low` | `31–37` | Lieutenant shatters heroine's barrier, heroine pleads with hero to run, hero steps in with `0` borrowed power and catches the execution blade, villain shocked at immunity, first counter-swings climbing to `999,998` and `999,999` | Tragic resolve (`r_rain_tears`) turning gritty on the catch (`heavy_iron_clash`) |
| `climax` | `38–56` | **Milestone `#1,000,000` awakening** (`[SYSTEM] HIDDEN PIECE ACHIEVED`), transition to Set 3 (Boss Sanctum), Phase 1 blitz against lieutenant, Phase 2 blade-locked Monarch clash, boss mega beam (`24 m`), ally cheers from doorway, **Ultimate 16-sword halo formation**, named **Sky-Splitting Finisher** (`35 m`), Monarch turns to ash & links restore | Silence drop + heartbeat + riser -> epic pursuit (`m_pursuit`) -> silence drop into symphonic metal (`m_symph_metal`) |
| `ending` | `57–63` | Return to golden dawn Set 1, mentor & cheering crowd honor self-forged power, humiliated rival bows head and reports to rookie post, warm heroine banter, hero smiles into the sunrise and launches **Swing #1,000,001** ending with `Huss! Huss! Huss!` (clean YouTube loop back to Beat 0) | Warm orchestral sunrise (`r_at_home`) |

---

## 3. Seven Non-Negotiable Script Rules

### Rule 1 — Cold Open `< 1.0 s` Hook + `"In this world..."`
Beat `0` MUST follow this opening pattern:
```text
Huss! Huss! Huss! In this world, a glowing Constellation Rank floats in 3D above every hunter's head.
```
- The `"Huss!"` tokens are replaced by the CC BY 4.0 Free Sounds Library audio bursts (`0.07s / 0.30s / 0.53s`), landing **before** `"In"` (~`0.88s`), where `trailer_braaam_hit` and `cold_open_drop` slam in.
- The world rule MUST describe a **3D visual object** floating in the scene (`Constellation Rank`, `Power Number`, `Timer`, `Price Tag`, `Mana Core`) so the viewer immediately sees the premise in Frame 1.

### Rule 2 — One Visible Verb Per Sentence (No Pure Exposition)
Every beat sentence must describe an observable physical action, facial change, weapon strike, or object interaction on camera.
- **Bad (exposition)**: `"Because my family lost our guild license years ago, people looked down on me."` (Nobody moves; `r6_alive` can only fake idle fidgets.)
- **Good (visible action)**: `"Three years ago my mana core shattered saving a cadet, branding cold steel letters above my head: Zero Mana, No Sponsor."` (Actor staggers/grips chest, 3D grey overhead rank tag + spark/aura flash visibly triggers.)

### Rule 3 — Quoted Dialogue Attributable to an On-Screen Speaker
- Wrap spoken character lines in standard double quotes `"..."` and set `speaker=` + `dialogue_actor=` on `beat()`.
- **System announcements**: Tag `[SYSTEM]` lines clearly (`"[SYSTEM] ERROR: LINK SEVERED!"`) and omit human `dialogue_actor` so `lip_sync.py` never moves a human actor's mouth for a hologram voice!
- Remember `colab_viral_voice.py`'s `_decap` rule: ALL-CAPS phrases in dialogue or System lines will be spoken smoothly (not spelled out) while hyphenated rank labels like `SSS-Rank` stay preserved.

### Rule 4 — Round-Number Milestone & Power Proof
Give the protagonist an earned, countable metric (`999,990` → `999,997` → `999,998` → `999,999` → **`1,000,000`** → **`1,000,001`**) that climbs cleanly across beats and triggers `HUD_COUNTERS` updates.

### Rule 5 — Phrase-Anchor Everything (`ep_config.py`)
Write `ep_config.py` alongside `script.md` so every key narrative moment has clean, unique 3–4 word lowercase search tokens:
- `GOLD_WORDS`, `GREEN_WORDS`, `RED_WORDS` (uppercase tokens highlighted in lower-third ASS captions).
- `HUD_COUNTERS`: 15–18 uppercase banners (`(["one", "millionth", "mortal", "swing"], "SWING #1,000,000 — IRON SHELL SHATTERED!", "gold", 78)`).
- `EXTRA_SFX`: `18–26` precision trailer/System/impact SFX triggers (including negative-offset tension risers `-1.33s` before big drops).
- `QA` (`6` evenly distributed Act stills) and `THUMB` (`1` hero climax anchor with clean framing).
- `MUSIC` (`music_longform`): 9 sections keyed to exact spoken phrases so tracks crossfade or silence-drop precisely on story turns.

### Rule 6 — Loop Callback at Beat 63
End Beat `63` with an energetic forward strike + `"Huss! Huss! Huss!"` callback (`"...for swing one million and one: Huss! Huss! Huss!"`) so short/long viewers experience a seamless loop into Beat `0`.

### Rule 7 — Freeze Text Before Voicing
`script.txt`, TTS audio, `timings.json`, and `plan.json` are locked token-for-token. `planlib.write_plan()` aborts on a single-word mismatch (`script/plan mismatch at word N`). Never edit Beat text after running `colab_viral_voice.py` unless you re-run voice generation.

---

## 4. Reference Example (Ep26 `script.md`)

See the full 64-beat script in `studio/townvid/episodes/026/script.md` and `templates/script_template.md` when drafting your next episode. Notice how every beat has:
- Clear location tag (`[kr_hunter_citadel]`, `[kr_crimson_gate_bridge]`, `[kr_monarch_sanctum]`)
- Concrete physical verbs (`planted`, `raised`, `smirked`, `strolled`, `flicked`, `parried`, `skidded`, `shoved`, `fractured`, `caught`, `shattered`, `locked blades`, `drove blade`)
- Timed escalation that shifts sets between Act 2 (`B17`), Act 5 (`B41`), and Act 6 (`B57`).
