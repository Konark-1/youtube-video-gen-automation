#!/usr/bin/env python3
"""
Automated Quality Check Gate for YouTube Video Gen Automation.
Validates manifest/hook rules, meme AV completeness, banned outro phrases,
and final MP4 video/audio technical standards (1920x1080, 24fps, bt709, 48kHz, -14 LUFS).

Usage:
  python workflows/quality_check.py --ep-dir 01-flagship-ip-channel/episodes/ep-01
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


BANNED_OUTRO_PATTERNS = [
    r"\bthanks for watching\b",
    r"\bin conclusion\b",
    r"\blike and subscribe\b",
    r"\bsubscribe to the channel\b",
]


def check_manifest(manifest_path: Path) -> list[str]:
    errors: list[str] = []
    if not manifest_path.exists():
        return [f"Missing manifest.json: {manifest_path}"]

    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    shots = data.get("shots", [])
    if not shots:
        return ["manifest.json has 0 shots"]

    # 1. Hook check: shot_001 must not be an intro_logo
    first = shots[0]
    if first.get("type") == "intro_logo":
        errors.append("Hook violation: shot_001 cannot be an intro_logo")

    # 2. Check pattern interrupts (no contiguous mode > 10s) and meme AV completeness
    run_mode = None
    run_ms = 0
    for shot in shots:
        sid = shot.get("shot_id", "unknown")
        stype = shot.get("type", "")
        dur_ms = int(round(float(shot.get("duration_sec", 5.0)) * 1000))

        if stype == run_mode:
            run_ms += dur_ms
        else:
            run_mode = stype
            run_ms = dur_ms

        if run_ms > 10000:
            errors.append(f"Pattern-interrupt violation at {sid}: {stype} runs {run_ms}ms (>10000ms)")

        if stype == "vector_meme":
            if not (1000 <= dur_ms <= 2000):
                errors.append(f"Meme duration violation at {sid}: {dur_ms}ms (must be 1000-2000ms)")
            if not shot.get("sfx_path") and not shot.get("audio_path"):
                errors.append(f"Meme AV violation at {sid}: missing paired audio (sfx_path/audio_path)")

        if stype == "character_voice":
            if not shot.get("audio_path") or not (shot.get("source_still") or shot.get("visual_action")):
                errors.append(f"Character voice AV violation at {sid}: must have both audio_path and visual")

    return errors


def check_alignment(alignment_path: Path) -> list[str]:
    if not alignment_path.exists():
        return [f"Missing alignment.json: {alignment_path}"]

    words = json.loads(alignment_path.read_text(encoding="utf-8"))
    if not words:
        return ["alignment.json is empty"]

    total_ms = words[-1].get("end_ms", 0)
    tail_words = [w.get("word", "") for w in words if w.get("start_ms", 0) >= max(0, total_ms - 45000)]
    tail_text = " ".join(tail_words).lower()

    errors = []
    for pat in BANNED_OUTRO_PATTERNS:
        if re.search(pat, tail_text):
            errors.append(f"Retention violation: banned outro phrase matched ({pat}) in final 45s")
    return errors


def check_final_mp4(mp4_path: Path) -> list[str]:
    if not mp4_path.exists():
        return [f"Missing final MP4: {mp4_path}"]
    if mp4_path.stat().st_size == 0:
        return [f"Empty final MP4 (0 bytes): {mp4_path}"]

    errors = []
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,color_space,sample_rate,channels",
            "-of", "json",
            str(mp4_path),
        ],
        capture_output=True, text=True,
    )
    if probe.returncode != 0:
        return [f"ffprobe failed on {mp4_path}: {probe.stderr}"]

    streams = json.loads(probe.stdout or "{}").get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]

    if not v_streams:
        errors.append("No video stream found in final MP4")
    else:
        v = v_streams[0]
        if (v.get("width"), v.get("height")) != (1920, 1080):
            errors.append(f"Resolution mismatch: {v.get('width')}x{v.get('height')} (expected 1920x1080)")
        if v.get("r_frame_rate") != "24/1":
            errors.append(f"Frame rate mismatch: {v.get('r_frame_rate')} (expected 24/1 CFR)")
        if v.get("pix_fmt") != "yuv420p":
            errors.append(f"Pixel format mismatch: {v.get('pix_fmt')} (expected yuv420p)")
        if v.get("color_space") not in ("bt709", None):
            errors.append(f"Color space mismatch: {v.get('color_space')} (expected bt709)")

    if not a_streams:
        errors.append("No audio stream found in final MP4")
    else:
        a = a_streams[0]
        if str(a.get("sample_rate")) != "48000":
            errors.append(f"Audio sample rate mismatch: {a.get('sample_rate')} (expected 48000)")
        if int(a.get("channels", 0)) != 2:
            errors.append(f"Audio channels mismatch: {a.get('channels')} (expected 2 stereo)")

    # Loudness check via ffmpeg ebur128
    ebur = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    lufs_match = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", ebur.stderr)
    peak_match = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", ebur.stderr)
    if lufs_match:
        lufs = float(lufs_match[-1])
        if not (-15.5 <= lufs <= -12.5):
            errors.append(f"Loudness out of range: {lufs} LUFS (target -14.0 +/- 1.5 LUFS)")
    if peak_match:
        peak = float(peak_match[-1])
        if peak > -0.9:
            errors.append(f"True peak too hot: {peak} dBFS (must be <= -1.0 dBTP)")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Run quality checks on an episode directory.")
    parser.add_argument("--ep-dir", required=True, type=Path)
    parser.add_argument("--skip-mp4", action="store_true", help="Only validate manifest & alignment (pre-render)")
    args = parser.parse_args()

    ep_dir = args.ep_dir
    all_errors: list[str] = []
    all_errors.extend(check_manifest(ep_dir / "manifest.json"))
    all_errors.extend(check_alignment(ep_dir / "audio" / "alignment.json"))

    if not args.skip_mp4:
        final_mp4s = list((ep_dir / "final").glob("*.mp4"))
        if not final_mp4s:
            all_errors.append(f"No .mp4 found in {ep_dir / 'final'}")
        else:
            all_errors.extend(check_final_mp4(final_mp4s[0]))

    if all_errors:
        print("[QA FAILED]")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print("[QA PASSED] All manifest, alignment, and media checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
