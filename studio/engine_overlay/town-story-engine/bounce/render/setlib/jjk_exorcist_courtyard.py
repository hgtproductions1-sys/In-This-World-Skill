"""jjk_exorcist_courtyard: Kyoto Crimson Exorcist Academy courtyard (open +Y fourth wall)."""
import math

import proplib as PL
import sets_school as K
import world_vista as WV
from sets import Batch, _noise_mat, emit_mat, mat, occluder, point


def build(rng, lk):
    is_dawn = "dawn" in lk.get("name", "")
    WV.build_world_vista(rng, lk, theme="citadel", clear_rx=34.0, clear_ry=26.0)

    wet_rough = 0.30 if is_dawn else 0.18
    slate = _noise_mat("jec_slate", "#343e52" if not is_dawn else "#8c92a2",
                       "#49566e" if not is_dawn else "#b4bcc8", scale=22.0, rough=wet_rough, bump=0.07)
    obsidian = _noise_mat("jec_obs", "#1a2232", "#28324a", scale=24.0, rough=wet_rough * 0.9, bump=0.06)
    crimson_wood = mat("jec_cwood", "#8a2224", 0.45, emit=0.06)
    gold = mat("jec_gold", "#eab308", 0.24, emit=0.35)
    rune_cyan = emit_mat("jec_rcyan", "#38bdf8", 3.6)
    rune_red = emit_mat("jec_rred", "#ff1e42", 3.8)
    lantern_glow = emit_mat("jec_lglow", "#ffb347", 1.65)

    B = Batch("jec_courtyard")
    # Wet slate flagstones (-32..+32 x -24..+20) + open +Y camera zone
    B.box((0.0, -2.0, 0.01), (64.0, 44.0, 0.08), slate)
    B.cone((0.0, -1.5, 0.05), 16.0, 16.0, 0.06, obsidian, sides=40)
    B.cone((0.0, -1.5, 0.09), 11.8, 11.8, 0.04, slate, sides=40)

    # Flush glowing ward rings (z = 0.12 so camera never gets obstructed)
    for i in range(16):
        a = 2.0 * math.pi * i / 16.0
        B.box((10.8 * math.cos(a), -1.5 + 10.8 * math.sin(a), 0.12), (1.30, 0.28, 0.025),
              rune_cyan if i % 2 == 0 else rune_red, yaw=math.degrees(a) + 90.0)

    # Rear Dojo Facade & Veranda at y = -13.5..-18.5
    B.box((0.0, -16.8, 0.65), (36.0, 7.6, 1.3), slate)
    B.box((0.0, -18.8, 5.2), (32.0, 3.6, 8.2), obsidian)
    B.box((0.0, -18.2, 9.6), (36.5, 6.8, 0.8), crimson_wood)
    B.box((0.0, -18.5, 11.2), (28.0, 5.2, 2.4), obsidian)
    B.box((0.0, -18.5, 12.7), (30.5, 5.8, 0.65), crimson_wood)
    B.box((0.0, -18.5, 13.9), (19.0, 4.0, 1.8), obsidian)
    # Recessed wooden sliding panels & crimson trim beams on rear dojo
    for sx in (-10.0, -5.0, 0.0, 5.0, 10.0):
        B.box((sx, -16.95, 4.6), (0.65, 0.55, 6.8), crimson_wood)
        if sx != 0.0:
            B.box((sx + 2.5 if sx < 0 else sx - 2.5, -17.0, 4.4), (3.4, 0.15, 4.6), lantern_glow if abs(sx) == 5.0 else mat("jec_shoji", "#dbe4f2", 0.55, emit=0.45))

    # Central Talisman Seal Vault Dais matching SURFACES["jjk_exorcist_courtyard"]["seal_vault_dais"]
    AL = Batch("jec_vault_dais")
    AL.box((0.0, -6.3, 1.25), (4.6, 2.4, 2.50), obsidian)
    AL.box((0.0, -6.3, 2.66), (5.2, 2.7, 0.28), slate)
    AL.box((0.0, -5.02, 1.45), (3.0, 0.14, 1.45), rune_red if not is_dawn else gold)
    occluder(AL.build())

    B.build()

    # Flanking Kyoto boundary walls kept strictly to sides |x| >= 18 & rear y <= -13 (open +Y fourth wall!)
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall.glb", (sx * 21.5, -13.0, 0.2), yaw=sx * -18, scale=9.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 21.5, -19.5, 0.4), yaw=0, scale=11.5)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/weaponRack.gltf.glb", (sx * 14.5, -11.8, 0.1), yaw=0, scale=2.3, occ=True)

    # Row of custom Stone Toro Lanterns & Floating Ofuda Pillars (outside central +Y sightline)
    for sx in (-1, 1):
        for lx, ly in ((sx * 8.8, -11.2), (sx * 13.8, -4.5), (sx * 14.8, 4.5)):
            lt = PL.build("stone_toro_lantern")
            lt.location = (lx, ly, 0.08)
            lt.scale = (1.15, 1.15, 1.15)
            point((lx, ly, 3.0), "#ffb347", 170.0, 1.1, shadow=False)
        op = PL.build("floating_ofuda_pillar")
        op.location = (sx * 11.2, -9.8, 0.08)
        op.scale = (1.10, 1.10, 1.10)

    # Signature Vermilion Torii Gate framing the rear dojo entrance
    tg = PL.build("vermilion_torii_gate")
    tg.location = (0.0, -12.6, 0.12)
    tg.scale = (1.28, 1.28, 1.28)

    # Extruded Academy Crest Sign
    K.text("CRIMSON ACADEMY", (0.0, -16.2, 8.8), 1.05, "#ff4d6d" if not is_dawn else "#fde047", emit=2.9)
    point((0.0, -11.0, 9.5), "#93c5fd" if not is_dawn else "#ffd9a8", 520.0, 1.8, shadow=False)

    # Stone benches matching SEATS
    for bx in (-14.0, 14.0):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (bx, 2.0, 0.08), yaw=0, scale=2.3, occ=True)
