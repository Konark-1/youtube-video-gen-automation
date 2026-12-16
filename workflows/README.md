# Automated YouTube Content Pipeline (`workflows/`)

End-to-end automation for **Planning → Scripting → Prompting → Gemini Web Video Generation → FFmpeg Stitching → YouTube Studio Private Draft Upload** using **BrowserOS Neo** (no paid Gemini API key required).

---

## Files in This Folder
* **[`workflow.json`](file:///c:/Users/Konark%20Parihar/Desktop/YT/workflows/workflow.json):** Input argument schema (`project`, `episode_slug`, `topic`, `aspect_ratio`, `shots_count`, `account_email`, `paid_promotion`, `execute_browser`).
* **[`run_yt_pipeline.py`](file:///c:/Users/Konark%20Parihar/Desktop/YT/workflows/run_yt_pipeline.py):** Master Antigravity `run_workflow` script orchestrating all 5 phases.
* **[`neo_gemini_video.js`](file:///c:/Users/Konark%20Parihar/Desktop/YT/workflows/neo_gemini_video.js):** Verified BrowserOS Neo script for `gemini.google.com/app` (`Upload & tools` → `Create video` → `Landscape (16:9)` / `Portrait (9:16)` → `Video`).
* **[`stitch_video.py`](file:///c:/Users/Konark%20Parihar/Desktop/YT/workflows/stitch_video.py):** Local Python + FFmpeg (`8.0.1`) assembler that normalizes resolution/FPS (`24 fps`), mixes optional voiceover (`-14 LUFS`), and exports `final_upload.mp4`.
* **[`neo_yt_studio_upload.js`](file:///c:/Users/Konark%20Parihar/Desktop/YT/workflows/neo_yt_studio_upload.js):** Verified BrowserOS Neo script for `studio.youtube.com` that enforces account isolation, fills metadata + AI disclosure + Paid promotion, and saves as **Private** for your 60-second review.

---

## Account Isolation Setup (Your 2 IDs)

| Project | Google ID | YouTube Role | Gemini Pro Omni Access |
| :--- | :--- | :--- | :--- |
| **`01-flagship-ip-channel`** | `konarkofficial@gmail.com` | Flagship Brand Account (`16:9` + `9:16` funnel, AdSense/YPP) | Active in default BrowserOS Neo profile |
| **`02-bounty-promo-channel`** | `konarksesto@gmail.com` | Promo / Clipping Cashflow Channel (`9:16`, zero AdSense) | **Important:** Sign `konarksesto@gmail.com` into a dedicated Chrome/BrowserOS profile (or `/u/1` session) before running Project 02! Both `neo_gemini_video.js` and `neo_yt_studio_upload.js` verify `expectedEmail` and halt on mismatch so accounts never cross-contaminate. |

---

## How to Run

### 1. Dry-Run (Planning + Scripting + Prompting Only)
Tell Antigravity:
> *"Run `workflows/run_yt_pipeline.py` with `project="01-flagship-ip-channel"`, `episode_slug="ep-01"`, `topic="The 3mm Titanium Mistake That Almost Sunk a $2B Submarine"`, `shots_count=4`, `execute_browser=false`."*

Outputs saved under `01-flagship-ip-channel/episodes/ep-01/`:
- `episode_plan.json`
- `script.md`
- `prompts.json`

### 2. Full Automated Run (Includes Gemini Web Video Gen + Stitch + YouTube Private Draft)
Tell Antigravity:
> *"Run `workflows/run_yt_pipeline.py` with `project="01-flagship-ip-channel"`, `episode_slug="ep-01"`, `topic="..."`, `shots_count=4`, `execute_browser=true`."*

For **Project 02 (`konarksesto@gmail.com`)**:
> *"Run `workflows/run_yt_pipeline.py` with `project="02-bounty-promo-channel"`, `episode_slug="bounty-01"`, `topic="..."`, `aspect_ratio="9:16"`, `shots_count=2`, `account_email="konarksesto@gmail.com"`, `paid_promotion=true`, `execute_browser=true`."*

### 3. Standalone FFmpeg Stitch Command (Manual/Local Use)
```powershell
python workflows\stitch_video.py `
  --clips-dir "01-flagship-ip-channel\episodes\ep-01\clips" `
  --output "01-flagship-ip-channel\episodes\ep-01\final_upload.mp4" `
  --aspect-ratio 16:9
```
*(Add `--voiceover path\to\vo.mp3` to automatically duck Gemini ambient audio under your narration and normalize to `-14 LUFS`.)*
