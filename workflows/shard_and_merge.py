#!/usr/bin/env python3
"""
Deterministic Sharding & Pre-Flight Merge for 2-Account Colab L4 Generation.

Usage:
  # 1. Shard prompts.json into manifest.json (colabA = even hero shots, colabB = odd hero shots)
  python workflows/shard_and_merge.py shard --prompts ep/prompts.json --manifest ep/manifest.json

  # 2. Merge & verify out_A/ + out_B/ into ep/clips/ before running stitch_video.py
  python workflows/shard_and_merge.py merge --manifest ep/manifest.json --out-a ep/out_A --out-b ep/out_B --clips-dir ep/clips
"""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path, PurePosixPath


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video(path: Path) -> dict:
    """Verify valid video stream via ffprobe and return width, height, nb_frames, codec."""
    res = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,nb_frames",
            "-of", "json",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {res.stderr}")
    streams = json.loads(res.stdout or "{}").get("streams", [])
    if not streams:
        raise RuntimeError(f"No video stream found in {path}")
    return streams[0]


def normalize_posix_relpath(raw_path: str | None) -> str | None:
    if not raw_path:
        return None
    return PurePosixPath(raw_path.replace("\\", "/")).as_posix()


def cmd_shard(prompts_path: Path, manifest_path: Path) -> None:
    data = json.loads(prompts_path.read_text(encoding="utf-8"))
    raw_shots = data if isinstance(data, list) else data.get("shots", [])
    if not raw_shots:
        raise ValueError(f"No shots found in {prompts_path}")

    manifest_shots = []
    hero_idx = 0
    for idx, shot in enumerate(raw_shots, start=1):
        shot_id = f"shot_{idx:03d}"
        shot_type = shot.get("type", "hero_video")
        worker = None
        if shot_type == "hero_video":
            worker = "colabA" if (hero_idx % 2 == 0) else "colabB"
            hero_idx += 1

        manifest_shots.append({
            "shot_id": shot_id,
            "type": shot_type,
            "worker": worker,
            "seed": int(shot.get("seed", 4200 + idx)),
            "duration_sec": float(shot.get("duration_sec", 5.0)),
            "width": int(shot.get("width", 1280)),
            "height": int(shot.get("height", 704)),
            "prompt": shot.get("prompt") or shot.get("visual_action", ""),
            "negative_prompt": shot.get(
                "negative_prompt",
                "worst quality, inconsistent motion, blurry, jittery, distorted, watermark, text",
            ),
            "source_still": normalize_posix_relpath(shot.get("source_still")),
            "sfx_path": normalize_posix_relpath(shot.get("sfx_path")),
            "peak_offset_ms": shot.get("peak_offset_ms"),
            "audio_path": normalize_posix_relpath(shot.get("audio_path")),
        })

    manifest = {"total_shots": len(manifest_shots), "hero_shots": hero_idx, "shots": manifest_shots}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    a_count = sum(1 for s in manifest_shots if s["worker"] == "colabA")
    b_count = sum(1 for s in manifest_shots if s["worker"] == "colabB")
    print(f"[SHARD] Wrote {manifest_path}: {hero_idx} hero shots -> colabA={a_count}, colabB={b_count}")


def cmd_merge(manifest_path: Path, out_a: Path, out_b: Path, clips_dir: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    hero_shots = [s for s in manifest["shots"] if s["type"] == "hero_video"]
    clips_dir.mkdir(parents=True, exist_ok=True)

    missing = []
    duplicates = []
    verified = []

    for shot in hero_shots:
        sid = shot["shot_id"]
        expected_dir = out_a if shot["worker"] == "colabA" else out_b
        other_dir = out_b if shot["worker"] == "colabA" else out_a

        matches = list(expected_dir.glob(f"{sid}_*.mp4"))
        stray = list(other_dir.glob(f"{sid}_*.mp4")) if other_dir.exists() else []
        if stray:
            duplicates.append(f"{sid} found in wrong worker dir {other_dir}")
        if len(matches) > 1:
            duplicates.append(f"{sid} has {len(matches)} files in {expected_dir}")
        if not matches:
            missing.append(f"{sid} ({shot['worker']})")
            continue

        mp4_path = matches[0]
        done_path = expected_dir / f"{sid}.done.json"
        if not done_path.exists():
            missing.append(f"{sid}.done.json ({shot['worker']})")
            continue

        meta = json.loads(done_path.read_text(encoding="utf-8"))
        actual_hash = sha256_file(mp4_path)
        if meta.get("sha256") != actual_hash:
            raise RuntimeError(f"Checksum mismatch on {mp4_path}: expected {meta.get('sha256')}, got {actual_hash}")

        stream = probe_video(mp4_path)
        if stream.get("width") != shot["width"] or stream.get("height") != shot["height"]:
            raise RuntimeError(
                f"Resolution mismatch on {mp4_path}: expected {shot['width']}x{shot['height']}, "
                f"got {stream.get('width')}x{stream.get('height')}"
            )

        dest = clips_dir / f"{sid}.mp4"
        shutil.copy2(mp4_path, dest)
        verified.append(dest)

    if duplicates or missing:
        raise RuntimeError(f"Merge failed! Missing={missing}, Duplicates={duplicates}")

    print(f"[MERGE] Verified (SHA-256 + ffprobe) & copied {len(verified)} hero clips into {clips_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Shard and merge 2-account Colab L4 video jobs.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_shard = sub.add_parser("shard")
    p_shard.add_argument("--prompts", required=True, type=Path)
    p_shard.add_argument("--manifest", required=True, type=Path)

    p_merge = sub.add_parser("merge")
    p_merge.add_argument("--manifest", required=True, type=Path)
    p_merge.add_argument("--out-a", required=True, type=Path)
    p_merge.add_argument("--out-b", required=True, type=Path)
    p_merge.add_argument("--clips-dir", required=True, type=Path)

    args = parser.parse_args()
    if args.cmd == "shard":
        cmd_shard(args.prompts, args.manifest)
    else:
        cmd_merge(args.manifest, args.out_a, args.out_b, args.clips_dir)


if __name__ == "__main__":
    main()
