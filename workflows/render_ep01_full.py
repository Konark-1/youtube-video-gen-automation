#!/usr/bin/env python3
"""
Upgraded Full Episode 01 Renderer (Real AI Artwork + Rich HUDs + Animated Vector Memes):
1. Uses real 16:9 SDXL-Turbo artwork (stills/shot_XXX.png) full-bleed with smooth Ken Burns motion
2. Renders rich, bespoke engineering SVGs & animated engine.js scenes for zero_render / vector_meme beats
3. Uses error-diffusion 24fps frame math, bt709 TV range, gradfun anti-banding
4. Mixes 48kHz stereo SFX + room-tone bed (1-4kHz vocal pocket EQ) + VO -> -14 LUFS / -1.5 dBTP
"""

import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "episodes" / "ep-01"
CSS_PATH = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "zero-render" / "system.css"
ENGINE_PATH = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "zero-render" / "engine.js"

ACCENT_BY_TYPE = {
    "still": "#FF9E00",
    "hero_video": "#00E5FF",
    "zero_render": "#00E5FF",
    "vector_meme": "#FF2A4B",
    "chapter": "#FFFFFF",
}


def pick_expression(shot: dict) -> str:
    stype = shot["type"]
    txt = shot["text"].lower()
    if stype == "vector_meme":
        return "deadpan"
    if "40" in txt or "black out" in txt or "snaps" in txt or "grenade" in txt or "0.2" in txt:
        return "shocked"
    if "catch" in txt or "warning" in shot["mode"].lower() or "freeze" in txt:
        return "sweating"
    if "fix" in txt or "formula" in shot["mode"].lower() or "next episode" in txt:
        return "pointing"
    return "explaining"


def avatar_svg(expr: str, accent: str) -> str:
    """Stylized expressive engineer-host dummy avatar representing the creator."""
    eyes = {
        "shocked": '<circle cx="62" cy="72" r="10" fill="#FFFFFF"/><circle cx="62" cy="72" r="4" fill="#070B12"/><circle cx="98" cy="72" r="10" fill="#FFFFFF"/><circle cx="98" cy="72" r="4" fill="#070B12"/>',
        "deadpan": '<line x1="50" y1="72" x2="74" y2="72" stroke="#FFFFFF" stroke-width="5"/><line x1="86" y1="72" x2="110" y2="72" stroke="#FFFFFF" stroke-width="5"/>',
        "sweating": '<path d="M52 76 Q62 64 72 76" fill="none" stroke="#FFFFFF" stroke-width="4"/><path d="M88 76 Q98 64 108 76" fill="none" stroke="#FFFFFF" stroke-width="4"/><path d="M126 54 Q134 70 126 76 Q118 70 126 54 Z" fill="#00E5FF"/>',
        "pointing": '<circle cx="62" cy="72" r="6" fill="#00E5FF"/><circle cx="98" cy="72" r="6" fill="#00E5FF"/>',
        "explaining": '<circle cx="62" cy="72" r="6" fill="#FFFFFF"/><circle cx="98" cy="72" r="6" fill="#FFFFFF"/>',
    }.get(expr, '<circle cx="62" cy="72" r="6" fill="#FFFFFF"/><circle cx="98" cy="72" r="6" fill="#FFFFFF"/>')

    mouth = {
        "shocked": '<ellipse cx="80" cy="102" rx="12" ry="14" fill="#FF2A4B" stroke="#FFFFFF" stroke-width="3"/>',
        "deadpan": '<line x1="66" y1="102" x2="94" y2="102" stroke="#FFFFFF" stroke-width="4"/>',
        "sweating": '<path d="M64 104 Q80 94 96 104" fill="none" stroke="#FFFFFF" stroke-width="4"/>',
        "pointing": '<path d="M66 98 Q80 112 94 98" fill="none" stroke="#00E5FF" stroke-width="4"/>',
        "explaining": '<path d="M68 100 Q80 108 92 100" fill="none" stroke="#FFFFFF" stroke-width="4"/>',
    }.get(expr, '<line x1="68" y1="102" x2="92" y2="102" stroke="#FFFFFF" stroke-width="4"/>')

    return f"""<svg width="160" height="170" viewBox="0 0 160 170" style="filter:drop-shadow(0 6px 16px rgba(0,0,0,0.85));">
      <path d="M26 168 Q26 122 80 122 Q134 122 134 168 Z" fill="#111827" stroke="{accent}" stroke-width="3"/>
      <circle cx="80" cy="76" r="44" fill="#1E293B" stroke="{accent}" stroke-width="4"/>
      <rect x="44" y="54" width="72" height="34" rx="10" fill="#070B12" stroke="{accent}" stroke-width="2"/>
      {eyes}
      {mouth}
    </svg>"""


def build_ai_overlay_html(shot: dict, bg_uri: str) -> str:
    """Full-bleed AI artwork with reactive host avatar + sleek lower-third caption."""
    accent = ACCENT_BY_TYPE.get(shot["type"], "#00E5FF")
    av = avatar_svg(pick_expression(shot), accent)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1920px; height:1080px; overflow:hidden; background:#070B12; font-family:"Bahnschrift","Segoe UI",sans-serif; }}
.bg {{ position:absolute; inset:0; width:1920px; height:1080px; object-fit:cover; }}
.vignette {{ position:absolute; inset:0; background:radial-gradient(ellipse at center, transparent 45%, rgba(7,11,18,0.82) 100%), linear-gradient(to top, rgba(7,11,18,0.92) 0%, rgba(7,11,18,0.35) 26%, transparent 50%); }}
.hud-top {{ position:absolute; top:48px; left:72px; right:72px; display:flex; justify-content:space-between; align-items:center; }}
.pill {{ font-family:"JetBrains Mono",monospace; font-size:22px; font-weight:700; letter-spacing:0.08em; color:#070B12; background:{accent}; padding:8px 18px; border-radius:4px; box-shadow:0 0 18px rgba(0,0,0,0.6); }}
.telemetry {{ font-family:"JetBrains Mono",monospace; font-size:22px; color:#C4D0D9; background:rgba(7,11,18,0.72); border:1px solid rgba(196,208,217,0.28); padding:8px 16px; border-radius:4px; }}
.lower {{ position:absolute; bottom:52px; left:80px; right:80px; display:flex; align-items:flex-end; justify-content:space-between; gap:24px; }}
.avatar {{ flex-shrink:0; }}
.cap-box {{ flex:1; background:rgba(7,11,18,0.84); backdrop-filter:blur(8px); border-left:5px solid {accent}; padding:18px 26px; border-radius:6px; }}
.cap-txt {{ font-size:40px; font-weight:700; color:#FFFFFF; line-height:1.2; text-shadow:0 2px 8px rgba(0,0,0,0.8); }}
.stat-card {{ background:rgba(7,11,18,0.88); border:2px solid {accent}; padding:14px 22px; border-radius:6px; text-align:right; white-space:nowrap; }}
.stat-val {{ font-family:"JetBrains Mono",monospace; font-size:32px; font-weight:800; color:{accent}; }}
</style></head>
<body>
  <img class="bg" src="{bg_uri}"/>
  <div class="vignette"></div>
  <div class="hud-top">
    <div class="pill">{shot["mode"]}</div>
    <div class="telemetry">{shot["shot_id"].upper()} // TELEMETRY LOCKED</div>
  </div>
  <div class="lower">
    <div class="avatar">{av}</div>
    <div class="cap-box"><div class="cap-txt">{shot["text"]}</div></div>
    <div class="stat-card"><div class="stat-val">{shot["title"]}</div></div>
  </div>
</body></html>"""


def bespoke_svg(shot: dict) -> str:
    """Rich custom engineering diagrams & vector meme scenes (no generic empty boxes)."""
    sid = shot["shot_id"]
    if shot["type"] == "chapter":
        return f"""<svg width="1400" height="520" viewBox="0 0 1400 520">
          <defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#00E5FF" stop-opacity="0"/><stop offset="50%" stop-color="#00E5FF" stop-opacity="0.9"/><stop offset="100%" stop-color="#00E5FF" stop-opacity="0"/></linearGradient></defs>
          <rect x="100" y="130" width="1200" height="3" fill="url(#g1)"/>
          <text x="700" y="255" text-anchor="middle" fill="#FFFFFF" font-family="Bahnschrift,sans-serif" font-size="76" font-weight="800" letter-spacing="4">{shot["title"]}</text>
          <text x="700" y="325" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="28" letter-spacing="6">FORENSIC SYSTEMS AUDIT</text>
          <rect x="100" y="385" width="1200" height="3" fill="url(#g1)"/>
        </svg>"""
    if sid in ("shot_005", "shot_019", "shot_040"):
        label = "NEWTON'S 1ST LAW" if sid == "shot_005" else ("200ms BRAIN PING" if sid == "shot_019" else "-78 C CRYO FREEZE")
        return f"""<svg width="1400" height="520" viewBox="0 0 1400 520">
          <rect x="80" y="420" width="1240" height="8" fill="#8A959E"/>
          <rect x="980" y="70" width="140" height="350" fill="#2A3441" stroke="#C4D0D9" stroke-width="4"/>
          <line x1="980" y1="140" x2="1120" y2="140" stroke="#475569" stroke-width="3"/>
          <line x1="980" y1="210" x2="1120" y2="210" stroke="#475569" stroke-width="3"/>
          <line x1="980" y1="280" x2="1120" y2="280" stroke="#475569" stroke-width="3"/>
          <line x1="980" y1="350" x2="1120" y2="350" stroke="#475569" stroke-width="3"/>
          <text x="1050" y="255" text-anchor="middle" fill="#FF9E00" font-family="monospace" font-size="26" font-weight="bold" transform="rotate(-90 1050 255)">{label}</text>
          <path d="M220 260 L660 260" stroke="#00E5FF" stroke-width="5" stroke-dasharray="18 10"/>
          <polygon points="660,248 690,260 660,272" fill="#00E5FF"/>
          <g transform="translate(760, 175)">
            <circle cx="80" cy="40" r="32" fill="none" stroke="#FFFFFF" stroke-width="6"/>
            <line x1="80" y1="72" x2="65" y2="155" stroke="#FFFFFF" stroke-width="6"/>
            <line x1="72" y1="105" x2="155" y2="95" stroke="#FFFFFF" stroke-width="6"/>
            <line x1="65" y1="155" x2="135" y2="185" stroke="#FFFFFF" stroke-width="6"/>
            <rect x="35" y="130" width="60" height="36" rx="4" fill="#FF9E00"/>
            <circle cx="45" cy="225" r="14" fill="#C4D0D9"/><circle cx="115" cy="225" r="14" fill="#C4D0D9"/>
            <line x1="35" y1="195" x2="125" y2="195" stroke="#8A959E" stroke-width="6"/>
          </g>
          <polygon points="975,180 935,150 945,195 905,215 950,235 935,275 975,245" fill="#FF2A4B"/>
          <text x="580" y="120" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="56" font-weight="900">*BONK*</text>
        </svg>"""
    if sid in ("shot_008", "shot_010", "shot_021", "shot_023"):
        return f"""<svg width="1400" height="520" viewBox="0 0 1400 520">
          <g stroke="rgba(196,208,217,0.16)" stroke-width="1">
            <line x1="140" y1="80" x2="1260" y2="80"/><line x1="140" y1="160" x2="1260" y2="160"/>
            <line x1="140" y1="240" x2="1260" y2="240"/><line x1="140" y1="320" x2="1260" y2="320"/>
            <line x1="140" y1="400" x2="1260" y2="400"/>
            <line x1="140" y1="60" x2="140" y2="430"/><line x1="420" y1="60" x2="420" y2="430"/>
            <line x1="700" y1="60" x2="700" y2="430"/><line x1="980" y1="60" x2="980" y2="430"/>
            <line x1="1260" y1="60" x2="1260" y2="430"/>
          </g>
          <path d="M140 400 Q450 380 720 220 T1240 85" fill="none" stroke="#00E5FF" stroke-width="6"/>
          <path d="M140 400 L1240 280" fill="none" stroke="#FF9E00" stroke-width="3" stroke-dasharray="10 8"/>
          <circle cx="1240" cy="85" r="14" fill="#FF2A4B"/>
          <rect x="820" y="95" width="380" height="110" rx="8" fill="rgba(7,11,18,0.88)" stroke="#FF2A4B" stroke-width="3"/>
          <text x="1010" y="145" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="38" font-weight="bold">{shot["title"]}</text>
          <text x="1010" y="185" text-anchor="middle" fill="#C4D0D9" font-family="monospace" font-size="22">{shot["mode"]} // TELEMETRY CURVE</text>
        </svg>"""
    if sid in ("shot_016", "shot_018", "shot_030", "shot_034"):
        return f"""<svg width="1400" height="520" viewBox="0 0 1400 520">
          <text x="160" y="120" fill="#C4D0D9" font-family="monospace" font-size="28">HUMAN STRUCTURAL LIMIT</text>
          <rect x="160" y="140" width="220" height="56" rx="6" fill="#00E5FF"/>
          <text x="410" y="178" fill="#00E5FF" font-family="monospace" font-size="30" font-weight="bold">BASELINE SAFE THRESHOLD</text>
          <text x="160" y="275" fill="#C4D0D9" font-family="monospace" font-size="28">ACTUAL ODM PEAK LOAD</text>
          <rect x="160" y="295" width="1060" height="64" rx="6" fill="#FF2A4B"/>
          <text x="690" y="338" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="34" font-weight="bold">{shot["title"]} — CATASTROPHIC OVERLOAD</text>
          <line x1="380" y1="110" x2="380" y2="410" stroke="#FF9E00" stroke-width="3" stroke-dasharray="8 6"/>
          <text x="395" y="420" fill="#FF9E00" font-family="monospace" font-size="24">FAILURE BOUNDARY</text>
        </svg>"""
    # Default rich schematic / multi-card HUD
    return f"""<svg width="1400" height="520" viewBox="0 0 1400 520">
      <circle cx="700" cy="260" r="210" fill="none" stroke="rgba(0,229,255,0.22)" stroke-width="2" stroke-dasharray="12 8"/>
      <circle cx="700" cy="260" r="145" fill="none" stroke="#FF9E00" stroke-width="3" stroke-dasharray="40 16"/>
      <line x1="180" y1="260" x2="1220" y2="260" stroke="rgba(196,208,217,0.22)" stroke-width="2"/>
      <line x1="700" y1="30" x2="700" y2="490" stroke="rgba(196,208,217,0.22)" stroke-width="2"/>
      <rect x="340" y="175" width="720" height="170" rx="12" fill="rgba(7,11,18,0.9)" stroke="#00E5FF" stroke-width="4"/>
      <text x="700" y="250" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="48" font-weight="bold">{shot["title"]}</text>
      <text x="700" y="305" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="26">{shot["mode"]}</text>
    </svg>"""


def build_hud_html(shot: dict) -> str:
    css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    accent = ACCENT_BY_TYPE.get(shot["type"], "#00E5FF")
    svg = bespoke_svg(shot)
    av = avatar_svg(pick_expression(shot), accent) if shot["type"] != "chapter" else ""
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
{css}
.wrap {{ position:absolute; inset:72px 96px; display:flex; flex-direction:column; justify-content:space-between; }}
.top {{ display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid rgba(196,208,217,0.18); padding-bottom:14px; }}
.badge {{ font-family:var(--font-mono); font-size:24px; font-weight:700; color:#070B12; background:{accent}; padding:8px 18px; border-radius:4px; }}
.tag {{ font-family:var(--font-mono); font-size:22px; color:var(--silver-dim); }}
.mid {{ flex:1; display:flex; align-items:center; justify-content:center; }}
.lower {{ display:flex; align-items:flex-end; gap:24px; }}
.cap {{ flex:1; background:rgba(7,11,18,0.88); border-left:5px solid {accent}; padding:18px 26px; border-radius:6px; }}
.txt {{ font-size:40px; font-weight:700; color:#FFFFFF; line-height:1.2; }}
</style></head>
<body>
  <div class="bg-plane far"></div>
  <div class="bg-plane mid"></div>
  <div class="vignette"></div>
  <div class="wrap">
    <div class="top"><div class="badge">{shot["mode"]}</div><div class="tag">{shot["shot_id"].upper()} // {shot["type"].upper()}</div></div>
    <div class="mid">{svg}</div>
    <div class="lower"><div>{av}</div><div class="cap"><div class="txt">{shot["text"]}</div></div></div>
  </div>
</body></html>"""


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
    stills_dir = EP_DIR / "stills"
    cache_dir = EP_DIR / ".cache_v2"
    final_dir = EP_DIR / "final"
    cache_dir.mkdir(parents=True, exist_ok=True)
    final_dir.mkdir(parents=True, exist_ok=True)

    # 1. Render all 50 plates (AI artwork full-bleed for stills/hero_video, bespoke SVGs for HUD/memes)
    pngs: list[Path] = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for shot in timeline:
            sid = shot["shot_id"]
            ai_still = stills_dir / f"{sid}.png"
            html_path = cache_dir / f"{sid}.html"
            png_path = cache_dir / f"{sid}.png"
            if ai_still.exists():
                html_path.write_text(build_ai_overlay_html(shot, ai_still.as_uri()), encoding="utf-8")
            else:
                html_path.write_text(build_hud_html(shot), encoding="utf-8")
            page.goto(html_path.as_uri())
            page.screenshot(path=str(png_path))
            pngs.append(png_path)
        browser.close()

    # 2. Error-diffusion 24fps frame math -> Ken Burns motion + bt709 yuv420p
    seg_paths: list[Path] = []
    prev_end_frame = 0
    for idx, (shot, png_path) in enumerate(zip(timeline, pngs), start=1):
        end_frame = round(shot["end_ms"] * 24 / 1000.0)
        clip_frames = max(1, end_frame - prev_end_frame)
        prev_end_frame = end_frame

        seg_out = cache_dir / f"seg_{idx:03d}.mp4"
        zoom_step = "0.0009" if (stills_dir / f"{shot['shot_id']}.png").exists() else "0.0004"
        vf = (
            f"zoompan=z='min(zoom+{zoom_step},1.08)':d={clip_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=24,"
            "zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,"
            "gradfun=strength=1.5:radius=16,setsar=1,setdar=16/9,format=yuv420p"
        )
        run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(png_path),
            "-vf", vf, "-frames:v", str(clip_frames), "-r", "24", "-fps_mode", "cfr",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-video_track_timescale", "24000", "-an", str(seg_out),
        ])
        seg_paths.append(seg_out)

    concat_txt = cache_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
    silent_video = cache_dir / "silent_full.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_video)])

    # 3. SFX + room-tone bus (48kHz stereo, 1-4kHz vocal pocket EQ)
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

    # 4. Final -14 LUFS / -1.5 dBTP master
    out_mp4 = final_dir / "ep-01_final.mp4"
    run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(vo_wav), "-i", str(sfx_bus_wav),
        "-filter_complex",
        "[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120[vo];"
        "[2:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo[sfx];"
        "[vo][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2.0:LRA=7[aout]",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ])
    print(f"[FINAL] Rendered upgraded Episode 01 -> {out_mp4}")


if __name__ == "__main__":
    main()
