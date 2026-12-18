"""CC0 music library (all downloaded from OpenGameArt.org; every page's license field = CC0). Files live in ~/music_cc0."""
OGA = "https://opengameart.org/content/"
M = "~/music_cc0/"
TRACKS = {
    "s_town":   (M + "s_town.mp3", "Town Theme RPG", "cynicmusic", OGA + "town-theme-rpg"),
    "s_bossa":  (M + "s_bossa.mp3", "Bossa Nova", "joth", OGA + "bossa-nova"),
    "s_field":  (M + "s_field.mp3", "The Field Of Dreams", "pauliuw", OGA + "the-field-of-dreams"),
    "s_menu":   (M + "s_menu.wav", "Menu Music", "mrpoly", OGA + "menu-music"),
    "s_lofi":   (M + "s_lofi.mp3", "Chill lofi inspired", "omfgdude", OGA + "chill-lofi-inspired"),
    "s_stage1": (M + "s_chip/Juhani Junkala [Chiptune Adventures] 1. Stage 1.ogg", "Chiptune Adventures - 1. Stage 1",
                 "Juhani Junkala (subspaceaudio)", OGA + "4-chiptunes-adventure"),
    "s_stage2": (M + "s_chip/Juhani Junkala [Chiptune Adventures] 2. Stage 2.ogg", "Chiptune Adventures - 2. Stage 2",
                 "Juhani Junkala (subspaceaudio)", OGA + "4-chiptunes-adventure"),
    "s_grass":  (M + "s_jrpg/Exploration1 - Grasslands.ogg", "JRPG Pack 1 Exploration - Grasslands",
                 "Juhani Junkala (subspaceaudio)", OGA + "jrpg-pack-1-exploration"),
    "s_island": (M + "s_jrpg/Exploration6 - Tropical Island.ogg", "JRPG Pack 1 Exploration - Tropical Island",
                 "Juhani Junkala (subspaceaudio)", OGA + "jrpg-pack-1-exploration"),
    "d_tragic": (M + "d_tragic.ogg", "Tragic ambient main menu", "haeldb", OGA + "tragic-ambient-main-menu"),
    "d_bleed":  (M + "d_bleed.ogg", "Bleeding out", "haeldb", OGA + "bleeding-out"),
    "d_next":   (M + "d_next.mp3", "Next to You", "joth", OGA + "next-to-you"),
    "d_snow":   (M + "d_snow.ogg", "Snowfall", "kistol", OGA + "snowfall"),
    "d_breves": (M + "d_breves.ogg", "Breves dies hominis", "ceninan", OGA + "breves-dies-hominis"),
    "c_battleA": (M + "c_battleA.mp3", "Battle Theme A", "cynicmusic", OGA + "battle-theme-a"),
    "c_epicboss": (M + "c_epicboss.wav", "Boss Battle Music", "Juhani Junkala (subspaceaudio)", OGA + "boss-battle-music"),
    "c_cleyton": (M + "c_cleyton.mp3", "Boss Battle Theme", "cleytonkauffman", OGA + "boss-battle-theme"),
    "c_fight":  (M + "c_fight.ogg", "Fast fight / battle music", "bonsaiheldin", OGA + "fast-fight-battle-music"),
    "c_storm":  (M + "c_storm.mp3", "Eye of the Storm", "joth", OGA + "eye-of-the-storm"),
    # Yearning Love Story verified CC0 tracks (OpenGameArt publicdomain/zero/1.0, ~/music_cc0/romance/)
    # Start / Reprise (wistful yearning, acoustic serenade & gentle piano)
    "r_serenade":    (M + "romance/r_serenade_guitar.wav", "Serenade Guitar", "Pro Sensory", OGA + "serenade-guitar"),
    "r_schoolday":   (M + "romance/r_schoolday.ogg", "School day / Rain / Sun / Loop", "KiluaBoy", OGA + "school-day-rain-sun-loop"),
    "r_forgetmenot": (M + "romance/r_forgetmenot.ogg", "Forget Me Not", "Kistol", OGA + "forget-me-not"),
    "r_daisy":       (M + "romance/r_daisy.mp3", "Daisy", "Kistol", OGA + "daisy"),
    "r_sunset_walk": (M + "romance/r_sunset_walk.ogg", "Sunset Walk / Ambient / Quiet / Sweet / Loop", "KiluaBoy", OGA + "sunset-walk-ambient-quiet-sweet-loop"),
    # Sad / Heartbreak middle (solo melancholic piano, tragic lullaby, rain ballad)
    "r_regret":      (M + "romance/r_regret_piano.wav", "Regret - Short Emotional Piano", "Wolfgang_", OGA + "regret-short-emotional-piano"),
    "r_moonlit":     (M + "romance/r_moonlit_lullaby.flac", "Moonlit Lullaby for the Lost", "Tsorthan Grove", OGA + "moonlit-lullaby-for-the-lost"),
    "r_emo101":      (M + "romance/r_piano_emo101.ogg", "Piano Emotional 101", "Tozan", OGA + "piano-emotional-101"),
    "r_sad_ballade": (M + "romance/r_sad_ballade.mp3", "Sad ballade", "ShggothSlave", OGA + "sad-ballade"),
    "r_what_is_left": (M + "romance/r_what_is_left.mp3", "Sad Scene Music (What is Left)", "SeKa", OGA + "sad-scene-music-what-is-left"),
    "r_rain_tears":  (M + "romance/r_rain_of_tears.mp3", "A rain of tears in the soul", "ShggothSlave", OGA + "a-rain-of-tears-in-the-soul"),
    # Climax / Cathartic Happy Reunion (warm guitar duet, luminous sunrise piano, orchestral romance)
    "r_just_you_me": (M + "romance/r_just_you_me.mp3", "Just you and me Guitar", "Pro Sensory", OGA + "just-you-and-me-guitar"),
    "r_first_light": (M + "romance/r_first_light.wav", "First Light Particles - Atmospheric Piano", "Yoiyami", OGA + "first-light-particles-%E2%80%93-cc0-atmospheric-pianoambient-track"),
    "r_promise":     (M + "romance/r_promise.wav", "Promise", "hothxcc", OGA + "promise"),
    "r_together":    (M + "romance/r_together.wav", "Together", "hothxcc", OGA + "together"),
    "r_at_home":     (M + "romance/r_at_home_orch.wav", "At Home - Orchestral", "Wolfgang_", OGA + "at-home-orchestral"),
    # Christmas Motif + Yearning Winter Romance verified CC0 tracks (OpenGameArt publicdomain/zero/1.0, ~/music_cc0/christmas/)
    "x_snowglobe":        (M + "christmas/x_snowglobe.mp3", "Snow Globe", "Bobjt", OGA + "snow-globe"),
    "x_cheerful":         (M + "christmas/x_cheerful.mp3", "Cheerful Christmas Time", "Tarush Singhal", OGA + "cheerful-christmas-time"),
    "x_early_xmas":       (M + "christmas/x_early_xmas.mp3", "Merry Early Christmas", "Pro Sensory", OGA + "merry-early-christmas"),
    "x_xmas_guitar":      (M + "christmas/x_xmas_guitar.wav", "Christmas Special 4 (Guitar)", "Pro Sensory", OGA + "christmas-special-4-guitar"),
    "x_jingle":           (M + "christmas/x_jingle.mp3", "Jingle Bells", "ChristmasSongs", OGA + "jingle-bells"),
    "x_village_snow":     (M + "christmas/x_village_snow.ogg", "Village of Snow", "zesona", OGA + "village-of-snow"),
    "x_ice_bells":        (M + "christmas/x_ice_bells.ogg", "Ice Shine Bells", "hc", OGA + "ice-shine-bells"),
    "x_chilly_bells":     (M + "christmas/x_chilly_bells.wav", "Chilly Bells", "Pro Sensory", OGA + "chilly-bells"),
    "x_fireplace_gtr":    (M + "christmas/x_fireplace_gtr.mp3", "Calm fireplace guitar song", "ShggothSlave", OGA + "calm-fireplace-guitar-song"),
    "x_dec_fest":         (M + "christmas/x_dec_fest.mp3", "December Festival", "Pro Sensory", OGA + "december-festival"),
    "x_winter_loop":      (M + "christmas/x_winter_loop.ogg", "Short Loop: winter theme", "yd", OGA + "short-loop-winter-theme"),
    "x_first_snow":       (M + "christmas/x_first_snow.flac", "First Snow", "Tsorthan Grove", OGA + "first-snow-1"),
    "x_long_winter_home": (M + "christmas/x_long_winter_home.flac", "A Long Winter at Home (Classical)", "FAINOD", OGA + "a-long-winter-at-home-classical-fainod"),
    "x_winter_court":     (M + "christmas/x_winter_court.mp3", "winter courtyard", "Bobjt", OGA + "winter-courtyard"),
    "x_sleep_snow":       (M + "christmas/x_sleep_snow.flac", "Sleep & Snow", "Tsorthan Grove", OGA + "sleep-snow"),
    "x_goodbye_lullaby":  (M + "christmas/x_goodbye_lullaby.wav", "Goodbye Lullaby - Day 4", "Zane Little Music", OGA + "goodbye-lullaby-day-4"),
    "x_slow_piano":       (M + "christmas/x_slow_piano.ogg", "Slow Piano Intermission", "Spring Spring", OGA + "slow-piano-intermission"),
    "x_frost_winter":     (M + "christmas/x_frost_winter.flac", "Frost in the Northern Winter", "The Oracle", OGA + "frost-in-the-northern-winter"),
    "x_love_song":        (M + "christmas/x_love_song.wav", "Love Song [instrumental]", "nene", OGA + "love-song-instrumental"),
    "x_happy_lullaby":    (M + "christmas/x_happy_lullaby.mp3", "Happy Lullaby (song17)", "cynicmusic", OGA + "happy-lullaby-song17"),
    # Long-Form Action & Magical Anime verified CC0 tracks (OpenGameArt publicdomain/zero/1.0, ~/music_cc0/action_magic/)
    "m_pursuit":       (M + "action_magic/m_pursuit.wav", "Determined Pursuit (epic orchestra loop)", "Tozan", OGA + "determined-pursuit-epic-orchestra-loop"),
    "m_orch_battle":   (M + "action_magic/m_orch_battle.wav", "QaziJamJam (orchestral battle theme)", "looneybits", OGA + "qazijamjam-orchestral-battle-theme"),
    "m_battle_b":      (M + "action_magic/m_battle_b.mp3", "Battle Theme B for RPG", "cynicmusic", OGA + "battle-theme-b-for-rpg"),
    "m_rising_moon":   (M + "action_magic/m_rising_moon.mp3", "Fantasy: Rising Moon", "kicknbrit", OGA + "fantasy-rising-moon"),
    "m_magic_town":    (M + "action_magic/m_magic_town.mp3", "Magic Town", "53jxrl", OGA + "magic-town"),
    "m_evil_approach": (M + "action_magic/m_evil_approach.wav", "Evil Approach", "TheBlackSword", OGA + "evil-approach"),
    "m_ghosts_heroes": (M + "action_magic/m_ghosts_heroes.ogg", "Ghosts & Heroes", "odigoalves", OGA + "ghosts-heroes"),
    "m_heavy_dungeon": (M + "action_magic/m_heavy_dungeon.ogg", "Heavy Dungeon", "OpenGameArt CC0 Author", OGA + "heavy-dungeon"),
    "m_the_rush":      (M + "action_magic/m_the_rush.mp3", "The Rush", "tebruno99", OGA + "the-rush"),
    "m_symph_metal":   (M + "action_magic/m_symph_metal/boss_battle_#2_metal_loop.wav", "Boss Battle #2 [Symphonic Metal]", "AntumDeluge", OGA + "boss-battle-2-symphonic-metal"),
}


def music(start, sad, climax, sad_at, climax_at, reprise_at, offsets=(0.0, 0.0, 0.0), gains=(0.0, -1.0, 1.5)):
    """-> (MUSIC dict for music_bed.py, MUSIC_CREDITS dict for zip_episode.py)."""
    keys = (start, sad, climax)
    mus = {role: {"file": TRACKS[k][0], "offset": o, "gain_db": g}
           for role, k, o, g in zip(("start", "sad", "climax"), keys, offsets, gains)}
    mus.update(sad_at=sad_at, climax_at=climax_at, reprise_at=reprise_at)
    cred = {role: {"title": TRACKS[k][1], "author": TRACKS[k][2], "url": TRACKS[k][3]}
            for role, k in zip(("start", "sad", "climax"), keys)}
    return mus, cred


def music_longform(sections, cold_open_drop=0.0):
    """Build multi-act long-form (MUSIC, MUSIC_CREDITS) from a list of section specs."""
    sec_out = []
    cred = {}
    for s in sections:
        k = s["key"]
        role = s["role"]
        sec_out.append({
            "role": role,
            "file": TRACKS[k][0],
            "at": s.get("at"),
            "offset": float(s.get("offset", 0.0)),
            "gain_db": float(s.get("gain_db", 0.0)),
            "xfade": float(s.get("xfade", 1.2)),
            "lead": float(s.get("lead", 0.25)),
            "silence_drop": float(s.get("silence_drop", 0.0)),
        })
        cred[role] = {"title": TRACKS[k][1], "author": TRACKS[k][2], "url": TRACKS[k][3], "license": "CC0 1.0 Universal"}
    cd_val = list(cold_open_drop) if isinstance(cold_open_drop, (list, tuple)) else float(cold_open_drop or 0.0)
    return {"sections": sec_out, "cold_open_drop": cd_val}, cred


