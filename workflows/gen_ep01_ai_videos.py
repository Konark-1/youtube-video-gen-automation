#!/usr/bin/env python3
"""
Generate 4 real AI-animated science/engineering video clips for Ep 01 on local RTX 4050 (6 GB VRAM)
using cached AnimateDiff (v1-5-3) + DreamShaper-8 + FFmpeg 24fps motion interpolation & Lanczos upscale.
"""

import shutil
import subprocess
from pathlib import Path
import torch
from diffusers import AnimateDiffPipeline, DDIMScheduler, MotionAdapter

REFS = Path(r"C:\Users\Konark Parihar\Desktop\YT\01-flagship-ip-channel\episodes\ep-01\refs")
REFS.mkdir(parents=True, exist_ok=True)

CLIPS = [
    (
        "ai_mach1_burn.mp4",
        4201,
        "anonymous dark silhouette of sprinter breaking mach 1 sound barrier, glowing orange red plasma shockwave cone burning around body, flying sparks, dynamic camera motion, dark obsidian background, cinematic anime science style, no text",
    ),
    (
        "ai_crater_detonation.mp4",
        4202,
        "dark asphalt floor exploding into a shockwave crater under intense golden lightning impact, flying concrete debris in slow motion, dramatic lighting, dark background, cinematic anime physics, no text",
    ),
    (
        "ai_cnt_nanosuit.mp4",
        4203,
        "futuristic black carbon nanotube tactical exosuit rotating slowly in dark lab, glowing cyan energy fibers pulsing along legs and spine, glowing red heart and brain wireframe inside chest and skull, dark obsidian background, no text",
    ),
    (
        "ai_launch_rail.mp4",
        4204,
        "long futuristic electromagnetic launch rail track inside dark underground aerospace tunnel, glowing blue plasma coils firing a high speed sled down the track, sparks and shockwave, cinematic sci-fi engineering, no text",
    ),
]


def main() -> None:
    adapter = MotionAdapter.from_pretrained("guoyww/animatediff-motion-adapter-v1-5-3", torch_dtype=torch.float16)
    pipe = AnimateDiffPipeline.from_pretrained(
        "Lykon/dreamshaper-8",
        motion_adapter=adapter,
        torch_dtype=torch.float16,
    ).to("cuda")
    pipe.scheduler = DDIMScheduler.from_config(
        pipe.scheduler.config,
        beta_schedule="linear",
        clip_sample=False,
    )
    pipe.vae.enable_slicing()
    pipe.enable_attention_slicing()

    neg = "text, watermark, blurry, deformed, ugly, static, lowres, yellow hair"
    for fname, seed, prompt in CLIPS:
        out_mp4 = REFS / fname
        raw_mp4 = REFS / f"_raw_{fname}"
        gen = torch.Generator("cuda").manual_seed(seed)
        res = pipe(
            prompt=prompt,
            negative_prompt=neg,
            num_frames=16,
            guidance_scale=7.5,
            num_inference_steps=20,
            width=576,
            height=320,
            generator=gen,
        )
        tmp_dir = REFS / f"_frames_{fname}"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        for idx, frame in enumerate(res.frames[0]):
            frame.save(tmp_dir / f"f_{idx:03d}.png")
        # Smooth 8fps -> 24fps motion interpolation + 1152x648 Lanczos upscale + subtle unsharp
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "8", "-i", str(tmp_dir / "f_%03d.png"),
                "-vf", "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1152:648:flags=lanczos,unsharp=5:5:0.4:5:5:0.0",
                "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-an", str(out_mp4),
            ],
            check=True,
            capture_output=True,
        )
        shutil.rmtree(tmp_dir, ignore_errors=True)
        print(f"[AI-VID] Generated 24fps AI video -> {out_mp4.name}")


if __name__ == "__main__":
    main()
