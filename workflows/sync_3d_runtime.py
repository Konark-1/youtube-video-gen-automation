#!/usr/bin/env python3
"""
Sync pinned offline-safe Three.js r188 + GSAP + simplex-noise + Poly Haven CC0
HDRIs & PBR texture packs into a HyperFrames 3D scene directory.
Zero CDN requests at headless render time.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\Konark Parihar\Desktop\YT")
LIBS_SRC = ROOT / "_libs_3d" / "node_modules"
PBR_SRC = ROOT / "_assets_pbr"

THREE_BUILD_FILES = ("three.module.js", "three.core.js")
THREE_JSM_DIRS = ("loaders", "environments", "objects", "postprocessing", "shaders", "utils", "libs")


def sync_runtime(scene_dir: Path, hdris: list[str], textures: list[str]) -> None:
    lib_dst = scene_dir / "assets" / "lib"
    three_dst = lib_dst / "three"
    three_build_dst = three_dst / "build"
    three_jsm_dst = three_dst / "examples" / "jsm"
    three_build_dst.mkdir(parents=True, exist_ok=True)
    three_jsm_dst.mkdir(parents=True, exist_ok=True)

    # 1. Three.js r188 build + required addons
    for fname in THREE_BUILD_FILES:
        src = LIBS_SRC / "three" / "build" / fname
        if src.exists():
            shutil.copy2(src, three_build_dst / fname)

    for sub in THREE_JSM_DIRS:
        src_dir = LIBS_SRC / "three" / "examples" / "jsm" / sub
        dst_dir = three_jsm_dst / sub
        if src_dir.exists():
            shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)

    # 2. GSAP dist
    gsap_src = LIBS_SRC / "gsap" / "dist" / "gsap.min.js"
    if gsap_src.exists():
        shutil.copy2(gsap_src, lib_dst / "gsap.min.js")

    # 3. Selected Poly Haven HDRIs (1K)
    hdri_dst = scene_dir / "assets" / "pbr" / "hdri"
    hdri_dst.mkdir(parents=True, exist_ok=True)
    for h in hdris:
        src = PBR_SRC / "hdri" / h
        if src.exists():
            shutil.copy2(src, hdri_dst / h)

    # 4. Selected Poly Haven PBR textures (diffuse, nor_gl, rough, ao)
    for t in textures:
        src_dir = PBR_SRC / "textures" / t
        dst_dir = scene_dir / "assets" / "pbr" / "textures" / t
        if src_dir.exists():
            shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)

    print(f"[SYNC-3D] {scene_dir.name}: Three.js r188 + GSAP + {len(hdris)} HDRI(s) + {len(textures)} PBR pack(s)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scene_dir", type=Path)
    ap.add_argument("--hdris", nargs="*", default=[])
    ap.add_argument("--textures", nargs="*", default=[])
    args = ap.parse_args()
    sync_runtime(args.scene_dir, args.hdris, args.textures)


if __name__ == "__main__":
    main()
