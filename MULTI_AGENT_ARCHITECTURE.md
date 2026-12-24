# MULTI_AGENT_ARCHITECTURE.md — Zero-Dollar Multi-Agent Studio System (v2.1)

> **Enhanced & Red-Teamed via Gemini Helium (`Extra High` Thinking, `BrowserOS Neo` Protection Layer Verified).**  
> **Target Runtime:** **≥ `8.2 min` (`492.0s` / `14,760 frames` @ `30 fps CFR`)** · **Draft Target:** **`9:30–10:30` (`570–630s` / `17,100–18,900 frames`)** so trims never drop under mid-roll eligibility.  
> **Local PC:** Windows 11 · **RTX 4050 (`6 GB VRAM`)** · `gpu.lock` & `vault_commit.lock` (`filelock` mutex).

---

## 1. Red-Team Audit — Top 6 Multi-Agent Failure Modes & Hard Mitigations

| # | Failure Mode | Root Cause | Hard Engineering Mitigation |
| :-: | :--- | :--- | :--- |
| **1** | **Parallel Local GPU OOM** | Blender Cycles + Three.js WebGL + Whisper CUDA running concurrently on `6 GB` VRAM | **Strict `gpu.lock` Mutex (`filelock`):** Only **ONE** heavy local GPU job holds `E:\BlenderStudio\asset_library\_locks\gpu.lock`. Audio alignment/SFX mixing (`W3-D`) runs **CPU-only** in parallel! |
| **2** | **Audio–Animation Drift** | Running audio & animation simultaneously with unaligned clocks | **Two-Phase Clock Lock:** Lock VO timestamps FIRST (`W1.5: vo_alignment.json` → `episode_blueprint.locked.json`). Animation workers emit `impact_events*.json`; `W4` reconciles exact `sync_ms` transients via `sfx_engine.py` before final mux. |
| **3** | **Duration Shortfall (`< 8.2 min`)** | Fast cuts, trims, or failed shots push master under `492s` (loses mid-roll ads!) | **Buffer Draft Floor:** `validate_blueprint.py` enforces **`>= 540s` (`16,200 f`) in DRAFT** and **`>= 492s` (`14,760 f`) LOCKED**, plus contiguous frames (`shots[i].start == shots[i-1].end`). |
| **4** | **Duplicate Assets / Variant Collisions** | Parallel subagents regenerate the same tree/room or save `room_final_2.blend` | **Canonical Regex ID + `vault_commit.lock`:** `^(env|room|prop|char)\.<group>.<name>.<variant>.v[0-9]{2}$`. Separate **`base/` geometry** from lightweight **`variants/<name>/variant.json`** (color/season/PBR swap — zero duplicate MBs!). |
| **5** | **Loop / Freeze / Wrong-Direction AI Clips** | Subagent pads short Veo/Flow clip with `tpad` or flips direction | **Schema + FFmpeg Hard Ban:** `allow_loop == allow_freeze == allow_tpad == false` in `episode_blueprint.json`. `axis_lock_group` forces consistent **`L→R`** motion across consecutive cuts. `FAIR_USE_REF <= 3.5s`, muted `-an`. |
| **6** | **Context Bloat & `BrowserOS Neo` Tab Collisions** | Parent pastes huge JSON/logs or spawns 20 shot-agents / colliding browser tabs | **Engine-Batched Workers + Path-Only Cards:** 1 parent orchestrator (`Hydrogen Medium`) dispatches **1 `task_card.json` per engine**, reads **≤12-line JSON receipt**. `BrowserOS Neo` runs serialized queue (`1` tab group). |

---

## 2. Exact Multi-Agent DAG & Crash-Resume State Machine

```mermaid
flowchart TD
    W0["W0: Pre-Flight (SEQ, 0 LLM)\nChecks E:\ free, core_kit, MCPs, locks"] --> G0{"G0: run_state.json"}
    G0 --> W1["W1: Scout & Director (SEQ)\nHelium Extra High (BrowserOS Neo) + yt-viral/swipe.py + rea-video\nTitle/Thumb lint (yt-package/title.py) + Hook score (yt-script/hookscore.py)"]
    W1 --> G1{"G1: episode_blueprint.v1.json\n>= 540s Draft Floor"}
    G1 --> W15["W1.5: VO Record/TTS + faster-whisper (SEQ)\nLocks exact audio-first clock"]
    W15 --> G15{"G1.5: vo_alignment.json\n+ episode_blueprint.locked.json (>= 492s)"}

    G15 --> W2A["W2-A: CC0 API Fetch\nPoly Haven / ambientCG / Sketchfab CC0"]
    G15 --> W2B["W2-B: Cloud 3D Batch\nKaggle/Colab T4 (TripoSG / Hunyuan3D India OK)"]
    G15 --> W2C["W2-C: BrowserOS Neo\nNano Banana ortho / TRELLIS.2 HF / Meshy Free"]
    G15 --> W2D["W2-D: Local 4050 (gpu.lock)\nTripoSR MIT draft props"]

    W2A & W2B & W2C & W2D --> G2{"G2: vault_commit.lock\nresolved_assets_manifest.json + asset_licenses.md"}

    G2 --> W3A["W3-A: Blender 5.3.1 (gpu.lock)\nMCP :9876 -> PNG seq + blockouts + impact_events.json"]
    G2 --> W3B["W3-B: AI Video Gen (BrowserOS Neo)\nGoogle Flow / T4 GGUF (NO loops/freezes, L->R)"]
    G2 --> W3C["W3-C: HyperFrames / Three.js r188\nqa_3d_probe.py + impact_events_motion.json"]
    G2 --> W3D["W3-D: Audio & Diegetic SFX (CPU-only!)\nsfx_engine.py 3-stem + ambience + meme AV"]

    W3A & W3B & W3C & W3D --> G3{"G3: Mezzanine QC\n0 loops, 0 console errs, 0 silent actions"}
    G3 --> W4["W4: Reconcile -> 5-Stem/3-Stem Mix -> LUT -> Deep QC (SEQ)\nzscale m=bt709:r=limited + setparams + -14.0 LUFS / <= -1.0 dBTP"]
    W4 --> G4{"G4: >= 492s (8.2 min)\nepXX_master.mp4 + 4x4 contact sheet"}
    G4 --> W5["W5: Unlisted Upload -> HUMAN GATE -> Public\n-> autoclip + yt-shorts Flywheel + yt-chapters + yt-seo"]
```

### Crash-Resume Finite-State Machine (`run_state.json`)
`INIT → PREFLIGHT → BLUEPRINTED → CLOCK_LOCKED → ASSETS_READY → PRODUCING → RECONCILED → QC_PASSED → UNLISTED_REVIEW → PUBLISHED_ARCHIVED → SHORTS_DISPATCHED`
- Atomic write rule: `run_state.json.tmp → fsync() → os.replace()`.
- Selective retry: `≤ 2` retries per shot → auto-swap to `shot.fallback_engine` (`!= engine_owner`).
- Human rejection in `UNLISTED_REVIEW` re-runs **only dirty `shot_ids`**, never the whole episode!

---

## 3. Reusable Vault Directory Schema (`E:\BlenderStudio\asset_library\`)

> **Zero-Bloat Variant Rule:** Store **base geometry once** (`base/*.glb` or `*.blend`) and **lightweight JSON variants** (`variants/<variant>/variant.json`) for color tint, seasonal foliage swap, PBR override, or lighting mood.

```text
E:\BlenderStudio\asset_library\
├── asset_index.json              # Master searchable catalog (scored 0-100 before creating!)
├── _locks\                       # gpu.lock & vault_commit.lock (filelock mutex)
├── environments\
│   ├── trees\                    # oak, pine, japanese_maple, sakura, bamboo (color/season/LOD)
│   ├── plants\                   # ferns, bushes, vines, flowers
│   ├── grass\                    # meadow, dry_autumn, snow_dusted, stylized_blade
│   ├── rocks\                    # cliff, boulder, rubble, basalt
│   └── terrain\                  # mountain_ridge, city_street_kit, water_plane
├── rooms\
│   ├── modern\                   # studio, apartment, office, subway
│   ├── traditional\              # european_hall, wooden_dojo, stone_chamber
│   ├── japanese_washitsu\        # tatami_8mat, shoji_room, ryokan_corridor
│   ├── japanese_street\          # night_alley, shrine_path, crosswalk
│   ├── village\                  # taisho_village, wooden_hut, courtyard
│   ├── industrial\               # warehouse, foundry, bunker, bridge
│   └── scifi_lab\                # wind_tunnel, telemetry_deck, containment
├── props\
│   ├── weapons\                  # katana, blades, firearms, projectiles
│   ├── vehicles\                 # maglev, naval_ship, jet, car
│   ├── electronics\              # sensors, oscilloscopes, monitors
│   ├── furniture\                # desks, chairs, shelves, tatami_table
│   ├── machinery\                # turbines, pistons, cranes
│   └── aerospace\                # NASA GLBs (Apollo LM, JWST, Space Shuttle)
└── characters\
    ├── avatars\                  # multi-expression circular creator avatar
    ├── silhouettes\              # unnamed mystery human rigs (hook shots)
    └── dummies\                  # biomechanical cutaway / crash-test figures
```

### Canonical Asset ID Regex & `asset_index.json` Entry
`^(env|room|prop|char)\.[a-z0-9_]+\.[a-z0-9_]+\.[a-z0-9_]+\.v[0-9]{2}$`
- Example: `env.foliage.japanese_maple.crimson_autumn_lod1.v01`
- Example: `room.japanese_washitsu.tatami_8mat.dusk_warm.v01` *(rooms include `interior_bounds_m`, `portal_openings[]`, and **`acoustic_room_tone_id`** linking directly to `E:\BlenderStudio\sfx\`!)*

### Reuse-vs-Create Cache-Hit Scoring (`0–100`)
- **`-999` (Hard Reject):** Missing `VERIFIED`, wrong engine, low-poly asset requested for `HERO_CLOSEUP`, or restricted license (`EU/UK/KR`) without override.
- **Weights:** Taxonomy match (`+35`), Jaccard tag overlap (`+25`), Biome/room style (`+10`), Season/palette (`+5`), Grounded `min_z=0` + `lod1` (`+15`), Safe license (`+10` CC0/MIT, `+6` CC-BY).
- **Anti-staleness:** `-15` if used in current ep, `-8` if used in prev ep *(exempt recurring lab anchor sets)*.
- **Thresholds:** **`>= 80` Exact Reuse** · **`55–79` Variant Patch (`variant.json`)** · **`< 55` Acquire Waterfall:** (1) Poly Haven / ambientCG / Sketchfab CC0 APIs → (2) Free commercial-safe Image-to-3D (`TRELLIS.2` MIT HF Space → `TripoSG` MIT T4 → `TripoSR` MIT 6 GB local → `Meshy Free` CC BY 4.0 untextured → optional `Hunyuan3D` India OK) → (3) Blender GeoNodes kitbuild (saved to vault!) → (4) Nano Banana 2.5D distant sky matte only.

---

## 4. Canonical `episode_blueprint.json` Contract

Validated by **`python workflows/validate_blueprint.py <path>`** before ANY rendering starts:
- `mode`: `"DRAFT"` (`>= 540.0s / 16,200 frames`) or `"LOCKED"` (`>= 492.0s / 14,760 frames` = **`8.2 min`**!).
- `shots[]`: contiguous frames (`shots[i].start_frame == shots[i-1].end_frame`), each declaring:
  - `shot_id`, `start_frame`, `end_frame`, `engine_owner` (`BLENDER_53` | `FLOW_VIDEO` | `THREE_R188` | `HYPERFRAMES` | `MANIM` | `FAIR_USE_REF`)
  - `fallback_engine` (`!= engine_owner`)
  - `allow_loop: false`, `allow_freeze: false`, `allow_tpad: false` (**hard-enforced!**)
  - `axis_lock_group` + `screen_direction` (`L_TO_R` | `R_TO_L` | `CENTER_PUSH` | `STATIC_DIAGRAM`)
  - `asset_ids[]` (canonical regex IDs referencing `asset_index.json`)
  - `audio_events[]` (`event`, `t`/`frame`, `gain_db`, `pan`, `is_meme_av` — **zero silent action shots!**)
- `FAIR_USE_REF` shots: **duration `<= 3.500s`**, original audio muted (`-an`).

---

## 5. Context-Saving Orchestrator Protocol (Hydrogen Medium Parent)

1. **Path-Only Delegation:** Parent NEVER pastes full blueprints, raw FFmpeg stderr, or SFX catalogs into chat. Subagents read files from disk and return **≤ 12-line JSON receipts**.
2. **Engine-Batched Queues (NOT 1 Agent per Shot):** Each Wave 3 worker iterates `work/<engine>/queue.jsonl` (`1 line = 1 shot`) with atomic status checkpoints and **2 local self-heal retries** before bubbling a 15-line error summary to Parent (which triggers `fallback_engine`).
3. **Free AI Studio Web Cap:** Max **2 `gemini-helium` Extra High calls/episode** (Call 1: trends + script + blueprint; Call 2: optional physics/hook red-team).
4. **Packaging & Script Quality Gate (`Jakeschincariol/youtube-agent-skill`, MIT — installed globally!):**
   - `yt-viral/swipe.py` (niche outlier multiplier over channel median)
   - `yt-script/hookscore.py` (scores opening hooks against 21 formulas before TTS!)
   - `yt-package/title.py` (lints title + thumbnail together for mobile cut, duplication & numbers!)
   - `yt-chapters/chapters.py` (validates YouTube chapter rules!)
   - `yt-retention/retention.py` (reads Studio retention CSV after launch!)
   - `yt-edit/deadair.py` (transcript dead-air EDL!)

---

## 6. Per-Subagent Skill Routing Matrix (100% Coverage, Zero Context Bloat)

> **Rule:** Never load all 97+ skills into one chat! Each Wave worker receives `"skills_to_load": [...]` inside its `task_card.json` and loads **ONLY** its own domain skills below — guaranteeing every enhancement skill we installed actually runs!

| Wave / Subagent | Mandatory Skills (Load on Start) | On-Demand Specialist Skills (Load Only If Shot Needs It) |
| :--- | :--- | :--- |
| **W1: Scout & Director** | `helium`, `browseros-neo`, `yt-viral`, `yt-script`, `yt-package`, `rea-video` | `yt-plan`, `yt-audit`, `style-sampling`, `reverse-any-video`, `brandkit` *(thumbnails/identity)* |
| **W2: Asset Scout & Vault** | `browseros-neo`, `blender-core`, `blender-asset-qa`, `threejs-asset-pipeline` | `blender-retopology-uv`, `blender-texture-baking`, `blender-game-optimization` *(LOD0/1/2)* |
| **W3-A: Blender `5.3.1` Hero** | `blender-core`, `blender-scene-setup`, `blender-lighting-lookdev`, `blender-pbr-materials`, `blender-camera-framing`, `blender-rendering`, `blender-compositing` | `blender-environment-kits` *(trees/plants/grass/rooms)*, `blender-geometry-nodes`, `blender-hardsurface-modeling`, `blender-simulation`, `blender-weather-fx` *(rain/night/fog)*, `blender-stylized-npr` *(anime cel)*, `blender-animation`, `blender-character-rigging`, `blender-clothing`, `blender-facial-shapekeys`, `blender-hair-grooming`, `blender-export-pipelines` *(`.glb` export)*, `camera_shakify` |
| **W3-B: AI Video Gen (Flow / T4)** | `browseros-neo`, `media-use` | `fixslop` *(tail-frame repair)* |
| **W3-C: HyperFrames / Three.js / Motion** | `hyperframes`, `hyperframes-registry`, `hyperframes-cli`, `threejs-fundamentals`, `threejs-lighting`, `threejs-materials`, `threejs-postprocessing`, `animation-basics`, `motion-design` | `threejs-shaders`, `threejs-animation`, `threejs-physics`, `threejs-geometry`, `threejs-loaders`, `threejs-labels`, `remotion-best-practices`, `remotion-create`, `remotion-captions`, `remotion-maps`, `remotion-elements`, `motion-canvas`, `motion-canvas-agent`, `lemo-opuscar`, `video-shotcraft`, `high-end-visual-design`, `remotion-to-hyperframes` |
| **W3-D: Audio, SFX & Foley** | `audio-sfx-foley`, `free-sfx`, `media-use` | `soundza-remotion`, `plinkfx`, `threejs-audio`, `yt-edit` *(deadair.py EDL)* |
| **W4: Assembly, QC & Polish** | `ffmpeg-skill`, `verification-before-completion` | `systematic-debugging` *(on retries/crashes)*, `blender-video-editing`, `yt-chapters`, `yt-seo` |
| **W5: Launch & Growth Flywheel** | `autoclip`, `yt-shorts`, `yt-chapters`, `yt-seo`, `browseros-neo` | `yt-retention` *(post-launch CSV)*, `yt-comment`, `yt-audit` |

### Quick Verification
- **24/28 `blender-*` skills** *(4 niche skills left optional: `blender-addon-development`, `blender-gaussian-splats`, `blender-pipeline-automation`, `blender-sculpting`)* · **15/18 `threejs-*` skills** *(excluding VR `webxr`/React wrapper/exporters unless needed)* · **11/11 `yt-*` skills** · **All audio/SFX skills (`audio-sfx-foley`, `free-sfx`, `soundza-remotion`, `plinkfx`, `media-use`)** · **All motion/video skills (`hyperframes*`, `remotion-*`, `motion-canvas*`, `animation-basics`, `motion-design`, `lemo-opuscar`, `video-shotcraft`, `rea-video`, `autoclip`, `ffmpeg-skill`, `style-sampling`, `reverse-any-video`)** · **Both QA discipline skills (`verification-before-completion`, `systematic-debugging`)** are now explicitly assigned to a wave!
- **Bonus Installed Tools:** `camera_shakify`, `fixslop`, `slaycamera-luts`, `filelock 4.6.1`, `pedalboard 0.9.26`, `pyloudnorm`, `faster-whisper`, `opencv-python-headless`.
