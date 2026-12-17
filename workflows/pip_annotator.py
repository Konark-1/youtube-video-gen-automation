#!/usr/bin/env python3
"""
Transformative Picture-in-Picture (PiP) & Freeze-Frame Vector Annotator.
Takes any 2.5-4.5s cropped anime/reference clip:
  1. Strips 100% of original audio (-an) to prevent OST/dialogue Content ID matches
  2. Frames it inside a 62% 1080p obsidian HUD analysis viewport (never raw full-screen)
  3. Optionally freezes the final frame with a red/amber vector callout overlay
"""

import argparse
import subprocess
from pathlib import Path


def build_pip_clip(
    ref_mp4: Path,
    out_mp4: Path,
    clip_sec: float = 4.0,
    freeze_sec: float = 2.5,
    label: str = "REFERENCE ANALYSIS // 44.4 m/s",
    callout: str = "r = 5.0m -> 40.2 Gs",
) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    # 1200x675 PiP viewport centered-left on 1920x1080 #070B12 canvas + freeze-frame tail
    vf = (
        f"[0:v]trim=0:{clip_sec:.3f},setpts=PTS-STARTPTS,"
        "scale=1200:675:flags=lanczos,"
        "drawbox=x=0:y=0:w=1200:h=675:color=#00E5FF@0.85:t=4,"
        f"tpad=stop_mode=clone:stop_duration={freeze_sec:.3f}[pip];"
        f"color=c=#070B12:s=1920x1080:r=24:d={clip_sec + freeze_sec:.3f}[bg];"
        "[bg][pip]overlay=x=110:y=160[comp];"
        "[comp]drawbox=x=1350:y=160:w=460:h=160:color=#070B12@0.9:t=fill,"
        "drawbox=x=1350:y=160:w=460:h=160:color=#FF9E00@0.9:t=3,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/consolab.ttf':text='{label}':x=1375:y=195:fontsize=20:fontcolor=#00E5FF,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/consolab.ttf':text='{callout}':x=1375:y=245:fontsize=28:fontcolor=#FF2A4B,"
        "zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,"
        "setsar=1,setdar=16/9,fps=24,format=yuv420p[vout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(ref_mp4),
            "-filter_complex", vf, "-map", "[vout]",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-video_track_timescale", "24000", "-an", str(out_mp4),
        ],
        check=True,
    )
    print(f"[PIP] Built transformative PiP + freeze-frame clip -> {out_mp4}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--clip-sec", type=float, default=4.0)
    p.add_argument("--freeze-sec", type=float, default=2.5)
    p.add_argument("--label", default="REFERENCE ANALYSIS // 44.4 m/s")
    p.add_argument("--callout", default="r = 5.0m -> 40.2 Gs")
    a = p.parse_args()
    build_pip_clip(a.input, a.output, a.clip_sec, a.freeze_sec, a.label, a.callout)
