# NEW_CHAT_LAUNCHPAD.md — First v2 Episode Kickoff (`ep-02+`)

> **Use this file whenever starting a new chat for an episode.** It keeps your chat context razor-thin while guaranteeing the agent follows every rule of our `$0` v2 Studio Stack.

---

## Mandatory Read List (ONLY These — Do NOT Pollute Context!)
1. [`00_START_HERE.md`](00_START_HERE.md) — Objective, niche, creator preferences, "Use X for Y" artillery matrix, anti-pollution rules.
2. [`MULTI_AGENT_ARCHITECTURE.md`](MULTI_AGENT_ARCHITECTURE.md) — `W0→W5` Multi-Agent DAG, **`>= 8.2 min / 492s` floor**, reusable `E:\BlenderStudio\asset_library\` vault (`environments/`, `rooms/`, `props/`, `characters/`), `validate_blueprint.py`, **Section 6 Per-Subagent Skill Routing Matrix** (pass `skills_to_load[]` per worker!), and path-only protocol.
3. [`SOP_V2_STUDIO.md`](SOP_V2_STUDIO.md) — 10-phase execution workflow (`30 fps CFR`, `48 kHz`, Red-Team audit).
4. [`TRASH_TO_GOLD_WORKFLOW.md`](TRASH_TO_GOLD_WORKFLOW.md) — `[GOLD-PASS RENDER CONTRACT]`, 5-Slot Flow prompt, free-GPU LLM/VLM table.
5. *(For hooks, titles, chapters, outliers, retention)* **`yt-*` skills** (`hookscore.py`, `title.py`, `swipe.py`, `chapters.py`, `deadair.py`, `retention.py`).
4. *(Only when modeling/lighting in Blender)* [`BLENDER_REALISM_WORDLIST.md`](BLENDER_REALISM_WORDLIST.md)
5. *(Only when adding sound/foley)* `audio-sfx-foley` skill + `workflows/sfx_engine.py`

**DO NOT READ:** `_archive_docs/`, `workflows/_legacy/`, raw `E:\BlenderStudio\sfx\free-sfx-library\` folders, or unrelated skills.

---

## Episode Execution Handshake (Start at Phase 0 → Stop at Gate 1!)

### Step A — 15-Second Readiness Check (Report Pass/Fail Only)
- Confirm **`E:\BlenderStudio\`** exists (`free-sfx-library\`, `core_kit\manifest.json`, `templates\`, `assets\`, `fonts\`, `luts\`).
- Confirm live **`blender` MCP** (`get_addon_status`) if Blender is open (remind user to enable *Poly Haven* free CC0 library if `"off"`).
- Confirm **`BrowserOS Neo`** MCP is reachable for free **Nano Banana / Gemini Pro Web / Google Flow / Image-to-3D** access.
- Confirm episode workspace folder (`01-flagship-ip-channel/episodes/ep-02/` — create subdirs `01_thesis/`, `02_script/`, `03_audio/`, `04_plan/`, `05_renders/`, `06_final/`).

### Step B — Phase 1: Packaging-First Pitch (Wait for Creator Approval!)
1. Run quick competitor telemetry (`search_web` or `rea-video` — **delete any downloaded competitor MP4 immediately!**).
2. Consult free **AI Studio Web (`gemini-helium` Extra High via `BrowserOS Neo`)** if deep research/red-teaming helps.
3. Present **3 data-backed Forensic Anime Science & Systems episode concepts** *(skip if user already locked a topic!)*, each with:
   - **Title (`≤55 chars`, human-sounding, curiosity-gap, zero AI-slop words)**
   - **Thumbnail Concept** (`nano-banana-3` visual hook, legible at `168×94 px`)
   - **Unnamed Mystery Cold Hook (`0:00–0:15`)** + **Anime Fact-Check Thesis**
   - **3 Visual Hero Proofs** mapped to exact tool (`Blender 5.3.1` / `Three.js r188` / `HyperFrames` / `Google Flow`)
   - **Diegetic SFX Showcase Moments** (e.g., gunshots, blade slashes, sonic booms, glass shatters, explosions)
   - **Preliminary Copyright-Safe Asset Plan** (`E:\BlenderStudio\` / CC0 Poly Haven / NASA / Smithsonian / free Image-to-3D — `TRELLIS.2` MIT, `Hunyuan3D` India OK, `Meshy Free` CC BY 4.0)
4. **STOP and wait for creator approval** before writing the full script or spending any Flow/GPU compute.

### Step C — Phase 2 → 9 (After Topic Approval)
Follow [`SOP_V2_STUDIO.md`](SOP_V2_STUDIO.md) sequentially with mandatory human/QA gates:
- **Phase 2:** `script_locked.md` (`1,450–1,650 words`, unnamed hook, `"miles per hour"` spoken units, 1–2 deadpan meme AV beats, zero AI-slop phrasing).
- **Phase 3:** Lock `master_audio_spine.wav` (`48 kHz`, **3 separate stems** via `workflows/sfx_engine.py`, **zero silent actions!**) + `workflows/captions_kinetic.py` (`words.json` / `kinetic.ass`).
- **Phase 4:** `shot_manifest.json` + `asset_licenses.md` + `nano-banana-3` start keyframes (via `BrowserOS Neo`) + `[GOLD-PASS RENDER CONTRACT]`.
- **Phase 5:** **Search CC0 → Image-to-3D → Blender `5.3.1` blockout → `BrowserOS Neo` Nano Banana / Flow → hand-model `bpy` ONLY last.** Run `workflows/qa_3d_probe.py` before every Three.js `r188` render. Enforce RTX 4050 `6 GB` GPU mutex.
- **Phase 6:** `zscale=min=gbr:rin=full:m=bt709:r=limited,format=yuv420p,setparams=...` + **one `.cube` LUT** + two-pass **`-14.0 ± 0.5 LUFS / ≤-1.0 dBTP`**.
- **Phase 7:** `4×4` contact sheets + multimodal QA + patch failed `CONFIG`s only.
- **Phase 8:** Final `1080p30 CFR` encode → **Unlisted upload gate (`HD + 0 copyright claims`)** → Public.
- **Phase 9:** `autoclip` `8–12` `9:16` Shorts (fresh 0–2s hook, "Related Video" → flagship), delete temp `f_*.png`, update `EPISODE_TRACKER.md`, commit & tag `epXX-shipped`.

---

## Model & Token Rule for New Chat
- Default inside Antigravity = **`Hydrogen Medium`**.
- Escalate to `Helium High` **only** for single-shot shader/geometry bugs.
- Deep strategy/red-team/scripting = free **AI Studio Web (`gemini-helium` Extra High)** via **`BrowserOS Neo`** or Kaggle `2×T4` Drop-Box batch.
