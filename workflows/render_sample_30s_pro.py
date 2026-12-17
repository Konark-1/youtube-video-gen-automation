#!/usr/bin/env python3
"""
Pro 30-Second Sample Renderer (Real AnimateDiff AI Video + Anime Narrator + Kinetic Captions):
- Uses real AI video clips (clips/shot_001_anim.mp4, shot_002_anim.mp4, shot_004_anim.mp4)
  as live moving video backgrounds (not static slides!)
- Uses real Anime/Donghua narrator character portraits (narrator_explaining.png / narrator_shocked.png)
  animated with audio-RMS scale/bobbing + expression switching
- Word-by-word kinetic pop-in captions synced to alignment.json
- Live HUD overlays + animated vector meme crash
- Outputs: 01-flagship-ip-channel/episodes/ep-01/final/sample_30s_v2.mp4
"""

import json
import subprocess
import wave
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright

EP_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "episodes" / "ep-01"
CSS_PATH = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "zero-render" / "system.css"
ENGINE_PATH = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "zero-render" / "engine.js"
AVATAR_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "avatar"


def compute_rms_envelope(wav_path: Path, total_frames: int, fps: int = 24) -> list[float]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        raw = np.frombuffer(wf.readframes(n_frames), dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() > 1:
            raw = raw.reshape(-1, wf.getnchannels()).mean(axis=1)
    spf = sr / fps
    env = []
    for i in range(total_frames):
        s = int(i * spf)
        e = min(len(raw), int((i + 1) * spf))
        rms = float(np.sqrt(np.mean(raw[s:e] ** 2))) if e > s else 0.0
        env.append(min(1.0, rms * 6.5))
    return env


def extract_video_frames(mp4_path: Path, out_dir: Path) -> list[str]:
    """Extract frames from AI video clip as URIs so Playwright can scrub frame-accurately."""
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(out_dir.glob("f_*.jpg"))
    if not existing:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(mp4_path), "-q:v", "2", str(out_dir / "f_%04d.jpg")],
            check=True, capture_output=True,
        )
        existing = sorted(out_dir.glob("f_*.jpg"))
    uris = [p.as_uri() for p in existing]
    # Ping-pong loop for seamless continuous motion
    return uris + uris[-2:0:-1] if len(uris) > 2 else uris


def build_sample_html(shots: list[dict], words: list[dict], rms_env: list[float], clip_frames_map: dict[str, list[str]]) -> str:
    css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    engine = ENGINE_PATH.read_text(encoding="utf-8") if ENGINE_PATH.exists() else ""

    av_expl = (AVATAR_DIR / "narrator_explaining.png").as_uri()
    av_shock = (AVATAR_DIR / "narrator_shocked.png").as_uri()

    shots_js = []
    for s in shots:
        sid = s["shot_id"]
        shots_js.append({
            "shot_id": sid,
            "type": s["type"],
            "start_s": s["start_ms"] / 1000.0,
            "end_s": s["end_ms"] / 1000.0,
            "frames": clip_frames_map.get(sid, []),
        })

    words_js = [
        {"w": w["word"], "s": w["start_ms"] / 1000.0, "e": w["end_ms"] / 1000.0}
        for w in words if w["start_ms"] <= shots[-1]["end_ms"]
    ]

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
{css}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1920px; height:1080px; overflow:hidden; background:#070B12; font-family:"Bahnschrift","Segoe UI",sans-serif; }}
.layer {{ position:absolute; inset:0; }}
.bg-img {{ position:absolute; inset:0; width:1920px; height:1080px; object-fit:cover; transform-origin:center center; }}
.vignette {{ position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse at center, transparent 42%, rgba(7,11,18,0.82) 100%); }}
.kinetic-wrap {{
  position:absolute; bottom:58px; left:280px; right:120px;
  display:flex; justify-content:center; align-items:center; pointer-events:none;
}}
.kinetic-pill {{
  display:inline-flex; gap:18px; padding:14px 30px; border-radius:10px;
  background:rgba(7,11,18,0.82); backdrop-filter:blur(10px);
  border:2px solid rgba(0,229,255,0.4); box-shadow:0 12px 32px rgba(0,0,0,0.75);
}}
.kw {{ font-size:56px; font-weight:900; letter-spacing:0.02em; color:#94A3B8; }}
.kw.active {{ color:#FFFFFF; text-shadow:0 0 22px rgba(0,229,255,0.85); }}
.avatar-dock {{
  position:absolute; bottom:38px; left:54px; z-index:20;
  width:190px; height:190px; border-radius:50%; overflow:hidden;
  border:4px solid #00E5FF; box-shadow:0 10px 28px rgba(0,0,0,0.85);
  background:#111827;
}}
.avatar-dock img {{ width:100%; height:100%; object-fit:cover; transform-origin:center top; }}
</style></head>
<body>
  <div class="bg-plane far"></div>
  <div class="bg-plane mid"></div>
  <div id="scene-layer" class="layer"><img id="vid-frame" class="bg-img" style="display:none;"/></div>
  <div class="vignette"></div>
  <div id="hud-layer" class="layer"></div>
  <div class="avatar-dock" id="av-wrap"><img id="av-img" src="{av_expl}"/></div>
  <div class="kinetic-wrap"><div class="kinetic-pill" id="k-pill"></div></div>

<script>
{engine}
const SHOTS = {json.dumps(shots_js)};
const WORDS = {json.dumps(words_js)};
const RMS = {json.dumps(rms_env)};
const AV_EXPL = {json.dumps(av_expl)};
const AV_SHOCK = {json.dumps(av_shock)};

const vidImg = document.getElementById('vid-frame');
const hudLayer = document.getElementById('hud-layer');
const kPill = document.getElementById('k-pill');
const avWrap = document.getElementById('av-wrap');
const avImg = document.getElementById('av-img');

function activeShot(t) {{
  for (let i = 0; i < SHOTS.length; i++) {{
    if (t >= SHOTS[i].start_s && t < SHOTS[i].end_s) return SHOTS[i];
  }}
  return SHOTS[SHOTS.length - 1];
}}

function renderKineticCaptions(t) {{
  let idx = 0;
  for (let i = 0; i < WORDS.length; i++) {{
    if (t >= WORDS[i].s) idx = i;
  }}
  const groupStart = Math.floor(idx / 3) * 3;
  const group = WORDS.slice(groupStart, groupStart + 3);
  kPill.innerHTML = group.map((w, j) => {{
    const isAct = (groupStart + j) === idx;
    const sp = isAct ? spring(t, w.s, 260, 18) : 1;
    const sc = isAct ? (0.95 + 0.14 * sp) : 1.0;
    return `<span class="kw ${{isAct ? 'active' : ''}}" style="transform:scale(${{sc.toFixed(3)}})">${{w.w}}</span>`;
  }}).join('');
}}

registerRenderer(function(t) {{
  const s = activeShot(t);
  const lt = Math.max(0, t - s.start_s);
  const dur = Math.max(0.1, s.end_s - s.start_s);

  // 1. Live AI Video Frame Scrubbing (when AnimateDiff clip exists)
  if (s.frames && s.frames.length > 0) {{
    const vfIdx = Math.floor(lt * 16) % s.frames.length;
    vidImg.src = s.frames[vfIdx];
    vidImg.style.display = 'block';
    vidImg.style.transform = cam(lt, dur, 1.0, 1.06, 0, 0);
  }} else {{
    vidImg.style.display = 'none';
  }}

  // 2. HUD & Vector Layers
  if (s.shot_id === 'shot_001') {{
    const sp = spring(lt, 0.15, 200, 16);
    hudLayer.innerHTML = `<svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <rect x="1420" y="110" width="380" height="100" rx="10" fill="rgba(7,11,18,0.85)" stroke="#FF2A4B" stroke-width="4" opacity="${{sp.toFixed(2)}}"/>
      <text x="1610" y="175" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="42" font-weight="900">0.2s BLACKOUT</text>
    </svg>`;
  }} else if (s.shot_id === 'shot_002') {{
    const mph = odometer(lt, 0.1, dur * 0.75, 18, 99, 0);
    const p = seg(lt, 0, dur);
    hudLayer.innerHTML = `<svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <path d="M180 780 Q960 120 1740 420" fill="none" stroke="#00E5FF" stroke-width="5" stroke-dasharray="1800" stroke-dashoffset="${{(1800*(1-p)).toFixed(1)}}"/>
      <rect x="1420" y="110" width="380" height="130" rx="10" fill="rgba(7,11,18,0.84)" stroke="#00E5FF" stroke-width="3"/>
      <text x="1610" y="180" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="56" font-weight="900">${{mph}} MPH</text>
      <text x="1610" y="218" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="22">44.4 m/s TANGENTIAL</text>
    </svg>`;
  }} else if (s.shot_id === 'shot_003') {{
    const p = seg(lt, 0.05, dur * 0.75);
    hudLayer.innerHTML = `<svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <rect x="340" y="260" width="340" height="240" rx="14" fill="rgba(0,229,255,0.1)" stroke="#00E5FF" stroke-width="4"/>
      <text x="510" y="390" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="36" font-weight="bold">HIP WINCH</text>
      <rect x="1240" y="260" width="340" height="240" rx="14" fill="rgba(255,158,0,0.1)" stroke="#FF9E00" stroke-width="4"/>
      <text x="1410" y="390" text-anchor="middle" fill="#FF9E00" font-family="monospace" font-size="36" font-weight="bold">GAS TANK</text>
      <path d="M680 380 Q960 120 1240 380" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-dasharray="800" stroke-dashoffset="${{(800*(1-p)).toFixed(1)}}"/>
      <circle cx="${{lerp(680,1240,p).toFixed(1)}}" cy="${{(380 - Math.sin(p*Math.PI)*130).toFixed(1)}}" r="16" fill="#FF2A4B"/>
    </svg>`;
  }} else if (s.shot_id === 'shot_004') {{
    const g = odometer(lt, 0.1, dur * 0.7, 1.0, 40.2, 1);
    const pulseOp = 0.25 + 0.45 * pulse(lt, 2.5);
    hudLayer.innerHTML = `<svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <rect x="0" y="0" width="1920" height="1080" fill="none" stroke="#FF2A4B" stroke-width="24" opacity="${{pulseOp.toFixed(2)}}"/>
      <rect x="1340" y="110" width="460" height="140" rx="10" fill="rgba(7,11,18,0.88)" stroke="#FF2A4B" stroke-width="4"/>
      <text x="1570" y="185" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="54" font-weight="900">${{g}} Gs</text>
      <text x="1570" y="226" text-anchor="middle" fill="#FF9E00" font-family="monospace" font-size="22">PILOT ANTI-G LIMIT: 9.0 Gs</text>
    </svg>`;
  }} else if (s.shot_id === 'shot_005') {{
    const hitT = 0.65;
    const x = lt < hitT ? lerp(180, 1140, easeInCubic(lt / hitT)) : lerp(1140, 1060, easeOutCubic(Math.min(1, (lt - hitT) / 0.35)));
    const [dx, dy] = shake(lt, hitT, 7);
    const boom = lt >= hitT ? 1 : 0;
    hudLayer.innerHTML = `<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="transform:translate(${{dx.toFixed(1)}}px,${{dy.toFixed(1)}}px)">
      <rect x="140" y="700" width="1640" height="10" fill="#8A959E"/>
      <rect x="1340" y="210" width="170" height="490" fill="#2A3441" stroke="#C4D0D9" stroke-width="5"/>
      <text x="1425" y="455" text-anchor="middle" fill="#FF9E00" font-family="monospace" font-size="30" font-weight="bold" transform="rotate(-90 1425 455)">NEWTON'S 1ST LAW</text>
      <g transform="translate(${{x.toFixed(1)}}, 460)">
        <circle cx="80" cy="40" r="32" fill="none" stroke="#FFFFFF" stroke-width="6"/>
        <line x1="80" y1="72" x2="65" y2="155" stroke="#FFFFFF" stroke-width="6"/>
        <line x1="72" y1="105" x2="155" y2="95" stroke="#FFFFFF" stroke-width="6"/>
        <line x1="65" y1="155" x2="135" y2="185" stroke="#FFFFFF" stroke-width="6"/>
        <rect x="35" y="130" width="60" height="36" rx="4" fill="#FF9E00"/>
        <circle cx="45" cy="225" r="14" fill="#C4D0D9"/><circle cx="115" cy="225" r="14" fill="#C4D0D9"/>
        <line x1="35" y1="195" x2="125" y2="195" stroke="#8A959E" stroke-width="6"/>
      </g>
      <polygon points="1335,390 1280,350 1300,410 1240,440 1305,470 1285,530 1335,490" fill="#FF2A4B" opacity="${{boom}}"/>
      <text x="1080" y="310" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="76" font-weight="900" opacity="${{boom}}">*BONK*</text>
    </svg>`;
  }} else {{
    const s1 = spring(lt, 0.2, 220, 18), s2 = spring(lt, 1.3, 220, 18), s3 = spring(lt, 2.5, 220, 18), s4 = spring(lt, 3.8, 220, 18);
    hudLayer.innerHTML = `<svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <g transform="translate(220,160) scale(${{s1.toFixed(3)}})" opacity="${{s1.toFixed(2)}}"><rect width="680" height="240" rx="14" fill="rgba(0,229,255,0.08)" stroke="#FF2A4B" stroke-width="4"/><text x="340" y="105" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="40" font-weight="bold">01 LAUNCH TENSION</text><text x="340" y="165" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="30">119,000 N (FAIL)</text></g>
      <g transform="translate(1020,160) scale(${{s2.toFixed(3)}})" opacity="${{s2.toFixed(2)}}"><rect width="680" height="240" rx="14" fill="rgba(0,229,255,0.08)" stroke="#FF2A4B" stroke-width="4"/><text x="340" y="105" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="40" font-weight="bold">02 40-G TURN</text><text x="340" y="165" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="30">0.2s G-LOC (FAIL)</text></g>
      <g transform="translate(220,460) scale(${{s3.toFixed(3)}})" opacity="${{s3.toFixed(2)}}"><rect width="680" height="240" rx="14" fill="rgba(0,229,255,0.08)" stroke="#FF2A4B" stroke-width="4"/><text x="340" y="105" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="40" font-weight="bold">03 HIP TORQUE</text><text x="340" y="165" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="30">LUMBAR SNAP (FAIL)</text></g>
      <g transform="translate(1020,460) scale(${{s4.toFixed(3)}})" opacity="${{s4.toFixed(2)}}"><rect width="680" height="240" rx="14" fill="rgba(0,229,255,0.08)" stroke="#FF2A4B" stroke-width="4"/><text x="340" y="105" text-anchor="middle" fill="#00E5FF" font-family="monospace" font-size="40" font-weight="bold">04 CRYO GAS</text><text x="340" y="165" text-anchor="middle" fill="#FF2A4B" font-family="monospace" font-size="30">-78 C FREEZE (FAIL)</text></g>
    </svg>`;
  }}

  // 3. Anime Narrator Expression + RMS Pulse & Bob
  const fIdx = Math.min(RMS.length - 1, Math.max(0, Math.round(t * 24)));
  const amp = RMS[fIdx] || 0;
  const isShocked = (s.shot_id === 'shot_001' || s.shot_id === 'shot_004');
  avImg.src = isShocked ? AV_SHOCK : AV_EXPL;
  avWrap.style.borderColor = isShocked ? '#FF2A4B' : '#00E5FF';
  avWrap.style.transform = `translateY(${{(Math.sin(t * 7.0) * (1.5 + amp * 7.0)).toFixed(1)}}px) scale(${{(1.0 + amp * 0.04).toFixed(3)}})`;

  renderKineticCaptions(t);
}});
</script></body></html>"""


def main() -> None:
    timeline = json.loads((EP_DIR / "timeline.json").read_text(encoding="utf-8"))[:6]
    words = json.loads((EP_DIR / "audio" / "alignment.json").read_text(encoding="utf-8"))
    vo_wav = EP_DIR / "audio" / "vo_master.wav"
    clips_dir = EP_DIR / "clips"
    cache_dir = EP_DIR / ".cache_sample_pro"
    final_dir = EP_DIR / "final"
    cache_dir.mkdir(parents=True, exist_ok=True)
    final_dir.mkdir(parents=True, exist_ok=True)

    clip_frames_map = {}
    for sid in ("shot_001", "shot_002", "shot_004"):
        anim_mp4 = clips_dir / f"{sid}_anim.mp4"
        if anim_mp4.exists():
            clip_frames_map[sid] = extract_video_frames(anim_mp4, cache_dir / f"frames_{sid}")

    dur_sec = timeline[-1]["end_ms"] / 1000.0
    total_frames = round(dur_sec * 24)
    rms_env = compute_rms_envelope(vo_wav, total_frames, fps=24)

    html_path = cache_dir / "sample_pro.html"
    html_path.write_text(build_sample_html(timeline, words, rms_env, clip_frames_map), encoding="utf-8")

    silent_mp4 = cache_dir / "sample_silent_v3.mp4"
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(html_path.as_uri())

        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-r", "24", "-i", "-",
                "-vf", "zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,gradfun=strength=1.5:radius=16,setsar=1,setdar=16/9,format=yuv420p",
                "-r", "24", "-fps_mode", "cfr", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-video_track_timescale", "24000", "-an", str(silent_mp4),
            ],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        for f_idx in range(total_frames):
            page.evaluate(f"window.seekTo({(f_idx / 24.0):.4f})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=95))
        ff.stdin.close()
        err = ff.stderr.read().decode(errors="ignore")
        if ff.wait() != 0:
            raise RuntimeError(f"FFmpeg failed:\n{err}")
        browser.close()

    out_mp4 = final_dir / "sample_30s_v2.mp4"
    bonk_ms = timeline[4]["start_ms"] + 650
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(silent_mp4),
        "-t", f"{dur_sec:.3f}", "-i", str(vo_wav),
        "-f", "lavfi", "-i", f"anoisesrc=d={dur_sec:.3f}:c=pink:r=48000:a=0.008",
        "-f", "lavfi", "-i", "sine=f=55:d=0.45:r=48000",
        "-f", "lavfi", "-i", "sine=f=185:d=0.22:r=48000",
        "-filter_complex",
        "[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120[vo];"
        "[3:a]afade=t=out:st=0.05:d=0.40,volume=0.45[sub];"
        f"[4:a]afade=t=out:st=0.02:d=0.18,adelay={bonk_ms}|{bonk_ms},volume=0.55[bonk];"
        "[2:a][sub][bonk]amix=inputs=3:normalize=0,aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,equalizer=f=2200:t=q:w=1.2:g=-3.5[sfx];"
        "[vo][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2.0:LRA=7[aout]",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ], check=True)
    print(f"[SAMPLE] Rendered pro animated 30s sample -> {out_mp4}")


if __name__ == "__main__":
    main()
