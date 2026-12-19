"""
Borderless Spatial Callouts + Pointer Lines (1920x1080 RGBA @ 24fps) — Hydrogen Screen-Zone Spec.
Zero dark HUD widget boxes! Clean drop-shadowed typography in the rule-of-thirds safe zone
with thin animated leader lines and bottom-center kinetic punchlines.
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


def play_spatial_callouts(
    scene: Scene,
    shot_id: str,
    target_pt: list[float],
    callouts: list[tuple[str, str, str]],
    accent: str,
) -> None:
    """
    Place borderless typography in the right third (x ~ +3.7) with a subtle dark shadow
    and a thin animated vector pointer line to the hero subject.
    """
    font = BRAND["font_name"]
    timings = load_phrase_timings(shot_id, [2.5] * len(callouts))

    # Subtle target dot + leader line toward upper-right third
    anchor_x = 3.55
    top_y = 2.55
    dot = Dot(point=target_pt, radius=0.07, color=accent)
    elbow = [anchor_x - 1.55, top_y - 0.15, 0]
    line = VGroup(
        Line(target_pt, elbow, color=accent, stroke_width=2.2),
        Line(elbow, [anchor_x - 0.95, top_y - 0.15, 0], color=accent, stroke_width=2.2),
    )

    scene.play(FadeIn(dot, scale=1.4), Create(line), run_time=0.35)

    step = 1.05
    for idx, (k, v, col) in enumerate(callouts):
        y = top_y - idx * step
        k_txt = Text(k, font=font, font_size=16, color=BRAND["text_muted"])
        v_txt = Text(v, font=font, font_size=28, color=col, weight=BOLD)
        if k_txt.width > 4.2:
            k_txt.scale_to_fit_width(4.2)
        if v_txt.width > 4.2:
            v_txt.scale_to_fit_width(4.2)

        # Clean shadow behind borderless text for 100% legibility over bright/dark footage
        k_sh = k_txt.copy().set_color("#000000").set_opacity(0.75).shift(RIGHT * 0.03 + DOWN * 0.03)
        v_sh = v_txt.copy().set_color("#000000").set_opacity(0.80).shift(RIGHT * 0.04 + DOWN * 0.04)

        k_grp = VGroup(k_sh, k_txt).move_to([anchor_x, y + 0.18, 0]).align_to([anchor_x - 0.85, 0, 0], LEFT)
        v_grp = VGroup(v_sh, v_txt).move_to([anchor_x, y - 0.18, 0]).align_to([anchor_x - 0.85, 0, 0], LEFT)

        dur = timings[idx] if idx < len(timings) else 2.5
        anim_t = min(0.32, max(0.18, dur * 0.22))
        wait_t = max(0.0, dur - (0.35 if idx == 0 else 0.0) - anim_t)
        scene.play(FadeIn(k_grp, shift=UP * 0.06), FadeIn(v_grp, shift=UP * 0.06), run_time=anim_t)
        if wait_t > 0:
            scene.wait(wait_t)


class HookRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s1_hook", [0.3, -0.2, 0],
            [
                ("ANIME FACT CHECK", "767 MPH IN 10 CM", BRAND["accent"]),
                ("SURVIVAL VERDICT", "SURVIVABLE?", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class SkinBurnRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s1_skinburn", [-1.2, 0.4, 0],
            [
                ("AIR COMPRESSION", "SKIN -> PLASMA", BRAND["danger"]),
                ("PEAK G-LOAD", "59,964 Gs", BRAND["danger"]),
                ("CNT NANOSUIT?", "STILL FATAL", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class RevealRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s1b_reveal", [-0.6, -0.4, 0],
            [
                ("TECHNIQUE", "THUNDERCLAP & FLASH", BRAND["warning"]),
                ("VELOCITY", "343 m/s (MACH 1)", BRAND["accent"]),
                ("STROKE", "0.10 m CROUCH", BRAND["text_primary"]),
                ("VERDICT", "PHYSICALLY IMPOSSIBLE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )


class CraterRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s4_crater", [0.0, -1.0, 0],
            [
                ("PEAK THRUST", "35.29 MN", BRAND["text_primary"]),
                ("SHOE AREA", "0.04 m²", BRAND["accent"]),
                ("FLOOR PRESSURE", "882 MPa", BRAND["danger"]),
                ("ASPHALT LIMIT", "44× FAILURE", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class ExosuitRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s5_exosuit", [0.0, 0.6, 0],
            [
                ("CNT EXOSUIT", "63 GPa [PASS]", "#22C55E"),
                ("ORGANS @ 60k G", "59,964 G [FAIL]", BRAND["danger"]),
                ("FAILURE MODE", "G-LOAD LIQUEFACTION", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class VerdictRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s7_verdict", [-0.4, 0.2, 0],
            [
                ("STROKE POWER", "6.05 GIGAWATTS", BRAND["warning"]),
                ("SLEEPING BUFF", "LITERAL NAP = OP", "#22C55E"),
                ("STAPP RAIL", "129.8 METERS", BRAND["accent"]),
                ("CLASSIFICATION", "BIO-ROCKET ENGINE", BRAND["danger"]),
            ],
            BRAND["warning"],
        )


class BridgeRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s8_bridge", [-0.3, 0.3, 0],
            [
                ("NEXT AUDIT", "GOJO'S INFINITY", BRAND["accent"]),
                ("MATH MODEL", "lim (d -> 0)", BRAND["text_primary"]),
                ("PARADOX", "ACHILLES & TORTOISE", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class StappPilotRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s2a_stapp_pilots", [-1.5, 0.1, 0],
            [
                ("JOHN STAPP RECORD", "46.2 G (ROCKET SLED)", BRAND["accent"]),
                ("FIGHTER PILOT LIMIT", "9.0 G (BLACKOUT)", BRAND["warning"]),
                ("ZENITSU OUTPUT", "59,964 G (1,298x)", BRAND["danger"]),
            ],
            BRAND["accent"],
        )


class ThermalRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s2b_thermal_burn", [-0.8, 0.2, 0],
            [
                ("MACH 1 STAGNATION", "72.1 kPa (86 C)", BRAND["warning"]),
                ("MACH 3+ SIXFOLD", ">1,000 C PLASMA", BRAND["danger"]),
                ("HAORI & SKIN", "INSTANT IGNITION", BRAND["danger"]),
            ],
            BRAND["danger"],
        )


class TatamiBoomRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s2c_tatami_boom", [0.0, -0.3, 0],
            [
                ("WOODEN WALLS", "SHOCKWAVE REFLECTION", BRAND["warning"]),
                ("OVERPRESSURE", ">100 kPa BLAST", BRAND["danger"]),
            ],
            BRAND["danger"],
        )


class ForceImpactRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s3_force_impact", [0.0, -0.6, 0],
            [
                ("PEAK LEG THRUST", "35.29 MEGANEWTONS", BRAND["danger"]),
                ("HUMAN LIMIT", "6,246x EXCEEDED", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class HooverDamRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s4b_hoover_dam", [-0.2, -0.4, 0],
            [
                ("STROKE ENERGY", "3.53 MEGAJOULES", BRAND["accent"]),
                ("HOOVER DAM", "2.08 GW CAPACITY", BRAND["text_primary"]),
                ("CALF OUTPUT", "6.05 GW (3x DAMS)", BRAND["warning"]),
            ],
            BRAND["warning"],
        )


class LaunchRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s6_rail_runway", [-0.4, -0.2, 0],
            [
                ("STAPP SAFE (46.2G)", "129.8 m MAGLEV RAIL", BRAND["accent"]),
                ("PILOT SAFE (9G)", "666 m RUNWAY", BRAND["warning"]),
            ],
            BRAND["accent"],
        )


class NichirinBladeHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s9_nichirin_heat", [-0.5, 0.1, 0],
            [
                ("STEEL TEMPER LIMIT", "727 C AUSTENITE", BRAND["warning"]),
                ("MACH 3 EDGE HEAT", "1,040 C (SOFTENS)", BRAND["danger"]),
                ("SPARK SHOWER", "TRIBO-OXIDATION", BRAND["accent"]),
            ],
            BRAND["danger"],
        )


class KatanaShearHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s9_katana_shear", [-0.2, 0.0, 0],
            [
                ("0.5 DEG WRIST TILT", "10.8 kN LATERAL SHEAR", BRAND["danger"]),
                ("BLADE INTEGRITY", "SNAPS IN 1.2 ms", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class RamAirLungsHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s10_ram_air_lungs", [-0.6, 0.1, 0],
            [
                ("ALVEOLI LIMIT", "15 kPa MAX", BRAND["warning"]),
                ("MACH 1 RAM-AIR", "72.1 kPa (4.8x)", BRAND["danger"]),
                ("INHALATION", "INSTANT BAROTRAUMA", BRAND["danger"]),
            ],
            BRAND["danger"],
        )


class OlympicPoolHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s10_olympic_pool", [0.0, -0.2, 0],
            [
                ("PEAK POWER", "6.05 GIGAWATTS", BRAND["accent"]),
                ("AIR REQUIRED", "289,000 L / SECOND", BRAND["warning"]),
                ("METABOLISM", "100% ANAEROBIC", "#22C55E"),
            ],
            BRAND["accent"],
        )


class EmalsCarrierHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s11_emals_carrier", [-0.5, 0.0, 0],
            [
                ("NAVY EMALS", "70 m/s OVER 100 m", BRAND["accent"]),
                ("PEAK ACCEL", "4 TO 6 Gs (SAFE)", "#22C55E"),
            ],
            BRAND["accent"],
        )


class NavalRailgunHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s11_naval_railgun", [-0.4, 0.1, 0],
            [
                ("MUZZLE ENERGY", "32 MJ (MACH 7)", BRAND["warning"]),
                ("ZENITSU CALF", "3.53 MJ IN 0.58 ms", BRAND["danger"]),
                ("RAIL EROSION", "MELTS AFTER ~10 SHOTS", BRAND["accent"]),
            ],
            BRAND["warning"],
        )


class SmoothieRailHUD(Scene):
    def construct(self):
        # Zenitsu's signature Nichirin katana: white handle + yellow diamonds, gold flower guard, black blade + yellow lightning stripe
        sx, sy = -0.90, 1.55
        handle = Rectangle(width=0.14, height=0.62, color="#E2E8F0", fill_color="#F8FAFC", fill_opacity=1.0, stroke_width=2).move_to([sx, sy + 1.25, 0])
        diamonds = VGroup(*[
            Square(side_length=0.075, color="#F59E0B", fill_color="#FACC15", fill_opacity=1.0, stroke_width=1)
            .rotate(PI / 4).move_to([sx, sy + 1.03 + i * 0.14, 0])
            for i in range(4)
        ])
        cap = RoundedRectangle(width=0.16, height=0.07, corner_radius=0.02, color="#F59E0B", fill_color="#FACC15", fill_opacity=1.0).move_to([sx, sy + 1.58, 0])
        tsuba = VGroup(
            Circle(radius=0.16, color="#F59E0B", fill_color="#FBBF24", fill_opacity=1.0, stroke_width=2),
            Circle(radius=0.12, color="#FDE047", fill_color="#F59E0B", fill_opacity=1.0, stroke_width=1).shift(LEFT * 0.12),
            Circle(radius=0.12, color="#FDE047", fill_color="#F59E0B", fill_opacity=1.0, stroke_width=1).shift(RIGHT * 0.12),
        ).move_to([sx, sy + 0.90, 0])
        blade = Polygon(
            [sx - 0.055, sy + 0.86, 0], [sx + 0.055, sy + 0.86, 0],
            [sx + 0.045, sy - 0.85, 0], [sx, sy - 1.12, 0], [sx - 0.055, sy - 0.85, 0],
            color="#CBD5E1", fill_color="#0F172A", fill_opacity=0.98, stroke_width=2.5
        )
        lightning = VMobject(color="#FACC15", stroke_width=3.5)
        lightning.set_points_as_corners([
            [sx, sy + 0.80, 0], [sx - 0.03, sy + 0.45, 0], [sx + 0.03, sy + 0.15, 0],
            [sx - 0.03, sy - 0.20, 0], [sx + 0.03, sy - 0.55, 0], [sx, sy - 0.92, 0]
        ])
        sword = VGroup(blade, lightning, tsuba, handle, diamonds, cap)
        self.play(FadeIn(sword, shift=DOWN * 0.35), run_time=0.45)

        play_spatial_callouts(
            self, "s3b_human_smoothie", [sx, sy - 1.25, 0],
            [
                ("STRUCTURAL LOAD", "6,246x HUMAN LIMIT", BRAND["danger"]),
                ("INTERNAL STATE", "HUMAN SMOOTHIE", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class CityShockwaveRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s10_city_shockwave", [0.0, 0.2, 0],
            [
                ("MACH 1 STREET BLAST", "72.1 TO 600 kPa", BRAND["danger"]),
                ("URBAN IMPACT", "SHATTERS ALL GLASS", BRAND["warning"]),
            ],
            BRAND["danger"],
        )


class TameshigiriRailHUD(Scene):
    def construct(self):
        play_spatial_callouts(
            self, "s9_katana_tameshigiri", [-1.8, -0.3, 0],
            [
                ("DESIGN PURPOSE", "SLICE BAMBOO @ 30 m/s", "#22C55E"),
                ("ANIME CLAIM", "SURVIVE MACH 3+", BRAND["danger"]),
            ],
            BRAND["accent"],
        )
