#!/usr/bin/env python3
"""
Automated 3D Scene QA Gate (Playwright + Local HTTP Server).
Runs every Three.js r188 HyperFrames scene before full 1080p render:
  1. Serves scene via localhost (avoids file:// CORS failures on HDRLoader/textures)
  2. Fails fast on console errors, page errors, failed network requests, NaN matrices
  3. Checks window.__hfQA assertions (Box3 grounding, clearances, buoyancy, shatter count)
  4. Captures 4 timeline PNGs (t=0, t_pre, t_impact, t_end), computes luma/clip/motion/determinism
  5. Writes a 2x2 labeled contact sheet PNG for rapid visual sign-off
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server(directory: Path):
    handler = functools.partial(_QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def analyze_png(path: Path) -> tuple[np.ndarray, dict]:
    arr = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    luma = (0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]) / 255.0
    stats = {
        "mean_luma": round(float(luma.mean()), 4),
        "std_luma": round(float(luma.std()), 4),
        "pct_white_clip": round(float((luma >= 253 / 255.0).mean()), 4),
        "pct_black_clip": round(float((luma <= 2 / 255.0).mean()), 4),
    }
    return arr, stats


def make_contact_sheet(frames: list[tuple[str, Path]], out_png: Path) -> None:
    tw, th = 960, 540
    sheet = Image.new("RGB", (tw * 2, th * 2), (10, 14, 22))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, fpath) in enumerate(frames[:4]):
        im = Image.open(fpath).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        ox = (idx % 2) * tw
        oy = (idx // 2) * th
        sheet.paste(im, (ox, oy))
        draw.rectangle([ox + 12, oy + 12, ox + 360, oy + 44], fill=(10, 14, 22))
        draw.text((ox + 22, oy + 20), label, fill=(56, 189, 248))
    sheet.save(out_png)


def run_probe(scene_dir: Path, out_dir: Path, duration: float, impact_t: float) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    httpd, port = start_server(scene_dir)
    url = f"http://127.0.0.1:{port}/index.html"
    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_reqs: list[str] = []

    t_points = [
        ("t0", 0.0),
        ("t_pre", max(0.1, impact_t * 0.65)),
        ("t_impact", impact_t),
        ("t_end", max(0.2, duration - 0.05)),
    ]

    try:
        hf_chrome_root = Path.home() / ".cache" / "hyperframes" / "chrome"
        exec_candidates = list(hf_chrome_root.rglob("chrome-headless-shell.exe")) + list(hf_chrome_root.rglob("chrome.exe"))
        exec_path = str(exec_candidates[0]) if exec_candidates else None
        with sync_playwright() as p:
            launch_kwargs = dict(
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                    "--enable-unsafe-swiftshader",
                ],
            )
            if exec_path:
                launch_kwargs["executable_path"] = exec_path
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.on("requestfailed", lambda r: failed_reqs.append(f"{r.url} ({r.failure})"))

            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            # Wait for all buildReady promises (models, HDRIs, PBR textures)
            page.wait_for_function(
                """() => {
                    const br = window.__hf && window.__hf.buildReady;
                    return br && Object.keys(br).length > 0;
                }""",
                timeout=30000,
            )
            page.evaluate(
                """async () => {
                    const vals = Object.values(window.__hf.buildReady || {});
                    await Promise.all(vals);
                    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                }"""
            )

            qa_report = page.evaluate("() => window.__hfQA ? window.__hfQA() : { checks: {}, ok: false, missing: true }")

            captured: list[tuple[str, Path, np.ndarray, dict]] = []
            for label, t in t_points:
                page.evaluate(
                    f"() => {{ window.dispatchEvent(new CustomEvent('hf-seek', {{ detail: {{ time: {t:.4f} }} }})); }}"
                )
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                fp = out_dir / f"{scene_dir.name}_{label}.png"
                page.screenshot(path=str(fp), timeout=30000)
                arr, stats = analyze_png(fp)
                captured.append((f"{label} ({t:.2f}s) L={stats['mean_luma']:.2f} sd={stats['std_luma']:.2f}", fp, arr, stats))

            # Determinism re-seek check at t_impact
            page.evaluate(
                f"() => {{ window.dispatchEvent(new CustomEvent('hf-seek', {{ detail: {{ time: {impact_t:.4f} }} }})); }}"
            )
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            det_fp = out_dir / f"{scene_dir.name}_t_impact_reseek.png"
            page.screenshot(path=str(det_fp), timeout=30000)
            det_arr, _ = analyze_png(det_fp)

            browser.close()
    finally:
        httpd.shutdown()

    mad_motion = float(np.abs(captured[0][2] - captured[3][2]).mean())
    mad_det = float(np.abs(captured[2][2] - det_arr).mean())
    sheet_path = out_dir / f"{scene_dir.name}_contact_sheet.png"
    make_contact_sheet([(c[0], c[1]) for c in captured], sheet_path)

    failures: list[str] = []
    if console_errors:
        failures.append(f"consoleErrors={len(console_errors)}: {console_errors[:3]}")
    if page_errors:
        failures.append(f"pageErrors={len(page_errors)}: {page_errors[:3]}")
    if failed_reqs:
        failures.append(f"failedRequests={len(failed_reqs)}: {failed_reqs[:3]}")
    if not qa_report.get("ok", False):
        failures.append(f"__hfQA failed: {qa_report}")
    for label, _, _, st in captured:
        if not (0.04 <= st["mean_luma"] <= 0.90):
            failures.append(f"luma out of range on {label}: {st}")
        if st["std_luma"] < 0.04:
            failures.append(f"low contrast/blank frame on {label}: {st}")
    if mad_motion < 1.5:
        failures.append(f"scene barely moved: MAD(t0, t_end)={mad_motion:.2f} < 1.5")
    if mad_det > 1.0:
        failures.append(f"non-deterministic seek: MAD(impact1, impact2)={mad_det:.2f} > 1.0")

    summary = {
        "scene": scene_dir.name,
        "passed": len(failures) == 0,
        "mad_motion": round(mad_motion, 3),
        "mad_determinism": round(mad_det, 3),
        "qa_checks": qa_report,
        "frames": {c[0].split(" ")[0]: c[3] for c in captured},
        "contact_sheet": str(sheet_path),
        "failures": failures,
    }
    print(json.dumps(summary, indent=2))
    return 0 if not failures else 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scene_dir", type=Path)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--duration", type=float, default=8.0)
    ap.add_argument("--impact-t", type=float, default=4.0)
    args = ap.parse_args()
    sys.exit(run_probe(args.scene_dir, args.out_dir, args.duration, args.impact_t))


if __name__ == "__main__":
    main()
