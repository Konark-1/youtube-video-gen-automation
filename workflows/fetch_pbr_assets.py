#!/usr/bin/env python3
"""
Download verified CC0 HDRIs and 2K PBR textures from Poly Haven public API
into Desktop/YT/_assets_pbr/ for offline-safe HyperFrames + Three.js r188 renders.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(r"C:\Users\Konark Parihar\Desktop\YT\_assets_pbr")
HDRI_DIR = ROOT / "hdri"
TEX_DIR = ROOT / "textures"

UA = "YT-Studio-Pipeline/1.0 (+https://github.com/Konark-1/youtube-video-gen-automation)"

HDRIS = [
    ("industrial_sunset_puresky", "1k"),
    ("industrial_sunset_02_puresky", "1k"),
    ("kloofendal_48d_partly_cloudy_puresky", "1k"),
    ("kloppenheim_02_puresky", "1k"),
]

TEXTURES = [
    ("asphalt_02", "1k"),
    ("concrete_pavement", "1k"),
    ("concrete_wall_008", "1k"),
    ("metal_plate", "1k"),
]

MAP_KEYS = ("Diffuse", "nor_gl", "Rough", "AO")


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 10_000:
        print(f"  [SKIP] {dest.name} ({dest.stat().st_size // 1024} KB)")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        dest.write_bytes(r.read())
    print(f"  [OK]   {dest.name} ({dest.stat().st_size // 1024} KB)")


def download_hdris() -> list[str]:
    fetched = []
    for asset_id, res in HDRIS:
        try:
            data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
            entry = data.get("hdri", {}).get(res, {}).get("hdr")
            if not entry:
                print(f"  [MISS] HDRI {asset_id} {res}")
                continue
            dest = HDRI_DIR / f"{asset_id}_{res}.hdr"
            print(f"[HDRI] {asset_id} ({res})")
            download_file(entry["url"], dest)
            fetched.append(dest.name)
        except Exception as e:
            print(f"  [ERR]  HDRI {asset_id}: {e}")
    return fetched


def download_textures() -> dict[str, list[str]]:
    manifest = {}
    for asset_id, res in TEXTURES:
        try:
            data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
            print(f"[TEX]  {asset_id} ({res})")
            saved = []
            for key in MAP_KEYS:
                slot = data.get(key, {}).get(res, {})
                fmt_entry = slot.get("jpg") or slot.get("png")
                if not fmt_entry:
                    continue
                ext = "jpg" if "jpg" in slot else "png"
                dest = TEX_DIR / asset_id / f"{key.lower()}.{ext}"
                download_file(fmt_entry["url"], dest)
                saved.append(f"textures/{asset_id}/{dest.name}")
            manifest[asset_id] = saved
        except Exception as e:
            print(f"  [ERR]  TEX {asset_id}: {e}")
    return manifest


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    hdris = download_hdris()
    textures = download_textures()
    manifest = {"source": "Poly Haven (CC0)", "hdris": hdris, "textures": textures}
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[DONE] Saved manifest -> {ROOT / 'manifest.json'}")


if __name__ == "__main__":
    main()
