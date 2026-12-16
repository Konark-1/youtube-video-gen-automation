#!/usr/bin/env python3
"""
Local 6 GB RTX 4050 Audio Pipeline (Sequential VRAM-Safe Stages)
- Stage 1 (align): faster-whisper (int8, word_timestamps=True) -> alignment.json + captions.srt
- Stage 2 (sfx):   cvssp/audioldm2 (fp16 + enable_model_cpu_offload) -> custom 2-5s foley WAVs
- Stage 3 (trim):  Breath-safe silence trim (>400ms -> 160ms micro-breath) via FFmpeg

Strict sequential execution with gc.collect() + torch.cuda.empty_cache() between stages
so peak Windows VRAM stays safely under ~4.5 GB on a 6 GB RTX 4050.
"""

import argparse
import gc
import json
import subprocess
from pathlib import Path


def free_vram() -> None:
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass


def format_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def run_align(audio_path: Path, out_dir: Path, model_size: str = "small.en") -> None:
    """Run Faster-Whisper word-level alignment and export alignment.json + captions.srt."""
    import numpy as np
    import soundfile as sf
    from faster_whisper import WhisperModel

    out_dir.mkdir(parents=True, exist_ok=True)
    audio_data, sr = sf.read(str(audio_path), dtype="float32")
    if audio_data.ndim > 1:
        audio_data = audio_data.mean(axis=1)
    if sr != 16000:
        import torch
        import torchaudio
        t = torch.from_numpy(audio_data).unsqueeze(0)
        audio_data = torchaudio.functional.resample(t, sr, 16000).squeeze(0).numpy().astype(np.float32)

    model = WhisperModel(model_size, device="cuda", compute_type="int8")
    segments, _info = model.transcribe(audio_data, word_timestamps=True)

    words = []
    srt_lines = []
    for idx, seg in enumerate(segments, start=1):
        srt_lines.append(
            f"{idx}\n{format_srt_time(seg.start)} --> {format_srt_time(seg.end)}\n{seg.text.strip()}\n"
        )
        for w in seg.words or []:
            words.append({
                "word": w.word.strip(),
                "start_ms": int(round(w.start * 1000)),
                "end_ms": int(round(w.end * 1000)),
                "drop": False,
            })

    (out_dir / "alignment.json").write_text(json.dumps(words, indent=2), encoding="utf-8")
    (out_dir / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[ALIGN] Wrote {len(words)} word timestamps -> {out_dir / 'alignment.json'}")

    del model
    free_vram()


def run_sfx(prompt: str, out_wav: Path, duration_sec: float = 3.0, seed: int = 42) -> None:
    """Generate a single custom 2-5s foley SFX clip using AudioLDM 2 (fp16 + CPU offload)."""
    import scipy.io.wavfile
    import torch
    from diffusers import AudioLDM2Pipeline

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pipe = AudioLDM2Pipeline.from_pretrained("cvssp/audioldm2", torch_dtype=torch.float16)
    pipe.enable_model_cpu_offload()

    gen = torch.Generator("cuda").manual_seed(seed)
    audio = pipe(
        prompt,
        negative_prompt="low quality, music, speech, voice, distortion",
        num_inference_steps=50,
        audio_length_in_s=duration_sec,
        generator=gen,
    ).audios[0]

    scipy.io.wavfile.write(str(out_wav), rate=16000, data=audio)
    print(f"[SFX] Generated {duration_sec}s foley -> {out_wav}")

    del pipe
    free_vram()


def run_breath_trim(vo_in: Path, vo_out: Path) -> None:
    """Trim dead air >400ms down to natural 160ms micro-breaths using FFmpeg silenceremove."""
    vo_out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-i", str(vo_in),
        "-af", "silenceremove=stop_periods=-1:stop_duration=0.40:stop_threshold=-42dB:leave_silence=0.16",
        str(vo_out),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg breath trim failed: {res.stderr}")
    print(f"[TRIM] Breath-safe VO saved -> {vo_out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Local 6GB RTX 4050 Audio Pipeline.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_align = sub.add_parser("align")
    p_align.add_argument("--audio", required=True, type=Path)
    p_align.add_argument("--out-dir", required=True, type=Path)
    p_align.add_argument("--model", default="small.en", choices=["small.en", "medium.en"])

    p_sfx = sub.add_parser("sfx")
    p_sfx.add_argument("--prompt", required=True)
    p_sfx.add_argument("--out", required=True, type=Path)
    p_sfx.add_argument("--duration", type=float, default=3.0)
    p_sfx.add_argument("--seed", type=int, default=42)

    p_trim = sub.add_parser("trim")
    p_trim.add_argument("--input", required=True, type=Path)
    p_trim.add_argument("--output", required=True, type=Path)

    args = parser.parse_args()
    if args.cmd == "align":
        run_align(args.audio, args.out_dir, args.model)
    elif args.cmd == "sfx":
        run_sfx(args.prompt, args.out, args.duration, args.seed)
    elif args.cmd == "trim":
        run_breath_trim(args.input, args.output)


if __name__ == "__main__":
    main()
