# 20-Episode Production Tracker (`01-flagship-ip-channel`)

**Format:** Forensic Anime Science & Systems (`9:45–10:30` `16:9` + `2–3×` `9:16` Shorts)  
**Pipeline Order (Audio-First):**
1. `script.md` + Human VO → `audio/` (+ Faster-Whisper timestamps on RTX 4050)
2. `prompts.json` → `python workflows/shard_and_merge.py shard` → `manifest.json`
3. T4 Stills (`stills/`) + Local `zero-render/` HUDs (reusing `_templates/zero-render/`)
4. Dual L4 Silent Hero Clips (`colabA` → `out_A/`, `colabB` → `out_B/`)
5. `python workflows/shard_and_merge.py merge` → `clips/` → `stitch_video.py` → `final/`

---

| Ep | Folder | Topic / Title | Status | VO + Whisper | Stills (T4) | L4 Shards (`A`/`B`) | Merged & Stitched | Published |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 01 | `episodes/ep-01` | Why Real ODM Gear Fails in 0.2 Seconds | Pilot 30s | ☐ | ☐ | ☐ | ☐ | ☐ |
| 02 | `episodes/ep-02` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 03 | `episodes/ep-03` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 04 | `episodes/ep-04` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 05 | `episodes/ep-05` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 06 | `episodes/ep-06` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 07 | `episodes/ep-07` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 08 | `episodes/ep-08` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 09 | `episodes/ep-09` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | `episodes/ep-10` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 11 | `episodes/ep-11` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 12 | `episodes/ep-12` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 13 | `episodes/ep-13` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 14 | `episodes/ep-14` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 15 | `episodes/ep-15` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 16 | `episodes/ep-16` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 17 | `episodes/ep-17` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 18 | `episodes/ep-18` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 19 | `episodes/ep-19` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
| 20 | `episodes/ep-20` | *TBD* | Planned | ☐ | ☐ | ☐ | ☐ | ☐ |
