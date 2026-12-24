# TRASH-TO-GOLD VIDEO WORKFLOW & PROMPT LEXICON

> **Prepend the `[GOLD-PASS RENDER CONTRACT]` below to EVERY Hydrogen, Helium, or Kaggle Qwen3.8 prompt before generating Three.js, Blender `bpy`, HyperFrames, Remotion, or AI-video prompts.**

---

## 1. Copy-Paste `[GOLD-PASS RENDER CONTRACT]`

```text
[GOLD-PASS RENDER CONTRACT]
1. BANNED (POTATO FINGERPRINTS):
   - Un-beveled BoxGeometry / sharp 90° edges / naked primitive spheres & cylinders
   - Flat solid hex colors, uniform roughness: 1.0 / metalness: 0 defaults
   - Pure #000000 shadows or pure #FFFFFF diffuse albedos
   - AmbientLight > 0.25, flat front-on lighting, zero rim/kicker, zero contact AO shadow
   - Static dead tripod camera, linear easing ("none"), abrupt 0-frame scale pops
   - Centered un-scrimmed text, >2.5s visual stagnation with zero micro-motion
   - AI-video buzzword soup ("8k, hyperrealistic, masterpiece, unreal engine 5, trending on artstation")
   - Deprecated Three.js r188 APIs: RGBELoader (use HDRLoader), Clock (use Timer), PCFSoftShadowMap (use PCFShadowMap), SSAOPass/GTAOPass/SSRPass (removed in r188!)
2. REQUIRED (GOLD-TIER SIGNALS):
   - Procedural canvas roughness/normal breakup (min 2 frequency octaves) + SurfaceImperfections001/003
   - Beveled/layered silhouettes (2-3 segs + WeightedNormal) + instanced micro-detail (bolts/ribs/rain/sparks)
   - 4:1:3 key/fill/rim lighting with Kelvin color-temp separation (e.g., 3200K warm key vs 7500K cool rim)
   - Ground-contact AO shadow / exact Box3 grounding (|box.min.y - supportY| < 0.02 m)
   - Atmospheric depth (FogExp2 matching sky horizon, bounded volumetric haze, soft dust/spray sprites)
   - AgX tone mapping + subtle HDR bloom (threshold >= 0.92-1.15, strength 0.22-0.42) + 2-3% subtle film grain
   - Damped spline camera with lookAt lag, banking roll (±2.5°), handheld micro-breath, cubic-bezier(0.16,1,0.3,1) / damped spring motion synced to librosa beat cues
   - Custom InstancedMesh shaders: multiply by instanceMatrix; declare attribute vec2 uv1 explicitly; use mat3(modelMatrix) * normal (NOT normalMatrix)
3. OUTPUT:
   - Self-contained runnable code only; expose hero colors, camera rig, and beat timestamps in a top-level CONFIG object so QA patches cleanly without rewriting logic.
```

---

## 2. 5-Slot Physics Prompt Formula (Google Flow: `Veo 3.1 Lite` / `Omni Flash 1.2`)

Always generate the **exact start keyframe in `nano-banana-3`** first, then run **Image-to-Video (1 camera move + 1 physical action per 5–8s clip)**:

```text
[1. LOCKED OPTICS & RIG] + [2. SINGLE SUBJECT ACTION & PHYSICAL MOMENTUM] + [3. ENVIRONMENT INTERACTION & SECONDARY MOTION] + [4. PRACTICAL LIGHT SOURCE & ATMOSPHERE] + [5. TEMPORAL END-STATE / SEAMLESS CUT]
```

- **Trash:** `"Cinematic rocket launch at night, 8k, hyperrealistic, dramatic fire."`
- **Gold:** `"Locked-off 85mm telephoto shot, heavy atmospheric heat-haze compression, slight tripod shudder as shockwave arrives. A frost-crusted cryogenic rocket nozzle ignites; condensation sheets violently rip sideways into expanding amber exhaust plumes illuminating rolling wet concrete steam. Single harsh sodium-orange flame key against deep slate-blue night shadows, zero ambient fill, faint lens flare streak. Hold as thick white vapor engulfs the lower third of frame."`

---

## 3. Editorial Motion Graphics & Typography Formula (HyperFrames / Remotion / Motion Canvas)

- **3-Plane Parallax Stack:**
  1. Darkened atmospheric background (`grain` / subtle gradient / blurred 3D canvas + `1.0 → 1.06` slow drift)
  2. Primary focal diagram/asset at high contrast
  3. Minimal micro-telemetry (`10–11 px` tracked monospace, `1 px` `rgba(255,255,255,0.12)` guides, corner source citation)
- **Curves:** `cubic-bezier(0.16, 1, 0.3, 1)` (editorial settle) · `cubic-bezier(0.76, 0, 0.24, 1)` (whip match-cut) · springs `{ stiffness: 280, damping: 24, mass: 0.9 }`.
- **Fonts (`E:\BlenderStudio\fonts\`):** Max 2 families/shot (`Space Grotesk` / `Syne` / `Bebas Neue` display + `JetBrains Mono` tabular-nums data), `overflow: hidden` baseline mask-wipe, **1 accent color (≤10% screen area)**.

---

## 4. Free-GPU Token & VLM Multiplier (ToS-Safe "Drop-Box Batch" — NO Tunnels!)

> **NEVER run `cloudflared` / `ngrok` SSH proxies on free Google Colab** (violates free-tier ToS!). Use **Kaggle 2×T4 `12h` headless batch commits** (`kaggle kernels push` → `127.0.0.1:8080` → `kaggle kernels output`) with **strict JSON Schema**.

| Hardware | Exact HF Repo & Quant | Best Role |
| :--- | :--- | :--- |
| **Kaggle `2× T4` (`29.8 GB`)** | `unsloth/Qwen3.8-27B-GGUF` (`UD-Q4_K_XL` + `mmproj-F16`) | Flagship Director, hour-scale video VLM & coder (`--split-mode layer --tensor-split 1,1`) |
| **Kaggle `2× T4` (`29.8 GB`)** | `unsloth/gemma-4-26B-A4B-it-GGUF` (`Q4_K_M`, 3.8B active MoE) | Fast 50× title/SEO/storyboard/shot-manifest factory |
| **Kaggle `2× T4` (`29.8 GB`)** | `unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF` (`UD-Q4_K_XL`, 3.3B active) | Bulk HyperFrames HTML/GSAP/Three.js & Blender `bpy` code (zero `<think>` burn!) |
| **Kaggle `2× T4` (`29.8 GB`)** | `unsloth/gemma-4-31B-it-qat-GGUF` (`Q4_K_M` + `mmproj`) | Second-opinion script & frame critic (anti-monoculture) |
| **Colab `1× T4` (`14.9 GB`)** | **`unsloth/gemma-4-12B-it-qat-GGUF`** (`Q4_K_M` + `mmproj-BF16`) | **Unified Text + Image + AUDIO critic!** Listens to TTS+SFX & inspects frames |
| **Colab `1× T4` (`14.9 GB`)** | `unsloth/Qwen3.5-9B-GGUF` (`UD-Q4_K_XL` + `mmproj-F16`) | Fast vision/OCR/`rea-video` VLM tagging/Shorts hooks |
| **Local RTX 4050 (`6 GB`)** | `unsloth/Qwen3.5-4B-GGUF` or `unsloth/gemma-4-E4B-it-GGUF` | Instant offline JSON repair, subtitle line-breaks & metadata |

**Exact Kaggle `2× T4` `llama-server` Launch Flags:**
```bash
llama-server -m Qwen3.8-27B-UD-Q4_K_XL.gguf --mmproj mmproj-F16.gguf \
  -ngl 99 --split-mode layer --tensor-split 1,1 \
  -fa on -ctk q8_0 -ctv q8_0 -c 65536 --jinja --host 127.0.0.1 --port 8080
```
*(Always use `--split-mode layer` on dual T4 — no NVLink!)*

---

## 5. 4-System Synergy Moat
1. **Competitor X-Ray (`rea-video`):** Point `REA_VLM_BASE_URL` at Kaggle/Colab `llama-server` → dumps shot-by-shot `VIDEO.md` (pacing, cut lengths, BPM, caption style) on top-performing videos.
2. **Style Mutation (`lemo-opuscar` + `video-shotcraft`):** Combine `rea-video` pacing blueprints with ~100 film styles & 120+ Remotion shot recipes.
3. **Hero CAD + VFX (`Blender 5.3` + `camera_shakify` + `Three.js r188` + `HyperFrames`):** Export clean `.glb` assets from `E:\BlenderStudio\` → render fast deterministic 1080p shots verified by `qa_3d_probe.py`.
4. **Post & Growth Flywheel (`fixslop` + `ffmpeg-skill` + `autoclip`):** Patch broken AI frames without re-rolling Flow credits → unify look with 1 `.cube` LUT (`E:\BlenderStudio\luts\`) + `-14 LUFS` master → auto-slice 3× captioned `9:16` Shorts via `autoclip`.
