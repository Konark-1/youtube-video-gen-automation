"""
Canonical Blueprint Validator (MULTI_AGENT_ARCHITECTURE.md)
Enforces hard invariants BEFORE any subagent renders a frame:
  1. Duration floor: DRAFT >= 540.0s (16,200 f), LOCKED >= 492.0s (14,760 f / 8.2 min) @ 30 fps
  2. Contiguous timeline (zero gaps, zero overlaps, exact sum)
  3. Hard bans: allow_loop == allow_freeze == allow_tpad == False
  4. FAIR_USE_REF shots: <= 3.500s AND mute_source_audio == True
  5. Axis lock: consecutive shots sharing axis_lock_group preserve screen_direction
  6. Fallback sanity: fallback_engine != engine_owner
  7. Asset ID regex validation for reusable E:\\BlenderStudio\\asset_library\\
  8. Audio coverage: action shots declare >= 1 diegetic audio_event

Usage:
  python workflows/validate_blueprint.py path/to/episode_blueprint.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FPS = 30
MIN_LOCKED_FRAMES = 14760  # 492.0s = 8.2 min
MIN_DRAFT_FRAMES = 16200   # 540.0s = 9.0 min buffer
VALID_ENGINES = {"BLENDER_53", "FLOW_VIDEO", "THREE_R188", "HYPERFRAMES", "MANIM", "FAIR_USE_REF"}
VALID_DIRS = {"L_TO_R", "R_TO_L", "CENTER_PUSH", "STATIC_DIAGRAM"}
NEUTRAL_DIRS = {"CENTER_PUSH", "STATIC_DIAGRAM"}
ASSET_RE = re.compile(r"^(env|room|prop|char)\.[a-z0-9_]+\.[a-z0-9_]+\.[a-z0-9_]+\.v[0-9]{2}$")
ACTION_VERBS = re.compile(r"\b(gunshot|gunfire|gun|shoot|shot|fire|blast|explod\w*|slash\w*|katana|sword|clang|shatter\w*|break\w*|boom|sonic|crash\w*|impact\w*|punch\w*|slam\w*|railgun|laser|thunder\w*)\b", re.I)


def validate(bp: dict) -> list[str]:
    errors: list[str] = []
    mode = str(bp.get("mode", "DRAFT")).upper()
    shots = bp.get("shots", [])
    if not shots:
        return ["shots[] is empty"]

    total_frames = 0
    prev_end = 0
    last_axis_dir: dict[str, str] = {}

    for i, s in enumerate(shots):
        sid = s.get("shot_id", f"idx_{i}")
        sf = int(s.get("start_frame", -1))
        ef = int(s.get("end_frame", -1))
        dur_f = ef - sf
        if dur_f <= 0:
            errors.append(f"[{sid}] invalid frame span {sf}..{ef}")
            continue
        if sf != prev_end:
            errors.append(f"[{sid}] gap/overlap: expected start_frame={prev_end}, got {sf}")
        prev_end = ef
        total_frames += dur_f

        eng = s.get("engine_owner")
        fb = s.get("fallback_engine")
        if eng not in VALID_ENGINES:
            errors.append(f"[{sid}] invalid engine_owner: {eng}")
        if fb not in VALID_ENGINES or fb == eng:
            errors.append(f"[{sid}] fallback_engine ({fb}) must be valid and != engine_owner ({eng})")

        for ban in ("allow_loop", "allow_freeze", "allow_tpad"):
            if s.get(ban, False) is not False:
                errors.append(f"[{sid}] hard ban violated: {ban} must be false")

        if eng == "FAIR_USE_REF":
            dur_s = dur_f / FPS
            if dur_s > 3.500:
                errors.append(f"[{sid}] FAIR_USE_REF exceeds 3.5s ({dur_s:.2f}s)")
            if not s.get("mute_source_audio", False):
                errors.append(f"[{sid}] FAIR_USE_REF must set mute_source_audio=true")

        sd = s.get("screen_direction", "STATIC_DIAGRAM")
        if sd not in VALID_DIRS:
            errors.append(f"[{sid}] invalid screen_direction: {sd}")
        axis = s.get("axis_lock_group")
        if axis and sd not in NEUTRAL_DIRS:
            prev_sd = last_axis_dir.get(axis)
            if prev_sd and prev_sd != sd:
                errors.append(f"[{sid}] axis flip in '{axis}': {prev_sd} -> {sd}")
            last_axis_dir[axis] = sd
        elif sd in NEUTRAL_DIRS and axis:
            last_axis_dir.pop(axis, None)

        for aid in s.get("asset_ids", []):
            if not ASSET_RE.match(str(aid)):
                errors.append(f"[{sid}] invalid canonical asset_id: '{aid}'")

        desc = f"{s.get('action_summary', '')} {s.get('visual_prompt', '')}"
        if ACTION_VERBS.search(desc) and not s.get("audio_events"):
            errors.append(f"[{sid}] action shot has ZERO audio_events[] (silent action banned!)")

    min_f = MIN_LOCKED_FRAMES if mode == "LOCKED" else MIN_DRAFT_FRAMES
    if total_frames < min_f:
        errors.append(f"total_frames={total_frames} ({total_frames/FPS:.2f}s) < {mode} floor {min_f} ({min_f/FPS:.1f}s)")

    locked_total = bp.get("locked_total_frames")
    if locked_total is not None and int(locked_total) != total_frames:
        errors.append(f"locked_total_frames={locked_total} != sum(shots)={total_frames}")

    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python workflows/validate_blueprint.py <episode_blueprint.json>")
        return 2
    p = Path(sys.argv[1])
    bp = json.loads(p.read_text(encoding="utf-8-sig"))
    errs = validate(bp)
    total_f = sum(int(s["end_frame"]) - int(s["start_frame"]) for s in bp.get("shots", []))
    if errs:
        print(f"FAIL ({len(errs)} error(s)) | {total_f} frames ({total_f/FPS:.2f}s):")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"PASS | mode={bp.get('mode', 'DRAFT')} | shots={len(bp.get('shots', []))} | total={total_f} frames ({total_f/FPS:.2f}s / {total_f/FPS/60:.2f} min)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
