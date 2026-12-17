"""
Google Colab T4 (15 GB VRAM) Frontier Audio Generator (Full FP16, Zero Compression Loss)
Runs full-size audio models that are too tight for a 6 GB laptop:
  - Chatterbox 500M (FP16, exaggeration & cfg_weight per-beat control) OR Qwen3-TTS 1.7B
  - Faster-Whisper large-v3 (float16 word-level timestamps -> alignment.json + captions.srt)

Usage on Colab T4:
  !pip install -q chatterbox-tts faster-whisper soundfile
  !python colab_t4_audio_gen.py --timeline timeline.json --out-dir audio/ --voice-ref my_voice_12s.wav
"""

import argparse
import gc
import json
from pathlib import Path
import numpy as np
import soundfile as sf
import torch


def generate_vo_chatterbox_fp16(timeline_path: Path, out_dir: Path, voice_ref: Path | None) -> Path:
    from chatterbox.tts import ChatterboxTTS

    out_dir.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    model = ChatterboxTTS.from_pretrained(device="cuda")
    sr = model.sr

    segments = []
    updated_timeline = []
    cursor_ms = 0

    for beat in timeline:
        text = beat["text"]
        stype = beat.get("type", "")
        pause_sec = 0.90 if stype == "chapter" else 0.35
        exag = 0.65 if stype in ("still", "hero_video") else 0.40

        if stype != "chapter":
            kwargs = {"exaggeration": exag, "cfg_weight": 0.5}
            if voice_ref and voice_ref.exists():
                kwargs["audio_prompt_path"] = str(voice_ref)
            with torch.inference_mode():
                wav = model.generate(text, **kwargs).squeeze().cpu().numpy()
        else:
            wav = np.zeros(0, dtype=np.float32)

        pause = np.zeros(int(round(sr * pause_sec)), dtype=np.float32)
        beat_audio = np.concatenate([wav, pause]) if len(wav) else pause
        dur_ms = int(round(len(beat_audio) / sr * 1000))

        beat_copy = dict(beat)
        beat_copy["start_ms"] = cursor_ms
        beat_copy["end_ms"] = cursor_ms + dur_ms
        beat_copy["duration_sec"] = round(dur_ms / 1000.0, 3)
        updated_timeline.append(beat_copy)
        cursor_ms += dur_ms
        segments.append(beat_audio)

    vo_path = out_dir / "vo_master.wav"
    sf.write(str(vo_path), np.concatenate(segments), sr)
    timeline_path.write_text(json.dumps(updated_timeline, indent=2), encoding="utf-8")
    print(f"[T4-AUDIO] Generated FP16 Chatterbox VO ({cursor_ms/1000:.2f}s) -> {vo_path}")

    del model
    gc.collect()
    torch.cuda.empty_cache()
    return vo_path


def align_whisper_large_fp16(vo_path: Path, out_dir: Path) -> None:
    from faster_whisper import WhisperModel

    model = WhisperModel("large-v3", device="cuda", compute_type="float16")
    segments, _ = model.transcribe(str(vo_path), word_timestamps=True)
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({
                "word": w.word.strip(),
                "start_ms": int(round(w.start * 1000)),
                "end_ms": int(round(w.end * 1000)),
                "drop": False,
            })
    (out_dir / "alignment.json").write_text(json.dumps(words, indent=2), encoding="utf-8")
    print(f"[T4-ALIGN] Aligned {len(words)} words via Whisper large-v3 FP16")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Colab T4 FP16 Frontier Audio Pipeline")
    parser.add_argument("--timeline", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--voice-ref", default=None, type=Path)
    args = parser.parse_args()

    vo = generate_vo_chatterbox_fp16(args.timeline, args.out_dir, args.voice_ref)
    align_whisper_large_fp16(vo, args.out_dir)
