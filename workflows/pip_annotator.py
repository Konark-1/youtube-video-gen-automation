#!/usr/bin/env python3
"""
Transformative Picture-in-Picture (PiP) & Freeze-Frame Vector Annotator.
Uses shared BRAND tokens (Bahnschrift, #0B0F17 canvas, #131A26 surface, #38BDF8/#F59E0B/#EF4444).
"""

import argparse
import subprocess
from pathlib import Path
from brand_tokens import BRAND


def build_pip_clip(
    ref_mp4: Path,
    out_mp4: Path,
    clip_sec: float = 4.0,
    freeze_sec: float = 2.5,
    label: str = "REFERENCE ANALYSIS // 44.4 m/s",
    callout: str = "r = 5.0m -> 40.2 Gs",
) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    font = BRAND["font_file_win"]
    vf = (
        f"[0:v]trim=0:{clip_sec:.3f},setpts=PTS-STARTPTS,"
        "scale=1180:664:flags=lanczos,"
        f"drawbox=x=0:y=0:w=1180:h=664:color={BRAND['accent']}@0.85:t=3,"
        f"tpad=stop_mode=clone:stop_duration={freeze_sec:.3f}[pip];"
        f"color=c={BRAND['bg_canvas']}:s=1920x1080:r=24:d={clip_sec + freeze_sec:.3f}[bg];"
        "[bg][pip]overlay=x=96:y=208[comp];"
        f"[comp]drawbox=x=1316:y=208:w=508:h=168:color={BRAND['surface']}@0.95:t=fill,"
        f"drawbox=x=1316:y=208:w=508:h=168:color={BRAND['border']}@1.0:t=2,"
        f"drawtext=fontfile='{font}':text='{label}':x=1344:y=244:fontsize=22:fontcolor={BRAND['accent']},"
        f"drawtext=fontfile='{font}':text='{callout}':x=1344:y=298:fontsize=34:fontcolor={BRAND['danger']},"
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
    print(f"[PIP] Built unified PiP + freeze-frame clip -> {out_mp4}")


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
