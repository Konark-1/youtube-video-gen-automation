# Finalized Studio Production Masterplan (Late 2026 — Zero Potato Graphics)

> **Status:** Finalized via **3-Stage Gemini Helium Extra-High Analysis** (Live Search + Red-Team Audit).  
> **Compute Budget:** **₹0 / $0 paid API spend** — **2× Free-Tier Google Colab T4 (`15 GB VRAM`, `~12.7 GB host RAM`)** + **Google Flow free credits (`100 cr/day` across 2 IDs)** + **Local Windows 11 RTX 4050 (`6 GB VRAM`)**. *(Optional legal multiplier: Kaggle Notebooks `30 hrs/wk` of `2× T4`, `32 GB RAM`, headless).*

---

## 1. Studio-Grade 9:00 Episode Quota Mix (540 s Total)

| Layer / Engine | Share | Duration | Primary Role | Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Three.js r188 + Poly Haven PBR + HDRI + GLSL (HyperFrames `0.10.63`)** | **44.4%** | `240 s` | Metric hero 3D shots: 666m Maglev guideway, Mach-1 city canyon shockwave, DDG-1000 railgun destroyer on Gerstner ocean, cutaways | **0 units** (local) |
| **Motion Canvas / Remotion + Whisper Kinetic Captions** | **30.6%** | `165 s` | Equations, timelines, telemetry HUDs, word-level highlighted captions (`faster-whisper` → `words.json`) | **0 units** (local) |
| **Google Flow (2 Free Accounts, 5 days)** | **13.9%** | `75 s` | Atmospheric B-roll via `Omni Flash 1.2` (`24 cr / 8s`) & `Veo 3.1 Lite` (`10 cr / 8s`) | **500 cr/wk** (free) |
| **2× Colab Free-Tier T4 Quantized I2V (`colabA` + `colabB`)** | **11.1%** | `60 s` | Anchor-locked hero physics clips (`LTX-2.5 Q3_K_M` w/ 48 kHz audio + `Wan 2.2 TI2V-5B Turbo Q8_0`) | **~10 T4 hrs/wk** (4h buffer) |

---

## 2. Real 2-Account Colab Free-Tier Limits & ToS-Safe Schedule

- **Hardware per free account:** NVIDIA T4 (`~14.9 GB` usable VRAM, **Turing SM75**), **`~12.7 GB` system RAM (`0 B` swap!)**, `~107 GB` ephemeral disk, `≤12 h` max session / `~90 min` idle disconnect, dynamic cooldowns after ~2–4 hrs/day heavy burn.
- **Conservative 2-account weekly budget:** **`~12–16 T4 hrs/week`** total.
- **ToS-Safe Scheduling (NO cooldown hot-swapping):**
  - `colabA` (`konarkofficial@gmail.com`): **Mon / Wed / Fri** — Hero I2V batch (`LTX-2.5 distilled Q3_K_M`, 2.5h max session).
  - `colabB` (`konarksesto@gmail.com`): **Tue / Thu** — Fast I2V inserts/fallbacks (`Wan 2.2 TI2V-5B Turbo Q8_0`) + audio batch.
  - **Kaggle (optional legal multiplier):** `30 hrs/wk` `2× T4`, `32 GB` system RAM (eliminates Colab's `12.7 GB` RAM offloading ceiling!).

### Mandatory Turing T4 (SM75) Runtime Rules (`workflows/colab_t4_free_video_gen.py`)
1. **Force `FP16`** (NO `BF16` — T4 lacks BF16 tensor cores!).
2. **Skip `FP8` compute** — use **GGUF** (`Q3_K_M`, `UD-Q2_K_XL`, `Q4_K_M`, `Q8_0`).
3. **Force PyTorch SDPA** (NO FlashAttention-2/3) + `torch.backends.cudnn.benchmark = False` (prevents 10+ min Conv3D VAE stall!).
4. **3-Stage Subprocess Split** (`encode` → `sample` → `decode`) so Text Encoder + DiT + VAE never share the `12.7 GB` host RAM (peak RSS ≤ `9.2 GB`).
5. **Never cache 25–40 GB video weights on 15 GB free Drive** — stream from Hugging Face into ephemeral `/content` disk per session.

### Verified Quantized Model Winners (Late 2026)
- **#1 Primary Hero (with native 48 kHz SFX/foley):** `unsloth/LTX-2.5-GGUF` → `distilled/ltx-2.5-22b-distilled-Q3_K_M.gguf` (`11.30 GB`) or `UD-Q2_K_XL` (`9.50 GB`) + `elix3r/gemma4-12b-with-proj-ltx-2.5-GGUF`. *(LTX-2 Community license, free < $10M ARR.)*
- **#2 Fast Zero-OOM Fallback (Apache 2.0):** `hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF` → `Wan2_2-TI2V-5B-Turbo-Q8_0.gguf` (`5.40 GB`) + `QuantStack/Wan2.2-TI2V-5B-GGUF` VAE + `city96/umt5-xxl-encoder-gguf` (`Q5_K_M`).
- **#2B High-Physics Silent I2V (Apache 2.0):** `jayn7/WAN2.2-I2V_A14B-DISTILL-LIGHTX2V-4STEP-GGUF` (`Q4_K_M` stage-split High/Low experts).
- **Local RTX 4050 (6 GB) Keyframes (Apache 2.0):** `unsloth/Z-Image-Turbo-GGUF` (`Q4_K_M`) & `unsloth/FLUX.2-klein-4B-GGUF` (`Q4_K_M`, `2.4 GiB`).
- **Local Commercial-Safe Audio:** `gemini-3.1-flash-tts-preview` / `gemini-3.8-flash-tts` (primary) + `Kokoro-82M` (draft/fallback) + `stabilityai/stable-audio-3-small-sfx` (`433M`, `1.7–2.4 GB` VRAM) + `ACE-Step 1.5` (`MIT`, `<4 GB` VRAM).
- **BANNED for monetized YouTube (NC weights):** `MMAudio V2`, `TangoFlux`, `ControlFoley`, `SonyResearch/Woosh`, `HunyuanVideo-1.5`, `XTTS-v2`, `F5-TTS`, `Fish Audio S2 Pro`.

---

## 3. Studio-Grade 3D Pipeline & Mandatory QA Gate

- **Pinned Offline Runtime:** `Desktop/YT/_libs_3d` (`three@0.188.0`, `gsap`, `simplex-noise`) + `Desktop/YT/_assets_pbr` (CC0 Poly Haven 1K HDRIs & PBR sets: `asphalt_02`, `concrete_pavement`, `concrete_wall_008`, `metal_plate`). Synced into every HyperFrames 3D scene via `workflows/sync_3d_runtime.py` (**zero CDN calls**).
- **Mandatory r188 Standards:** `HDRLoader` (NOT `RGBELoader`), `PCFShadowMap` (NOT `PCFSoftShadowMap`), `AgXToneMapping`/`ACESFilmicToneMapping`, `HalfFloatType` `EffectComposer` + `UnrealBloomPass(threshold >= 1.05)` + `SMAAPass` + `OutputPass`, deterministic seeded PRNG, exact `Box3` grounding after `updateWorldMatrix(true, true)`.
- **BANNED for hero 3D shots:** Low-poly Kenney `.glb` models (`ship-large.glb`, `train-carriage.glb`, `railroad-straight.glb`, `building-a..d.glb`) and flat primitive shockwave rings.
- **Fail-Fast Pre-Render Gate:** Run `python workflows/qa_3d_probe.py <scene_dir> --out-dir <dir> --duration <sec> --impact-t <sec>` before **every** full 1080p render. Blocks on console/shader/404 errors, NaN matrices, grounding/waterline/levitation deltas, blank/clipped frames, static motion, or non-deterministic seeks — and emits a **2×2 contact sheet PNG** for visual sign-off.
