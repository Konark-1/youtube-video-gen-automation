#!/usr/bin/env python3
"""
Generate:
1. Anime/Donghua Host Narrator Character (transparent PNGs via green-screen chroma key)
2. Real AI Video Clips (AnimateDiff + DreamShaper-8) accurate to Attack on Titan ODM Gear
   on 6 GB RTX 4050 (FP16 + enable_model_cpu_offload + enable_vae_slicing).
"""

import gc
import io
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from diffusers import AnimateDiffPipeline, DDIMScheduler, MotionAdapter, StableDiffusionPipeline

EP_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "episodes" / "ep-01"
AVATAR_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "_templates" / "avatar"
CLIPS_DIR = EP_DIR / "clips"


def chroma_key_to_transparent(img: Image.Image) -> Image.Image:
    """Remove solid neon-green background cleanly to RGBA transparent PNG."""
    arr = np.array(img.convert("RGBA"))
    r, g, b = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int)
    mask = (g > 140) & (g - r > 45) & (g - b > 45)
    arr[mask, 3] = 0
    return Image.fromarray(arr)


def generate_anime_narrator() -> None:
    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    pipe = StableDiffusionPipeline.from_pretrained(
        "Lykon/dreamshaper-8", torch_dtype=torch.float16, safety_checker=None
    ).to("cuda")
    pipe.enable_attention_slicing()

    base_prompt = (
        "anime donghua style young male tech engineer character portrait, messy dark hair, "
        "sleek dark slate hoodie with cyan collar accent, expressive anime eyes, waist-up, "
        "clean cel-shaded anime art, isolated on solid bright neon green #00FF00 background, flat studio lighting"
    )
    neg = "photorealistic, 3d render, multiple people, text, watermark, complex background, scenery, dark background"

    for expr, desc in [
        ("explaining", "confident analytical slight smile, looking at viewer"),
        ("shocked", "wide shocked anime eyes, open surprised mouth, dramatic expression"),
    ]:
        out_png = AVATAR_DIR / f"narrator_{expr}.png"
        if out_png.exists():
            continue
        gen = torch.Generator("cuda").manual_seed(7771)
        img = pipe(
            f"{base_prompt}, {desc}",
            negative_prompt=neg,
            width=512,
            height=512,
            num_inference_steps=22,
            guidance_scale=7.5,
            generator=gen,
        ).images[0]
        chroma_key_to_transparent(img).save(out_png)
        print(f"[AVATAR] Generated anime narrator -> {out_png.name}")

    del pipe
    gc.collect()
    torch.cuda.empty_cache()


def generate_odm_video_clips() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    adapter = MotionAdapter.from_pretrained(
        "guoyww/animatediff-motion-adapter-v1-5-3", torch_dtype=torch.float16
    )
    pipe = AnimateDiffPipeline.from_pretrained(
        "Lykon/dreamshaper-8", motion_adapter=adapter, torch_dtype=torch.float16, safety_checker=None
    )
    pipe.scheduler = DDIMScheduler.from_config(
        pipe.scheduler.config, beta_schedule="linear", clip_sample=False
    )
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_slicing()
    pipe.vae.enable_tiling()

    prompts = {
        "shot_001": (
            "anime action scene, young scout soldier in dark green cloak and leather hip grappling harness "
            "flying mid-air between European medieval stone towers at night, twin taut steel grappling cables, "
            "white steam bursts from hip canisters, dynamic camera motion, cinematic anime, masterpiece",
            4201,
        ),
        "shot_002": (
            "anime dynamic tracking shot, agile scout soldier in green cape swinging at extreme speed around a tall stone bell tower, "
            "twin steel grappling wires anchored to stone, glowing sparks and steam jet trails, rooftops blurring below, "
            "Attack on Titan style dynamic flight, cinematic anime",
            4202,
        ),
        "shot_004": (
            "anime close-up of scout soldier in flight goggles squinting under extreme wind and G-force, "
            "red warning light glow, flying past stone rooftops at high speed, dramatic anime action",
            4204,
        ),
    }

    for sid, (prompt, seed) in prompts.items():
        out_mp4 = CLIPS_DIR / f"{sid}_anim.mp4"
        if out_mp4.exists() and out_mp4.stat().st_size > 10000:
            print(f"[VIDEO] Skipping {sid} (exists)")
            continue
        gen = torch.Generator("cpu").manual_seed(seed)
        frames = pipe(
            prompt=prompt,
            negative_prompt="bad anatomy, deformed, extra limbs, static, blurry, watermark, text, turret, gun, tank",
            num_frames=16,
            guidance_scale=7.5,
            num_inference_steps=20,
            width=640,
            height=360,
            generator=gen,
        ).frames[0]
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "png", "-r", "8", "-i", "-",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-an", str(out_mp4),
            ],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        for fr in frames:
            buf = io.BytesIO()
            fr.save(buf, format="PNG")
            ff.stdin.write(buf.getvalue())
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError(f"FFmpeg failed writing {out_mp4}")
        print(f"[VIDEO] Generated real AI video clip -> {out_mp4.name}")

    del pipe, adapter
    gc.collect()
    torch.cuda.empty_cache()


if __name__ == "__main__":
    generate_anime_narrator()
    generate_odm_video_clips()
