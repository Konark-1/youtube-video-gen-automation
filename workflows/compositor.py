#!/usr/bin/env python3
"""
Full-Bleed 1920x1080 Cinema Compositor (Hydrogen Screen-Zone Spec):
  - 100% Full-Bleed 1920x1080 Visual Stage (Veo AI / L->R Anime Montages / 1080p Manim Proofs)
  - Zero-Loop Slow-Mo for Veo AI clips (<=1.22x, no tblend ghosting)
  - Automatic Gemini sparkle watermark removal (delogo)
  - Borderless Transparent Manim Spatial Callouts + Pointer Lines (zero dark widget boxes)
  - Circular 176x176 Animated Techwear Avatar at Bottom-Left (72, 800) with cyan rim (no square sticker)
  - Bottom-Center Kinetic Captions at y=870..960 (clears YouTube 1000-1080 scrubber)
"""

import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from brand_tokens import BRAND


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        text=True,
    )
    return float(json.loads(out).get("format", {}).get("duration", 0.0))


def ensure_circle_mask(mask_png: Path, size: int = 176) -> Path:
    if mask_png.exists():
        return mask_png
    mask_png.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((4, 4, size - 4, size - 4), fill=(255, 255, 255, 255))
    img.save(mask_png)
    return mask_png


def build_circle_avatar_mov(avatar_gif: Path, out_mov: Path, dur_sec: float, size: int = 176) -> Path:
    """Convert animated .gif into a clean circular RGBA .mov with thin cyan rim (zero square box)."""
    mask_png = ensure_circle_mask(out_mov.parent / f"circle_mask_{size}.png", size=size)
    ring_png = out_mov.parent / f"circle_ring_{size}.png"
    if not ring_png.exists():
        ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(ring)
        d.ellipse((2, 2, size - 3, size - 3), outline=(56, 189, 248, 235), width=4)
        ring.save(ring_png)

    if avatar_gif.suffix.lower() == ".gif":
        in_args = ["-ignore_loop", "0", "-t", f"{dur_sec:.3f}", "-i", str(avatar_gif)]
    else:
        in_args = ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(avatar_gif)]

    subprocess.run(
        [
            "ffmpeg", "-y", *in_args,
            "-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(mask_png),
            "-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(ring_png),
            "-filter_complex",
            f"[0:v]scale={size}:{size}:flags=lanczos,format=rgba[av];"
            f"[1:v]alphaextract[m];[av][m]alphamerge[circ];"
            f"[circ][2:v]overlay=0:0:shortest=1,fps=24[vout]",
            "-map", "[vout]", "-t", f"{dur_sec:.3f}",
            "-c:v", "qtrle", "-an", str(out_mov),
        ],
        check=True,
        capture_output=True,
    )
    return out_mov


def composite_shot(
    viewport_media: Path,
    hud_alpha_mov: Path | None,
    avatar_gif: Path | None,
    out_mp4: Path,
    dur_sec: float = 5.0,
    desaturate_bg: bool = False,
    is_veo: bool = False,
) -> None:
    """Composite a 1920x1080 full-bleed cinema shot with borderless HUD and circular avatar."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    is_image = viewport_media.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    if is_image:
        inputs = ["-loop", "1", "-t", f"{dur_sec:.3f}", "-i", str(viewport_media)]
        src_dur = dur_sec
    else:
        inputs = ["-i", str(viewport_media)]
        src_dur = probe_duration(viewport_media)

    sat = "0.86" if desaturate_bg else "1.00"
    if is_image:
        # Subtle L->R Ken Burns pan + dark grade so transparent HUDs pop cleanly
        bg_filters = [
            f"scale=2112:1188:flags=lanczos,crop=1920:1080:x='min(192,t*{192.0/max(dur_sec,1.0):.3f})':y=54,"
            f"eq=brightness=-0.10:saturation={sat}"
        ]
    else:
        bg_filters = [f"scale=1920:1080:flags=lanczos,eq=saturation={sat}"]

    if is_veo and not is_image:
        bg_filters.append("delogo=x=1765:y=905:w=145:h=145:show=0")
        if dur_sec > src_dur and src_dur > 0.1:
            factor = dur_sec / src_dur
            bg_filters.append(f"setpts={factor:.6f}*PTS")
    elif not is_image and dur_sec > src_dur and src_dur > 0.1:
        factor = dur_sec / src_dur
        if hud_alpha_mov is None:
            # Manim full-screen proofs: hold final diagram frame cleanly
            bg_filters.append("tpad=stop_mode=clone:stop_duration=20")
        elif viewport_media.name.startswith("hf_") or factor <= 1.18:
            # HyperFrames 3D renders & slight timing trims: smooth linear retiming
            bg_filters.append(f"setpts={factor:.6f}*PTS")
        else:
            bg_filters.append("tpad=stop_mode=clone:stop_duration=20")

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
        circ_mov = out_mp4.parent / f"{out_mp4.stem}_av.mov"
        build_circle_avatar_mov(avatar_gif, circ_mov, dur_sec, size=176)
        inputs += ["-i", str(circ_mov)]
        fc.append(f"{cur}[{idx}:v]overlay=x=72:y=792:shortest=1[with_av]")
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
    print(f"[COMP] Composited 1080p cinema shot -> {out_mp4.name}")
