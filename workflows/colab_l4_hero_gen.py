"""
Colab L4 Sharded Silent-Video Generator for YouTube Infotainment Assets
- Deterministic seeding via torch.Generator("cuda").manual_seed(seed)
- Supports both I2V (when source_still is provided) and T2V (when source_still is None)
- Uses a Shared Google Drive folder (--assets-dir) so colabA and colabB read the exact same stills
- Trims & standardizes output via FFmpeg (yuv420p, libx264, crf 18, silent -an) to exact duration_sec
- Idempotent resume via atomic .done.json SHA-256 markers
"""

import argparse
import gc
import hashlib
import json
import os
import subprocess
from pathlib import Path


CACHE_DIR = Path("/content/drive/MyDrive/yt_models")
DEFAULT_MODEL_ID = "Lightricks/LTX-Video-0.9.5"


def check_gpu() -> str:
    res = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
        capture_output=True,
        text=True,
    )
    info = res.stdout.strip() or "No GPU detected"
    print(f"[GPU] {info}")
    return info


def setup_cache() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    os.environ["HF_HOME"] = str(CACHE_DIR / "huggingface")
    os.environ["TORCH_HOME"] = str(CACHE_DIR / "torch")
    print(f"[CACHE] Hugging Face cache set to {os.environ['HF_HOME']}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_pipeline(model_id: str, is_i2v: bool):
    import torch
    from diffusers import LTXImageToVideoPipeline, LTXPipeline

    cls = LTXImageToVideoPipeline if is_i2v else LTXPipeline
    pipe = cls.from_pretrained(model_id, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_tiling()
    return pipe


def compute_ltx_frames(duration_sec: float, fps: int = 24) -> int:
    """LTX requires 8k + 1 frame counts; round up so FFmpeg can trim to exact duration_sec."""
    raw = max(9, int(round(duration_sec * fps)))
    return ((raw - 1 + 7) // 8) * 8 + 1


def standardize_clip(raw_mp4: Path, final_mp4: Path, duration_sec: float, fps: int = 24) -> None:
    """Trim to exact duration_sec and encode to yuv420p H.264 (silent) to match zero-render segments."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_mp4),
        "-t", f"{duration_sec:.3f}",
        "-r", str(fps),
        "-c:v", "libx264",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-an",
        str(final_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg standardize failed: {res.stderr}")


def run_sharded_hero_jobs(
    manifest_path: Path,
    worker: str,
    out_dir: Path,
    assets_dir: Path,
    model_id: str,
) -> None:
    """Execute only hero_video shots assigned to `worker` (colabA or colabB), skipping completed ones."""
    import torch
    from diffusers.utils import export_to_video, load_image

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    my_shots = [
        s for s in manifest["shots"]
        if s.get("type") == "hero_video" and s.get("worker") == worker
    ]
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"[{worker}] Assigned {len(my_shots)} hero shots -> {out_dir}")

    i2v_pipe = None
    t2v_pipe = None

    for shot in my_shots:
        sid = shot["shot_id"]
        seed = int(shot["seed"])
        duration_sec = float(shot.get("duration_sec", 5.0))
        width = int(shot.get("width", 1280))
        height = int(shot.get("height", 704))
        num_frames = compute_ltx_frames(duration_sec, fps=24)

        mp4_path = out_dir / f"{sid}_{worker}_s{seed}.mp4"
        raw_path = out_dir / f"{sid}_{worker}_raw.mp4"
        done_path = out_dir / f"{sid}.done.json"

        if mp4_path.exists() and done_path.exists():
            print(f"[{worker}] Skipping {sid} (already completed)")
            continue

        source_still = shot.get("source_still")
        generator = torch.Generator(device="cuda").manual_seed(seed)

        common_kwargs = {
            "prompt": shot["prompt"],
            "negative_prompt": shot.get(
                "negative_prompt",
                "worst quality, inconsistent motion, blurry, jittery, distorted, watermark, text",
            ),
            "width": width,
            "height": height,
            "num_frames": num_frames,
            "num_inference_steps": 30,
            "generator": generator,
        }

        if source_still:
            still_file = assets_dir / source_still
            if not still_file.exists():
                raise FileNotFoundError(f"[{worker}] Missing source_still: {still_file}")
            if i2v_pipe is None:
                i2v_pipe = load_pipeline(model_id, is_i2v=True)
            frames = i2v_pipe(image=load_image(str(still_file)), **common_kwargs).frames[0]
        else:
            if t2v_pipe is None:
                t2v_pipe = load_pipeline(model_id, is_i2v=False)
            frames = t2v_pipe(**common_kwargs).frames[0]

        export_to_video(frames, str(raw_path), fps=24)
        standardize_clip(raw_path, mp4_path, duration_sec=duration_sec, fps=24)
        raw_path.unlink(missing_ok=True)

        done_meta = {
            "shot_id": sid,
            "worker": worker,
            "seed": seed,
            "model_id": model_id,
            "duration_sec": duration_sec,
            "sha256": sha256_file(mp4_path),
        }
        done_path.write_text(json.dumps(done_meta, indent=2), encoding="utf-8")
        print(f"[{worker}] Completed {sid} -> {mp4_path.name}")

        gc.collect()
        torch.cuda.empty_cache()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run sharded Colab L4 silent hero video jobs.")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--worker", required=True, choices=["colabA", "colabB"])
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--assets-dir", required=True, type=Path, help="Shared Drive folder containing stills/")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help="Hugging Face LTX model ID")
    args = parser.parse_args()

    check_gpu()
    setup_cache()
    run_sharded_hero_jobs(args.manifest, args.worker, args.out_dir, args.assets_dir, args.model_id)
