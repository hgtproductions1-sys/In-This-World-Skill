#!/usr/bin/env python3
"""Turnkey Local-GPU / Multi-Engine Voice Builder for In-This-World episodes.

Supports:
  - `qwen3`      : Qwen/Qwen3-TTS-12Hz-1.7B-Base (fp16, sdpa — Turing/RTX safe, no flash_attention_2 required)
  - `chatterbox` : Local GPU ChatterboxTTS voice cloning
  - `kokoro`     : Delegates to studio `multi_voice._synth_kokoro`
  - `edge`       : Delegates to studio `multi_voice._synth_edge`
  - `elevenlabs` : Delegates to studio `multi_voice._synth_elevenlabs` (never logs API keys)

Reuses `multi_voice.clean_say()`, applies `faster-whisper` ASR verification (up to 3 retries
when similarity < `--min-sim`), splices CC BY 4.0 `huss_cc_0..2.wav` bursts when available,
inserts archetype pre-twist silence drops, and writes `vo.wav` + 1:1 word-exact `timings.json`.

All heavy ML/GPU imports are lazy so `--help` works on any machine.
"""
from __future__ import annotations

import argparse
import inspect
import json
import math
import os
import re
import subprocess
import sys
import time
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import multi_voice  # noqa: E402
import town_archetypes  # noqa: E402

SR = 24000
DEFAULT_TARGET_WPS = 3.4  # Calibrated from 23-ref rea-video forensics


def _find_studio_root() -> Path:
    env_studio = os.environ.get("ITW_STUDIO", "").strip()
    if env_studio and Path(env_studio).exists():
        return Path(env_studio).expanduser().resolve()
    if (HERE.parents[1] / "town-story-engine").exists():
        return HERE.parents[1]
    return HERE.parents[1]


def _find_engine_root(studio: Path) -> Path:
    for cand in (studio / "town-story-engine", studio / "engine_overlay" / "town-story-engine"):
        if cand.exists():
            return cand
    return studio / "town-story-engine"


def _find_sfx_dir(studio: Path) -> Path:
    engine = _find_engine_root(studio)
    for cand in (engine / "assets" / "sfx", studio / "assets" / "sfx"):
        if (cand / "huss_cc_0.wav").exists():
            return cand
    return engine / "assets" / "sfx"


def _norm_txt(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).strip()


def _to_16k(wav: Any, sr_in: int) -> Any:
    import numpy as np
    from scipy.signal import resample_poly

    arr = np.asarray(wav, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    if int(sr_in) == 16000:
        return arr
    g = math.gcd(int(sr_in), 16000)
    return resample_poly(arr, 16000 // g, int(sr_in) // g).astype(np.float32)


def _trim_silence(wav: Any, sr: int, thresh: float = 0.011, pad_s: float = 0.04) -> Any:
    import numpy as np

    arr = np.asarray(wav, dtype=np.float32)
    if len(arr) == 0:
        return arr
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(sr * pad_s)
    return arr[max(0, int(idx[0]) - pad) : min(len(arr), int(idx[-1]) + pad)]


def _resample_to_sr(wav: Any, sr_in: int, sr_out: int = SR) -> Any:
    import numpy as np
    from scipy.signal import resample_poly

    arr = np.asarray(wav, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    if int(sr_in) == int(sr_out):
        return arr
    g = math.gcd(int(sr_in), int(sr_out))
    return resample_poly(arr, int(sr_out) // g, int(sr_in) // g).astype(np.float32)


def _load_huss_burst(sfx_dir: Path, work_dir: Path) -> Any:
    import numpy as np
    import soundfile as sf

    parts = []
    for i in range(3):
        p = sfx_dir / f"huss_cc_{i}.wav"
        if p.exists():
            d, s = sf.read(str(p), dtype="float32")
            d = _resample_to_sr(d, int(s), SR)
            parts.append(_trim_silence(d, SR, thresh=0.015, pad_s=0.02))
            parts.append(np.zeros(int(SR * 0.055), dtype=np.float32))
    if not parts:
        return np.zeros(int(SR * 0.25), dtype=np.float32)
    out = np.concatenate(parts)
    pk = float(np.max(np.abs(out)) or 1.0)
    return (out / pk * 0.88).astype(np.float32)


def _pitch_shift_wav(in_wav: Path, out_wav: Path, semitones: float, speed: float = 1.0) -> None:
    r = 2.0 ** (semitones / 12.0)
    tempo = speed / r
    filt_parts = [f"asetrate={int(SR * r)}", f"aresample={SR}"]
    t = tempo
    while t > 2.0:
        filt_parts.append("atempo=2.0")
        t /= 2.0
    while t < 0.5:
        filt_parts.append("atempo=0.5")
        t /= 0.5
    filt_parts.append(f"atempo={t:.4f}")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", ",".join(filt_parts), "-ar", str(SR), "-ac", "1", str(out_wav)],
        check=True,
    )


def _get_twist_pause(archetype_key: str) -> float:
    try:
        arch = town_archetypes.get_archetype(archetype_key)
    except Exception:
        arch = {}
    for key in ("pre_twist_pause_s", "twist_pause_s", "pre_twist_silence_s", "silence_drop_s"):
        if key in arch:
            return float(arch[key])
    pacing = arch.get("pacing", {}) if isinstance(arch, dict) else {}
    if isinstance(pacing, dict):
        for key in ("pre_twist_pause_s", "twist_pause_s"):
            if key in pacing:
                return float(pacing[key])
    return 0.78


def _is_huss_line(text: str) -> bool:
    t = re.sub(r"[^a-z! ]+", " ", text.lower()).strip()
    return bool(t) and bool(re.fullmatch(r"(huss[! ]*)+", t))


def _load_spans(ep_dir: Path | None, script_path: Path | None, archetype_key: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    manifest_meta: dict[str, Any] = {}
    manifest_path = (ep_dir / "voice_manifest.json") if ep_dir else None
    if manifest_path and manifest_path.exists() and not script_path:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_meta = {k: v for k, v in data.items() if k != "spans"}
        raw_spans = data.get("spans", [])
        spans = []
        for idx, sp in enumerate(raw_spans):
            txt = str(sp.get("text") or sp.get("tts_text") or "").strip()
            spans.append({
                "idx": int(sp.get("idx", idx)),
                "kind": str(sp.get("kind", "huss" if _is_huss_line(txt) else "narrator")),
                "role": str(sp.get("role") or sp.get("speaker") or "narrator"),
                "text": txt,
                "tts_text": multi_voice.clean_say(txt),
                "pre_gap": float(sp.get("pre_gap", sp.get("pause_before_s", 0.0))),
                "post_gap": float(sp.get("post_gap", sp.get("pause_after_s", 0.14))),
            })
        return spans, manifest_meta

    if script_path is None:
        if ep_dir and (ep_dir / "script.txt").exists():
            script_path = ep_dir / "script.txt"
        else:
            raise SystemExit("No script found; pass --script <path> or --ep <num> containing script.txt / voice_manifest.json.")

    text = script_path.read_text(encoding="utf-8")
    twist_pause = _get_twist_pause(archetype_key)
    parsed = multi_voice.parse_script_spans(text, twist_pause_s=twist_pause)
    spans = []
    for sp in parsed:
        raw_txt = str(sp.get("raw_text", "")).strip()
        tts_txt = multi_voice.clean_say(sp.get("tts_text") or raw_txt)
        # Split inline Huss! Huss! Huss! burst to its own spliceable span when present
        huss_m = re.match(r"^(Huss!\s*(?:Huss!\s*)*)(.*)$", raw_txt, flags=re.IGNORECASE)
        if huss_m and huss_m.group(1).strip():
            spans.append({
                "idx": len(spans),
                "kind": "huss",
                "role": "huss",
                "text": huss_m.group(1).strip(),
                "tts_text": "",
                "pre_gap": float(sp.get("pause_before_s", 0.0)),
                "post_gap": 0.10,
            })
            rest = huss_m.group(2).strip()
            if rest:
                spans.append({
                    "idx": len(spans),
                    "kind": str(sp.get("kind", "narrator")),
                    "role": str(sp.get("speaker", "narrator")),
                    "text": rest,
                    "tts_text": multi_voice.clean_say(rest),
                    "pre_gap": 0.04,
                    "post_gap": float(sp.get("pause_after_s", 0.12)),
                })
            continue
        spans.append({
            "idx": len(spans),
            "kind": "huss" if _is_huss_line(raw_txt) else str(sp.get("kind", "narrator")),
            "role": str(sp.get("speaker", "narrator")),
            "text": raw_txt,
            "tts_text": tts_txt,
            "pre_gap": float(sp.get("pause_before_s", 0.0)),
            "post_gap": float(sp.get("pause_after_s", 0.12)),
        })
    return spans, manifest_meta


def _load_asr(model_name: str) -> Any:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit(
            f"faster-whisper is required for ASR verification and word alignment: pip install faster-whisper ({exc})"
        ) from exc
    return WhisperModel(model_name, device="cpu", compute_type="int8")


def _verify_sim(asr: Any, wav: Any, sr: int, expected_text: str) -> float:
    segs, _ = asr.transcribe(_to_16k(wav, sr), beam_size=1, vad_filter=False)
    hyp = " ".join(s.text for s in segs)
    return SequenceMatcher(None, _norm_txt(expected_text), _norm_txt(hyp)).ratio()


def _make_qwen3_synth(ref_wav: str, ref_text: str, device: str, work_dir: Path):
    try:
        import torch
        from qwen_tts import Qwen3TTSModel
    except ImportError as exc:
        raise SystemExit(
            "Qwen3-TTS engine requires `torch` and `qwen-tts`.\n"
            "Install with: pip install torch --index-url https://download.pytorch.org/whl/cu121 && pip install qwen-tts"
        ) from exc

    if not ref_wav or not Path(ref_wav).exists():
        raise SystemExit("--engine qwen3 requires an existing --ref-wav file (or ref_wav in voice_manifest.json).")

    print(f"[qwen3] Loading Qwen/Qwen3-TTS-12Hz-1.7B-Base on {device} (fp16, sdpa)...", flush=True)
    model = Qwen3TTSModel.from_pretrained(
        "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
        device_map=device,
        dtype=torch.float16,
        attn_implementation="sdpa",
    )
    gen_sig = inspect.signature(model.generate_voice_clone)
    prompt_sig = inspect.signature(model.create_voice_clone_prompt) if hasattr(model, "create_voice_clone_prompt") else None

    def _make_prompt(wav_path: str, txt: str):
        if prompt_sig is None:
            return None
        kw: dict[str, Any] = {"ref_audio": wav_path, "ref_text": txt}
        if "x_vector_only_mode" in prompt_sig.parameters:
            kw["x_vector_only_mode"] = False
        return model.create_voice_clone_prompt(**kw)

    role_shifts = {
        "narrator": (0.0, 1.04),
        "narrator_goopie": (0.0, 1.04),
        "hero_young": (1.1, 1.05),
        "ren": (1.1, 1.05),
        "rival_arrogant": (-1.5, 1.02),
        "king_authority": (-3.6, 0.94),
        "buddy_gruff": (-2.4, 0.94),
        "elder_warm": (-2.0, 0.94),
        "heroine": (3.8, 1.05),
        "system_ai": (0.6, 1.08),
    }
    prompts: dict[str, tuple[str, Any]] = {"narrator": (ref_wav, _make_prompt(ref_wav, ref_text))}

    def _get_prompt(role: str) -> tuple[str, Any]:
        if role in prompts:
            return prompts[role]
        semi, spd = role_shifts.get(role, (0.0, 1.0))
        if abs(semi) < 0.05 and abs(spd - 1.0) < 0.02:
            prompts[role] = prompts["narrator"]
            return prompts[role]
        rp = work_dir / f"ref_{role}.wav"
        _pitch_shift_wav(Path(ref_wav), rp, semi, speed=spd)
        prompts[role] = (str(rp), _make_prompt(str(rp), ref_text))
        return prompts[role]

    def _synth(idx: int, text: str, role: str, attempt: int) -> Any:
        import numpy as np

        torch.manual_seed(2800 + idx * 17 + attempt * 101)
        rp_path, rp_prompt = _get_prompt(role) if attempt < 2 else prompts["narrator"]
        kw: dict[str, Any] = {"text": text, "language": "English"}
        if rp_prompt is not None and "voice_clone_prompt" in gen_sig.parameters:
            kw["voice_clone_prompt"] = rp_prompt
        else:
            kw["ref_audio"] = rp_path
            kw["ref_text"] = ref_text
        if "temperature" in gen_sig.parameters:
            kw["temperature"] = 0.72 if attempt == 0 else 0.58
        if "top_p" in gen_sig.parameters:
            kw["top_p"] = 0.90
        wavs, sr_out = model.generate_voice_clone(**kw)
        return _resample_to_sr(np.asarray(wavs[0], dtype=np.float32), int(sr_out), SR)

    return _synth, "Qwen/Qwen3-TTS-12Hz-1.7B-Base"


def _make_chatterbox_synth(ref_wav: str, device: str):
    try:
        from chatterbox.tts import ChatterboxTTS
    except ImportError as exc:
        raise SystemExit(
            "Chatterbox engine requires `chatterbox-tts`.\n"
            "Install with: pip install chatterbox-tts"
        ) from exc

    print(f"[chatterbox] Loading ChatterboxTTS on {device}...", flush=True)
    model = ChatterboxTTS.from_pretrained(device=device)

    def _synth(_idx: int, text: str, _role: str, attempt: int) -> Any:
        import torch

        kw: dict[str, Any] = {"exaggeration": 0.55 if attempt == 0 else 0.45}
        if ref_wav and Path(ref_wav).exists():
            kw["audio_prompt_path"] = ref_wav
        torch.manual_seed(1400 + attempt * 53)
        wav = model.generate(text, **kw)
        arr = wav.squeeze(0).detach().cpu().numpy() if hasattr(wav, "detach") else wav
        return _resample_to_sr(arr, int(getattr(model, "sr", SR)), SR)

    return _synth, "ChatterboxTTS"


def _make_multi_voice_synth(engine: str, work_dir: Path):
    import soundfile as sf

    runners = {
        "kokoro": multi_voice._synth_kokoro,
        "edge": multi_voice._synth_edge,
        "elevenlabs": multi_voice._synth_elevenlabs,
    }
    fn = runners[engine]

    def _synth(idx: int, text: str, role: str, attempt: int) -> Any:
        tmp_wav = work_dir / f"_mv_{idx:04d}_{attempt}.wav"
        ok = fn(text, role, tmp_wav)
        if not ok or not tmp_wav.exists():
            raise RuntimeError(f"Engine '{engine}' returned no audio for span {idx}")
        data, sr_in = sf.read(str(tmp_wav), dtype="float32")
        tmp_wav.unlink(missing_ok=True)
        return _resample_to_sr(data, int(sr_in), SR)

    return _synth, f"multi_voice:{engine}"


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Turnkey local-GPU / multi-engine voice builder producing vo.wav + 1:1 word-exact timings.json."
    )
    ap.add_argument("--ep", default="", help="Episode number/dir under townvid/episodes/ (e.g. 028)")
    ap.add_argument("--script", default="", help="Path to script file (overrides ep_dir/script.txt)")
    ap.add_argument("--clip", default="", help="Output clip directory (writes vo.wav & timings.json)")
    ap.add_argument(
        "--archetype",
        default="kr_longform_sakuga",
        help="Archetype key from town_archetypes.py (default: kr_longform_sakuga)",
    )
    ap.add_argument(
        "--engine",
        default="qwen3",
        choices=("qwen3", "chatterbox", "kokoro", "edge", "elevenlabs"),
        help="TTS engine (default: qwen3)",
    )
    ap.add_argument("--ref-wav", default="", help="Reference speaker WAV prompt for voice cloning (qwen3/chatterbox)")
    ap.add_argument("--ref-text", default="", help="Transcript of --ref-wav (qwen3)")
    ap.add_argument("--device", default="cuda:0", help="Compute device for local GPU models (default: cuda:0)")
    ap.add_argument("--target-wps", type=float, default=DEFAULT_TARGET_WPS, help="Target speaking rate in words/sec (default: 3.4)")
    ap.add_argument("--asr-model", default="base.en", help="faster-whisper model name (default: base.en)")
    ap.add_argument("--min-sim", type=float, default=0.88, help="Minimum ASR similarity before retry (default: 0.88)")
    ap.add_argument("--redo", action="store_true", help="Ignore cached span WAVs and regenerate every line")
    return ap


def main() -> int:
    ap = build_arg_parser()
    args = ap.parse_args()

    t_start = time.time()
    studio = _find_studio_root()
    ep_dir: Path | None = None
    if args.ep:
        cand = Path(args.ep)
        ep_dir = cand if cand.is_dir() else (studio / "townvid" / "episodes" / args.ep)

    script_path = Path(args.script).expanduser().resolve() if args.script else None
    spans, manifest_meta = _load_spans(ep_dir, script_path, args.archetype)
    if not spans:
        raise SystemExit("No spans parsed from script/manifest.")

    if args.clip:
        out_dir = Path(args.clip).expanduser().resolve()
    elif ep_dir is not None:
        out_dir = ep_dir
    else:
        out_dir = Path.cwd() / "voice_out"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "voice_cache_local"
    cache_dir.mkdir(parents=True, exist_ok=True)

    ref_wav = args.ref_wav
    if not ref_wav and manifest_meta.get("ref_wav") and ep_dir is not None:
        cand_ref = ep_dir / str(manifest_meta["ref_wav"])
        if cand_ref.exists():
            ref_wav = str(cand_ref)
    ref_text = args.ref_text or str(manifest_meta.get("ref_text", ""))

    import numpy as np
    import soundfile as sf

    sfx_dir = _find_sfx_dir(studio)
    huss_wav = _load_huss_burst(sfx_dir, cache_dir)
    print(
        f"[voice] engine={args.engine} spans={len(spans)} archetype={args.archetype} "
        f"target_wps={args.target_wps:.2f} min_sim={args.min_sim:.2f} huss_dir={sfx_dir}",
        flush=True,
    )

    if args.engine == "qwen3":
        synth_fn, model_label = _make_qwen3_synth(ref_wav, ref_text, args.device, cache_dir)
    elif args.engine == "chatterbox":
        synth_fn, model_label = _make_chatterbox_synth(ref_wav, args.device)
    else:
        synth_fn, model_label = _make_multi_voice_synth(args.engine, cache_dir)

    asr = _load_asr(args.asr_model)

    chunks: list[np.ndarray] = []
    for sp in spans:
        pre_gap = float(sp.get("pre_gap", 0.0))
        if pre_gap > 0.0:
            chunks.append(np.zeros(int(SR * pre_gap), dtype=np.float32))

        idx = int(sp["idx"])
        role = str(sp.get("role", "narrator"))
        if sp.get("kind") == "huss":
            chunks.append(huss_wav.copy())
        else:
            say_text = str(sp.get("tts_text") or multi_voice.clean_say(sp.get("text", "")))
            if not say_text:
                continue
            cache_p = cache_dir / f"sp_{idx:03d}_{args.engine}_{role}.wav"
            wav_ok = None
            if not args.redo and cache_p.exists():
                d, _ = sf.read(str(cache_p), dtype="float32")
                if len(d) > int(SR * 0.15):
                    wav_ok = d

            if wav_ok is None:
                best_wav = None
                best_sim = -1.0
                for attempt in range(3):
                    try:
                        w = synth_fn(idx, say_text, role, attempt)
                        w = _trim_silence(w, SR, thresh=0.010, pad_s=0.04)
                        pk = float(np.max(np.abs(w)) or 1.0)
                        w = (w / pk * 0.85).astype(np.float32)
                        sim = _verify_sim(asr, w, SR, say_text)
                        if sim > best_sim:
                            best_sim = sim
                            best_wav = w
                        if sim >= args.min_sim:
                            break
                    except Exception as exc:
                        print(f"[voice] warn sp_{idx:03d} attempt {attempt + 1}/3: {exc}", flush=True)
                wav_ok = best_wav if (best_wav is not None and len(best_wav) > int(SR * 0.15)) else np.zeros(int(SR * 0.4), dtype=np.float32)
                sf.write(str(cache_p), wav_ok, SR)
                if idx % 8 == 0 or best_sim < args.min_sim:
                    print(f"[voice] sp_{idx:03d} ({role}) sim={best_sim:.2f} dur={len(wav_ok)/SR:.2f}s | {say_text[:52]}", flush=True)
            chunks.append(wav_ok)

        post_gap = float(sp.get("post_gap", 0.12))
        if post_gap > 0.0:
            chunks.append(np.zeros(int(SR * post_gap), dtype=np.float32))

    raw_vo = np.concatenate(chunks) if chunks else np.zeros(SR, dtype=np.float32)
    raw_path = cache_dir / "vo_raw.wav"
    sf.write(str(raw_path), raw_vo, SR)

    total_words = sum(len(str(s.get("text", "")).split()) for s in spans)
    raw_dur = len(raw_vo) / SR
    raw_wps = total_words / max(raw_dur, 0.1)
    target_dur = total_words / max(args.target_wps, 0.5)
    tempo = max(0.88, min(1.24, raw_dur / max(target_dur, 0.5)))

    out_vo = out_dir / "vo.wav"
    af = f"atempo={tempo:.4f},highpass=f=75,acompressor=threshold=-18dB:ratio=2.8:attack=8:release=110:makeup=2.5dB,alimiter=limit=0.92"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw_path), "-af", af, "-ar", "48000", "-ac", "1", str(out_vo)],
        check=True,
    )
    vo_info = sf.info(str(out_vo))
    final_dur = float(vo_info.duration)
    final_wpm = total_words / max(final_dur / 60.0, 0.05)

    vo_arr, vo_sr = sf.read(str(out_vo), dtype="float32")
    segs, _ = asr.transcribe(_to_16k(vo_arr, int(vo_sr)), word_timestamps=True, beam_size=2, vad_filter=False)
    words_out: list[str] = []
    times_out: list[list[float]] = []
    for seg in segs:
        for w in (seg.words or []):
            wt = w.word.strip()
            if not wt:
                continue
            words_out.append(wt)
            times_out.append([round(float(w.start), 3), round(float(w.end), 3)])

    out_timings = out_dir / "timings.json"
    timings = {
        "duration": round(final_dur, 3),
        "model": model_label,
        "engine": args.engine,
        "archetype": args.archetype,
        "tempo": round(tempo, 4),
        "target_wps": round(args.target_wps, 2),
        "raw_wps": round(raw_wps, 2),
        "wpm": round(final_wpm, 1),
        "words": words_out,
        "times": times_out,
    }
    out_timings.write_text(json.dumps(timings), encoding="utf-8")
    print(
        f"[voice] DONE out={out_vo} dur={final_dur:.2f}s tempo={tempo:.3f}x "
        f"wpm={final_wpm:.1f} words={len(words_out)} elapsed={time.time() - t_start:.1f}s",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
