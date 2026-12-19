"""
Automated Pre-Flight QA Gate (Hydrogen Audit Rules) for all episodes (ep-01..ep-20).
Fails fast before rendering if any Content-ID, YPP Reused Content, Visual-Sync, or Yellow-Icon rule is violated.
"""

import json
import subprocess
from pathlib import Path


def probe_media(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-show_entries", "stream=codec_type", "-of", "json", str(path)],
        text=True,
    )
    data = json.loads(out)
    streams = data.get("streams", [])
    return {
        "duration": float(data.get("format", {}).get("duration", 0.0)),
        "has_audio": any(s.get("codec_type") == "audio" for s in streams),
    }


def run_preflight(shots: list[dict], durations: list[float], max_anime_cut_sec: float = 3.5, max_anime_ratio: float = 0.35) -> None:
    total_dur = sum(durations)
    anime_motion_dur = 0.0
    t_cursor = 0.0
    seen_viewports: set[str] = set()
    seen_phrases: set[str] = set()

    for shot, dur in zip(shots, durations):
        for phrase, *_ in shot.get("phrases", []):
            norm = " ".join(phrase.lower().split())
            if norm:
                assert norm not in seen_phrases, f"[QA FAIL] Duplicate spoken line in '{shot['id']}': {phrase}"
                seen_phrases.add(norm)
        # 1. Visual-to-Script Semantic Lock
        t_tags = set(shot.get("topic_tags", []))
        v_tags = set(shot.get("visual_tags", []))
        assert t_tags and not t_tags.isdisjoint(v_tags), (
            f"[QA FAIL] Visual mismatch on '{shot['id']}': topic_tags={t_tags} vs visual_tags={v_tags}"
        )

        # 2. Yellow-Icon First-30s Gore Guard
        if t_cursor < 30.0:
            assert not shot.get("has_gore", False), f"[QA FAIL] Gore/blood flagged in first 30s on '{shot['id']}'"

        # 3. Anti-PPT & Zero-Freeze Guards
        if shot.get("viewport") is None and "chapter" not in t_tags:
            assert dur <= 6.2, (
                f"[QA FAIL] Anti-PPT violation on '{shot['id']}': plain Manim screen {dur:.2f}s > 6.2s cap (cut to reference visual + transparent HUD)"
            )
        elif shot.get("viewport") is not None:
            vp = Path(shot["viewport"])
            assert vp.exists(), f"[QA FAIL] Missing viewport asset: {vp}"
            vp_key = str(vp.resolve()).lower()
            assert vp_key not in seen_viewports, (
                f"[QA FAIL] Duplicate visual asset reused on '{shot['id']}': {vp.name} (every shot must use a unique visual)"
            )
            seen_viewports.add(vp_key)
            assert vp.name not in {"ai_mach1_burn.mp4", "ai_launch_rail.mp4"}, (
                f"[QA FAIL] Banned 2s looping AI clip used on '{shot['id']}': {vp.name}"
            )
            if vp.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                assert dur <= 16.0, (
                    f"[QA FAIL] Static image hold too long on '{shot['id']}': {dur:.2f}s > 16.0s cap (split into multiple visuals/clips)"
                )

        if shot.get("is_veo", False) or shot.get("is_anime_clip", False):
            vp = Path(shot["viewport"])
            info = probe_media(vp)
            assert dur <= info["duration"] * 1.15, (
                f"[QA FAIL] Video freeze risk on '{shot['id']}': VO {dur:.2f}s > 1.15x clip {info['duration']:.2f}s"
            )

        # 4. Anime Content-ID & Reused Content Guards
        if shot.get("is_anime_clip", False):
            vp = Path(shot["viewport"])
            info = probe_media(vp)
            assert not info["has_audio"], f"[QA FAIL] Anime clip has unstripped audio: {vp.name}"
            motion_sec = min(dur, float(shot.get("max_motion_sec", dur)))
            assert motion_sec <= max_anime_cut_sec, (
                f"[QA FAIL] Anime cut '{shot['id']}' sub-cut {motion_sec:.2f}s > {max_anime_cut_sec}s Content-ID cap"
            )
            anime_motion_dur += dur

        t_cursor += dur

    ratio = anime_motion_dur / max(total_dur, 0.01)
    assert ratio <= max_anime_ratio, (
        f"[QA FAIL] Total anime motion ratio {ratio:.1%} exceeds {max_anime_ratio:.0%} YPP Reused Content cap"
    )
    print(f"[QA PASS] Total={total_dur:.2f}s | AnimeMotion={anime_motion_dur:.2f}s ({ratio:.1%}) | SemanticLock=OK | Gore<30s=0 | AudioStripped=OK")
