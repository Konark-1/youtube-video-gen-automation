# 00_START_HERE.md — Master Studio Briefing (`Desktop\YT`)

> **READ THIS FIRST in every new chat.** This single file gives you the **Objective, Goal, Niche, Style, Hard Preferences, Full Artillery ("Use X for Y"), and Anti-Pollution Rules** — zero guessing, zero wasted tokens, zero stale v1 assumptions.

---

## 1. The Objective, Goal & Business Strategy

| Track | Folder | Google Account | Goal & Target |
| :--- | :--- | :--- | :--- |
| **Flagship IP Channel** | `01-flagship-ip-channel/` | `konarkofficial@gmail.com` (`colabA`) | **3 flagship 10-min videos / month** (`9:30–10:30` `16:9`) + **24–36 derived Shorts / month** (`35–58s` `9:16`). Wedge: **8–12%+ CTR**, **`$5–$10+` Tier-1 RPM**, reach YPP monetization (**Feb 2027 gate**). Country = `India`, Language = `English (United States)`, Upload slot = `14:30–16:00 UTC` (`8:00–9:30 PM IST`). |
| **Cashflow Bounty Channel** | `02-bounty-promo-channel/` | `konarksesto@gmail.com` (`colabB`) | **10–15 isolated `9:16` clips / week** (Content Rewards, Vyro, Clipster, D2C UGC) targeting **`$300–$800/mo`** via Whop Payouts to Indian bank. **NEVER** apply YPP / link AdSense to this account! |

- **Compute Spend Rule:** **`₹0 / $0` paid video/3D/LLM API spend.** Rely exclusively on owned local hardware + verified free-tier cloud GPUs + CC0/open-weight assets.
- **Current Milestone:** **Ep-01 Published (`Public`):** [Could You Survive Zenitsu's Thunderclap and Flash?](https://youtu.be/r_KafdZuk3A) (`ep01_master_v5_monetized.mp4`). Next: **Ep-02** built 100% on the upgraded **v2 Studio Stack**.

---

## 2. Category, Content Types & What We Post

- **Primary Category / Niche:** **Forensic Anime Science & Systems** (*"Anime Fact Check"* — real physics, engineering, metallurgy, aerospace, biomechanics, and military systems applied to iconic anime & pop-culture feats).
- **Target Audience:** Tier-1 English-speaking (US/UK/CA/AU + global) anime fans + curious infotainment viewers (`18–34`). Infotainment appeal: catchy hook for everyone, real math/engineering credibility for nerds.
- **What We DO Post:**
  1. **Flagship Long-Form (`9:30–10:30`, `16:9`):** Mystery survival/physics thesis → 3 visual proofs → practical anime fact-check scorecard → open-loop ending.
  2. **Shorts Flywheel (`35–58s`, `9:16`):** Auto-sliced from our *own* flagship MP4 via `autoclip` with a **fresh 0–2s cold-open hook** + safe-zone captions + "Related Video" link back to flagship.
- **What We NEVER Post / Banned:**
  - Low-effort PPT/slideshow explainers, fake/clickbait lies, AI-slop titles/scripts (`"delve"`, `"tapestry"`, `"buckle up"`).
  - Unlicensed anime OSTs, raw copyrighted meme songs, unverified Mixkit/Pixabay/YouTube rips, raw `>3.5s` anime sub-cuts, or manga scans (DMCA risk).
  - **Banned NC/Retired Models:** `MMAudio V2`, `TangoFlux`, `ControlFoley`, `SonyResearch/Woosh`, `HunyuanVideo-1.5`, `XTTS-v2`, `F5-TTS`, `Fish Audio S2 Pro`, `Chatterbox`, `Veo 3.1 Preview`, `Sora`, `640×360 AnimateDiff`, boxy Kenney low-poly `.glb` hero models (`_assets_3d/` deleted!).

---

## 3. Video Style, Creator Preferences & Non-Negotiable Quality Laws

Every preference below came directly from creator review and Ep-01 fixes — **never regress on these:**

1. **Master Delivery Spec:** `1920×1080` (`Shorts: 1080×1920`) · **`30 fps CFR`** · `yuv420p` · `tv` (limited) range · `bt709/bt709/bt709` · `48 kHz` stereo AAC `320k` · **`-14.0 ± 0.5 LUFS` / `≤ -1.0 dBTP`**.
2. **Audio-First Spine:** Lock `master_audio_spine.wav` (`48 kHz`) + `timeline_audio.json` **before** rendering frames.
3. **Zero Silent Actions (Diegetic SFX):** Every visible or scripted action (`gunshot`, `explosion`, `katana_slash`, `sword_clang`, `sonic_boom`, `glass_shatter`, `railgun`, `footstep`, `door`, `ui_tick`, `whoosh`, `riser`) **MUST** have a frame-locked `48 kHz` stereo SFX aligned by peak transient `sync_ms` on its **own unburied SFX stem** (`workflows/sfx_engine.py`, NEVER buried in the `-14 dB` ducked music bus!).
4. **Anti-PPT & Pacing:** Never hold a plain diagram/slide `>6.2s` or a single still image `>16.0s`. Zero duplicate visuals/lines in one episode. Visual reset every `20–35s`.
5. **No Loops, Freezes, or Backwards Cuts:** Never loop AI video clips (`shot_dur <= clip_dur * 1.15`). No `tpad` freezes or `tblend` ghosting. Consistent **`L → R` motion** inside directional sequences. Remove Veo watermarks (`delogo` before any `hflip`).
6. **Hook & Script Voice:** Open hooks with an **unnamed human** (*"Imagine someone moving at..."*) before revealing the anime character. Spell out spoken units (**`"miles per hour"`**, never `"mph"`). Keep titles **`≤55 chars`**, human-sounding, curiosity-gap (never AI-template titles). Include **1–2 deadpan comedy/meme AV beats** (`1.0–2.0s`, visual + audio paired!).
7. **Screen Layout & Branding:** Full-bleed `1920×1080` cinema stage · Multi-expression circular anime creator avatar (`176×176` at `(72, 792)`) switching mood per beat · Selective kinetic word-highlighted captions (`MarginV=95`, clears scrubber; Shorts clear bottom 22% & right 15%) · Single accent color (`≤10%` area).
8. **Blender / Color-Space Rule:** **Never** use `zscale=t=bt709` on sRGB/Blender PNGs (lifts midtones!). Use `zscale=min=gbr:rin=full:m=bt709:r=limited,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=limited`. Apply **one `.cube` LUT** once at assembly.
9. **Trash-to-Gold Rule:** Prepend **`[GOLD-PASS RENDER CONTRACT]`** from [`TRASH_TO_GOLD_WORKFLOW.md`](TRASH_TO_GOLD_WORKFLOW.md) to every 3D, motion-graphics, or AI-video prompt. Always finish with **Unlisted upload gate** (HD + `0 Copyright Claims`) before flipping Public!
10. **Search → Verify License → Image-to-3D → Build Last (Mandatory Component Flow):**
    - **Step 1:** Check `E:\BlenderStudio\assets\` first.
    - **Step 2:** Search online (`search_web` / **`BrowserOS Neo`**) for **copyright-safe CC0 / Public Domain** assets (`Poly Haven`, `NASA 3D`, `Smithsonian Open Access`, `ambientCG`, `Sketchfab` CC0 badge). **Verify license before downloading** — zero NC/ND/Editorial/ripped models!
    - **Step 3:** Generate missing bespoke props via **Free Image-to-3D** (`BrowserOS Neo` → **TRELLIS.2** MIT / **Hunyuan3D** India OK / **Meshy Free** CC BY 4.0 w/ credit, or local **TripoSG/TripoSR** MIT) — **NEVER** `Tripo` or `Rodin` free web tiers (non-commercial!).
    - **Step 4:** Use **`BrowserOS Neo`** to feed **Blender metric blockout PNGs** into your **free Nano Banana / Gemini Pro Web / Google Flow** (instead of paid API keys inside Blender MCP!).
    - **Step 5:** Hand-model from scratch in Blender `bpy` **only** as a last resort.

---

## 4. Complete Artillery — "Use Tool X to Build Y"

| Need (`Y`) | Primary Tool / Path (`X`) | Notes / Key Rules |
| :--- | :--- | :--- |
| **Competitor X-Ray / Outlier Research** | `E:\BlenderStudio\tools\rea-video\` + **`yt-viral/swipe.py`** | Ranks niche outliers by *multiple over own-channel median* (`swipe.py`) + BPM/cut pacing (`rea-video`). **Delete competitor MP4s immediately!** |
| **Packaging, Hook, Script & Retention QA** | **`youtube-agent-skill` (`yt-*`, MIT, 11 skills + 6 Python tools)** + AI Studio Web (`gemini-helium` Extra High) | **`hookscore.py`** (21 hook formulas), **`title.py`** (title+thumb linter), **`chapters.py`**, **`deadair.py`**, **`retention.py`** (`E:\BlenderStudio\tools\youtube-agent-skill\`). |
| **TTS Narration (AI Voiceover)** | `gemini-3.1-flash-tts-preview` / `Kokoro-82M` / `edge-tts` | `48 kHz` stereo WAV. Zero pronunciation errors. |
| **Word-Level Kinetic Captions** | `workflows/captions_kinetic.py` (`faster-whisper` `large-v3-turbo`, CUDA `int8`) | Outputs `words.json` + word-highlighted `kinetic.ass`. |
| **Diegetic SFX & Foley (7,863 CC0 Files)** | `workflows/sfx_engine.py` + `E:\BlenderStudio\sfx\free-sfx-library\` + `core_kit\manifest.json` + skill **`audio-sfx-foley`** | `pedalboard 0.9.26` + `pyloudnorm` 3-stem mixer (`-14.0 LUFS / ≤-1.0 dBTP`). Drop extra packs (e.g., Sonniss GDC) in `E:\BlenderStudio\sfx\custom\`. |
| **Music Beds (Copyright-Free)** | `E:\BlenderStudio\sfx\free-sfx-library\sounds\soundkit\` (25 beds) or Kaggle `ACE-Step 1.5` | Sidechain-ducked `-14 dB` under VO; `ACESTEP_DTYPE=float32` if NaN on T4. |
| **Asset Discovery & License Gate** | **`search_web` + `BrowserOS Neo`** | **MANDATORY BEFORE BUILDING:** Check `E:\BlenderStudio\` first → search CC0/PD (**Poly Haven**, **NASA 3D**, **Smithsonian Open Access**, **ambientCG**, **Sketchfab CC0 badge**) → log license in `asset_licenses.md` (**no NC/ND/Editorial/ripped models!**). |
| **Free Image-to-3D (`.glb` Props)** | **`BrowserOS Neo`** (HF Spaces / **Meshy Free** w/ CC BY 4.0 credit) + **Kaggle `2×T4`** (`TRELLIS.2` MIT, `Hunyuan3D` India OK) + **Local 4050** (`TripoSG`/`TripoSR` MIT) | Faster than hand-modeling! **NEVER** use `Tripo` web free tier or `Rodin` free tier (strictly Non-Commercial!). |
| **Hero 3D CAD, Environments & Renders** | **Blender 5.3.1** (live **`blender` MCP** on `localhost:9876`) + `E:\BlenderStudio\` (`2,991.95 MB` vault) | Includes `templates/anime_science_studio.blend`, `asset_library/core_materials_and_kitbash.blend`, 9 Poly Haven 2K HDRIs, 20 2K PBR packs (`SurfaceImperfections001/003`), 5 Poly Haven props, 3 NASA GLBs, `camera_shakify`, 14 extensions, 28 `EL4CTEO/blender-skills`. Read [`BLENDER_REALISM_WORDLIST.md`](BLENDER_REALISM_WORDLIST.md)! |
| **Real-Time 3D Scenes & Cutaways** | **Three.js `r188`** (`_libs_3d/`) + `_assets_pbr/` + `workflows/sync_3d_runtime.py` + **`workflows/qa_3d_probe.py`** | Use `HDRLoader`, `Timer`, `PCFShadowMap`, `AgXToneMapping`. **Removed in `r188`:** `SSAOPass`, `GTAOPass`, `SSRPass`! |
| **Motion Graphics, Charts & HUDs** | **HyperFrames `0.10.63`** + **Remotion** + **Motion Canvas** + `lemo-opuscar` + `video-shotcraft` + `E:\BlenderStudio\fonts\` | 5 OFL fonts (`Space Grotesk`, `Syne`, `Bebas Neue`, `Inter`, `JetBrains Mono`). 3-plane parallax + `CONFIG` object. |
| **Nano Banana Keyframes & Blockout-to-Visuals** | **`BrowserOS Neo` → `gemini.google.com` / AI Studio Web / Google Flow** (`nano-banana-3`) | **Bypass Blender's paid `Images (Nano Banana)` / `Video (H3)` toggles!** Render exact-metric Blender blockout PNG → upload via **`BrowserOS Neo`** to free Nano Banana/Gemini Pro Web for realistic keyframes & textures! |
| **Organic AI Video (Smoke/Fire/Plasma/FX)** | **`BrowserOS Neo` → Google Flow (`100 cr/day` across 2 IDs):** `Veo 3.1 Lite` (`10 cr / 8s`), `Omni Flash 1.2` (`24 cr / 8s`) | Use 5-Slot Physics Prompt Formula. **Tail-frame repair:** `E:\BlenderStudio\tools\fixslop\`. |
| **Cloud Quantized Video Gen (Free T4)** | `workflows/colab_t4_free_video_gen.py` (`LTX-2.5-GGUF` Q3_K_M / `Wan2.2-TI2V-5B-Turbo-GGUF` Q8_0) | Force `FP16` + SDPA + `cudnn.benchmark=False` + 3-stage subprocess split (no `BF16`/`FP8` on T4!). |
| **Final Assembly, Color LUT & Encoding** | **FFmpeg `8.0.1`** + `E:\BlenderStudio\tools\ffmpeg-skill\` + `E:\BlenderStudio\luts\slaycamera-luts\` | `zscale m=bt709:r=limited + setparams`, 1 `.cube` LUT, `libx264 -preset slow -crf 17` / `h264_nvenc CQ 18`. |
| **Auto-Shorts Slicing (Flywheel)** | `E:\BlenderStudio\tools\autoclip\` + skill `autoclip` | Slices our own flagship MP4 → 8–12 `1080×1920` Shorts w/ fresh 0–2s hook. |
| **YouTube Studio Draft Upload** | `workflows/neo_yt_studio_upload.js` + `BrowserOS Neo` | Enforces account email match & saves as **Unlisted/Private** for checks! |

---

## 5. Free-GPU Token Multiplier & Antigravity Quota Routing (`~83%` Savings)

- **Inside Antigravity:** Default = **`Hydrogen Medium`** (fresh chat per act/scene!) · **`Helium High`** = surgical single-shot shader/geometry bugs only · **0-token Python/CLI** = rendering, QA, caption align, muxing, encoding.
- **Free AI Studio Web (`BrowserOS Neo`):** `gemini-helium` **Extra High** thinking (`Grounding: ON`, `URL context: ON`, other tools `OFF`).
- **Free Open-Weight GPU Batch ("Drop-Box Batch" — ZERO Colab SSH tunnels!):**
  - **Kaggle `2×T4` (`29.8 GB`, `30 hrs/wk`, 12h commits, `--split-mode layer --tensor-split 1,1 -fa on -ctk q8_0 -ctv q8_0`):** `Qwen3.8-27B-UD-Q4_K_XL` (Director/VLM) · `gemma-4-26B-A4B-it` (JSON/SEO factory) · `Qwen3-Coder-30B-A3B-Instruct` (bulk code) · `gemma-4-31B-it-qat` (critic).
  - **Colab `1×T4` (`14.9 GB`):** **`gemma-4-12B-it-qat`** (`Q4_K_M` + `mmproj-BF16` — unified text + image + **audio** critic!) · `Qwen3.5-9B`.
  - **Local RTX 4050 (`6 GB`):** `Qwen3.5-4B` / `gemma-4-E4B-it`. **GPU Mutex:** Run ONE local heavy GPU task at a time (Cycles **OR** WebGL **OR** Whisper CUDA).

---

## 6. Clean Context & Anti-Pollution Rules (FOR NEW CHATS)

**Read ONLY what your current task needs:**
1. **Master Briefing (Always):** `00_START_HERE.md` (this file) + `GEMINI.md` (auto-loaded)
2. **Multi-Agent Orchestration & Vault:** [`MULTI_AGENT_ARCHITECTURE.md`](MULTI_AGENT_ARCHITECTURE.md) (`W0→W5` DAG, **`>= 8.2 min / 492s` floor**, `E:\BlenderStudio\asset_library\asset_index.json`, `validate_blueprint.py`)
3. **Production Execution:** [`SOP_V2_STUDIO.md`](SOP_V2_STUDIO.md) (10-phase checklist + Red-Team mitigations)
4. **Writing Visual / 3D / Flow Prompts:** [`TRASH_TO_GOLD_WORKFLOW.md`](TRASH_TO_GOLD_WORKFLOW.md) (`[GOLD-PASS RENDER CONTRACT]`)
5. **Blender Modeling / Lighting:** [`BLENDER_REALISM_WORDLIST.md`](BLENDER_REALISM_WORDLIST.md)
6. **Episode Progress:** [`01-flagship-ip-channel/EPISODE_TRACKER.md`](01-flagship-ip-channel/EPISODE_TRACKER.md)

**DO NOT READ (pollutes context with outdated or huge data):**
- `_archive_docs/` — superseded v1 docs (`24 fps`, `LTX-Video`, `2× L4`, `F5-TTS`, `zero-render`) kept strictly for history.
- `workflows/_legacy/` — deprecated Python scripts.
- `E:\BlenderStudio\sfx\free-sfx-library\` raw directories — **always search via `python workflows/sfx_engine.py search <query>`** or read `core_kit/manifest.json`!
- Never dump all `83+` installed skills into one prompt — load only the 1–3 skills relevant to the active shot (`audio-sfx-foley`, `blender-core`, `threejs-fundamentals`, `hyperframes`, `ffmpeg-skill`, `autoclip`, etc.).
