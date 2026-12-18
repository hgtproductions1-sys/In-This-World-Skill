"""lip_sync: Syllable-Aligned + Audio-Waveform-Gated R6 Lip-Sync, Facial Emotion & Natural Eye Blinks.

Drives per-frame 1024x1024 RGBA face decal swapping (`Actor.face_keys`) without cluttering action timelines:
  1. Preserves & normalizes base emotional expressions across `[0.0, dur]` with 1-frame pre-reaction anticipation
     (`STYLE.md` §8.2) before sudden `shock` / `terror` / `pain` expressions.
  2. Parses quoted speech `"..."` and martial shouts (`Huss!`) aligned to exact word timestamps (`_wspans`),
     attributing dialogue to the true on-screen speaker while keeping `[SYSTEM]` hologram beats non-human.
  3. Maps syllables (`m/b/p -> _talk_m`, `o/u/w -> _talk_o`, `e/i/y -> _talk_e`, `a -> _talk_a`) and gates open
     visemes against the actual `vo.wav` 24 Hz RMS envelope so mouths close immediately during pauses/breaths.
  4. Inserts natural 2-frame `<emo>_blink` intervals every 2.9–4.3s when eyes are open and calm/attentive.
"""
from __future__ import annotations

import math
import os
import re
import wave
from pathlib import Path

import numpy as np

ENGINE_ROOT = Path(__file__).resolve().parents[2]
FACES_DIR = ENGINE_ROOT / "assets" / "generated" / "faces"

SUPPORTED_EMOS = {
    "neutral", "determined", "angry", "furious", "grit", "smug", "grin",
    "happy", "joy", "sad", "worried", "pain", "shock", "terror",
    "teary", "cry", "evil", "awe",
}

EMO_ALIAS = {
    "love": "awe",
    "blushing": "happy",
    "sob": "cry",
    "scream": "furious",
    "sus": "smug",
    "talk": "neutral",
    "dizzy": "pain",
    "sleep": "sleep",
    "blank": "blank",
}

SPEAKER_ROLE_MAP = {
    "hero": "seo_jin",
    "heroine": "seo_yeon",
    "rival": "tae_min",
    "mentor": "kang",
    "villain": "vaelkor",
    "ally": "jin_woo",
    "mage_ally": "yu_na",
}

CHAR_DEFAULT_EMO = {
    "seo_jin": "determined",
    "seo_yeon": "neutral",
    "tae_min": "smug",
    "kang": "determined",
    "jin_woo": "determined",
    "yu_na": "neutral",
    "vaelkor": "evil",
    "kaelos": "evil",
    "abyss_g": "evil",
    "van_a": "determined",
    "van_b": "determined",
    "hunt_a": "determined",
    "hunt_b": "neutral",
    "hunt_c": "neutral",
    "cadet_a": "neutral",
    "cadet_b": "neutral",
}

_WAV_ENV_CACHE: dict[str, tuple[np.ndarray, float]] = {}
_FACE_EXISTS_CACHE: dict[str, bool] = {}


def _face_exists(name: str) -> bool:
    if name not in _FACE_EXISTS_CACHE:
        _FACE_EXISTS_CACHE[name] = (FACES_DIR / f"{name}.png").exists()
    return _FACE_EXISTS_CACHE[name]


def normalize_emo(raw: str | None, fallback: str = "neutral") -> str:
    if not raw:
        return fallback
    r = str(raw).strip().lower()
    for suf in ("_talk_a", "_talk_o", "_talk_e", "_talk_m", "_blink"):
        if r.endswith(suf):
            r = r[: -len(suf)]
            break
    if r in SUPPORTED_EMOS:
        return r
    if r in EMO_ALIAS:
        mapped = EMO_ALIAS[r]
        if _face_exists(mapped):
            return mapped
    return fallback if _face_exists(fallback) else "neutral"


def resolve_viseme_decal(emo: str, vis: str) -> str:
    """Return existing decal name `<emo>_talk_<vis>`, or `<emo>_blink`, or `<emo>`."""
    e = normalize_emo(emo)
    if vis == "closed":
        return e if _face_exists(e) else "neutral"
    if vis == "blink":
        cand = f"{e}_blink"
        return cand if _face_exists(cand) else ("neutral_blink" if _face_exists("neutral_blink") else e)
    cand = f"{e}_talk_{vis}"
    if _face_exists(cand):
        return cand
    fb = f"neutral_talk_{vis}"
    return fb if _face_exists(fb) else e


def _get_vo_rms_envelope(clip_dir: str, hop_fps: int = 24) -> tuple[np.ndarray, float]:
    """Compute smoothed RMS energy per `1/hop_fps` bin normalized against speech 95th percentile."""
    key = f"{clip_dir}@{hop_fps}"
    if key in _WAV_ENV_CACHE:
        return _WAV_ENV_CACHE[key]
    wav_path = os.path.join(clip_dir, "audio", "vo.wav")
    if not os.path.exists(wav_path):
        arr = np.ones(1, dtype=np.float32)
        _WAV_ENV_CACHE[key] = (arr, float(hop_fps))
        return arr, float(hop_fps)

    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        pcm = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        pcm = np.frombuffer(raw, dtype=np.uint8).astype(np.float32) / 128.0 - 1.0
    if nch > 1:
        pcm = pcm.reshape(-1, nch).mean(axis=1)

    step = max(1, int(round(sr / float(hop_fps))))
    n_bins = max(1, len(pcm) // step)
    trimmed = pcm[: n_bins * step].reshape(n_bins, step)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1) + 1e-12)
    nonzero = rms[rms > 0.004]
    ref = float(np.percentile(nonzero, 92)) if len(nonzero) > 10 else 0.12
    norm_rms = np.clip(rms / max(ref, 1e-4), 0.0, 1.5).astype(np.float32)
    _WAV_ENV_CACHE[key] = (norm_rms, float(hop_fps))
    return norm_rms, float(hop_fps)


def _sample_rms(env: np.ndarray, hop_fps: float, t_abs: float) -> float:
    if len(env) <= 1:
        return 0.65
    idx = int(round(t_abs * hop_fps))
    idx = max(0, min(len(env) - 1, idx))
    return float(env[idx])


def _syllable_visemes(word_raw: str) -> list[str]:
    """Break a word into ordered vowel/bilabial mouth viseme codes (`a`, `o`, `e`, `m`)."""
    w = re.sub(r"[^a-zA-Z0-9']+", "", word_raw.lower())
    if not w:
        return ["a"]
    if w.startswith("huss"):
        return ["a", "e"]
    # Numbers read cleanly as alternating syllables
    if w.isdigit():
        return ["e", "o"] if len(w) <= 2 else ["a", "o", "e"]

    out: list[str] = []
    if w[0] in ("m", "b", "p"):
        out.append("m")

    clusters = re.findall(r"[aeiouy]+", w)
    if not clusters:
        return ["e", "a"] if len(w) > 2 else ["a"]

    for idx_c, cl in enumerate(clusters[:4]):
        if any(ch in cl for ch in ("o", "u")):
            v = "o"
        elif cl in ("aw", "au", "oo", "ou"):
            v = "o"
        elif any(ch in cl for ch in ("a",)) and not cl.startswith(("e", "i")):
            v = "a"
        elif any(ch in cl for ch in ("e", "i", "y")):
            v = "e"
        else:
            v = "a"
        out.append(v)
        # Insert brief bilabial closure between distinct syllables if m/b/p sits right after this cluster
        pos = w.find(cl) + len(cl)
        if idx_c < len(clusters) - 1 and pos < len(w) and w[pos] in ("m", "b", "p"):
            out.append("m")

    if w[-1] in ("m", "b", "p") and out[-1] != "m":
        out.append("m")
    return out[:5]


def _extract_dialogue_spans(b: dict, actors: dict, dur: float) -> dict[str, list[tuple[float, float, str, str]]]:
    """Return {actor_name: [(t0_rel, t1_rel, word_text, forced_emo_or_empty), ...]} for spoken mouth movement."""
    out: dict[str, list[tuple[float, float, str, str]]] = {}
    wspans = b.get("_wspans") or []
    if not wspans:
        return out

    # Explicit per-word spans override auto quote inference if provided in build_ep26.py
    if b.get("dialogue_spans"):
        for sp in b["dialogue_spans"]:
            who = sp.get("who")
            if who not in actors:
                continue
            w0 = max(0, int(sp.get("w0", 0)))
            w1 = min(len(wspans) - 1, int(sp.get("w1", w0)))
            f_emo = str(sp.get("emo", ""))
            for wi in range(w0, w1 + 1):
                wtxt, ts, te = wspans[wi]
                out.setdefault(who, []).append((ts, max(ts + 0.08, te), wtxt, f_emo))

    spk_role = str(b.get("speaker") or "").lower()
    if spk_role != "system":
        who_quote = b.get("dialogue_actor")
        if not who_quote or who_quote not in actors:
            cand = SPEAKER_ROLE_MAP.get(spk_role)
            if cand and cand in actors:
                who_quote = cand
            elif b.get("focus") in actors:
                who_quote = b["focus"]
            else:
                who_quote = "seo_jin" if "seo_jin" in actors else next(iter(actors.keys()))

        in_quote = False
        explicit_words = {(wi) for sp in (b.get("dialogue_spans") or []) for wi in range(int(sp.get("w0", 0)), int(sp.get("w1", 0)) + 1)}
        for wi, (wtxt, ts, te) in enumerate(wspans):
            if wi in explicit_words:
                continue
            starts_q = '"' in wtxt and (not in_quote or wtxt.startswith('"'))
            ends_q = wtxt.count('"') >= 2 or (in_quote and wtxt.endswith(('"', '",', '".', '"!', '"?')))
            cleaned = wtxt.strip('".,!?;:')
            if starts_q:
                in_quote = True
            if in_quote and cleaned:
                # Never lip-sync human mouth on [SYSTEM] text if quoted inside another beat
                if not cleaned.startswith("[SYSTEM"):
                    out.setdefault(who_quote, []).append((ts, max(ts + 0.08, te), cleaned, ""))
            if ends_q or (in_quote and wtxt.endswith('"')):
                in_quote = False

    # Martial battle breaths ("Huss!" / "Huss!!") belong to hero only when NOT inside another actor's quoted dialogue
    hero_nm = "seo_jin" if "seo_jin" in actors else b.get("focus")
    if hero_nm in actors:
        existing_times = [x[0] for lst in out.values() for x in lst]
        for wtxt, ts, te in wspans:
            if "huss" in wtxt.lower():
                if not any(abs(ts - et) < 0.08 for et in existing_times):
                    out.setdefault(hero_nm, []).append((ts, min(dur - 0.02, ts + max(0.16, te - ts + 0.04)), "huss", "furious"))

    for who in out:
        out[who].sort(key=lambda x: x[0])
    return out


def _base_emo_at(timeline: list[tuple[float, str]], t: float, default_emo: str) -> str:
    cur = default_emo
    for tt, em in timeline:
        if tt <= t + 1e-6:
            cur = em
        else:
            break
    return cur


def _has_activity_near(a, t: float, pad: float = 0.14) -> bool:
    for ev in getattr(a, "events", []):
        if ev.get("name") in ("impact", "hit", "land") and abs(float(ev["t"]) - t) <= pad:
            return True
    return False


def drive_beat_faces_and_lips(
    S,
    plan,
    beat_idx: int,
    b: dict,
    actors: dict,
    T0: float,
    dur: float,
    fps: int = 24,
) -> None:
    """Populate clean per-frame emotions, 1-frame anticipations, 4-viseme audio-gated lip-sync & blinks."""
    if not actors:
        return
    env, env_fps = _get_vo_rms_envelope(plan.clip, hop_fps=24)
    talk_map = _extract_dialogue_spans(b, actors, dur)
    beat_emos = b.get("emotions") or {}
    dt = 1.0 / float(max(10, fps))
    antic_dt = max(1.0 / 24.0, dt)

    for idx_a, (name, a) in enumerate(actors.items()):
        # Character mood default (shifted to worried during crisis for gentle allies)
        is_crisis_beat = b.get("mode") == "crisis" or any(k in b.get("text", "").lower() for k in ("severance", "shattered", "fractured", "bleeding", "crying"))
        def_emo = CHAR_DEFAULT_EMO.get(name, "neutral")
        if is_crisis_beat and name in ("seo_yeon", "yu_na", "cadet_a", "cadet_b"):
            def_emo = "worried"
        if beat_idx >= 57 and name in ("seo_yeon", "yu_na", "jin_woo", "van_a", "van_b", "cadet_a", "cadet_b"):
            def_emo = "happy"

        # 1. Build clean base emotion timeline preserving explicit action & beat expressions
        raw_fk = list(getattr(a, "face_keys", []) or [])
        base_tl: list[tuple[float, str]] = []
        spec = beat_emos.get(name)
        if isinstance(spec, str):
            def_emo = normalize_emo(spec, def_emo)
            base_tl.append((0.0, def_emo))
        elif isinstance(spec, list):
            for ent in spec:
                if isinstance(ent, (list, tuple)) and len(ent) >= 2:
                    t_e = float(plan.p["beats"][beat_idx].get("_wt", [T0])[0]) if isinstance(ent[0], str) else float(ent[0])
                    if isinstance(ent[0], str) and ent[0].startswith("w"):
                        m = re.match(r"w(\d+)([+-][\d.]+)?", ent[0])
                        if m:
                            wi = min(int(m.group(1)), len(b.get("_wt", [])) - 1)
                            t_e = max(0.0, b["_wt"][wi] - T0 + (float(m.group(2)) if m.group(2) else 0.0))
                    base_tl.append((max(0.0, float(t_e)), normalize_emo(ent[1], def_emo)))
                elif isinstance(ent, dict):
                    base_tl.append((max(0.0, float(ent.get("t", 0.0))), normalize_emo(ent.get("face"), def_emo)))
        else:
            base_tl.append((0.0, def_emo))

        for tf, fn in raw_fk:
            base_tl.append((max(0.0, float(tf)), normalize_emo(fn, def_emo)))
        base_tl.sort(key=lambda x: x[0])

        # Deduplicate close keyframes, keeping the latest change at any timestamp
        clean_tl: list[tuple[float, str]] = []
        for tf, em in base_tl:
            if clean_tl and abs(tf - clean_tl[-1][0]) < 0.025:
                clean_tl[-1] = (tf, em)
            elif not clean_tl or clean_tl[-1][1] != em:
                clean_tl.append((tf, em))

        # Insert 1-frame pre-reaction anticipation (STYLE.md §8.2) before intense emotional jumps
        antic_marks: list[tuple[float, str]] = []
        for k in range(1, len(clean_tl)):
            t_cur, em_cur = clean_tl[k]
            em_prev = clean_tl[k - 1][1]
            if t_cur >= antic_dt * 1.2 and em_cur in ("shock", "terror", "pain", "furious") and em_prev not in ("shock", "terror", "pain", "furious"):
                pre_face = "worried" if em_cur in ("terror", "pain") else "determined"
                if _face_exists(pre_face) and pre_face != em_prev:
                    antic_marks.append((max(0.0, t_cur - antic_dt), pre_face))
        for ta_f, em_a in antic_marks:
            clean_tl.append((ta_f, em_a))
        clean_tl.sort(key=lambda x: x[0])

        # 2. Compute natural blink windows every 2.9–4.3s when actor isn't shocked/sleeping/mid-impact/mid-talk
        talk_spans = talk_map.get(name, [])
        seed = sum(ord(c) for c in name) + beat_idx * 17 + idx_a * 31
        period = 2.9 + (seed % 15) * 0.095
        t_b = 0.65 + (seed % 19) * 0.11
        blink_windows: list[tuple[float, float]] = []
        while t_b < dur - 0.25:
            em_b = _base_emo_at(clean_tl, t_b, def_emo)
            in_speech = any((s0 - 0.10) <= t_b <= (s1 + 0.08) for s0, s1, _, _ in talk_spans)
            no_blink_emo = em_b in ("shock", "terror", "pain", "joy", "sleep", "blank")
            if not in_speech and not no_blink_emo and not _has_activity_near(a, t_b, 0.18):
                blink_windows.append((t_b, t_b + 0.088))
            t_b += period

        # 3. Evaluate exact frame-by-frame face decal stream over `[0.0 .. dur]`
        n_fr = max(1, int(round(dur * fps)))
        out_keys: list[tuple[float, str]] = []
        prev_face = None

        # Precompute syllable viseme segments inside each spoken word
        syll_segs: list[tuple[float, float, str, str]] = []
        for s0, s1, wtxt, f_emo in talk_spans:
            vs = _syllable_visemes(wtxt)
            w_dur = max(0.08, s1 - s0)
            seg_dt = w_dur / float(len(vs))
            for vk, vcode in enumerate(vs):
                syll_segs.append((s0 + vk * seg_dt, s0 + (vk + 1) * seg_dt, vcode, f_emo))

        si_ptr = 0
        for fi in range(n_fr):
            t_rel = fi / float(fps)
            base_em = _base_emo_at(clean_tl, t_rel, def_emo)

            # Check blink
            is_blink = any(bw0 <= t_rel <= bw1 for bw0, bw1 in blink_windows)
            if is_blink:
                desired = resolve_viseme_decal(base_em, "blink")
            else:
                while si_ptr < len(syll_segs) and syll_segs[si_ptr][1] <= t_rel:
                    si_ptr += 1
                active_seg = None
                if si_ptr < len(syll_segs):
                    ss0, ss1, vc, fe = syll_segs[si_ptr]
                    if ss0 - 0.015 <= t_rel <= ss1 + 0.015:
                        active_seg = (vc, fe)

                if active_seg is not None:
                    vc, fe = active_seg
                    talk_em = fe or base_em
                    # Sample actual vo.wav vocal energy at global audio time so silent breaths close lips cleanly!
                    rms = _sample_rms(env, env_fps, T0 + t_rel)
                    if rms < 0.095 and talk_em not in ("furious",):
                        desired = resolve_viseme_decal(talk_em, "closed")
                    else:
                        desired = resolve_viseme_decal(talk_em, vc)
                else:
                    desired = resolve_viseme_decal(base_em, "closed")

            if desired != prev_face:
                out_keys.append((round(t_rel, 5), desired))
                prev_face = desired

        if not out_keys:
            out_keys = [(0.0, resolve_viseme_decal(def_emo, "closed"))]
        a.face_keys = out_keys
