#!/usr/bin/env python3
"""
Generate Episode 01 full narration (audio/vo_master.wav) locally on RTX 4050
using Kokoro-82M (Apache 2.0, zero mic recording required) or Chatterbox-Turbo
(when a 12s voice sample is provided), with sentence-level varied pauses and
0.9s [CHAPTER] hinges for YouTube mid-roll ad compatibility.
"""

import json
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro import KPipeline

EP_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "episodes" / "ep-01"
AUDIO_DIR = EP_DIR / "audio"

# Each beat: (shot_id, type, text, pause_after_sec, visual_mode, title, sfx)
BEATS = [
    # --- COLD HOOK (0:00 - 0:30) ---
    ("shot_001", "still", "Real ODM gear blacks you out in zero point two seconds.", 0.30, "THUMBNAIL ECHO", "0.2s BLACKOUT", "sub_drop"),
    ("shot_002", "hero_video", "In the anime, scouts whip around stone spires at ninety-nine miles per hour.", 0.30, "LTX HERO I2V", "44.4 m/s (99 MPH)", "whoosh"),
    ("shot_003", "zero_render", "Two hip winches, compressed gas canisters, and steel cables supposedly bend your flight path.", 0.30, "BLUEPRINT HUD", "HIP WINCH + GAS", "ui_tick"),
    ("shot_004", "still", "But here's the catch: pull that tight of a turn, and you black out instantly.", 0.35, "0:15 RE-HOOK", "G-LOC WARNING: 40.2 G", "warning"),
    ("shot_005", "vector_meme", "Newton's first law wins.", 0.30, "VECTOR MEME", "NEWTON'S 1ST LAW", "bonk"),
    ("shot_006", "zero_render", "We ran the numbers on launch tension, forty-G turns, hip torque, and cryo gas, and every single subsystem fails.", 0.60, "4-SUBSYSTEM GRID", "01-04 ALL FAIL", "shutter"),

    # --- ACT 1: THE LAUNCH & REACTION-TIME TRAP (0:30 - 2:30) ---
    ("shot_007", "still", "Let's start with the baseline numbers from a real peer-reviewed physics study.", 0.35, "RESEARCH ANCHOR", "UNIV. OF LEICESTER (2021)", "ui_tick"),
    ("shot_008", "zero_render", "Physicists at the University of Leicester tracked an ODM maneuver covering fourteen meters in just two seconds.", 0.35, "TELEMETRY GRAPH", "14m IN 2.0s", "ui_tick"),
    ("shot_009", "hero_video", "That puts peak velocity at forty-four point four meters per second, or roughly one hundred miles per hour.", 0.40, "VELOCITY VECTOR", "44.4 m/s = 160 km/h", "whoosh"),
    ("shot_010", "zero_render", "Linear acceleration to reach that speed hits seventy point four meters per second squared, or seven point two Gs.", 0.45, "ACCELERATION HUD", "7.18 Gs LINEAR", "ui_tick"),
    ("shot_011", "still", "For context, a Space Shuttle launch peaks at three Gs, and civilians start greying out at four to five Gs.", 0.45, "COMPARISON CARD", "SHUTTLE 3G vs ODM 7.2G", "sub_drop"),
    ("shot_012", "zero_render", "Even on a straight-line launch, your optic nerve is already fighting to stay awake.", 0.50, "OPTIC NERVE HUD", "GREY-OUT THRESHOLD", "warning"),
    ("shot_013", "still", "And nobody in the show flies in a straight line. They whip around towers and reverse mid-air.", 0.35, "OPEN LOOP 1", "TIGHT CORNERING", "whoosh"),
    ("shot_014", "zero_render", "Which triggers a hidden G-force so absurd that even fighter pilots in pressurized G-suits cannot survive it.", 0.55, "G-SUIT LIMIT", "PILOT LIMIT: 9 Gs", "sub_drop"),
    ("shot_015", "still", "Before you even swing, two steel hooks must fire, pierce stone, and lock under massive tension.", 0.35, "ANCHOR IMPACT", "STEEL HOOK LOCK", "snap"),
    ("shot_016", "zero_render", "For an eighty-five-kilogram pilot stopping or redirecting at speed, impact forces spike to one hundred nineteen thousand Newtons.", 0.45, "FORCE TELEMETRY", "119,000 NEWTONS", "warning"),
    ("shot_017", "still", "A human femur snaps at four thousand Newtons. That is nearly thirty times the breaking point of bone.", 0.55, "BONE FRACTURE", "30x FEMUR LIMIT", "sub_drop"),
    ("shot_018", "zero_render", "Worse, the required obstacle-avoidance reaction time is thirteen point nine milliseconds, while human eyes take two hundred milliseconds.", 0.40, "NEURAL LATENCY", "13.9ms vs 200ms", "ui_tick"),
    ("shot_019", "vector_meme", "Your brain finishes processing the wall after you become part of it.", 0.25, "VECTOR MEME", "PING: 200ms", "bonk"),
    ("shot_020", "chapter", "Chapter one: the forty-G turn.", 0.90, "CHAPTER 1 WIPE", "CHAPTER 1: THE 40-G TURN", "shutter"),

    # --- ACT 2: CENTRIPETAL G-LOC & HIP-ANCHOR TORQUE (2:30 - 5:45) ---
    ("shot_021", "zero_render", "Remember that turning number we teased? Let's run the formula for centripetal acceleration: V squared divided by R.", 0.40, "FORMULA HUD", "a_c = v^2 / r", "ui_tick"),
    ("shot_022", "still", "Take forty-four point four meters per second on a tight five-meter swing radius around a bell tower.", 0.35, "BELL TOWER ARC", "r = 5.0 METERS", "whoosh"),
    ("shot_023", "zero_render", "Square it, divide by five, divide by nine point eight one, and the readout is forty point two Gs.", 0.65, "CRITICAL READOUT", "40.2 Gs PEAK", "sub_drop"),
    ("shot_024", "still", "Not seven. Forty.", 0.60, "SCALE SHOCK", "40.2 Gs", "warning"),
    ("shot_025", "hero_video", "In nineteen fifty-four, Air Force physician Colonel John Stapp rode a rocket sled to six hundred thirty-two miles per hour.", 0.40, "ROCKET SLED", "COL. JOHN STAPP (1954)", "whoosh"),
    ("shot_026", "zero_render", "He stopped in one point four seconds, peaking at forty-six point two Gs, and survived.", 0.40, "STAPP TELEMETRY", "46.2 Gs SURVIVED", "ui_tick"),
    ("shot_027", "still", "He also cracked his ribs, broke both wrists, and ruptured the blood vessels in his eyes.", 0.50, "INJURY LOG", "HORIZONTAL SLED", "warning"),
    ("shot_028", "zero_render", "And Stapp had two massive advantages: a rigid steel sled, and horizontal front-to-back G-load.", 0.35, "AXIS COMPARISON", "HORIZONTAL vs VERTICAL", "ui_tick"),
    ("shot_029", "still", "In ODM gear, a vertical swing pulls blood straight toward your boots.", 0.40, "BLOOD DRAIN HUD", "VERTICAL G-DRAIN", "warning"),
    ("shot_030", "zero_render", "At forty Gs, your blood effectively weighs forty times normal. Your heart cannot pump against that column.", 0.45, "PERFUSION DROP", "40x BLOOD WEIGHT", "sub_drop"),
    ("shot_031", "still", "Within zero point two seconds, oxygen pressure craters, vision tunnels to black, and you are unconscious at ninety-nine miles per hour.", 0.60, "G-LOC CONFIRMED", "0.2s BLACKOUT", "sub_drop"),
    ("shot_032", "zero_render", "And even if you stayed awake, look at where the cables attach: not the chest, not the shoulders, the hips.", 0.45, "OPEN LOOP 2", "HIP ANCHOR FLAW", "ui_tick"),
    ("shot_033", "still", "Pulling anywhere away from your center of mass creates rotational torque.", 0.35, "TORQUE VECTOR", "CENTER OF MASS OFFSET", "whoosh"),
    ("shot_034", "zero_render", "When hip winches yank forward while your torso has inertia, your lumbar spine turns into a trebuchet hinge.", 0.50, "SPINE HINGE HUD", "LUMBAR TORQUE", "snap"),
    ("shot_035", "chapter", "Chapter two: cryogenic propulsion.", 0.90, "CHAPTER 2 WIPE", "CHAPTER 2: CRYO PROPULSION", "shutter"),

    # --- ACT 3: GAS THERMODYNAMICS & ENERGY BUDGET (5:45 - 8:30) ---
    ("shot_036", "still", "ODM gear runs on fictional iceburst gas stored in two small hip canisters.", 0.35, "GAS CANISTER", "300-BAR NITROGEN TEST", "ui_tick"),
    ("shot_037", "zero_render", "Swap that for real three-hundred-bar compressed nitrogen, and those tanks hold enough energy for two weak hops.", 0.45, "ENERGY BUDGET", "2 WEAK HOPS MAX", "warning"),
    ("shot_038", "still", "To match anime thrust, tank pressures would turn your hip canisters into fragmentation grenades.", 0.45, "PRESSURE LIMIT", "OVERPRESSURE RISK", "sub_drop"),
    ("shot_039", "zero_render", "Even worse is thermodynamics. Under the Joule-Thomson effect, rapidly expanding gas plummets in temperature.", 0.40, "THERMO HUD", "JOULE-THOMSON EFFECT", "ui_tick"),
    ("shot_040", "vector_meme", "Pulling the gas trigger flash-freezes your valves and coats your thighs in dry ice.", 0.35, "VECTOR MEME", "-78 C LEG FREEZE", "bonk"),
    ("shot_041", "zero_render", "So our forensic autopsy gives four straight failures: thirteen-millisecond nerves, forty-G turns, lumbar torque, and cryogenic freeze.", 0.55, "AUTOPSY SUMMARY", "4/4 SUBSYSTEMS FAIL", "sub_drop"),
    ("shot_042", "chapter", "Chapter three: the survival loophole.", 0.90, "CHAPTER 3 WIPE", "CHAPTER 3: SURVIVAL LOOPHOLE", "shutter"),

    # --- ACT 4: THE ENGINEERING FIX & NEXT-VIDEO BRIDGE (8:30 - 10:00) ---
    ("shot_043", "still", "So could an engineer actually build a survivable version of ODM gear? Yes, with three redesigns.", 0.40, "REDESIGN START", "3 ENGINEERING FIXES", "ui_tick"),
    ("shot_044", "zero_render", "Fix one: move anchors to a full-torso aerospace harness aligned with your center of mass and an exosuit spine.", 0.40, "FIX 01: HARNESS", "TORSO CENTER OF MASS", "ui_tick"),
    ("shot_045", "still", "Fix two: replace manual triggers with a LIDAR flight computer reacting in five milliseconds.", 0.40, "FIX 02: LIDAR", "5ms AUTO-WINCH", "snap"),
    ("shot_046", "zero_render", "Fix three: cap lateral turn acceleration at six Gs, dropping top urban speed from ninety-nine to twenty-five miles per hour.", 0.50, "FIX 03: 6G LIMIT", "25 MPH SAFE CAP", "ui_tick"),
    ("shot_047", "still", "Real ODM gear wouldn't make you an action hero. It would make you a cautious zip-line commuter with a LIDAR backpack.", 0.50, "FINAL PAYOFF", "LIDAR ZIPLINE COMMUTER", "sub_drop"),
    ("shot_048", "zero_render", "Which means anyone surviving anime-speed turns has superhuman bone density and superhuman nervous systems.", 0.45, "LORE IMPLICATION", "SUPERHUMAN BIOLOGY", "ui_tick"),
    ("shot_049", "hero_video", "Speaking of impossible physics, what happens if you don't swing through space at all, and instead try to stretch it?", 0.35, "EP-02 TEASER", "NEXT: GOJO'S INFINITY", "whoosh"),
    ("shot_050", "zero_render", "Next episode, we're running the exact calculus behind Gojo's Infinity, and why Zeno's Paradox breaks in the real world.", 0.40, "END SCREEN BRIDGE", "EP-02: ZENO'S PARADOX", "shutter"),
]


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    pipe = KPipeline(lang_code="a")

    segments = []
    timeline = []
    cursor_ms = 0
    sr = 24000

    for sid, stype, text, pause_sec, mode, title, sfx in BEATS:
        # Generate speech via Kokoro-82M (am_adam = calm documentary male narrator)
        chunks = []
        for _gs, _ps, audio in pipe(text, voice="am_adam", speed=1.02):
            chunks.append(audio)
        speech = np.concatenate(chunks) if chunks else np.zeros(int(sr * 1.0), dtype=np.float32)
        pause = np.zeros(int(round(sr * pause_sec)), dtype=np.float32)

        beat_audio = np.concatenate([speech, pause])
        dur_ms = int(round(len(beat_audio) / sr * 1000))

        timeline.append({
            "shot_id": sid,
            "type": stype,
            "text": text,
            "start_ms": cursor_ms,
            "end_ms": cursor_ms + dur_ms,
            "duration_sec": round(dur_ms / 1000.0, 3),
            "mode": mode,
            "title": title,
            "sfx": sfx,
        })
        cursor_ms += dur_ms
        segments.append(beat_audio)

    full_vo = np.concatenate(segments)
    vo_path = AUDIO_DIR / "vo_master.wav"
    sf.write(str(vo_path), full_vo, sr)

    timeline_path = EP_DIR / "timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    print(f"[VO] Generated {len(timeline)} beats, total {cursor_ms/1000:.2f}s -> {vo_path}")


if __name__ == "__main__":
    main()
