#!/usr/bin/env python3
"""
FFmpeg Video Stitcher & Audio Normalizer for Gemini Video Gen Outputs.
Concatenates downloaded .mp4 clips, optionally mixes a voiceover track,
normalizes audio to -14 LUFS (YouTube standard), and exports upload-ready MP4.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def run_ffmpeg(cmd: list[str]) -> None:
    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFmpeg stderr:", res.stderr, file=sys.stderr)
        raise RuntimeError(f"FFmpeg failed with exit code {res.returncode}")


def is_audible(video_path: Path) -> bool:
    """Return True if the video's audio track has non-silent signal."""
    res = subprocess.run(
        ["ffmpeg", "-i", str(video_path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for line in res.stderr.splitlines():
        if "max_volume:" in line:
            val = line.split("max_volume:")[-1].strip().split()[0]
            try:
                return float(val) > -90.0
            except ValueError:
                return False
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Stitch Gemini video clips for YouTube upload.")
    parser.add_argument("--clips-dir", required=True, help="Directory containing shot_*.mp4 clips")
    parser.add_argument("--output", required=True, help="Output upload-ready MP4 path")
    parser.add_argument("--aspect-ratio", choices=["16:9", "9:16"], default="16:9")
    parser.add_argument("--voiceover", default=None, help="Optional voiceover .wav/.mp3 path")
    parser.add_argument("--fps", type=int, default=24, help="Target FPS (default 24)")
    args = parser.parse_args()

    clips_dir = Path(args.clips_dir).resolve()
    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    clips = sorted(
        [p for p in clips_dir.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".webm"}]
    )
    if not clips:
        raise FileNotFoundError(f"No video clips found in {clips_dir}")

    target_w, target_h = (1920, 1080) if args.aspect_ratio == "16:9" else (1080, 1920)

    # Normalize each clip to uniform resolution, FPS, pixel format, and 48kHz stereo audio
    normalized_dir = clips_dir / "_normalized"
    normalized_dir.mkdir(exist_ok=True)
    normalized_clips: list[Path] = []

    vf = (
        f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
        f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:black,"
        f"fps={args.fps},format=yuv420p"
    )

    for idx, clip in enumerate(clips, start=1):
        norm_out = normalized_dir / f"norm_{idx:03d}.mp4"
        # Probe whether clip has an audio stream
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "json", str(clip)],
            capture_output=True, text=True
        )
        has_audio = bool(json.loads(probe.stdout or "{}").get("streams"))

        if has_audio:
            cmd = [
                "ffmpeg", "-y", "-i", str(clip),
                "-vf", vf,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                str(norm_out),
            ]
        else:
            cmd = [
                "ffmpeg", "-y", "-i", str(clip),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                "-shortest",
                "-vf", vf,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                str(norm_out),
            ]
        run_ffmpeg(cmd)
        normalized_clips.append(norm_out)

    concat_list = normalized_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{c.as_posix()}'" for c in normalized_clips),
        encoding="utf-8",
    )

    stitched_raw = normalized_dir / "stitched_raw.mp4"
    run_ffmpeg([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c", "copy", str(stitched_raw),
    ])

    if args.voiceover:
        vo_path = Path(args.voiceover).resolve()
        if not vo_path.exists():
            raise FileNotFoundError(f"Voiceover file not found: {vo_path}")
        # Duck original Gemini ambient SFX (-20dB) underneath crisp voiceover, normalize to -14 LUFS
        run_ffmpeg([
            "ffmpeg", "-y",
            "-i", str(stitched_raw),
            "-i", str(vo_path),
            "-filter_complex",
            "[0:a]volume=0.12[bg];[1:a]aresample=48000,volume=1.0[vo];[bg][vo]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            str(output_path),
        ])
    elif is_audible(stitched_raw):
        run_ffmpeg([
            "ffmpeg", "-y", "-i", str(stitched_raw),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
            "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            str(output_path),
        ])
    else:
        run_ffmpeg([
            "ffmpeg", "-y", "-i", str(stitched_raw),
            "-c", "copy", str(output_path),
        ])

    print(f"Exported upload-ready video: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
