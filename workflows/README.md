# Studio Scripts & Pipelines (`workflows/`)

> **Canonical Briefing:** [`../00_START_HERE.md`](../00_START_HERE.md) · **Master SOP:** [`../SOP_V2_STUDIO.md`](../SOP_V2_STUDIO.md)  
> *Ignore `workflows/_legacy/` — deprecated v1 scripts kept only for history.*

## Active v2 Scripts

| Script | Purpose |
| :--- | :--- |
| **`sfx_engine.py`** | **Diegetic SFX & 3-Stem Audio Engine:** Searches `7,863` CC0 files (`E:\BlenderStudio\sfx\free-sfx-library\`) + `custom/`, detects transient `sync_ms`, synthesizes layered `pedalboard` fallback SFX, mixes `VO` + **unburied** `SFX` + ducked `BGM` to **`-14.0 LUFS / ≤-1.0 dBTP`** (`48 kHz`). |
| **`captions_kinetic.py`** | `faster-whisper` (`large-v3-turbo`, CUDA `int8`) word-level `words.json` + word-highlighted `kinetic.ass`. |
| **`qa_3d_probe.py`** | **Mandatory pre-render gate** for Three.js `r188` scenes (errors, NaN matrices, `Box3` grounding, motion, determinism + `2×2` contact sheet PNG). |
| **`sync_3d_runtime.py`** | Copies pinned offline `three@0.188.0`, `gsap`, `simplex-noise` (`_libs_3d/`) and PBR/HDRIs (`_assets_pbr/`) into HyperFrames scenes (zero CDN calls). |
| **`fetch_pbr_assets.py`** | Downloads CC0 Poly Haven HDRIs & PBR texture sets. |
| **`colab_t4_free_video_gen.py`** | Turing T4 (`SM75`) safe quantized video gen (`LTX-2.5-GGUF` Q3_K_M / `Wan2.2-TI2V-5B-Turbo-GGUF` Q8_0, `FP16`, SDPA, 3-stage split). |
| **`compositor.py`** | Non-Veo MP4 + HUD A/V duration alignment (`setpts` / `tpad`). |
| **`pre_flight_qa.py` / `quality_check.py`** | Anti-PPT, still-hold, duplicate, hook, and codec checks. |
| **`neo_yt_studio_upload.js`** | BrowserOS Neo YouTube Studio draft uploader (enforces account isolation & Unlisted/Private gate). |
| **`brand_tokens.py` / `pip_annotator.py` / `shard_and_merge.py` / `stitch_video.py`** | Shared brand tokens, overlays, sharding, and FFmpeg assembly utilities. |

## Quick SFX Commands
```powershell
python workflows/sfx_engine.py search "gunshot" --max-dur 3.0 -n 10
python workflows/sfx_engine.py build-core-kit
python workflows/sfx_engine.py mix --cues sfx_cues.json --duration 60 --vo vo.wav --bgm bgm.wav --out master_audio_spine.wav
```
