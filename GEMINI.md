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
3. **Locked AI Model Stack (Improvised `$0` Quality-First Stack):**
   - **Hero Video (`2×` Jio Gemini Pro Web/Flow Veo):** `6–10` free Veo clips/day across both IDs + `2,000` monthly Flow credits (`labs.google/flow`) for 8s–10s frontier video clips.
   - **Motion Graphics & Math (`60fps` Local):** `Manim CE` (`1080p60` full scenes for Applied Engineering, or `config.transparent = True` alpha HUDs overlaid on Veo/Parallax for Anime-Science).
   - **Stills & 2.5D Parallax (Local RTX 4050):** `Lykon/dreamshaper-8` (`FP16`, `1344×768` / `960×544` + FG/BG parallax split; **never** static PPT slides or blurry `640×360` AnimateDiff).
   - **Frontier Audio (Colab T4 `15 GB` FP16 Primary / Local RTX 4050 Fallback):** `Chatterbox 500M` (`FP16` with `exaggeration` control) or `Qwen3-TTS 1.7B` (`FP16`/`Q8_0`) + `faster-whisper large-v3` (`float16`) on Colab T4 (`workflows/colab_t4_audio_gen.py`), with local `Kokoro-82M` as fast offline fallback.
   - **BANNED Models:** `MMAudio` (`CC-BY-NC-4.0` non-commercial), `640×360` SD 1.5 `AnimateDiff` upscaled to 1080p, raw copyrighted anime clips/manga scans (DMCA risk).
4. **Strict Audio-First Execution Order:**
   1. Script + Human VO (`audio/`) → 2. `local_rtx4050_audio.py trim` → `align` → 3. `shard_and_merge.py shard` → 4. T4 Flux stills (`stills/`) + `zero-render/` → 5. Dual L4 `colab_l4_hero_gen.py` (`out_A/`, `out_B/`) → 6. `shard_and_merge.py merge` → `stitch_video.py` (`-14 LUFS`).
