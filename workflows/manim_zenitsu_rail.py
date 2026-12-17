"""
Right-Rail Transparent RGBA Manim HUDs (600x920 @ 24fps) synced to exact VO phrase timestamps.
Fixes border overflow (panel height=7.5, y in [-3.75, +3.75], rows in [+1.80, -2.55] with assert)
and reveals each row at the exact millisecond the narrator speaks that phrase.
"""

import json
import os
import sys
from pathlib import Path
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand_tokens import BRAND

config.pixel_width = 600
config.pixel_height = 920
config.frame_rate = 24
config.frame_height = 8.0
config.frame_width = 8.0 * (600.0 / 920.0)


def load_phrase_timings(shot_id: str, fallback: list[float]) -> list[float]:
    path = os.environ.get("EP01_TIMINGS_JSON")
    if path and Path(path).exists():
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if shot_id in data:
            return data[shot_id]
    return fallback


def play_rail_synced(scene: Scene, shot_id: str, title: str, rows: list[tuple[str, str, str]], accent: str) -> None:
    font = BRAND["font_name"]
    panel = RoundedRectangle(
        width=4.80, height=7.50, corner_radius=0.16,
        fill_color=BRAND["surface"], fill_opacity=0.94,
        stroke_color=accent, stroke_width=2.5,
    )
    hdr = Text(title, font=font, font_size=22, color=accent, weight=BOLD)
    if hdr.width > 4.35:
        hdr.scale_to_fit_width(4.35)
    hdr.move_to([0, 3.12, 0])
    div = Line([-2.15, 2.72, 0], [2.15, 2.72, 0], color=BRAND["border"], stroke_width=2)

    timings = load_phrase_timings(shot_id, [2.0] * len(rows))
    # Reveal header right at start of phrase 0
    scene.play(FadeIn(panel), Write(hdr), Create(div), run_time=0.35)

    y_start = 1.85
    step = 1.45  # Rows at 1.85, 0.40, -1.05, -2.50 -> well inside [-3.75, +3.75]
    for idx, (k, v, col) in enumerate(rows):
        y = y_start - idx * step
        k_txt = Text(k, font=font, font_size=16, color=BRAND["text_muted"])
        v_txt = Text(v, font=font, font_size=24, color=col, weight=BOLD)
        if k_txt.width > 4.35:
            k_txt.scale_to_fit_width(4.35)
        if v_txt.width > 4.35:
            v_txt.scale_to_fit_width(4.35)
        k_txt.move_to([0, y + 0.24, 0])
        v_txt.move_to([0, y - 0.16, 0])

        assert v_txt.get_bottom()[1] > panel.get_bottom()[1] + 0.35, f"Row {idx} overflows panel bottom!"

        dur = timings[idx] if idx < len(timings) else 2.0
        anim_t = min(0.32, max(0.18, dur * 0.22))
        if idx == 0:
            # Header took 0.35s of phrase 0
            wait_t = max(0.0, dur - 0.35 - anim_t)
        else:
            wait_t = max(0.0, dur - anim_t)

        scene.play(FadeIn(k_txt, shift=UP * 0.08), FadeIn(v_txt, shift=UP * 0.08), run_time=anim_t)
        if wait_t > 0:
            scene.wait(wait_t)


class HookRailHUD(Scene):
    def construct(self):
        play_rail_synced(
            self, "s1_hook", "MYSTERY SUBJECT // MACH 1",
            [
                ("STEP 1: 0 -> 767 MPH", "SKIN FLASHES TO PLASMA", BRAND["danger"]),
                ("STEP 2: 0.10 m STROKE", "SHOES VAPORIZED", BRAND["warning"]),
                ("STEP 3: PEAK G-LOAD", "59,964 Gs (BONE POWDER)", BRAND["danger"]),
                ("EVEN IN A NANOSUIT?", "STILL FATAL", BRAND["accent"]),
            ],
            BRAND["danger"],
        )


class RevealRailHUD(Scene):
    def construct(self):
        play_rail_synced(
            self, "s1b_reveal", "SUBJECT IDENTIFIED",
            [
                ("TECHNIQUE", "THUNDERCLAP & FLASH", BRAND["warning"]),
                ("ACTUAL SPEED", "343 m/s (MACH 1)", BRAND["accent"]),
                ("PUSH-OFF STROKE", "0.10 m (10 cm)", BRAND["text_primary"]),
                ("VERDICT", "PHYSICALLY IMPOSSIBLE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )


class CraterRailHUD(Scene):
    def construct(self):
        play_rail_synced(
            self, "s4_crater", "GROUND IMPACT AUDIT",
            [
                ("PEAK THRUST", "35.29 MN", BRAND["text_primary"]),
                ("SHOE CONTACT AREA", "0.04 m²", BRAND["accent"]),
                ("FLOOR PRESSURE", "882 MPa", BRAND["danger"]),
                ("ASPHALT LIMIT (20 MPa)", "44× FAILURE", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class ExosuitRailHUD(Scene):
    def construct(self):
        play_rail_synced(
            self, "s5_exosuit", "CNT NANOSUIT AUDIT",
            [
                ("MATERIAL", "CARBON NANOTUBE", BRAND["accent"]),
                ("TENSILE STRENGTH", "63 GPa  [PASS]", "#22C55E"),
                ("INTERNAL ORGANS", "59,964 G  [FAIL]", BRAND["danger"]),
                ("FAILURE MODE", "G-LOAD LIQUEFACTION", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class VerdictRailHUD(Scene):
    def construct(self):
        play_rail_synced(
            self, "s7_verdict", "SIXFOLD AUDIT",
            [
                ("STROKE POWER", "6.05 GIGAWATTS", BRAND["warning"]),
                ("SLEEPING BUFF", "LITERAL NAP = OP", "#22C55E"),
                ("REQUIRED RAIL (46 G)", "129.8 METERS", BRAND["accent"]),
                ("CLASSIFICATION", "BIO-ROCKET ENGINE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )


class BridgeRailHUD(Scene):
    def construct(self):
        play_rail_synced(
            self, "s8_bridge", "NEXT EPISODE AUDIT",
            [
                ("SUBJECT", "GOJO'S INFINITY", BRAND["accent"]),
                ("MATH MODEL", "lim (d -> 0)", BRAND["text_primary"]),
                ("PARADOX", "ACHILLES & TORTOISE", BRAND["warning"]),
                ("QUESTION", "CAN SPACE STOP YOU?", "#22C55E"),
            ],
            BRAND["accent"],
        )
