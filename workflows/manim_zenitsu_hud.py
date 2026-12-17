"""
Manim CE Scenes for Ep 01 (Demon Slayer: Thunderclap & Flash):
  1. ZenitsuOverlayHUD: Transparent RGBA (-t) HUD overlaid directly onto the 1520x855 PiP viewport
  2. ZenitsuForceProof: Full 1520x855 Manim physics proof (0 -> 35.29 MN vs 5.65 kN Achilles limit)
"""

import sys
from pathlib import Path
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand_tokens import BRAND, assert_in_safe_zone, fit_in_safe_zone

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 24


class GaugeBar(VGroup):
    def __init__(self, width=5.8, height=0.56, pad=0.05, corner_radius=0.12, initial_fraction=0.02, **kwargs):
        super().__init__(**kwargs)
        self.pad = pad
        self.corner_radius = corner_radius
        self.max_fill_width = width - 2 * pad
        self.fill_height = height - 2 * pad

        self.bg = RoundedRectangle(
            width=width, height=height, corner_radius=corner_radius,
            fill_color=BRAND["surface"], fill_opacity=0.92,
            stroke_color=BRAND["border"], stroke_width=2,
        )
        self.fill = self._build_fill(initial_fraction, BRAND["accent"])
        self.add(self.bg, self.fill)
        self._lock_fill_position()

    def _build_fill(self, fraction: float, color: str) -> RoundedRectangle:
        clamped = max(0.0, min(1.0, fraction))
        w = max(0.04, self.max_fill_width * clamped)
        r = max(0.0, min(self.corner_radius - self.pad, w / 2, self.fill_height / 2))
        return RoundedRectangle(
            width=w, height=self.fill_height, corner_radius=r,
            fill_color=color, fill_opacity=1.0, stroke_width=0,
        )

    def _lock_fill_position(self) -> None:
        self.fill.move_to([self.bg.get_left()[0] + self.pad + self.fill.width / 2, self.bg.get_y(), 0.0])

    def set_fraction(self, fraction: float, color: str) -> None:
        self.fill.become(self._build_fill(fraction, color))
        self._lock_fill_position()


class ZenitsuOverlayHUD(Scene):
    """Transparent RGBA HUD overlaid directly over the anime PiP / reference clip."""
    def construct(self):
        font = BRAND["font_name"]
        reticle = Circle(radius=1.35, color=BRAND["warning"], stroke_width=3).shift(LEFT * 1.2 + DOWN * 0.2)
        cross_h = Line(reticle.get_left() + LEFT * 0.3, reticle.get_right() + RIGHT * 0.3, color=BRAND["warning"], stroke_width=2)
        cross_v = Line(reticle.get_bottom() + DOWN * 0.3, reticle.get_top() + UP * 0.3, color=BRAND["warning"], stroke_width=2)

        ruler = DoubleArrow(LEFT * 1.2 + DOWN * 2.2, RIGHT * 1.2 + DOWN * 2.2, color=BRAND["accent"], stroke_width=4)
        ruler_lbl = Text("PUSH-OFF STROKE: d = 0.10 m (10 cm)", font=font, font_size=24, color=BRAND["accent"], weight=BOLD).next_to(ruler, DOWN, buff=0.18)

        card = RoundedRectangle(width=4.6, height=1.7, corner_radius=0.12, fill_color=BRAND["surface"], fill_opacity=0.88, stroke_color=BRAND["danger"], stroke_width=2.5).to_corner(UR, buff=0.45)
        v_txt = Text("v = 343 m/s (MACH 1)", font=font, font_size=24, color=BRAND["text_primary"], weight=BOLD).move_to(card.get_center() + UP * 0.32)
        g_txt = Text("a = 59,964 Gs", font=font, font_size=30, color=BRAND["danger"], weight=BOLD).move_to(card.get_center() + DOWN * 0.28)

        self.play(Create(reticle), Create(cross_h), Create(cross_v), run_time=0.8)
        self.play(GrowFromCenter(ruler), FadeIn(ruler_lbl), FadeIn(card), Write(v_txt), Write(g_txt), run_time=1.2)
        self.wait(3.0)


class ZenitsuForceProof(Scene):
    """Full 1520x855 Manim physics proof with GaugeBar and safe-zone assertion."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]

        hdr = Text("BIOMECHANICAL FAILURE: 0 -> MACH 1 IN 0.583 ms", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.45)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.8)

        eq = Text("F = m·a = 60 kg × 588,245 m/s² = 35.29 MN", font=font, font_size=28, color=BRAND["text_primary"], weight=BOLD).shift(UP * 1.75)
        fit_in_safe_zone(eq)
        self.play(Write(eq), run_time=1.0)

        mn_val = ValueTracker(0.01)
        gauge = GaugeBar(width=9.2, height=0.68).shift(UP * 0.1)
        gauge.fill.add_updater(lambda _m: gauge.set_fraction(
            min(1.0, mn_val.get_value() / 36.0),
            BRAND["danger"] if mn_val.get_value() > 0.01 else BRAND["accent"],
        ))
        readout = always_redraw(lambda: Text(
            f"{mn_val.get_value():.2f} MN  ({mn_val.get_value()*1000:,.0f} kN)",
            font=font, font_size=40, weight=BOLD,
            color=BRAND["danger"] if mn_val.get_value() > 0.01 else BRAND["accent"],
        ).next_to(gauge.bg, UP, buff=0.35))

        lim_x = gauge.bg.get_left()[0] + gauge.pad + 0.08
        lim_line = DashedLine([lim_x, gauge.bg.get_top()[1] + 0.16, 0], [lim_x, gauge.bg.get_bottom()[1] - 0.16, 0], color=BRAND["warning"])
        lim_lbl = Text("ACHILLES LIMIT: 5.65 kN (0.00565 MN)", font=font, font_size=20, color=BRAND["warning"]).next_to(lim_line, DOWN, buff=0.2).align_to(gauge.bg, LEFT)

        self.play(FadeIn(gauge), FadeIn(lim_line), FadeIn(lim_lbl), run_time=0.6)
        self.add(readout)

        self.play(mn_val.animate.set_value(35.29), run_time=3.8, rate_func=smooth)
        verdict = Text("6,200× TENDON LIMIT  |  882 MPa ASPHALT CRATER", font=font, font_size=28, weight=BOLD, color=BRAND["danger"]).shift(DOWN * 1.85)
        fit_in_safe_zone(verdict)
        self.play(FadeIn(verdict, scale=1.08), run_time=0.7)
        self.wait(2.5)

        assert_in_safe_zone(self)
