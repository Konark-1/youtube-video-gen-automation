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
3. **Locked AI Model Stack (Do Not Substitute Without Asking):**
   - **Stills (Colab T4, 15 GB):** `black-forest-labs/FLUX.1-schnell` (4 steps, QA-approved before L4 runs).
   - **Hero Video (2× Colab L4, 24 GB, sharded 50/50):** 1 unified model `Lightricks/LTX-Video-0.9.5` (silent I2V from approved Flux stills, `1280x704` → crop/scale `1920x1080` `24fps` CFR `bt709`).
   - **Local Audio (RTX 4050, sequential stages):** **Quality-First (prefer `Q8_0`/`FP16` over `Q4_K`, `medium.en` over `small.en`)** — `Kokoro-82M` / `Qwen3-TTS 1.7B (Q8_0)` / `Chatterbox (FP16)` → `faster-whisper` (`medium.en`) → `cvssp/audioldm2` (`fp16`, low/mid foley only) + 48 kHz CC0 SFX.
   - **BANNED Models:** `MMAudio` (`CC-BY-NC-4.0` non-commercial), `Kokoro` / preset TTS (YPP Inauthentic Content risk), raw copyrighted anime clips/manga scans (DMCA risk).
4. **Strict Audio-First Execution Order:**
   1. Script + Human VO (`audio/`) → 2. `local_rtx4050_audio.py trim` → `align` → 3. `shard_and_merge.py shard` → 4. T4 Flux stills (`stills/`) + `zero-render/` → 5. Dual L4 `colab_l4_hero_gen.py` (`out_A/`, `out_B/`) → 6. `shard_and_merge.py merge` → `stitch_video.py` (`-14 LUFS`).
