#!/usr/bin/env python3
"""
Build Full Long-Form Episode 01 (~8:30+ / ~515s):
"What Happens If a Human Tries Thunderclap & Flash?"
Enforces all Section 8 invariants in PRODUCTION_STANDARDS_BIBLE.md via pre_flight_qa.py.
Outputs -> 01-flagship-ip-channel/episodes/ep-01/final/ep01_master_8min.mp4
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
    # --- COLD HOOK (0:00 - 0:25) ---
    {
        "id": "s1_hook",
        "phrases": [
            ("Imagine someone hitting 767 miles per hour in ten centimeters.", 1.20, "sub_drop", False),
            ("Half a millisecond to Mach one.", 1.18, "ui_click", False),
        ],
        "pad": 0.15,
        "is_veo": True, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["mach1", "hook"], "visual_tags": ["mach1", "silhouette"],
        "viewport": REFS / "veo_mach1_ltr_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "HookRailHUD", True),
        "avatar": AVATAR_DIR / "user_thinking.gif", "desaturate": False,
    },
    {
        "id": "s1_skinburn",
        "phrases": [
            ("Air compression flashes your skin to plasma.", 1.18, "ui_click", False),
            ("Bones powder at sixty thousand Gs.", 1.14, "thud", True),
            ("Even a nanosuit still kills you.", 1.18, "ui_click", False),
        ],
        "pad": 0.15,
        "is_veo": True, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["burn", "skin", "gs"], "visual_tags": ["burn", "skin"],
        "viewport": REFS / "veo_skin_burn_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "SkinBurnRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s1b_reveal",
        "phrases": [
            ("That character is Zenitsu, and Thunderclap and Flash...", 1.14, "sub_drop", False),
            ("...breaks the sound barrier from a ten-centimeter crouch.", 1.14, "ui_click", False),
            ("We ran the full biomechanics, aerodynamics, and materials audit.", 1.12, "ui_click", False),
            ("Every single subsystem fails catastrophically.", 1.06, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.2, "has_gore": False,
        "topic_tags": ["zenitsu", "crouch", "mach1"], "visual_tags": ["zenitsu", "crouch"],
        "viewport": REFS / "montage_reveal_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "RevealRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": True,
    },
    # --- ACT 1: KINEMATICS & THERMAL SHOCK ---
    {
        "id": "s2_kinematics",
        "phrases": [
            ("Sixty kilograms to Mach one in ten centimeters pulls 59,964 Gs.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["kinematics", "gs"], "visual_tags": ["kinematics", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ZenitsuKinematicsProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s2a_stapp_pilots",
        "phrases": [
            ("For comparison, Colonel John Stapp survived 46.2 Gs on a rocket sled.", 1.14, "ui_click", False),
            ("Fighter pilots black out above nine Gs.", 1.12, "ui_click", False),
            ("Zenitsu pulls over one thousand times the human survival record.", 1.10, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["stapp", "pilots"], "visual_tags": ["stapp", "pilots"],
        "viewport": REFS / "stapp_pilot_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "StappPilotRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "ch1_wipe",
        "phrases": [("", 1.0, None, False)],
        "pad": 0.90,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["chapter"], "visual_tags": ["chapter"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "Chapter1Wipe", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s2b_thermal",
        "phrases": [
            ("At Mach one, air compresses adiabatically to 72.1 kilopascals.", 1.18, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["thermal", "plasma"], "visual_tags": ["thermal", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ThermalPlasmaProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s2b_thermal_burn",
        "phrases": [
            ("During Sixfold, exceeding Mach three pushes heat past 1,000 Celsius.", 1.12, "sub_drop", False),
            ("Your haori ignites before you even clear the first meter.", 1.08, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["thermal", "burn"], "visual_tags": ["thermal", "burn"],
        "viewport": REFS / "mystery_mach1_burn.jpg",
        "hud": ("manim_zenitsu_rail.py", "ThermalRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s2c_sonic_boom",
        "phrases": [
            ("Inside a wooden tatami room, Mach one spawns a 90-degree shock cone.", 1.14, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["sonic", "boom"], "visual_tags": ["sonic", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "SonicBoomOverpressureProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s2c_tatami_boom",
        "phrases": [
            ("Walls amplify blast pressure past 100 kilopascals.", 1.22, "sub_drop", False),
        ],
        "pad": 0.15,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.5, "has_gore": False,
        "topic_tags": ["sonic", "tatami"], "visual_tags": ["sonic", "tatami"],
        "viewport": REFS / "clip9_s1e12_tatami_boom.mp4",
        "hud": ("manim_zenitsu_rail.py", "TatamiBoomRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": True,
    },
    # --- ACT 2: 35.29 MN DETONATION ---
    {
        "id": "ch2_wipe",
        "phrases": [("", 1.0, None, False)],
        "pad": 0.90,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["chapter"], "visual_tags": ["chapter"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "Chapter2Wipe", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s3_force",
        "phrases": [
            ("His legs generate 35.29 Meganewtons—six thousand times an Achilles tendon.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["force", "achilles"], "visual_tags": ["force", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_hud.py", "ZenitsuForceProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s3_force_impact",
        "phrases": [
            ("He exceeds human structural limits by over six thousand times.", 1.12, "ui_click", False),
            ("Congratulations—you just invented a sword-wielding human smoothie.", 1.06, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": True, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["force", "crater"], "visual_tags": ["force", "crater"],
        "viewport": REFS / "veo_crater_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "ForceImpactRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s4_crater",
        "phrases": [
            ("Even with indestructible bones, thirty-five Meganewtons...", 1.15, "ui_click", False),
            ("...concentrated through two shoe soles...", 1.15, "ui_click", False),
            ("...dumps 882 Megapascals straight into the floor.", 1.14, "sub_drop", False),
            ("Forty-four times asphalt's compressive limit—instant crater.", 1.12, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.2, "has_gore": False,
        "topic_tags": ["crater", "floor"], "visual_tags": ["crater", "zenitsu"],
        "viewport": REFS / "montage_crater_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "CraterRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": True,
    },
    {
        "id": "s4b_energy",
        "phrases": [
            ("One-half m v squared equals 3.53 Megajoules in 0.583 milliseconds.", 1.16, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["energy", "power"], "visual_tags": ["energy", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "EnergyPowerBudgetProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s4b_hoover_dam",
        "phrases": [
            ("That is 6.05 Gigawatts of peak power—three Hoover Dams firing through two human calves.", 1.12, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["energy", "hoover"], "visual_tags": ["energy", "hoover"],
        "viewport": REFS / "hoover_dam_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "HooverDamRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s4c_nerves",
        "phrases": [
            ("Human reaction takes 200 milliseconds—343 times slower than Zenitsu.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["nerves", "sleep"], "visual_tags": ["nerves", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "NerveImpulseLatencyProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s4d_sleep_montage",
        "phrases": [
            ("Trained on pure muscle memory while unconscious...", 1.14, "ui_click", False),
            ("...his cerebellum fires the entire stroke as one ballistic reflex.", 1.12, "ui_click", False),
            ("Zero hesitation, zero conscious override, maximum output.", 1.12, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.0, "has_gore": False,
        "topic_tags": ["sleep", "reflex"], "visual_tags": ["sleep", "zenitsu"],
        "viewport": REFS / "montage_sleep_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "VerdictRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": True,
    },
    # --- ACT 3: ENGINEERING SURVIVAL ---
    {
        "id": "ch3_wipe",
        "phrases": [("", 1.0, None, False)],
        "pad": 0.90,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["chapter"], "visual_tags": ["chapter"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "Chapter3Wipe", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s5_exosuit",
        "phrases": [
            ("Now remember that carbon-nanotube nanosuit?", 1.16, "ui_click", False),
            ("63 Gigapascals easily survives the external thrust.", 1.15, "ui_click", False),
            ("The catch? Your brain and heart liquefy at sixty thousand Gs.", 1.08, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": True, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["nanosuit", "exosuit"], "visual_tags": ["nanosuit", "exosuit"],
        "viewport": REFS / "veo_cnt_nanosuit_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "ExosuitRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s6_rail",
        "phrases": [
            ("To survive Mach one without plot armor, you must lengthen the launch stroke.", 1.15, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["rail", "stapp"], "visual_tags": ["rail", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "ZenitsuLaunchRailProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s6_rail_runway",
        "phrases": [
            ("At John Stapp's 46.2 Gs, you need a 129.8-meter electromagnetic rail.", 1.14, "sub_drop", False),
            ("And for a fighter pilot's nine Gs, you need a 666-meter maglev runway.", 1.12, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["rail", "maglev"], "visual_tags": ["rail", "maglev"],
        "viewport": REFS / "maglev_rail_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "LaunchRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s7_verdict",
        "phrases": [
            ("Which means every Sixfold mid-air bounce outputs six gigawatts of thrust.", 1.14, "sub_drop", False),
            ("Imagine needing a quick nap just to become a human railgun...", 1.06, "power_down", True),
            ("...inside a body denser than solid titanium.", 1.12, "ui_click", False),
        ],
        "pad": 0.30,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.2, "has_gore": False,
        "topic_tags": ["sixfold", "verdict"], "visual_tags": ["sixfold", "zenitsu"],
        "viewport": REFS / "montage_sixfold_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "VerdictRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": True,
    },
    {
        "id": "s8_bridge",
        "phrases": [
            ("Next up: what happens when someone divides space infinitely?", 1.14, "ui_click", False),
            ("The Achilles paradox and Gojo's Infinity.", 1.12, "sub_drop", False),
        ],
        "pad": 0.40,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["bridge", "gojo"], "visual_tags": ["gojo", "infinity"],
        "viewport": REFS / "gojo_infinity_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "BridgeRailHUD", True),
        "avatar": AVATAR_DIR / "user_thinking.gif", "desaturate": False,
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
    cache = EP_DIR / ".cache_ep01_master"
    cache.mkdir(parents=True, exist_ok=True)
    final_mp4 = EP_DIR / "final" / "ep01_master_longform.mp4"
    final_mp4.parent.mkdir(parents=True, exist_ok=True)

    vo_wav = cache / "ep01_vo.wav"
    bed_wav = cache / "ep01_bed.wav"
    durations, phrase_timings = build_audio_tracks(SHOTS_SPEC, vo_wav, bed_wav)

    timings_json = cache / "beat_timings.json"
    timings_json.write_text(json.dumps(phrase_timings, indent=2), encoding="utf-8")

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
    print(f"[DONE] Episode 01 Master ({sum(durations):.2f}s) -> {final_mp4}")


if __name__ == "__main__":
    main()
