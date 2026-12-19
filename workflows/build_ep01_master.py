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
    # --- COLD HOOK (0:00 - 0:26) ---
    {
        "id": "s1_hook",
        "phrases": [
            ("Imagine someone hitting 767 miles per hour in ten centimeters.", 1.20, "sub_drop", False),
            ("Anime fact check: could you survive it?", 1.18, "ui_click", False),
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
            ("In anime, it looks effortless—in physics, air flashes skin to plasma.", 1.18, "ui_click", False),
            ("Bones powder at sixty thousand Gs, even inside a nanosuit.", 1.16, "thud", True),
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
            ("That character is Zenitsu—and Thunderclap and Flash actually gets one thing right.", 1.16, "sub_drop", False),
            ("He must be asleep because conscious reaction is 343 times too slow.", 1.16, "ui_click", False),
            ("Everything else? We fact-checked six engineering subsystems—and five fail fatally.", 1.12, "thud", True),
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
        "pad": 0.05,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["force", "achilles"], "visual_tags": ["force", "manim"],
        "viewport": None,
        "hud": ("manim_zenitsu_hud.py", "ZenitsuForceProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s3_force_impact",
        "phrases": [
            ("He exceeds human structural limits by over six thousand times—every bone and tendon liquefies instantly.", 1.12, "ui_click", False),
            ("In half a millisecond, solid bone turns into high-pressure paste.", 1.25, "sub_drop", False),
        ],
        "pad": 0.05,
        "is_veo": True, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["force", "crater"], "visual_tags": ["force", "crater"],
        "viewport": REFS / "veo_crater_clean.mp4",
        "hud": ("manim_zenitsu_rail.py", "ForceImpactRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s3b_human_smoothie",
        "phrases": [
            ("Congratulations—you just invented a sword-wielding human smoothie.", 1.12, "thud", True),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["smoothie", "comedy"], "visual_tags": ["smoothie", "comedy"],
        "viewport": REFS / "smoothie_blender.mp4",
        "hud": ("manim_zenitsu_rail.py", "SmoothieRailHUD", True),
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
    # --- ACT 4: NICHIRIN BLADE AERODYNAMICS & METALLURGY ---
    {
        "id": "ch4_wipe",
        "phrases": [("", 1.0, None, False)],
        "pad": 0.90,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["chapter"], "visual_tags": ["chapter"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "Chapter4Wipe", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s9_drag_math",
        "phrases": [
            ("A half-degree tilt at Mach three creates 10.8 kilonewtons of shear.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["nichirin", "drag"], "visual_tags": ["nichirin", "drag"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "NichirinDragProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s9_katana_tameshigiri",
        "phrases": [
            ("Traditional Japanese katanas use folded Tamahagane steel to slice bamboo at thirty meters per second—not survive Mach three.", 1.16, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["katana", "bamboo"], "visual_tags": ["katana", "bamboo"],
        "viewport": REFS / "samurai_tameshigiri_cut.mp4",
        "hud": ("manim_zenitsu_rail.py", "TameshigiriRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s9_katana_shear",
        "phrases": [
            ("If the edge stays aligned within zero point one degrees, drag is just four hundred newtons.", 1.14, "ui_click", False),
            ("But during a blindfolded draw, a half-degree tilt turns the flat into a supersonic air brake—snapping the tang in 1.2 milliseconds.", 1.14, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["katana", "shear"], "visual_tags": ["katana", "shear"],
        "viewport": REFS / "katana_shear_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "KatanaShearHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s9_temper_math",
        "phrases": [
            ("Mach three heat hits 1,040 Celsius—past steel's 727-degree limit.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["temper", "steel"], "visual_tags": ["temper", "steel"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "BladeTemperingProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s9_nichirin_heat",
        "phrases": [
            ("A razor katana relies on a hard martensite lattice rated at sixty-two Rockwell C.", 1.14, "ui_click", False),
            ("Heat carbon steel past 727 Celsius, and Mach three friction anneals that edge into soft putty.", 1.14, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["nichirin", "heat"], "visual_tags": ["nichirin", "heat"],
        "viewport": REFS / "nichirin_blade_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "NichirinBladeHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s9_nichirin_sparks",
        "phrases": [
            ("Those golden sparks are superheated iron oxidizing past 1,300 Celsius.", 1.18, "thud", True),
            ("Only single-crystal nickel superalloys survive that shock.", 1.18, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.2, "has_gore": False,
        "topic_tags": ["sparks", "thermal"], "visual_tags": ["sparks", "thermal"],
        "viewport": REFS / "montage_sparks_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "ThermalRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": True,
    },
    # --- ACT 5: SUPERSONIC RESPIRATION CRISIS ---
    {
        "id": "ch5_wipe",
        "phrases": [("", 1.0, None, False)],
        "pad": 0.90,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["chapter"], "visual_tags": ["chapter"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "Chapter5Wipe", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s10_barotrauma_math",
        "phrases": [
            ("Mach one ram-air hits 72.1 kilopascals—five times lung rupture pressure.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["lungs", "barotrauma"], "visual_tags": ["lungs", "barotrauma"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "AlveoliBarotraumaProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s10_city_shockwave",
        "phrases": [
            ("Even outside a wooden room, a Mach one pressure wall sweeping down a city street shatters every window in its path.", 1.12, "sub_drop", False),
            ("At six hundred kilopascals during Mach three Sixfold, the shock front packs more force than a commercial demolition blast.", 1.12, "ui_click", False),
            ("Cars, streetlamps, and storefronts experience an instantaneous lateral hammer blow before any sound even arrives.", 1.12, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["city", "shockwave"], "visual_tags": ["city", "shockwave"],
        "viewport": REFS / "hf_city_shockwave.mp4",
        "hud": ("manim_zenitsu_rail.py", "CityShockwaveRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s10_breath_closeup",
        "phrases": [
            ("Demon Slayer's entire power system runs on Total Concentration Breathing.", 1.18, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.2, "has_gore": False,
        "topic_tags": ["lungs", "breath"], "visual_tags": ["lungs", "breath"],
        "viewport": REFS / "clip5_s1e17_breath_closeup.mp4",
        "hud": ("manim_zenitsu_rail.py", "RamAirLungsHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": True,
    },
    {
        "id": "s10_ram_air_lungs",
        "phrases": [
            ("Human alveoli rupture at just fifteen kilopascals—yet Mach one ram-air hits 72.1 kilopascals.", 1.15, "sub_drop", False),
            ("Open your mouth while dashing, and a shockwave pops your lungs from the inside.", 1.14, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["lungs", "airway"], "visual_tags": ["lungs", "airway"],
        "viewport": REFS / "ram_air_lungs_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "RamAirLungsHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s10_pilot_mask",
        "phrases": [
            ("Even holding your breath violently compresses trapped air inside your sinuses and eardrums.", 1.15, "ui_click", False),
            ("Real fighter pilots wear pressurized oxygen masks just to survive nine Gs, let alone sixty thousand.", 1.14, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["lungs", "pilot"], "visual_tags": ["lungs", "pilot"],
        "viewport": EP_DIR / "stills" / "shot_011.png",
        "hud": ("manim_zenitsu_rail.py", "StappPilotRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s10_vo2_math",
        "phrases": [
            ("Six gigawatts aerobically demands 289,000 liters of air per second.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["vo2", "oxygen"], "visual_tags": ["vo2", "oxygen"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "VO2PowerDeficitProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s10_olympic_pool",
        "phrases": [
            ("Sustaining 6.05 gigawatts aerobically requires 289,000 liters of air every second.", 1.15, "sub_drop", False),
            ("That is an entire Olympic swimming pool sucked through two nostrils every 8.6 seconds.", 1.14, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["pool", "oxygen"], "visual_tags": ["pool", "oxygen"],
        "viewport": REFS / "olympic_pool_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "OlympicPoolHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s10_olympic_pool_detail",
        "phrases": [
            ("To put 289,000 liters per second into human perspective, a world-class marathoner moves just three liters per second.", 1.14, "ui_click", False),
            ("Zenitsu would have to inhale ninety-six thousand times faster than an Olympic athlete just to feed his calves aerobically.", 1.14, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["pool", "atp"], "visual_tags": ["pool", "atp"],
        "viewport": EP_DIR / "stills" / "shot_029.png",
        "hud": ("manim_zenitsu_rail.py", "OlympicPoolHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s10_atp_burn",
        "phrases": [
            ("Your muscle cells would need to burn through every stored molecule of ATP and phosphocreatine inside half a millisecond.", 1.14, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["atp", "maglev"], "visual_tags": ["atp", "maglev"],
        "viewport": EP_DIR / "stills" / "shot_027.png",
        "hud": ("manim_zenitsu_rail.py", "OlympicPoolHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s10_anaerobic_sprint",
        "phrases": [
            ("That proves Thunderclap and Flash must be 100 percent anaerobic detonation—not oxygen.", 1.15, "thud", True),
            ("It is why real human sprinters peak near twenty-seven miles per hour, not 767.", 1.14, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["sprint", "mach1"], "visual_tags": ["sprint", "mach1"],
        "viewport": EP_DIR / "stills" / "shot_007.png",
        "hud": ("manim_zenitsu_rail.py", "HookRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    # --- ACT 6: REAL-WORLD MACH 1 LAUNCHERS ---
    {
        "id": "ch6_wipe",
        "phrases": [("", 1.0, None, False)],
        "pad": 0.90,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["chapter"], "visual_tags": ["chapter"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "Chapter6Wipe", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s11_launcher_math",
        "phrases": [
            ("Even military electromagnetic launchers need dozens of meters—not ten centimeters.", 1.16, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["launcher", "comparison"], "visual_tags": ["launcher", "comparison"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "LauncherComparisonProof", False),
        "avatar": None, "desaturate": False,
    },
    {
        "id": "s11_emals_carrier",
        "phrases": [
            ("Compare that to the US Navy's nuclear-powered EMALS electromagnetic carrier catapult.", 1.15, "ui_click", False),
            ("Even on a one-hundred-meter track, EMALS caps at seventy meters per second and six Gs so the pilot stays conscious.", 1.15, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["emals", "carrier"], "visual_tags": ["emals", "carrier"],
        "viewport": REFS / "emals_carrier_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "EmalsCarrierHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s11_emals_vs_maglev",
        "phrases": [
            ("Zenitsu beats a nuclear carrier catapult by five hundred percent in velocity using one thousandth the runway.", 1.14, "thud", True),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["rail", "maglev"], "visual_tags": ["rail", "maglev"],
        "viewport": REFS / "hf_maglev_3d.mp4",
        "hud": ("manim_zenitsu_rail.py", "LaunchRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s11_naval_railgun",
        "phrases": [
            ("The only machine in Zenitsu's power class is a thirty-two megajoule naval railgun firing a tungsten slug at Mach seven.", 1.15, "sub_drop", False),
            ("Even solid copper-tungsten railgun barrels gouge and melt after roughly ten shots.", 1.15, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["railgun", "naval"], "visual_tags": ["railgun", "naval"],
        "viewport": REFS / "naval_railgun_ref.jpg",
        "hud": ("manim_zenitsu_rail.py", "NavalRailgunHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s11_naval_ship_3d",
        "phrases": [
            ("Unlike a battleship railgun, Zenitsu has zero external power plant, zero liquid cooling, and zero replaceable copper rails.", 1.12, "ui_click", False),
            ("He compresses one tenth of a battleship railgun's muzzle energy into two human calf muscles inside half a millisecond.", 1.12, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["ship", "railgun"], "visual_tags": ["ship", "railgun"],
        "viewport": REFS / "hf_naval_ship.mp4",
        "hud": ("manim_zenitsu_rail.py", "NavalRailgunHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s11_railgun_heat",
        "phrases": [
            ("Yet in the Natagumo forest, Zenitsu fires six launches in mid-air with zero cooling.", 1.15, "thud", True),
            ("Every bound generates enough waste heat to boil liters of water inside his calves.", 1.14, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["heat", "detonation"], "visual_tags": ["heat", "detonation"],
        "viewport": EP_DIR / "stills" / "shot_036.png",
        "hud": ("manim_zenitsu_rail.py", "NavalRailgunHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s11_forest_blitz",
        "phrases": [
            ("Mid-air direction changes require pushing against thin air with zero ground traction.", 1.12, "ui_click", False),
            ("Each bounce demands even higher thrust to cancel his prior momentum before accelerating again.", 1.12, "sub_drop", False),
            ("Physically, he is operating like a self-reloading supersonic plasma cannon.", 1.10, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": True, "max_motion_sec": 3.2, "has_gore": False,
        "topic_tags": ["sixfold", "forest"], "visual_tags": ["sixfold", "forest"],
        "viewport": REFS / "montage_forest_ltr.mp4",
        "hud": ("manim_zenitsu_rail.py", "VerdictRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": True,
    },
    # --- ACT 7: HOW REAL ENGINEERING SURVIVES MACH 1+ ---
    {
        "id": "s12_heatshield_city",
        "phrases": [
            ("So how do real aerospace engineers survive Mach one to Mach three without vaporizing?", 1.12, "ui_click", False),
            ("They never expose bare skin or unshielded steel to an eighty-six-degree stagnation shockwave.", 1.12, "sub_drop", False),
            ("Supersonic aircraft use titanium leading edges and active boundary-layer cooling to shed heat.", 1.12, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["aerospace", "city"], "visual_tags": ["aerospace", "city"],
        "viewport": EP_DIR / "stills" / "shot_024.png",
        "hud": ("manim_zenitsu_rail.py", "ThermalRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s12_gsuit_pilots",
        "phrases": [
            ("Even with a titanium shell, human organs still need pressurized G-suits and reclined seats.", 1.15, "ui_click", False),
            ("At sixty thousand Gs, no harness stops your brain from slamming against your skull.", 1.15, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["stapp", "gsuit"], "visual_tags": ["stapp", "gsuit"],
        "viewport": EP_DIR / "stills" / "shot_015.png",
        "hud": ("manim_zenitsu_rail.py", "StappPilotRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s12_nanosuit_recheck",
        "phrases": [
            ("That is the hard limit even a carbon-nanotube exoskeleton cannot cheat—external armor never absorbs internal inertia.", 1.12, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["nanosuit", "inertia"], "visual_tags": ["nanosuit", "inertia"],
        "viewport": REFS / "cnt_nanosuit.jpg",
        "hud": ("manim_zenitsu_rail.py", "ExosuitRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s12_vacuum_maglev",
        "phrases": [
            ("To make Zenitsu's dash survivable, you stretch ten centimeters into a 666-meter evacuated maglev tube.", 1.16, "ui_click", False),
            ("Inside a vacuum rail, aerodynamic drag drops to zero and internal G-load falls to a safe nine Gs.", 1.16, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["maglev", "vacuum"], "visual_tags": ["maglev", "vacuum"],
        "viewport": EP_DIR / "stills" / "shot_049.png",
        "hud": ("manim_zenitsu_rail.py", "LaunchRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s12_power_grid",
        "phrases": [
            ("Instead of burning two calves at six gigawatts, you pull pulsed power from three Hoover Dams.", 1.15, "sub_drop", False),
            ("Zero shattered tendons, zero cratered floors, and zero human smoothies.", 1.14, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["power", "hoover"], "visual_tags": ["power", "hoover"],
        "viewport": EP_DIR / "stills" / "shot_031.png",
        "hud": ("manim_zenitsu_rail.py", "HooverDamRailHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s12_capacitor_bank",
        "phrases": [
            ("Capacitor banks discharge 3.53 megajoules cleanly into superconducting coils along the track, turning lethal anime speed into clean physics.", 1.12, "ui_click", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["capacitor", "crater"], "visual_tags": ["capacitor", "crater"],
        "viewport": EP_DIR / "stills" / "shot_038.png",
        "hud": ("manim_zenitsu_rail.py", "LaunchRailHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s12_naval_armor",
        "phrases": [
            ("Replace his Tamahagane katana with a single-crystal nickel superalloy spine, and the blade finally holds.", 1.12, "ui_click", False),
            ("Only then does Thunderclap and Flash cross from pure anime magic into real-world hypervelocity engineering.", 1.12, "sub_drop", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["superalloy", "ship"], "visual_tags": ["superalloy", "ship"],
        "viewport": EP_DIR / "stills" / "shot_043.png",
        "hud": ("manim_zenitsu_rail.py", "NavalRailgunHUD", True),
        "avatar": AVATAR_DIR / "user_explaining.gif", "desaturate": False,
    },
    {
        "id": "s12_sixfold_thermal",
        "phrases": [
            ("And remember Sixfold—six consecutive Mach-three dashes in under a second multiplies total waste heat six times.", 1.12, "sub_drop", False),
            ("Without liquid nitrogen cooling, even a titanium frame reaches red-hot structural fatigue before the final strike.", 1.12, "ui_click", False),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["sixfold", "thermal"], "visual_tags": ["sixfold", "thermal"],
        "viewport": EP_DIR / "stills" / "shot_045.png",
        "hud": ("manim_zenitsu_rail.py", "ThermalRailHUD", True),
        "avatar": AVATAR_DIR / "user_shocked.gif", "desaturate": False,
    },
    {
        "id": "s12_sixfold_power",
        "phrases": [
            ("Factoring aerodynamic drag losses, six consecutive launches demand over twenty-five megajoules of stored electrical energy.", 1.12, "ui_click", False),
            ("That puts one sleeping swordsman on par with a full warship's pulsed-power capacitor magazine.", 1.12, "thud", True),
        ],
        "pad": 0.25,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["sixfold", "railgun"], "visual_tags": ["sixfold", "railgun"],
        "viewport": EP_DIR / "stills" / "shot_047.png",
        "hud": ("manim_zenitsu_rail.py", "NavalRailgunHUD", True),
        "avatar": AVATAR_DIR / "user_deadpan.gif", "desaturate": False,
    },
    {
        "id": "s12_scorecard",
        "phrases": [
            ("Five of six subsystems fail—unless you build a 666-meter maglev rail.", 1.18, "sub_drop", False),
        ],
        "pad": 0.20,
        "is_veo": False, "is_anime_clip": False, "has_gore": False,
        "topic_tags": ["scorecard", "verdict"], "visual_tags": ["scorecard", "verdict"],
        "viewport": None,
        "hud": ("manim_zenitsu_full.py", "SubsystemScorecardProof", False),
        "avatar": None, "desaturate": False,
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
    final_mp4 = EP_DIR / "final" / "ep01_master_v5_monetized.mp4"
    final_mp4.parent.mkdir(parents=True, exist_ok=True)

    vo_wav = cache / "ep01_vo.wav"
    bed_wav = cache / "ep01_bed.wav"
    durations, phrase_timings = build_audio_tracks(SHOTS_SPEC, vo_wav, bed_wav)

    timings_json = cache / "beat_timings.json"
    timings_json.write_text(json.dumps(phrase_timings, indent=2), encoding="utf-8")

    run_preflight(SHOTS_SPEC, durations, max_anime_cut_sec=3.5, max_anime_ratio=0.35)

    # Emit exact YouTube chapters.txt & description.txt from measured shot durations
    chapter_labels = {
        "s1_hook": "Anime Fact Check: 767 MPH in 10 cm",
        "s2_kinematics": "Kinematics: 59,964 Gs vs Colonel John Stapp",
        "ch1_wipe": "Thermal Shock & Sonic Boom Overpressure",
        "ch2_wipe": "35.29 MN Detonation, Energy & Nerve Latency",
        "ch3_wipe": "Nanosuit Failure & 666m Maglev Runway",
        "ch4_wipe": "Nichirin Blade Shear & 1,040 C Metallurgy",
        "ch5_wipe": "Total Concentration Breathing vs Barotrauma",
        "ch6_wipe": "Navy EMALS & 32 MJ Railgun Comparison",
        "s12_scorecard": "Final 6-Subsystem Scorecard & Gojo's Infinity",
    }
    ch_lines = []
    t_acc = 0.0
    for shot, dur in zip(SHOTS_SPEC, durations):
        sid = shot["id"]
        if sid in chapter_labels:
            mm, ss = divmod(int(round(t_acc)), 60)
            ch_lines.append(f"{mm:02d}:{ss:02d} {chapter_labels[sid]}")
        t_acc += dur
    (EP_DIR / "chapters.txt").write_text("\n".join(ch_lines) + "\n", encoding="utf-8")
    (EP_DIR / "description.txt").write_text(
        "Anime Fact Check: What actually happens if a real human tries Zenitsu's Thunderclap & Flash (Demon Slayer) at Mach 1 (767 mph) from a 10 cm crouch?\n\n"
        "We audited all 6 engineering subsystems—kinematics, aerodynamic heating, indoor sonic boom overpressure, bone/tendon shear, Nichirin steel metallurgy, and supersonic respiration—and found the one real physics rule the anime actually gets right.\n\n"
        "Chapters:\n" + "\n".join(ch_lines) + "\n\n"
        "#AnimeScience #DemonSlayer #Zenitsu #Physics #Engineering\n",
        encoding="utf-8",
    )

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
