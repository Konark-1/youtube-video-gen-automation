#!/usr/bin/env python3
"""
Full Episode 01 Renderer:
1. Reads audio/vo_master.wav + timeline.json
2. Uses error-diffusion 24fps frame math (<= +/-0.5 frame A/V drift across full video)
3. Renders all 50 HTML/SVG visual beats via Playwright (1920x1080)
4. Applies subtle zoompan motion, bt709 TV range, gradfun anti-banding, 24/1 CFR
5. Mixes 48kHz stereo SFX + room-tone bed (with 1-4kHz vocal clarity pocket EQ) + VO
6. Masters to -14 LUFS / -1.5 dBTP -> final/ep-01_final.mp4
"""

import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "episodes" / "ep-01"
CSS_PATH = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "zero-render" / "system.css"


ACCENT_BY_TYPE = {
    "still": "#FF9E00",
    "hero_video": "#00E5FF",
    "zero_render": "#00E5FF",
    "vector_meme": "#FF2A4B",
    "chapter": "#FFFFFF",
}


def build_svg(stype: str, title: str, mode: str, accent: str) -> str:
    if stype == "chapter":
        return f"""<svg width="1100" height="420" viewBox="0 0 1100 420">
          <line x1="150" y1="120" x2="950" y2="120" stroke="{accent}" stroke-width="3" opacity="0.5"/>
          <text x="550" y="225" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="60" font-weight="bold">{title}</text>
          <line x1="150" y1="300" x2="950" y2="300" stroke="{accent}" stroke-width="3" opacity="0.5"/>
        </svg>"""
    if stype == "vector_meme":
        return f"""<svg width="900" height="420" viewBox="0 0 900 420">
          <rect x="640" y="60" width="95" height="300" fill="#8A959E" stroke="#FFFFFF" stroke-width="3"/>
          <text x="687" y="215" text-anchor="middle" fill="#070B12" font-family="monospace" font-size="22" font-weight="bold" transform="rotate(-90 687 215)">{title}</text>
          <circle cx="515" cy="170" r="28" fill="none" stroke="#00E5FF" stroke-width="5"/>
          <line x1="515" y1="198" x2="515" y2="285" stroke="#00E5FF" stroke-width="5"/>
          <line x1="515" y1="225" x2="625" y2="205" stroke="#00E5FF" stroke-width="5"/>
          <text x="310" y="135" text-anchor="middle" fill="#FF9E00" font-family="monospace" font-size="44" font-weight="bold">*BONK*</text>
        </svg>"""
    if stype == "hero_video":
        return f"""<svg width="960" height="420" viewBox="0 0 960 420">
          <rect x="60" y="40" width="840" height="340" rx="14" fill="rgba(0,229,255,0.06)" stroke="#00E5FF" stroke-width="3" stroke-dasharray="12 8"/>
          <path d="M120 300 Q480 60 840 260" fill="none" stroke="#00E5FF" stroke-width="6"/>
          <text x="480" y="205" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="50" font-weight="bold">{title}</text>
          <text x="480" y="265" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="26">{mode}</text>
        </svg>"""
    return f"""<svg width="960" height="420" viewBox="0 0 960 420">
      <rect x="80" y="60" width="800" height="300" rx="14" fill="rgba(7,11,18,0.65)" stroke="{accent}" stroke-width="4"/>
      <circle cx="150" cy="120" r="14" fill="{accent}"/>
      <text x="480" y="205" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="48" font-weight="bold">{title}</text>
      <text x="480" y="265" text-anchor="middle" fill="{accent}" font-family="monospace" font-size="26">{mode}</text>
    </svg>"""


def build_html(shot: dict) -> str:
    css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    sid = shot["shot_id"]
    stype = shot["type"]
    accent = ACCENT_BY_TYPE.get(stype, "#00E5FF")
    svg = build_svg(stype, shot["title"], shot["mode"], accent)
    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"/>
<style>
{css}
.wrap {{ position: absolute; inset: 86px 154px; display: flex; flex-direction: column; justify-content: space-between; }}
.top {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid rgba(196,208,217,0.18); padding-bottom: 16px; }}
.badge {{ font-family: var(--font-mono); font-size: 26px; font-weight: 700; color: #070B12; background: {accent}; padding: 8px 18px; border-radius: 6px; }}
.tag {{ font-family: var(--font-mono); font-size: 22px; color: var(--silver-dim); }}
.mid {{ flex: 1; display: flex; align-items: center; justify-content: center; }}
.cap {{ background: rgba(7,11,18,0.90); border-left: 6px solid {accent}; padding: 20px 26px; border-radius: 6px; }}
.txt {{ font-size: 48px; font-weight: 700; color: #FFFFFF; line-height: 1.18; }}
</style>
</head>
<body>
  <div class="bg-plane far"></div>
  <div class="bg-plane mid"></div>
  <div class="vignette"></div>
  <div class="wrap">
    <div class="top">
      <div class="badge">{shot["mode"]}</div>
      <div class="tag">{sid.upper()} // {stype.upper()}</div>
    </div>
    <div class="mid">{svg}</div>
    <div class="cap"><div class="txt">{shot["text"]}</div></div>
  </div>
</body>
</html>"""


def run(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{res.stderr}")


def synthesize_sfx_library(sfx_dir: Path) -> dict[str, Path]:
    sfx_dir.mkdir(parents=True, exist_ok=True)
    specs = {
        "sub_drop": "sine=f=55:d=0.45:r=48000,afade=t=out:st=0.05:d=0.40,volume=0.8",
        "bonk": "sine=f=185:d=0.22:r=48000,afade=t=out:st=0.02:d=0.18,volume=0.9",
        "ui_tick": "sine=f=1100:d=0.06:r=48000,afade=t=out:st=0.01:d=0.05,volume=0.45",
        "warning": "sine=f=440:d=0.25:r=48000,afade=t=out:st=0.02:d=0.22,volume=0.55",
        "whoosh": "anoisesrc=d=0.35:c=pink:r=48000:a=0.3,afade=t=in:d=0.1,afade=t=out:st=0.15:d=0.2",
        "snap": "sine=f=880:d=0.08:r=48000,afade=t=out:st=0.01:d=0.07,volume=0.6",
        "shutter": "sine=f=320:d=0.14:r=48000,afade=t=out:st=0.02:d=0.12,volume=0.6",
    }
    out = {}
    for name, af in specs.items():
        wav = sfx_dir / f"{name}.wav"
        if not wav.exists():
            src, filt = af.split(",", 1)
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", src, "-af", filt, "-ar", "48000", "-ac", "2", str(wav)])
        out[name] = wav
    return out


def main() -> None:
    timeline = json.loads((EP_DIR / "timeline.json").read_text(encoding="utf-8"))
    vo_wav = EP_DIR / "audio" / "vo_master.wav"
    cache_dir = EP_DIR / ".cache"
    final_dir = EP_DIR / "final"
    cache_dir.mkdir(parents=True, exist_ok=True)
    final_dir.mkdir(parents=True, exist_ok=True)

    # 1. Capture all 50 plates via Playwright
    pngs: list[Path] = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for shot in timeline:
            sid = shot["shot_id"]
            html_path = cache_dir / f"{sid}.html"
            png_path = cache_dir / f"{sid}.png"
            html_path.write_text(build_html(shot), encoding="utf-8")
            page.goto(html_path.as_uri())
            page.screenshot(path=str(png_path))
            pngs.append(png_path)
        browser.close()

    # 2. Error-diffusion 24fps frame math -> uniform bt709 yuv420p segments
    seg_paths: list[Path] = []
    prev_end_frame = 0
    for idx, (shot, png_path) in enumerate(zip(timeline, pngs), start=1):
        end_frame = round(shot["end_ms"] * 24 / 1000.0)
        clip_frames = max(1, end_frame - prev_end_frame)
        prev_end_frame = end_frame
        dur = clip_frames / 24.0

        seg_out = cache_dir / f"seg_{idx:03d}.mp4"
        vf = (
            f"zoompan=z='min(zoom+0.0005,1.04)':d={clip_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=24,"
            "zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,"
            "gradfun=strength=1.5:radius=16,setsar=1,setdar=16/9,format=yuv420p"
        )
        run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(png_path),
            "-vf", vf, "-frames:v", str(clip_frames), "-r", "24", "-fps_mode", "cfr",
            "-c:v", "libx264", "-crf", "18", "-preset", "fast",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-video_track_timescale", "24000", "-an", str(seg_out),
        ])
        seg_paths.append(seg_out)

    concat_txt = cache_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
    silent_video = cache_dir / "silent_full.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_video)])

    # 3. Build SFX + room-tone bus (48kHz stereo, 1-4kHz vocal pocket EQ)
    sfx_lib = synthesize_sfx_library(cache_dir / "sfx")
    total_sec = timeline[-1]["end_ms"] / 1000.0
    inputs = ["-f", "lavfi", "-i", f"anoisesrc=d={total_sec:.3f}:c=pink:r=48000:a=0.008"]
    filter_parts = ["[0:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo[bed]"]
    mix_labels = ["[bed]"]

    for i, shot in enumerate(timeline, start=1):
        sfx_name = shot.get("sfx", "ui_tick")
        sfx_path = sfx_lib.get(sfx_name, sfx_lib["ui_tick"])
        inputs.extend(["-i", str(sfx_path)])
        delay = max(0, int(shot["start_ms"]))
        lbl = f"[s{i}]"
        filter_parts.append(f"[{i}:a]adelay={delay}|{delay},volume=0.35{lbl}")
        mix_labels.append(lbl)

    sfx_bus_wav = cache_dir / "sfx_bus.wav"
    fc = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0,equalizer=f=2200:t=q:w=1.2:g=-3.5[out]"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-t", f"{total_sec:.3f}", str(sfx_bus_wav)])

    # 4. Mix 48kHz VO + SFX bus -> -14 LUFS / -1.5 dBTP final master
    out_mp4 = final_dir / "ep-01_final.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(silent_video),
        "-i", str(vo_wav),
        "-i", str(sfx_bus_wav),
        "-filter_complex",
        "[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120[vo];"
        "[2:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo[sfx];"
        "[vo][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[aout]",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(out_mp4),
    ])
    print(f"[FINAL] Rendered full Episode 01 -> {out_mp4}")


if __name__ == "__main__":
    main()
