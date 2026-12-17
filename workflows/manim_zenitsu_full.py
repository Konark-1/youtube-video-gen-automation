"""
Full Episode 01 Manim CE Scenes (Demon Slayer: Thunderclap & Flash):
  - ZenitsuKinematicsProof (Full 1520x856)
  - ZenitsuCraterHUD (Transparent RGBA -t)
  - ZenitsuExosuitHUD (Transparent RGBA -t)
  - ZenitsuLaunchRailProof (Full 1520x856)
  - ZenitsuVerdictHUD (Transparent RGBA -t)
  - ZenitsuBridgeHUD (Transparent RGBA -t)
"""

import sys
from pathlib import Path
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand_tokens import BRAND, assert_in_safe_zone, fit_in_safe_zone
from manim_zenitsu_hud import GaugeBar

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 24


class ZenitsuKinematicsProof(Scene):
    """Shot 2: 0 -> Mach 1 in 10 cm kinematics derivation."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]

        hdr = Text("KINEMATICS AUDIT: 0 -> MACH 1 IN 0.10 m", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.45)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.8)

        eq1 = Text("v = 343 m/s   |   d = 0.10 m   |   m = 60 kg", font=font, font_size=26, color=BRAND["text_muted"]).shift(UP * 1.9)
        eq2 = Text("a = v² / (2·d) = 343² / 0.20 = 588,245 m/s²", font=font, font_size=30, color=BRAND["text_primary"], weight=BOLD).shift(UP * 0.85)
        fit_in_safe_zone(eq1)
        fit_in_safe_zone(eq2)
        self.play(FadeIn(eq1), Write(eq2), run_time=1.3)

        g_val = ValueTracker(1.0)
        g_readout = always_redraw(lambda: Text(
            f"{g_val.get_value():,.0f} Gs",
            font=font, font_size=54, weight=BOLD,
            color=BRAND["danger"] if g_val.get_value() > 46.2 else BRAND["accent"],
        ).shift(DOWN * 0.45))
        self.add(g_readout)
        self.play(g_val.animate.set_value(59964), run_time=2.8, rate_func=smooth)

        meta = Text("STROKE TIME: t = 0.583 ms   |   HUMAN RECORD (STAPP): 46.2 Gs", font=font, font_size=24, color=BRAND["warning"], weight=BOLD).shift(DOWN * 2.0)
        fit_in_safe_zone(meta)
        self.play(FadeIn(meta, shift=UP * 0.15), run_time=0.8)
        self.wait(4.5)
        assert_in_safe_zone(self)


class ZenitsuCraterHUD(Scene):
    """Shot 4: Transparent RGBA HUD showing 882 MPa shoe-sole ground pressure."""
    def construct(self):
        font = BRAND["font_name"]
        card = RoundedRectangle(
            width=5.4, height=2.2, corner_radius=0.14,
            fill_color=BRAND["surface"], fill_opacity=0.90,
            stroke_color=BRAND["danger"], stroke_width=2.5,
        ).to_corner(UR, buff=0.45)

        t1 = Text("SHOE CONTACT: A = 0.04 m²", font=font, font_size=22, color=BRAND["text_muted"]).move_to(card.get_center() + UP * 0.62)
        t2 = Text("P = 35.29 MN / 0.04 m² = 882 MPa", font=font, font_size=24, color=BRAND["text_primary"], weight=BOLD).move_to(card.get_center() + UP * 0.08)
        t3 = Text("ASPHALT LIMIT: 20 MPa (44× FAILURE)", font=font, font_size=22, color=BRAND["danger"], weight=BOLD).move_to(card.get_center() + DOWN * 0.52)

        arrow = Arrow(ORIGIN, DOWN * 1.6, color=BRAND["warning"], stroke_width=6).shift(DOWN * 0.8)
        lbl = Text("882 MPa DOWNWARD IMPULSE", font=font, font_size=22, color=BRAND["warning"], weight=BOLD).next_to(arrow, DOWN, buff=0.15)

        self.play(FadeIn(card), Write(t1), Write(t2), run_time=1.0)
        self.play(Write(t3), GrowArrow(arrow), FadeIn(lbl), run_time=1.1)
        self.wait(8.5)


class ZenitsuExosuitHUD(Scene):
    """Shot 5: Transparent RGBA HUD comparing CNT exosuit (PASS) vs Organs (FAIL)."""
    def construct(self):
        font = BRAND["font_name"]
        card = RoundedRectangle(
            width=5.6, height=2.3, corner_radius=0.14,
            fill_color=BRAND["surface"], fill_opacity=0.90,
            stroke_color=BRAND["accent"], stroke_width=2.5,
        ).to_corner(UR, buff=0.45)

        t1 = Text("EXOSUIT AUDIT: CARBON NANOTUBE", font=font, font_size=22, color=BRAND["accent"], weight=BOLD).move_to(card.get_center() + UP * 0.68)
        t2 = Text("TENSILE STRENGTH: 63 GPa  [PASS]", font=font, font_size=23, color="#22C55E", weight=BOLD).move_to(card.get_center() + UP * 0.10)
        t3 = Text("BRAIN & HEART @ 60,000 G  [LIQUEFIED]", font=font, font_size=22, color=BRAND["danger"], weight=BOLD).move_to(card.get_center() + DOWN * 0.52)

        self.play(FadeIn(card), Write(t1), run_time=0.8)
        self.play(Write(t2), run_time=1.0)
        self.play(Write(t3), run_time=1.0)
        self.wait(8.5)


class ZenitsuLaunchRailProof(Scene):
    """Shot 6: Engineering Fix — lengthening the acceleration stroke to survive Mach 1."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]

        hdr = Text("ENGINEERING FIX: LENGTHEN THE LAUNCH STROKE", font=font, font_size=30, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.45)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.8)

        rows = [
            ("ANIME CROUCH (0.10 m)", "59,964 G  —  FATAL", 1.0, BRAND["danger"]),
            ("STAPP LIMIT RAIL (129.8 m)", "46.2 G  —  0.76 s SURVIVAL", 0.42, BRAND["warning"]),
            ("PILOT SAFE RAIL (666.0 m)", "9.0 G  —  3.88 s SAFE", 0.16, "#22C55E"),
        ]

        y_positions = [1.35, -0.15, -1.65]
        for (label, status, frac, col), y in zip(rows, y_positions):
            lbl = Text(label, font=font, font_size=23, color=BRAND["text_primary"], weight=BOLD).move_to([-2.9, y + 0.45, 0]).align_to([-5.6, 0, 0], LEFT)
            st = Text(status, font=font, font_size=22, color=col, weight=BOLD).move_to([2.9, y + 0.45, 0]).align_to([5.6, 0, 0], RIGHT)
            bar = GaugeBar(width=11.2, height=0.46, initial_fraction=0.02).move_to([0, y - 0.12, 0])
            fit_in_safe_zone(lbl)
            fit_in_safe_zone(st)
            self.play(FadeIn(lbl), FadeIn(bar), run_time=0.45)
            bar.set_fraction(frac, col)
            self.play(Write(st), run_time=0.65)

        self.wait(7.5)
        assert_in_safe_zone(self)


class ZenitsuVerdictHUD(Scene):
    """Shot 7: Transparent RGBA HUD for Sixfold mid-air pulsed thrust verdict."""
    def construct(self):
        font = BRAND["font_name"]
        card = RoundedRectangle(
            width=5.3, height=1.9, corner_radius=0.14,
            fill_color=BRAND["surface"], fill_opacity=0.90,
            stroke_color=BRAND["warning"], stroke_width=2.5,
        ).to_corner(UR, buff=0.45)

        t1 = Text("SIXFOLD MID-AIR THRUST", font=font, font_size=22, color=BRAND["warning"], weight=BOLD).move_to(card.get_center() + UP * 0.46)
        t2 = Text("PEAK POWER: 6.05 GW", font=font, font_size=28, color=BRAND["text_primary"], weight=BOLD).move_to(card.get_center() + DOWN * 0.02)
        t3 = Text("VERDICT: SUPERHUMAN BIO-ROCKET", font=font, font_size=20, color=BRAND["accent"], weight=BOLD).move_to(card.get_center() + DOWN * 0.52)

        self.play(FadeIn(card), Write(t1), Write(t2), Write(t3), run_time=1.2)
        self.wait(7.5)


class ZenitsuBridgeHUD(Scene):
    """Shot 8: Next-episode bridge to Gojo's Infinity."""
    def construct(self):
        font = BRAND["font_name"]
        card = RoundedRectangle(
            width=5.6, height=1.8, corner_radius=0.14,
            fill_color=BRAND["surface"], fill_opacity=0.90,
            stroke_color=BRAND["accent"], stroke_width=2.5,
        ).to_corner(UR, buff=0.45)

        t1 = Text("NEXT FORENSIC AUDIT", font=font, font_size=20, color=BRAND["text_muted"]).move_to(card.get_center() + UP * 0.46)
        t2 = Text("GOJO'S INFINITY", font=font, font_size=30, color=BRAND["accent"], weight=BOLD).move_to(card.get_center() + DOWN * 0.02)
        t3 = Text("lim (d -> 0)  //  ACHILLES PARADOX", font=font, font_size=20, color=BRAND["text_primary"]).move_to(card.get_center() + DOWN * 0.52)

        self.play(FadeIn(card), Write(t1), Write(t2), Write(t3), run_time=1.0)
        self.wait(6.0)


class GojoInfinityTeaser(Scene):
    """Shot 9: Original Manim Calculus / Infinite Space Division teaser for Gojo's Infinity (no Zenitsu)."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]

        hdr = Text("NEXT EPISODE: GOJO'S INFINITY", font=font, font_size=34, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.55)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)

        barrier = Circle(radius=1.55, color=BRAND["accent"], stroke_width=3, fill_color=BRAND["accent"], fill_opacity=0.10).shift(LEFT * 2.2)
        core = Dot(barrier.get_center(), radius=0.14, color=BRAND["text_primary"])
        proj = Dot(barrier.get_center() + RIGHT * 5.8, radius=0.12, color=BRAND["danger"])
        arrow = Arrow(proj.get_center(), barrier.get_right() + RIGHT * 0.15, color=BRAND["danger"], stroke_width=4)

        self.play(Create(barrier), FadeIn(core), FadeIn(proj), GrowArrow(arrow), run_time=0.8)

        steps = ["d / 2", "d / 4", "d / 8", "d / 16", "lim (d -> 0) = INFINITE STEPS"]
        lbl = Text(steps[0], font=font, font_size=28, color=BRAND["warning"], weight=BOLD).shift(RIGHT * 2.5 + UP * 1.1)
        self.play(FadeIn(lbl), run_time=0.35)
        for s in steps[1:]:
            nxt = Text(s, font=font, font_size=28, color=BRAND["accent"] if "lim" in s else BRAND["warning"], weight=BOLD).shift(RIGHT * 2.5 + UP * 1.1)
            fit_in_safe_zone(nxt)
            self.play(
                proj.animate.shift(LEFT * 0.9),
                Transform(lbl, nxt),
                run_time=0.55,
            )

        self.wait(3.5)
        assert_in_safe_zone(self)
