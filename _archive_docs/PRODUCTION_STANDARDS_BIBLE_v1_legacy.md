# YouTube Production Standards Bible (Permanent Project Reference)

> **Purpose:** Single source of truth for the entire YouTube project (`C:\Users\Konark Parihar\Desktop\YT`).  
> **Rule:** Never deviate from these standards unless explicitly overridden. Every script, render, and episode (`ep-01`–`ep-20`) must follow this specification.

---

## 1. Accounts, Infrastructure & Channel Identity

| Component | Exact Configuration |
| :--- | :--- |
| **Account 1 (`colabA`)** | `konarkofficial@gmail.com` — Flagship Channel (`01-flagship-ip-channel`), AdSense, YPP, Brand Account, **100 Colab Pro Units/mo** |
| **Account 2 (`colabB`)** | `konarksesto@gmail.com` — Clipping/Bounty Channel (`02-bounty-promo-channel`) + 2nd L4 Shard Worker, **100 Colab Pro Units/mo** |
| **Local Workstation** | Windows Laptop with **6 GB RTX 4050** (~5.0 GB usable VRAM) for sequential audio alignment, SFX, `zero-render` capture, and FFmpeg assembly |
| **Shared Colab Cache** | `/content/drive/MyDrive/yt_models` (weights) + Shared Google Drive Folder (`--assets-dir`) shortcutted to both accounts |
| **Channel Settings** | **Country:** `India` (matches PAN / AdSense / Form W-8BEN 15% US DTAA) · **Language:** `English (United States)` · **Upload:** `14:30–16:00 UTC` (`8:00–9:30 PM IST`) |
| **Niche & Format** | **Forensic Anime Science & Systems** (`9:45–10:30` `16:9` + `2–3×` `9:16` Shorts/week) · `$5–$10+` Tier-1 RPM · **8–12%+ CTR** wedge to clear Feb 2027 **8,000-hr YPP** gate |

---

## 2. Content, Copyright & YPP Policy Invariants

1. **Zero Raw Anime Clips & Zero Traced Manga Scans:** Never use Toei/MAPPA/Ufotable/Shueisha assets. Use **non-infringing generic archetypes** in Flux/LTX + `zero-render` biomechanical/physics HUDs.
2. **100% Real Human Voiceover (Single Narrator):** Never use preset AI TTS (e.g., Kokoro) on the flagship channel. Record your own voice in one sitting; use `F5-TTS` / `Chatterbox Turbo` *only* for own-voice punch-in retakes.
3. **Copyright-Safe Comedy & Memes:** Deliver humor **deadpan** in VO while `zero-render` displays **100% original inline SVG vector gags** (`1.0–2.0s` duration) with CC0 UI/chiptune SFX—never copyrighted meme songs/clips.
4. **No `MMAudio`:** `MMAudio` is `CC-BY-NC-4.0` (non-commercial) and **banned** from monetized videos. Use `AudioLDM 2` (for low/mid beds) + CC0 48 kHz `.wav` SFX.
5. **AI Disclosure:** Check **"Yes" (Altered or synthetic content)** in YouTube Studio whenever photorealistic AI hero clips are included.

---

## 3. Canonical Execution Order (Audio-First, Silent Video)

1. **Script & Retention Beats:** Write 10-min script with Frame-1 thumbnail echo, `0:15–0:25` re-hook, 2 nested open loops, mid-roll bridges (`~3:20` & `~6:50`), and a `9:50` end-screen curiosity bridge (ban *"thanks for watching"*, *"in conclusion"*, *"like and subscribe"*).
2. **Record VO + 10s Room Tone (`audio/`):** Single sitting, locked mic gain/distance.
3. **Local RTX 4050 Stage 1 (`local_rtx4050_audio.py trim` → `align`):**
   * **Strict Order:** Trim dead air (`>400ms → 160ms`) **first** → run `faster-whisper` (`small.en`/`medium.en`, `int8`, `initial_prompt` with anime/math nouns) to export `alignment.json` + `captions.srt`.
   * Trigger `zero-render` kinetic text at `word_start_ms - 60ms`.
4. **Shard (`shard_and_merge.py shard`):** Lock `duration_sec`, `seed`, `width`, `height` in `manifest.json` (`hero_index % 2` → `colabA` / `colabB`).
5. **T4 Stills (`stills/`):** Generate ~40 `FLUX.1-schnell` stills with locked `STYLE_SUFFIX` & `NEGATIVE_PROMPT`, then QA-approve before L4 runs.
6. **2× L4 Silent Hero Clips (`colab_l4_hero_gen.py`):** Run `colabA` (`out_A/`) and `colabB` (`out_B/`) in parallel using 1 unified `LTX-Video` model.
7. **Merge & Local Post (`shard_and_merge.py merge` → `stitch_video.py`):** Verify SHA-256 + `ffprobe`, apply `zero-render` + Ken Burns stills + audio mix, normalize to `-14 LUFS`, and delete `.cache/` after verification.

---

## 4. Technical Standards (Resolving All 26 Production Nuances)

### A. Video Quality, Color & Codec (`#1–#6`)
* **Crop & Upscale (`1280x704` → `1920x1080`):** `crop=1248:702:16:0,scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0.0` (eliminates 2.3% stretch & softens mismatch with `zero-render`).
* **Unified Frame Rate:** **24fps CFR** across all sources (`-r 24 -fps_mode cfr`).
* **Color Space & Anti-Banding:** Convert RGB PNGs via `zscale=matrixin=bt709:matrix=bt709:rangein=pc:range=tv,format=yuv420p` + `gradfun=strength=1.5:radius=16`. Flag all encodes `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:v libx264 -crf 16 -preset slow`.
* **LTX Head/Tail Trim:** Generate `133` frames and trim `trim=start_frame=4:end_frame=125,setpts=PTS-STARTPTS` to remove Frame-1 exposure pop and tail blur.
* **`concat` Contract:** Every clip must have `setsar=1,setdar=16/9,fps=24,format=yuv420p -video_track_timescale 24000 -an`.

### B. Reference & Style Match (`#7–#10`)
* **Locked FLUX Tokens:** Append `"cinematic dark-slate editorial lighting, subtle cyan rim light, 35mm anamorphic lens, high contrast"` + negative `"bright daylight, oversaturated neon, text, watermark, blurry"`.
* **`zero-render` Unification:** Enforce `.yt-safe-zone` (`86px 154px`), `>=48px` mobile labels, subtle film-grain/vignette, and `#070B12` / `#0B0E14` obsidian base.

### C. Audio Bus, Persona & Timestamp Sync (`#11–#22`)
* **16 kHz AudioLDM 2 Rule:** Use `audioldm2` **only** for low/mid rumbles, wind, and distant impacts; use **48 kHz CC0 `.wav`** for crisp UI clicks/snaps. Resample all audio to `48000 Hz stereo pcm_s16le`.
* **Transient Peak-Offset:** Schedule SFX at `target_visual_ms - peak_offset_ms` so impacts land on the exact frame.
* **Persona & `F5-TTS` Match:** Pass any `F5-TTS` retake through `highpass=f=80`, mix session room tone at `-45 LUFS`, and join with `15ms` triangular `acrossfade`.
* **Master-Bus Dynamics:** Never `loudnorm` per clip. Apply `equalizer=f=2200:t=q:w=1.2:g=-3.5` on the music+SFX bus (`1–4 kHz` vocal clarity pocket), sidechain-duck music to `-28 to -32 LUFS`, add J/L-cuts (`400ms`) and pre-punchline music drops (`-400ms`), and run `loudnorm=I=-14:TP=-1.0:LRA=7` **once** on the final master.
* **Error-Diffusion Frame Math (Zero Drift):** Compute `end_frame[i] = round(target_end_ms[i] * 24 / 1000)` and `clip_frames[i] = end_frame[i] - end_frame[i-1]` so cumulative A/V sync error stays `<= ±20.8ms` across 10 minutes.

### D. Operational & Pipeline Safety (`#23–#26`)
* **Atomic Writes:** Write to `{shot_id}.tmp.mp4` → verify `ffprobe` → `os.replace()` → write `{shot_id}.done.json` (SHA-256).
* **Thumbnail Continuity:** Render `thumbnail.png` (`1280x720`) from `shot_001`'s FLUX anchor + `zero-render` typography using the exact same `bt709` grade.

---

## 5. Workspace Script Map

* [FINAL_COLAB_L4_MASTERPLAN.md](file:///C:/Users/Konark%20Parihar/Desktop/YT/FINAL_COLAB_L4_MASTERPLAN.md) — Channel strategy, 200-unit budget & workflow overview
* [EPISODE_TRACKER.md](file:///C:/Users/Konark%20Parihar/Desktop/YT/01-flagship-ip-channel/EPISODE_TRACKER.md) — 20-episode production checklist (`ep-01`–`ep-20`)
* [local_rtx4050_audio.py](file:///C:/Users/Konark%20Parihar/Desktop/YT/workflows/local_rtx4050_audio.py) — Local 6 GB RTX 4050 `trim`, `align` (Faster-Whisper), and `sfx` (AudioLDM 2)
* [shard_and_merge.py](file:///C:/Users/Konark%20Parihar/Desktop/YT/workflows/shard_and_merge.py) — Deterministic `colabA`/`colabB` sharding + SHA-256/`ffprobe` merge
* [colab_l4_hero_gen.py](file:///C:/Users/Konark%20Parihar/Desktop/YT/workflows/colab_l4_hero_gen.py) — Seeded, resumable silent `LTX-Video` I2V/T2V runner
* [stitch_video.py](file:///C:/Users/Konark%20Parihar/Desktop/YT/workflows/stitch_video.py) — Final FFmpeg assembly & `-14 LUFS` mastering
* [system.css](file:///C:/Users/Konark%20Parihar/Desktop/YT/01-flagship-ip-channel/_templates/zero-render/system.css) — `zero-render` design tokens & `.yt-safe-zone`


---

## 6. Critical Additions from AI Studio Audit (`1dZ6HkvTcNFeDvRoxZHSZMGeruWWV9c1E`)

* **Elastic Runtime (`8:30–13:30`):** Never pad a 6-minute topic to 10:00; let high-value scripts breathe between `8:30` and `13:30` (`9:45–10:30` target).
* **Ad-Safe Retention Hinges (May 2025 Mid-Roll Rule):** Preserve **`0.8–1.1s` clean silence** + full-screen Chapter Title HUD wipes at `~2:30`, `~5:45`, and `~8:30` so YouTube fills manual + auto mid-roll ads (do **not** let `trim` crush chapter-hinge pauses).
* **Visual Reset Every 45–75s:** Rotate between 4 modes (Full-bleed B-roll + kinetic highlight, Split-screen HUD card, Annotated diagram/zoom, Short vector meme `1.0–2.0s`).
* **Shorts Cannibalization Rule:** Always **uncheck "Publish to subscriptions feed and notify subscribers"** on `9:16` funnel Shorts.
* **First-60s Yellow-Icon Filter:** Zero edgy slang, violent frames, or sensitive keywords in the first 60s, title, or thumbnail.
* **Nov 16, 2026 YouTube Data API v3 Rule:** Always explicitly set `paidProductPlacementDetails.hasPaidProductPlacement` and `status.containsSyntheticMedia`.
* **46-Day Feb 1, 2027 YPP Window:** Prioritizing fast Ep 01–04 shipping before Feb 1, 2027 targets the `4,000`-hour threshold before it doubles to `8,000` hours.

---

## 7. Quality-First Invariant (Never Sacrifice Quality for Speed/VRAM)

* **Audio & TTS:** Prefer **`Q8_0` / `FP16`** over aggressive `Q4_K` quantization (`Qwen3-TTS 1.7B Q8_0` or `Chatterbox FP16` / `Chatterbox-Turbo FP16` with sentence-level CPU offload on 6 GB RTX 4050, or `BF16` on Colab L4). Use `faster-whisper` `medium.en` (`int8`/`float16`) rather than `small.en` when precision matters.
* **Video & Encoding:** Never drop below `crf 16` (`-preset slow` for final master), `1920x1080` Lanczos upscale, `24fps` CFR `bt709`, or `Wan 2.2 TI2V-5B` / `LTX-2.3` hero quality on Colab L4 (`24 GB` VRAM).

---

## 8. Locked Cinema, Content-ID & Zero-Regression Invariants (Ep 01 Lessons)

1. **Zero Video Freezes & Zero Looped AI Clips:** Never use `-stream_loop -1` or `tpad=stop_mode=clone` on live Veo/anime video clips. Enforced by `pre_flight_qa.py`: every live video shot must satisfy `shot_duration <= source_clip_duration` (or `<= 1.15x` max slow-mo, zero `tblend` ghosting).
2. **Strict 1-Directional (`L -> R`) Motion Continuity:** All Veo and anime action shots must move Left-to-Right (`L -> R`). Trim out any `R -> L` segments or apply `hflip` (only after removing bottom-right watermarks and only on text-free shots).
3. **Veo Watermark Removal (`delogo` + 5% Crop):** Always strip the bottom-right Gemini sparkle (`crop=iw*0.95:ih*0.95:0:0` + `delogo=x=1765:y=905:w=145:h=145`) before any `hflip`.
4. **Full-Bleed `1920x1080` Cinema Layout (Zero Dashboard Boxes):**
   - Primary stage is `100%` full-bleed `1920x1080` (no `36%` inset box or giant `600px` static sidebar).
   - Replace dark HUD rectangles with **borderless drop-shadowed typography + animated vector pointer lines** anchored to the subject.
   - Use a **circular `176x176` animated techwear avatar** at `(72, 792)` with cyan rim (no hard square sticker), shown selectively on commentary/hook/meme beats and hidden on full-screen Manim proofs.
   - Burn **1:1 phrase-matched bottom-center captions** (`MarginV=95`, clearing the `80px` YouTube player bar).
5. **Semantic Visual Lock & Content-ID Guard (`pre_flight_qa.py`):**
   - Max `<= 3.5s` per continuous anime sub-cut, `<= 35%` total anime motion across runtime, `100%` muted anime audio (`-an`), zero gore in `t < 30s`, and `topic_tags ∩ visual_tags != ∅` (e.g., Gojo teaser uses `GojoInfinityTeaser`, never Zenitsu; crater impact uses relatable Demon Slayer tatami/floor footage, not generic lava).
6. **No Static PPT Screens > 6.0s, No Long Still Holds (> 16s) & Mandatory Reference Visuals (`pre_flight_qa.py`):**
   - Never hold a plain dark-navy Manim/slide screen (`viewport=None`) for more than **`6.0s`**, and never hold a single still reference image (`.jpg`/`.png`) for more than **`16.0s`**. Longer explanations MUST cut across multiple reference visuals, real-world CC0 clips (e.g., tameshigiri bamboo cutting, blender smoothie gag), or HyperFrames 3D `.glb` sub-shots.
   - Whenever narration names a real-world or anime reference (e.g., Colonel John Stapp rocket sled, fighter pilot, Hoover Dam, Gojo's Infinity), show a dedicated visual of it at that exact beat.
   - **Zero Duplicate Assets or Repeated Lines (`pre_flight_qa.py`):** Every shot must use a unique `viewport` asset (`len(viewports) == len(set(viewports))`) and unique spoken phrases—never reuse the same image, 3D scene, or clip twice in one episode.
7. **TTS Spoken-Unit & Hook Clarity:**
   - Spell out spoken units in TTS scripts (`"miles per hour"`, `"kilopascals"`, `"G-force"`, never `"mph"`).
   - Cold hooks must establish an unnamed human subject (`"Imagine someone..."`) before revealing the anime character.
8. **Hybrid 3D & Pre-Built Asset Library (`_assets_3d/manifest.json` + HyperFrames):**
   - **4,812 CC0 `.glb` models** (`_assets_3d/kenney/3d/` across 49 categories: cars, buildings, city grids, roads, trains, weapons, space stations, characters, nature, factories) are indexed in `_assets_3d/manifest.json`.
   - **No Blender `bpy` in Automated Renders:** Render `4–15s` 3D/motion sub-shots locally via `HyperFrames` (`heygen-com/hyperframes@hyperframes`, telemetry disabled) + Three.js WebGL2 loading `.glb` assets from `_assets_3d/`, and stitch into the master timeline with `Manim CE` + `FFmpeg`.

---

## 8. Improvised `$0` Quality Stack (2× Veo/Flow + Manim + Colab T4 FP16 Audio)

* **Hero Video (`$0`):** `2×` Jio Google AI Pro IDs (`6–10` Veo clips/day on `gemini.google.com` + `2,000` monthly Flow credits on `labs.google/flow`).
* **Procedural Motion (`$0`):** `Manim CE` (`1080p60` full scenes for Applied Engineering, or `config.transparent = True` alpha HUD overlays on Veo/Parallax for Anime-Science).
* **Frontier Audio on Colab T4 (`15 GB` VRAM, `$0`):** Run **`workflows/colab_t4_audio_gen.py`** (`Chatterbox 500M FP16` / `Qwen3-TTS 1.7B FP16` + `faster-whisper large-v3 float16`) on Free Colab T4 so audio runs at full precision with zero 6 GB VRAM compromises.
