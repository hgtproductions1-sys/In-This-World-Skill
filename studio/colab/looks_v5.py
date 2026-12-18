
# --- v5 readability looks (appended): brighter fill so crisis/sanctum characters never sink into pure black ---
LOOKS["kr_crimson_severance_v5"] = dict(LOOKS["kr_crimson_severance"],
    exposure=0.42, lift=(0.026, 0.008, 0.018),
    haze=dict(color="#5a1d3e", start=40.0, scale=120.0, max=0.70),
    sun=dict(energy=4.3, elev=30.0, az=-44.0, color="#ff9a86", angle=2.6),
    ambient=dict(color="#a86a9a", strength=1.25),
)
LOOKS["kr_sovereign_gold_storm_v5"] = dict(LOOKS["kr_sovereign_gold_storm"],
    exposure=0.42, lift=(0.022, 0.018, 0.028),
    haze=dict(color="#2a3a66", start=46.0, scale=140.0, max=0.66),
    sun=dict(energy=4.1, elev=34.0, az=-38.0, color="#ffe9b4", angle=2.3),
    ambient=dict(color="#8a9ce4", strength=1.15),
)
LOOKS["kr_storm_night_v5"] = dict(LOOKS["kr_storm_night"],
    exposure=0.30, lift=(0.010, 0.016, 0.030),
    sun=dict(energy=3.6, elev=36.0, az=34.0, color="#c8e0ff", angle=2.4),
    ambient=dict(color="#6a82d4", strength=0.85),
)
# v5: the crisis + sanctum sets now render with the readable variants (only Ep26 uses these looks).
LOOKS["kr_crimson_severance"] = LOOKS["kr_crimson_severance_v5"]
LOOKS["kr_sovereign_gold_storm"] = LOOKS["kr_sovereign_gold_storm_v5"]
