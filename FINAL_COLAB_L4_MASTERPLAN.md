# Finalized YouTube Masterplan: High-Reach Forensic Anime Science + 2-Account L4 Sharding

> **Status:** Finalized via Hydrogen Extra-High Multi-Pass Research & Red-Team Audit.  
> **Primary Goal:** Maximum CTR & browse velocity to clear **1,000 subs + 8,000 watch hours (Feb 2027 YPP gate)** fast, with **zero DMCA/Content ID strikes** and **zero YPP "Inauthentic Content" demonetization**.  
> **Compute Budget:** 2× Google Colab Pro (`konarkofficial@gmail.com` = `colabA`, `konarksesto@gmail.com` = `colabB` → **200 Compute Units/month**, **$0 paid video API**).

---

## 1. Finalized Niche & Format: "Forensic Anime Science & Systems"

* **Why This Wins Over Both Pure Engineering & Raw Anime Remakes:**
  * Pure Engineering (`$12–$22` RPM) suffers **2–4% cold-start CTR** at 0 subscribers.
  * Raw "Manga Brought to Life" / "1980s Dark Fantasy" (`$1.50–$4` RPM) gets **DMCA-struck** by Shueisha/Toei/Kadokawa, flagged as **Inauthentic Content**, and suffers severe L4 action drift.
  * **Forensic Anime Science & Systems** (*e.g., "Why ODM Gear Would Instantly Kill Levi", "The Terrifying Math Behind Gojo's Infinity", "How the Rumbling Would Destroy Earth's Atmosphere"*) captures **8–12%+ anime fandom CTR** while classifying as **Education/Science-adjacent** (`$5–$10+` Tier-1 RPM).
* **Mandatory DMCA & YPP Safety Rules:**
  1. **Zero raw anime clips & zero traced manga scans** (nothing for Content ID to match).
  2. **Non-Infringing Visual Proxies:** Use `zero-render` biomechanical/physics HUDs + Flux stills + L4 I2V clips featuring **generic, unbranded archetypes** (e.g., an unbranded cloaked scout, a glowing cyan distortion sphere) rather than copyrighted character likenesses.
  3. **100% Real Human Voiceover** (cleaned & normalized to `-14 LUFS` in `workflows/stitch_video.py`).
* **Channel Settings (India-to-Tier-1, Zero VPN):**
  * **Channel Country:** `India` (matches Indian AdSense, PAN, and **Form W-8BEN** for 15% US DTAA withholding).
  * **Language:** `English (United States)` | Upload slot: **14:30–16:00 UTC** (`8:00–9:30 PM IST`).

---

## 2. Finalized 10-Minute Video Architecture

* **Runtime:** **9:45 – 10:30** (2 mid-roll slots at ~3:30 and ~7:00).
* **Visual Mix:**
  * **55% `zero-render` HTML/JS HUDs & Diagrams (~5.5 min):** Reusable templates for force vectors, anatomy/energy diagrams, and kinetic stats (*0 Compute Units*).
  * **30% Flux.1-schnell Stills + 2.5D Pan/Zoom (~3.0 min):** ~40 stills generated on a single T4 (`~0.9 units`, ~20 mins) and QA-approved **before** any L4 video run.
  * **15% Unified L4 I2V Hero Clips (~1.5 min = 18 × 5s clips):** Generated strictly via **Image-to-Video (I2V)** from approved Flux stills.

---

## 3. Distributed 2-Account Colab L4 Architecture (Zero Conflict)

* **Model Decision:** **1 Unified Model (`LTX-Video` / `LTX-2.3 FP8 Distilled ≤720p`)** sharded 50/50 across both L4 accounts (`colabA` & `colabB`) rather than 2 different models. This gives **2× wall-clock speed (~25 mins total)** and **zero aesthetic mismatch** between cuts. *(Reserve `Wan 2.2 TI2V-5B` strictly as a manual fallback if a specific shot fails 2 retries.)*
* **Deterministic Sharding & Merge Protocol (`workflows/shard_and_merge.py`):**
  1. **Shard:** `python workflows/shard_and_merge.py shard --prompts prompts.json --manifest manifest.json` assigns `shot_001`…`shot_N` and splits hero clips via `hero_index % 2` (`colabA` = even, `colabB` = odd).
  2. **Isolated Execution:** `colabA` (`konarkofficial@gmail.com`) writes only to `out_A/` and `colabB` (`konarksesto@gmail.com`) writes only to `out_B/` using `workflows/colab_l4_hero_gen.py` with atomic `.done.json` SHA-256 markers (safe, idempotent resume on disconnect).
  3. **Pre-Flight Merge:** `python workflows/shard_and_merge.py merge` verifies 100% of shots exist with matching checksums and zero duplicates, copies them into `clips/`, and feeds `workflows/stitch_video.py`.
