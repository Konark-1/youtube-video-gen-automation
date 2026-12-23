# YouTube Workspace Rules & Instant Context (`Desktop\YT`)

> **Always read [`PRODUCTION_STANDARDS_BIBLE.md`](PRODUCTION_STANDARDS_BIBLE.md) before modifying workflows or generating episode assets.**

## Hard Project Invariants (Zero Assumptions / Zero Wasted Compute)

1. **Concept & Channel Identity:**
   - **Flagship (`01-flagship-ip-channel`):** **Forensic Anime Science & Systems** (`9:45–10:30` `16:9` + `2–3×` `9:16` Shorts/week). Country = `India`, Language = `English (United States)`.
   - **Cashflow (`02-bounty-promo-channel`):** Clipping/bounty channel on Account 2.
2. **Accounts & Compute Budget ($0 Paid Video API):**
   - `colabA`: `konarkofficial@gmail.com` (**Jio Google AI Pro** — includes **0 Colab Pro compute units**; Free-Tier **T4 15 GB** only unless standalone Colab Pro is purchased)
   - `colabB`: `konarksesto@gmail.com` (**Free-Tier T4 15 GB** unless standalone Colab Pro is purchased)
   - **Local:** Windows laptop with **6 GB RTX 4050** (~5.0 GB usable VRAM) — primary engine for `DreamShaper-8` stills, `Kokoro-82M`/`Qwen3-TTS` audio, `faster-whisper`, and true 24fps `engine.js` animations.
3. **Locked 2026 Studio Stack (Upgraded — Zero Cheap/PPT Components):**
   - **Hero Video (`2×` Google AI Pro / Flow):** **Gemini Omni Flash 1.2** via Google Flow (`50 daily + 1,000 monthly` credits, 11–15s clips, 1080p upscale, up to 5 reference photos for character consistency). *(Veo 3.1 Preview & Sora are retired/banned.)*
   - **Motion Graphics & HUDs (Primary):** **HyperFrames `0.10.63` (HTML/CSS/GSAP/SVG/Canvas)** + **Remotion** (`@remotion/captions`, `@remotion/maps`, `spring()`) + **Motion Canvas** (`yield*` procedural math/physics explainers). **Never** use static Manim Cairo dark-box slides or bare Ken Burns pans on static images.
   - **3D Scenes:** **Three.js r186 PBR + HDRI lighting + Post-Processing** (`threejs-skills`) or **Blender Cel-Shading** (`mcp-for-blender`). **BANNED for hero shots:** boxy low-poly Kenney `.glb` models (`_assets_3d/` quarantined to `/legacy_assets/`).
   - **Narration (Expressive Multi-Pace):** **`gemini-3.8-flash-tts`** / **Qwen3-TTS (`0.6B`/`1.7B` local RTX 4050)** / **Edge TTS** with acting direction & multi-speaker contrast. *(Flat single-voice `Kokoro-82M` and retired `Chatterbox` are deprecated for final masters.)*
   - **Word-Level Kinetic Captions:** **`faster-whisper` (`large-v3-turbo` / `small` `int8` CUDA, `word_timestamps=True`)** → `words.json` → `workflows/captions_kinetic.py` (word-by-word highlighted kinetic `.ass` / HyperFrames / `@remotion/captions`).
   - **BANNED Models:** `MMAudio` (`CC-BY-NC-4.0`), `640×360` SD 1.5 `AnimateDiff`, `Veo 3.1 Preview`, `Chatterbox`, low-poly Kenney `.glb` hero renders, raw copyrighted anime clips/manga scans (DMCA risk).
4. **Strict Audio-First Execution Order:**
   1. Script + Human VO (`audio/`) → 2. `local_rtx4050_audio.py trim` → `align` → 3. `shard_and_merge.py shard` → 4. T4 Flux stills (`stills/`) + `zero-render/` → 5. Dual L4 `colab_l4_hero_gen.py` (`out_A/`, `out_B/`) → 6. `shard_and_merge.py merge` → `stitch_video.py` (`-14 LUFS`).
5. **Locked Cinema, Anti-PPT & Zero-Regression Rules (`PRODUCTION_STANDARDS_BIBLE.md` §8 + `pre_flight_qa.py`):**
   - **Zero freezes / zero looped AI clips:** `shot_dur <= clip_dur * 1.15`, no `tpad` on live video, no `tblend` ghosting.
   - **Strict `L -> R` motion** + **Veo watermark removal** (`delogo` before any `hflip`).
   - **100% Full-Bleed `1920x1080` Cinema Stage:** Borderless transparent Manim spatial callouts + `176x176` circular techwear avatar at `(72, 792)` + `1:1` phrase-matched captions (`MarginV=95`).
   - **Anti-PPT `<= 6.2s`, Still-Hold `<= 16s` & Zero-Duplicate Cap:** Never hold a plain Manim/slide screen (`viewport=None`, non-chapter) longer than `6.2s`, never hold a single still image longer than `16.0s`, and **never reuse the same `viewport` file or repeat a line twice in one episode**.
   - **TTS & Hook:** Spell out spoken units (`"miles per hour"`, never `"mph"`), and open hooks with an unnamed human (`"Imagine someone..."`) before revealing the anime character.
   - **Content-ID & YPP:** `<= 3.5s` per anime sub-cut, `<= 35%` total anime motion, `100%` muted anime audio (`-an`), zero gore `<30s`.
6. **Pre-Built 3D Asset Library & HyperFrames (`_assets_3d/`):**
   - **4,812 CC0 `.glb` 3D models** (49 Kenney packs: `car`, `building`, `city-commercial`, `city-industrial`, `city-roads`, `train`, `weapon`, `space-station`, `nature`, `mini-characters`, etc.) are indexed in [`_assets_3d/manifest.json`](_assets_3d/manifest.json).
   - **Rule:** NEVER waste compute scripting Blender `bpy` or procedural 3D primitives from scratch. Load pre-built `.glb` models from `_assets_3d/` inside **HyperFrames (`0.10.49`, local CLI, telemetry disabled)** + Three.js WebGL2 for `4–15s` sub-shots, and stitch with `Manim CE` + `FFmpeg`.
