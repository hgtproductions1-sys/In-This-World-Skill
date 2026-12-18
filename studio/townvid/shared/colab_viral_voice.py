#!/usr/bin/env python3
"""Ep26 v5 "In This World" viral narrator pipeline: Chatterbox 500M (MIT) on the Colab T4 GPU for EVERY span.

    .venv/bin/python townvid/shared/colab_viral_voice.py --ep 026 --session blender            # full run
    .venv/bin/python townvid/shared/colab_viral_voice.py --ep 026 --session blender --assemble # re-assemble only

Recipe (matches the viral "In this world..." TikTok narration style, tuned for long form):
  1. Every narrator + dialogue span is synthesized by the ORIGINAL ChatterboxTTS 500M English model on CUDA with
     per-act `exaggeration` / `cfg_weight` (emotion control), cloned from Edge-neural reference prompts
     (narrator = deep AndrewMultilingual -6 Hz, one identity for narrator + hero since the story is first person).
  2. Each take is transcribed by faster-whisper on the same GPU; a take is retried with a new seed (<= 4 tries) when its
     transcript similarity < 0.90 or its speaking rate is implausible, and the best take is kept (no garbled words).
  3. Viral lift: each span is resampled ~1.04-1.12x (pitch + tempo rise together, the classic sped-up AI narrator
     sound) - moderate for a 7-minute long-form episode - then pauses are tidied for a tight, punchy cadence.
  4. Leading / trailing "Huss!" tokens are the CC BY 4.0 Free Sounds Library "Huss Huss Huss" bursts
     (`huss_cc_0..2.wav`, attribution in assets/sfx/LICENSES.md), never TTS.
  5. Exact word timings with the local pocketsphinx aligner -> timings.json (word list must equal script.txt).
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import colab_alive_voice as CAV  # noqa: E402

STUDIO = CAV.STUDIO
ENGINE = CAV.ENGINE
SFX_DIR = CAV.SFX_DIR
COLAB_BIN = CAV.COLAB_BIN
SR = CAV.SR

ROLE_EDGE_VOICE = dict(CAV.ROLE_EDGE_VOICE)
ROLE_EDGE_VOICE["narrator"] = ("en-US-AndrewMultilingualNeural", "-6Hz", "+4%")
REF_PROMPT_TEXT = dict(CAV.REF_PROMPT_TEXT)
REF_PROMPT_TEXT["narrator"] = (
    "In this world, nobody believed a boy with zero mana could ever hold a sword. "
    "So every night, alone in the freezing rain, I swung my iron blade until my hands bled, and I never stopped."
)
REF_PROMPT_TEXT["ally"] = (
    "Hold the line with me, brother! My spear is fast, but your blade is the one they will remember tonight."
)
REF_PROMPT_TEXT["mage_ally"] = (
    "My star threads are ready! Give me three seconds and I will weave a barrier bright enough to blind the whole sky!"
)
# role -> reference prompt identity (narrator and hero are the same person: first-person story)
REF_OF_ROLE = {"narrator": "narrator", "hero": "narrator", "heroine": "heroine", "rival": "rival",
               "mentor": "mentor", "ally": "ally", "mage_ally": "mage_ally", "villain": "villain", "system": "system"}

# act -> (narrator exaggeration, narrator cfg_weight, inter-beat gap s, intra-span gap s)
ACT_STYLE = {
    "hook": (0.62, 0.42, 0.10, 0.07),
    "world": (0.50, 0.45, 0.16, 0.08),
    "crisis": (0.60, 0.42, 0.12, 0.07),
    "low": (0.45, 0.48, 0.24, 0.12),
    "climax": (0.70, 0.38, 0.10, 0.06),
    "ending": (0.52, 0.45, 0.20, 0.10),
}
# role -> (exaggeration, cfg_weight) for quoted dialogue
DIALOGUE_STYLE = {
    "hero": (0.75, 0.35), "heroine": (0.70, 0.38), "rival": (0.80, 0.33), "mentor": (0.68, 0.40),
    "ally": (0.72, 0.36), "mage_ally": (0.72, 0.36), "villain": (0.55, 0.50), "system": (0.40, 0.50),
}
# role -> viral resample lift (tempo AND pitch x factor); villain slightly lowered for weight
LIFT = {"narrator": 1.12, "hero": 1.12, "rival": 1.10, "ally": 1.08, "mage_ally": 1.08, "heroine": 1.06,
        "system": 1.05, "mentor": 1.04, "villain": 0.97}
HUSS_STEP = 0.23
CB_TAG = "cb500_v5"


def _decap(tok: str) -> str:
    letters = "".join(c for c in tok if c.isalpha())
    if len(letters) >= 3 and tok.isupper() and set(letters) != {"S"}:   # keep rank tags like SSS
        return "-".join(part.capitalize() for part in tok.split("-"))
    return tok


def clean_say(s: str) -> str:
    say = s.replace("\u2014", ", ").replace("--", ", ").replace("\u2026", "...")
    say = re.sub(r"\[SYSTEM\]", "System alert!", say, flags=re.IGNORECASE)
    say = say.replace("[", "").replace("]", "")
    say = re.sub(r"\b3D\b", "three-D", say)
    # ALL-CAPS system shouting makes the tokenizer spell/garble words ("Akeyved"): title-case words of 4+ letters
    say = " ".join(_decap(t) for t in say.split())
    say = re.sub(r"\s+", " ", say).strip()
    return say


def split_sentences(text: str, max_words: int = 26) -> list[str]:
    """Chatterbox is most reliable on 1 sentence at a time: split long narrator spans at sentence/clause marks."""
    parts = re.split(r"(?<=[.!?:;])\s+", text.strip())
    out: list[str] = []
    for p in parts:
        w = p.split()
        while len(w) > max_words:                      # very long sentence: split at the comma nearest the middle
            cut = None
            for k in sorted(range(6, len(w) - 4), key=lambda k: abs(k - len(w) // 2)):
                if w[k - 1].endswith(","):
                    cut = k
                    break
            cut = cut or len(w) // 2
            out.append(" ".join(w[:cut]))
            w = w[cut:]
        if w:
            out.append(" ".join(w))
    merged: list[str] = []
    for p in out:                                      # never send a 1-3 word fragment alone
        if merged and len(p.split()) < 4:
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    if len(merged) > 1 and len(merged[0].split()) < 4:
        merged[1] = merged[0] + " " + merged[1]
        merged = merged[1:]
    return merged


REMOTE_WORKER = r'''
import json, os, re, shutil, tarfile, time, difflib, random
import numpy as np, torch, soundfile as sf
work = "/content/vv_work"; out_dir = work + "/out"
shutil.rmtree(work, ignore_errors=True); os.makedirs(out_dir, exist_ok=True)
with tarfile.open("/content/vv_input.tar.gz", "r:gz") as tf:
    tf.extractall(work)
manifest = json.load(open(work + "/manifest.json"))
import librosa
for _n in ("load",):
    pass
_om = librosa.filters.mel
librosa.filters.mel = lambda *a, **k: np.asarray(_om(*a, **k), dtype=np.float32)
_ol = librosa.load
def _l32(*a, **k):
    y, sr = _ol(*a, **k); return np.asarray(y, dtype=np.float32), sr
librosa.load = _l32
_orr = librosa.resample
librosa.resample = lambda *a, **k: np.asarray(_orr(*a, **k), dtype=np.float32)
_oms = librosa.feature.melspectrogram
librosa.feature.melspectrogram = lambda *a, **k: np.asarray(_oms(*a, **k), dtype=np.float32)
from chatterbox.models.voice_encoder.voice_encoder import VoiceEncoder
_ove = VoiceEncoder.forward
VoiceEncoder.forward = lambda self, mels: _ove(self, mels.float())
from chatterbox.models.s3tokenizer.s3tokenizer import S3Tokenizer
_olms = S3Tokenizer.log_mel_spectrogram
def _lms(self, audio, padding=0):
    if isinstance(audio, torch.Tensor): audio = audio.float()
    elif isinstance(audio, np.ndarray): audio = audio.astype(np.float32)
    if getattr(self, "_mel_filters", None) is not None: self._mel_filters = self._mel_filters.float()
    return _olms(self, audio, padding=padding)
S3Tokenizer.log_mel_spectrogram = _lms
from chatterbox.tts import ChatterboxTTS
t0 = time.time()
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = ChatterboxTTS.from_pretrained(device=dev)
print("MODEL_READY", dev, round(time.time() - t0, 1), "sr", model.sr, "jobs", len(manifest), flush=True)
asr = None; asr_kind = "none"
try:
    from faster_whisper import WhisperModel
    try:
        asr = WhisperModel("small.en", device="cuda", compute_type="float16")
        _ref16 = librosa.load(work + "/refs/narrator.wav", sr=16000)[0]
        list(asr.transcribe(_ref16, beam_size=1)[0]); asr_kind = "fw-cuda"
    except Exception as e:
        print("fw cuda failed:", repr(e)[:200], flush=True)
        asr = WhisperModel("small.en", device="cpu", compute_type="int8"); asr_kind = "fw-cpu"
except Exception as e:
    print("no faster-whisper:", repr(e)[:200], flush=True)
print("ASR", asr_kind, flush=True)
def norm(s):
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s.lower().replace("-", " ")).split())
def active_dur(a, sr):
    nz = np.where(np.abs(a) > 0.01)[0]
    return (nz[-1] - nz[0]) / sr if len(nz) else 0.0
results = {}
cur_ref = None
with torch.inference_mode():
    for n, j in enumerate(manifest):
        if cur_ref != (j["ref"], j["ex"]):
            model.prepare_conditionals(work + "/refs/%s.wav" % j["ref"], exaggeration=j["ex"])
            cur_ref = (j["ref"], j["ex"])
        best = None
        min_sim = j.get("min_sim", 0.90)
        for att in range(j.get("tries", 4)):
            seed = 1000 + 17 * att + n
            torch.manual_seed(seed); random.seed(seed); np.random.seed(seed)
            wav = model.generate(j["say"], exaggeration=j["ex"], cfg_weight=j["cfg"], temperature=0.75 if att else 0.7)
            arr = wav.squeeze().detach().cpu().numpy().astype("float32")
            p = out_dir + "/try.wav"; sf.write(p, arr, model.sr)
            dur = max(0.05, active_dur(arr, model.sr))
            cps = len(norm(j["say"]).replace(" ", "")) / dur
            hyp = ""
            if asr is not None:
                a16 = librosa.resample(arr, orig_sr=model.sr, target_sr=16000)
                segs, _ = asr.transcribe(a16, beam_size=1, language="en", condition_on_previous_text=False)
                hyp = " ".join(s.text for s in segs)
                sim = difflib.SequenceMatcher(None, norm(j["say"]), norm(hyp)).ratio()
            else:
                sim = 1.0
            pen = 0.0 if 8.5 <= cps <= 21.0 else 0.25
            sc = sim - pen
            if best is None or sc > best[0]:
                best = (sc, arr, sim, cps, hyp, att)
            if sim >= min_sim and pen == 0.0:
                break
        sc, arr, sim, cps, hyp, att = best
        sf.write(out_dir + "/" + j["out_name"], arr, model.sr)
        results[j["out_name"]] = dict(sim=round(sim, 3), cps=round(cps, 1), tries=att + 1, hyp=hyp)
        print("[%03d/%03d] %s %s ex=%.2f sim=%.3f cps=%.1f try=%d | %s" % (n + 1, len(manifest), j["id"], j["ref"], j["ex"], sim, cps, att + 1, j["say"][:60]), flush=True)
json.dump(results, open(out_dir + "/asr_report.json", "w"), indent=1)
if os.path.exists(out_dir + "/try.wav"): os.remove(out_dir + "/try.wav")
with tarfile.open("/content/vv_output.tar.gz", "w:gz") as tf:
    for fn in sorted(os.listdir(out_dir)):
        tf.add(out_dir + "/" + fn, arcname=fn)
print("VV_DONE", os.path.getsize("/content/vv_output.tar.gz"), flush=True)
'''


def colab(*args, timeout=180, check=True):
    return subprocess.run([str(COLAB_BIN), *args], capture_output=True, text=True, timeout=timeout, check=check)


def colab_exec_py(session: str, code: str, timeout: int = 120) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        fp = f.name
    for att in range(5):
        try:
            r = colab("exec", "-s", session, "--timeout", str(timeout), "-f", fp, timeout=timeout + 60, check=False)
            if r.returncode == 0:
                return r.stdout
            print("[viral_voice] colab exec rc=%d: %s" % (r.returncode, (r.stderr or r.stdout)[-300:]), flush=True)
        except subprocess.TimeoutExpired:
            print("[viral_voice] colab exec timeout, retry", flush=True)
        time.sleep(8 * (att + 1))
    raise RuntimeError("colab exec failed repeatedly")


def run_remote(session: str, ref_wavs: dict[str, Path], jobs: list[dict], cache: Path) -> None:
    pending = [j for j in jobs if not (cache / j["out_name"]).exists()]
    if not pending:
        print("[viral_voice] all %d takes cached" % len(jobs), flush=True)
        return
    print("[viral_voice] %d/%d takes -> Colab %s (Chatterbox 500M CUDA + faster-whisper verify)" % (
        len(pending), len(jobs), session), flush=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "manifest.json").write_text(json.dumps(pending, indent=1), encoding="utf-8")
        (td / "vv_worker.py").write_text(REMOTE_WORKER, encoding="utf-8")
        tar_p = td / "vv_input.tar.gz"
        with tarfile.open(tar_p, "w:gz") as tf:
            tf.add(td / "manifest.json", arcname="manifest.json")
            for r, p in ref_wavs.items():
                tf.add(p, arcname="refs/%s.wav" % r)
        for src, dst in ((tar_p, "/content/vv_input.tar.gz"), (td / "vv_worker.py", "/content/vv_worker.py")):
            for att in range(5):
                if colab("upload", "-s", session, str(src), dst, timeout=240, check=False).returncode == 0:
                    break
                time.sleep(6)
            else:
                raise RuntimeError("upload failed: %s" % src)
    colab_exec_py(session, (
        "import subprocess, os\n"
        "for f in ('/content/vv.log', '/content/vv_output.tar.gz'):\n"
        "    os.path.exists(f) and os.remove(f)\n"
        "subprocess.Popen('cd /content && nohup python -u vv_worker.py > /content/vv.log 2>&1 &', shell=True)\n"
        "print('LAUNCHED')\n"))
    t_start = time.time()
    last = ""
    while True:
        time.sleep(45)
        try:
            out = colab_exec_py(session, (
            "import os\n"
            "s = open('/content/vv.log', errors='ignore').read() if os.path.exists('/content/vv.log') else ''\n"
            "lines = [l for l in s.splitlines() if 'it/s]' not in l and '%|' not in l]\n"
            "print('\\n'.join(lines[-6:]))\n"
            "print('ALIVE' if os.popen('pgrep -f vv_[w]orker.py').read().strip() else 'DEAD')\n"))
        except Exception as e:  # transient Colab proxy timeouts: keep polling
            print("[viral_voice] poll error (retrying): %s" % str(e)[-200:], flush=True)
            continue
        tail = out.strip()
        if tail != last:
            print("[viral_voice] t=%4.0fs\n%s" % (time.time() - t_start, tail), flush=True)
            last = tail
        if "VV_DONE" in tail:
            break
        if tail.endswith("DEAD") and "VV_DONE" not in tail:
            raise RuntimeError("remote worker died:\n" + tail)
        if time.time() - t_start > 4 * 3600:
            raise RuntimeError("remote worker timeout")
    with tempfile.TemporaryDirectory() as td:
        op = Path(td) / "vv_output.tar.gz"
        for att in range(5):
            if colab("download", "-s", session, "/content/vv_output.tar.gz", str(op), timeout=300, check=False).returncode == 0:
                break
            time.sleep(6)
        with tarfile.open(op, "r:gz") as tf:
            tf.extractall(cache)
    rep = cache / "asr_report.json"
    if rep.exists():
        allrep = json.loads((cache / "asr_report_all.json").read_text()) if (cache / "asr_report_all.json").exists() else {}
        allrep.update(json.loads(rep.read_text()))
        (cache / "asr_report_all.json").write_text(json.dumps(allrep, indent=1))


def lift(a: np.ndarray, factor: float) -> np.ndarray:
    if abs(factor - 1.0) < 1e-3:
        return a
    down = int(round(100 * factor))
    return resample_poly(a, 100, down).astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("--session", default="blender")
    ap.add_argument("--assemble", action="store_true", help="skip Colab; assemble from cached takes")
    args = ap.parse_args()

    sys.path.insert(0, str(ENGINE / "audio_tools"))
    import narrate as N  # noqa: E402

    ep_dir = STUDIO / "townvid" / "episodes" / args.ep
    cs = importlib.util.spec_from_file_location("ep_config", str(ep_dir / "ep_config.py"))
    cfg = importlib.util.module_from_spec(cs)
    cs.loader.exec_module(cfg)
    clip_dir = ENGINE / "bounce" / "clips" / cfg.CLIP
    beats = json.loads((clip_dir / "plan.json").read_text(encoding="utf-8"))["beats"]
    act_map = getattr(cfg, "VOICE_ACTS", None)
    vcache = clip_dir / "audio" / "voice_cache_v5"
    take_cache = vcache / "takes"
    take_cache.mkdir(parents=True, exist_ok=True)

    huss = [CAV.load_mono_24k(SFX_DIR / ("huss_cc_%d.wav" % i)) for i in range(3)]

    ref_items = []
    for role, txt in REF_PROMPT_TEXT.items():
        v, p, r = ROLE_EDGE_VOICE[role]
        ref_items.append(("ref_" + role, txt, v, r, p))
    ref_raw = asyncio.run(CAV.synth_edge_batch(ref_items, vcache / "refs"))
    ref_wavs = {k[4:]: v for k, v in ref_raw.items()}

    jobs: list[dict] = []
    structs: list[dict] = []
    n_beats = len(beats)
    for bi, b in enumerate(beats):
        act = CAV.act_for_beat(bi, n_beats, act_map)
        ex_n, cfg_n, beat_gap, intra_gap = ACT_STYLE[act]
        lead, mid, trail = CAV.extract_huss_affixes(b["text"].split())
        spoken = " ".join(mid).strip()
        q_role = CAV.infer_quote_role(b["text"], b.get("speaker"))
        spans = CAV.split_beat_spans(spoken, q_role) if spoken else []
        entries = []
        for si, (txt, role) in enumerate(spans):
            chunks = split_sentences(txt) if role == "narrator" else [txt]
            ids = []
            for ci, ch in enumerate(chunks):
                if role == "narrator":
                    ex, cw = ex_n + (0.06 if ch.rstrip().endswith("!") else 0.0), cfg_n
                else:
                    ex, cw = DIALOGUE_STYLE.get(role, (0.7, 0.38))
                say = clean_say(ch)
                ref = REF_OF_ROLE.get(role, "narrator")
                h = hashlib.sha1(("%s|%s|%.2f|%.2f|%s" % (CB_TAG, ref, ex, cw, say)).encode()).hexdigest()[:14]
                jid = "b%02d_s%d_c%d" % (bi, si, ci)
                jobs.append(dict(id=jid, ref=ref, ex=round(ex, 2), cfg=round(cw, 2), say=say, out_name="%s_%s.wav" % (jid, h)))
                if role == "system":                      # key on-screen System lines must be word-perfect
                    jobs[-1].update(min_sim=0.96, tries=6)
                ids.append(jobs[-1]["out_name"])
            entries.append(dict(role=role, files=ids))
        structs.append(dict(bi=bi, act=act, gap=beat_gap, intra=intra_gap, lead=lead, mid=mid, trail=trail, spans=entries))
    # group by (ref, ex) so the remote prepares each speaker conditioning once per emotion level
    order = sorted(jobs, key=lambda j: (j["ref"], j["ex"], j["id"]))
    print("[viral_voice] %d beats -> %d Chatterbox takes (%d chars)" % (n_beats, len(jobs), sum(len(j["say"]) for j in jobs)), flush=True)
    if not args.assemble:
        run_remote(args.session, ref_wavs, order, take_cache)
    missing = [j["out_name"] for j in jobs if not (take_cache / j["out_name"]).exists()]
    if missing:
        raise RuntimeError("missing %d takes, e.g. %s" % (len(missing), missing[:3]))

    align = N.aligner()
    lead_s = 0.04
    chunks = [np.zeros(int(lead_s * SR), np.float32)]
    words, times = [], []
    pos = lead_s
    unaligned = 0
    for st in structs:
        bi = st["bi"]
        parts = []
        lead_dur = 0.0
        lead_rel = []
        if st["lead"]:
            h_arr, lead_rel = build_huss(len(st["lead"]), huss, cold_open=(bi == 0))
            parts.append(h_arr)
            lead_dur = len(h_arr) / SR
        elif st["act"] == "low" and bi % 2 == 0:
            br = CAV.make_soft_breath(SR, dur=0.12, gain=0.025, seed=200 + bi)
            pz = np.zeros(int(0.03 * SR), np.float32)
            parts += [br, pz]
            lead_dur = (len(br) + len(pz)) / SR
        sp_parts = []
        for k, sp in enumerate(st["spans"]):
            role = sp["role"]
            for ci, fn in enumerate(sp["files"]):
                a = CAV.trim_speech(CAV.load_mono_24k(take_cache / fn), SR)
                a = lift(a, LIFT.get(role, 1.10))
                a = CAV.rms_match(a, target_rms=0.150 if role != "narrator" else 0.145)
                if role == "villain" and len(a) > 32:
                    lb = np.convolve(a, np.ones(26, np.float32) / 26.0, mode="same")
                    a = np.clip(a + 0.22 * lb, -0.97, 0.97).astype(np.float32)
                sp_parts.append(a)
                if ci < len(sp["files"]) - 1:
                    sp_parts.append(np.zeros(int(0.05 * SR), np.float32))
            if k < len(st["spans"]) - 1:
                sp_parts.append(np.zeros(int(st["intra"] * SR), np.float32))
        speech = N.tidy(np.concatenate(sp_parts), SR, max_pause=0.24) if sp_parts else np.zeros(0, np.float32)
        if len(speech):
            parts.append(speech)
        sp_dur = len(speech) / SR
        trail_rel = []
        if st["trail"]:
            pre = np.zeros(int(0.10 * SR), np.float32)
            t_arr, t_rel = build_huss(len(st["trail"]), huss, cold_open=False)
            off = lead_dur + sp_dur + len(pre) / SR
            trail_rel = [(a + off, b + off) for a, b in t_rel]
            parts += [pre, t_arr]
        full = np.concatenate(parts) if parts else np.zeros(int(0.2 * SR), np.float32)
        f = min(int(0.008 * SR), len(full) // 4)
        if f > 2:
            full[:f] *= np.linspace(0, 1, f, dtype=np.float32)
            full[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
        b_dur = len(full) / SR
        for tok, (a, b) in zip(st["lead"], lead_rel):
            words.append(tok)
            times.append([round(pos + a, 3), round(pos + b, 3)])
        if st["mid"]:
            T = align(speech, st["mid"])
            unaligned += sum(1 for x in T if x is None)
            T = N.fill(T, st["mid"], max(0.05, sp_dur))
            for tok, (a, b) in zip(st["mid"], T):
                words.append(tok)
                times.append([round(pos + lead_dur + a, 3), round(pos + lead_dur + b, 3)])
        for tok, (a, b) in zip(st["trail"], trail_rel):
            words.append(tok)
            times.append([round(pos + a, 3), round(pos + b, 3)])
        chunks.append(full)
        gap = st["gap"] if bi < n_beats - 1 else 0.6
        chunks.append(np.zeros(int(gap * SR), np.float32))
        pos += b_dur + gap
        print("[viral_voice] b%02d [%-6s] dur=%5.2fs | %s" % (bi, st["act"], b_dur, beats[bi]["text"][:64]), flush=True)
    for i in range(1, len(times)):
        times[i][0] = max(times[i][0], round(times[i - 1][0] + 0.03, 3))
        times[i][1] = max(times[i][1], round(times[i][0] + 0.02, 3))
    script_words = (clip_dir / "script.txt").read_text(encoding="utf-8").split()
    if words != script_words:
        raise RuntimeError("word mismatch %d vs %d" % (len(words), len(script_words)))
    raw = np.concatenate(chunks)
    total = round(len(raw) / SR, 3)
    aud = clip_dir / "audio"
    dry, vo, vraw = aud / "vo_dry.wav", aud / "vo.wav", aud / "vo_raw.wav"
    sf.write(str(dry), raw, SR)
    af = ("highpass=f=70,equalizer=f=120:t=q:w=1.0:g=2.0,equalizer=f=320:t=q:w=1.2:g=-2.0,"
          "equalizer=f=3200:t=q:w=1.2:g=2.4,equalizer=f=7000:t=q:w=2.0:g=-1.6,equalizer=f=11000:t=q:w=1.0:g=1.2,"
          "acompressor=threshold=-21dB:ratio=2.6:attack=7:release=110:makeup=2.0,alimiter=limit=0.94")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dry), "-af", af, "-ar", "48000", "-ac", "1", str(vo)], check=True)
    subprocess.run(["cp", "-f", str(vo), str(vraw)], check=True)
    (clip_dir / "timings.json").write_text(json.dumps({"words": words, "times": times, "duration": total}), encoding="utf-8")
    rep_p = take_cache / "asr_report_all.json"
    if rep_p.exists():
        rep = json.loads(rep_p.read_text())
        names = {j["out_name"] for j in jobs}
        sims = [v["sim"] for k, v in rep.items() if k in names]
        low = sorted(((v["sim"], k) for k, v in rep.items() if k in names))[:8]
        if sims:
            print("[viral_voice] ASR similarity mean=%.3f min=%.3f; lowest: %s" % (float(np.mean(sims)), min(sims), low), flush=True)
    print("[viral_voice] DONE %d words, unaligned=%d, runtime %.2fs (%.1f wpm)" % (
        len(words), unaligned, total, len(words) / (total / 60.0)), flush=True)


def build_huss(count: int, jabs: list[np.ndarray], cold_open: bool = False):
    lead_pad = 0.03
    tail = 0.16 if cold_open else 0.06
    last = jabs[min(count - 1, len(jabs) - 1)]
    total = lead_pad + (count - 1) * HUSS_STEP + len(last) / SR + tail
    buf = np.zeros(int(round(total * SR)), np.float32)
    out = []
    for k in range(count):
        jab = jabs[min(k, len(jabs) - 1)]
        t_on = lead_pad + k * HUSS_STEP
        i = int(round(t_on * SR))
        m = min(len(jab), len(buf) - i)
        buf[i:i + m] += jab[:m] * (0.80, 0.86, 0.94)[min(k, 2)]
        out.append((round(t_on, 3), round(min(total - 0.01, t_on + len(jab) / SR), 3)))
    return np.clip(buf, -0.96, 0.96).astype(np.float32), out


if __name__ == "__main__":
    main()
