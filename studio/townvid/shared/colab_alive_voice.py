#!/usr/bin/env python3
"""Colab 350M Chatterbox-Turbo + Multi-Character Alive Human Voice Pipeline (Ep26 v2 Viral Benchmark).

    /path/to/.venv/bin/python colab_alive_voice.py --ep 026 --session colab_w1

Architecture:
  1. Authentic 286-BPM Boxer-Exhale 'HUSS!' Injection:
     - Leading/trailing standalone "Huss!" / "Huss!!" tokens are NEVER spoken slowly by TTS.
     - Instead, the acoustically matched 286-BPM Klatt formant+sibilant `huss_jab_0..2.wav` bursts
       are injected directly with exact millisecond word timestamps (`w0, w1, w2` = 0.03s, 0.24s, 0.45s),
       followed in Beat 0 by a razor-sharp 0.14s cold-open silence drop before "In this world..." slams in!
  2. Larger Open-Source Emotional Human Voice Model on Google Colab (`resemble-ai/chatterbox` MIT 350M
     `ChatterboxTurboTTS` 1-step flow-matching + GPT-2 medium prosody with paralinguistic tags `[sigh]`, `[chuckle]`):
     - Synthesizes all Cold-Open Hook lines (Beats 0-3) and all 8-character dramatic quoted dialogue &
       `[SYSTEM]` announcements on `colab_w1`, cloning 6 distinct speaker reference prompts (`prepare_conditionals`
       cached once per speaker for ~2x faster generation).
  3. Timbre-Matched Conversational Neural Storytelling (`en-US-AndrewMultilingualNeural`) for narrative bridge
     prose with dynamic per-act emotional prosody, subtle human inhalation breaths in vulnerable beats, warm
     broadcast condenser EQ/compression (ZERO `asetrate` chipmunk pitch-warp), and exact word alignment.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
SFX_DIR = ENGINE / "assets" / "sfx"
COLAB_BIN = Path.home() / ".local" / "bin" / "colab"
SR = 24000

# Speaker reference voices (cloned by ChatterboxTurboTTS on Colab & matched by narrator prose)
ROLE_EDGE_VOICE = {
    "narrator": ("en-US-AndrewMultilingualNeural", "+0Hz", "+6%"),
    "hero": ("en-US-AndrewMultilingualNeural", "+1Hz", "+6%"),
    "heroine": ("en-US-AvaMultilingualNeural", "+3Hz", "+2%"),
    "rival": ("en-US-EricNeural", "+3Hz", "+8%"),
    "mentor": ("en-US-GuyNeural", "-5Hz", "-2%"),
    "ally": ("en-US-BrianMultilingualNeural", "+2Hz", "+6%"),
    "mage_ally": ("en-US-AriaNeural", "+3Hz", "+4%"),
    "villain": ("en-US-ChristopherNeural", "-8Hz", "-6%"),
    "system": ("en-US-JennyNeural", "+2Hz", "+4%"),
}

REF_PROMPT_TEXT = {
    "hero": "In this world, every single swing of my iron blade was forged by my own two hands! Even when the storm rages across the mountains, I will never back down from this fight!",
    "heroine": "I counted every single night through the rain, Seo-Jin, and I know how hard you fought to protect us all. Please stay alive until the sunrise returns to our city.",
    "rival": "Out of my way, rookie! One borrowed god-skill from my celestial sponsor hits a thousand times harder than a million pathetic mortal swings in the mud!",
    "mentor": "Shield wall hold the northern fortress bridge! Vanguard knights and guild masters, stand firm together and unleash every drop of firepower right now!",
    "villain": "Puppets borrowing fragile starlight from distant gods... watch closely as my crimson authority severs every last string and crushes your fortress to dust.",
    "system": "System Alert! Hidden piece condition achieved. All limiters released as a new self-forged authority awakens: Mortal Sword Sovereign!",
}

# Dynamic natural human storytelling cadence per act (never chipmunk-rushed)
ACT_PROSODY = {
    # act_name: (rate_pct, pitch_hz, inter_beat_gap_s, intra_span_gap_s)
    "hook": (11, 2, 0.16, 0.09),
    "world": (8, 1, 0.22, 0.11),
    "crisis": (13, 3, 0.17, 0.09),
    "low": (-1, -2, 0.30, 0.15),
    "climax": (15, 4, 0.16, 0.09),
    "ending": (6, 1, 0.25, 0.13),
}


def load_mono_24k(path: Path) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim_speech(a: np.ndarray, sr: int = SR, thresh: float = 0.007) -> np.ndarray:
    nz = np.where(np.abs(a) > thresh)[0]
    if not len(nz):
        return a
    i0 = max(0, int(nz[0]) - int(0.018 * sr))
    i1 = min(len(a), int(nz[-1]) + int(0.045 * sr))
    out = a[i0:i1].copy()
    f = min(int(0.010 * sr), len(out) // 4)
    if f > 2:
        out[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
        out[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    return out


def rms_match(a: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    act = a[np.abs(a) > 0.01]
    if len(act) < 64:
        return a
    cur = float(np.sqrt(np.mean(act.astype(np.float64) ** 2)) + 1e-9)
    g = np.clip(target_rms / cur, 0.45, 2.4)
    return np.clip(a * g, -0.96, 0.96).astype(np.float32)


def make_soft_breath(sr: int = SR, dur: float = 0.12, gain: float = 0.026, seed: int = 7) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float32) / sr
    rng = np.random.RandomState(seed)
    noise = rng.randn(n).astype(np.float32)
    k_lo = np.ones(42, dtype=np.float32) / 42.0
    k_hi = np.ones(9, dtype=np.float32) / 9.0
    tract = np.convolve(noise - np.convolve(noise, k_lo, mode="same"), k_hi, mode="same")
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.6
    return (tract * env * gain).astype(np.float32)


def extract_huss_affixes(tokens: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Split standalone leading/trailing 'Huss!'/'Huss!!' tokens away from spoken words."""
    def is_huss(tok: str) -> bool:
        return bool(re.fullmatch(r'["\u201c]?huss!+["\u201d]?', tok.strip(), flags=re.IGNORECASE))

    i0 = 0
    while i0 < len(tokens) and is_huss(tokens[i0]):
        i0 += 1
    i1 = len(tokens)
    while i1 > i0 and is_huss(tokens[i1 - 1]):
        i1 -= 1
    return tokens[:i0], tokens[i0:i1], tokens[i1:]


def build_huss_burst_seq(
    count: int, huss_jabs: list[np.ndarray], cold_open: bool = False
) -> tuple[np.ndarray, list[tuple[float, float]]]:
    """Build rapid 286-BPM (0.21s spacing) authentic 'HUSS!' burst audio + exact (start, end) word times."""
    step_s = 0.21
    lead_pad_s = 0.03
    tail_hold_s = 0.15 if cold_open else 0.07
    last_jab = huss_jabs[min(count - 1, len(huss_jabs) - 1)]
    total_s = lead_pad_s + (count - 1) * step_s + (len(last_jab) / SR) + tail_hold_s
    buf = np.zeros(int(round(total_s * SR)), dtype=np.float32)
    times: list[tuple[float, float]] = []
    for k in range(count):
        jab = huss_jabs[min(k, len(huss_jabs) - 1)]
        t_on = lead_pad_s + k * step_s
        i_on = int(round(t_on * SR))
        m = min(len(jab), len(buf) - i_on)
        gain = (0.92, 0.96, 1.04)[min(k, 2)] if count >= 3 else 0.98
        if m > 0:
            buf[i_on:i_on + m] += jab[:m] * gain
        t_end = min(total_s - 0.01, t_on + len(jab) / SR)
        times.append((round(t_on, 3), round(t_end, 3)))
    return np.clip(buf, -0.96, 0.96).astype(np.float32), times


def infer_quote_role(beat_text: str, explicit_role: str | None) -> str:
    valid = set(ROLE_EDGE_VOICE.keys())
    if explicit_role and explicit_role in valid:
        return explicit_role
    low = beat_text.lower()
    if "[system]" in low or "notification" in low or "hidden piece" in low:
        return "system"
    if any(k in low for k in ("vaelkor", "monarch", "kaelos", "dread knight", "abyss")):
        return "villain"
    if any(k in low for k in ("seo-yeon", "saintess", "she whispered", "she cried", "she smiled", "she pleaded")):
        return "heroine"
    if any(k in low for k in ("tae-min", "sun apostle", "sneered", "scoffed", "laughed", "barked")):
        return "rival"
    if any(k in low for k in ("guildmaster", "kang", "commander")):
        return "mentor"
    if any(k in low for k in ("yu-na", "arch-mage", "star weaver")):
        return "mage_ally"
    if any(k in low for k in ("jin-woo", "lancer")):
        return "ally"
    return "hero"


def act_for_beat(idx: int, total: int, act_map: dict[str, tuple[int, int]] | None) -> str:
    if act_map:
        for act_name, (a, b) in act_map.items():
            if a <= idx <= b:
                return act_name
    if idx <= 3:
        return "hook"
    u = idx / max(1, total - 1)
    if u < 0.27:
        return "world"
    if u < 0.50:
        return "crisis"
    if u < 0.66:
        return "low"
    if u < 0.90:
        return "climax"
    return "ending"


def split_beat_spans(text: str, quote_role: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    pos = 0
    for m in re.finditer(r'"([^"]+)"', text):
        before = text[pos:m.start()].strip()
        if before:
            out.append((before, "narrator"))
        q = m.group(1).strip()
        if q:
            r = "system" if (q.lstrip().startswith("[") or ("CONSTELLATION" in q.upper() and "ERROR" in q.upper())) else quote_role
            out.append((q, r))
        pos = m.end()
    after = text[pos:].strip()
    if after:
        out.append((after, "narrator"))
    return out or [(text, "narrator")]


def clean_for_tts(s: str, paralinguistic_act: str | None = None, role: str = "narrator", b_idx: int = -1) -> str:
    say = s.replace("\u2014", ", ").replace("--", ", ")
    say = re.sub(r"\[SYSTEM\]", "System Alert!", say, flags=re.IGNORECASE)
    say = say.replace("[", "").replace("]", "")
    say = re.sub(r"\s+", " ", say).strip()
    # Add natural Chatterbox-Turbo paralinguistic emotion cues on key vulnerable/joyful human dialogue lines
    if paralinguistic_act == "colab_turbo":
        if b_idx == 32 and role == "heroine":
            say = "[sigh] " + say
        elif b_idx == 63 and role == "hero":
            say = "[chuckle] " + say
    return say


async def synth_edge_batch(items: list[tuple[str, str, str, str]], cache_dir: Path) -> dict[str, Path]:
    """items: [(key, text, voice_name, rate_str, pitch_str)] -> {key: wav_path}."""
    import edge_tts

    cache_dir.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(3)
    out_map: dict[str, Path] = {}

    async def _one(key: str, txt: str, v_name: str, r_str: str, p_str: str) -> None:
        h = hashlib.sha1(f"{v_name}|{r_str}|{p_str}|{txt}".encode("utf-8")).hexdigest()[:16]
        mp3_p = cache_dir / f"edge_{key}_{h}.mp3"
        wav_p = cache_dir / f"edge_{key}_{h}.wav"
        if not wav_p.exists() or wav_p.stat().st_size < 512:
            async with sem:
                for att in range(4):
                    try:
                        comm = edge_tts.Communicate(txt, v_name, rate=r_str, pitch=p_str)
                        await comm.save(str(mp3_p))
                        subprocess.run(
                            ["ffmpeg", "-v", "error", "-y", "-i", str(mp3_p), "-ar", str(SR), "-ac", "1", str(wav_p)],
                            check=True,
                        )
                        break
                    except Exception:
                        if att == 3:
                            raise
                        await asyncio.sleep(1.2 * (att + 1))
        out_map[key] = wav_p

    await asyncio.gather(*[_one(*it) for it in items])
    return out_map


def run_colab_chatterbox_batch(
    session: str,
    ref_wavs: dict[str, Path],
    jobs: list[dict],
    cache_dir: Path,
) -> dict[str, Path]:
    """Run ChatterboxTurboTTS (350M) on Google Colab for all cold-open hook & character dialogue jobs."""
    cb_cache = cache_dir / "colab_chatterbox"
    cb_cache.mkdir(parents=True, exist_ok=True)
    pending: list[dict] = []
    result_paths: dict[str, Path] = {}

    for j in jobs:
        h = hashlib.sha1(f"cbturbo_v2|{j['ref_role']}|{j['say']}".encode("utf-8")).hexdigest()[:16]
        wp = cb_cache / f"cb_{j['id']}_{h}.wav"
        j["out_name"] = wp.name
        j["local_path"] = wp
        if wp.exists() and wp.stat().st_size > 1024:
            result_paths[j["id"]] = wp
        else:
            pending.append(j)

    if not pending:
        print(f"[colab_alive_voice] All {len(jobs)} Chatterbox-Turbo takes already cached locally!", flush=True)
        return result_paths

    print(
        f"[colab_alive_voice] Synthesizing {len(pending)}/{len(jobs)} emotional takes on Colab '{session}' via ChatterboxTurboTTS (350M)...",
        flush=True,
    )
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        in_tar = td_p / "cb_input.tar.gz"
        manifest = [
            {"id": j["id"], "ref_role": j["ref_role"], "say": j["say"], "out_name": j["out_name"]}
            for j in pending
        ]
        manifest_p = td_p / "manifest.json"
        manifest_p.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        with tarfile.open(in_tar, "w:gz") as tf:
            tf.add(manifest_p, arcname="manifest.json")
            for r_role, r_path in ref_wavs.items():
                tf.add(r_path, arcname=f"refs/{r_role}.wav")

        subprocess.run(
            [str(COLAB_BIN), "upload", "-s", session, str(in_tar), "/content/cb_input.tar.gz"],
            check=True,
            timeout=120,
        )

        remote_driver = td_p / "remote_cb_driver.py"
        remote_driver.write_text(
            """
import subprocess, sys
worker = r'''
import copy, json, os, shutil, subprocess, tarfile, time
import torch
import soundfile as sf

torch.set_num_threads(max(2, os.cpu_count() or 2))
work = "/content/cb_work"
out_dir = "/content/cb_work/out"
shutil.rmtree(work, ignore_errors=True)
os.makedirs(out_dir, exist_ok=True)
with tarfile.open("/content/cb_input.tar.gz", "r:gz") as tf:
    tf.extractall(work)

manifest = json.load(open(os.path.join(work, "manifest.json"), encoding="utf-8"))
t0 = time.time()
import numpy as np
import librosa
_orig_mel = librosa.filters.mel
def _mel32(*a, **kw):
    return np.asarray(_orig_mel(*a, **kw), dtype=np.float32)
librosa.filters.mel = _mel32

_orig_load = librosa.load
def _load32(*a, **kw):
    y, sr = _orig_load(*a, **kw)
    return np.asarray(y, dtype=np.float32), sr
librosa.load = _load32

_orig_resamp = librosa.resample
def _resamp32(*a, **kw):
    return np.asarray(_orig_resamp(*a, **kw), dtype=np.float32)
librosa.resample = _resamp32

_orig_melspec = librosa.feature.melspectrogram
def _melspec32(*a, **kw):
    return np.asarray(_orig_melspec(*a, **kw), dtype=np.float32)
librosa.feature.melspectrogram = _melspec32

from chatterbox.models.voice_encoder.voice_encoder import VoiceEncoder
_orig_ve_fwd = VoiceEncoder.forward
def _safe_ve_fwd(self, mels):
    return _orig_ve_fwd(self, mels.float())
VoiceEncoder.forward = _safe_ve_fwd

from chatterbox.models.s3tokenizer.s3tokenizer import S3Tokenizer
_orig_lms = S3Tokenizer.log_mel_spectrogram
def _safe_lms(self, audio, padding=0):
    if isinstance(audio, torch.Tensor):
        audio = audio.float()
    elif isinstance(audio, np.ndarray):
        audio = audio.astype(np.float32)
    if hasattr(self, "_mel_filters") and self._mel_filters is not None:
        self._mel_filters = self._mel_filters.float()
    return _orig_lms(self, audio, padding=padding)
S3Tokenizer.log_mel_spectrogram = _safe_lms

from chatterbox.tts_turbo import ChatterboxTurboTTS
model = ChatterboxTurboTTS.from_pretrained(device="cpu")
print(f"[Colab-Chatterbox-350M] Model ready in {time.time()-t0:.1f}s (sr={model.sr}), jobs={len(manifest)}", flush=True)

needed_roles = sorted(set(j["ref_role"] for j in manifest))
done_n = 0
with torch.no_grad():
    for rl in needed_roles:
        rp = os.path.join(work, "refs", f"{rl}.wav")
        tc = time.time()
        model.prepare_conditionals(rp)
        role_jobs = [j for j in manifest if j["ref_role"] == rl]
        print(f"[Colab-Chatterbox-350M] Prepared speaker prompt '{rl}' in {time.time()-tc:.1f}s ({len(role_jobs)} takes)", flush=True)
        for j in role_jobs:
            tj = time.time()
            wav = model.generate(j["say"])
            arr = wav.squeeze().detach().cpu().numpy().astype("float32")
            sf.write(os.path.join(out_dir, j["out_name"]), arr, model.sr)
            done_n += 1
            print(
                f"[Colab-Chatterbox-350M] [{done_n:02d}/{len(manifest):02d}] {j['id']} ({j['ref_role']}) -> {len(arr)/model.sr:.2f}s audio in {time.time()-tj:.1f}s | {j['say'][:58]}",
                flush=True,
            )

with tarfile.open("/content/cb_output.tar.gz", "w:gz") as tf:
    for fn in sorted(os.listdir(out_dir)):
        tf.add(os.path.join(out_dir, fn), arcname=fn)
print("CB_BATCH_DONE", os.path.getsize("/content/cb_output.tar.gz"), flush=True)
'''
p = subprocess.Popen([sys.executable, "-u", "-c", worker], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    if "it/s]" not in line and "%|" not in line:
        print(line, end="", flush=True)
p.wait()
if p.returncode != 0:
    raise SystemExit(p.returncode)
""",
            encoding="utf-8",
        )

        r = subprocess.run(
            [str(COLAB_BIN), "exec", "-s", session, "--timeout", "1500", "-f", str(remote_driver)],
            check=True,
            timeout=1560,
        )
        out_tar = td_p / "cb_output.tar.gz"
        subprocess.run(
            [str(COLAB_BIN), "download", "-s", session, "/content/cb_output.tar.gz", str(out_tar)],
            check=True,
            timeout=120,
        )
        with tarfile.open(out_tar, "r:gz") as tf:
            tf.extractall(cb_cache)

    for j in pending:
        wp = j["local_path"]
        if not wp.exists():
            raise RuntimeError(f"Missing Colab Chatterbox output {wp}")
        result_paths[j["id"]] = wp
    return result_paths


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("--session", default="colab_w1")
    args = ap.parse_args()

    sys.path.insert(0, str(ENGINE / "audio_tools"))
    import narrate as N  # noqa: E402

    ep_dir = STUDIO / "townvid" / "episodes" / args.ep
    cs = importlib.util.spec_from_file_location("ep_config", str(ep_dir / "ep_config.py"))
    cfg = importlib.util.module_from_spec(cs)
    cs.loader.exec_module(cfg)

    clip_dir = ENGINE / "bounce" / "clips" / cfg.CLIP
    plan = json.loads((clip_dir / "plan.json").read_text(encoding="utf-8"))
    beats = plan["beats"]
    act_map = getattr(cfg, "VOICE_ACTS", None)
    cache_dir = clip_dir / "audio" / "voice_cache_v2"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load authentic 286-BPM 'HUSS!' boxer-exhale tokens resampled to 24 kHz
    huss_jabs = [load_mono_24k(SFX_DIR / f"huss_jab_{i}.wav") for i in range(3)]

    # 2. Build 6 speaker reference prompts via edge-tts for ChatterboxTurboTTS zero-shot voice cloning
    ref_items = []
    for r_role, r_txt in REF_PROMPT_TEXT.items():
        v_name, p_str, r_str = ROLE_EDGE_VOICE[r_role]
        ref_items.append((f"ref_{r_role}", r_txt, v_name, r_str, p_str))
    ref_wavs_raw = asyncio.run(synth_edge_batch(ref_items, cache_dir / "refs"))
    ref_wavs = {k.replace("ref_", ""): v for k, v in ref_wavs_raw.items()}

    # 3. Partition every beat into:
    #    - leading/trailing authentic 286-BPM 'HUSS!' bursts
    #    - Colab ChatterboxTurboTTS (350M) spans (Cold-Open Hook Beats 0-3 + all quoted character dialogue & [SYSTEM])
    #    - Timbre-matched conversational AndrewMultilingualNeural narrative prose spans
    colab_jobs: list[dict] = []
    edge_prose_items: list[tuple[str, str, str, str, str]] = []
    beat_structures: list[dict] = []

    n_beats = len(beats)
    for b_idx, b in enumerate(beats):
        act = act_for_beat(b_idx, n_beats, act_map)
        base_rate, base_pitch, beat_gap, intra_gap = ACT_PROSODY[act]
        raw_toks = b["text"].split()
        lead_huss, mid_toks, trail_huss = extract_huss_affixes(raw_toks)
        spoken_text = " ".join(mid_toks).strip()
        q_role = infer_quote_role(b["text"], b.get("speaker"))
        spans = split_beat_spans(spoken_text, q_role) if spoken_text else []

        span_entries = []
        for s_idx, (sub_txt, role) in enumerate(spans):
            sid = f"b{b_idx:02d}_s{s_idx}"
            # Use Colab 350M ChatterboxTurboTTS for Cold-Open Hook (Beats 0-3) AND all quoted character dialogue!
            use_colab = (b_idx <= 3) or (role != "narrator")
            ref_role = (
                "hero" if role in ("narrator", "hero", "ally")
                else ("heroine" if role in ("heroine", "mage_ally") else role)
            )
            if use_colab:
                say = clean_for_tts(sub_txt, paralinguistic_act="colab_turbo", role=role, b_idx=b_idx)
                colab_jobs.append({"id": sid, "ref_role": ref_role, "say": say, "b_idx": b_idx, "role": role})
                span_entries.append({"id": sid, "engine": "colab_cb", "role": role, "text": sub_txt})
            else:
                say = clean_for_tts(sub_txt, paralinguistic_act=None, role=role, b_idx=b_idx)
                v_name, _, _ = ROLE_EDGE_VOICE["narrator"]
                r_val = base_rate + (2 if sub_txt.endswith("!") else 0)
                p_val = base_pitch
                edge_prose_items.append((sid, say, v_name, f"{r_val:+d}%", f"{p_val:+d}Hz"))
                span_entries.append({"id": sid, "engine": "edge_neural", "role": role, "text": sub_txt})

        beat_structures.append({
            "b_idx": b_idx,
            "act": act,
            "beat_gap": beat_gap,
            "intra_gap": intra_gap,
            "lead_huss": lead_huss,
            "mid_toks": mid_toks,
            "trail_huss": trail_huss,
            "spans": span_entries,
        })

    # Synthesize local conversational prose & Colab 350M ChatterboxTurboTTS emotional dialogue/hooks
    edge_map = asyncio.run(synth_edge_batch(edge_prose_items, cache_dir / "prose"))
    colab_map = run_colab_chatterbox_batch(args.session, ref_wavs, colab_jobs, cache_dir)

    # 4. Assemble per-beat waveforms + exact word-level timestamps (`timings.json`)
    align = N.aligner()
    lead = 0.04
    chunks: list[np.ndarray] = [np.zeros(int(lead * SR), dtype=np.float32)]
    all_words: list[str] = []
    all_times: list[list[float]] = []
    pos = lead
    unaligned = 0

    for b, bs in zip(beats, beat_structures):
        b_idx = bs["b_idx"]
        act = bs["act"]
        beat_parts: list[np.ndarray] = []
        lead_dur = 0.0
        lead_times_rel: list[tuple[float, float]] = []

        if bs["lead_huss"]:
            h_arr, lead_times_rel = build_huss_burst_seq(
                len(bs["lead_huss"]), huss_jabs, cold_open=(b_idx == 0)
            )
            beat_parts.append(h_arr)
            lead_dur = len(h_arr) / float(SR)
        elif act == "low" and b_idx % 2 == 0:
            br = make_soft_breath(SR, dur=0.12, gain=0.025, seed=200 + b_idx)
            pad_z = np.zeros(int(0.035 * SR), dtype=np.float32)
            beat_parts.extend([br, pad_z])
            lead_dur = (len(br) + len(pad_z)) / float(SR)

        speech_parts: list[np.ndarray] = []
        for s_i, sp in enumerate(bs["spans"]):
            wp = colab_map[sp["id"]] if sp["engine"] == "colab_cb" else edge_map[sp["id"]]
            arr = trim_speech(load_mono_24k(wp), SR)
            arr = rms_match(arr, target_rms=0.152 if sp["role"] != "narrator" else 0.145)
            if sp["role"] == "villain" and len(arr) > 32:
                low_body = np.convolve(arr, np.ones(26, dtype=np.float32) / 26.0, mode="same")
                arr = np.clip(arr + 0.22 * low_body, -0.97, 0.97).astype(np.float32)
            speech_parts.append(arr)
            if s_i < len(bs["spans"]) - 1:
                speech_parts.append(np.zeros(int(bs["intra_gap"] * SR), dtype=np.float32))

        speech_arr = (
            N.tidy(np.concatenate(speech_parts), SR, max_pause=0.32)
            if speech_parts
            else np.zeros(0, dtype=np.float32)
        )
        if len(speech_arr) > 0:
            beat_parts.append(speech_arr)
        speech_dur = len(speech_arr) / float(SR)

        trail_times_rel: list[tuple[float, float]] = []
        if bs["trail_huss"]:
            pre_gap = np.zeros(int(0.08 * SR), dtype=np.float32)
            t_arr, t_rel = build_huss_burst_seq(len(bs["trail_huss"]), huss_jabs, cold_open=False)
            off_trail = lead_dur + speech_dur + (len(pre_gap) / float(SR))
            trail_times_rel = [(s0 + off_trail, e0 + off_trail) for (s0, e0) in t_rel]
            beat_parts.extend([pre_gap, t_arr])

        b_full = np.concatenate(beat_parts) if beat_parts else np.zeros(int(0.2 * SR), dtype=np.float32)
        fade = min(int(0.008 * SR), len(b_full) // 4)
        if fade > 2:
            b_full[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
            b_full[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
        b_dur = len(b_full) / float(SR)

        # Record exact word timestamps: leading HUSS -> aligned spoken words -> trailing HUSS
        for tok, (s0, e0) in zip(bs["lead_huss"], lead_times_rel):
            all_words.append(tok)
            all_times.append([round(pos + s0, 3), round(pos + e0, 3)])

        if bs["mid_toks"]:
            raw_T = align(speech_arr, bs["mid_toks"])
            unaligned += sum(1 for x in raw_T if x is None)
            filled_T = N.fill(raw_T, bs["mid_toks"], max(0.05, speech_dur))
            for tok, (s0, e0) in zip(bs["mid_toks"], filled_T):
                all_words.append(tok)
                all_times.append([round(pos + lead_dur + s0, 3), round(pos + lead_dur + e0, 3)])

        for tok, (s0, e0) in zip(bs["trail_huss"], trail_times_rel):
            all_words.append(tok)
            all_times.append([round(pos + s0, 3), round(pos + e0, 3)])

        chunks.append(b_full)
        gap_s = bs["beat_gap"] if b_idx < n_beats - 1 else 0.45
        chunks.append(np.zeros(int(gap_s * SR), dtype=np.float32))
        pos += b_dur + gap_s

        eng_tags = "+".join(dict.fromkeys(sp["engine"] for sp in bs["spans"]))
        h_tag = f"huss={len(bs['lead_huss'])}+{len(bs['trail_huss'])}" if (bs["lead_huss"] or bs["trail_huss"]) else "prose"
        print(
            f"[colab_alive_voice] b{b_idx:02d} [{act:6s}] {eng_tags:18s} {h_tag:10s} dur={b_dur:4.2f}s | {b['text'][:62]}",
            flush=True,
        )

    for i in range(1, len(all_times)):
        all_times[i][0] = max(all_times[i][0], round(all_times[i - 1][0] + 0.030, 3))
        all_times[i][1] = max(all_times[i][1], round(all_times[i][0] + 0.020, 3))

    script_words = (clip_dir / "script.txt").read_text(encoding="utf-8").split()
    if all_words != script_words:
        raise RuntimeError(f"Word mismatch: plan ({len(all_words)}) != script.txt ({len(script_words)})")

    raw = np.concatenate(chunks)
    total_dur = round(len(raw) / float(SR), 3)
    aud_dir = clip_dir / "audio"
    aud_dir.mkdir(parents=True, exist_ok=True)
    dry_wav = aud_dir / "vo_dry.wav"
    raw_wav = aud_dir / "vo_raw.wav"
    vo_wav = aud_dir / "vo.wav"
    sf.write(str(dry_wav), raw, SR)

    # Warm broadcast condenser chain — ZERO pitch/tempo warp
    af = (
        "highpass=f=72,"
        "equalizer=f=150:t=q:w=1.1:g=1.5,"
        "equalizer=f=315:t=q:w=1.2:g=-1.8,"
        "equalizer=f=3350:t=q:w=1.2:g=2.1,"
        "equalizer=f=6900:t=q:w=2.0:g=-1.5,"
        "equalizer=f=10800:t=q:w=1.0:g=1.3,"
        "acompressor=threshold=-20dB:ratio=2.3:attack=9:release=120:makeup=1.9,"
        "alimiter=limit=0.94"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dry_wav), "-af", af, "-ar", "48000", "-ac", "1", str(vo_wav)], check=True)
    subprocess.run(["cp", "-f", str(vo_wav), str(raw_wav)], check=True)

    (clip_dir / "timings.json").write_text(
        json.dumps({"words": all_words, "times": all_times, "duration": total_dur}),
        encoding="utf-8",
    )
    print(
        f"[colab_alive_voice] DONE! Aligned {len(all_words)} words across {len(beats)} beats (unaligned={unaligned}) -> "
        f"runtime {total_dur:.2f}s ({total_dur/60:.2f} min) via Colab Chatterbox-Turbo 350M + Neural Cast + 286-BPM HUSS!",
        flush=True,
    )


if __name__ == "__main__":
    main()
