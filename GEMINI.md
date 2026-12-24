# YouTube Workspace Rules (`Desktop\YT`) — Instant Zero-Pollution Context

> **On any new chat, read [`00_START_HERE.md`](00_START_HERE.md) first (complete Objective, Goal, Niche, Style, Artillery Matrix & Context Firewall).**  
> **Active Canonical Docs (ONLY read what your step needs):**
> - [`00_START_HERE.md`](00_START_HERE.md) — Goal, strategy, preferences, "Use X for Y" matrix, anti-pollution rules
> - [`SOP_V2_STUDIO.md`](SOP_V2_STUDIO.md) — 10-phase production SOP (`30 fps CFR`, `48 kHz`, Red-Team audit)
> - [`TRASH_TO_GOLD_WORKFLOW.md`](TRASH_TO_GOLD_WORKFLOW.md) — `[GOLD-PASS RENDER CONTRACT]`, 5-Slot Flow prompt, free-GPU LLM/VLM table
> - [`BLENDER_REALISM_WORDLIST.md`](BLENDER_REALISM_WORDLIST.md) — Blender 5.3.1 realism lighting/modeling/camera rules
> - [`01-flagship-ip-channel/EPISODE_TRACKER.md`](01-flagship-ip-channel/EPISODE_TRACKER.md) — Episode status (`ep-01` **Published**: `https://youtu.be/r_KafdZuk3A`)

## Hard Non-Negotiable Invariants
1. **Identity & Goal:** Flagship `01-flagship-ip-channel` (`konarkofficial@gmail.com`) = **Forensic Anime Science & Systems** (`9:30–10:30` `16:9` + `24–36` Shorts/mo, India / English-US, `$5–$10+` RPM, `$0` paid API). Cashflow `02-bounty-promo-channel` (`konarksesto@gmail.com`) = isolated bounties/clipping (NEVER link AdSense/YPP!).
2. **Delivery Lock:** `1920×1080` (`Shorts: 1080×1920`) · **`30 fps CFR`** · `yuv420p` · `tv` · `bt709/bt709/bt709` · `48 kHz` stereo AAC `320k` · **`-14.0 ± 0.5 LUFS` / `≤ -1.0 dBTP`**.
3. **Color-Space Trap:** NEVER use `zscale=t=bt709` on sRGB/Blender PNGs — use `zscale=min=gbr:rin=full:m=bt709:r=limited,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=limited` + **one `.cube` LUT** (`E:\BlenderStudio\luts\`).
4. **Audio-First & Zero Silent Actions:** Lock `master_audio_spine.wav` before rendering. Every visible action (gunshot, explosion, slash, shatter, boom, click, cut) **MUST** have a frame-locked `48 kHz` cue via **`workflows/sfx_engine.py`** (`audio-sfx-foley` skill) on its **own unburied SFX stem** (NEVER inside the `-14 dB` ducked BGM bus!). Library: **`E:\BlenderStudio\sfx\free-sfx-library\`** (`7,863` CC0 files) + `core_kit\manifest.json`.
5. **Cinema & Creator Preferences:** Full-bleed `1920×1080` · anti-PPT `<=6.2s` · still-hold `<=16s` · zero duplicate visuals/lines · zero AI-clip loops/freezes/`tpad` · strict `L→R` motion · `delogo` Veo watermark before `hflip` · unnamed mystery hook first · spell out `"miles per hour"` (not `"mph"`) · circular anime avatar `(72, 792)` · deadpan meme AV pairs (`1.0–2.0s`) · human-style titles `<=55 chars` · **Unlisted upload gate (`0` claims)** before Public!
6. **Live Tools & Vault (`E:\BlenderStudio\` — `2,991.95 MB`, `168.76 GB` free):**
   - **Blender 5.3.1** live via **`blender` MCP (`localhost:9876`, Add-on `v2.11`)** + `camera_shakify` + 14 extensions + 28 `EL4CTEO/blender-skills` + HDRIs/PBR/NASA GLBs + 5 OFL fonts + `slaycamera-luts` + `fixslop` + `rea-video` + `autoclip` + `ffmpeg-skill` + `lemo-opuscar` + `video-shotcraft`.
   - **Three.js `r188`** (`_libs_3d/`, `_assets_pbr/`, `workflows/qa_3d_probe.py`) — use `HDRLoader`/`Timer`/`PCFShadowMap`; NO `SSAOPass`/`GTAOPass`/`SSRPass`.
   - **Python:** `opencv-python-headless` ONLY (never duplicate `opencv-python`!), `pedalboard`, `pyloudnorm`, `soundfile`, `scipy`, `librosa`, `faster-whisper`, `kokoro`, `edge-tts`, `scenedetect`, `yt-dlp`.
   - **Local RTX 4050 (`6 GB`):** GPU Mutex — ONE heavy local GPU job at a time.
7. **Anti-Pollution & Token Routing:** Default inside Antigravity = **`Hydrogen Medium`** (fresh chat/scene); `Helium High` only for surgical bugs; `Helium Extra High` on free AI Studio Web (`BrowserOS Neo`); bulk JSON/code/critique on Kaggle `2×T4` Drop-Box batch (NO Colab tunnels!). **DO NOT read `_archive_docs/`, `workflows/_legacy/`, or raw `free-sfx-library/` folders.**
8. **Banned:** `_assets_3d/` (Kenney low-poly), raw `>3.5s` anime clips/manga scans, `MMAudio V2`, `TangoFlux`, `ControlFoley`, `SonyResearch/Woosh`, `HunyuanVideo-1.5`, `XTTS-v2`, `F5-TTS`, `Fish Audio S2 Pro`, `Chatterbox`, `Veo 3.1 Preview`, `Sora`, `640×360 AnimateDiff`.
