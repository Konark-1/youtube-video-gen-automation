"""
Manim CE 1080p 24fps Physics Simulation: ODM Gear Centripetal G-Force.
Uses shared BRAND tokens, reusable GaugeBar (locked x & y), fit_in_safe_zone,
and assert_in_safe_zone so clipping/misalignment is structurally impossible.
"""

import sys
from pathlib import Path
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand_tokens import BRAND, assert_in_safe_zone, fit_in_safe_zone

config.background_color = BRAND["bg_canvas"]
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 24


class GaugeBar(VGroup):
    def __init__(self, width=5.2, height=0.56, pad=0.05, corner_radius=0.12, initial_fraction=0.02, **kwargs):
        super().__init__(**kwargs)
        self.pad = pad
        self.corner_radius = corner_radius
        self.max_fill_width = width - 2 * pad
        self.fill_height = height - 2 * pad

        self.bg = RoundedRectangle(
            width=width, height=height, corner_radius=corner_radius,
            fill_color=BRAND["surface"], fill_opacity=1.0,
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


class ODMCentripetalPhysics(Scene):
    def construct(self):
        font = BRAND["font_name"]
        title = Text("CENTRIPETAL G-LOAD: BELL TOWER TURN", font=font, font_size=34, color=BRAND["accent"], weight=BOLD)
        title.to_edge(UP, buff=0.55)
        fit_in_safe_zone(title)
        self.play(Write(title), run_time=0.8)

        # Left column: 5m bell-tower orbit
        tower = Square(side_length=0.85, color=BRAND["text_muted"], fill_color=BRAND["surface"], fill_opacity=0.9).move_to(LEFT * 3.3 + DOWN * 0.2)
        tower_lbl = Text("5m RADIUS", font=font, font_size=20, color=BRAND["text_muted"]).next_to(tower, DOWN, buff=0.22)
        orbit = Circle(radius=2.2, color=BRAND["accent"], stroke_opacity=0.45).move_to(tower.get_center())

        angle = ValueTracker(0.0)
        scout = always_redraw(lambda: Dot(orbit.point_at_angle(angle.get_value()), radius=0.15, color=BRAND["warning"]))
        cable = always_redraw(lambda: Line(tower.get_center(), orbit.point_at_angle(angle.get_value()), color=BRAND["text_primary"], stroke_width=2.5))
        accel_vec = always_redraw(lambda: Arrow(orbit.point_at_angle(angle.get_value()), tower.get_center(), buff=0.45, color=BRAND["danger"], stroke_width=5))

        self.play(FadeIn(tower), FadeIn(tower_lbl), Create(orbit), run_time=1.0)
        self.add(cable, scout, accel_vec)

        # Right column: aligned inside safe zone (center x = 3.1, max width <= 5.6)
        col_x = 3.1
        formula = Text("a_c = v² / r = 44.4² / 5.0 = 394.3 m/s²", font=font, font_size=24, color=BRAND["text_primary"], weight=BOLD)
        formula.move_to([col_x, 1.55, 0])
        fit_in_safe_zone(formula, max_w=5.8)
        self.play(Write(formula), run_time=1.0)

        g_val = ValueTracker(1.0)
        gauge = GaugeBar(width=5.2, height=0.56).move_to([col_x, -0.15, 0])
        gauge._lock_fill_position()
        gauge.fill.add_updater(lambda _m: gauge.set_fraction(
            g_val.get_value() / 45.0,
            BRAND["danger"] if g_val.get_value() > 9.0 else BRAND["accent"],
        ))

        g_readout = always_redraw(lambda: Text(
            f"{g_val.get_value():.1f} Gs",
            font=font, font_size=42, weight=BOLD,
            color=BRAND["danger"] if g_val.get_value() > 9.0 else BRAND["accent"],
        ).next_to(gauge.bg, UP, buff=0.35))

        limit_x = gauge.bg.get_left()[0] + gauge.pad + gauge.max_fill_width * (9.0 / 45.0)
        limit_line = DashedLine([limit_x, gauge.bg.get_top()[1] + 0.14, 0], [limit_x, gauge.bg.get_bottom()[1] - 0.14, 0], color=BRAND["warning"])
        limit_lbl = Text("9G PILOT LIMIT", font=font, font_size=18, color=BRAND["warning"]).next_to(limit_line, DOWN, buff=0.18)

        self.play(FadeIn(gauge), FadeIn(limit_line), FadeIn(limit_lbl), run_time=0.6)
        self.add(g_readout)

        self.play(angle.animate.set_value(2.5 * PI), g_val.animate.set_value(40.2), run_time=4.5, rate_func=smooth)
        verdict = Text("G-LOC BLACKOUT IN 0.2s", font=font, font_size=30, weight=BOLD, color=BRAND["danger"]).move_to([col_x, -1.65, 0])
        fit_in_safe_zone(verdict)
        self.play(FadeIn(verdict, scale=1.1), run_time=0.8)
        self.wait(1.0)

        assert_in_safe_zone(self)
