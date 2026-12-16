"""
Antigravity Automated YouTube Workflow (run_workflow entry script).
Executes:
  Phase 1: Planning & Scripting (saves episode_plan.json & script.md)
  Phase 2: Shot Prompt Engineering (saves prompts.json)
  Phase 3: Gemini Web Video Generation via BrowserOS Neo (unless execute_browser=False)
  Phase 4: FFmpeg Video Assembly & Audio Normalization (workflows/stitch_video.py)
  Phase 5: YouTube Studio Private Draft Upload via BrowserOS Neo
"""

import json
import os
from pathlib import Path

# Read args with safe defaults
project = args.get("project", "01-flagship-ip-channel")
episode_slug = args.get("episode_slug", "ep-01-test")
topic = args.get("topic", "The 3mm Titanium Mistake That Almost Sunk a $2B Submarine")
aspect_ratio = args.get("aspect_ratio", "16:9" if project == "01-flagship-ip-channel" else "9:16")
shots_count = int(args.get("shots_count", 4))
account_email = args.get(
    "account_email",
    "konarkofficial@gmail.com" if project == "01-flagship-ip-channel" else "konarksesto@gmail.com",
)
paid_promotion = bool(args.get("paid_promotion", project == "02-bounty-promo-channel"))
execute_browser = bool(args.get("execute_browser", True))

workspace_root = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
sub_dir = "episodes" if project == "01-flagship-ip-channel" else "campaigns"
ep_dir = workspace_root / project / sub_dir / episode_slug
clips_dir = ep_dir / "clips"
ep_dir.mkdir(parents=True, exist_ok=True)
clips_dir.mkdir(parents=True, exist_ok=True)

log(f"Starting pipeline for {project}/{sub_dir}/{episode_slug} ({aspect_ratio}, {shots_count} shots)")

# ------------------------------------------------------------------
# PHASE 1: PLANNING & SCRIPTING
# ------------------------------------------------------------------
phase("Phase 1: Planning & Scripting")

plan_schema = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "hook_1_5s": {"type": "string"},
        "description": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "voiceover_script": {"type": "string"},
        "companion_short_angle": {"type": "string"},
        "altered_synthetic_content": {"type": "boolean"},
        "shots": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "shot_index": {"type": "integer"},
                    "duration_sec": {"type": "integer"},
                    "narration_line": {"type": "string"},
                    "visual_action": {"type": "string"},
                    "camera_and_lighting": {"type": "string"},
                    "sfx_cue": {"type": "string"}
                },
                "required": ["shot_index", "duration_sec", "narration_line", "visual_action", "camera_and_lighting", "sfx_cue"]
            }
        }
    },
    "required": [
        "title", "hook_1_5s", "description", "tags",
        "voiceover_script", "companion_short_angle", "altered_synthetic_content", "shots"
    ]
}

plan_prompt = f"""You are the Lead YouTube Creative Director.
Read `{workspace_root / project / 'PLAN.md'}` first so you match the channel's exact tone, compliance rules, and packaging.

Create a complete production plan and retention-engineered script for:
- Project: {project}
- Topic / Brief: {topic}
- Aspect Ratio: {aspect_ratio}
- Exact Gemini Video Shots Needed: {shots_count}

Rules:
1. Hook viewers in the first 1.5 seconds with immediate visual tension.
2. Avoid all sensitive-topic AI persona advice (no financial/medical/legal/political advice) and never depict real living people.
3. Produce exactly {shots_count} high-impact Gemini video shots in `shots[]`, each 5-10 seconds.
4. Set `altered_synthetic_content` to true if photorealistic AI scenes are used.
Return ONLY the structured JSON matching the schema."""

episode_plan = await agent(plan_prompt, schema=plan_schema, role="Planning & Scripting Agent")
(ep_dir / "episode_plan.json").write_text(json.dumps(episode_plan, indent=2), encoding="utf-8")
(ep_dir / "script.md").write_text(
    f"# {episode_plan['title']}\n\n"
    f"**1.5s Hook:** {episode_plan['hook_1_5s']}\n\n"
    f"**Companion Short Angle:** {episode_plan['companion_short_angle']}\n\n"
    f"## Voiceover Script\n\n{episode_plan['voiceover_script']}\n",
    encoding="utf-8",
)
log(f"Saved episode_plan.json & script.md -> {ep_dir}")

# ------------------------------------------------------------------
# PHASE 2: GEMINI VIDEO PROMPT ENGINEERING (PARALLEL FAN-OUT)
# ------------------------------------------------------------------
phase("Phase 2: Prompt Engineering")

prompt_schema = {
    "type": "object",
    "properties": {
        "shot_index": {"type": "integer"},
        "aspect_ratio": {"type": "string"},
        "gemini_prompt": {"type": "string"},
        "loop_instruction": {"type": "string"}
    },
    "required": ["shot_index", "aspect_ratio", "gemini_prompt", "loop_instruction"]
}

shot_prompts = await parallel(
    episode_plan["shots"],
    lambda shot: agent(
        f"""Convert this shot into a single crisp Gemini Video Generation prompt ({aspect_ratio}, 24fps cinematic realism, zero real human faces, include native SFX cues).
Title: {episode_plan['title']}
Shot #{shot['shot_index']} ({shot['duration_sec']}s):
- Visual Action: {shot['visual_action']}
- Camera & Lighting: {shot['camera_and_lighting']}
- SFX Cue: {shot['sfx_cue']}
- Narration Context: {shot['narration_line']}
Return the structured prompt object.""",
        schema=prompt_schema,
        role=f"Prompt Shot {shot['shot_index']}",
        model="flash",
    ),
)
(ep_dir / "prompts.json").write_text(json.dumps(shot_prompts, indent=2), encoding="utf-8")
log(f"Generated {len(shot_prompts)} shot prompts -> {ep_dir / 'prompts.json'}")

if not execute_browser:
    log("Dry-run mode (execute_browser=False): skipping Gemini Web generation, FFmpeg stitch, and YouTube Studio upload.")
    print(json.dumps({"status": "dry_run_complete", "episode_dir": str(ep_dir), "shots_prepared": len(shot_prompts)}, indent=2))
else:
    # ------------------------------------------------------------------
    # PHASE 3: GEMINI WEB VIDEO GENERATION (BROWSEROS NEO)
    # ------------------------------------------------------------------
    phase("Phase 3: Gemini Web Video Generation")

    gen_schema = {
        "type": "object",
        "properties": {
            "shot_index": {"type": "integer"},
            "status": {"type": "string"},
            "downloaded_mp4_path": {"type": "string"},
            "notes": {"type": "string"}
        },
        "required": ["shot_index", "status", "downloaded_mp4_path", "notes"]
    }

    ar_label = "Landscape (16:9)" if aspect_ratio == "16:9" else "Portrait (9:16)"

    # Run sequentially on Gemini Web to avoid session collision & rate limits
    gen_results = await pipeline(
        shot_prompts,
        lambda sp: agent(
            f"""Use BrowserOS Neo (`run` tool) following `{workspace_root / 'workflows' / 'neo_gemini_video.js'}` to generate Shot #{sp['shot_index']}:
1. Open `https://gemini.google.com/app` and verify the signed-in Google Account matches `{account_email}` (if mismatched, STOP and report mismatch instead of generating on the wrong account).
2. Click `Upload & tools` -> `Create video`.
3. Set Aspect ratio = `{ar_label}` and Format = `Video`.
4. Submit this exact prompt:
{sp['gemini_prompt']}
5. Poll cleanly until the video finishes rendering, then click Download and save/move the file to `{clips_dir / f"shot_{sp['shot_index']:02d}.mp4"}`.
Return the status and exact saved file path.""",
            schema=gen_schema,
            role=f"Gemini VideoGen Shot {sp['shot_index']}",
        ),
    )
    (ep_dir / "generation_results.json").write_text(json.dumps(gen_results, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # PHASE 4: FFMPEG STITCH & AUDIO NORMALIZATION
    # ------------------------------------------------------------------
    phase("Phase 4: FFmpeg Video Assembly")

    stitch_schema = {
        "type": "object",
        "properties": {
            "stitched": {"type": "boolean"},
            "final_mp4_path": {"type": "string"},
            "notes": {"type": "string"}
        },
        "required": ["stitched", "final_mp4_path", "notes"]
    }

    final_mp4 = ep_dir / "final_upload.mp4"
    stitch_res = await agent(
        f"""Run `python "{workspace_root / 'workflows' / 'stitch_video.py'}" --clips-dir "{clips_dir}" --output "{final_mp4}" --aspect-ratio {aspect_ratio}` using `run_command`.
Verify `{final_mp4}` exists and is non-empty. If clips are missing because generation paused or mismatched account, report clearly.""",
        schema=stitch_schema,
        role="FFmpeg Stitcher",
    )

    # ------------------------------------------------------------------
    # PHASE 5: YOUTUBE STUDIO PRIVATE DRAFT UPLOAD (BROWSEROS NEO)
    # ------------------------------------------------------------------
    phase("Phase 5: YouTube Studio Draft Upload")

    upload_schema = {
        "type": "object",
        "properties": {
            "uploaded": {"type": "boolean"},
            "studio_url": {"type": "string"},
            "visibility": {"type": "string"},
            "notes": {"type": "string"}
        },
        "required": ["uploaded", "studio_url", "visibility", "notes"]
    }

    if stitch_res.get("stitched"):
        upload_res = await agent(
            f"""Use BrowserOS Neo (`run` tool) following `{workspace_root / 'workflows' / 'neo_yt_studio_upload.js'}` to upload `{final_mp4}` to YouTube Studio:
1. Open `https://studio.youtube.com` and verify the active account matches `{account_email}` (halt immediately if mismatched).
2. Upload `{final_mp4}`.
3. Title: {episode_plan['title']}
4. Description: {episode_plan['description']}
5. Set `No, it's not made for kids`, `Altered/synthetic content = {episode_plan['altered_synthetic_content']}`, and `Paid promotion = {paid_promotion}`.
6. Advance through Video elements & Checks and save visibility as **Private** (never auto-publish Public).
Return the Studio URL and status.""",
            schema=upload_schema,
            role="YouTube Studio Uploader",
        )
    else:
        upload_res = {
            "uploaded": False,
            "studio_url": "",
            "visibility": "skipped",
            "notes": f"Skipped upload because stitching did not complete: {stitch_res.get('notes')}",
        }

    summary = {
        "episode_dir": str(ep_dir),
        "generation": gen_results,
        "stitch": stitch_res,
        "upload": upload_res,
    }
    (ep_dir / "run_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
