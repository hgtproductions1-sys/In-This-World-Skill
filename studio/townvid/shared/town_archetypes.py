#!/usr/bin/env python3
"""7 Empirically Calibrated "In This Town / In This World" Production Archetypes.

Derived from full rea-video deep forensics (UVR, BandIt v2, SenseVoice, CAM++, RapidOCR + visual review)
across 23 viral reference shorts (11 creators, 44.3 min)
(goopie.yt, jexarioo, reorlxoxo, idlemerchantrng, tiktokstory421, voxelaura1, itskikoblox,
venomx.blox, niko.xanimation, crazy_towns, jaynonimation) plus the Episode 26 v5 16:9 flagship.

Usage:
    python town_archetypes.py --list
    python town_archetypes.py --blueprint bright_blox_simulator --duration 120
    python town_archetypes.py --validate path/to/script.txt --archetype bright_blox_simulator
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ARCHETYPES: dict[str, dict[str, Any]] = {
    "bright_blox_simulator": {
        "label": "Bright Blox Simulator Economy",
        "reference_creators": ["goopie.yt", "jexarioo", "reorlxoxo"],
        "aspect": "9:16",
        "fps": 30,
        "letterbox": None,
        "duration_range_s": (95.0, 145.0),
        "fast_variant_s": (42.0, 60.0),
        "wpm_target": 196.0,
        "wpm_range": (172.0, 265.0),
        "cuts_per_min_target": 41.8,
        "max_shot_s": 2.4,
        "hook_first_word_max_s": 0.15,
        "pre_twist_pause_s": 0.65,
        "look_default": "bright_blox_goopie",
        "look_twist_override": "night",
        "grade_preset": "bright_blox",
        "luma_floor": 75.0,
        "world_3d_counters": True,
        "color_drain_beat": False,
        "cold_open_kata": False,
        "caption_style": "goopie_pop",
        "bgm_gap_db": -6.0,
        "bgm_speech_duck_db": 18.0,
        "sfx_per_10s_target": 6.2,
        "sfx_isolated_target": 3.54,
        "music_minus_vocals_db": -11.9,
        "rate_wps_target": 3.35,
        "speaker_count_target": (1, 3),
        "beat_synced_cuts": False,
        "non_cut_ratio_target": 0.081,
        "transition_mix": {"cut": 0.916, "jump": 0.032, "flash": 0.028, "blur": 0.008, "whip": 0.004, "zoom": 0.003, "dissolve": 0.003, "slide": 0.002},
        "caption_hex": "#e0f72a",
        "caption_height_pct": 6.48,
        "caption_margin_v_1920": 572,
        "caption_anim_primary": "cut",
        "top_cards_enabled": True,
        "pre_twist_music_mute_s": 0.65,
        "voice_mode": "single_storyteller",
        "f0_target_hz": 205.0,
        "lift_ratio": 1.09,
        "providers": ["kokoro", "edge", "chatterbox", "elevenlabs"],
        "beat_phases": [
            ("hook_rule_demo", (0.00, 0.08),
             "State rule immediately at 0.0s + 'See that guy?' sight gag with instant payoff",
             "Big bright world action on frame 1 + floating green/red 3D counter", "ding"),
            ("name_and_tier_ladder", (0.08, 0.24),
             "Introduce first-person protagonist + 3-rung concrete resource/status ladder",
             "3 fast location/tier cuts with escalating props and 3D numbers", "pop_ascend"),
            ("town_obsession_grandma", (0.24, 0.42),
             "Show whole town grinding the rule + absurd OP Grandma comedic gag",
             "Crowd training montage + badass Grandma stunt", "whoosh_punch"),
            ("underdog_and_mascot", (0.42, 0.56),
             "Reveal hero at rank 0 with pathetic 1-coin/day companion (e.g. frog/chicken)",
             "Close-up sad hero + tiny mascot dripping 1 gold coin", "sad_trombone_pop"),
            ("grind_and_jackpot", (0.56, 0.78),
             "Relentless training montage + rare golden item -> false victory coin rain",
             "Rapid cuts of heavier loads -> golden rain & giant reward creature", "coin_shower"),
            ("cosmic_meta_twist", (0.78, 0.94),
             "Nighttime shift: 0.65s mute -> giant silhouette, upside-down reversal, or 4th-wall scroll gag",
             "Switch look to night / moonlit sky + looming colossal threat or viewer screen", "trailer_braaam_hit"),
            ("callback_button", (0.94, 1.00),
             "Visual proof callback echoing shot 1 (e.g. item hidden in plain sight all along)",
             "Zoom-in reveal on shot-1 object + hard final sting", "ding_button"),
        ],
    },
    "aura_academy_awakening": {
        "label": "Aura / Mana Rank Ceremony Awakening",
        "reference_creators": ["idlemerchantrng", "tiktokstory421", "voxelaura1"],
        "aspect": "9:16",
        "fps": 30,
        "letterbox": None,
        "duration_range_s": (85.0, 130.0),
        "wpm_target": 198.0,
        "wpm_range": (165.0, 235.0),
        "cuts_per_min_target": 33.4,
        "max_shot_s": 2.8,
        "hook_first_word_max_s": 0.15,
        "pre_twist_pause_s": 1.00,
        "look_default": "anime_day",
        "look_twist_override": "aura_monochrome_blackout",
        "grade_preset": "vivid",
        "luma_floor": 48.0,
        "world_3d_counters": True,
        "color_drain_beat": True,
        "cold_open_kata": False,
        "caption_style": "aura_white_pop",
        "bgm_gap_db": -5.5,
        "bgm_speech_duck_db": 14.0,
        "sfx_per_10s_target": 5.5,
        "sfx_isolated_target": 3.48,
        "music_minus_vocals_db": -12.0,
        "rate_wps_target": 3.15,
        "speaker_count_target": (1, 4),
        "beat_synced_cuts": False,
        "non_cut_ratio_target": 0.095,
        "transition_mix": {"cut": 0.898, "jump": 0.047, "flash": 0.020, "zoom": 0.012, "wipe": 0.008, "dissolve": 0.008, "spin": 0.004},
        "caption_hex": "#fafbfc",
        "caption_height_pct": 5.12,
        "caption_margin_v_1920": 593,
        "caption_anim_primary": "cut",
        "top_cards_enabled": True,
        "pre_twist_music_mute_s": 1.00,
        "voice_mode": "multi_character_cinema",
        "f0_target_hz": 182.0,
        "lift_ratio": 1.06,
        "providers": ["chatterbox", "kokoro", "edge", "elevenlabs"],
        "beat_phases": [
            ("rank_rule_and_fateful_twist", (0.00, 0.10),
             "Explain world rank stone/egg/mana hierarchy + tease hero breaking or defying it",
             "Glowing monument/pillar beam + hero standing apart", "storm_thunder_crack"),
            ("underdog_prep_and_lore", (0.10, 0.25),
             "Poor family / low-rank training loophole (martial technique, forbidden chain, scratched egg)",
             "Training sparks + heirloom item transfer", "rune_chime"),
            ("rival_flex_ceremony", (0.25, 0.48),
             "Arrogant rival ignites blazing gold pillar / storm lion while crowd cheers",
             "Tall emissive pillar / dragon roar + bowing crowd", "solar_pillar_blast"),
            ("public_humiliation", (0.48, 0.62),
             "Hero touches stone / places egg -> dead silence for 10 seconds -> town laughs",
             "Grey stone + close-up smirk on rival + hero walks calmly away", "laugh_crowd"),
            ("silence_drop_blackout", (0.62, 0.78),
             "1.0s mute ('Even the birds stopped') -> monochrome world drain + emissive silver/red cracks",
             "apply_awakening_color_drain + aura_monochrome_blackout look + glowing eyes", "earth_crater_slam"),
            ("sovereign_subjugation", (0.78, 0.94),
             "Hidden power / martial equalizer / ancient dragon submits to underdog",
             "High-contrast combat clash + dragon/rival forced to kneel", "heavy_iron_clash"),
            ("status_reversal_button", (0.94, 1.00),
             "Cold final confirmation of sovereign ownership (e.g. 'The king's dragon wasn't the king's anymore')",
             "Matching eye glow close-up on hero & beast", "kr_sovereign_awaken"),
        ],
    },
    "noir_buddy_mystery": {
        "label": "Noir Buddy Conspiracy / Heist Cinema",
        "reference_creators": ["itskikoblox"],
        "aspect": "9:16",
        "fps": 30,
        "letterbox": None,
        "duration_range_s": (100.0, 135.0),
        "wpm_target": 166.0,
        "wpm_range": (145.0, 185.0),
        "cuts_per_min_target": 46.2,
        "max_shot_s": 2.3,
        "hook_first_word_max_s": 0.15,
        "pre_twist_pause_s": 1.35,
        "look_default": "kiko_noir_lantern",
        "look_twist_override": "xmas_night",
        "grade_preset": "noir_cinema",
        "luma_floor": 42.0,
        "world_3d_counters": False,
        "color_drain_beat": False,
        "cold_open_kata": False,
        "caption_style": "kiko_cinema",
        "bgm_gap_db": -5.6,
        "bgm_speech_duck_db": 15.0,
        "sfx_per_10s_target": 9.3,
        "sfx_isolated_target": 2.44,
        "music_minus_vocals_db": 0.3,
        "rate_wps_target": 3.85,
        "speaker_count_target": (3, 5),
        "beat_synced_cuts": False,
        "non_cut_ratio_target": 0.046,
        "transition_mix": {"cut": 0.962, "zoom": 0.011, "flash": 0.011, "blur": 0.011, "jump": 0.005},
        "caption_hex": "#f5d44a",
        "caption_height_pct": 3.92,
        "caption_margin_v_1920": 560,
        "caption_anim_primary": "cut",
        "top_cards_enabled": False,
        "pre_twist_music_mute_s": 0.85,
        "voice_mode": "multi_character_cinema",
        "f0_target_hz": 148.0,
        "lift_ratio": 1.00,
        "providers": ["chatterbox", "elevenlabs", "kokoro", "edge"],
        "beat_phases": [
            ("in_media_res_hook", (0.00, 0.12),
             "Start mid-conspiracy (bounty / wanted poster / tense standoff)",
             "Warm lantern interior + printed prop document + heavy DOF", "whoosh_0"),
            ("evidence_investigation", (0.12, 0.34),
             "Sepia photograph / Royal Archive / classified transfer list clue",
             "Overhead table macro + dusty archive beams + rack focus", "ui_pop"),
            ("buddy_banter_flashback", (0.34, 0.56),
             "Grizzled partner confesses 20-year betrayal via voiced dialogue & dramatic 1.5s beats",
             "Close-up face acting with lip sync + twilight flashback", "heartbeat_double"),
            ("heist_infiltration", (0.56, 0.78),
             "Night convoy / mechanical gate gears / foreground carriage-wheel occlusion",
             "Low-angle wagon wheel / prison bars + mechanical gear close-up", "heavy_iron_clash"),
            ("betrayal_standoff", (0.78, 0.93),
             "Former commander / corrupt officer blocks escape — partner switches sides",
             "Over-the-shoulder duel framing at glowing torch gate", "tension_riser_cut"),
            ("defiant_one_liner", (0.93, 1.00),
             "Deadpan punchy dialogue tag + lantern shadow cutoff",
             "Medium close-up confident smirk -> sharp black cut", "trailer_braaam_hit"),
        ],
    },
    "urban_power_thriller": {
        "label": "Urban Power-Inheritance Thriller",
        "reference_creators": ["venomx.blox"],
        "aspect": "9:16",
        "fps": 30,
        "letterbox": None,
        "duration_range_s": (110.0, 150.0),
        "wpm_target": 218.0,
        "wpm_range": (195.0, 238.0),
        "cuts_per_min_target": 11.0,
        "max_shot_s": 14.2,
        "hook_first_word_max_s": 0.15,
        "pre_twist_pause_s": 0.55,
        "look_default": "urban_spark_night",
        "look_twist_override": "dusk",
        "grade_preset": "noir_cinema",
        "luma_floor": 45.0,
        "world_3d_counters": False,
        "color_drain_beat": False,
        "cold_open_kata": False,
        "caption_style": "aura_white_pop",
        "bgm_gap_db": -3.5,
        "bgm_speech_duck_db": 13.5,
        "sfx_per_10s_target": 6.0,
        "sfx_isolated_target": 5.50,
        "music_minus_vocals_db": -6.7,
        "rate_wps_target": 3.70,
        "speaker_count_target": (1, 2),
        "beat_synced_cuts": False,
        "non_cut_ratio_target": 0.240,
        "transition_mix": {"cut": 0.760, "whip": 0.080, "jump": 0.080, "zoom": 0.040, "slide": 0.040},
        "caption_hex": "#f8f9fb",
        "caption_height_pct": 5.08,
        "caption_margin_v_1920": 576,
        "caption_anim_primary": "cut",
        "top_cards_enabled": False,
        "pre_twist_music_mute_s": 0.50,
        "voice_mode": "multi_character_cinema",
        "f0_target_hz": 152.0,
        "lift_ratio": 1.02,
        "providers": ["chatterbox", "kokoro", "edge", "elevenlabs"],
        "beat_phases": [
            ("power_rule_immediate_danger", (0.00, 0.14),
             "State power-transfer rule while #1 Hero looms outside window hiding ulterior motive",
             "Crackling forearm lightning veins + radiant foe outside glass", "storm_thunder_crack"),
            ("false_mentorship_ticking_clock", (0.14, 0.34),
             "Glowing hero promises 'safe school at sunrise' -> 3-hour ticking deadline",
             "Harsh sun-gold glow contrasting anime shrunk-pupil suspicion", "heartbeat_double"),
            ("power_line_transit", (0.34, 0.56),
             "Use dead villain's memory trick to zip as lightning through city wires",
             "Fast POV camera fly-through along street power lines + sparks", "whoosh_1"),
            ("underground_survivors", (0.56, 0.78),
             "Abandoned subway lab survivors reveal truth + Subject Photo proof",
             "Dim subway bench + close-up forehead scars + handheld photo", "kr_system_error"),
            ("dawn_betrayal_overheard", (0.78, 1.00),
             "Zip home just before sunrise to overhear parent/ally confirming setup while orange dawn breaks",
             "Staircase eavesdrop angle + orange morning window wash", "trailer_braaam_hit"),
        ],
    },
    "poetic_sunset_drama": {
        "label": "Poetic Golden-Hour Fantasy Drama",
        "reference_creators": ["niko.xanimation", "crazy_towns"],
        "aspect": "9:16",
        "fps": 30,
        "letterbox": "1:1",
        "duration_range_s": (90.0, 175.0),
        "wpm_target": 195.0,
        "wpm_range": (175.0, 210.0),
        "cuts_per_min_target": 30.4,
        "max_shot_s": 5.2,
        "hook_first_word_max_s": 0.15,
        "pre_twist_pause_s": 1.15,
        "look_default": "sunset_poetic_lake",
        "look_twist_override": "xmas_night",
        "grade_preset": "poetic_sunset",
        "luma_floor": 42.0,
        "world_3d_counters": False,
        "color_drain_beat": False,
        "cold_open_kata": False,
        "caption_style": "poetic_glow",
        "bgm_gap_db": -6.5,
        "bgm_speech_duck_db": 15.0,
        "sfx_per_10s_target": 4.0,
        "sfx_isolated_target": 1.55,
        "music_minus_vocals_db": -9.2,
        "rate_wps_target": 3.60,
        "speaker_count_target": (1, 2),
        "beat_synced_cuts": False,
        "non_cut_ratio_target": 0.114,
        "transition_mix": {"cut": 0.886, "jump": 0.068, "wipe": 0.015, "whip": 0.008, "slide": 0.008, "zoom": 0.008, "dissolve": 0.008},
        "caption_hex": "#f4fafc",
        "caption_height_pct": 3.59,
        "caption_margin_v_1920": 585,
        "caption_anim_primary": "cut",
        "top_cards_enabled": False,
        "pre_twist_music_mute_s": 0.90,
        "voice_mode": "multi_character_cinema",
        "f0_target_hz": 171.0,
        "lift_ratio": 1.00,
        "providers": ["chatterbox", "elevenlabs", "kokoro", "edge"],
        "beat_phases": [
            ("poetic_duality_rule", (0.00, 0.14),
             "Symmetrical poetic contrast ('At sunrise, the night people fade. At sunset, we do.')",
             "1:1 letterboxed golden sunset boardwalk & lake shimmer", "rune_chime"),
            ("folklore_warning_clue", (0.14, 0.30),
             "Plant quiet folklore rule + scarred elder ('the baker who held on too long')",
             "Warm village lantern & solitary elder by bakery step", "whoosh_0"),
            ("forbidden_meeting_and_motif", (0.30, 0.58),
             "Secret twilight meetings + exact numeric counter ('212 trades, 212 minutes')",
             "Foreground grass bokeh framing two sitting characters at sunset", "sparkle"),
            ("deadline_and_decision", (0.58, 0.78),
             "Boats hauled away / clock strikes -> decide to hold hands past sunset",
             "Slow dolly push-in on clasped hands + sinking sun disk", "heartbeat_double"),
            ("bittersweet_swap_twist", (0.78, 1.00),
             "1.15s pause -> night stars bloom -> empty hand reveals asymmetric swap",
             "Starry blue sky look shift + elder picking up bread loaf across street", "sad"),
        ],
    },
    "isekai_litrpg_builder": {
        "label": "Isekai LitRPG Town Builder Progression",
        "reference_creators": ["jaynonimation"],
        "aspect": "9:16",
        "fps": 30,
        "letterbox": "1:1",
        "duration_range_s": (90.0, 125.0),
        "wpm_target": 212.0,
        "wpm_range": (190.0, 232.0),
        "cuts_per_min_target": 30.9,
        "max_shot_s": 4.8,
        "hook_first_word_max_s": 0.15,
        "pre_twist_pause_s": 0.75,
        "look_default": "dusk",
        "look_twist_override": "anime_day",
        "grade_preset": "vivid",
        "luma_floor": 45.0,
        "world_3d_counters": True,
        "color_drain_beat": False,
        "cold_open_kata": False,
        "caption_style": "kiko_cinema",
        "bgm_gap_db": -3.0,
        "bgm_speech_duck_db": 13.5,
        "sfx_per_10s_target": 5.5,
        "sfx_isolated_target": 3.33,
        "music_minus_vocals_db": -3.6,
        "rate_wps_target": 3.80,
        "speaker_count_target": (2, 3),
        "beat_synced_cuts": False,
        "non_cut_ratio_target": 0.255,
        "transition_mix": {"cut": 0.745, "jump": 0.216, "whip": 0.020, "wipe": 0.020},
        "caption_hex": "#f1fafe",
        "caption_height_pct": 3.90,
        "caption_margin_v_1920": 575,
        "caption_anim_primary": "cut",
        "top_cards_enabled": True,
        "pre_twist_music_mute_s": 0.60,
        "voice_mode": "multi_character_cinema",
        "f0_target_hz": 142.0,
        "lift_ratio": 1.01,
        "providers": ["chatterbox", "kokoro", "edge", "elevenlabs"],
        "beat_phases": [
            ("exile_and_class_hierarchy", (0.00, 0.16),
             "Reincarnated noble exiled for 'worthless' Builder/Support class",
             "1:1 throne room banishment + cracked wastelands sky", "trailer_braaam_hit"),
            ("secret_second_tab", (0.16, 0.34),
             "Hidden UI second tab unlocked as wasteland exile begins",
             "3D translucent RPG SKILL WINDOW overlay beside hero", "kr_system_open"),
            ("tactile_city_upgrade", (0.34, 0.72),
             "Rhythmic onomatopoeia ('Clack clack clack... Ding! City Lv. 1 -> 2 -> 3') building walls & market",
             "Time-lapse stone walls & cottages rising + overhead City Lv HUD", "ding"),
            ("prosperity_and_cliffhanger", (0.72, 1.00),
             "Monster loot taxes bring riches -> carriage arrives with exiled silver-haired fiancée & second secret tab flash",
             "Busy castle gate + dialogue reveal + flashing UI card", "kr_sovereign_awaken"),
        ],
    },
    "kr_longform_sakuga": {
        "label": "Long-Form 16:9 Korean Action-Fantasy Flagship (Ep26 Standard)",
        "reference_creators": ["ep26_v5_benchmark"],
        "aspect": "16:9",
        "fps": 24,
        "letterbox": None,
        "duration_range_s": (330.0, 600.0),
        "wpm_target": 175.0,
        "wpm_range": (155.0, 200.0),
        "cuts_per_min_target": 16.5,
        "max_shot_s": 4.2,
        "hook_first_word_max_s": 0.95,
        "pre_twist_pause_s": 0.70,
        "look_default": "kr_storm_night",
        "look_twist_override": "kr_crimson_severance",
        "grade_preset": "vivid",
        "luma_floor": 40.0,
        "world_3d_counters": True,
        "color_drain_beat": False,
        "cold_open_kata": True,
        "caption_style": "classic",
        "bgm_gap_db": -9.0,
        "bgm_speech_duck_db": 9.0,
        "sfx_per_10s_target": 6.5,
        "pre_twist_music_mute_s": 0.55,
        "voice_mode": "multi_character_cinema",
        "f0_target_hz": 160.0,
        "lift_ratio": 1.12,
        "providers": ["chatterbox", "elevenlabs", "kokoro", "edge"],
        "beat_phases": [
            ("cold_open_huss_hook", (0.00, 0.06),
             "286-BPM 'Huss! Huss! Huss!' blade kata before 'In this world...' + Constellation Rank rule",
             "Rain storm, 3x mortal blade arcs, bullet-time slow-mo, floating 3D Constellation tags", "huss_blade_shear"),
            ("citadel_trial_humiliation", (0.06, 0.28),
             "Zero-mana sword swings vs SSS Sun Apostle Solar Judgment ceremony + [SYSTEM] alerts",
             "18-cast citadel, 18m solar spear, 108 face decals, zero idle windows", "solar_pillar_blast"),
            ("crimson_gate_betrayal", (0.28, 0.52),
             "Myth-Rank Crimson Gate severance severs all Constellation links while rival flees",
             "28m Fresnel barrier dome (v5 luma >= 45), spectator shockwave brace", "kr_system_error"),
            ("millionth_swing_awakening", (0.52, 0.65),
             "Low-point mortal parry -> Swing #1,000,000 shatters iron shell into Sovereign Halo",
             "22m vortex + 16 orbiting 3.2m golden swords + system hologram", "kr_sovereign_awaken"),
            ("two_phase_sakuga_boss", (0.65, 0.89),
             "Lieutenant blitz + Abyssal Monarch duel with dot >= 0.78 facing, >= 1.56 standoff, 2-fr hitstop",
             "bullet_cam orbits, zoom_inout pulses, 24m calamity beam, Sakuga impact frames", "heavy_iron_clash"),
            ("golden_dawn_loop", (0.89, 1.00),
             "Heaven-Severing Dawn finisher -> warm daylight citadel reprise -> Swing #1,000,001 callback",
             "kr_golden_dawn look, dawn dissolves, final huss kata mirror", "heaven_sever_cleave"),
        ],
    },
}


def list_archetypes() -> list[str]:
    return list(ARCHETYPES.keys())


def get_archetype(name: str) -> dict[str, Any]:
    if name not in ARCHETYPES:
        avail = ", ".join(sorted(ARCHETYPES))
        raise KeyError(f"Unknown archetype {name!r}. Available: {avail}")
    return ARCHETYPES[name]


def beat_blueprint(name: str, duration_s: float | None = None) -> list[dict[str, Any]]:
    """Return a time- and word-budgeted beat blueprint for the requested archetype."""
    arch = get_archetype(name)
    d_lo, d_hi = arch["duration_range_s"]
    dur = float(duration_s if duration_s is not None else round((d_lo + d_hi) * 0.5, 1))
    total_words = round(dur * (arch["wpm_target"] / 60.0))
    total_cuts = max(4, round(dur * (arch["cuts_per_min_target"] / 60.0)))

    out: list[dict[str, Any]] = []
    for idx, (pid, (f0, f1), goal, vis_req, sfx) in enumerate(arch["beat_phases"]):
        frac = max(0.01, f1 - f0)
        t0, t1 = round(dur * f0, 2), round(dur * f1, 2)
        out.append({
            "phase_idx": idx,
            "phase_id": pid,
            "start_s": t0,
            "end_s": t1,
            "duration_s": round(t1 - t0, 2),
            "target_words": max(6, round(total_words * frac)),
            "target_cuts": max(1, round(total_cuts * frac)),
            "narrative_goal": goal,
            "visual_requirement": vis_req,
            "anchor_sfx": sfx,
        })
    return out


def validate_script_for_archetype(
    script_text: str,
    name: str,
    target_duration_s: float | None = None,
) -> dict[str, Any]:
    """Validate script pacing, opening hook, concrete numbers, dialogue, and callback against archetype."""
    arch = get_archetype(name)
    clean = re.sub(r"\s+", " ", script_text).strip()
    words = [w for w in clean.split(" ") if w]
    w_count = len(words)

    d_lo, d_hi = arch["duration_range_s"]
    fast_rng = arch.get("fast_variant_s")
    est_dur = float(target_duration_s) if target_duration_s else (w_count / (arch["wpm_target"] / 60.0))
    est_wpm = round(w_count / max(est_dur / 60.0, 0.05), 1) if w_count else 0.0

    # Split opening sentence
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
    first_sent = sents[0] if sents else ""
    first_words = [w for w in first_sent.split() if w]
    has_rule_prefix = bool(
        re.match(
            r"^(huss!?\s+)*(in this (town|world)|at (sunrise|sunset)|ever since|i was reincarnated|the first time)",
            clean.lower(),
        )
    )
    has_concrete_num = bool(re.search(r"(\d|million|billion|hundred|thousand|first|zero)", clean.lower()))
    quote_spans = len(re.findall(r'"[^"]{2,}"', clean))

    warnings: list[str] = []
    if w_count < 35:
        warnings.append(f"Script too short ({w_count} words); expected >= 35 words.")
    wpm_lo, wpm_hi = arch["wpm_range"]
    if not (wpm_lo <= est_wpm <= wpm_hi):
        warnings.append(
            f"Implied WPM={est_wpm} outside {name} target range [{wpm_lo}, {wpm_hi}] for duration {est_dur:.1f}s."
        )
    if not has_rule_prefix:
        warnings.append("Opening should lock immediately into 'In this town/world...' or high-stakes hook phrasing.")
    if len(first_words) > 26:
        warnings.append(f"Opening sentence is {len(first_words)} words; tighten <= 22 words for 0.0s hook clarity.")
    if not has_concrete_num and name != "poetic_sunset_drama":
        warnings.append("Add concrete numeric stakes/counters (e.g., 100 coins, Lv. 1, 1,000,000 swings, 10 seconds).")
    if arch["voice_mode"] == "multi_character_cinema" and quote_spans < 2:
        warnings.append(f"Archetype {name} uses multi-character voice casting; include >= 2 quoted '\"...\"' dialogue lines.")
    if arch["cold_open_kata"] and "huss" not in first_sent.lower():
        warnings.append("Long-form sakuga benchmark requires 'Huss! Huss! Huss!' cold-open trigger in Beat 0.")

    dur_in_range = (d_lo <= est_dur <= d_hi) or (fast_rng is not None and fast_rng[0] <= est_dur <= fast_rng[1])
    if target_duration_s is not None and not dur_in_range:
        warnings.append(f"Target duration {est_dur:.1f}s outside typical range {d_lo}-{d_hi}s.")

    return {
        "ok": len(warnings) == 0,
        "archetype": name,
        "word_count": w_count,
        "estimated_duration_s": round(est_dur, 1),
        "implied_wpm": est_wpm,
        "sentence_count": len(sents),
        "quoted_dialogue_spans": quote_spans,
        "has_rule_prefix": has_rule_prefix,
        "has_concrete_numbers": has_concrete_num,
        "warnings": warnings,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Town/World Story Archetype Inspector & Script Validator")
    ap.add_argument("--list", action="store_true", help="List all 7 production archetypes")
    ap.add_argument("--blueprint", help="Print scaled beat blueprint JSON for archetype name")
    ap.add_argument("--duration", type=float, default=None, help="Target video duration (seconds)")
    ap.add_argument("--validate", help="Path to script.txt to validate against --archetype")
    ap.add_argument("--archetype", default="bright_blox_simulator", help="Archetype name for --validate")
    args = ap.parse_args()

    if args.list:
        summary = {
            k: {
                "label": v["label"],
                "aspect": v["aspect"],
                "fps": v["fps"],
                "letterbox": v["letterbox"],
                "wpm_target": v["wpm_target"],
                "cuts_per_min": v["cuts_per_min_target"],
                "caption_style": v["caption_style"],
                "look_default": v["look_default"],
                "voice_mode": v["voice_mode"],
            }
            for k, v in ARCHETYPES.items()
        }
        print(json.dumps(summary, indent=2))
        return

    if args.blueprint:
        bp = beat_blueprint(args.blueprint, args.duration)
        print(json.dumps({"archetype": args.blueprint, "beats": bp}, indent=2))
        return

    if args.validate:
        txt = Path(args.validate).read_text(encoding="utf-8")
        res = validate_script_for_archetype(txt, args.archetype, args.duration)
        print(json.dumps(res, indent=2))
        if not res["ok"]:
            raise SystemExit(1)
        return

    ap.print_help()


if __name__ == "__main__":
    main()
