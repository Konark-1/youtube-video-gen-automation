"""
Energetic Audio Engine (Hydrogen Spec):
  - Per-phrase Kokoro-82M synthesis with cadence/speed variation + silence trimming
  - Procedural 120 BPM dark-synth tension bed (100% copyright-free) with punchline cutouts
  - Procedural 48 kHz micro-SFX (ui_click, sub_drop, whoosh, thud, power_down_meme)
  - FFmpeg broadcast EQ + sidechain ducking + -14 LUFS master
"""

import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR_VO = 24000
SR_MASTER = 48000


def trim_silence(audio: np.ndarray, sr: int = SR_VO, thresh_db: float = -42.0, pad_ms: int = 30) -> np.ndarray:
    thresh = 10 ** (thresh_db / 20.0)
    idx = np.where(np.abs(audio) > thresh)[0]
    if len(idx) == 0:
        return audio
    pad = int(sr * pad_ms / 1000)
    return audio[max(0, idx[0] - pad) : min(len(audio), idx[-1] + pad)]


def resample_linear(x: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return x.astype(np.float32)
    n_out = int(round(len(x) * sr_out / sr_in))
    return np.interp(np.linspace(0, len(x) - 1, n_out), np.arange(len(x)), x).astype(np.float32)


def sfx_ui_click(sr: int = SR_MASTER) -> np.ndarray:
    t = np.linspace(0, 0.035, int(sr * 0.035), endpoint=False)
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-140 * t) * 0.42).astype(np.float32)


def sfx_sub_drop(sr: int = SR_MASTER, dur: float = 0.45) -> np.ndarray:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    freq = 78.0 * np.exp(-3.4 * t) + 28.0
    phase = 2 * np.pi * np.cumsum(freq) / sr
    return (np.sin(phase) * np.exp(-4.2 * t) * 0.80).astype(np.float32)


def sfx_whoosh(sr: int = SR_MASTER, dur: float = 0.26) -> np.ndarray:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(len(t))
    env = np.sin(np.pi * t / dur) ** 2
    return (np.convolve(noise, np.ones(14) / 14.0, mode="same") * env * 0.38).astype(np.float32)


def sfx_thud(sr: int = SR_MASTER, dur: float = 0.22) -> np.ndarray:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    freq = 110.0 * np.exp(-12.0 * t) + 38.0
    phase = 2 * np.pi * np.cumsum(freq) / sr
    return (np.sin(phase) * np.exp(-11.0 * t) * 0.78).astype(np.float32)


def sfx_power_down_meme(sr: int = SR_MASTER) -> np.ndarray:
    notes = [(659.25, 0.11), (523.25, 0.11), (440.00, 0.24)]
    out = []
    for f, d in notes:
        t = np.linspace(0, d, int(sr * d), endpoint=False)
        out.append(np.sin(2 * np.pi * f * t) * np.exp(-8.5 * t) * 0.45)
    return np.concatenate(out).astype(np.float32)


SFX_MAP = {
    "ui_click": sfx_ui_click,
    "sub_drop": sfx_sub_drop,
    "whoosh": sfx_whoosh,
    "thud": sfx_thud,
    "power_down": sfx_power_down_meme,
}


def make_dark_synth_bed(duration_s: float, cut_windows: list[tuple[float, float]], sr: int = SR_MASTER, bpm: float = 120.0) -> np.ndarray:
    n = int(round(duration_s * sr))
    t = np.linspace(0, duration_s, n, endpoint=False)
    sub = 0.42 * np.sin(2 * np.pi * 55.0 * t) + 0.18 * np.sin(2 * np.pi * 110.0 * t)
    beat_hz = (bpm / 60.0) * 2.0
    env = np.exp(-6.0 * ((t * beat_hz) % 1.0))
    pulse = env * (0.24 * np.sin(2 * np.pi * 110.0 * t) + 0.10 * np.sin(2 * np.pi * 220.0 * t))
    bed = ((sub + pulse) * 0.26).astype(np.float32)
    for s_t, e_t in cut_windows:
        i0, i1 = max(0, int(s_t * sr)), min(n, int(e_t * sr))
        bed[i0:i1] = 0.0
    return bed


def build_audio_tracks(shots: list[dict], vo_wav: Path, bed_wav: Path) -> tuple[list[float], dict[str, list[float]]]:
    """
    Synthesize per-phrase Kokoro VO + SFX + music bed.
    Returns (shot_durations, {shot_id: [phrase_dur_0, phrase_dur_1, ...]}).
    """
    pipe = KPipeline(lang_code="a")
    vo_parts: list[np.ndarray] = []
    sfx_events: list[tuple[float, str]] = []
    cut_windows: list[tuple[float, float]] = []
    shot_durations: list[float] = []
    phrase_timings: dict[str, list[float]] = {}

    t_cursor = 0.0
    for idx, shot in enumerate(shots):
        if idx > 0:
            sfx_events.append((t_cursor, "whoosh"))

        shot_p_durs: list[float] = []
        shot_audio_parts: list[np.ndarray] = []
        phrases = shot["phrases"]
        for p_idx, (text, speed, sfx_name, cut_music) in enumerate(phrases):
            chunks = [a for _, _, a in pipe(text, voice="am_adam", speed=speed)]
            raw = trim_silence(np.concatenate(chunks), sr=SR_VO, pad_ms=25)
            gap_sec = 0.12 if p_idx < len(phrases) - 1 else shot.get("pad", 0.35)
            gap = np.zeros(int(round(gap_sec * SR_VO)), dtype=np.float32)
            seg_24k = np.concatenate([raw, gap])
            seg_48k = resample_linear(seg_24k, SR_VO, SR_MASTER)
            p_dur = len(seg_48k) / SR_MASTER

            if cut_music:
                cut_windows.append((max(0.0, t_cursor - 0.18), t_cursor + min(0.25, p_dur)))
            if sfx_name and sfx_name in SFX_MAP:
                sfx_events.append((t_cursor, sfx_name))

            shot_audio_parts.append(seg_48k)
            shot_p_durs.append(p_dur)
            t_cursor += p_dur

        shot_wave = np.concatenate(shot_audio_parts)
        vo_parts.append(shot_wave)
        shot_durations.append(len(shot_wave) / SR_MASTER)
        phrase_timings[shot["id"]] = shot_p_durs

    vo_full = np.concatenate(vo_parts)
    total_dur = len(vo_full) / SR_MASTER
    bed = make_dark_synth_bed(total_dur, cut_windows, sr=SR_MASTER)

    # Mix SFX directly into bed bus (before sidechain or as separate crisp layer)
    sfx_bus = np.zeros(len(vo_full), dtype=np.float32)
    for t_ev, sfx_name in sfx_events:
        clip = SFX_MAP[sfx_name](SR_MASTER)
        i0 = int(round(t_ev * SR_MASTER))
        i1 = min(len(sfx_bus), i0 + len(clip))
        if i1 > i0:
            sfx_bus[i0:i1] += clip[: i1 - i0]

    vo_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(vo_wav), vo_full, SR_MASTER)
    sf.write(str(bed_wav), np.clip(bed + sfx_bus * 0.55, -0.95, 0.95), SR_MASTER)
    return shot_durations, phrase_timings


def _ass_ts(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass_captions(shots: list[dict], phrase_timings: dict[str, list[float]], out_ass: Path) -> None:
    """Write clean borderless Bottom-Center kinetic captions (MarginV=95 clears YouTube scrubber)."""
    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,Bahnschrift,44,&H00F1F5F9,&H0038BDF8,&H000B0F17,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,340,340,95,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = [header]
    t = 0.0
    for shot in shots:
        durs = phrase_timings[shot["id"]]
        for (text, _, _, _), p_dur in zip(shot["phrases"], durs):
            words = text.split()
            # Split long phrases into <=6-word chunks for snappy 1-2 line captions
            chunk_size = 6
            chunks = [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]
            c_dur = p_dur / max(1, len(chunks))
            for ch in chunks:
                lines.append(f"Dialogue: 0,{_ass_ts(t)},{_ass_ts(t + max(0.25, c_dur - 0.04))},Default,,0,0,0,,{ch}\n")
                t += c_dur
    out_ass.write_text("".join(lines), encoding="utf-8")


def master_video_audio(silent_mp4: Path, vo_wav: Path, bed_wav: Path, final_mp4: Path, ass_path: Path | None = None) -> None:
    """Broadcast VO EQ + sidechain ducking of dark-synth/SFX bed + optional .ass captions + -14 LUFS master."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(silent_mp4),
        "-i", str(vo_wav),
        "-i", str(bed_wav),
    ]
    if ass_path and ass_path.exists():
        esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
        v_map = ["-vf", f"ass='{esc}'", "-c:v", "libx264", "-crf", "16", "-preset", "fast"]
    else:
        v_map = ["-c:v", "copy"]

    subprocess.run(
        [
            *cmd,
            "-filter_complex",
            "[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,"
            "highpass=f=85,equalizer=f=3500:t=q:w=1.2:g=3.0,equalizer=f=10000:t=q:w=1.0:g=2.0,"
            "acompressor=threshold=-18dB:ratio=4:attack=5:release=60:makeup=3dB,asplit=2[vo_sc][vo_mix];"
            "[2:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,volume=-12dB[mus];"
            "[mus][vo_sc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=160[ducked];"
            "[vo_mix][ducked]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[aout]",
            "-map", "0:v:0", "-map", "[aout]",
            *v_map, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", str(final_mp4),
        ],
        check=True,
    )
