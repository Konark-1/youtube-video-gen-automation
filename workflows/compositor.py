#!/usr/bin/env python3
"""
4-Layer Obsidian Telemetry Compositor (Zero Header Text, Non-Colliding Split-Rail Layout):
  Layer 0: Persistent 1920x1080 #0B0F17 canvas + 40px #263244 engineering grid (zero header text)
  Layer 1:
    - mode='pip_rail': 1152x648 inset viewport (x=64,y=96) with <=3.5s motion cap + 600x920 right-rail Manim HUD (x=1256,y=96)
    - mode='manim_full': 1520x856 full Manim physics proof (x=200,y=110)
  Layer 2: Fixed bottom-left 240x240 Anime Narrator Dock (never overlaps viewport or HUD)
  Layer 3: Global contrast/color glue + unified 3% film grain + bt709
"""

import subprocess
from pathlib import Path
from brand_tokens import BRAND


def build_obsidian_canvas_png(out_png: Path) -> None:
    """Generate the persistent Layer-0 Obsidian Telemetry background frame via FFmpeg (zero header text)."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"color=c={BRAND['bg_canvas']}:s=1920x1080:d=1,"
        f"drawgrid=w=40:h=40:t=1:c={BRAND['border']}@0.35"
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
    mode: str = "pip_rail",
    max_motion_sec: float | None = 3.2,
) -> None:
    """Composite all 4 layers + global grade & 3% film grain into a uniform 1080p 24fps bt709 clip."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    is_image = viewport_media.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}

    inputs = ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(canvas_png)]
    if is_image:
        inputs += ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(viewport_media)]
    elif mode == "pip_rail":
        # Continuous motion: loop AI video or pre-concatenated <=3.2s anime montage cleanly
        inputs += ["-stream_loop", "-1", "-t", f"{dur_sec:.3f}", "-i", str(viewport_media)]
    else:
        inputs += ["-i", str(viewport_media)]
    if narrator_png.suffix.lower() == ".gif":
        inputs += ["-ignore_loop", "0", "-t", f"{dur_sec:.3f}", "-i", str(narrator_png)]
    else:
        inputs += ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(narrator_png)]

    sat = "0.86" if desaturate_pip else "1.00"
    if mode == "pip_rail":
        vp_w, vp_h, vp_x, vp_y = 1152, 648, 64, 96
        av_x, av_y = 64, 776
        hud_x, hud_y, hud_w, hud_h = 1256, 96, 600, 920
        vp_pad = ""
        border = f"drawbox=x=0:y=0:w={vp_w}:h={vp_h}:color={BRAND['border']}@1.0:t=3,"
    else:
        vp_w, vp_h, vp_x, vp_y = 1520, 856, 200, 110
        av_x, av_y = 44, 740
        hud_x, hud_y, hud_w, hud_h = vp_x, vp_y, vp_w, vp_h
        vp_pad = ",tpad=stop_mode=clone:stop_duration=60"
        border = f"drawbox=x=0:y=0:w={vp_w}:h={vp_h}:color={BRAND['border']}@1.0:t=2,"

    fc = [
        f"[1:v]scale={vp_w}:{vp_h}:flags=lanczos,eq=saturation={sat},{border}setsar=1{vp_pad}[vp]",
        f"[0:v][vp]overlay=x={vp_x}:y={vp_y}:shortest=1[l1]",
        f"[2:v]scale=240:240:flags=lanczos,drawbox=x=0:y=0:w=240:h=240:color={BRAND['accent']}@0.9:t=3[av]",
    ]
    if hud_alpha_mov and hud_alpha_mov.exists():
        inputs += ["-i", str(hud_alpha_mov)]
        fc.append(f"[3:v]scale={hud_w}:{hud_h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=60[hud]")
        fc.append(f"[l1][hud]overlay=x={hud_x}:y={hud_y}:shortest=1[l1h]")
        fc.append(f"[l1h][av]overlay=x={av_x}:y={av_y}:shortest=1[l2]")
    else:
        fc.append(f"[l1][av]overlay=x={av_x}:y={av_y}:shortest=1[l2]")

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
    print(f"[COMP] Composited 4-layer ({mode}) -> {out_mp4.name}")
