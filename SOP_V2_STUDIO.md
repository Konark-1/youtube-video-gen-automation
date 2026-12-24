# SOP_V2_STUDIO.md — Zero-Dollar Hybrid Flagship Studio SOP (Dec 2026)

> **Target Cadence:** 3 Flagship 10-min Videos / Month (**10-day cycle / episode**) + 24–36 Derived Shorts/Mo  
> **House Delivery Spec:** `1920×1080` · **`30 fps CFR`** *(Shorts: `1080×1920` 30 fps CFR)* · `yuv420p` · `tv` (limited) range · `bt709/bt709/bt709` · `48 kHz` stereo AAC `320k` · **Loudness:** `-14.0 LUFS / -1.0 dBTP / LRA 11`  
> **Free Budget / Flagship:** `~1,000` Flow credits (`100/day` drip) · `≤15` Kaggle `2×T4` hrs (`30 hrs/wk` pool, resets Sat 00:00 UTC) · `E:\` peak scratch `≤45 GB` (`172 GB` free)

---

## PART 1: Red-Team Audit — Top 5 Failure Modes & Exact Mitigations

| # | Failure Mode | Silent Cause | Hard Mitigation |
| :-: | :--- | :--- | :--- |
| **1** | **Audio-Visual Sync Drift** | Mixing `24 fps` Blender + `24/30 fps` Veo + `30/60 fps` HyperFrames + `24 kHz` TTS with `48 kHz` SFX | **Audio-First Master Clock:** Lock ALL engines to **`30 fps CFR`** & **`48 kHz` stereo PCM WAV**. `frames = round(dur_s * 30)`. Transcode every clip with `-fps_mode cfr -r 30` before concat. |
| **2** | **Color-Space / Gamma Washout** | Blender AgX PNGs bake sRGB with no tag; FFmpeg defaults RGB→YUV to BT.601; `zscale=t=bt709` lifts midtones | **No Curve Rewrite Rule:** Use `zscale=min=gbr:rin=full:m=bt709:r=limited,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=limited`. Apply **one `.cube` LUT** once at assembly. |
| **3** | **Kaggle `2×T4` / Colab Traps** | P100 retired; `2×T4` = `2×15 GB` separate, `29 GB` RAM, `20 GB` `/kaggle/working` cap; queue stalls; Colab bans tunnels | **Cache Once, Buffer 48h:** Store GGUFs in private Kaggle Datasets (`200 GB` cap). Single Kaggle account + local `127.0.0.1:8080` drop-box batch commits (NO tunnels!). Exit with `/kaggle/working < 18 GB`. |
| **4** | **`rea-video` Over-Copying / YPP Strike** | Cloning competitor shots verbatim or bulk template Shorts triggers Inauthentic Content & Oct 2026 reach cuts | **Telemetry-Only Firewall:** Extract only BPM, cut durations & shot ratios → **delete competitor MP4 immediately**. Enforce `≥40%` structural mutation (`lemo-opuscar` + original thesis). |
| **5** | **Antigravity Context Bloat & 6 GB OOM** | Stuffing entire scripts/83 skills into one chat; stacking Cycles + WebGL + Whisper CUDA on RTX 4050 | **Slice-Only Context + GPU Mutex:** Fresh chat per act/scene; pass only active `shot_manifest.json` slice + `[GOLD-PASS RENDER CONTRACT]`. Run **ONE** local heavy GPU job at a time. |

---

## PART 2: End-to-End 10-Phase Production SOP

### PHASE 0 — Monthly & Daily Compute Ritual (Day 0 + 5 min/day)
- **Lane:** `0-token CLI` + `Google Flow` (daily drip) + `Kaggle 2×T4`
- **Action:** Check Kaggle quota; confirm private Datasets hold `Qwen3.8-27B-UD-Q4_K_XL`, `gemma-4-12B-it-qat`, `gemma-4-26B-A4B-it`, `ACE-Step 1.5`, and `mmproj` files. Confirm `E:\BlenderStudio\` holds `fonts/`, `luts/`, `templates/`, `assets/`. Verify **only** `opencv-python-headless` is installed. Daily 5-min ritual: spend `2×50 = 100 cr/day` in Google Flow (reusable textures, smoke/steam plates, `nano-banana-3` storyboards).
- **Gate:** `E:\` free `≥100 GB` · Kaggle quota `≥15 hrs` · 0 duplicate `opencv-python` packages.

### PHASE 1 — Topic Forensics, Competitor X-Ray & Original Thesis (Day 1)
- **Lane:** `yt-dlp` / `rea-video` + `Kaggle 2×T4` (`Qwen3.8-27B` VLM) + `AI Studio Web $0` (`gemini-helium`)
- **Action:** Analyze 2–3 outlier videos with `rea-video` (`REA_VLM_BASE_URL=http://127.0.0.1:8080/v1`) → extract `pacing_blueprint.json` (BPM, cut durations, shot ratios) → **delete competitor MP4s immediately**. Send research dump to AI Studio Web → lock **1 contrarian thesis + 3 visual proofs + title/thumbnail packaging FIRST**.
- **Output:** `epXX/01_thesis/packaging_lock.md` + `pacing_blueprint.json`.
- **Gate:** Title `≤55 chars` curiosity gap · `≥3` primary sources · competitor MP4s deleted.

### PHASE 2 — Script Architecture & Anti-Monoculture Critique (Day 2)
- **Lane:** `Helium High` surgical (hook + beat sheet) + `Kaggle 2×T4` (`Qwen3.8-27B` draft → `gemma-4-31B` critic)
- **Action:** Draft `1,450–1,650 words` (~10 min @ 150 wpm) with visual cue tags (`[BLENDER]`, `[THREE]`, `[HYPER]`, `[FLOW]`, `[MANIM]`) → Gemma grades for fluff, AI-slop phrasing (`"delve"`, `"tapestry"`, `"buckle up"`), mid-act sag, unsupported claims → punch-up pass.
- **Output:** `epXX/02_script/script_locked.md` + `pronunciation_map.json`.
- **Gate:** Hook payoff `<12s` · zero banned AI-slop words · `1,400–1,700 words` · visual reset every `20–35s`.

### PHASE 3 — Single Audio Spine Lock (Day 3 — Lock BEFORE Rendering!)
- **Lane:** `0-token CLI` (`kokoro` / `edge-tts` / `faster-whisper` / `librosa` / **`workflows/sfx_engine.py`**) + `Kaggle T4` (`ACE-Step 1.5`, `ACESTEP_DTYPE=float32` if NaN)
- **Action:** Synthesize VO stems (`48 kHz` WAV), generate 3–4 BPM-matched score stems, build **`sfx_cues.json` binding EVERY visible action** (gunshot, explosion, katana slash, sonic boom, glass shatter, footstep, UI tick, cut whoosh) via `workflows/sfx_engine.py` (`audio-sfx-foley` skill) → mix **3 separate stems** (`vo_stem` EQ+4:1 compress, **unburied** `sfx_stem` peak-aligned via `sync_ms`, sidechain-ducked `bgm_stem` `-14 dB`) → run `faster-whisper` (`words.json` / `kinetic.ass`) + `librosa` beat grid.
- **Output:** `epXX/03_audio/master_audio_spine.wav` + `sfx_cues.json` + `timeline_audio.json`.
- **Gate:** Zero silent action shots · Zero pronunciation errors · VO peak `≤-1.0 dBTP` · `48 kHz` stereo PCM · `-14.0 ± 0.5 LUFS` · word end matches audio within `±0.1s` · runtime `9:30–10:30`.

### PHASE 4 — Visual Bible, Component License Audit, 5-Tier Allocation & `shot_manifest.json` (Day 4)
- **Lane:** `search_web` + **`BrowserOS Neo`** (CC0 asset search + free `nano-banana-3` + Image-to-3D) + `Helium High` surgical + `Kaggle 2×T4` (`gemma-4-26B-A4B-it` strict JSON)
- **Mandatory Search-First Order:** (1) `E:\BlenderStudio\assets\` → (2) **CC0/PD online** (`Poly Haven`, `NASA 3D`, `Smithsonian`, `ambientCG`, `Sketchfab` CC0 badge; log in `epXX/04_plan/asset_licenses.md`) → (3) **Free commercial-safe Image-to-3D** (`TRELLIS.2` MIT, `Hunyuan3D` India OK, `TripoSG/TripoSR` MIT, `Meshy Free` w/ CC BY 4.0 credit; **NO `Tripo`/`Rodin` free web!**) → (4) Blender `bpy` from scratch ONLY last.
- **Split:** `~55%` HyperFrames / `lemo-opuscar` / `video-shotcraft` / Manim · `~20%` Three.js `r188` · `~12%` Blender `5.3.1` Cycles/AgX (4–6 hero plates) · `~13%` Google Flow (`Veo 3.1 Lite` / `Omni Flash 1.2`).
- **Output:** `epXX/04_plan/shot_manifest.json` + `asset_licenses.md` + `style_bible.md` + `keyframes/*.png`.
- **Gate:** Schema valid · 100% external assets verified commercial-safe (`CC0`/`PD`/`CC-BY` logged) · `sum(frames_total) == round(dur * 30)` · every Flow shot has a `nano-banana-3` start frame (via **`BrowserOS Neo`**!) · no shot `>8.0s` without camera move/reveal · `[GOLD-PASS RENDER CONTRACT]` attached.

### PHASE 5 — Parallel Asset & Shot Rendering (Days 5–7 — GPU Mutex!)
- **5A Blender `5.3.1` Hero Plates:** `Hydrogen Medium` builds `.blend` via `blender` MCP + `E:\BlenderStudio\` + `camera_shakify` → export grey blockout PNGs when helpful → **`BrowserOS Neo`** feeds blockout into **free Nano Banana / Gemini Pro Web** for realistic hero keyframes (bypasses Blender's paid `Images (Nano Banana)` / `Video (H3)` toggles!) → **0-token CLI** renders **PNG sequence** (`Overwrite OFF / Placeholders ON`).
- **5B Google Flow Clips (`BrowserOS Neo`):** Image-to-video from `keyframes/*.png` (1 camera move + 1 action) + `JuneYaooo/fixslop` for broken tail frames.
- **5C Code Scenes (`Three.js r188` + `HyperFrames` + `lemo-opuscar` + `video-shotcraft` + `Manim`):** `Kaggle Qwen3-Coder-30B-A3B` bulk gen → `Hydrogen Medium` surgical tweak → **`qa_3d_probe.py`** + render. Top-level `CONFIG` object exposed in every scene.
- **Gate:** Exact frame count `±0` · `1920×1080` · 0 console/WebGL errors · no legacy `r188` APIs · 0 black/corrupt frames.

### PHASE 6 — Color Lock, Assembly, Film LUT & Two-Pass Loudness (Day 8)
- **Lane:** `0-token CLI` (`ffmpeg-skill` + `captions_kinetic.py` + `FFmpeg 8.0.1`)
- **Action:** Normalize sRGB/PNG shots with `zscale=min=gbr:rin=full:m=bt709:r=limited,format=yuv420p,setparams=...`, concat in manifest order, apply **one unified `.cube` LUT** (`E:\BlenderStudio\luts\`), burn selective kinetic emphasis captions, mux `master_audio_spine.wav`, run **two-pass EBU R128 `loudnorm`** (`I=-14:TP=-1.0:LRA=11`).
- **Gate:** `ffprobe` confirms `yuv420p · tv · bt709/bt709/bt709 · 30/1 CFR` · `|v_dur - a_dur| ≤ 0.033s` · `-14.0 ± 0.5 LUFS`, `TP ≤ -1.0 dBTP`.

### PHASE 7 — Multimodal Closed-Loop QA & Surgical Patch (Day 8–9)
- **Lane:** `ffmpeg-skill` 4×4 contact sheets + `Colab T4` (`gemma-4-12B-it-qat` **audio+vision**!) / `Kaggle 2×T4` (`Qwen3.8-27B`) + `Hydrogen Medium` (patch `CONFIG` only)
- **Action:** Flag text overlap, flat lighting, static freezes, warped AI hands/text, flat TTS cadence, caption typos → patch ONLY failed shot `CONFIG`s → re-render failed shots (**max 2 loops**).
- **Gate:** **0 CRITICAL flags** · visual avg `≥8/10` · human reviews `0:00–1:30`, final `0:30`, + 3 random middle cuts with headphones.

### PHASE 8 — Final Encode, Packaging & Unlisted Upload Gate (Day 9)
- **Lane:** `0-token CLI` (`libx264 -preset slow -crf 17` or `h264_nvenc CQ 18`, `-maxrate 20M -bufsize 40M -movflags +faststart`, AAC `320k` `48 kHz`) + `Kaggle gemma-4-26B-A4B-it` SEO/chapters + `AI Studio Web` `nano-banana-3` (3× A/B thumbnails).
- **Gate:** Clean playback in VLC/Chrome · thumbnail legible at `168×94 px` · chapters start `00:00` · **Unlisted upload clears YouTube Checks (HD + 0 copyright claims)** before Public!

### PHASE 9 — `autoclip` 3× Shorts Flywheel, Cleanup & Git Sync (Day 10)
- **Lane:** `autoclip` (local, analytics **OFF**) + `Kaggle Qwen3.8-27B` hook ranker + `ffmpeg-skill` + `git`
- **Action:** Slice own `EPXX_FINAL_1080P30.mp4` into 8–12 `35–58s` `1080×1920` Shorts → **fresh 0–2s cold-open hook** + safe-zone captions (clear bottom 22% & right 15%) + link "Related Video" to flagship. Delete bulky `f_*.png` sequences after archiving `.blend` + `CONFIG`s + final MP4. Commit docs/scripts/manifests & tag `epXX-shipped`.
- **Gate:** Every Short `1080×1920 · 30 fps CFR · bt709/tv · -14..-16 LUFS` · `E:\` free `≥120 GB` · clean Git tree!

---

## PART 3: 10 Non-Negotiable Studio Golden Rules (Read in 15 Seconds)

1. **AUDIO FIRST, ALWAYS:** Lock `master_audio_spine.wav` (`48 kHz`) & `timeline_audio.json` before rendering one frame.
2. **ONE CLOCK, ONE COLOR, ONE LUT:** `30 fps CFR · yuv420p · tv · bt709/bt709/bt709`. Use `m=bt709:r=limited + setparams` (never `t=bt709`!), one `.cube` LUT at assembly.
3. **PNG SEQUENCES FOR 3D:** Heavy Blender/Three.js renders output numbered PNGs with resume ON — never direct MP4.
4. **SLICE CONTEXT & EXPOSE `CONFIG`:** Fresh chat per act/scene; pass only active `shot_manifest.json` slice + `[GOLD-PASS RENDER CONTRACT]`.
5. **LOCAL GPU MUTEX (`6 GB VRAM`):** One heavy local GPU job at a time (Cycles **OR** WebGL **OR** Whisper CUDA).
6. **KAGGLE = DROP-BOX, NOT SERVER:** Single account, private Datasets, `127.0.0.1:8080` batch commits (**zero Colab tunnels!**), 48h queue buffer, `/kaggle/working < 18 GB`.
7. **`r188` & `T4` SANITY:** Three.js `r188` = `HDRLoader` + `Timer` + **no `SSAOPass`/`GTAOPass`/`SSRPass`**. T4 (`sm_75`) = **no `NVFP4`/`BF16`**, use `--split-mode layer -fa on -ctk q8_0 -ctv q8_0`.
8. **FLOW CREDITS = ORGANIC GOLD ONLY:** Reserve `Veo 3.1 Lite` / `Omni Flash 1.2` strictly for smoke, water, plasma, explosions & atmosphere from `nano-banana-3` start frames.
9. **TELEMETRY-ONLY COMPETITOR X-RAY:** `rea-video` extracts pacing stats only → delete source MP4s immediately; mutate structure `≥40%`.
10. **UNLISTED GATE FIRST:** Never flip a flagship video to Public until HD processing finishes and YouTube reports **0 Copyright Claims**.
