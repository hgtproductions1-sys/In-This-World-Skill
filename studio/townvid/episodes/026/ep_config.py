"""Episode 026 v2 (Viral Flagship 16:9 Korean Light Novel Fantasy Action Benchmark): One Million Mortal Swings."""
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
CLIP = "ep26_mortal_sovereign"
SLUG = "One_Million_Mortal_Swings"
TITLE = "One Million Mortal Swings"
THUMB_BADGE = "0 MANA -> SWING #1,000,000"
THUMB_TITLE = "MORTAL SWORD SOVEREIGN!"
MUSIC_DB = 9.0
VOICE_CREDIT = (
    "Chatterbox 500M (Resemble AI, MIT) zero-shot voice cloning on Colab T4 GPU, every take Whisper-verified, "
    "Edge-neural reference prompts, viral 'In this world' narrator lift (1.04-1.12x): "
    "Han Seo-Jin / Narrator (AndrewMultilingual prompt), Saintess Yoo Seo-Yeon (AvaMultilingual prompt), "
    "SSS-Apostle Baek Tae-Min (EricNeural prompt), Guildmaster Kang (GuyNeural prompt), "
    "Abyssal Monarch Vaelkor (ChristopherNeural prompt), [SYSTEM] Voice (JennyNeural prompt). "
    "'Huss Huss Huss Sound Effect' - Free Sounds Library (freesoundslibrary.com), CC BY 4.0."
)

VOICE_ACTS = {
    "hook": (0, 3),
    "world": (4, 16),
    "crisis": (17, 30),
    "low": (31, 37),
    "climax": (38, 56),
    "ending": (57, 63),
}

GOLD_WORDS = {
    "HUSS!", "HUSS!!", "WORLD,", "CONSTELLATION", "RANK", "3D", "MILLION", "MILLIONTH",
    "SOVEREIGN", "SOVEREIGN!", "SYSTEM", "[SYSTEM]", "HIDDEN", "PIECE", "HWANDUDAEDO",
    "HEAVEN-SEVERING", "DAWN!", "GOLDEN", "CROWN",
}
GREEN_WORDS = {
    "YOURS.", "IMMUNE", "MORTAL", "ALIVE", "RESTORED!", "SAVED!", "TOGETHER", "SUNRISE", "FIRST",
}
RED_WORDS = {
    "WORTHLESS.", "SHATTERED", "ZERO", "CRIPPLED", "MYTH-RANK", "ECLIPSE", "VAELKOR",
    "SEVERANCE!", "SEVERED!", "ERROR:", "ABANDONED", "BETRAYED", "CRACKED", "BLOOD",
}

HUD_COUNTERS = [
    (["glowing", "constellation", "rank", "floats"], "WORLD RULE: 3D CONSTELLATION RANK OVERHEAD", "gold", 74),
    (["zero", "mana", "no", "sponsor"], "HAN SEO-JIN: 0 MANA | NO SPONSOR", "red", 74),
    (["toward", "my", "one", "millionth"], "DAILY IRON SWINGS: 999,990 / 1,000,000", "cyan", 74),
    (["solar", "judgment", "without", "moving"], "BAEK TAE-MIN: SSS-RANK SUN APOSTLE", "gold", 74),
    (["nine", "hundred", "ninety-seven"], "BANDAGED HANDS: 999,997 / 1,000,000", "cyan", 74),
    (["myth-rank", "crimson", "gate"], "EMERGENCY: MYTH-RANK GATE BREAK!", "red", 76),
    (["abyssal", "monarch", "vaelkor"], "BOSS: ABYSSAL MONARCH VAELKOR (MYTH)", "red", 76),
    (["constellation", "severance", "ripped"], "CURSE: ALL CONSTELLATION LINKS SEVERED!", "red", 76),
    (["abandoned", "the", "vanguard"], "SSS APOSTLE TAE-MIN FLEES IN PANIC!", "red", 74),
    (["caught", "the", "execution", "blade"], "PURE MORTAL MUSCLE: IMMUNE TO SEVERANCE!", "green", 74),
    (["one", "millionth", "mortal", "swing"], "SWING #1,000,000 — IRON SHELL SHATTERED!", "gold", 78),
    (["mortal", "sword", "sovereign"], "[SYSTEM] AWAKENED: MORTAL SWORD SOVEREIGN!", "gold", 78),
    (["shattered", "kaelos", "across"], "PHASE 1: ONE-FLASH MORTAL BLITZ!", "cyan", 74),
    (["locked", "blades", "dead", "center"], "PHASE 2: SOVEREIGN VS ABYSS MONARCH!", "gold", 76),
    (["sixteen", "orbiting", "blades"], "ULTIMATE FORMATION: 16 MORTAL SWORDS!", "gold", 76),
    (["heaven-severing", "dawn", "split"], "FINISHER: HEAVEN-SEVERING DAWN!", "gold", 78),
    (["golden", "sunbeams", "poured"], "CITADEL SAVED — SWING #1,000,001!", "green", 76),
]

EXTRA_SFX = [
    # Cold-Open Drop right after 286-BPM "HUSS! HUSS! HUSS!" slams into "In this world..."
    (["in", "this", "world"], "trailer_braaam_hit", 0.96, -0.02),
    (["glowing", "constellation", "rank"], "storm_thunder_crack", 0.84),
    (["blue", "system", "window", "flashed"], "kr_system_open", 0.88),
    (["activated", "solar", "judgment"], "solar_pillar_blast", 0.94),
    # Pre-drop tension riser -> Crimson Lightning & Myth-Rank Gate Break!
    (["crimson", "lightning", "split"], "tension_riser_cut", 0.88, -1.32),
    (["crimson", "lightning", "split"], "storm_thunder_crack", 0.96),
    (["myth-rank", "crimson", "gate"], "trailer_braaam_hit", 0.92),
    (["abyssal", "monarch", "vaelkor"], "trailer_braaam_hit", 0.94),
    (["constellation", "severance", "ripped"], "tension_riser_cut", 0.85, -1.32),
    (["constellation", "severance", "ripped"], "kr_system_error", 0.98),
    (["error", "link", "severed"], "heartbeat_double", 0.92),
    (["fractured", "her", "crystal", "aegis"], "barrier_shatter", 0.94),
    (["caught", "the", "execution", "blade"], "heavy_iron_clash", 0.96),
    # Pre-drop heartbeat + riser into silence -> Swing #1,000,000 Sovereign Awakening!
    (["one", "millionth", "mortal", "swing"], "tension_riser_cut", 0.90, -1.34),
    (["one", "millionth", "mortal", "swing"], "heartbeat_double", 0.94, -0.68),
    (["one", "millionth", "mortal", "swing"], "kr_sovereign_awaken", 0.98),
    (["one", "millionth", "mortal", "swing"], "trailer_braaam_hit", 0.95),
    (["mortal", "sword", "sovereign"], "kr_system_open", 0.92),
    (["shattered", "kaelos", "across"], "earth_crater_slam", 0.93),
    (["locked", "blades", "dead", "center"], "heavy_iron_clash", 0.97),
    (["crimson", "calamity", "beam"], "calamity_beam_roar", 0.96),
    # Pre-drop riser into silence -> 16-Sword Symphonic Metal Finale & Heaven-Severing Dawn!
    (["sixteen", "orbiting", "blades"], "tension_riser_cut", 0.90, -1.33),
    (["sixteen", "orbiting", "blades"], "kr_sovereign_awaken", 0.95),
    (["heaven-severing", "dawn", "split"], "heaven_sever_cleave", 0.99),
    (["golden", "sunbeams", "poured"], "rune_chime", 0.86),
]

QA = [
    (["glowing", "constellation", "rank", "floats"], 0.15, "hook_storm_huss_kata"),
    (["solar", "judgment", "without", "moving"], 0.25, "citadel_18cast_trial"),
    (["constellation", "severance", "ripped"], 0.45, "bridge_crimson_severance"),
    (["mortal", "sword", "sovereign"], 0.25, "millionth_swing_gold_awaken"),
    (["locked", "blades", "dead", "center"], 0.30, "sakuga_monarch_blade_clash"),
    (["golden", "sunbeams", "poured"], 0.30, "ending_golden_dawn_citadel"),
]

THUMB = (["sixteen", "orbiting", "blades"], 2.45)

MUSIC, MUSIC_CREDITS = music_longform(
    [
        {"role": "phase1_cold_open_rush", "key": "m_the_rush", "at": None, "gain_db": 1.6, "xfade": 0.0},
        {"role": "phase2_citadel_assembly", "key": "m_rising_moon", "at": ["inside", "the", "imperial", "hunter"], "gain_db": 0.8, "xfade": 1.2},
        {"role": "phase3_sss_solar_trial", "key": "m_orch_battle", "at": ["activated", "solar", "judgment"], "gain_db": 1.3, "xfade": 0.45},
        {"role": "phase4_seoyeon_bandaged_hands", "key": "r_first_light", "at": ["after", "the", "courtyard", "emptied"], "gain_db": 0.7, "xfade": 1.5},
        {"role": "phase5_crimson_gate_severance", "key": "m_evil_approach", "at": ["crimson", "lightning", "split"], "gain_db": 1.5, "silence_drop": 0.55},
        {"role": "phase6_shattered_aegis_resolve", "key": "r_rain_tears", "at": ["fractured", "her", "crystal", "aegis"], "gain_db": 0.8, "xfade": 1.3},
        {"role": "phase7_millionth_swing_sovereign", "key": "m_pursuit", "at": ["one", "millionth", "mortal", "swing"], "gain_db": 2.3, "silence_drop": 0.70},
        {"role": "phase8_16_swords_symphonic_metal", "key": "m_symph_metal", "at": ["sixteen", "orbiting", "blades"], "gain_db": 2.5, "silence_drop": 0.60},
        {"role": "phase9_golden_dawn_sunrise", "key": "r_at_home", "at": ["golden", "sunbeams", "poured"], "gain_db": 1.1, "xfade": 1.6},
    ],
    cold_open_drop=["in", "this", "world"],
)
