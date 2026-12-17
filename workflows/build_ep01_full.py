#!/usr/bin/env python3
"""
Build Episode 01 ("What Happens If a Human Tries Thunderclap & Flash?")
Enforces Hydrogen QA & Content-ID Rules via pre_flight_qa.py:
  - Zero header/watermark text
  - <= 3.5s continuous anime motion per cut, <= 35% total anime motion ratio, 100% muted anime
  - Non-colliding Split-Rail PiP layout (1152x648 viewport + 600x920 right-rail Manim HUD + 240x240 narrator)
  - Visual-to-Script semantic lock (Shot 5 shows refs/cnt_nanosuit.jpg when discussing CNT nanosuit)
  - 0-15s Curiosity Hook + Open Loop
Outputs -> 01-flagship-ip-channel/episodes/ep-01/final/ep01_thunderclap_final.mp4
"""

import subprocess
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro import KPipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compositor import build_obsidian_canvas_png, composite_shot
from pre_flight_qa import run_preflight

ROOT = Path(__file__).resolve().parent.parent
EP_DIR = ROOT / "01-flagship-ip-channel" / "episodes" / "ep-01"
REFS = EP_DIR / "refs"
AVATAR_DIR = ROOT / "01-flagship-ip-channel" / "_templates" / "avatar"

SHOTS_SPEC = [
    {
        "id": "s1_hook",
        "vo": "What happens if a real human tries Zenitsu's Thunderclap and Flash? You don't become a lightning god—your legs vaporize in zero point five milliseconds. And even an indestructible carbon-nanotube nanosuit still kills you—here's why.",
        "pad": 0.45,
        "mode": "pip_rail",
        "is_anime_clip": True,
        "max_motion_sec": 3.2,
        "has_gore": False,
        "topic_tags": ["zenitsu", "crouch", "mach1", "hook"],
        "visual_tags": ["zenitsu", "crouch", "sword"],
        "viewport": REFS / "clip1_s1e12_crouch_draw.mp4",
        "hud": ("manim_zenitsu_rail.py", "HookRailHUD", True),
        "avatar": AVATAR_DIR / "narrator_shocked.png",
        "desaturate": True,
    },
    {
        "id": "s2_kinematics",
        "vo": "Accelerating sixty kilograms to three hundred forty-three meters per second over ten centimeters requires five hundred eighty-eight thousand meters per second squared. That is fifty-nine thousand nine hundred sixty-four Gs, lasting zero point five eight milliseconds.",
        "pad": 0.45,
        "mode": "manim_full",
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["kinematics", "gs", "acceleration"],
        "visual_tags": ["kinematics", "gs", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ZenitsuKinematicsProof", False),
        "avatar": AVATAR_DIR / "narrator_explaining.png",
        "desaturate": False,
    },
    {
        "id": "s3_force",
        "vo": "Multiply that by sixty kilograms, and his legs must push with thirty-five point two nine Meganewtons of force. A human Achilles tendon snaps at five point six five kilonewtons, and a tibia fractures around eleven point three. He is exceeding human structural limits by over six thousand times.",
        "pad": 0.45,
        "mode": "manim_full",
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["force", "achilles", "tibia"],
        "visual_tags": ["force", "achilles", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_hud.py", "ZenitsuForceProof", False),
        "avatar": AVATAR_DIR / "narrator_shocked.png",
        "desaturate": False,
    },
    {
        "id": "s4_crater",
        "vo": "Even if his bones were indestructible, concentrating thirty-five Meganewtons through two shoe soles dumps eight hundred eighty-two Megapascals into the floor—over forty times the compressive strength of asphalt. He doesn't dash forward; he detonates a crater.",
        "pad": 0.45,
        "mode": "pip_rail",
        "is_anime_clip": True,
        "max_motion_sec": 3.2,
        "has_gore": False,
        "topic_tags": ["crater", "impact", "floor", "zenitsu"],
        "visual_tags": ["zenitsu", "impact", "tatami", "crater"],
        "viewport": REFS / "clip2_s1e12_sonic_wake.mp4",
        "hud": ("manim_zenitsu_rail.py", "CraterRailHUD", True),
        "avatar": AVATAR_DIR / "narrator_explaining.png",
        "desaturate": True,
    },
    {
        "id": "s5_exosuit",
        "vo": "Now, remember that carbon-nanotube nanosuit we teased at the start? Carbon nanotubes handle up to sixty-three Gigapascals, easily surviving the thrust. The problem is your organs: at sixty thousand Gs, your brain and heart liquefy against your skull and ribcage.",
        "pad": 0.45,
        "mode": "pip_rail",
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["nanosuit", "exosuit", "organs", "cnt"],
        "visual_tags": ["nanosuit", "exosuit", "cnt", "organs"],
        "viewport": REFS / "cnt_nanosuit.jpg",
        "hud": ("manim_zenitsu_rail.py", "ExosuitRailHUD", True),
        "avatar": AVATAR_DIR / "narrator_shocked.png",
        "desaturate": False,
    },
    {
        "id": "s6_rail",
        "vo": "To survive Mach one without superhuman biology, you must lengthen the acceleration stroke. At Colonel John Stapp's forty-six point two G survival limit, you need a one-hundred-thirty-meter electromagnetic launch rail. At a fighter pilot's nine-G limit, you need six hundred sixty-six meters.",
        "pad": 0.45,
        "mode": "manim_full",
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["rail", "stapp", "engineering"],
        "visual_tags": ["rail", "stapp", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ZenitsuLaunchRailProof", False),
        "avatar": AVATAR_DIR / "narrator_explaining.png",
        "desaturate": False,
    },
    {
        "id": "s7_verdict",
        "vo": "Which means every time Zenitsu bounces mid-air in Sixfold, he isn't using breathing techniques—his muscles are generating six gigawatts of pulsed rocket thrust inside a body denser than titanium.",
        "pad": 0.45,
        "mode": "pip_rail",
        "is_anime_clip": True,
        "max_motion_sec": 3.2,
        "has_gore": False,
        "topic_tags": ["sixfold", "verdict", "zenitsu"],
        "visual_tags": ["zenitsu", "sixfold", "lightning"],
        "viewport": REFS / "clip4_s1e17_sixfold_moon.mp4",
        "hud": ("manim_zenitsu_rail.py", "VerdictRailHUD", True),
        "avatar": AVATAR_DIR / "narrator_shocked.png",
        "desaturate": True,
    },
    {
        "id": "s8_bridge",
        "vo": "Next up: what happens when an anime character doesn't move through space at Mach one, but divides it infinitely—the real calculus behind Gojo's Infinity.",
        "pad": 0.65,
        "mode": "pip_rail",
        "is_anime_clip": True,
        "max_motion_sec": 3.0,
        "has_gore": False,
        "topic_tags": ["bridge", "zenitsu", "next"],
        "visual_tags": ["zenitsu", "closeup", "bridge"],
        "viewport": REFS / "clip5_s1e17_breath_closeup.mp4",
        "hud": ("manim_zenitsu_rail.py", "BridgeRailHUD", True),
        "avatar": AVATAR_DIR / "narrator_explaining.png",
        "desaturate": True,
    },
]


def generate_vo(out_wav: Path) -> list[float]:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pipe = KPipeline(lang_code="a")
    sr = 24000
    segments = []
    durations = []
    for shot in SHOTS_SPEC:
        chunks = [a for _, _, a in pipe(shot["vo"], voice="am_adam", speed=1.03)]
        audio = np.concatenate(chunks)
        pad = np.zeros(int(sr * shot["pad"]), dtype=np.float32)
        seg = np.concatenate([audio, pad])
        segments.append(seg)
        durations.append(len(seg) / sr)
    sf.write(str(out_wav), np.concatenate(segments), sr)
    return durations


def render_manim(script_name: str, scene_name: str, transparent: bool, media_dir: Path) -> Path:
    cmd = ["manim"]
    if transparent:
        cmd += ["-t", "--format", "mov"]
    cmd += ["-qh", "--fps", "24", "--media_dir", str(media_dir), str(ROOT / "workflows" / script_name), scene_name]
    subprocess.run(cmd, check=True)
    ext = "mov" if transparent else "mp4"
    stem = Path(script_name).stem
    res_dir = "920p24" if script_name == "manim_zenitsu_rail.py" else "856p24"
    return media_dir / "videos" / stem / res_dir / f"{scene_name}.{ext}"


def main() -> None:
    cache = EP_DIR / ".cache_ep01_v2"
    cache.mkdir(parents=True, exist_ok=True)
    final_mp4 = EP_DIR / "final" / "ep01_thunderclap_final.mp4"
    final_mp4.parent.mkdir(parents=True, exist_ok=True)

    canvas_png = cache / "obsidian_canvas.png"
    build_obsidian_canvas_png(canvas_png)

    vo_wav = cache / "ep01_vo.wav"
    durations = generate_vo(vo_wav)

    # Automated Hydrogen Pre-Flight QA Gate
    run_preflight(SHOTS_SPEC, durations, max_anime_cut_sec=3.5, max_anime_ratio=0.35)

    media_dir = cache / "manim"
    comp_clips = []
    for shot, dur in zip(SHOTS_SPEC, durations):
        script_name, scene_name, is_overlay = shot["hud"]
        manim_path = render_manim(script_name, scene_name, is_overlay, media_dir)

        vp_media = shot["viewport"] if is_overlay else manim_path
        hud_mov = manim_path if is_overlay else None

        out_clip = cache / f"{shot['id']}_comp.mp4"
        composite_shot(
            canvas_png=canvas_png,
            viewport_media=vp_media,
            hud_alpha_mov=hud_mov,
            narrator_png=shot["avatar"],
            out_mp4=out_clip,
            dur_sec=dur,
            desaturate_pip=shot["desaturate"],
            mode=shot["mode"],
            max_motion_sec=shot.get("max_motion_sec"),
        )
        comp_clips.append(out_clip)

    silent_mp4 = cache / "ep01_silent.mp4"
    concat_txt = cache / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in comp_clips) + "\n", encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)], check=True)

    total = sum(durations)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(silent_mp4), "-i", str(vo_wav),
        "-f", "lavfi", "-i", f"anoisesrc=d={total:.3f}:c=pink:r=48000:a=0.006",
        "-filter_complex",
        "[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120[vo];"
        "[2:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo[bed];"
        "[vo][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2.0:LRA=7[aout]",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(final_mp4),
    ], check=True)

    # Extract verification frames: Shot 1 (Hook), Shot 5 (CNT Nanosuit), Shot 6 (Launch Rail)
    t_s1 = 2.0
    t_s5 = sum(durations[:4]) + 3.0
    t_s6 = sum(durations[:5]) + 4.5
    for idx, t in enumerate([t_s1, t_s5, t_s6], start=1):
        subprocess.run(["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(final_mp4), "-vframes", "1", str(cache / f"verify_{idx}.png")], check=True, capture_output=True)

    print(f"[DONE] Episode 01 v2 ({total:.2f}s) -> {final_mp4}")


if __name__ == "__main__":
    main()
