from manim import *
import numpy as np

# Palette
BG_COLOR = "#070B12"
GRID_COLOR = "#132033"
SLATE_LIGHT = "#94A3B8"
SLATE_DARK = "#0E1624"
CYAN = "#00E5FF"
AMBER = "#FF9E00"
RED = "#FF2A4B"
WHITE_TEXT = "#F8FAFC"


class SubmarineEngineeringSample(MovingCameraScene):
    """
    17-second non-looping engineering visualization:
    "The 3mm Titanium Mistake That Almost Sunk a $2B Submarine"
    """

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # 0. Subtle Engineering Blueprint Grid
        # ------------------------------------------------------------------
        grid = NumberPlane(
            x_range=[-10, 10, 0.5],
            y_range=[-6, 6, 0.5],
            background_line_style={
                "stroke_color": GRID_COLOR,
                "stroke_width": 1,
                "stroke_opacity": 0.45,
            },
            axis_config={"stroke_opacity": 0},
        )
        self.add(grid)

        # ------------------------------------------------------------------
        # PHASE 1 (0.0s - 5.0s): Pressure Hull Assembly + Depth + Hydrostatic Arrows
        # ------------------------------------------------------------------
        hull_center = np.array([-1.4, -0.2, 0.0])
        outer_r = 2.25
        inner_r = 1.75
        mid_r = (outer_r + inner_r) / 2.0

        # Header tag (top-left)
        header_bg = RoundedRectangle(
            corner_radius=0.08,
            width=6.4,
            height=0.46,
            fill_color=SLATE_DARK,
            fill_opacity=0.9,
            stroke_color=CYAN,
            stroke_width=1.2,
        ).to_corner(UL, buff=0.35)
        header_text = Text(
            "PRESSURE HULL CROSS-SECTION  //  TI-6AL-4V",
            font="Consolas",
            font_size=18,
            color=CYAN,
        ).move_to(header_bg.get_center())
        header_group = VGroup(header_bg, header_text)

        # Concentric hull rings & structural stiffeners
        outer_ring = Circle(radius=outer_r, color=CYAN, stroke_width=3.5).move_to(hull_center)
        inner_ring = Circle(radius=inner_r, color=CYAN, stroke_width=2.5).move_to(hull_center)
        hull_annulus = Annulus(
            inner_radius=inner_r,
            outer_radius=outer_r,
            color=CYAN,
            fill_opacity=0.14,
            stroke_width=0,
        ).move_to(hull_center)

        # Internal ring-frame ribs (radial ticks inside hull wall)
        ribs = VGroup()
        for deg in range(0, 360, 30):
            rad = np.deg2rad(deg)
            p1 = hull_center + inner_r * np.array([np.cos(rad), np.sin(rad), 0])
            p2 = hull_center + outer_r * np.array([np.cos(rad), np.sin(rad), 0])
            ribs.add(Line(p1, p2, color=CYAN, stroke_width=1.2, stroke_opacity=0.45))

        # Inner compartment crosshairs
        cross_h = Line(
            hull_center + LEFT * (inner_r * 0.85),
            hull_center + RIGHT * (inner_r * 0.85),
            color=SLATE_LIGHT,
            stroke_width=1.0,
            stroke_opacity=0.25,
        )
        cross_v = Line(
            hull_center + DOWN * (inner_r * 0.85),
            hull_center + UP * (inner_r * 0.85),
            color=SLATE_LIGHT,
            stroke_width=1.0,
            stroke_opacity=0.25,
        )
        hull_label = Text(
            "OUTER DIA: 10.2 m\nWALL: 62 mm",
            font="Consolas",
            font_size=16,
            color=SLATE_LIGHT,
            line_spacing=1.2,
        ).move_to(hull_center + DOWN * 0.05)

        hull_group = VGroup(hull_annulus, outer_ring, inner_ring, ribs, cross_h, cross_v)

        # Depth Gauge (right side)
        gauge_x = 4.35
        gauge_top = 1.9
        gauge_bot = -2.1
        gauge_height = gauge_top - gauge_bot

        gauge_box = RoundedRectangle(
            corner_radius=0.12,
            width=3.6,
            height=5.2,
            fill_color=SLATE_DARK,
            fill_opacity=0.88,
            stroke_color="#1E293B",
            stroke_width=1.5,
        ).move_to([gauge_x, -0.1, 0])

        gauge_title = Text(
            "SEA DEPTH",
            font="Consolas",
            font_size=18,
            color=SLATE_LIGHT,
        ).move_to([gauge_x, 2.15, 0])

        bar_x = gauge_x - 1.15
        bar_bg = Rectangle(
            width=0.28,
            height=gauge_height - 0.5,
            fill_color="#09101D",
            fill_opacity=1.0,
            stroke_color=SLATE_LIGHT,
            stroke_width=1.0,
        ).move_to([bar_x, -0.25, 0])

        depth_tracker = ValueTracker(0.0)

        def get_depth_bar():
            frac = np.clip(depth_tracker.get_value() / 400.0, 0.01, 1.0)
            h = (gauge_height - 0.5) * frac
            col = interpolate_color(ManimColor(CYAN), ManimColor(AMBER), frac)
            bar = Rectangle(
                width=0.26,
                height=h,
                fill_color=col,
                fill_opacity=0.85,
                stroke_width=0,
            )
            bar.align_to(bar_bg, DOWN)
            bar.set_x(bar_x)
            return bar

        depth_bar = always_redraw(get_depth_bar)

        def get_depth_readout():
            d = depth_tracker.get_value()
            p_mpa = d * 0.01008  # ~10.08 kPa/m
            col = interpolate_color(ManimColor(CYAN), ManimColor(AMBER), np.clip(d / 400.0, 0, 1))
            t1 = Text(f"{int(round(d)):>3d} m", font="Consolas", font_size=34, color=col, weight=BOLD)
            t2 = Text(f"P = {p_mpa:.2f} MPa", font="Consolas", font_size=19, color=WHITE_TEXT)
            grp = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
            grp.move_to([gauge_x + 0.45, -0.1, 0])
            return grp

        depth_readout = always_redraw(get_depth_readout)

        # Hydrostatic inward arrows around hull
        arrow_angles = np.linspace(0, 2 * np.pi, 12, endpoint=False)

        def get_pressure_arrows():
            d = depth_tracker.get_value()
            frac = np.clip(d / 400.0, 0.02, 1.0)
            col = interpolate_color(ManimColor(CYAN), ManimColor(AMBER), frac)
            length = 0.25 + 0.85 * frac
            arrs = VGroup()
            for ang in arrow_angles:
                u = np.array([np.cos(ang), np.sin(ang), 0])
                tip = hull_center + (outer_r + 0.12) * u
                tail = tip + length * u
                arr = Arrow(
                    start=tail,
                    end=tip,
                    buff=0,
                    color=col,
                    stroke_width=3.0,
                    max_tip_length_to_length_ratio=0.28,
                )
                arrs.add(arr)
            return arrs

        pressure_arrows = always_redraw(get_pressure_arrows)

        # Animate Phase 1 (0 -> 5.0s)
        self.play(
            FadeIn(header_group, shift=DOWN * 0.2),
            Create(outer_ring),
            Create(inner_ring),
            FadeIn(hull_annulus),
            Create(ribs),
            run_time=1.3,
        )
        self.play(
            FadeIn(cross_h),
            FadeIn(cross_v),
            FadeIn(hull_label),
            FadeIn(gauge_box),
            FadeIn(gauge_title),
            FadeIn(bar_bg),
            run_time=0.7,
        )
        self.add(depth_bar, depth_readout, pressure_arrows)
        self.play(
            depth_tracker.animate.set_value(400.0),
            run_time=3.0,
            rate_func=smooth,
        )

        # ------------------------------------------------------------------
        # PHASE 2 (5.0s - 11.0s): Zoom into 3.0mm Weld Defect + Heatmap + Live Curve
        # ------------------------------------------------------------------
        defect_pos = hull_center + np.array([mid_r, 0.0, 0.0])  # Right-side hull wall (0 deg)

        # Draw 3.0 mm weld seam & defect notch at defect_pos
        weld_seam = Line(
            defect_pos + DOWN * 0.35,
            defect_pos + UP * 0.35,
            color=AMBER,
            stroke_width=2.5,
            stroke_opacity=0.6,
        )
        defect_notch = Polygon(
            defect_pos + np.array([-0.22, 0.04, 0]),
            defect_pos + np.array([0.08, 0.0, 0]),
            defect_pos + np.array([-0.22, -0.04, 0]),
            color=RED,
            fill_color=BG_COLOR,
            fill_opacity=1.0,
            stroke_width=2.2,
        )
        defect_tip = defect_pos + np.array([0.08, 0.0, 0])

        # Fade out global HUD that shouldn't clutter the zoomed view
        self.play(
            FadeOut(header_group),
            FadeOut(gauge_box),
            FadeOut(gauge_title),
            FadeOut(bar_bg),
            FadeOut(depth_bar),
            FadeOut(depth_readout),
            FadeOut(hull_label),
            FadeIn(weld_seam),
            FadeIn(defect_notch),
            run_time=0.6,
        )
        # Freeze pressure arrows at 400m and fade them cleanly during zoom
        self.remove(pressure_arrows)

        # Camera zooms into the weld defect on the left, leaving right side for live chart
        zoom_center = np.array([2.05, -0.2, 0.0])
        self.play(
            self.camera.frame.animate.scale(0.54).move_to(zoom_center),
            run_time=1.4,
            rate_func=smooth,
        )

        # Defect dimension callout (placed cleanly to the left/above the defect)
        dim_line = Line(
            defect_pos + np.array([-0.22, 0.16, 0]),
            defect_pos + np.array([0.08, 0.16, 0]),
            color=AMBER,
            stroke_width=1.8,
        )
        defect_tag = Text(
            "3.0 mm WELD DEFECT",
            font="Consolas",
            font_size=13,
            color=AMBER,
            weight=BOLD,
        ).next_to(defect_pos, UP, buff=0.62).shift(LEFT * 0.25)

        # Live Stress-vs-Depth Chart on the right side of the zoomed frame
        # Visible x: ~[-1.8, 5.9], y: ~[-2.35, 1.95]
        chart_origin = np.array([2.35, -1.45, 0.0])
        axes = Axes(
            x_range=[0, 500, 100],
            y_range=[0, 1000, 200],
            x_length=3.1,
            y_length=2.4,
            axis_config={
                "color": SLATE_LIGHT,
                "stroke_width": 1.6,
                "include_tip": False,
                "tick_size": 0.05,
            },
        ).shift(chart_origin - np.array([0, 0, 0]))
        # Align axes bottom-left to chart_origin
        axes.shift(chart_origin - axes.c2p(0, 0))

        x_lbl = Text("DEPTH (m)", font="Consolas", font_size=11, color=SLATE_LIGHT).next_to(
            axes.x_axis, DOWN, buff=0.14
        )
        y_lbl = Text("STRESS (MPa)", font="Consolas", font_size=11, color=SLATE_LIGHT).next_to(
            axes.y_axis, UP, buff=0.12
        ).shift(RIGHT * 0.35)

        # Yield limit dashed line at 880 MPa
        yield_y = axes.c2p(0, 880)[1]
        yield_line = DashedLine(
            [axes.c2p(0, 880)[0], yield_y, 0],
            [axes.c2p(500, 880)[0], yield_y, 0],
            color=RED,
            stroke_width=1.8,
            dash_length=0.08,
        )
        yield_label = Text(
            "YIELD LIMIT (880 MPa)",
            font="Consolas",
            font_size=10,
            color=RED,
            weight=BOLD,
        ).next_to(yield_line, UP, buff=0.06).align_to(yield_line, LEFT).shift(RIGHT * 0.12)

        chart_title = Text(
            "LOCAL STRESS CONCENTRATION",
            font="Consolas",
            font_size=13,
            color=WHITE_TEXT,
            weight=BOLD,
        ).move_to([3.85, 1.55, 0])

        self.play(
            Create(dim_line),
            FadeIn(defect_tag, shift=DOWN * 0.1),
            Create(axes),
            FadeIn(x_lbl),
            FadeIn(y_lbl),
            Create(yield_line),
            FadeIn(yield_label),
            FadeIn(chart_title),
            run_time=0.8,
        )

        # Stress-concentration heatmap rings + live curve plotting (0 -> 950 MPa)
        stress_progress = ValueTracker(0.0)

        def stress_func(depth_val):
            # Nonlinear stress concentration curve reaching 950 MPa at 450m
            return 950.0 * (depth_val / 450.0) ** 1.35

        def get_heatmap():
            p = stress_progress.get_value()  # 0 to 1 (maps depth 0..450m)
            rings = VGroup()
            if p <= 0.01:
                return rings
            radii = [0.55, 0.40, 0.26, 0.14]
            colors = [CYAN, AMBER, "#FF5500", RED]
            opacities = [0.22, 0.35, 0.50, 0.72]
            for r, col, op in zip(radii, colors, opacities):
                c = Circle(
                    radius=r * (0.35 + 0.65 * p),
                    color=col,
                    fill_color=col,
                    fill_opacity=op * p,
                    stroke_width=1.0,
                    stroke_opacity=0.6 * p,
                ).move_to(defect_tip)
                rings.add(c)
            return rings

        heatmap = always_redraw(get_heatmap)

        def get_stress_curve():
            p = stress_progress.get_value()
            max_d = max(5.0, 450.0 * p)
            curve = axes.plot(
                stress_func,
                x_range=[0, max_d],
                color=AMBER if p < 0.92 else RED,
                stroke_width=3.0,
            )
            return curve

        def get_stress_dot_and_val():
            p = stress_progress.get_value()
            d = 450.0 * p
            s = stress_func(d)
            pt = axes.c2p(d, s)
            col = RED if s >= 880 else AMBER
            dot = Dot(pt, radius=0.05, color=col)
            val = Text(
                f"{int(round(s))} MPa",
                font="Consolas",
                font_size=13,
                color=col,
                weight=BOLD,
            ).next_to(dot, UP, buff=0.14)
            return VGroup(dot, val)

        live_curve = always_redraw(get_stress_curve)
        live_dot = always_redraw(get_stress_dot_and_val)

        self.add(heatmap, live_curve, live_dot)
        self.play(
            stress_progress.animate.set_value(1.0),
            run_time=3.2,
            rate_func=linear,
        )

        # ------------------------------------------------------------------
        # PHASE 3 (11.0s - 17.0s): Crack Propagation + K_Ic Callout + Clean Transition
        # ------------------------------------------------------------------
        # Jagged crack path propagating outward through the titanium wall
        crack_pts = [
            defect_tip,
            defect_tip + np.array([0.05, 0.03, 0]),
            defect_tip + np.array([0.11, -0.02, 0]),
            defect_tip + np.array([0.17, 0.04, 0]),
            defect_tip + np.array([0.23, 0.01, 0]),
        ]
        crack_path = VMobject(color=RED, stroke_width=3.2)
        crack_path.set_points_as_corners(crack_pts)

        prop_arrow = Arrow(
            start=defect_tip + np.array([0.02, -0.14, 0]),
            end=defect_tip + np.array([0.26, -0.14, 0]),
            buff=0,
            color=RED,
            stroke_width=2.5,
            max_tip_length_to_length_ratio=0.35,
        )

        # Engineering callout banner at top-left of zoomed frame (cleanly above hull defect)
        callout_bg = RoundedRectangle(
            corner_radius=0.06,
            width=3.8,
            height=0.42,
            fill_color="#1A0910",
            fill_opacity=0.95,
            stroke_color=RED,
            stroke_width=1.6,
        ).move_to([0.25, 1.55, 0])
        callout_text = Text(
            "K_Ic FRACTURE TOUGHNESS EXCEEDED",
            font="Consolas",
            font_size=12,
            color=RED,
            weight=BOLD,
        ).move_to(callout_bg.get_center())
        callout_group = VGroup(callout_bg, callout_text)

        self.play(
            Create(crack_path, run_time=1.8),
            GrowArrow(prop_arrow, run_time=1.2),
            FadeIn(callout_group, shift=DOWN * 0.1, run_time=0.7),
        )

        # Hold briefly for readability, then clean non-looping fade to black
        self.wait(1.6)
        self.play(
            *[FadeOut(m) for m in self.mobjects],
            run_time=1.2,
        )
        self.wait(0.4)
