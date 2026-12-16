#!/usr/bin/env python3
"""
True 24fps Animated Video Renderer for Episode 01 (No PPT slides, No top watermarks):
1. Uses engine.js (window.seekTo(t)) to render true 24fps frame-by-frame animations
   for vector memes (rolling office chair crash + screen shake), physics curves (live draw + odometer),
   overload bars, and talking/bobbing host avatar.
2. Uses real 16:9 DreamShaper-8 scenes with alternating Ken Burns pan/zoom + live animated host avatar.
3. Zero top watermarks, zero slide numbers, zero debug tags.
4. Error-diffusion 24fps frame math, bt709 TV range, 48kHz stereo, -14 LUFS / -2.0 dBTP.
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


def avatar_html(expr: str, accent: str) -> str:
    eyes = {
        "shocked": '<circle cx="62" cy="72" r="10" fill="#FFFFFF"/><circle cx="62" cy="72" r="4" fill="#070B12"/><circle cx="98" cy="72" r="10" fill="#FFFFFF"/><circle cx="98" cy="72" r="4" fill="#070B12"/>',
        "deadpan": '<line x1="50" y1="72" x2="74" y2="72" stroke="#FFFFFF" stroke-width="5"/><line x1="86" y1="72" x2="110" y2="72" stroke="#FFFFFF" stroke-width="5"/>',
        "sweating": '<path d="M52 76 Q62 64 72 76" fill="none" stroke="#FFFFFF" stroke-width="4"/><path d="M88 76 Q98 64 108 76" fill="none" stroke="#FFFFFF" stroke-width="4"/><path d="M126 54 Q134 70 126 76 Q118 70 126 54 Z" fill="#00E5FF"/>',
        "pointing": '<circle cx="62" cy="72" r="6" fill="#00E5FF"/><circle cx="98" cy="72" r="6" fill="#00E5FF"/>',
        "explaining": '<circle cx="62" cy="72" r="6" fill="#FFFFFF"/><circle cx="98" cy="72" r="6" fill="#FFFFFF"/>',
    }.get(expr, '<circle cx="62" cy="72" r="6" fill="#FFFFFF"/><circle cx="98" cy="72" r="6" fill="#FFFFFF"/>')

    return f"""<svg id="av" width="145" height="155" viewBox="0 0 160 170" style="filter:drop-shadow(0 6px 16px rgba(0,0,0,0.85));">
      <path d="M26 168 Q26 122 80 122 Q134 122 134 168 Z" fill="#111827" stroke="{accent}" stroke-width="3"/>
      <circle cx="80" cy="76" r="44" fill="#1E293B" stroke="{accent}" stroke-width="4"/>
      <rect x="44" y="54" width="72" height="34" rx="10" fill="#070B12" stroke="{accent}" stroke-width="2"/>
      {eyes}
      <ellipse id="av-mouth" cx="80" cy="102" rx="11" ry="6" fill="#FF2A4B" stroke="#FFFFFF" stroke-width="3"/>
    </svg>"""


def build_animated_html(shot: dict, dur_sec: float, bg_uri: str | None) -> str:
    css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    engine = ENGINE_PATH.read_text(encoding="utf-8") if ENGINE_PATH.exists() else ""
    sid = shot["shot_id"]
    stype = shot["type"]
    accent = ACCENT_BY_TYPE.get(stype, "#00E5FF")
    expr = pick_expression(shot)
    av = "" if stype == "chapter" else avatar_html(expr, accent)

    # Background & center stage
    if bg_uri:
        center_html = f'<img id="bg" class="bg" src="{bg_uri}"/>'
        script_anim = f"""
        const bg = document.getElementById('bg');
        const p = Math.min(1, t / {dur_sec:.3f});
        const scale = 1.0 + 0.08 * p;
        const tx = (({hash(sid) % 3}) - 1) * 28 * p;
        bg.style.transform = `scale(${{scale.toFixed(4)}}) translateX(${{tx.toFixed(1)}}px)`;
        """
    elif stype == "chapter":
        center_html = f"""
        <svg id="stage" width="1600" height="600" viewBox="0 0 1600 600">
          <rect id="line1" x="200" y="160" width="0" height="4" fill="#00E5FF"/>
          <text id="ctitle" x="800" y="310" text-anchor="middle" fill="#FFFFFF" font-family="Bahnschrift,sans-serif" font-size="82" font-weight="800" opacity="0">{shot["title"]}</text>
          <rect id="line2" x="200" y="400" width="0" height="4" fill="#00E5FF"/>
        </svg>"""
        script_anim = f"""
        const p = seg(t, 0, 0.45);
        document.getElementById('line1').setAttribute('width', (1200 * p).toFixed(1));
        document.getElementById('line2').setAttribute('width', (1200 * p).toFixed(1));
        document.getElementById('ctitle').setAttribute('opacity', seg(t, 0.1, 0.5).toFixed(3));
        """
    elif sid in ("shot_005", "shot_019", "shot_040"):
        label = "NEWTON'S 1ST LAW" if sid == "shot_005" else ("200ms BRAIN PING" if sid == "shot_019" else "-78 C CRYO FREEZE")
        center_html = f"""
        <svg id="stage" width="1500" height="620" viewBox="0 0 1500 620">
          <rect x="80" y="480" width="1340" height="8" fill="#8A959E"/>
          <rect x="1080" y="90" width="150" height="390" fill="#2A3441" stroke="#C4D0D9" stroke-width="4"/>
          <text x="1155" y="285" text-anchor="middle" fill="#FF9E00" font-family="monospace" font-size="26" font-weight="bold" transform="rotate(-90 1155 285)">{label}</text>
          <g id="rider">
            <circle cx="80" cy="40" r="32" fill="none" stroke="#FFFFFF" stroke-width="6"/>
            <line x1="80" y1="72" x2="65" y2="155" stroke="#FFFFFF" stroke-width="6"/>
            <line x1="72" y1="105" x2="155" y2="95" stroke="#FFFFFF" stroke-width="6"/>
            <line x1="65" y1="155" x2="135" y2="185" stroke="#FFFFFF" stroke-width="6"/>
            <rect x="35" y="130" width="60" height="36" rx="4" fill="#FF9E00"/>
            <circle cx="45" cy="225" r="14" fill="#C4D0D9"/><circle cx="115" cy="225" r="14" fill="#C4D0D9"/>
            <line x1="35" y1="195" x2="125" y2="195" stroke="#8A959E" stroke-width="6"/>
          </g>
          <polygon id="boom" points="1075,210 1030,175 1045,225 995,250 1050,275 1030,325 1075,290" fill="#FF2A4B" opacity="0"/>
          <text id="bonk" x="880" y="165" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="64" font-weight="900" opacity="0">*BONK*</text>
        </svg>"""
        script_anim = """
        const hitT = 0.65;
        let x = t < hitT ? lerp(140, 910, easeInCubic(t / hitT)) : lerp(910, 860, easeOutCubic(Math.min(1, (t - hitT) / 0.35)));
        const [dx, dy] = shake(t, hitT, 6);
        document.getElementById('rider').setAttribute('transform', `translate(${x.toFixed(1)}, 240)`);
        document.getElementById('stage').style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
        const showBoom = t >= hitT ? 1 : 0;
        document.getElementById('boom').setAttribute('opacity', showBoom);
        document.getElementById('bonk').setAttribute('opacity', showBoom);
        """
    elif sid in ("shot_008", "shot_010", "shot_021", "shot_023"):
        center_html = f"""
        <svg id="stage" width="1500" height="620" viewBox="0 0 1500 620">
          <g stroke="rgba(196,208,217,0.16)" stroke-width="1">
            <line x1="120" y1="100" x2="1380" y2="100"/><line x1="120" y1="220" x2="1380" y2="220"/>
            <line x1="120" y1="340" x2="1380" y2="340"/><line x1="120" y1="460" x2="1380" y2="460"/>
            <line x1="120" y1="80" x2="120" y2="490"/><line x1="540" y1="80" x2="540" y2="490"/>
            <line x1="960" y1="80" x2="960" y2="490"/><line x1="1380" y1="80" x2="1380" y2="490"/>
          </g>
          <path id="curve" d="M120 460 Q480 430 780 250 T1340 105" fill="none" stroke="#00E5FF" stroke-width="7" stroke-dasharray="1500" stroke-dashoffset="1500"/>
          <circle id="dot" cx="120" cy="460" r="14" fill="#FF2A4B" opacity="0"/>
          <rect x="860" y="105" width="460" height="130" rx="10" fill="rgba(7,11,18,0.88)" stroke="#FF2A4B" stroke-width="3"/>
          <text x="1090" y="165" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="40" font-weight="bold">{shot["title"]}</text>
          <text id="odo" x="1090" y="212" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="28">LOAD: 0%</text>
        </svg>"""
        script_anim = f"""
        const p = seg(t, 0.1, Math.max(0.8, {dur_sec:.2f} * 0.7));
        document.getElementById('curve').setAttribute('stroke-dashoffset', (1500 * (1 - p)).toFixed(1));
        document.getElementById('dot').setAttribute('opacity', p > 0.95 ? '1' : '0');
        document.getElementById('dot').setAttribute('cx', '1340');
        document.getElementById('dot').setAttribute('cy', '105');
        document.getElementById('odo').textContent = 'LOAD: ' + Math.round(p * 100) + '%';
        """
    else:
        center_html = f"""
        <svg id="stage" width="1500" height="620" viewBox="0 0 1500 620">
          <circle id="ring1" cx="750" cy="300" r="230" fill="none" stroke="rgba(0,229,255,0.28)" stroke-width="3" stroke-dasharray="18 10"/>
          <circle id="ring2" cx="750" cy="300" r="165" fill="none" stroke="{accent}" stroke-width="4" stroke-dasharray="55 20"/>
          <rect x="180" y="420" width="1140" height="44" rx="8" fill="rgba(196,208,217,0.12)" stroke="{accent}" stroke-width="2"/>
          <rect id="bar" x="180" y="420" width="0" height="44" rx="8" fill="{accent}"/>
          <text x="750" y="295" text-anchor="middle" fill="#FFFFFF" font-family="Bahnschrift,sans-serif" font-size="58" font-weight="800">{shot["title"]}</text>
          <text id="pct" x="750" y="345" text-anchor="middle" fill="{accent}" font-family="monospace" font-size="28">ANALYZING...</text>
        </svg>"""
        script_anim = f"""
        const p = seg(t, 0.05, Math.max(0.7, {dur_sec:.2f} * 0.65));
        document.getElementById('bar').setAttribute('width', (1140 * p).toFixed(1));
        document.getElementById('ring1').setAttribute('transform', `rotate(${{(t*22).toFixed(1)}} 750 300)`);
        document.getElementById('ring2').setAttribute('transform', `rotate(${{(-t*38).toFixed(1)}} 750 300)`);
        document.getElementById('pct').textContent = 'SYSTEM TELEMETRY // ' + Math.round(p * 100) + '%';
        """

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
{css}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1920px; height:1080px; overflow:hidden; background:#070B12; font-family:"Bahnschrift","Segoe UI",sans-serif; }}
.bg {{ position:absolute; inset:0; width:1920px; height:1080px; object-fit:cover; transform-origin:center center; }}
.vignette {{ position:absolute; inset:0; background:radial-gradient(ellipse at center, transparent 48%, rgba(7,11,18,0.82) 100%), linear-gradient(to top, rgba(7,11,18,0.92) 0%, rgba(7,11,18,0.28) 24%, transparent 45%); }}
.center-wrap {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; padding-bottom:130px; }}
.lower {{ position:absolute; bottom:46px; left:72px; right:72px; display:flex; align-items:flex-end; gap:24px; }}
.cap-box {{ flex:1; background:rgba(7,11,18,0.84); backdrop-filter:blur(8px); border-left:5px solid {accent}; padding:18px 26px; border-radius:6px; }}
.cap-txt {{ font-size:40px; font-weight:700; color:#FFFFFF; line-height:1.18; text-shadow:0 2px 8px rgba(0,0,0,0.85); }}
</style></head>
<body>
  <div class="bg-plane far"></div>
  <div class="bg-plane mid"></div>
  {"<div class='center-wrap'>" + center_html + "</div>" if not bg_uri else center_html}
  <div class="vignette"></div>
  {"<div class='lower'><div id='av-wrap'>" + av + "</div><div class='cap-box'><div class='cap-txt'>" + shot["text"] + "</div></div></div>" if stype != "chapter" else ""}
  <script>
  {engine}
  registerRenderer(function(t) {{
    {script_anim}
    const avWrap = document.getElementById('av-wrap');
    const avMouth = document.getElementById('av-mouth');
    if (avWrap) {{
      const bob = Math.sin(t * 7.5) * 4;
      avWrap.style.transform = `translateY(${{bob.toFixed(1)}}px)`;
    }}
    if (avMouth) {{
      const ry = 3 + 7 * pulse(t, 4.2);
      avMouth.setAttribute('ry', ry.toFixed(1));
    }}
  }});
  </script>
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
    cache_dir = EP_DIR / ".cache_v3"
    final_dir = EP_DIR / "final"
    cache_dir.mkdir(parents=True, exist_ok=True)
    final_dir.mkdir(parents=True, exist_ok=True)

    seg_paths: list[Path] = []
    prev_end_frame = 0

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})

        for idx, shot in enumerate(timeline, start=1):
            sid = shot["shot_id"]
            end_frame = round(shot["end_ms"] * 24 / 1000.0)
            clip_frames = max(1, end_frame - prev_end_frame)
            prev_end_frame = end_frame
            dur_sec = clip_frames / 24.0

            seg_out = cache_dir / f"seg_{idx:03d}.mp4"
            if seg_out.exists() and seg_out.stat().st_size > 1000:
                seg_paths.append(seg_out)
                continue

            ai_still = stills_dir / f"{sid}.png"
            bg_uri = ai_still.as_uri() if ai_still.exists() else None
            html_path = cache_dir / f"{sid}.html"
            html_path.write_text(build_animated_html(shot, dur_sec, bg_uri), encoding="utf-8")
            page.goto(html_path.as_uri())

            # Pipe 24fps animated JPEG frames directly into FFmpeg (4x faster than PNG, zero PPT!)
            ff = subprocess.Popen(
                [
                    "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-r", "24", "-i", "-",
                    "-vf", "zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,gradfun=strength=1.5:radius=16,setsar=1,setdar=16/9,format=yuv420p",
                    "-r", "24", "-fps_mode", "cfr", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                    "-video_track_timescale", "24000", "-an", str(seg_out),
                ],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            )
            for f_idx in range(clip_frames):
                t = f_idx / 24.0
                page.evaluate(f"window.seekTo({t:.4f})")
                jpg_bytes = page.screenshot(type="jpeg", quality=95)
                ff.stdin.write(jpg_bytes)
            ff.stdin.close()
            err = ff.stderr.read().decode(errors="ignore")
            if ff.wait() != 0:
                raise RuntimeError(f"FFmpeg pipe failed on {sid}:\n{err}")

            seg_paths.append(seg_out)
            print(f"[RENDER] {sid} ({clip_frames} animated frames @ 24fps)")

        browser.close()

    concat_txt = cache_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
    silent_video = cache_dir / "silent_full.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_video)])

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
    print(f"[FINAL] Rendered true 24fps animated Episode 01 -> {out_mp4}")


if __name__ == "__main__":
    main()
