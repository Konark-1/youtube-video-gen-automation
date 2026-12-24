# Standard Operating Procedure (`SOP.md`) — `youtube-video-gen-automation`

> **Purpose:** Minimize mistakes, wasted Colab Compute Units, and retention/policy failures across every episode (`ep-01`–`ep-20`).  
> **Rule:** Never skip a **HUMAN CHECKPOINT**. Every stage states **Which Agent/Tool Executes** and **What You Analyze & Instruct**.

---

## Stage 0 — Pre-Flight & Channel Hygiene (Once Before Ep-01)
* **Agent/Tool:** **BrowserOS Neo** (`neo_yt_studio_upload.js`) + **YouTube Studio**
* **Actions:**
  * Country = `India` · Language = `English (United States)` · Upload slot = `14:30–16:00 UTC` (`8:00–9:30 PM IST`).
  * Create **Shared Google Drive Folder** shortcutted into both `colabA` (`konarkofficial@gmail.com`) and `colabB` (`konarksesto@gmail.com`) `MyDrive`.
  * Generate master `_templates/style_master.png` using **Nano Banana 3 via `browseros-neo`**.
* **🟢 CHECKPOINT 0 (You):** Verify both Drive shortcuts resolve, `style_master.png` matches `#070B12` + cyan/amber aesthetic, and `EPISODE_TRACKER.md` has the next episode row ready.

---

## Stage 1 — Concept, Hook & Elastic Script (`8:30–13:30`)
* **Agent/Tool:** **Antigravity (`Hydrogen` / `research`)**
* **Actions:**
  * Draft `script.md` in **Elastic Value-Density (`8:30–13:30`)** (never pad a 6-min topic).
  * Build **0:00–0:35 Cold Hook** (Frame-1 thumbnail echo + `0:15–0:25` `"But here's the catch"` re-hook, zero intro logos).
  * Place **Ad-Safe Retention Hinges** at `~2:30`, `~5:45`, and `~8:30` (open-loop cliffhanger + explicit `[HINGE_SILENCE: 0.9s]` marker for mid-roll fill).
  * Keep first 60s + title/thumbnail **100% free** of edgy slang, violence, or sensitive keywords (avoids Yellow-Icon Limited Ads).
  * Include 1–2 deadpan **vector meme** beats (`1.0–2.0s` each) + `9:50` end-screen curiosity bridge (ban *"thanks for watching"*, *"in conclusion"*, *"like and subscribe"*).
* **🟢 CHECKPOINT 1 (You Analyze & Instruct):** Read `script.md`, verify facts/numbers (zero LLM hallucinations), approve Title (`<55 chars`) + Thumbnail concept, and instruct `"Proceed to VO & Alignment"`.

---

## Stage 2 — Human VO + Local RTX 4050 Audio Prep
* **Agent/Tool:** **You (Mic)** → **Local RTX 4050 (`workflows/local_rtx4050_audio.py`)**
* **Actions:**
  1. Record full VO in one sitting + **10s silent room tone** → save to `episodes/ep-XX/audio/`.
  2. Run `local_rtx4050_audio.py trim` (`>400ms → 160ms`), **manually preserving `0.8–1.1s` silence at `[HINGE_SILENCE]` chapter markers**.
  3. Run `local_rtx4050_audio.py align` (`faster-whisper` `int8` with `initial_prompt` for anime/math nouns) → exports `alignment.json` + `captions.srt`.
  4. Generate any low/mid foley via `local_rtx4050_audio.py sfx` (`audioldm2`), pair with 48 kHz CC0 `.wav` clicks/meme stings, and generate any `F5-TTS` own-voice/character lines.
* **🟢 CHECKPOINT 2 (You Analyze & Instruct):** Listen to `vo_trimmed.wav` + spot-check `alignment.json` timestamps on key numbers/anime nouns. Confirm `0.8–1.1s` pauses exist at `~2:30` and `~5:45`.

---

## Stage 3 — Manifest Sharding & First 30-Second Pilot Test (Mandatory Before Full Render!)
* **Agent/Tool:** **Local (`workflows/shard_and_merge.py` + `zero-render` + `stitch_video.py`)**
* **Actions:**
  1. Generate `prompts.json` synced to `alignment.json` (`-60ms` visual lead, error-diffusion `24fps` frame math).
  2. Run `python workflows/shard_and_merge.py shard --prompts prompts.json --manifest manifest.json`.
  3. Render **ONLY the first 30 seconds (`shot_001`–`shot_006`)**: T4 Flux stills + `zero-render` HUDs + 1–2 L4 hero clips + audio mix → `final/pilot_30s.mp4`.
* **🟢 CHECKPOINT 3 (You Watch & Verify First 30s):** Watch `pilot_30s.mp4` on your phone/desktop. Verify:
  * Frame 1 matches Thumbnail promise immediately?
  * Audio/SFX hits on exact visual frame (no lag, no `1–4 kHz` vocal masking)?
  * Dark `#070B12` backgrounds match between `zero-render` and AI clips (`bt709`, zero grey jump)?
  * Mobile `52px` labels readable inside `.yt-safe-zone`?
  * **Only after you approve `pilot_30s.mp4`**, instruct `"Proceed to full T4 + L4 batch"`.

---

## Stage 4 — T4 Stills Generation & QA (Before Spending L4 Units)
* **Agent/Tool:** **Colab T4 (`colabA`)** via **`colab-mcp`** (`FLUX.1-schnell`)
* **Actions:** Generate all ~35–40 stills into Shared Drive `stills/` using locked `STYLE_SUFFIX` & `NEGATIVE_PROMPT`.
* **🟢 CHECKPOINT 4 (You Inspect Stills):** Visually scan `stills/` for extra limbs, garbled text, or style drift. Re-roll only the bad stills on T4 (~0.02 units each) **before** spinning up 2× L4.

---

## Stage 5 — Distributed 2× L4 Silent Hero Video Generation
* **Agent/Tool:** **Colab L4 (`colabA` + `colabB`)** via **`colab-mcp`** (`workflows/colab_l4_hero_gen.py`)
* **Actions:**
  * `colabA` (`konarkofficial@gmail.com`) runs `--worker colabA --out-dir .../out_A` (even hero shots).
  * `colabB` (`konarksesto@gmail.com`) runs `--worker colabB --out-dir .../out_B` (odd hero shots).
  * Atomic `.tmp.mp4` → `ffprobe` → `.done.json` SHA-256 writes; trim LTX `133` frames to `4..125` (`24fps` CFR `bt709` silent).
* **🟢 CHECKPOINT 5 (Automated + You):** Run `python workflows/shard_and_merge.py merge` to verify 100% of clips pass SHA-256 + `ffprobe` resolution checks, and spot-check `clips/` for any morphing.

---

## Stage 6 — Final Assembly, Automated QA Gate & Upload
* **Agent/Tool:** **Local RTX 4050 (`stitch_video.py` + `quality_check.py`)** → **BrowserOS Neo (`neo_yt_studio_upload.js`)**
* **Actions:**
  1. Run `stitch_video.py` (J/L-cuts `400ms`, pre-punchline music drops, `1–4 kHz` vocal pocket EQ, single master `-14 LUFS` / `-1.0 dBTP`).
  2. Run `python workflows/quality_check.py --ep-dir ...` (verifies manifest, `1.0–2.0s` meme AV pairs, banned outro regex, `1920x1080` `24/1` CFR `bt709`, `48 kHz` stereo, `-14 LUFS`).
  3. Upload as **Private Draft** via `neo_yt_studio_upload.js` (explicitly setting `hasPaidProductPlacement` + `containsSyntheticMedia`).
* **🟢 CHECKPOINT 6 (You Final Publish):**
  * Upload `captions.srt` + paste `chapters.txt`.
  * Set **Manual Mid-Roll Slots** on the `~2:30`, `~5:45`, `~8:30` silent hinges (+ keep YouTube Auto Mid-Rolls ON).
  * Check **"Yes" (Altered or synthetic content)** if photorealistic LTX clips are used.
  * Attach **Test & Compare** thumbnails + End-Screen video (`T-15s`).
  * For any `9:16` funnel Shorts: **UNCHECK "Publish to subscriptions feed and notify subscribers"**.
  * Schedule for `14:30–16:00 UTC` (`8:00–9:30 PM IST`), then delete `.cache/` after confirming live playback.
