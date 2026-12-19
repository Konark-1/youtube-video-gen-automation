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


class ThermalPlasmaProof(Scene):
    """Aerodynamic stagnation heating & Mach-1 skin flash-burn physics."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("AERODYNAMIC HEATING: MACH 1 COMPRESSION", font=font, font_size=32, color=BRAND["danger"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.7)

        eq = Text("P_stag = 0.5 · ρ · v² = 0.5 × 1.225 × 343² = 72.1 kPa", font=font, font_size=26, color=BRAND["text_primary"], weight=BOLD).shift(UP * 1.7)
        fit_in_safe_zone(eq)
        self.play(Write(eq), run_time=1.0)

        t_val = ValueTracker(300.0)
        readout = always_redraw(lambda: Text(
            f"STAGNATION TEMP: {t_val.get_value():.0f} K ({t_val.get_value() - 273.15:.0f} °C)",
            font=font, font_size=36, weight=BOLD,
            color=BRAND["danger"] if t_val.get_value() > 330 else BRAND["accent"],
        ).shift(UP * 0.25))
        self.add(readout)
        self.play(t_val.animate.set_value(360.0), run_time=2.5, rate_func=smooth)

        note = Text("AT MACH 3+ (SIXFOLD), SKIN EXCEEDS 1,000 °C — INSTANT CHAR", font=font, font_size=24, color=BRAND["warning"], weight=BOLD).shift(DOWN * 1.5)
        fit_in_safe_zone(note)
        self.play(FadeIn(note, shift=UP * 0.12), run_time=0.8)
        self.wait(6.0)
        assert_in_safe_zone(self)


class SonicBoomOverpressureProof(Scene):
    """Mach-1 90-degree normal shock front + indoor tatami-room blast reflection."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("SONIC BOOM IN A WOODEN ROOM", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.7)

        lbl = Text("MACH 1 SHOCK ANGLE: α = arcsin(1/1) = 90° VERTICAL WALL", font=font, font_size=23, color=BRAND["text_primary"], weight=BOLD).shift(UP * 2.2)
        fit_in_safe_zone(lbl)
        cy = -0.15
        shock_wall = Line([-1.2, cy - 1.45, 0], [-1.2, cy + 1.45, 0], color=BRAND["warning"], stroke_width=6)
        right_angle = Square(side_length=0.28, color=BRAND["accent"], stroke_width=2.5).move_to([-1.2 + 0.14, cy + 0.14, 0])
        motion_arr = Arrow([-3.8, cy, 0], [-1.3, cy, 0], color=BRAND["accent"], stroke_width=4, buff=0)
        wall_top = DashedLine([-4.5, cy + 1.45, 0], [4.5, cy + 1.45, 0], color=BRAND["text_muted"], stroke_width=2)
        wall_bot = DashedLine([-4.5, cy - 1.45, 0], [4.5, cy - 1.45, 0], color=BRAND["text_muted"], stroke_width=2)
        dot = Dot([-1.2, cy, 0], radius=0.14, color=BRAND["accent"])
        self.play(Create(wall_top), Create(wall_bot), GrowArrow(motion_arr), Create(shock_wall), Create(right_angle), FadeIn(dot), Write(lbl), run_time=1.3)

        blast = Text("OVERPRESSURE: >100 kPa  |  EARDRUMS & WALLS SHATTERED", font=font, font_size=25, color=BRAND["danger"], weight=BOLD).shift(DOWN * 2.45)
        fit_in_safe_zone(blast)
        self.play(FadeIn(blast, scale=1.06), run_time=0.8)
        self.wait(3.2)
        assert_in_safe_zone(self)


class NerveImpulseLatencyProof(Scene):
    """0.583 ms stroke vs 200 ms human reaction time — why autopilot is mandatory."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("WHY HE HAS TO BE ASLEEP: NERVE LATENCY", font=font, font_size=30, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.7)

        r1 = Text("HUMAN VISUAL REACTION TIME:   200.0 ms", font=font, font_size=28, color=BRAND["warning"], weight=BOLD).shift(UP * 1.1)
        r2 = Text("THUNDERCLAP LAUNCH STROKE:      0.583 ms", font=font, font_size=28, color=BRAND["danger"], weight=BOLD).shift(UP * 0.1)
        r3 = Text("RATIO:  343× FASTER THAN CONSCIOUS THOUGHT", font=font, font_size=26, color="#22C55E", weight=BOLD).shift(DOWN * 1.2)
        for r in (r1, r2, r3):
            fit_in_safe_zone(r)
        self.play(FadeIn(r1), run_time=0.8)
        self.play(FadeIn(r2), run_time=0.8)
        self.play(Write(r3), run_time=1.0)
        self.wait(7.0)
        assert_in_safe_zone(self)


class EnergyPowerBudgetProof(Scene):
    """3.53 MJ kinetic energy in 0.583 ms = 6.05 GW peak power (3x Hoover Dam)."""
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("ENERGY & POWER AUDIT: 6.05 GIGAWATTS", font=font, font_size=32, color=BRAND["warning"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.7)

        e1 = Text("E = 0.5 · m · v² = 0.5 × 60 × 343² = 3.53 MJ", font=font, font_size=28, color=BRAND["text_primary"], weight=BOLD).shift(UP * 1.4)
        e2 = Text("P = E / t = 3.53 MJ / 0.000583 s = 6.05 GW", font=font, font_size=30, color=BRAND["danger"], weight=BOLD).shift(UP * 0.3)
        e3 = Text("EQUIVALENT TO 3× HOOVER DAMS IN TWO CALVES", font=font, font_size=26, color=BRAND["accent"], weight=BOLD).shift(DOWN * 1.1)
        for e in (e1, e2, e3):
            fit_in_safe_zone(e)
        self.play(Write(e1), run_time=1.0)
        self.play(Write(e2), run_time=1.0)
        self.play(FadeIn(e3, scale=1.05), run_time=0.8)
        self.wait(7.0)
        assert_in_safe_zone(self)


def _render_chapter(scene: Scene, num: str, title: str) -> None:
    scene.camera.background_color = BRAND["bg_canvas"]
    font = BRAND["font_name"]
    t1 = Text(num, font=font, font_size=22, color=BRAND["accent"], weight=BOLD).shift(UP * 0.5)
    t2 = Text(title, font=font, font_size=36, color=BRAND["text_primary"], weight=BOLD).shift(DOWN * 0.25)
    fit_in_safe_zone(t2)
    scene.play(FadeIn(t1), Write(t2), run_time=0.55)
    scene.wait(0.35)


class Chapter1Wipe(Scene):
    def construct(self):
        _render_chapter(self, "CHAPTER 01", "THERMAL SHOCK & SONIC OVERPRESSURE")


class Chapter2Wipe(Scene):
    def construct(self):
        _render_chapter(self, "CHAPTER 02", "THE 35-MEGANEWTON DETONATION")


class Chapter3Wipe(Scene):
    def construct(self):
        _render_chapter(self, "CHAPTER 03", "ENGINEERING SURVIVAL AT MACH 1")


class Chapter4Wipe(Scene):
    def construct(self):
        _render_chapter(self, "CHAPTER 04", "NICHIRIN BLADE METALLURGY")


class Chapter5Wipe(Scene):
    def construct(self):
        _render_chapter(self, "CHAPTER 05", "SUPERSONIC RESPIRATION CRISIS")


class Chapter6Wipe(Scene):
    def construct(self):
        _render_chapter(self, "CHAPTER 06", "REAL-WORLD MACH 1 LAUNCHERS")


class NichirinDragProof(Scene):
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("BLADE AERODYNAMIC SHEAR @ MACH 3", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)
        r1 = Text("0.0° EDGE-ON DRAG:      0.4 kN  [SAFE]", font=font, font_size=26, color="#22C55E", weight=BOLD).shift(UP * 0.9)
        r2 = Text("0.5° WRIST TILT:       10.8 kN  [SNAPS TANG]", font=font, font_size=26, color=BRAND["danger"], weight=BOLD).shift(DOWN * 0.2)
        r3 = Text("TAMAHAGANE FLEX LIMIT EXCEEDED IN 1.2 ms", font=font, font_size=23, color=BRAND["warning"], weight=BOLD).shift(DOWN * 1.5)
        for m in (r1, r2, r3):
            fit_in_safe_zone(m)
        self.play(Write(r1), run_time=0.8)
        self.play(Write(r2), run_time=0.9)
        self.play(FadeIn(r3), run_time=0.6)
        self.wait(2.2)
        assert_in_safe_zone(self)


def _labeled_bar(label: str, value: str, frac: float, color: str, y: float, font: str) -> VGroup:
    bar = GaugeBar(width=5.4, height=0.46, initial_fraction=frac).move_to([0.2, y, 0])
    bar.fill.set_fill(color, opacity=0.95)
    t_lbl = Text(label, font=font, font_size=20, color=BRAND["text_primary"], weight=BOLD).next_to(bar, LEFT, buff=0.35)
    t_val = Text(value, font=font, font_size=22, color=color, weight=BOLD).next_to(bar, RIGHT, buff=0.35)
    grp = VGroup(t_lbl, bar, t_val).move_to([0, y, 0])
    fit_in_safe_zone(grp)
    return grp


class BladeTemperingProof(Scene):
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("STEEL TEMPERING FAILURE @ MACH 3+", font=font, font_size=32, color=BRAND["danger"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)
        b1 = _labeled_bar("MARTENSITE LIMIT", "727 °C", 0.65, BRAND["warning"], 0.9, font)
        b2 = _labeled_bar("MACH 3 EDGE HEAT", "1,040 °C", 1.0, BRAND["danger"], -0.4, font)
        b3 = Text("EDGE HARDNESS DROPS FROM 62 HRC TO ANNEALED PUTTY", font=font, font_size=23, color=BRAND["accent"], weight=BOLD).shift(DOWN * 1.9)
        fit_in_safe_zone(b3)
        self.play(FadeIn(b1), run_time=0.7)
        self.play(FadeIn(b2), run_time=0.7)
        self.play(Write(b3), run_time=0.8)
        self.wait(2.2)
        assert_in_safe_zone(self)


class AlveoliBarotraumaProof(Scene):
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("TOTAL CONCENTRATION BREATHING VS RAM AIR", font=font, font_size=30, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)
        b1 = _labeled_bar("ALVEOLI RUPTURE", "15 kPa", 0.22, BRAND["warning"], 0.9, font)
        b2 = _labeled_bar("MACH 1 RAM-AIR", "72.1 kPa", 1.0, BRAND["danger"], -0.4, font)
        b3 = Text("4.8× LUNG BAROTRAUMA THRESHOLD ON INHALE", font=font, font_size=24, color=BRAND["danger"], weight=BOLD).shift(DOWN * 1.9)
        fit_in_safe_zone(b3)
        self.play(FadeIn(b1), run_time=0.7)
        self.play(FadeIn(b2), run_time=0.7)
        self.play(Write(b3), run_time=0.8)
        self.wait(2.2)
        assert_in_safe_zone(self)


class VO2PowerDeficitProof(Scene):
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("AEROBIC OXYGEN DEMAND @ 6.05 GW", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)
        e1 = Text("1 LITER O2  =  20.9 kJ METABOLIC ENERGY", font=font, font_size=26, color=BRAND["text_primary"], weight=BOLD).shift(UP * 1.1)
        e2 = Text("6.05 GW  =  289,000 LITERS AIR / SECOND", font=font, font_size=28, color=BRAND["danger"], weight=BOLD).shift(UP * 0.0)
        e3 = Text("1 OLYMPIC SWIMMING POOL EVERY 8.6 SECONDS", font=font, font_size=25, color=BRAND["warning"], weight=BOLD).shift(DOWN * 1.2)
        for m in (e1, e2, e3):
            fit_in_safe_zone(m)
        self.play(Write(e1), run_time=0.8)
        self.play(Write(e2), run_time=0.8)
        self.play(FadeIn(e3), run_time=0.7)
        self.wait(2.2)
        assert_in_safe_zone(self)


class LauncherComparisonProof(Scene):
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("MAN-MADE LAUNCHERS VS ZENITSU", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)
        b1 = _labeled_bar("NAVY EMALS (100 m)", "70 m/s · 6 G", 0.25, BRAND["accent"], 1.1, font)
        b2 = _labeled_bar("NAVAL RAILGUN (32 MJ)", "2,500 m/s", 0.85, BRAND["warning"], -0.25, font)
        b3 = _labeled_bar("ZENITSU (0.10 m)", "343 m/s · 60k G", 1.0, BRAND["danger"], -1.6, font)
        self.play(FadeIn(b1), run_time=0.6)
        self.play(FadeIn(b2), run_time=0.6)
        self.play(FadeIn(b3), run_time=0.6)
        self.wait(2.4)
        assert_in_safe_zone(self)


class SubsystemScorecardProof(Scene):
    def construct(self):
        self.camera.background_color = BRAND["bg_canvas"]
        font = BRAND["font_name"]
        hdr = Text("FINAL SUBSYSTEM SURVIVAL SCORECARD", font=font, font_size=32, color=BRAND["accent"], weight=BOLD).to_edge(UP, buff=0.5)
        fit_in_safe_zone(hdr)
        self.play(Write(hdr), run_time=0.6)
        rows = [
            ("KINEMATICS (59,964 G)", "FATAL", BRAND["danger"], 1.45),
            ("THERMAL & SONIC BOOM", "FATAL", BRAND["danger"], 0.75),
            ("BONES & ACHILLES (35.3 MN)", "FATAL", BRAND["danger"], 0.05),
            ("NICHIRIN METALLURGY", "MELTS / SNAPS", BRAND["warning"], -0.65),
            ("RESPIRATION (BAROTRAUMA)", "FATAL", BRAND["danger"], -1.35),
            ("666 m MAGLEV RUNWAY", "SURVIVABLE", "#22C55E", -2.05),
        ]
        mobs = []
        for k, v, col, y in rows:
            tk = Text(k, font=font, font_size=22, color=BRAND["text_primary"]).move_to([-2.4, y, 0])
            tv = Text(v, font=font, font_size=22, color=col, weight=BOLD).move_to([3.2, y, 0])
            fit_in_safe_zone(tk)
            fit_in_safe_zone(tv)
            mobs.append(VGroup(tk, tv))
        self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.15) for m in mobs], lag_ratio=0.18), run_time=2.2)
        self.wait(2.2)
        assert_in_safe_zone(self)
