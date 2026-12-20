"""Episode 028 (Flagship 16:9 ~7-Min JJK Anime Roblox + Cinetic Cinematography): The Zero-Energy Vessel."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music_lib import music_longform  # noqa: E402

EP_NUM = 28
ARCHETYPE = "kr_longform_sakuga"
ASPECT = "16:9"
CINEMA_HQ = True
GRADE_PRESET = "vivid"
CAPTION_STYLE = "classic"
RENDER_FPS = 24
RENDER_RES = "1280x720"
RENDER_SAMPLES = 4
MIN_DURATION = 395.0
CLIP = "ep28_cursed_vessel"
SLUG = "The_Zero_Energy_Vessel"
TITLE = "The Zero-Energy Vessel"
THUMB_BADGE = "0.0 CURSED ENERGY -> KING'S VESSEL"
THUMB_TITLE = "BLACK FLASH SHATTERS DOMAIN!"
MUSIC_DB = 9.0
VOICE_CREDIT = (
    "Qwen/Qwen3-TTS-12Hz-1.7B-Base (1.7B params, Apache-2.0) zero-shot multi-character voice cloning "
    "on Colab T4 GPU (float16, sdpa), every span faster-whisper ASR-verified, natural 'In this world' "
    "narrator timbre + distinct cloned voices (Ren, Satoru, Ryomen, Kaito, Sora, Vance, Wasuke, Malakor). "
    "'Huss Huss Huss Sound Effect' - Free Sounds Library (freesoundslibrary.com), CC BY 4.0. "
    "Khronos Lantern.glb - CC0-1.0 Universal."
)

VOICE_ACTS = {
    "stake": (0, 13),
    "big_question": (14, 27),
    "fakeout": (28, 43),
    "rehook_domain": (44, 59),
    "cliffhanger_loop": (60, 60),
}

GOLD_WORDS = {
    "HUSS!", "HUSS!!", "WORLD,", "CURSED", "RESONANCE", "INFINITY.", "SATORU",
    "SIX-EYES", "RELIC", "RELICS", "CRIMSON", "DAWN", "EIGHTEEN", "VOW,", "JADE",
}
GREEN_WORDS = {
    "SAFE.", "SEALED.", "ALIVE", "SAVE", "PROMISE", "UNTOUCHED,", "MIRACLE",
}
RED_WORDS = {
    "ZERO", "NULL", "VESSEL.", "COFFIN", "ASH.", "RYOMEN", "BLACK-FLASH", "DOMAIN",
    "EXPANSION", "PURGATORY!", "MALAKOR", "VANCE", "SHATTERED", "POISON", "BLOOD", "DEATH",
}

HUD_COUNTERS = [
    (["every", "child", "inside", "kyoto's"], "WORLD RULE: CURSED RESONANCE OR COFFIN ASH", "gold", 74),
    (["null", "vessel", "zero", "point"], "REN ITADORI: 0.0 CURSED ENERGY [NULL VESSEL]", "red", 76),
    (["talisman", "seal", "vault", "exploded"], "BREACH: SEAL VAULT OPENED FROM INSIDE!", "red", 76),
    (["hollow", "shrine", "curse"], "SPECIAL-GRADE: HOLLOW SHRINE CURSE", "red", 76),
    (["swallowed", "the", "lethal", "poison"], "RELIC CONSUMED: 1 / 20 CRIMSON FINGERS", "red", 78),
    (["black-flash", "fist", "straight"], "BLACK FLASH // SPATIAL DISTORTION x2.5", "red", 78),
    (["king", "of", "curses"], "VESSEL BOUND: RYOMEN KUROGANE", "gold", 76),
    (["against", "infinity"], "SPECIAL-GRADE MENTOR: MASTER SATORU", "cyan", 76),
    (["weeping", "torii", "cursed", "womb"], "MISSION: WEEPING TORII CURSED WOMB", "cyan", 74),
    (["mask", "bearer", "curse"], "SPECIAL-GRADE: MASK BEARER CURSE", "red", 76),
    (["resonance", "nail", "straight"], "3-WAY COMBO: WOLF + RESONANCE + FLASH", "cyan", 76),
    (["two", "out", "of", "twenty"], "RELICS SEALED: 2 / 20 [THREAT CONTAINED?]", "green", 76),
    (["blood-binding", "crest"], "BETRAYAL: VANCE'S BLOOD-BINDING SIGIL", "red", 78),
    (["domain", "expansion", "iron", "coffin"], "DOMAIN EXPANSION: IRON COFFIN PURGATORY", "red", 78),
    (["inanimate", "stone"], "NULL VESSEL IMMUNITY: INVISIBLE TO DOMAIN", "gold", 78),
    (["four-hit", "divergent", "black-flash"], "ULTIMATE: 4-HIT DIVERGENT BLACK-FLASH!", "red", 78),
    (["eighteen", "red", "beacons"], "CLIFFHANGER: 18 RELICS AWAKENED WORLDWIDE", "gold", 78),
]

EXTRA_SFX = [
    (["in", "this", "world"], "trailer_braaam_hit", 0.96, -0.02),
    (["kyoto's", "crimson", "barrier"], "storm_thunder_crack", 0.82),
    (["jade", "shadow", "wolf"], "shadow_wolf_howl", 0.90),
    (["resonance", "nails", "through"], "resonance_nail_crack", 0.88),
    (["null", "vessel"], "kr_system_error", 0.92),
    (["ripped", "ren's", "cadet", "crest"], "talisman_seal_rip", 0.86),
    (["seal", "vault", "exploded"], "tension_riser_cut", 0.88, -1.25),
    (["seal", "vault", "exploded"], "earth_crater_slam", 0.96),
    (["crimson", "ofuda", "ripped"], "talisman_seal_rip", 0.94),
    (["iron", "chains", "lock"], "heavy_iron_clash", 0.92),
    (["swallowed", "the", "lethal"], "heartbeat_double", 0.94),
    (["black-flash", "fist", "straight"], "black_flash_thunder", 0.99),
    (["black-flash", "fist", "straight"], "trailer_braaam_hit", 0.94),
    (["king", "of", "curses", "began"], "cursed_energy_surge", 0.90),
    (["twelve", "execution", "spears"], "heavy_iron_clash", 0.90),
    (["against", "infinity"], "cursed_energy_surge", 0.92),
    (["sparring", "test"], "shrine_cleave_slash", 0.88),
    (["mask", "bearer", "curse"], "domain_expansion_bell", 0.86),
    (["supersonic", "shrine", "cleave"], "shrine_cleave_slash", 0.96),
    (["jade", "shadow", "wolf", "surged"], "shadow_wolf_howl", 0.95),
    (["cyan", "resonance", "nail"], "resonance_nail_crack", 0.97),
    (["twin", "black-flash", "uppercuts"], "black_flash_thunder", 0.99),
    (["two", "out", "of", "twenty"], "rune_chime", 0.88),
    (["blood-binding", "crest"], "heartbeat_double", 0.96, -0.35),
    (["blood-binding", "crest"], "kr_system_error", 0.95),
    (["stitched", "patchwork"], "tension_riser_cut", 0.88, -1.10),
    (["bronze", "temple", "bell"], "domain_expansion_bell", 0.99),
    (["iron", "coffin", "purgatory"], "black_flash_thunder", 0.97),
    (["iron", "coffin", "purgatory"], "trailer_braaam_hit", 0.96),
    (["slashes", "rained", "down"], "shrine_cleave_slash", 0.95),
    (["slaughter", "cursed", "dagger"], "heavy_iron_clash", 0.94),
    (["inanimate", "stone"], "cursed_energy_surge", 0.94),
    (["four-hit", "divergent", "black-flash"], "black_flash_thunder", 0.99),
    (["four-hit", "divergent", "black-flash"], "earth_crater_slam", 0.96),
    (["entire", "domain", "shattered"], "barrier_shatter", 0.99),
    (["entire", "domain", "shattered"], "heaven_sever_cleave", 0.98),
    (["tearing", "rift"], "talisman_seal_rip", 0.94),
    (["eighteen", "red", "beacons"], "kr_sovereign_awaken", 0.96),
    (["midnight", "storm", "stance"], "black_flash_thunder", 0.95),
]

QA = [
    (["every", "child", "inside", "kyoto's"], 0.25, "hook_huss_kyoto_storm"),
    (["black-flash", "fist", "straight"], 0.30, "vault_first_black_flash"),
    (["against", "infinity"], 0.30, "satoru_infinity_standoff"),
    (["cyan", "resonance", "nail"], 0.30, "torii_wolf_resonance_combo"),
    (["entire", "domain", "shattered"], 0.30, "domain_expansion_shatter"),
    (["eighteen", "red", "beacons"], 0.35, "crimson_dawn_18_relics_loop"),
]

THUMB = (["black-flash", "fist", "straight"], 0.22)

MUSIC, MUSIC_CREDITS = music_longform(
    [
        {"role": "phase1_cold_open_kyoto", "key": "m_the_rush", "at": None, "gain_db": 1.6, "xfade": 0.0},
        {"role": "phase2_academy_stake", "key": "m_rising_moon", "at": ["inside", "crimson", "exorcist"], "gain_db": 0.8, "xfade": 1.2},
        {"role": "phase3_seal_vault_breach", "key": "m_evil_approach", "at": ["seal", "vault", "exploded"], "gain_db": 1.5, "xfade": 0.45},
        {"role": "phase4_first_black_flash", "key": "m_orch_battle", "at": ["black-flash", "fist", "straight"], "gain_db": 1.7, "xfade": 0.35},
        {"role": "phase5_satoru_infinity", "key": "r_first_light", "at": ["master", "satoru", "tapped"], "gain_db": 0.9, "xfade": 1.1},
        {"role": "phase6_torii_womb_raid", "key": "m_orch_battle", "at": ["weeping", "torii", "cursed"], "gain_db": 1.5, "xfade": 0.55},
        {"role": "phase7_rehook_betrayal", "key": "m_evil_approach", "at": ["blood-binding", "crest"], "gain_db": 1.6, "silence_drop": 0.85},
        {"role": "phase8_domain_climax", "key": "m_the_rush", "at": ["iron", "coffin", "purgatory"], "gain_db": 1.9, "silence_drop": 0.75},
        {"role": "phase9_crimson_dawn_loop", "key": "r_first_light", "at": ["crimson", "dawn", "over"], "gain_db": 1.1, "xfade": 1.4},
    ],
    cold_open_drop=["in", "this", "world"],
)
