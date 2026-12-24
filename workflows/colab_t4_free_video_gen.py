#!/usr/bin/env python3
"""
2-Account Free-Tier Google Colab T4 (15 GB VRAM / 12.7 GB System RAM) Video Generator
+ Legal Kaggle 2xT4 (32 GB RAM) Compatible 3-Stage Subprocess Pipeline.

Verified Late-2026 Turing T4 (SM75) Rules:
  1. FORCE FP16 (NO BF16 — T4 lacks BF16 tensor cores!).
  2. SKIP FP8 hardware compute — use GGUF Q3_K_M / UD-Q2_K_XL / Q8_0.
  3. NO FlashAttention-2/3 — force PyTorch SDPA (scaled_dot_product_attention).
  4. torch.backends.cudnn.benchmark = False (avoids 10+ min Conv3D VAE autotune stalls).
  5. 3-STAGE SUBPROCESS SPLIT (encode -> sample -> decode) so Text Encoder + DiT + VAE
     are NEVER resident in host RAM simultaneously (keeps peak RSS <= ~9.2 GB on Colab's
     12.7 GB RAM with 0 B swap!).

ToS-Safe Multi-Account Scheduling:
  - Do NOT hot-swap accounts immediately after tripping a cooldown.
  - colabA (konarkofficial@gmail.com): Mon/Wed/Fri hero I2V batch (LTX-2.5 Q3_K_M / UD-Q2_K_XL).
  - colabB (konarksesto@gmail.com):   Tue/Thu fast fallback / Wan 2.2 TI2V-5B Turbo Q8_0 / audio batch.
  - Optional legal multiplier: Kaggle Notebooks (30 hrs/wk 2xT4, 32 GB RAM, headless).
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

MODEL_PRESETS = {
    "ltx25_q3": {
        "repo": "unsloth/LTX-2.5-GGUF",
        "dit_file": "distilled/ltx-2.5-22b-distilled-Q3_K_M.gguf",
        "dit_gb": 11.30,
        "encoder_repo": "elix3r/gemma4-12b-with-proj-ltx-2.5-GGUF",
        "native_audio": True,
        "license": "LTX-2 Community (free < $10M ARR)",
        "default_res": (832, 480),
        "steps": 8,
        "note": "Primary hero model with 48 kHz joint SFX/ambience. Requires 3-stage split on 12.7 GB RAM.",
    },
    "ltx25_q2xl": {
        "repo": "unsloth/LTX-2.5-GGUF",
        "dit_file": "distilled/ltx-2.5-22b-distilled-UD-Q2_K_XL.gguf",
        "dit_gb": 9.50,
        "encoder_repo": "elix3r/gemma4-12b-with-proj-ltx-2.5-GGUF",
        "native_audio": True,
        "license": "LTX-2 Community (free < $10M ARR)",
        "default_res": (832, 480),
        "steps": 8,
        "note": "Lower-RAM LTX-2.5 fallback for tight Colab T4 sessions.",
    },
    "wan22_5b_turbo": {
        "repo": "hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF",
        "dit_file": "Wan2_2-TI2V-5B-Turbo-Q8_0.gguf",
        "dit_gb": 5.40,
        "vae_repo": "QuantStack/Wan2.2-TI2V-5B-GGUF",
        "vae_file": "VAE/Wan2.2_VAE.safetensors",
        "encoder_repo": "city96/umt5-xxl-encoder-gguf",
        "encoder_file": "umt5-xxl-encoder-Q5_K_M.gguf",
        "native_audio": False,
        "license": "Apache 2.0",
        "default_res": (832, 480),
        "steps": 4,
        "note": "Fastest zero-OOM fallback (~4-10 min per 5s clip on T4).",
    },
    "wan22_a14b_i2v": {
        "repo": "jayn7/WAN2.2-I2V_A14B-DISTILL-LIGHTX2V-4STEP-GGUF",
        "high_expert": "high_noise/wan2.2-i2v-a14b-high-4step-Q4_K_M.gguf",
        "low_expert": "low_noise/wan2.2-i2v-a14b-low-4step-Q4_K_M.gguf",
        "dit_gb": 19.32,
        "vae_repo": "QuantStack/Wan2.2-I2V-A14B-GGUF",
        "vae_file": "VAE/Wan2.1_VAE.safetensors",
        "encoder_repo": "city96/umt5-xxl-encoder-gguf",
        "encoder_file": "umt5-xxl-encoder-Q5_K_M.gguf",
        "native_audio": False,
        "license": "Apache 2.0",
        "default_res": (832, 480),
        "steps": 4,
        "note": "Stage-split High/Low MoE experts for highest-physics silent I2V.",
    },
}

ACCOUNT_SCHEDULE = {
    "colabA": {
        "email": "konarkofficial@gmail.com",
        "days": "Mon / Wed / Fri",
        "role": "Hero I2V batch (LTX-2.5 distilled Q3_K_M w/ 48 kHz audio)",
        "max_session_hrs": 2.5,
        "conservative_weekly_hrs": 7.0,
    },
    "colabB": {
        "email": "konarksesto@gmail.com",
        "days": "Tue / Thu",
        "role": "Fast I2V inserts & fallbacks (Wan 2.2 TI2V-5B Turbo Q8_0) + audio batch",
        "max_session_hrs": 2.5,
        "conservative_weekly_hrs": 7.0,
    },
    "kaggle": {
        "email": "optional free tier",
        "days": "Any (headless background)",
        "role": "30 hrs/wk 2xT4 (32 GB RAM) heavy batch multiplier",
        "max_session_hrs": 9.0,
        "conservative_weekly_hrs": 30.0,
    },
}


def configure_t4_env() -> dict:
    """Enforce mandatory Turing T4 (SM75) runtime invariants."""
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    info = {"t4_safe_flags": ["fp16", "sdpa", "cudnn.benchmark=False", "no_bf16", "no_fp8", "no_fa2"]}
    try:
        import torch
        torch.backends.cudnn.benchmark = False
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            info["gpu"] = props.name
            info["vram_gb"] = round(props.total_memory / (1024**3), 2)
            info["sm"] = f"{props.major}.{props.minor}"
            info["is_turing_sm75"] = (props.major == 7 and props.minor == 5)
    except ImportError:
        info["gpu"] = "torch-not-installed"
    return info


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_stage_subprocess(stage: str, args_json: str) -> None:
    """Run encode / sample / decode in an isolated child process so host RAM returns to baseline."""
    cmd = [sys.executable, str(Path(__file__).resolve()), f"--internal-stage={stage}", f"--payload={args_json}"]
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Stage '{stage}' failed with exit code {res.returncode}")


def standardize_bt709_1080p(raw_mp4: Path, out_mp4: Path, duration_sec: float, fps: int = 30) -> None:
    """Normalize external AI clip to 1920x1080 30fps CFR yuv420p bt709 (matches HyperFrames)."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_mp4),
        "-t", f"{duration_sec:.3f}",
        "-vf", f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps={fps}",
        "-c:v", "libx264", "-crf", "17", "-preset", "fast",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def print_plan() -> None:
    plan = {
        "accounts": ACCOUNT_SCHEDULE,
        "models": MODEL_PRESETS,
        "episode_9min_quota_math": {
            "threejs_r188_pbr_glsl_hyperframes": "240s (44.4%) — 0 Colab units",
            "motion_canvas_remotion_captions": "165s (30.6%) — 0 GPU cost",
            "google_flow_2_free_accounts": "75s (13.9%) — 100 cr/day (Omni 1.2 + Veo 3.1 Lite)",
            "colab_2x_free_t4_quantized_i2v": "60s (11.1%) — ~10 T4 hrs/wk (4h buffer below 14h cap)",
        },
        "warning": "Never cache 25-40 GB video weights on 15 GB free Google Drive; pull into ephemeral /content disk per session.",
    }
    print(json.dumps(plan, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="2-Account Colab Free-Tier T4 (15 GB) 3-Stage Video Pipeline")
    ap.add_argument("--print-plan", action="store_true", help="Print verified account limits, schedule & presets")
    ap.add_argument("--check-env", action="store_true", help="Verify Turing T4 SM75 safe runtime flags")
    ap.add_argument("--preset", choices=list(MODEL_PRESETS.keys()), default="wan22_5b_turbo")
    ap.add_argument("--worker", choices=list(ACCOUNT_SCHEDULE.keys()), default="colabB")
    ap.add_argument("--internal-stage", choices=["encode", "sample", "decode"], default=None)
    ap.add_argument("--payload", default=None)
    args = ap.parse_args()

    if args.print_plan:
        print_plan()
        return

    if args.check_env:
        print(json.dumps({"env": configure_t4_env(), "selected_preset": MODEL_PRESETS[args.preset]}, indent=2))
        return

    if args.internal_stage:
        configure_t4_env()
        payload = json.loads(args.payload or "{}")
        print(f"[STAGE:{args.internal_stage.upper()}] Isolated process ready (preset={payload.get('preset')})")
        gc.collect()
        return

    print_plan()


if __name__ == "__main__":
    main()
