"""
Right-Rail Transparent RGBA Manim HUDs (600x920 @ 24fps) for Split-Rail PiP Shots.
Never overlaps the 1152x648 anime/schematic viewport or the 240x240 narrator dock.
"""

import sys
from pathlib import Path
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand_tokens import BRAND

config.pixel_width = 600
config.pixel_height = 920
config.frame_rate = 24
config.frame_height = 8.0
config.frame_width = 8.0 * (600.0 / 920.0)  # ~5.217


def build_rail_panel(title: str, rows: list[tuple[str, str, str]], accent: str) -> VGroup:
    """Build a crisp, non-overlapping vertical telemetry card inside the 600x920 right rail."""
    font = BRAND["font_name"]
    panel = RoundedRectangle(
        width=4.75, height=6.9, corner_radius=0.16,
        fill_color=BRAND["surface"], fill_opacity=0.94,
        stroke_color=accent, stroke_width=2.5,
    )
    hdr = Text(title, font=font, font_size=22, color=accent, weight=BOLD)
    if hdr.width > 4.3:
        hdr.scale_to_fit_width(4.3)
    hdr.move_to(panel.get_top() + DOWN * 0.55)
    div = Line(panel.get_left() + RIGHT * 0.25, panel.get_right() + LEFT * 0.25, color=BRAND["border"], stroke_width=2).next_to(hdr, DOWN, buff=0.22)

    group = VGroup(panel, hdr, div)
    y_start = 1.45
    step = 1.45
    for idx, (k, v, col) in enumerate(rows):
        y = y_start - idx * step
        k_txt = Text(k, font=font, font_size=17, color=BRAND["text_muted"])
        v_txt = Text(v, font=font, font_size=25, color=col, weight=BOLD)
        if k_txt.width > 4.3:
            k_txt.scale_to_fit_width(4.3)
        if v_txt.width > 4.3:
            v_txt.scale_to_fit_width(4.3)
        k_txt.move_to([0, y + 0.28, 0])
        v_txt.move_to([0, y - 0.16, 0])
        group.add(k_txt, v_txt)
    return group


class HookRailHUD(Scene):
    def construct(self):
        g = build_rail_panel(
            "TEST SUBJECT // MACH 1",
            [
                ("TARGET VELOCITY", "343 m/s (MACH 1)", BRAND["text_primary"]),
                ("PUSH-OFF STROKE", "0.10 m (10 cm)", BRAND["accent"]),
                ("PEAK G-LOAD", "59,964 Gs", BRAND["danger"]),
                ("EVEN IN A NANOSUIT?", "STILL FATAL", BRAND["warning"]),
            ],
            BRAND["danger"],
        )
        self.play(FadeIn(g[0]), Write(g[1]), Create(g[2]), run_time=0.7)
        for m in g[3:]:
            self.play(FadeIn(m, shift=UP * 0.1), run_time=0.35)
        self.wait(6.0)


class CraterRailHUD(Scene):
    def construct(self):
        g = build_rail_panel(
            "GROUND IMPACT AUDIT",
            [
                ("PEAK THRUST", "35.29 MN", BRAND["text_primary"]),
                ("SHOE CONTACT AREA", "0.04 m²", BRAND["accent"]),
                ("FLOOR PRESSURE", "882 MPa", BRAND["danger"]),
                ("ASPHALT LIMIT (20 MPa)", "44× FAILURE", BRAND["warning"]),
            ],
            BRAND["danger"],
        )
        self.play(FadeIn(g[0]), Write(g[1]), Create(g[2]), run_time=0.7)
        for m in g[3:]:
            self.play(FadeIn(m, shift=UP * 0.1), run_time=0.35)
        self.wait(6.0)


class ExosuitRailHUD(Scene):
    def construct(self):
        g = build_rail_panel(
            "CNT NANOSUIT AUDIT",
            [
                ("MATERIAL", "CARBON NANOTUBE", BRAND["accent"]),
                ("TENSILE STRENGTH", "63 GPa  [PASS]", "#22C55E"),
                ("INTERNAL ORGANS", "59,964 G  [FAIL]", BRAND["danger"]),
                ("FAILURE MODE", "G-LOAD LIQUEFACTION", BRAND["warning"]),
            ],
            BRAND["accent"],
        )
        self.play(FadeIn(g[0]), Write(g[1]), Create(g[2]), run_time=0.7)
        for m in g[3:]:
            self.play(FadeIn(m, shift=UP * 0.1), run_time=0.35)
        self.wait(6.0)


class VerdictRailHUD(Scene):
    def construct(self):
        g = build_rail_panel(
            "SIXFOLD AUDIT",
            [
                ("STROKE POWER", "6.05 GIGAWATTS", BRAND["warning"]),
                ("REQUIRED RAIL (46 G)", "129.8 METERS", BRAND["accent"]),
                ("PILOT RAIL (9 G)", "666.0 METERS", "#22C55E"),
                ("CLASSIFICATION", "BIO-ROCKET ENGINE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )
        self.play(FadeIn(g[0]), Write(g[1]), Create(g[2]), run_time=0.7)
        for m in g[3:]:
            self.play(FadeIn(m, shift=UP * 0.1), run_time=0.35)
        self.wait(6.0)


class BridgeRailHUD(Scene):
    def construct(self):
        g = build_rail_panel(
            "NEXT EPISODE AUDIT",
            [
                ("SUBJECT", "GOJO'S INFINITY", BRAND["accent"]),
                ("MATH MODEL", "lim (d -> 0)", BRAND["text_primary"]),
                ("PARADOX", "ACHILLES & TORTOISE", BRAND["warning"]),
                ("QUESTION", "CAN INFINITE SPACE STOP?", "#22C55E"),
            ],
            BRAND["accent"],
        )
        self.play(FadeIn(g[0]), Write(g[1]), Create(g[2]), run_time=0.7)
        for m in g[3:]:
            self.play(FadeIn(m, shift=UP * 0.1), run_time=0.35)
        self.wait(6.0)
