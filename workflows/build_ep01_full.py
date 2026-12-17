#!/usr/bin/env python3
"""
Build Episode 01 ("What Happens If a Human Tries Thunderclap & Flash?")
Hydrogen Full-Bleed 1920x1080 Cinema Pipeline:
  - 100% Full-Bleed 1920x1080 Visual Stage (Veo AI + L->R Anime Montages + 1080p Manim Proofs)
  - Zero-Loop Slow-Mo for Veo clips + Gemini sparkle removal (5% crop + delogo)
  - Strict 1-Directional Left-to-Right (L->R) Motion Continuity across all shots
  - Compact Top-Right Glass Telemetry Pill (<=12% footprint, VO-synced)
  - Selective 168x168 Animated Techwear Avatar at (48, 792) (hidden on pure Manim proofs)
"""

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_engine import build_audio_tracks, master_video_audio, write_ass_captions
from compositor import composite_shot
from pre_flight_qa import run_preflight

ROOT = Path(__file__).resolve().parent.parent
EP_DIR = ROOT / "01-flagship-ip-channel" / "episodes" / "ep-01"
REFS = EP_DIR / "refs"
AVATAR_DIR = ROOT / "01-flagship-ip-channel" / "_templates" / "avatar"

SHOTS_SPEC = [
    {
        "id": "s1_hook",
        "phrases": [
            ("What happens if your speed jumps from zero to seven hundred sixty-seven miles per hour in ten centimeters?", 1.16, "sub_drop", False),
            ("In half a millisecond, you hit Mach one.", 1.14, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": True,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["mach1", "hook"],
        "visual_tags": ["mach1", "silhouette", "hook"],
        "viewport": REFS / "veo_mach1_ltr_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "HookRailHUD", True),
        "avatar": AVATAR_DIR / "user_thinking.gif",
        "desaturate": False,
    },
    {
        "id": "s1_skinburn",
        "phrases": [
            ("At first, your skin flashes to plasma—air compression cooks your face before your brain even registers you moved.", 1.16, "ui_click", False),
            ("Your shoes? Vaporized. Your bones? Powdered under sixty thousand Gs.", 1.06, "thud", True),
            ("And even an indestructible carbon-nanotube nanosuit still kills you... so how does ONE character pull this off asleep?", 1.15, "ui_click", False),
        ],
        "pad": 0.30,
        "is_veo": True,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["burn", "skin", "gs", "nanosuit"],
        "visual_tags": ["burn", "skin", "mach1"],
        "viewport": REFS / "veo_skin_burn_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "SkinBurnRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif",
        "desaturate": False,
    },
    {
        "id": "s1b_reveal",
        "phrases": [
            ("That character is Zenitsu, and his Thunderclap and Flash...", 1.16, "sub_drop", False),
            ("...breaks the sound barrier at three hundred forty-three meters per second...", 1.15, "ui_click", False),
            ("...from a ten-centimeter crouch.", 1.14, "ui_click", False),
            ("Run the real physics, and every single frame is impossible.", 1.06, "thud", True),
        ],
        "pad": 0.30,
        "is_veo": False,
        "is_anime_clip": True,
        "max_motion_sec": 3.2,
        "has_gore": False,
        "topic_tags": ["zenitsu", "crouch", "mach1"],
        "visual_tags": ["zenitsu", "crouch", "sword"],
        "viewport": REFS / "montage_reveal_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "RevealRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif",
        "desaturate": True,
    },
    {
        "id": "s2_kinematics",
        "phrases": [
            ("Accelerating sixty kilograms to Mach one over ten centimeters requires five hundred eighty-eight thousand meters per second squared.", 1.16, "ui_click", False),
            ("That is fifty-nine thousand nine hundred sixty-four Gs, lasting zero point five eight milliseconds.", 1.12, "sub_drop", False),
        ],
        "pad": 0.30,
        "is_veo": False,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["kinematics", "gs", "acceleration"],
        "visual_tags": ["kinematics", "gs", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ZenitsuKinematicsProof", False),
        "avatar": None,
        "desaturate": False,
    },
    {
        "id": "s3_force",
        "phrases": [
            ("Multiply that by sixty kilograms, and his legs push with thirty-five point two nine Meganewtons.", 1.16, "ui_click", False),
            ("A human Achilles snaps at five point six five kilonewtons, and a tibia breaks at eleven point three.", 1.15, "ui_click", False),
            ("Congratulations—you just invented a sword-wielding human smoothie.", 1.03, "thud", True),
        ],
        "pad": 0.30,
        "is_veo": False,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["force", "achilles", "tibia"],
        "visual_tags": ["force", "achilles", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_hud.py", "ZenitsuForceProof", False),
        "avatar": AVATAR_DIR / "user_shocked.gif",
        "desaturate": False,
    },
    {
        "id": "s4_crater",
        "phrases": [
            ("Even with indestructible bones, thirty-five Meganewtons...", 1.15, "ui_click", False),
            ("...concentrated through two shoe soles...", 1.15, "ui_click", False),
            ("...dumps eight hundred eighty-two Megapascals straight into the floor.", 1.14, "sub_drop", False),
            ("That is forty-four times asphalt's limit—he detonates a crater.", 1.12, "ui_click", False),
        ],
        "pad": 0.30,
        "is_veo": True,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["crater", "impact", "floor", "zenitsu"],
        "visual_tags": ["zenitsu", "impact", "tatami", "crater"],
        "viewport": REFS / "veo_crater_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "CraterRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif",
        "desaturate": False,
    },
    {
        "id": "s5_exosuit",
        "phrases": [
            ("Now remember that carbon-nanotube nanosuit from the hook?", 1.16, "ui_click", False),
            ("Carbon nanotubes handle sixty-three Gigapascals, easily surviving the thrust.", 1.15, "ui_click", False),
            ("The catch is your internal organs at sixty thousand Gs.", 1.14, "sub_drop", False),
            ("Your brain and heart instantly liquefy against your own skull.", 1.06, "thud", True),
        ],
        "pad": 0.30,
        "is_veo": True,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["nanosuit", "exosuit", "organs", "cnt"],
        "visual_tags": ["nanosuit", "exosuit", "cnt", "organs"],
        "viewport": REFS / "veo_cnt_nanosuit_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "ExosuitRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif",
        "desaturate": False,
    },
    {
        "id": "s6_rail",
        "phrases": [
            ("To survive Mach one without anime plot armor, you must lengthen the launch stroke.", 1.16, "ui_click", False),
            ("At John Stapp's forty-six G survival limit, you need a one-hundred-thirty-meter electromagnetic rail—and six hundred sixty-six meters for a fighter pilot's nine-G limit.", 1.14, "ui_click", False),
        ],
        "pad": 0.30,
        "is_veo": False,
        "is_anime_clip": False,
        "has_gore": False,
        "topic_tags": ["rail", "stapp", "engineering"],
        "visual_tags": ["rail", "stapp", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ZenitsuLaunchRailProof", False),
        "avatar": None,
        "desaturate": False,
    },
    {
        "id": "s7_verdict",
        "phrases": [
            ("Which means every Sixfold mid-air bounce outputs six gigawatts of pulsed rocket thrust.", 1.16, "sub_drop", False),
            ("And remember—Zenitsu only pulls this off while literally asleep.", 1.04, "power_down", True),
            ("Imagine needing a quick nap just to become a human railgun...", 1.08, "ui_click", False),
            ("...inside a body denser than solid titanium.", 1.14, "ui_click", False),
        ],
        "pad": 0.30,
        "is_veo": False,
        "is_anime_clip": True,
        "max_motion_sec": 3.2,
        "has_gore": False,
        "topic_tags": ["sixfold", "verdict", "zenitsu"],
        "visual_tags": ["zenitsu", "sixfold", "lightning"],
        "viewport": REFS / "montage_sixfold_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "VerdictRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif",
        "desaturate": True,
    },
    {
        "id": "s8_bridge",
        "phrases": [
            ("Next up: what happens when someone doesn't move at Mach one...", 1.16, "ui_click", False),
            ("...but divides space infinitely?", 1.12, "ui_click", False),
            ("The Achilles paradox...", 1.12, "ui_click", False),
            ("...and the real calculus behind Gojo's Infinity.", 1.10, "sub_drop", False),
        ],
        "pad": 0.55,
        "is_veo": False,
        "is_anime_clip": True,
        "max_motion_sec": 3.0,
        "has_gore": False,
        "topic_tags": ["bridge", "zenitsu", "next"],
        "visual_tags": ["zenitsu", "closeup", "bridge"],
        "viewport": REFS / "clip5_full_1080p.mp4",
        "hud": ("manim_zenitsu_rail.py", "BridgeRailHUD", True),
        "avatar": AVATAR_DIR / "user_thinking.gif",
        "desaturate": True,
    },
]


def render_manim(script_name: str, scene_name: str, transparent: bool, media_dir: Path, timings_json: Path) -> Path:
    cmd = ["manim"]
    if transparent:
        cmd += ["-t", "--format", "mov"]
    if script_name == "manim_zenitsu_rail.py":
        cmd += ["--disable_caching"]
    cmd += ["-qh", "--fps", "24", "--media_dir", str(media_dir), str(ROOT / "workflows" / script_name), scene_name]
    env = os.environ.copy()
    env["EP01_TIMINGS_JSON"] = str(timings_json)
    subprocess.run(cmd, check=True, env=env)
    ext = "mov" if transparent else "mp4"
    stem = Path(script_name).stem
    return media_dir / "videos" / stem / "1080p24" / f"{scene_name}.{ext}"


def main() -> None:
    cache = EP_DIR / ".cache_ep01_v4"
    cache.mkdir(parents=True, exist_ok=True)
    final_mp4 = EP_DIR / "final" / "ep01_thunderclap_final.mp4"
    final_mp4.parent.mkdir(parents=True, exist_ok=True)

    vo_wav = cache / "ep01_vo.wav"
    bed_wav = cache / "ep01_bed.wav"
    durations, phrase_timings = build_audio_tracks(SHOTS_SPEC, vo_wav, bed_wav)

    timings_json = cache / "beat_timings.json"
    timings_json.write_text(json.dumps(phrase_timings, indent=2), encoding="utf-8")

    # Automated Hydrogen Pre-Flight QA Gate
    run_preflight(SHOTS_SPEC, durations, max_anime_cut_sec=3.5, max_anime_ratio=0.35)

    media_dir = cache / "manim"
    comp_clips = []
    for shot, dur in zip(SHOTS_SPEC, durations):
        script_name, scene_name, is_overlay = shot["hud"]
        manim_path = render_manim(script_name, scene_name, is_overlay, media_dir, timings_json)

        vp_media = shot["viewport"] if is_overlay else manim_path
        hud_mov = manim_path if is_overlay else None

        out_clip = cache / f"{shot['id']}_comp.mp4"
        composite_shot(
            viewport_media=vp_media,
            hud_alpha_mov=hud_mov,
            avatar_gif=shot["avatar"],
            out_mp4=out_clip,
            dur_sec=dur,
            desaturate_bg=shot["desaturate"],
            is_veo=shot["is_veo"],
        )
        comp_clips.append(out_clip)

    silent_mp4 = cache / "ep01_silent.mp4"
    concat_txt = cache / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in comp_clips) + "\n", encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)], check=True)

    ass_path = cache / "captions.ass"
    write_ass_captions(SHOTS_SPEC, phrase_timings, ass_path)
    master_video_audio(silent_mp4, vo_wav, bed_wav, final_mp4, ass_path=ass_path)

    # Verify Shot 1 (Veo Mach-1 L->R + pill), Shot 5 (Veo Crater), Shot 6 (Veo CNT Nanosuit)
    t_s1 = durations[0] - 0.8
    t_s4 = sum(durations[:5]) - 0.8
    t_s5 = sum(durations[:6]) - 0.8
    for idx, t in enumerate([t_s1, t_s4, t_s5], start=1):
        subprocess.run(["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(final_mp4), "-vframes", "1", str(cache / f"verify_{idx}.png")], check=True, capture_output=True)

    print(f"[DONE] Episode 01 Full-Bleed Cinema ({sum(durations):.2f}s) -> {final_mp4}")


if __name__ == "__main__":
    main()
