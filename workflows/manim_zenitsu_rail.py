"""
Compact Floating Top-Right Glass Telemetry Pills (1920x1080 RGBA @ 24fps) synced to exact VO phrases.
Replaces the old 600x920 dashboard rail so 88%+ of the 1920x1080 frame stays full-bleed cinema.
"""

import json
import os
import sys
from pathlib import Path
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand_tokens import BRAND

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 24


def load_phrase_timings(shot_id: str, fallback: list[float]) -> list[float]:
    path = os.environ.get("EP01_TIMINGS_JSON")
    if path and Path(path).exists():
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if shot_id in data:
            return data[shot_id]
    return fallback


def play_pill_synced(scene: Scene, shot_id: str, title: str, rows: list[tuple[str, str, str]], accent: str) -> None:
    font = BRAND["font_name"]
    panel = RoundedRectangle(
        width=3.85, height=3.45, corner_radius=0.14,
        fill_color=BRAND["surface"], fill_opacity=0.82,
        stroke_color=accent, stroke_width=2.0,
    ).to_corner(UR, buff=0.38)

    hdr = Text(title, font=font, font_size=18, color=accent, weight=BOLD)
    if hdr.width > 3.45:
        hdr.scale_to_fit_width(3.45)
    hdr.move_to(panel.get_top() + DOWN * 0.34)
    div = Line(
        panel.get_left() + RIGHT * 0.20,
        panel.get_right() + LEFT * 0.20,
        color=BRAND["border"], stroke_width=1.5,
    ).next_to(hdr, DOWN, buff=0.12)

    timings = load_phrase_timings(shot_id, [2.0] * len(rows))
    scene.play(FadeIn(panel), Write(hdr), Create(div), run_time=0.32)

    top_y = div.get_y() - 0.34
    step = 0.68
    cx = panel.get_x()
    for idx, (k, v, col) in enumerate(rows):
        y = top_y - idx * step
        k_txt = Text(k, font=font, font_size=13, color=BRAND["text_muted"])
        v_txt = Text(v, font=font, font_size=19, color=col, weight=BOLD)
        if k_txt.width > 3.45:
            k_txt.scale_to_fit_width(3.45)
        if v_txt.width > 3.45:
            v_txt.scale_to_fit_width(3.45)
        k_txt.move_to([cx, y + 0.12, 0])
        v_txt.move_to([cx, y - 0.13, 0])

        assert v_txt.get_bottom()[1] > panel.get_bottom()[1] + 0.15, f"Row {idx} overflows pill!"

        dur = timings[idx] if idx < len(timings) else 2.0
        anim_t = min(0.30, max(0.18, dur * 0.22))
        wait_t = max(0.0, dur - (0.32 if idx == 0 else 0.0) - anim_t)
        scene.play(FadeIn(k_txt, shift=UP * 0.06), FadeIn(v_txt, shift=UP * 0.06), run_time=anim_t)
        if wait_t > 0:
            scene.wait(wait_t)


class HookRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s1_hook", "MYSTERY SUBJECT // MACH 1",
            [
                ("TARGET SPEED", "767 MPH (MACH 1)", BRAND["accent"]),
                ("LAUNCH STROKE", "0.10 m (10 cm)", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class SkinBurnRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s1_skinburn", "THERMAL & G-LOAD AUDIT",
            [
                ("AIR COMPRESSION", "SKIN FLASHES TO PLASMA", BRAND["danger"]),
                ("PEAK ACCELERATION", "59,964 Gs (BONE POWDER)", BRAND["danger"]),
                ("CNT NANOSUIT?", "STILL FATAL", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class RevealRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s1b_reveal", "SUBJECT IDENTIFIED",
            [
                ("TECHNIQUE", "THUNDERCLAP & FLASH", BRAND["warning"]),
                ("VELOCITY", "343 m/s (MACH 1)", BRAND["accent"]),
                ("STROKE", "0.10 m (10 cm)", BRAND["text_primary"]),
                ("VERDICT", "PHYSICALLY IMPOSSIBLE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )


class CraterRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s4_crater", "GROUND IMPACT AUDIT",
            [
                ("PEAK THRUST", "35.29 MN", BRAND["text_primary"]),
                ("SHOE AREA", "0.04 m²", BRAND["accent"]),
                ("FLOOR PRESSURE", "882 MPa", BRAND["danger"]),
                ("ASPHALT (20 MPa)", "44× FAILURE", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class ExosuitRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s5_exosuit", "CNT NANOSUIT AUDIT",
            [
                ("MATERIAL", "CARBON NANOTUBE", BRAND["accent"]),
                ("TENSILE LIMIT", "63 GPa  [PASS]", "#22C55E"),
                ("ORGANS @ 60k G", "59,964 G  [FAIL]", BRAND["danger"]),
                ("FAILURE MODE", "G-LOAD LIQUEFACTION", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class VerdictRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s7_verdict", "SIXFOLD AUDIT",
            [
                ("STROKE POWER", "6.05 GIGAWATTS", BRAND["warning"]),
                ("SLEEPING BUFF", "LITERAL NAP = OP", "#22C55E"),
                ("STAPP RAIL (46 G)", "129.8 METERS", BRAND["accent"]),
                ("CLASSIFICATION", "BIO-ROCKET ENGINE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )


class BridgeRailHUD(Scene):
    def construct(self):
        play_pill_synced(
            self, "s8_bridge", "NEXT EPISODE AUDIT",
            [
                ("SUBJECT", "GOJO'S INFINITY", BRAND["accent"]),
                ("MATH MODEL", "lim (d -> 0)", BRAND["text_primary"]),
                ("PARADOX", "ACHILLES & TORTOISE", BRAND["warning"]),
                ("QUESTION", "CAN SPACE STOP YOU?", "#22C55E"),
            ],
            BRAND["accent"],
        )
