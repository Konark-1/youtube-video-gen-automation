"""
Manim CE 1080p 24fps Physics Simulation: ODM Gear Centripetal G-Force (0 -> 40.2 Gs vs 9.0 G Limit).
"""

from manim import *

config.background_color = "#070B12"
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 24


class ODMCentripetalPhysics(Scene):
    def construct(self):
        title = Text("CENTRIPETAL G-LOAD: BELL TOWER TURN", font_size=36, color="#00E5FF", weight=BOLD)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title), run_time=0.8)

        # Bell tower anchor + 5m orbit circle
        tower = Square(side_length=0.9, color="#8A959E", fill_opacity=0.35).shift(LEFT * 3.0)
        tower_lbl = Text("5m RADIUS", font_size=22, color="#C4D0D9").next_to(tower, DOWN, buff=0.25)
        orbit = Circle(radius=2.3, color="#00E5FF", stroke_opacity=0.45).move_to(tower.get_center())

        angle = ValueTracker(0.0)
        scout = always_redraw(lambda: Dot(
            orbit.point_at_angle(angle.get_value()), radius=0.16, color="#FF9E00"
        ))
        cable = always_redraw(lambda: Line(
            tower.get_center(), orbit.point_at_angle(angle.get_value()), color="#FFFFFF", stroke_width=3
        ))
        accel_vec = always_redraw(lambda: Arrow(
            orbit.point_at_angle(angle.get_value()),
            tower.get_center(),
            buff=0.45,
            color="#FF2A4B",
            stroke_width=6,
        ))

        self.play(FadeIn(tower), FadeIn(tower_lbl), Create(orbit), run_time=1.0)
        self.add(cable, scout, accel_vec)

        # Right-side formula & live G-bar
        formula = Text("a_c = v² / r = 44.4² / 5.0 = 394.3 m/s²", font_size=30, color="#FFFFFF", weight=BOLD)
        formula.move_to(RIGHT * 3.3 + UP * 1.6)
        self.play(Write(formula), run_time=1.2)

        g_val = ValueTracker(1.0)
        bar_bg = RoundedRectangle(width=5.4, height=0.65, corner_radius=0.1, color="#C4D0D9", stroke_width=2).move_to(RIGHT * 3.3 + DOWN * 0.2)
        bar_fill = always_redraw(lambda: Rectangle(
            width=max(0.05, 5.4 * min(1.0, g_val.get_value() / 45.0)),
            height=0.58,
            fill_color="#FF2A4B" if g_val.get_value() > 9.0 else "#00E5FF",
            fill_opacity=0.9,
            stroke_width=0,
        ).align_to(bar_bg, LEFT).shift(RIGHT * 0.03))
        g_readout = always_redraw(lambda: Text(
            f"{g_val.get_value():.1f} Gs",
            font_size=44,
            weight=BOLD,
            color="#FF2A4B" if g_val.get_value() > 9.0 else "#00E5FF",
        ).next_to(bar_bg, UP, buff=0.35))

        limit_line = DashedLine(
            bar_bg.get_left() + RIGHT * (5.4 * 9.0 / 45.0) + UP * 0.5,
            bar_bg.get_left() + RIGHT * (5.4 * 9.0 / 45.0) + DOWN * 0.5,
            color="#FF9E00",
        )
        limit_lbl = Text("9G PILOT LIMIT", font_size=20, color="#FF9E00").next_to(limit_line, DOWN, buff=0.15)

        self.play(FadeIn(bar_bg), FadeIn(limit_line), FadeIn(limit_lbl), run_time=0.6)
        self.add(bar_fill, g_readout)

        # Simultaneous swing + G-force spike to 40.2 Gs
        self.play(
            angle.animate.set_value(2.5 * PI),
            g_val.animate.set_value(40.2),
            run_time=4.5,
            rate_func=smooth,
        )
        verdict = Text("G-LOC BLACKOUT IN 0.2s", font_size=34, weight=BOLD, color="#FF2A4B").move_to(RIGHT * 3.3 + DOWN * 1.65)
        self.play(FadeIn(verdict, scale=1.15), run_time=0.8)
        self.wait(1.2)
