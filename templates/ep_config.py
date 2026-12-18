"""Episode NNN Configuration Template (v5 16:9 Standard).

Copy to studio/townvid/episodes/NNN/ep_config.py and customize:
  - CLIP, SLUG, TITLE, THUMB_BADGE, THUMB_TITLE
  - VOICE_ACTS beat ranges (must cover all 0..63 beats cleanly)
  - GOLD_WORDS, GREEN_WORDS, RED_WORDS (all uppercase for ASS caption colorizing)
  - HUD_COUNTERS, EXTRA_SFX, QA, THUMB, MUSIC (9 sections via music_longform)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music_lib import music_longform  # noqa: E402

ASPECT = "16:9"
CINEMA_HQ = True
RENDER_FPS = 24
RENDER_RES = "1280x720"
RENDER_SAMPLES = 4
MIN_DURATION = 330.0

CLIP = "epNNN_my_story"
SLUG = "My_Episode_Title"
TITLE = "My Episode Title"
THUMB_BADGE = "0 POWER -> LEVEL #1,000,000"
THUMB_TITLE = "MY EPISODE TITLE!"
MUSIC_DB = 9.0

VOICE_CREDIT = (
    "Chatterbox 500M (Resemble AI, MIT) zero-shot voice cloning on GPU, every take Whisper-verified, "
    "Edge-neural reference prompts, viral 'In this world' narrator lift (1.04-1.12x): "
    "Protagonist / Narrator (AndrewMultilingual prompt), Ally (AvaMultilingual prompt), "
    "Rival (EricNeural prompt), Mentor (GuyNeural prompt), "
    "Boss (ChristopherNeural prompt), [SYSTEM] Voice (JennyNeural prompt). "
    "'Huss Huss Huss Sound Effect' - Free Sounds Library (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/), CC BY 4.0."
)

# 0-based inclusive beat index ranges per narrative act
VOICE_ACTS = {
    "hook": (0, 3),
    "world": (4, 16),
    "crisis": (17, 30),
    "low": (31, 37),
    "climax": (38, 56),
    "ending": (57, 63),
}

# Uppercase tokens highlighted in lower-third ASS pop-in subtitles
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

# Up to 17 top-safe animated banners triggered by unique lowercase word runs in timings.json
# Format: (phrase_tokens, "UPPERCASE BANNER LABEL", color_key "gold"|"red"|"green"|"cyan", font_size)
HUD_COUNTERS = [
    (["huss", "in", "this", "world"], "WORLD RULE: <VISIBLE RULE>", "gold", 74),
    (["error", "link", "severed"], "CURSE: ALL SPONSOR LINKS SEVERED!", "red", 76),
    (["one", "millionth", "swing"], "MILESTONE: #1,000,000 AWAKENED!", "gold", 78),
]

# Phrase-locked story SFX: (phrase_tokens, sfx_wav_name, gain[, offset_sec])
# Use negative offsets (-1.33s riser, -0.68s heartbeat) right before major silence drops!
EXTRA_SFX = [
    (["in", "this", "world"], "trailer_braaam_hit", 0.96, -0.02),
    (["error", "link", "severed"], "kr_system_error", 0.98),
    (["one", "millionth", "swing"], "tension_riser_cut", 0.90, -1.34),
    (["one", "millionth", "swing"], "heartbeat_double", 0.94, -0.68),
    (["one", "millionth", "swing"], "kr_sovereign_awaken", 0.98),
]

# 6 evenly distributed 1080p stills extracted automatically by master.py
QA = [
    (["in", "this", "world"], 0.30, "hook_premise"),
    (["solar", "judgment"], 0.25, "world_trial"),
    (["error", "link", "severed"], 0.45, "crisis_severance"),
    (["one", "millionth", "swing"], 0.25, "climax_awakening"),
    (["locked", "blades"], 0.30, "climax_duel"),
    (["golden", "sunbeams"], 0.30, "ending_dawn"),
]

# Anchor phrase + offset for clean raw 3D YouTube thumbnail extraction
THUMB = (["one", "millionth", "swing"], 0.50)

# 9-phase CC0 music timeline (track keys defined in studio/townvid/shared/music_lib.py)
MUSIC, MUSIC_CREDITS = music_longform(
    [
        {"role": "phase1_cold_open_rush", "key": "m_the_rush", "at": None, "gain_db": 1.6, "xfade": 0.0},
        {"role": "phase2_assembly", "key": "m_rising_moon", "at": ["in", "this", "world"], "gain_db": 0.8, "xfade": 1.2},
        {"role": "phase3_trial", "key": "m_orch_battle", "at": ["solar", "judgment"], "gain_db": 1.3, "xfade": 0.45},
        {"role": "phase4_ally", "key": "r_first_light", "at": ["courtyard", "emptied"], "gain_db": 0.7, "xfade": 1.5},
        {"role": "phase5_crisis", "key": "m_evil_approach", "at": ["error", "link", "severed"], "gain_db": 1.5, "silence_drop": 0.55},
        {"role": "phase6_low", "key": "r_rain_tears", "at": ["run", "don't", "even"], "gain_db": 0.8, "xfade": 1.3},
        {"role": "phase7_awakening", "key": "m_pursuit", "at": ["one", "millionth", "swing"], "gain_db": 2.3, "silence_drop": 0.70},
        {"role": "phase8_finale", "key": "m_symph_metal", "at": ["sixteen", "orbiting"], "gain_db": 2.5, "silence_drop": 0.60},
        {"role": "phase9_dawn", "key": "r_at_home", "at": ["golden", "sunbeams"], "gain_db": 1.1, "xfade": 1.6},
    ],
    cold_open_drop=["in", "this", "world"],
)
