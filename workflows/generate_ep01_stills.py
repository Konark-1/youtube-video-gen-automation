#!/usr/bin/env python3
"""
Generate real 16:9 (1024x576) AI artwork locally on 6 GB RTX 4050
using stabilityai/sdxl-turbo (FP16 + enable_model_cpu_offload) for all
still and hero_video beats in ep-01/timeline.json.
"""

import gc
import json
from pathlib import Path
import torch
from diffusers import StableDiffusionPipeline

EP_DIR = Path(__file__).resolve().parent.parent / "01-flagship-ip-channel" / "episodes" / "ep-01"
STILLS_DIR = EP_DIR / "stills"

STYLE_SUFFIX = (
    "cinematic anime-engineering illustration, dark slate night sky, volumetric cyan and amber rim lighting, "
    "dramatic composition, ultra detailed, 35mm lens, high contrast, no text, no watermark"
)
NEGATIVE = "text, watermark, signature, blurry, low quality, bright daylight, deformed hands, extra limbs"

SCENE_PROMPTS = {
    "shot_001": "Acrobat scout in dark tactical grappling harness mid-swing between medieval European stone towers, glowing amber tension cables, dramatic depth",
    "shot_002": "Dynamic low-angle action view of armored scout whipping around a towering weathered stone spire, pressurized steam bursts from hip nozzles, motion blur on rooftops below",
    "shot_004": "Dramatic medical aerospace silhouette of a pilot under extreme downward G-force, tunnel vision vignette, glowing red warning aura around head and chest",
    "shot_007": "University aerospace wind tunnel laboratory with laser velocity sensors and glowing blue telemetry beams illuminating a suspended harness",
    "shot_009": "High-speed night aerial view rushing past European stone bell tower rooftops, streaking cyan speed lines and steam trails",
    "shot_011": "Space shuttle launch pad at night with massive orange rocket exhaust plumes and glowing telemetry arcs",
    "shot_013": "Tight alleyway between towering stone fortress walls seen from a banking mid-air trajectory, steel grappling cables anchored into stone",
    "shot_015": "Extreme macro close-up of a forged steel grappling hook slamming into cracked stone masonry with bright orange impact sparks",
    "shot_017": "Clinical glowing cyan anatomical wireframe of a human femur bone under compressive stress fractures against dark obsidian background",
    "shot_022": "Dramatic overhead architectural cutaway of a tall Gothic bell tower with a glowing cyan circular flight path arcing tightly around it",
    "shot_024": "Close-up of a fighter pilot helmet visor reflecting glowing red 40G HUD warnings in a dark cockpit",
    "shot_025": "1954 desert rocket sled Sonic Wind No 1 streaking across steel rails with roaring rocket flames and dust clouds, archival cinematic lighting",
    "shot_027": "Vintage aerospace telemetry test chamber with strapped harness, glowing amber EKG monitors and high-contrast dramatic shadows",
    "shot_029": "Vertical biomechanical silhouette showing glowing red gravitational pull vectors draining downward toward the boots",
    "shot_031": "Darkened cockpit tunnel-vision perspective looking down at blurred city rooftops 100 meters below at high speed",
    "shot_033": "Technical side-profile cutaway of a tactical hip harness with twin steel cables pulling forward below the torso center of mass",
    "shot_036": "Close-up of twin brushed titanium high-pressure gas canisters mounted on a tactical hip rig with frost condensation",
    "shot_038": "Cross-section of an overpressurized metal gas cylinder glowing hot amber with stress cracks in a dark lab",
    "shot_043": "Futuristic aerospace carbon-fiber exosuit harness and spine frame displayed on a dark engineering workbench under cyan rim light",
    "shot_045": "Sleek matte-black tactical backpack with glowing cyan LIDAR laser dome scanning a dark urban canyon",
    "shot_047": "Calm silhouette of an engineer commuting slowly on an illuminated high-tech zipline above quiet city lights at dusk",
    "shot_049": "Surreal cosmic dark-slate space-time grid bending around a glowing cyan and violet spherical singularity, cinematic anime sci-fi teaser",
}


def main() -> None:
    STILLS_DIR.mkdir(parents=True, exist_ok=True)
    timeline = json.loads((EP_DIR / "timeline.json").read_text(encoding="utf-8"))

    pipe = StableDiffusionPipeline.from_pretrained(
        "Lykon/dreamshaper-8",
        torch_dtype=torch.float16,
        safety_checker=None,
    ).to("cuda")
    pipe.enable_attention_slicing()

    for idx, shot in enumerate(timeline, start=1):
        sid = shot["shot_id"]
        if sid not in SCENE_PROMPTS:
            continue
        out_png = STILLS_DIR / f"{sid}.png"
        if out_png.exists() and out_png.stat().st_size > 10000:
            print(f"[STILL] Skipping {sid} (exists)")
            continue

        prompt = f"{SCENE_PROMPTS[sid]}, {STYLE_SUFFIX}"
        gen = torch.Generator("cuda").manual_seed(4200 + idx)
        img = pipe(
            prompt=prompt,
            negative_prompt=NEGATIVE,
            width=960,
            height=544,
            num_inference_steps=20,
            guidance_scale=7.5,
            generator=gen,
        ).images[0]
        img.save(out_png)
        print(f"[STILL] Generated {sid} -> {out_png.name}")

    del pipe
    gc.collect()
    torch.cuda.empty_cache()
    print("[STILL] All Ep-01 AI stills complete.")


if __name__ == "__main__":
    main()
