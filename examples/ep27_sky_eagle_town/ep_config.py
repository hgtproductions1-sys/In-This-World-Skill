"""Episode 027 config for shared/master.py, music_bed.py, polish_and_audit.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music_lib import music_longform  # noqa: E402

CLIP = "ep27_sky_eagle"
SLUG = "Sky_Eagle_Town"
TITLE = "Sky-Eagle Town"
ASPECT = "9:16"
RENDER_FPS = 30
CAPTION_STYLE = "goopie_pop"
MUSIC_DB = 18

PROPER_NOUNS = {
    "Milo", "Lily", "Sterling", "Mayor", "Jax", "Captain", "Grandma", "Eagle",
    "Eaglet", "Baby", "Mother", "Crown", "Saddle", "Spine", "Plaza", "Feather",
    "Nine", "Iron", "Poacher", "Airship", "Sky-Riders", "Huss",
}

GOLD_WORDS = {
    "EAGLE", "GOLDEN", "GOLD", "COINS", "FIFTY", "THOUSAND", "HUNDRED",
    "CROWN", "SADDLE", "MILO", "LILY", "GRANDMA", "EAGLET", "BABY",
    "BRASS", "WRENCH", "COMPASS", "BLIMP", "HUSS!", "HUSS", "SUNRISE!",
    "GUILD", "TWO-MILE", "FORTY",
}
GREEN_WORDS = {
    "SAFE", "SAVED", "CHEERED,", "JUMPED", "RULES", "SOARED", "CAUGHT",
    "UP!", "WIND-SHIELDS", "TIGHT", "CLICK,", "YES",
}
RED_WORDS = {
    "ZERO", "BROKE", "SHOVES", "DROPS", "SHRIEKED", "DROPPED", "SINKING,",
    "LOCKED", "DOUBLED", "CUT", "STOLEN", "SHACKLE", "ANCHOR", "BRAKE!",
    "WAIT.", "POACHER", "TRAPPED", "ROARED", "DIVE!", "THREE-HUNDRED-MILE",
    "LOOSE", "TEARING", "BOOM!", "SMASHED", "PANICKED,",
}

# Upper-sky safe-zone floating Roblox stat HUD counters
HUD_COUNTERS = [
    (["two-mile", "golden", "eagle"], "ALTITUDE: 30,000 FT", "cyan", 82),
    (["feather", "weight"], "RANK: FEATHER WEIGHT", "gold", 78),
    (["crown", "saddle"], "CROWN: 5,000 COINS", "gold", 78),
    (["spine", "plaza"], "SPINE: 500 COINS", "white", 78),
    (["zero", "coins?"], "MILO: 0 COINS!", "red", 86),
    (["feather", "nine", "at"], "ZONE: WINGTIP #9", "red", 80),
    (["four", "hundred", "years"], "LEVEL: 400 YEARS", "gold", 80),
    (["dropped", "five", "hundred"], "ALTITUDE: -500 FT!", "red", 84),
    (["doubled", "our", "daily"], "TAX: 2X DOUBLED!", "red", 82),
    (["fifty", "gold", "coins"], "DEMAND: 50 GOLD", "red", 82),
    (["private", "golden", "blimp"], "STOLEN TAX CRATES!", "gold", 78),
    (["ten-ton", "anchor"], "ANCHOR: 10 TONS", "red", 82),
    (["jumped", "two", "thousand"], "ALTITUDE: +2,000 FT!", "green", 82),
    (["wait.", "nothing", "calmed"], "WAIT... RE-HOOK!", "cyan", 84),
    (["was", "a", "brake"], "CHAIN = RUDDER BRAKE!", "red", 76),
    (["three-hundred-mile", "dive"], "DIVE: 300 MPH!!", "red", 84),
    (["golden", "wind-shields"], "SHIELDS: LOCKED!", "green", 80),
    (["forty", "thousand", "feet"], "ALTITUDE: 40,000 FT!!", "gold", 78),
]

# High-density story-locked punctuation SFX cues (>= 6.5 SFX / 10s!)
EXTRA_SFX = [
    (["huss!", "in", "this"], "eagle_cry", 0.72),
    (["thirty", "thousand"], "sky_wind_gust", 0.75),
    (["feather", "weight"], "ui_pop", 0.65),
    (["crown", "saddle"], "sparkle", 0.70),
    (["spine", "plaza"], "whoosh", 0.65),
    (["zero", "coins?"], "thud", 0.85),
    (["drops", "your", "porch"], "sky_wind_gust", 0.85),
    (["sky-winch."], "winch_ratchet", 0.60),
    (["four", "hundred", "years"], "sparkle", 0.70),
    (["shrieked", "across"], "eagle_cry", 0.95),
    (["five", "hundred", "feet"], "thud", 0.90),
    (["locked", "the", "crown"], "harness_bell_toll", 0.85),
    (["confiscate", "every"], "whoosh", 0.75),
    (["kicked", "my", "winch"], "thud", 0.90),
    (["fifty", "gold"], "ui_pop", 0.75),
    (["terrifying", "question"], "rise", 0.75),
    (["crawled", "across"], "sky_wind_gust", 0.70),
    (["golden", "blimp!"], "ui_pop", 0.75),
    (["iron", "shackle"], "chain_snap_clang", 0.75),
    (["ten-ton", "anchor"], "thud", 0.80),
    (["sprinted", "past"], "whoosh", 0.85),
    (["smashed", "that", "shackle"], "chain_snap_clang", 1.0),
    (["clang!", "the", "anchor"], "chain_snap_clang", 0.95),
    (["two", "thousand", "feet"], "harness_bell_toll", 0.80),
    (["cheered,", "thinking"], "sparkle", 0.85),
    (["wait.", "nothing"], "rise", 0.85),
    (["was", "a", "brake"], "thud", 0.95),
    (["poacher", "airship"], "sky_wind_gust", 0.90),
    (["crying", "baby"], "eagle_cry", 0.85),
    (["roared", "across"], "eagle_cry", 1.0),
    (["three-hundred-mile", "dive"], "supersonic_dive_whoosh", 1.0),
    (["snapped", "loose"], "whoosh", 0.90),
    (["tearing", "off"], "chain_snap_clang", 0.75),
    (["slid", "straight", "back"], "supersonic_dive_whoosh", 0.85),
    (["slammed", "my", "wrench"], "chain_snap_clang", 0.95),
    (["cranked", "with"], "winch_ratchet", 1.0),
    (["click,", "clang!"], "harness_bell_toll", 1.0),
    (["boom!", "she", "smashed"], "thud", 1.0),
    (["forty", "thousand", "feet"], "eagle_cry", 0.95),
    (["sleeps", "beside"], "sparkle", 0.85),
]

# 6 Full-Res 1080x1920 QA Keyframes covering all 4 storytelling pillars!
QA = [
    (["two-mile", "golden", "eagle"], 0.15, "stake_huss_eagle"),
    (["zero", "coins?"], 0.25, "wingtip_nine_winch"),
    (["five", "hundred", "feet"], 0.2, "big_question_dip"),
    (["smashed", "that", "shackle"], 0.2, "fakeout_shackle_smash"),
    (["was", "a", "brake"], 0.15, "rehook_compass_dive"),
    (["baby", "eaglet", "sleeps"], 0.2, "sunrise_baby_eaglet"),
]

# 4-Phase CC0 Music Bed with cold-open Huss mute + 0.75s pre-twist silence drop across Beat 24 ("Wait. Nothing calmed down...")
MUSIC, MUSIC_CREDITS = music_longform(
    [
        {"role": "stake_cruise", "key": "s_grass", "at": None, "offset": 0.0, "gain_db": 0.0},
        {"role": "mystery_sneak", "key": "d_breves", "at": ["until", "three", "mornings"], "offset": 0.0, "gain_db": -1.0, "xfade": 1.1},
        {"role": "rehook_dive_climax", "key": "c_fight", "at": ["wait.", "nothing"], "offset": 0.0, "gain_db": 1.5, "xfade": 0.4, "lead": 0.0, "silence_drop": 0.75},
        {"role": "sunrise_reprise", "key": "s_grass", "at": ["sterling", "sweeps"], "offset": 0.0, "gain_db": 0.5, "xfade": 1.2},
    ],
    cold_open_drop=["in", "this", "world"],
)
