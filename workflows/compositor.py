#!/usr/bin/env python3
"""
4-Layer Obsidian Telemetry Compositor (Zero Frankenstein Edits):
  Layer 0: Persistent 1920x1080 #0B0E14 canvas + 40px #263042 engineering grid + top/bottom telemetry bars
  Layer 1: 1520x855 Media Viewport (graded anime PiP / Veo / Manim) + transparent Manim RGBA HUD overlay
  Layer 2: Fixed bottom-left DreamShaper-8 Anime Narrator Dock (never teleports)
  Layer 3: Global LUT + 3% film grain (noise=alls=4:allf=t+u) + -14 LUFS audio master
"""

import subprocess
from pathlib import Path
from brand_tokens import BRAND


def build_obsidian_canvas_png(out_png: Path, ep_label: str = "EP-01 // FORENSIC ANIME SCIENCE", metric_label: str = "THUNDERCLAP & FLASH // MACH 1 AUDIT") -> None:
    """Generate the persistent Layer-0 Obsidian Telemetry background frame via FFmpeg."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    font = BRAND["font_file_win"]
    vf = (
        f"color=c={BRAND['bg_canvas']}:s=1920x1080:d=1,"
        f"drawgrid=w=40:h=40:t=1:c={BRAND['border']}@0.35,"
        f"drawbox=x=0:y=0:w=1920:h=64:color={BRAND['surface']}@0.92:t=fill,"
        f"drawbox=x=0:y=1016:w=1920:h=64:color={BRAND['surface']}@0.92:t=fill,"
        f"drawbox=x=140:y=88:w=1520:h=856:color={BRAND['border']}@1.0:t=2,"
        f"drawtext=fontfile='{font}':text='{ep_label}':x=56:y=22:fontsize=22:fontcolor={BRAND['accent']},"
        f"drawtext=fontfile='{font}':text='{metric_label}':x=1320:y=22:fontsize=22:fontcolor={BRAND['warning']}"
    )
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", vf, "-vframes", "1", str(out_png)], check=True, capture_output=True)


def composite_shot(
    canvas_png: Path,
    viewport_media: Path,
    hud_alpha_mov: Path | None,
    narrator_png: Path,
    out_mp4: Path,
    dur_sec: float = 5.0,
    desaturate_pip: bool = True,
) -> None:
    """Composite all 4 layers + global grade & 3% film grain into a uniform 1080p 24fps bt709 clip."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    inputs = ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(canvas_png)]
    if desaturate_pip:
        inputs += ["-stream_loop", "-1", "-t", f"{dur_sec:.3f}", "-i", str(viewport_media)]
    else:
        inputs += ["-i", str(viewport_media)]
    inputs += ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(narrator_png)]

    sat = "0.88" if desaturate_pip else "1.00"
    vp_pad = "" if desaturate_pip else ",tpad=stop_mode=clone:stop_duration=60"
    fc = [
        f"[1:v]scale=1520:856:flags=lanczos,eq=saturation={sat}{vp_pad},setsar=1[vp]",
        "[0:v][vp]overlay=x=140:y=88:shortest=1[l1]",
        f"[2:v]scale=240:240:flags=lanczos,drawbox=x=0:y=0:w=240:h=240:color={BRAND['accent']}@0.9:t=3[av]",
    ]
    if hud_alpha_mov and hud_alpha_mov.exists():
        inputs += ["-i", str(hud_alpha_mov)]
        fc.append("[3:v]scale=1520:856:flags=lanczos,tpad=stop_mode=clone:stop_duration=60[hud]")
        fc.append("[l1][hud]overlay=x=140:y=88:shortest=1[l1h]")
        fc.append("[l1h][av]overlay=x=44:y=740:shortest=1[l2]")
    else:
        fc.append("[l1][av]overlay=x=44:y=740:shortest=1[l2]")

    # Layer 3: Global contrast/color glue + unified 3% film grain + bt709
    fc.append(
        "[l2]eq=contrast=1.04:brightness=-0.01,"
        "colorbalance=bs=0.03:rs=-0.02,"
        "noise=alls=4:allf=t+u,"
        "zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,"
        "setsar=1,setdar=16/9,fps=24,format=yuv420p[vout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", ";".join(fc),
            "-map", "[vout]",
            "-t", f"{dur_sec:.3f}",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-video_track_timescale", "24000", "-an", str(out_mp4),
        ],
        check=True,
    )
    print(f"[COMP] Composited 4-layer shot -> {out_mp4.name}")
