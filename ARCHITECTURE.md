# `youtube-video-gen-automation` — System Architecture

> **Canonical Specs:** [`PRODUCTION_STANDARDS_BIBLE.md`](PRODUCTION_STANDARDS_BIBLE.md) · [`GEMINI.md`](GEMINI.md) · [`FINAL_COLAB_L4_MASTERPLAN.md`](FINAL_COLAB_L4_MASTERPLAN.md)

---

## 1. End-to-End Pipeline Architecture

```mermaid
flowchart TD
    A["1. Script & Hook Design (0:00 Frame-1 Echo + 0:15 Re-Hook + Nested Loops + Mid-Rolls)"] --> B["2. Human VO + 10s Room Tone (Local Mic)"]
    B --> C["3. Local RTX 4050 Stage 1: trim (>400ms->160ms) + faster-whisper (alignment.json + captions.srt)"]
    C --> D["4. Template Image: Nano Banana 3 via browseros-neo -> _templates/style_master.png"]
    C --> E["5. Manifest & Shard: shard_and_merge.py shard -> manifest.json (error-diffusion 24fps frames)"]
    D --> F["6. Colab T4: FLUX.1-schnell Stills (~40 stills, locked palette) -> Human QA"]
    E --> F
    F --> G1["7A. Colab L4 (colabA): LTX-Video Silent I2V -> out_A/"]
    F --> G2["7B. Colab L4 (colabB): LTX-Video Silent I2V -> out_B/"]
    E --> H["8. Local zero-render HTML/JS HUDs + Vector Memes (1.0-2.0s AV)"]
    C --> I["9. Local RTX 4050 Audio Bus: F5-TTS Character/Punch-ins + AudioLDM2 Beds + 48kHz CC0 SFX/Meme Audio"]
    G1 --> J["10. shard_and_merge.py merge (SHA-256 + ffprobe) -> clips/"]
    G2 --> J
    H --> K["11. stitch_video.py: 24fps bt709 Concat + J/L-Cuts + 1-4kHz Vocal Pocket + -14 LUFS Master"]
    I --> K
    J --> K
    K --> L["12. quality_check.py (Manifest, Hook, AV Sync, Codec, -14 LUFS Gate)"]
    L --> M["13. YouTube Studio Private Draft (neo_yt_studio_upload.js)"]
```

---

## 2. Core Architectural Modules

### A. Hook Strategy & Retention Engine
* **0:00–0:15 (Frame-1 Thumbnail Echo):** `shot_001` must visually match `thumbnail.png` (both graded from the same `FLUX` / `Nano Banana 3` anchor). Zero intro logos.
* **0:15–0:25 (The Re-Hook):** Counter-intuitive twist before Act 1 (`rehook_ms_max <= 25000`).
* **Nested Open Loops & Mid-Roll Bridges:** `midroll_bridges` enforced near `3:20` (`200000ms`) and `6:50` (`410000ms`), plus a `9:50` end-screen curiosity bridge (bypasses *"thanks for watching"* drop-off cliffs).

### B. Template Image Generation (`Nano Banana 3` via `browseros-neo`)
* **Purpose:** Before generating episode stills on T4, use **Nano Banana 3** via **`browseros-neo`** to generate the channel's master visual style/archetype template (`01-flagship-ip-channel/_templates/style_master.png`) and recurring non-copyrighted character/HUD reference sheets.
* **Why:** Locks consistent lighting (`#070B12` abyss + cyan/amber rim light), composition, and anime-science aesthetic across all 20 episodes without copyrighted character likenesses.

### C. Full Audio-Visual Layering (Narrator + Character Voices + Memes + SFX)
* **Main Narrator:** Single consistent **Human VO** (single sitting + 10s room tone).
* **Own-Voice Retakes (`F5-TTS`):** `highpass=f=80` + `-45 LUFS` room-tone blend + `15ms` `acrossfade`.
* **Anime Character Voices (Optional Dialogue/Cutaways):** Generated locally on RTX 4050 via `F5-TTS` / `Chatterbox Turbo` using **original, non-copyrighted synthetic character voice references** (distinct from the main narrator), paired with a matching `zero-render` / `LTX-Video` character visual.
* **Meme Audio-Visual Pairs (Mandatory AV Rule):** Every meme (`type: "vector_meme"`) **must** have both a visual (`zero-render` SVG/Nano Banana 3 template, `1.0–2.0s`) **and** a paired 48 kHz CC0 audio sting (`sfx_path` + `peak_offset_ms`).
* **Audio Bus Rules (`48 kHz stereo pcm_s16le`):**
  * `audioldm2` (16 kHz) restricted strictly to low/mid rumbles, wind, and distant impacts.
  * 48 kHz CC0 `.wav` used for crisp UI clicks, snaps, and risers.
  * `1–4 kHz` vocal clarity pocket (`equalizer=f=2200:t=q:w=1.2:g=-3.5`) on music+SFX bus.
  * J/L-cuts (`400ms`), pre-punchline music drops (`-400ms`), and single master `loudnorm=I=-14:TP=-1.0:LRA=7`.

### D. Distributed 2-Account Colab Compute (`colabA` + `colabB`)
* **T4 (`colabA`):** Generates ~40 `FLUX.1-schnell` stills (`stills/`), QA-approved before L4 runs.
* **2× L4 (`colabA` = `konarkofficial@gmail.com`, `colabB` = `konarksesto@gmail.com`):** Sharded 50/50 by `hero_index % 2` via `shard_and_merge.py` using 1 unified silent `LTX-Video` model (`1280x704` → `crop=1248:702:16:0,scale=1920:1080:flags=lanczos`, `24fps` CFR, `bt709`, `133` frames trimmed to `4..125`).

### E. Automated Quality Checks (`workflows/quality_check.py`)
Every episode must pass `quality_check.py` before YouTube Studio upload:
1. **Manifest & Hook Gate:** Validates `shot_001` hook, `<=10s` pattern interrupts, `1.0–2.0s` meme AV completeness (both visual + audio present), and banned outro phrases absent from `alignment.json`.
2. **Video Stream Gate (`ffprobe`):** Verifies `1920x1080`, `24fps` CFR, `h264`, `yuv420p`, `bt709`, and non-zero frames.
3. **Audio Master Gate (`ffmpeg volumedetect` / `ebur128`):** Verifies `48 kHz` stereo audio stream, integrated loudness near `-14 LUFS`, and true peak `<= -1.0 dBTP`.
