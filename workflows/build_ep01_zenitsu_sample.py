#!/usr/bin/env python3
"""
Build the 4-Layer Obsidian Telemetry Ep-01 Sample (Demon Slayer: Thunderclap & Flash):
  - Generates a clean DreamShaper-8 lightning-dash placeholder image (swap 1:1 with user's refs/ Clip 1/2)
  - Renders transparent Manim RGBA HUD (ZenitsuOverlayHUD) + full physics proof (ZenitsuForceProof)
  - Generates 15s Kokoro-82M narration synced to the 2 beats
  - Composites all 4 layers + global 3% film grain + -14 LUFS master -> final/sample_ep01_zenitsu_4layer.mp4
"""

import json
import subprocess
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from diffusers import StableDiffusionPipeline
from kokoro import KPipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compositor import build_obsidian_canvas_png, composite_shot

ROOT = Path(__file__).resolve().parent.parent
EP_DIR = ROOT / "01-flagship-ip-channel" / "episodes" / "ep-01"
AVATAR_DIR = ROOT / "01-flagship-ip-channel" / "_templates" / "avatar"


def ensure_placeholder_ref(out_png: Path) -> None:
    if out_png.exists() and out_png.stat().st_size > 10000:
        return
    out_png.parent.mkdir(parents=True, exist_ok=True)
    pipe = StableDiffusionPipeline.from_pretrained("Lykon/dreamshaper-8", torch_dtype=torch.float16, safety_checker=None).to("cuda")
    pipe.enable_attention_slicing()
    gen = torch.Generator("cuda").manual_seed(9901)
    img = pipe(
        "anime swordsman in yellow haori crouching low in dark forest at night surrounded by golden lightning sparks, dramatic iaido stance, cinematic anime, no text",
        negative_prompt="text, watermark, blurry, deformed",
        width=960, height=544, num_inference_steps=20, generator=gen,
    ).images[0]
    img.save(out_png)
    del pipe
    torch.cuda.empty_cache()


def generate_sample_vo(out_wav: Path) -> tuple[float, float]:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pipe = KPipeline(lang_code="a")
    sr = 24000
    b1 = "If Zenitsu actually accelerated to Mach one in ten centimeters, he would pull sixty thousand Gs."
    b2 = "That requires thirty-five point two nine Meganewtons of force, over six thousand times the breaking point of a human Achilles tendon."

    def synth(txt: str) -> np.ndarray:
        chunks = [a for _, _, a in pipe(txt, voice="am_adam", speed=1.02)]
        return np.concatenate(chunks)

    a1, a2 = synth(b1), synth(b2)
    p1 = np.zeros(int(sr * 0.45), dtype=np.float32)
    p2 = np.zeros(int(sr * 0.60), dtype=np.float32)
    sf.write(str(out_wav), np.concatenate([a1, p1, a2, p2]), sr)
    d1 = (len(a1) + len(p1)) / sr
    d2 = (len(a2) + len(p2)) / sr
    return d1, d2


def main() -> None:
    cache = EP_DIR / ".cache_4layer"
    cache.mkdir(parents=True, exist_ok=True)
    final_mp4 = EP_DIR / "final" / "sample_ep01_zenitsu_4layer.mp4"
    final_mp4.parent.mkdir(parents=True, exist_ok=True)

    # 1. Layer 0 Obsidian Canvas + placeholder ref (swap with user's refs/ clip later)
    canvas_png = cache / "obsidian_canvas.png"
    build_obsidian_canvas_png(canvas_png)
    ref_png = EP_DIR / "refs" / "zenitsu_ref_placeholder.png"
    ensure_placeholder_ref(ref_png)

    # 2. Generate VO & get exact durations
    vo_wav = cache / "zenitsu_vo.wav"
    d1, d2 = generate_sample_vo(vo_wav)

    # 3. Render Manim Transparent RGBA HUD (-t) + Full Force Proof
    media_dir = cache / "manim"
    subprocess.run(
        ["manim", "-t", "-qh", "--fps", "24", "--format", "mov", "--media_dir", str(media_dir), str(ROOT / "workflows" / "manim_zenitsu_hud.py"), "ZenitsuOverlayHUD"],
        check=True,
    )
    subprocess.run(
        ["manim", "-qh", "--fps", "24", "--media_dir", str(media_dir), str(ROOT / "workflows" / "manim_zenitsu_hud.py"), "ZenitsuForceProof"],
        check=True,
    )

    hud_mov = media_dir / "videos" / "manim_zenitsu_hud" / "856p24" / "ZenitsuOverlayHUD.mov"
    proof_mp4 = media_dir / "videos" / "manim_zenitsu_hud" / "856p24" / "ZenitsuForceProof.mp4"

    # 4. Composite Shot 1 (PiP + Transparent Manim HUD + Narrator + 3% grain) & Shot 2 (Manim Proof + Shocked Narrator + 3% grain)
    s1_mp4 = cache / "shot1_comp.mp4"
    s2_mp4 = cache / "shot2_comp.mp4"
    composite_shot(canvas_png, ref_png, hud_mov, AVATAR_DIR / "narrator_explaining.png", s1_mp4, dur_sec=d1, desaturate_pip=True)
    composite_shot(canvas_png, proof_mp4, None, AVATAR_DIR / "narrator_shocked.png", s2_mp4, dur_sec=d2, desaturate_pip=False)

    # 5. Stitch + -14 LUFS audio master
    silent_mp4 = cache / "silent_4layer.mp4"
    concat_txt = cache / "concat.txt"
    concat_txt.write_text(f"file '{s1_mp4.as_posix()}'\nfile '{s2_mp4.as_posix()}'\n", encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)], check=True)

    total = d1 + d2
    subprocess.run([
        "ffmpeg", "-y", "-i", str(silent_mp4), "-i", str(vo_wav),
        "-f", "lavfi", "-i", f"anoisesrc=d={total:.3f}:c=pink:r=48000:a=0.006",
        "-filter_complex",
        "[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120[vo];"
        "[2:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo[bed];"
        "[vo][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2.0:LRA=7[aout]",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(final_mp4),
    ], check=True)
    print(f"[DONE] 4-Layer Ep-01 sample -> {final_mp4}")


if __name__ == "__main__":
    main()
