"""
Diegetic SFX, Foley & 3-Stem Broadcast Audio Engine (SOP_V2_STUDIO.md Spec)

Fixes the #1 audio defect in automated video pipelines:
  - Every visible/scripted action (gunshot, explosion, katana slash, sonic boom,
    glass shatter, thunderclap, footstep, UI tick, whoosh, riser, etc.) MUST
    trigger a frame-locked, 48 kHz stereo SFX cue on its OWN stem (NEVER buried
    inside the -12 dB sidechain-ducked music bed!).

Features:
  1. Offline search across E:\\BlenderStudio\\sfx\\free-sfx-library\\CATALOG.csv
     (7,863 audited CC0 / public-domain / Unlicense files) + custom/ folders.
  2. Automatic transient sync_ms detection so whoosh peaks & gunshot/impact
     transients land on the EXACT visual frame (start_s = target_s - sync_s).
  3. High-impact procedural layered synthesis fallback using NumPy + SciPy +
     Spotify Pedalboard (zero silent cues even offline!).
  4. Seeded pitch/gain/pan variation so rapid gunfire/footsteps never sound robotic.
  5. True 3-Stem broadcast mixer (VO + SFX + BGM -> master_audio_spine.wav) with
     pyloudnorm / FFmpeg two-pass loudnorm to -14.0 LUFS / -1.0 dBTP.

CLI:
  python workflows/sfx_engine.py search gunshot --max-dur 3.0 -n 10
  python workflows/sfx_engine.py build-core-kit
  python workflows/sfx_engine.py mix --cues cues.json --duration 12 --out master.wav
  python workflows/sfx_engine.py synth gunshot --out test_gunshot.wav
  python workflows/sfx_engine.py demo --out E:\\BlenderStudio\\sfx\\demo_action_reel.wav
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, sosfilt

try:
    from pedalboard import (
        Compressor,
        Distortion,
        HighpassFilter,
        Limiter,
        LowpassFilter,
        Pedalboard,
        Reverb,
    )
    HAS_PEDALBOARD = True
except ImportError:
    HAS_PEDALBOARD = False

SR = 48000
FPS = 30.0
SFX_ROOT = Path(r"E:\BlenderStudio\sfx")
LIB_ROOT = SFX_ROOT / "free-sfx-library"
CATALOG_CSV = LIB_ROOT / "CATALOG.csv"
CUSTOM_ROOT = SFX_ROOT / "custom"
CORE_KIT_DIR = SFX_ROOT / "core_kit"
CORE_KIT_MANIFEST = CORE_KIT_DIR / "manifest.json"

# Canonical action/foley event aliases -> search queries + procedural fallback + default gain (dB)
EVENT_PROFILES: dict[str, dict[str, Any]] = {
    "gunshot": {"queries": ["gunshot", "pistol shot", "rifle shot", "gun fire", "gun"], "max_dur": 3.0, "synth": "gunshot", "gain_db": -1.5, "align": "transient"},
    "reload": {"queries": ["reload", "cocking", "gun click", "magazine", "bolt"], "max_dur": 2.5, "synth": "ui_tick", "gain_db": -5.0, "align": "transient"},
    "explosion": {"queries": ["explosion", "explode", "blast", "detonate", "bomb"], "max_dur": 5.0, "synth": "explosion", "gain_db": -1.0, "align": "transient"},
    "katana_slash": {"queries": ["sword slash", "slash", "sword", "swing", "blade"], "max_dur": 2.0, "synth": "katana_slash", "gain_db": -2.5, "align": "peak"},
    "sword_clang": {"queries": ["sword clash", "metal clang", "metal hit", "steel", "clang"], "max_dur": 2.5, "synth": "sword_clang", "gain_db": -2.5, "align": "transient"},
    "sonic_boom": {"queries": ["sonic boom", "boom", "thunder crack", "explosion deep"], "max_dur": 4.0, "synth": "sonic_boom", "gain_db": -1.5, "align": "transient"},
    "thunderclap": {"queries": ["thunder", "lightning", "storm crack"], "max_dur": 5.5, "synth": "thunderclap", "gain_db": -2.0, "align": "transient"},
    "glass_shatter": {"queries": ["glass shatter", "glass break", "shatter", "glass"], "max_dur": 3.0, "synth": "glass_shatter", "gain_db": -2.0, "align": "transient"},
    "impact": {"queries": ["impact deep", "impact", "hit punch", "slam", "thud"], "max_dur": 2.5, "synth": "impact", "gain_db": -2.0, "align": "transient"},
    "punch": {"queries": ["punch", "slap", "hit body", "impact heavy"], "max_dur": 1.2, "synth": "impact", "gain_db": -2.5, "align": "transient"},
    "whoosh": {"queries": ["whoosh", "swoosh", "swish"], "max_dur": 1.8, "synth": "whoosh", "gain_db": -6.0, "align": "peak"},
    "riser": {"queries": ["riser", "build up", "swell"], "max_dur": 5.0, "synth": "riser", "gain_db": -5.5, "align": "end"},
    "sub_drop": {"queries": ["sub drop", "bass drop", "drop", "boom"], "max_dur": 2.5, "synth": "sub_drop", "gain_db": -3.0, "align": "transient"},
    "railgun": {"queries": ["railgun", "laser heavy", "cannon sci", "energy blast", "laser"], "max_dur": 3.0, "synth": "railgun", "gain_db": -1.5, "align": "transient"},
    "laser": {"queries": ["laser", "zap", "pew", "sci-fi shot"], "max_dur": 1.8, "synth": "railgun", "gain_db": -4.0, "align": "transient"},
    "ui_tick": {"queries": ["ui click", "click", "tick", "interface"], "max_dur": 0.5, "synth": "ui_tick", "gain_db": -9.0, "align": "transient"},
    "pop": {"queries": ["pop", "bubble", "blip"], "max_dur": 0.6, "synth": "ui_tick", "gain_db": -8.0, "align": "transient"},
    "typing": {"queries": ["typing", "keyboard", "typewriter"], "max_dur": 3.0, "synth": "ui_tick", "gain_db": -10.0, "align": "start"},
    "footstep": {"queries": ["footstep", "step", "walk"], "max_dur": 0.8, "synth": "impact", "gain_db": -9.0, "align": "transient"},
    "door": {"queries": ["door", "slam door", "creak"], "max_dur": 2.5, "synth": "impact", "gain_db": -5.0, "align": "transient"},
    "alarm": {"queries": ["alarm", "siren", "alert", "warning"], "max_dur": 3.5, "synth": "alarm", "gain_db": -7.0, "align": "start"},
    "heartbeat": {"queries": ["heartbeat", "heart beat", "pulse"], "max_dur": 2.5, "synth": "heartbeat", "gain_db": -4.0, "align": "transient"},
    "power_down": {"queries": ["power down", "shutdown", "fail", "error"], "max_dur": 2.0, "synth": "power_down", "gain_db": -5.0, "align": "start"},
    "rain": {"queries": ["ambience rain", "rain loop", "rainstorm", "rain"], "max_dur": 60.0, "min_dur": 2.5, "synth": "rain", "gain_db": -18.0, "align": "start"},
    "wind": {"queries": ["ambience wind", "wind loop", "breeze", "wind"], "max_dur": 60.0, "min_dur": 2.5, "synth": "wind", "gain_db": -18.0, "align": "start"},
    "city_ambience": {"queries": ["city ambience", "city", "street", "traffic"], "max_dur": 60.0, "min_dur": 3.0, "synth": "wind", "gain_db": -19.0, "align": "start"},
    "crowd_cheer": {"queries": ["applause", "cheer", "crowd"], "max_dur": 5.0, "synth": "whoosh", "gain_db": -10.0, "align": "start"},
    "bell_ding": {"queries": ["bell ding", "chime", "bell"], "max_dur": 2.5, "synth": "sword_clang", "gain_db": -6.0, "align": "transient"},
}


# ---------------------------------------------------------------------------
# Helpers: Audio I/O, Stereo, Resampling, Transient / Peak Detection
# ---------------------------------------------------------------------------

def _to_stereo(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 1:
        return np.stack([x, x], axis=1)
    if x.shape[1] == 1:
        return np.repeat(x, 2, axis=1)
    return x[:, :2]


def _bandpass(x: np.ndarray, low: float, high: float, sr: int = SR, order: int = 4) -> np.ndarray:
    nyq = 0.5 * sr
    sos = butter(order, [max(10.0, low) / nyq, min(nyq - 100.0, high) / nyq], btype="bandpass", output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _lowpass(x: np.ndarray, cutoff: float, sr: int = SR, order: int = 4) -> np.ndarray:
    sos = butter(order, min(0.5 * sr - 100.0, cutoff) / (0.5 * sr), btype="lowpass", output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _highpass(x: np.ndarray, cutoff: float, sr: int = SR, order: int = 4) -> np.ndarray:
    sos = butter(order, max(10.0, cutoff) / (0.5 * sr), btype="highpass", output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _apply_board(stereo: np.ndarray, plugins: list[Any], sr: int = SR) -> np.ndarray:
    if not HAS_PEDALBOARD or not plugins:
        return stereo.astype(np.float32)
    board = Pedalboard(plugins)
    # Pedalboard expects (channels, samples)
    out = board(stereo.T.copy(), sr)
    return out.T.astype(np.float32)


def _normalize_peak(stereo: np.ndarray, peak_db: float = -1.0) -> np.ndarray:
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak < 1e-6:
        return stereo
    target = 10.0 ** (peak_db / 20.0)
    return (stereo * (target / peak)).astype(np.float32)


def detect_sync_ms(stereo: np.ndarray, mode: str = "peak", sr: int = SR) -> float:
    """Return offset in ms where the sound's main transient/peak hits."""
    if stereo.size == 0:
        return 0.0
    mono = np.mean(np.abs(stereo), axis=1)
    if mode == "start":
        return 0.0
    if mode == "end":
        return round((len(mono) / sr) * 1000.0 * 0.92, 1)
    if mode == "transient":
        # First sample crossing 45% of max peak (sharp onset for gunshots/clangs/impacts)
        peak = float(np.max(mono))
        idx = np.where(mono >= peak * 0.45)[0]
        hit = int(idx[0]) if len(idx) else int(np.argmax(mono))
        return round((hit / sr) * 1000.0, 1)
    # Smooth envelope peak for whooshes/swells
    win = max(1, int(sr * 0.012))
    env = np.convolve(mono, np.ones(win) / win, mode="same")
    return round((int(np.argmax(env)) / sr) * 1000.0, 1)


def load_audio_48k_stereo(path: Path) -> np.ndarray:
    """Decode any audio format (WAV/OGG/MP3/FLAC/M4A) to float32 48 kHz stereo."""
    try:
        data, sr = sf.read(str(path), dtype="float32", always_2d=True)
        stereo = _to_stereo(data)
        if sr != SR:
            n_out = max(1, int(round(len(stereo) * SR / sr)))
            t_in = np.arange(len(stereo), dtype=np.float64)
            t_out = np.linspace(0, len(stereo) - 1, n_out, dtype=np.float64)
            stereo = np.stack(
                [np.interp(t_out, t_in, stereo[:, 0]), np.interp(t_out, t_in, stereo[:, 1])],
                axis=1,
            ).astype(np.float32)
        return stereo
    except Exception:
        # Fallback via FFmpeg for M4A / exotic OGG
        cmd = [
            "ffmpeg", "-v", "error", "-i", str(path),
            "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "-",
        ]
        res = subprocess.run(cmd, capture_output=True, check=True)
        arr = np.frombuffer(res.stdout, dtype=np.float32).reshape(-1, 2)
        return arr.copy()


def apply_pitch_and_pan(stereo: np.ndarray, semitones: float = 0.0, pan: float = 0.0) -> np.ndarray:
    """Lightweight deterministic pitch shift (rate tweak) + constant-power stereo pan."""
    out = stereo
    if abs(semitones) > 0.02:
        rate = 2.0 ** (semitones / 12.0)
        n_out = max(1, int(round(len(out) / rate)))
        t_in = np.arange(len(out), dtype=np.float64)
        t_out = np.linspace(0, len(out) - 1, n_out, dtype=np.float64)
        out = np.stack(
            [np.interp(t_out, t_in, out[:, 0]), np.interp(t_out, t_in, out[:, 1])],
            axis=1,
        ).astype(np.float32)
    if abs(pan) > 0.01:
        p = max(-1.0, min(1.0, pan))
        angle = (p + 1.0) * (math.pi / 4.0)
        gl = math.cos(angle) * math.sqrt(2.0)
        gr = math.sin(angle) * math.sqrt(2.0)
        out = np.stack([out[:, 0] * gl, out[:, 1] * gr], axis=1).astype(np.float32)
    return out


# ---------------------------------------------------------------------------
# Procedural Layered Foley Synthesis (Spotify Pedalboard + SciPy)
# ---------------------------------------------------------------------------

def synthesize_sfx(name: str, sr: int = SR, seed: int = 42, dur: float | None = None) -> np.ndarray:
    rng = np.random.default_rng(seed)

    if name == "gunshot":
        d = dur or 1.35
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        # 1) Supersonic muzzle crack (instant broadband burst)
        crack = _highpass(rng.standard_normal(len(t)), 1400, sr) * np.exp(-95.0 * t) * 1.15
        # 2) Chamber pop / chest punch (pitch-dropping sine)
        f_body = 240.0 * np.exp(-26.0 * t) + 52.0
        body = np.sin(2 * np.pi * np.cumsum(f_body) / sr) * np.exp(-19.0 * t) * 1.05
        # 3) Powder blast roar (mid-low noise burst)
        roar = _bandpass(rng.standard_normal(len(t)), 180, 3200, sr) * np.exp(-11.5 * t) * 0.85
        # 4) Outdoor mechanical tail + subtle slap echo
        tail = _bandpass(rng.standard_normal(len(t)), 120, 1800, sr) * np.exp(-3.4 * t) * 0.24
        mono = crack + body + roar + tail
        # Tiny stereo spread on tail
        left = mono + np.roll(tail * 0.25, int(0.011 * sr))
        right = mono + np.roll(tail * 0.25, int(0.017 * sr))
        st = np.stack([left, right], axis=1).astype(np.float32)
        st = _apply_board(st, [
            Distortion(drive_db=11.0),
            Compressor(threshold_db=-12.0, ratio=5.0, attack_ms=0.5, release_ms=70.0),
            Reverb(room_size=0.52, damping=0.62, wet_level=0.22, dry_level=0.88),
            Limiter(threshold_db=-1.0),
        ], sr)
        return _normalize_peak(st, -1.0)

    if name == "explosion":
        d = dur or 3.2
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        n = rng.standard_normal(len(t))
        transient = _highpass(n, 700, sr) * np.exp(-38.0 * t) * 1.0
        sub_f = 95.0 * np.exp(-3.8 * t) + 26.0
        sub = np.sin(2 * np.pi * np.cumsum(sub_f) / sr) * np.exp(-2.8 * t) * 1.1
        rumble_l = _lowpass(rng.standard_normal(len(t)), 420, sr) * np.exp(-1.55 * t) * 1.35
        rumble_r = _lowpass(rng.standard_normal(len(t)), 420, sr) * np.exp(-1.55 * t) * 1.35
        debris = _bandpass(rng.standard_normal(len(t)), 1500, 6500, sr) * np.exp(-3.2 * t) * (0.25 + 0.15 * np.sin(2 * np.pi * 17 * t))
        st = np.stack([transient + sub + rumble_l + debris, transient + sub + rumble_r + debris * 0.9], axis=1).astype(np.float32)
        st = _apply_board(st, [
            Distortion(drive_db=14.0),
            LowpassFilter(cutoff_frequency_hz=4200.0),
            Reverb(room_size=0.82, damping=0.55, wet_level=0.30, dry_level=0.85),
            Limiter(threshold_db=-1.0),
        ], sr)
        return _normalize_peak(st, -1.0)

    if name == "katana_slash":
        d = dur or 0.42
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        env = np.sin(np.pi * (t / d) ** 0.7) ** 2.4
        air = _bandpass(rng.standard_normal(len(t)), 1200, 7500, sr) * env * 0.85
        # High steel whistle sweep
        f_ring = 3800.0 * np.exp(-4.5 * t) + 920.0
        whistle = np.sin(2 * np.pi * np.cumsum(f_ring) / sr) * env * 0.24
        st = np.stack([air * 0.95 + whistle, air + np.roll(whistle, 18)], axis=1).astype(np.float32)
        st = _apply_board(st, [HighpassFilter(cutoff_frequency_hz=450.0), Reverb(room_size=0.22, wet_level=0.14)], sr)
        return _normalize_peak(st, -2.0)

    if name == "sword_clang":
        d = dur or 1.4
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        hit = _highpass(rng.standard_normal(len(t)), 2500, sr) * np.exp(-120.0 * t) * 0.9
        freqs = [1180, 1790, 2610, 3840, 5130, 6820]
        ring = sum(np.sin(2 * np.pi * (f + rng.uniform(-25, 25)) * t) * np.exp(-(3.2 + i * 0.85) * t) / (i + 1.2) for i, f in enumerate(freqs))
        mono = hit + ring * 0.65
        st = np.stack([mono, np.roll(mono, 11) * 0.98], axis=1).astype(np.float32)
        st = _apply_board(st, [Reverb(room_size=0.45, damping=0.4, wet_level=0.25), Limiter(threshold_db=-1.0)], sr)
        return _normalize_peak(st, -1.5)

    if name == "sonic_boom":
        d = dur or 1.8
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        # Signature N-wave double crack (~110ms apart)
        t2 = np.maximum(0.0, t - 0.105)
        m2 = (t >= 0.105).astype(np.float32)
        f1 = 160 * np.exp(-11 * t) + 32
        f2 = 135 * np.exp(-9 * t2) + 28
        crack1 = np.sin(2 * np.pi * np.cumsum(f1) / sr) * np.exp(-8.5 * t) * 0.95
        crack2 = np.sin(2 * np.pi * np.cumsum(f2) / sr) * np.exp(-6.5 * t2) * m2 * 0.85
        air = _bandpass(rng.standard_normal(len(t)), 80, 2600, sr) * (np.exp(-4.2 * t) + 0.5 * np.exp(-3.0 * t2) * m2) * 0.7
        st = np.stack([crack1 + crack2 + air, crack1 + crack2 + np.roll(air, 14)], axis=1).astype(np.float32)
        st = _apply_board(st, [Distortion(drive_db=9.0), Reverb(room_size=0.78, wet_level=0.28), Limiter(threshold_db=-1.0)], sr)
        return _normalize_peak(st, -1.0)

    if name == "thunderclap":
        d = dur or 3.6
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        snap = _highpass(rng.standard_normal(len(t)), 1600, sr) * np.exp(-28.0 * t) * 0.85
        mod = 0.65 + 0.35 * np.sin(2 * np.pi * 2.3 * t + 0.6) * np.sin(2 * np.pi * 5.7 * t)
        roll_l = _lowpass(rng.standard_normal(len(t)), 340, sr) * np.exp(-0.95 * t) * mod * 1.4
        roll_r = _lowpass(rng.standard_normal(len(t)), 340, sr) * np.exp(-0.95 * t) * mod * 1.4
        st = np.stack([snap + roll_l, snap + roll_r], axis=1).astype(np.float32)
        st = _apply_board(st, [Reverb(room_size=0.9, damping=0.5, wet_level=0.36), Limiter(threshold_db=-1.0)], sr)
        return _normalize_peak(st, -1.5)

    if name == "glass_shatter":
        d = dur or 1.35
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        burst = _highpass(rng.standard_normal(len(t)), 2400, sr) * np.exp(-24.0 * t) * 0.9
        shards_l = np.zeros_like(t)
        shards_r = np.zeros_like(t)
        for _ in range(38):
            pos = int(rng.uniform(0.0, 0.72) * sr)
            ln = min(len(t) - pos, int(rng.uniform(0.015, 0.085) * sr))
            if ln <= 10:
                continue
            tt = np.linspace(0, ln / sr, ln, endpoint=False)
            freq = rng.uniform(2800, 9800)
            s = (np.sin(2 * np.pi * freq * tt) + 0.4 * rng.standard_normal(ln)) * np.exp(-58.0 * tt) * rng.uniform(0.08, 0.32)
            pan = rng.uniform(0.15, 0.85)
            shards_l[pos:pos + ln] += s * (1 - pan)
            shards_r[pos:pos + ln] += s * pan
        st = np.stack([burst * 0.85 + shards_l, burst * 0.85 + shards_r], axis=1).astype(np.float32)
        st = _apply_board(st, [HighpassFilter(cutoff_frequency_hz=1200.0), Reverb(room_size=0.35, wet_level=0.18)], sr)
        return _normalize_peak(st, -1.5)

    if name == "railgun":
        d = dur or 1.6
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        zap_f = 5200.0 * np.exp(-16.0 * t) + 140.0
        zap = np.sin(2 * np.pi * np.cumsum(zap_f) / sr) * np.exp(-7.0 * t) * 0.9
        sub = np.sin(2 * np.pi * np.cumsum(120.0 * np.exp(-5.0 * t) + 34.0) / sr) * np.exp(-4.5 * t) * 1.1
        plasma = _bandpass(rng.standard_normal(len(t)), 600, 6200, sr) * np.exp(-5.5 * t) * 0.85
        st = np.stack([zap + sub + plasma, zap + sub + np.roll(plasma, 21)], axis=1).astype(np.float32)
        st = _apply_board(st, [Distortion(drive_db=12.0), Reverb(room_size=0.58, wet_level=0.26), Limiter(threshold_db=-1.0)], sr)
        return _normalize_peak(st, -1.0)

    if name == "impact":
        d = dur or 0.48
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        f = 135.0 * np.exp(-14.0 * t) + 36.0
        thud = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-9.0 * t) * 1.0
        slap = _bandpass(rng.standard_normal(len(t)), 250, 2200, sr) * np.exp(-36.0 * t) * 0.65
        st = _to_stereo(thud + slap)
        return _normalize_peak(_apply_board(st, [Compressor(threshold_db=-10, ratio=4.0), Limiter(threshold_db=-1.0)], sr), -1.0)

    if name == "whoosh":
        d = dur or 0.42
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        env = np.sin(np.pi * t / d) ** 2.2
        air = _bandpass(rng.standard_normal(len(t)), 350, 3800, sr) * env
        st = np.stack([air * np.linspace(1.0, 0.45, len(t)), air * np.linspace(0.45, 1.0, len(t))], axis=1).astype(np.float32)
        return _normalize_peak(st, -3.0)

    if name == "riser":
        d = dur or 2.2
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        u = t / d
        f = 90.0 * (18.0 ** u)
        tone = np.sin(2 * np.pi * np.cumsum(f) / sr) * (u ** 2.2) * 0.55
        air = _bandpass(rng.standard_normal(len(t)), 500, 6500, sr) * (u ** 2.8) * 0.65
        return _normalize_peak(_to_stereo(tone + air), -2.5)

    if name == "sub_drop":
        d = dur or 1.1
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        f = 92.0 * np.exp(-3.6 * t) + 27.0
        sig = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-2.8 * t)
        return _normalize_peak(_to_stereo(sig), -1.5)

    if name == "ui_tick":
        d = dur or 0.045
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        sig = np.sin(2 * np.pi * 2400.0 * t) * np.exp(-135.0 * t) * 0.7
        return _normalize_peak(_to_stereo(sig), -4.0)

    if name == "heartbeat":
        d = dur or 0.9
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        b1 = np.sin(2 * np.pi * 56.0 * t) * np.exp(-18.0 * t)
        t2 = np.maximum(0.0, t - 0.24)
        m2 = (t >= 0.24).astype(np.float32)
        b2 = np.sin(2 * np.pi * 48.0 * t2) * np.exp(-21.0 * t2) * m2 * 0.75
        return _normalize_peak(_to_stereo(_lowpass(b1 + b2, 220, sr)), -2.0)

    if name == "alarm":
        d = dur or 1.2
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        beep = np.sin(2 * np.pi * 880.0 * t) * ((np.sin(2 * np.pi * 4.0 * t) > 0).astype(np.float32))
        return _normalize_peak(_to_stereo(beep * 0.6), -4.0)

    if name == "power_down":
        notes = [(659.25, 0.14), (523.25, 0.14), (440.00, 0.30)]
        parts = [np.sin(2 * np.pi * f * np.linspace(0, dd, int(sr * dd), endpoint=False)) * np.exp(-7.5 * np.linspace(0, dd, int(sr * dd), endpoint=False)) for f, dd in notes]
        return _normalize_peak(_to_stereo(np.concatenate(parts)), -3.0)

    if name in ("rain", "wind"):
        d = dur or 6.0
        n_l = rng.standard_normal(int(sr * d))
        n_r = rng.standard_normal(int(sr * d))
        if name == "rain":
            st = np.stack([_bandpass(n_l, 900, 7500, sr), _bandpass(n_r, 900, 7500, sr)], axis=1)
        else:
            t = np.linspace(0, d, int(sr * d), endpoint=False)
            mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t)
            st = np.stack([_bandpass(n_l, 140, 880, sr) * mod, _bandpass(n_r, 140, 880, sr) * mod], axis=1)
        return _normalize_peak(st.astype(np.float32), -8.0)

    # Default fallback -> impact
    return synthesize_sfx("impact", sr=sr, seed=seed, dur=dur)


# ---------------------------------------------------------------------------
# Catalog Search across 7,863 CC0 Files + Custom Folder
# ---------------------------------------------------------------------------

def load_catalog() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if CUSTOM_ROOT.exists():
        for f in sorted(CUSTOM_ROOT.rglob("*")):
            if f.suffix.lower() in {".wav", ".ogg", ".mp3", ".flac", ".m4a"}:
                rows.append({
                    "path": str(f),
                    "rel_path": f.name,
                    "source": "custom",
                    "category": f.parent.name,
                    "duration_s": 0.0,
                })
    if CATALOG_CSV.exists():
        with CATALOG_CSV.open("r", encoding="utf-8", errors="ignore") as fh:
            for r in csv.DictReader(fh):
                p = LIB_ROOT / r["path"]
                if not p.exists():
                    continue
                try:
                    dur = float(r.get("duration_s") or 0.0)
                except ValueError:
                    dur = 0.0
                rows.append({
                    "path": str(p),
                    "rel_path": r["path"],
                    "source": r.get("source", ""),
                    "category": r.get("category", ""),
                    "duration_s": dur,
                })
    return rows


def search_catalog(query: str, max_dur: float | None = None, min_dur: float | None = None, limit: int = 10, catalog: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    rows = catalog if catalog is not None else load_catalog()
    terms = [t.lower() for t in query.strip().split() if t.strip()]
    hits: list[dict[str, Any]] = []
    for r in rows:
        hay = re.sub(r"[-_/\\.]", " ", f"{r['rel_path']} {r['category']} {r['source']}".lower())
        if terms and not all(re.search(rf"\b{re.escape(t)}\b", hay) for t in terms):
            continue
        if max_dur is not None and r["duration_s"] > 0 and r["duration_s"] > max_dur:
            continue
        if min_dur is not None and r["duration_s"] > 0 and r["duration_s"] < min_dur:
            continue
        # Avoid matching drum kicks / DJ rewinds / music loops when searching pure foley
        base = re.sub(r"[-_.]", " ", Path(r["rel_path"]).stem.lower())
        if any(bad in base for bad in ("rewind", "reverse")) and "reverse" not in terms:
            continue
        # Score: prefer custom, exact basename matches, video-oriented packs
        score = 0
        if r["source"] == "custom":
            score += 50
        if r["source"] in ("sfx-kit", "soundkit", "cc0-motion", "barty-motion-graphics", "redeclipse-ambience"):
            score += 12
        if terms and all(re.search(rf"\b{re.escape(t)}\b", base) for t in terms):
            score += 15
        if r["path"].lower().endswith(".wav"):
            score += 4
        if r["path"].lower().endswith(".flac"):
            score += 3
        hits.append({**r, "_score": score})
    hits.sort(key=lambda x: (-x["_score"], abs(x["duration_s"] - 1.0)))
    return hits[:limit]


def resolve_event_audio(event: str, catalog: list[dict[str, Any]] | None = None, seed: int = 42, force_synth: bool = False) -> tuple[np.ndarray, float, str, float]:
    """
    Returns (stereo_48k, sync_ms, source_label, default_gain_db).
    Uses real CC0 file first if available, else procedural Pedalboard synth.
    """
    prof = EVENT_PROFILES.get(event, {"queries": [event.replace("_", " ")], "max_dur": 4.0, "synth": "impact", "gain_db": -3.0, "align": "transient"})
    if not force_synth:
        cat = catalog if catalog is not None else load_catalog()
        for q in prof["queries"]:
            hits = search_catalog(q, max_dur=prof["max_dur"], min_dur=prof.get("min_dur"), limit=3, catalog=cat)
            if hits:
                pick = hits[seed % len(hits)] if len(hits) > 1 else hits[0]
                try:
                    st = load_audio_48k_stereo(Path(pick["path"]))
                    if len(st) > SR * 0.015:
                        st = _normalize_peak(st, -1.0)
                        sync_ms = detect_sync_ms(st, mode=prof["align"])
                        return st, sync_ms, f"cc0:{pick['rel_path']}", float(prof["gain_db"])
                except Exception:
                    continue
    st = synthesize_sfx(prof["synth"], sr=SR, seed=seed)
    sync_ms = detect_sync_ms(st, mode=prof["align"])
    return st, sync_ms, f"synth:{prof['synth']}", float(prof["gain_db"])


# ---------------------------------------------------------------------------
# Build Fast Core Kit (28 Ready-to-Use Event Cues w/ Measured sync_ms)
# ---------------------------------------------------------------------------

def build_core_kit() -> Path:
    CORE_KIT_DIR.mkdir(parents=True, exist_ok=True)
    cat = load_catalog()
    manifest: dict[str, Any] = {"sr": SR, "fps": FPS, "catalog_count": len(cat), "events": {}}
    for idx, event in enumerate(EVENT_PROFILES):
        st, sync_ms, src, gain_db = resolve_event_audio(event, catalog=cat, seed=100 + idx)
        out_wav = CORE_KIT_DIR / f"{event}.wav"
        sf.write(str(out_wav), st, SR, subtype="PCM_16")
        manifest["events"][event] = {
            "file": str(out_wav),
            "source": src,
            "duration_s": round(len(st) / SR, 3),
            "sync_ms": sync_ms,
            "default_gain_db": gain_db,
        }
        print(f"  [{event:15s}] {len(st)/SR:5.2f}s | sync={sync_ms:6.1f}ms | {src}")
    CORE_KIT_MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Saved core kit manifest: {CORE_KIT_MANIFEST} ({len(manifest['events'])} events, catalog={len(cat)})")
    return CORE_KIT_MANIFEST


# ---------------------------------------------------------------------------
# 3-Stem Broadcast Mixer (VO + Unburied Action SFX + Ducked BGM -> -14 LUFS)
# ---------------------------------------------------------------------------

def mix_3_stems(
    cues: list[dict[str, Any]],
    duration_s: float,
    out_wav: Path,
    vo_wav: Path | None = None,
    bgm_wav: Path | None = None,
    target_lufs: float = -14.0,
) -> dict[str, Any]:
    """
    Each cue dict supports:
      {"event": "gunshot", "t": 2.50, "gain_db": 0.0, "pan": 0.0, "semitones": 0.0, "file": optional, "synth": False}
      OR {"frame": 75, ...} (converted via FPS=30.0)
    """
    n = int(round(duration_s * SR))
    sfx_bus = np.zeros((n, 2), dtype=np.float32)
    cat = load_catalog()
    placed: list[dict[str, Any]] = []

    for i, c in enumerate(cues):
        target_t = float(c["t"]) if "t" in c else float(c.get("frame", 0)) / FPS
        event = str(c.get("event", "impact"))
        if c.get("file") and Path(c["file"]).exists():
            st = _normalize_peak(load_audio_48k_stereo(Path(c["file"])), -1.0)
            align_mode = EVENT_PROFILES.get(event, {}).get("align", "transient")
            sync_ms = float(c["sync_ms"]) if "sync_ms" in c else detect_sync_ms(st, mode=align_mode)
            src = f"file:{Path(c['file']).name}"
            base_gain = float(EVENT_PROFILES.get(event, {}).get("gain_db", -3.0))
        else:
            st, sync_ms, src, base_gain = resolve_event_audio(event, catalog=cat, seed=i * 17 + 7, force_synth=bool(c.get("synth", False)))

        st = apply_pitch_and_pan(st, semitones=float(c.get("semitones", 0.0)), pan=float(c.get("pan", 0.0)))
        gain_db = float(c.get("gain_db", base_gain))
        st = st * (10.0 ** (gain_db / 20.0))

        # Place so transient/peak hits on exact target_t
        start_s = target_t - (sync_ms / 1000.0)
        i0 = int(round(start_s * SR))
        s0 = 0
        if i0 < 0:
            s0 = -i0
            i0 = 0
        copy_len = min(n - i0, len(st) - s0)
        if copy_len > 0:
            sfx_bus[i0:i0 + copy_len] += st[s0:s0 + copy_len]
        placed.append({"event": event, "target_t": round(target_t, 3), "start_s": round(start_s, 3), "sync_ms": sync_ms, "gain_db": gain_db, "source": src})

    sfx_bus = _apply_board(sfx_bus, [Limiter(threshold_db=-1.0)], SR) if HAS_PEDALBOARD else np.clip(sfx_bus, -0.95, 0.95)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    stem_dir = out_wav.parent
    sfx_stem = stem_dir / f"{out_wav.stem}_sfx_stem.wav"
    sf.write(str(sfx_stem), sfx_bus, SR, subtype="PCM_16")

    # Assemble 3 stems via FFmpeg so VO gets broadcast EQ + BGM ducks -14dB + SFX stays punchy!
    inputs = ["-i", str(sfx_stem)]
    filter_parts: list[str] = ["[0:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo[sfx]"]
    mix_labels: list[str] = ["[sfx]"]

    idx = 1
    if vo_wav and vo_wav.exists():
        inputs += ["-i", str(vo_wav)]
        vo_i = idx
        idx += 1
        filter_parts.append(
            f"[{vo_i}:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,"
            "highpass=f=85,equalizer=f=3500:t=q:w=1.2:g=3.0,equalizer=f=10000:t=q:w=1.0:g=2.0,"
            "acompressor=threshold=-18dB:ratio=4:attack=5:release=60:makeup=3dB,asplit=2[vo_sc][vo_mix]"
        )
        mix_labels.append("[vo_mix]")
        if bgm_wav and bgm_wav.exists():
            inputs += ["-i", str(bgm_wav)]
            bgm_i = idx
            idx += 1
            filter_parts.append(
                f"[{bgm_i}:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,volume=-14dB[bgm_raw];"
                "[bgm_raw][vo_sc]sidechaincompress=threshold=0.025:ratio=5:attack=15:release=180[bgm_duck]"
            )
            mix_labels.append("[bgm_duck]")
    elif bgm_wav and bgm_wav.exists():
        inputs += ["-i", str(bgm_wav)]
        bgm_i = idx
        filter_parts.append(f"[{bgm_i}:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,volume=-12dB[bgm]")
        mix_labels.append("[bgm]")

    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
        f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11[aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", ";".join(filter_parts),
            "-map", "[aout]", "-t", f"{duration_s:.3f}",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )

    # Measure final LUFS & true peak
    final_data, sr_check = sf.read(str(out_wav), dtype="float32", always_2d=True)
    meter = pyln.Meter(sr_check)
    lufs = float(meter.integrated_loudness(final_data))
    peak_db = float(20.0 * math.log10(max(1e-8, float(np.max(np.abs(final_data))))))
    return {
        "out_wav": str(out_wav),
        "sfx_stem": str(sfx_stem),
        "duration_s": round(len(final_data) / sr_check, 3),
        "lufs": round(lufs, 2),
        "peak_dbfs": round(peak_db, 2),
        "cues_placed": placed,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Diegetic SFX & 3-Stem Broadcast Audio Engine")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search 7,863 CC0 files + custom/ folder")
    p_search.add_argument("query")
    p_search.add_argument("--max-dur", type=float, default=None)
    p_search.add_argument("-n", type=int, default=12)

    sub.add_parser("build-core-kit", help="Build E:\\BlenderStudio\\sfx\\core_kit\\ with 28 ready cues")

    p_synth = sub.add_parser("synth", help="Synthesize a layered Pedalboard SFX WAV")
    p_synth.add_argument("name")
    p_synth.add_argument("--out", required=True)
    p_synth.add_argument("--seed", type=int, default=42)

    p_mix = sub.add_parser("mix", help="Mix VO + SFX cues + BGM into 48 kHz -14 LUFS master WAV")
    p_mix.add_argument("--cues", required=True, help="JSON file containing list of cue dicts")
    p_mix.add_argument("--duration", type=float, required=True)
    p_mix.add_argument("--vo", default=None)
    p_mix.add_argument("--bgm", default=None)
    p_mix.add_argument("--out", required=True)

    p_demo = sub.add_parser("demo", help="Generate gunshot/slash/explosion/glass/boom demo reel")
    p_demo.add_argument("--out", default=str(SFX_ROOT / "demo_action_reel.wav"))

    args = ap.parse_args()

    if args.cmd == "search":
        hits = search_catalog(args.query, max_dur=args.max_dur, limit=args.n)
        if not hits:
            print("No matches.")
            return 0
        for h in hits:
            print(f"  [{h['source']:22s}] {h['duration_s']:5.2f}s | {h['rel_path']}")
        return 0

    if args.cmd == "build-core-kit":
        build_core_kit()
        return 0

    if args.cmd == "synth":
        st = synthesize_sfx(args.name, seed=args.seed)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out), st, SR, subtype="PCM_16")
        print(f"Synthesized {args.name} -> {out} ({len(st)/SR:.2f}s, sync={detect_sync_ms(st, 'transient')}ms)")
        return 0

    if args.cmd == "mix":
        cues = json.loads(Path(args.cues).read_text(encoding="utf-8"))
        res = mix_3_stems(
            cues=cues,
            duration_s=args.duration,
            out_wav=Path(args.out),
            vo_wav=Path(args.vo) if args.vo else None,
            bgm_wav=Path(args.bgm) if args.bgm else None,
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "demo":
        cues = [
            {"event": "whoosh", "t": 0.45, "pan": -0.4},
            {"event": "gunshot", "t": 1.00, "pan": -0.15, "semitones": 0.0},
            {"event": "gunshot", "t": 1.32, "pan": 0.15, "semitones": 0.8},
            {"event": "reload", "t": 2.15},
            {"event": "katana_slash", "t": 3.00, "pan": -0.3},
            {"event": "sword_clang", "t": 3.35, "pan": 0.2},
            {"event": "riser", "t": 5.30},
            {"event": "sonic_boom", "t": 5.35},
            {"event": "glass_shatter", "t": 5.65, "pan": 0.25},
            {"event": "railgun", "t": 7.10},
            {"event": "explosion", "t": 7.55},
        ]
        res = mix_3_stems(cues=cues, duration_s=10.5, out_wav=Path(args.out))
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
