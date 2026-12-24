# YouTube Workspace Rules & Instant Context (`Desktop\YT`)

> **Always read [`SOP_V2_STUDIO.md`](SOP_V2_STUDIO.md), [`TRASH_TO_GOLD_WORKFLOW.md`](TRASH_TO_GOLD_WORKFLOW.md), and [`PRODUCTION_STANDARDS_BIBLE.md`](PRODUCTION_STANDARDS_BIBLE.md) before modifying workflows or generating episode assets.**

## Hard Project Invariants (Zero Assumptions / Zero Wasted Compute)

1. **Concept & Channel Identity:**
   - **Flagship (`01-flagship-ip-channel`):** **Forensic Anime Science & Systems** (`9:45–10:30` `16:9` + `2–3×` `9:16` Shorts/week). Country = `India`, Language = `English (United States)`.
   - **Cashflow (`02-bounty-promo-channel`):** Clipping/bounty channel on Account 2.
2. **Accounts & Compute Budget ($0 Paid Video API — 3 Flagship 10-Min Videos / Month):**
   - **Kaggle `2× T4` (Primary Free Cloud Multiplier):** `30 hrs/wk` (`~125 hrs/mo`), `2×15 GB` VRAM, `30–32 GB` system RAM, headless Save & Run All. GPU 0: `MiniMax-H3` (`sfumato-ai/MiniMax-H3-INT4` / `unsloth/MiniMax-H3-GGUF` + `wawo-123/tela-rtx20xx-sm75`, India OK) · GPU 1: `QuantStack/Wan2.2-I2V-A14B-GGUF` (`Q4_K_M` + LightX2V) + `IndexTeam/Index-anisora` V3.2 (Apache 2.0 2D anime!).
   - `colabA` (`konarkofficial@gmail.com`) & `colabB` (`konarksesto@gmail.com`): **Free-Tier T4 (~14.9 GB VRAM / ~12.7 GB RAM)** — strictly for `Wan 2.2 TI2V-5B-GGUF`, Whisper, TTS, Real-ESRGAN upscaling (never hot-swap after cooldowns!).
   - **2× Google Flow Free Accounts:** `100 cr/day` (`50×2`, non-rolling = `3,000 cr/mo`) → `Veo 3.1 Lite` (`10 cr / 8s`) & `Omni Flash 1.2` (`3 cr/s` 720p) daily ritual.
   - **Local Windows 11 RTX 4050 (`6 GB VRAM`) + `E:\BlenderStudio\` (`994.10 MB` studio vault on `E:`):**
     - **Blender 5.3.1** (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`) + `mcp-for-blender` + `camera_shakify` + **14 official extensions** + **28 `EL4CTEO/blender-skills`** + `E:\BlenderStudio\templates\anime_science_studio.blend` + `E:\BlenderStudio\asset_library\core_materials_and_kitbash.blend` + `BLENDER_REALISM_WORDLIST.md` (**always read before modeling/lighting!**).
     - **Color, Type & AI Fix Packs (`E:\BlenderStudio\`):** `luts/slaycamera-luts/` (unified `.cube` LUT), `fonts/` (5 OFL fonts: `BebasNeue-Regular.ttf`, `Syne.ttf`, `Inter.ttf`, `JetBrainsMono.ttf`, `SpaceGrotesk.ttf`), `tools/fixslop/` (tail-frame AI patcher).
     - **Pre-Downloaded `E:\BlenderStudio\tools\` + Global Skills:** `autoclip` (10-min → `9:16` Shorts), `rea-video` (competitor shot-by-shot telemetry → `VIDEO.md`), `ffmpeg-skill`, `lemo-opuscar` (~100 film styles), `video-shotcraft` (120+ Remotion shot recipes).
     - **Pre-Installed Local CLI/Python Toolkit:** `hyperframes@0.10.63`, `@gltf-transform/cli@4.5.1`, `three@0.188.0`, `edge-tts`, `librosa`, `scenedetect`, `opencv-python-headless` (ONLY — never duplicate `opencv-python`!), `faster-whisper`, `kokoro`, `yt-dlp`.
     - **Free-GPU LLM/VLM Token Multiplier (`TRASH_TO_GOLD_WORKFLOW.md` §4 — Drop-Box Batch, ZERO Colab tunnels!):** Kaggle `2×T4` (`Qwen3.8-27B`, `gemma-4-26B-A4B`, `Qwen3-Coder-30B-A3B`, `gemma-4-31B-it-qat`) + Colab `1×T4` (`gemma-4-12B-it-qat` audio+vision+text critic, `Qwen3.5-9B`).
     - **Three.js `r188` + HyperFrames `0.10.63`** (`_libs_3d/`, `_assets_pbr/`, `workflows/qa_3d_probe.py`).
     - **Model Routing (Save Antigravity Quota ~83%):** Default inside Antigravity = **`Hydrogen Medium`** (fresh chat/scene) · `Helium High` = surgical single-shot shader/geometry bugs only · `Helium Extra High` = **free Google AI Studio Web (`BrowserOS Neo`)** · Repetitive render/QA/align/mux = **0-token Python/CLI**.
3. **Locked 2026 Studio Stack (Upgraded — Zero Cheap/PPT/Potato Components):**
   - **Hero Video (`2×` Google Flow Free Credits):** `100 cr/day` total — `Omni Flash 1.2` (`24 cr / 8s`) & `Veo 3.1 Lite` (`10 cr / 8s`). *(Veo 3.1 Preview, Veo 3.1 Fast/Quality, and Sora are retired/banned.)*
   - **Colab T4 Quantized Hero I2V (`workflows/colab_t4_free_video_gen.py`):** **#1** `unsloth/LTX-2.5-GGUF` (`distilled/ltx-2.5-22b-distilled-Q3_K_M.gguf` or `UD-Q2_K_XL` w/ 48 kHz audio, 3-stage subprocess split, `FP16`/`SDPA`/`cudnn.benchmark=False`); **#2** `hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF` (`Q8_0`, Apache 2.0).
   - **Motion Graphics & HUDs (Primary):** **HyperFrames `0.10.63` (HTML/CSS/GSAP/SVG/Canvas)** + **Remotion** (`@remotion/captions`, `@remotion/maps`, `spring()`) + **Motion Canvas** (`yield*` procedural math/physics explainers).
   - **3D Scenes (Zero Potato Graphics):** **Three.js r188 (`_libs_3d/`) + CC0 Poly Haven HDRIs & PBR textures (`_assets_pbr/`) + custom GLSL + `AgXToneMapping` + `EffectComposer`/`UnrealBloomPass`/`SMAAPass`/`OutputPass`** synced via `workflows/sync_3d_runtime.py`. **Mandatory pre-render gate:** `workflows/qa_3d_probe.py`. **BANNED for hero shots:** boxy low-poly Kenney `.glb` models & flat primitive rings!
   - **Narration & Audio (Commercial-Safe):** **`gemini-3.1-flash-tts-preview` / `gemini-3.8-flash-tts`** (primary) + `Kokoro-82M` (draft/fallback) + `stabilityai/stable-audio-3-small-sfx` + `ACE-Step 1.5`.
   - **Word-Level Kinetic Captions:** **`faster-whisper` (`large-v3-turbo`, CUDA `int8`, `word_timestamps=True`)** → `workflows/captions_kinetic.py` (`words.json` + word-highlighted `kinetic.ass`).
   - **BANNED Models (NC / Retired / Low Quality):** `MMAudio V2`, `TangoFlux`, `ControlFoley`, `SonyResearch/Woosh`, `HunyuanVideo-1.5`, `XTTS-v2`, `F5-TTS`, `Fish Audio S2 Pro`, `640×360` SD 1.5 `AnimateDiff`, `Veo 3.1 Preview`, `Chatterbox`, low-poly Kenney `.glb` hero renders, raw copyrighted anime clips/manga scans (DMCA risk).
4. **Strict Audio-First Execution Order:**
   1. Script + Human VO (`audio/`) → 2. `local_rtx4050_audio.py trim` → `align` → 3. `shard_and_merge.py shard` → 4. T4 Flux stills (`stills/`) + `zero-render/` → 5. Dual L4 `colab_l4_hero_gen.py` (`out_A/`, `out_B/`) → 6. `shard_and_merge.py merge` → `stitch_video.py` (`-14 LUFS`).
5. **Locked Cinema, Anti-PPT & Zero-Regression Rules (`PRODUCTION_STANDARDS_BIBLE.md` §8 + `pre_flight_qa.py`):**
   - **Zero freezes / zero looped AI clips:** `shot_dur <= clip_dur * 1.15`, no `tpad` on live video, no `tblend` ghosting.
   - **Strict `L -> R` motion** + **Veo watermark removal** (`delogo` before any `hflip`).
   - **100% Full-Bleed `1920x1080` Cinema Stage:** Borderless transparent Manim spatial callouts + `176x176` circular techwear avatar at `(72, 792)` + `1:1` phrase-matched captions (`MarginV=95`).
   - **Anti-PPT `<= 6.2s`, Still-Hold `<= 16s` & Zero-Duplicate Cap:** Never hold a plain Manim/slide screen (`viewport=None`, non-chapter) longer than `6.2s`, never hold a single still image longer than `16.0s`, and **never reuse the same `viewport` file or repeat a line twice in one episode**.
   - **TTS & Hook:** Spell out spoken units (`"miles per hour"`, never `"mph"`), and open hooks with an unnamed human (`"Imagine someone..."`) before revealing the anime character.
   - **Content-ID & YPP:** `<= 3.5s` per anime sub-cut, `<= 35%` total anime motion, `100%` muted anime audio (`-an`), zero gore `<30s`.
6. **Trash-to-Gold & 3D Studio Pipeline (Replaces Banned Kenney `_assets_3d/`):**
   - **Prepend `[GOLD-PASS RENDER CONTRACT]`** from [`TRASH_TO_GOLD_WORKFLOW.md`](TRASH_TO_GOLD_WORKFLOW.md) to every Three.js, Blender `bpy`, HyperFrames, Remotion, or AI-video prompt.
   - **BANNED:** Boxy low-poly Kenney `.glb` models (`_assets_3d/` deleted & gitignored), flat primitive rings, legacy Three.js `r188` APIs (`RGBELoader`, `Clock`, `PCFSoftShadowMap`, `SSAOPass`, `GTAOPass`, `SSRPass`), and `zscale=t=bt709` on sRGB/Blender PNGs (use `zscale=min=gbr:rin=full:m=bt709:r=limited,format=yuv420p,setparams=...`).
   - **Master Assets:** Load Poly Haven CC0 props, 2K HDRIs, 2K PBR packs (`SurfaceImperfections001/003`), and NASA GLBs from `E:\BlenderStudio\assets\`, export clean `.glb` to `_blender_exports/`, verify Three.js scenes with `workflows/qa_3d_probe.py`, and follow the 10-phase execution clock (`30 fps CFR`, `48 kHz` audio-first) in [`SOP_V2_STUDIO.md`](SOP_V2_STUDIO.md).
