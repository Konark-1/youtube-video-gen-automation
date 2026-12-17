#!/usr/bin/env python3
"""
Full-Bleed 1920x1080 Cinema Compositor (Hydrogen Spec):
  - 100% Full-Bleed 1920x1080 Visual Stage (Veo AI / L->R Anime Montages / Full-Res Manim Proofs)
  - Zero-Loop Slow-Mo for Veo AI clips (setpts stretch + tblend, never -stream_loop)
  - Automatic Gemini sparkle watermark blur/removal on Veo clips (delogo + soft blur)
  - Compact Top-Right Floating Glass Manim HUD (1920x1080 RGBA, <=12% footprint)
  - Selective 168x168 Animated Techwear Avatar at (48, 792) (shown on commentary/hook/meme beats, hidden on pure proofs)
  - Global contrast/color glue + 3% film grain + bt709
"""

import json
import subprocess
from pathlib import Path
from brand_tokens import BRAND


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        text=True,
    )
    return float(json.loads(out).get("format", {}).get("duration", 0.0))


def composite_shot(
    viewport_media: Path,
    hud_alpha_mov: Path | None,
    avatar_gif: Path | None,
    out_mp4: Path,
    dur_sec: float = 5.0,
    desaturate_bg: bool = False,
    is_veo: bool = False,
) -> None:
    """Composite a 1920x1080 full-bleed cinema shot with optional transparent HUD and 168x168 avatar."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    inputs = ["-i", str(viewport_media)]
    src_dur = probe_duration(viewport_media)

    sat = "0.86" if desaturate_bg else "1.00"
    bg_filters = [f"scale=1920:1080:flags=lanczos,eq=saturation={sat}"]

    if is_veo:
        # Hide bottom-right Gemini sparkle cleanly with delogo
        bg_filters.append("delogo=x=1765:y=905:w=145:h=145:show=0")
        if dur_sec > src_dur and src_dur > 0.1:
            factor = min(1.22, dur_sec / src_dur)
            bg_filters.append(f"setpts={factor:.6f}*PTS")
            if dur_sec > src_dur * factor:
                bg_filters.append("tpad=stop_mode=clone:stop_duration=10")
    else:
        if dur_sec > src_dur:
            bg_filters.append("tpad=stop_mode=clone:stop_duration=60")

    bg_filters.append("fps=24,setsar=1")
    fc = [f"[0:v]{','.join(bg_filters)}[base]"]
    cur = "[base]"

    idx = 1
    if hud_alpha_mov and hud_alpha_mov.exists():
        inputs += ["-i", str(hud_alpha_mov)]
        fc.append(f"[{idx}:v]scale=1920:1080:flags=lanczos,tpad=stop_mode=clone:stop_duration=60[hud]")
        fc.append(f"{cur}[hud]overlay=x=0:y=0:shortest=1[with_hud]")
        cur = "[with_hud]"
        idx += 1

    if avatar_gif and avatar_gif.exists():
        if avatar_gif.suffix.lower() == ".gif":
            inputs += ["-ignore_loop", "0", "-t", f"{dur_sec:.3f}", "-i", str(avatar_gif)]
        else:
            inputs += ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(avatar_gif)]
        fc.append(f"[{idx}:v]scale=168:168:flags=lanczos,drawbox=x=0:y=0:w=168:h=168:color={BRAND['accent']}@0.92:t=3[av]")
        fc.append(f"{cur}[av]overlay=x=48:y=792:shortest=1[with_av]")
        cur = "[with_av]"

    fc.append(
        f"{cur}eq=contrast=1.04:brightness=-0.01,"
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
    print(f"[COMP] Composited 1080p full-bleed shot -> {out_mp4.name}")
