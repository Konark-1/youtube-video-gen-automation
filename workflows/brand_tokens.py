"""
Shared Brand Tokens & Manim Layout Guardrails for youtube-video-gen-automation.
Enforces visual consistency between Manim CE and FFmpeg PiP HUDs,
and prevents clipping/misalignment via safe-zone assertions and GaugeBar.
"""

BRAND = {
    "font_name": "Bahnschrift",
    "font_file_win": "C\\:/Windows/Fonts/bahnschrift.ttf",
    "bg_canvas": "#0B0F17",
    "surface": "#131A26",
    "border": "#263244",
    "text_primary": "#F1F5F9",
    "text_muted": "#94A3B8",
    "accent": "#38BDF8",
    "warning": "#F59E0B",
    "danger": "#EF4444",
}

SAFE_X = 6.4
SAFE_Y = 3.4


def fit_in_safe_zone(mob, max_w: float = SAFE_X * 2, max_h: float = SAFE_Y * 2):
    """Scale down mobject if it exceeds safe bounds, then clamp inside [-SAFE_X, SAFE_X] x [-SAFE_Y, SAFE_Y]."""
    from manim import RIGHT, UP

    if mob.width > max_w:
        mob.scale_to_fit_width(max_w)
    if mob.height > max_h:
        mob.scale_to_fit_height(max_h)

    dx = 0.0
    if mob.get_right()[0] > SAFE_X:
        dx = SAFE_X - mob.get_right()[0]
    elif mob.get_left()[0] < -SAFE_X:
        dx = -SAFE_X - mob.get_left()[0]

    dy = 0.0
    if mob.get_top()[1] > SAFE_Y:
        dy = SAFE_Y - mob.get_top()[1]
    elif mob.get_bottom()[1] < -SAFE_Y:
        dy = -SAFE_Y - mob.get_bottom()[1]

    if dx or dy:
        mob.shift(RIGHT * dx + UP * dy)
    return mob


def assert_in_safe_zone(scene, x_limit: float = 6.5, y_limit: float = 3.5) -> None:
    """Fail fast if any visible mobject extends outside safe-zone bounds."""
    violations = []
    for mob in scene.mobjects:
        for leaf in mob.family_members_with_points():
            if leaf.width == 0 and leaf.height == 0:
                continue
            left, right = leaf.get_left()[0], leaf.get_right()[0]
            bottom, top = leaf.get_bottom()[1], leaf.get_top()[1]
            if left < -x_limit or right > x_limit or bottom < -y_limit or top > y_limit:
                violations.append(
                    f"{type(leaf).__name__} out of bounds: x=[{left:.2f}, {right:.2f}], y=[{bottom:.2f}, {top:.2f}]"
                )
    if violations:
        raise ValueError("Safe-zone bounds check failed:\n  " + "\n  ".join(violations))
