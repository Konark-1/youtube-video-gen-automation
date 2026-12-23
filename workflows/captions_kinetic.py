#!/usr/bin/env python3
"""Word-level kinetic caption generator using faster-whisper (CUDA int8).

Exports:
  1. words.json  - exact word timestamps for HyperFrames / Remotion (@remotion/captions)
  2. kinetic.ass - word-by-word highlighted ASS subtitles for FFmpeg burn-in
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from faster_whisper import WhisperModel


def _ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def align_words(audio_path: Path, model_size: str = "large-v3-turbo", device: str = "cuda") -> list[dict]:
    """Run faster-whisper with word_timestamps=True and return flat word list."""
    compute_type = "int8" if device == "cuda" else "int8"
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments, _ = model.transcribe(str(audio_path), word_timestamps=True, vad_filter=True)
    words: list[dict] = []
    for seg in segments:
        for w in seg.words or []:
            text = w.word.strip()
            if text:
                words.append({
                    "word": text,
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                })
    return words


def write_kinetic_ass(words: list[dict], out_ass: Path, words_per_line: int = 5) -> None:
    """Generate word-by-word highlighted kinetic ASS captions (clears YouTube scrubber)."""
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1920\n"
        "PlayResY: 1080\n"
        "WrapStyle: 2\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Kinetic,Arial Black,54,&H00FFFFFF,&H0038BDF8,&H00080C14,&H80000000,"
        "-1,0,0,0,100,100,0,0,1,4,2,2,180,180,115,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events: list[str] = []
    for i in range(0, len(words), words_per_line):
        chunk = words[i : i + words_per_line]
        for active_idx, active_w in enumerate(chunk):
            t0 = active_w["start"]
            t1 = chunk[active_idx + 1]["start"] if active_idx + 1 < len(chunk) else active_w["end"]
            if t1 <= t0:
                t1 = t0 + 0.08
            parts = []
            for j, w in enumerate(chunk):
                safe = w["word"].replace("{", "(").replace("}", ")")
                if j == active_idx:
                    parts.append(r"{\c&H0038BDF8&\fscx112\fscy112}" + safe + r"{\r}")
                else:
                    parts.append(safe)
            events.append(
                f"Dialogue: 0,{_ass_time(t0)},{_ass_time(t1)},Kinetic,,0,0,0,,{' '.join(parts)}"
            )
    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Word-level kinetic caption generator (faster-whisper).")
    ap.add_argument("audio", type=Path, help="Input narration WAV/MP3")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output directory (defaults to audio parent)")
    ap.add_argument("--model", default="large-v3-turbo", help="Whisper model size")
    ap.add_argument("--device", default="cuda", help="cuda or cpu")
    args = ap.parse_args()

    out_dir = args.out_dir or args.audio.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    words = align_words(args.audio, model_size=args.model, device=args.device)
    (out_dir / "words.json").write_text(json.dumps(words, indent=2), encoding="utf-8")
    write_kinetic_ass(words, out_dir / "kinetic.ass")
    print(f"[KINETIC-CAPTIONS] {len(words)} words -> {out_dir / 'words.json'} & {out_dir / 'kinetic.ass'}")


if __name__ == "__main__":
    main()
