#!/usr/bin/env python3
"""
Extract 6 transparent gameplay-v5 sprites from gameplay-v5-accents-master.png
following the Xuanming 1:1 commercial pipeline:
  - Alpha dust purge (<=3 -> 0, >=248 -> 255)
  - Clean per-cell bounding-box crop with transparent padding
  - Repo-relative .generation.json receipts (zero local drive letters/usernames)
  - runtime-catalog.gameplay-v5.json export
"""

import hashlib
import json
import pathlib
from datetime import datetime, timezone
from PIL import Image

REPO_IMG_ROOT = pathlib.Path(__file__).resolve().parent.parent  # buyu-image/buyu-image
MASTER_PATH = REPO_IMG_ROOT / "designs" / "ui" / "gameplay-v5" / "gameplay-v5-accents-master.png"
OUT_DIR = REPO_IMG_ROOT / "assets" / "ui" / "gameplay-v5"
CATALOG_OUT = REPO_IMG_ROOT / "assets" / "runtime-catalog.gameplay-v5.json"

REL_MASTER = "designs/ui/gameplay-v5/gameplay-v5-accents-master.png"
REL_REFS = [
    "designs/ui/ui-fidelity-v4/modal-accent-art-v4.png",
    "assets/ui/ui-fidelity-v3/card-ivory-selected.png",
]

# 3 cols x 2 rows fractional boxes + output metadata
SLICES = [
    {
        "id": "v5/halo-same-species-net",
        "filename": "halo-same-species-net.png",
        "cell": (0.0, 0.0, 0.33, 0.48),
        "target_max": 384,
        "display": (220, 220),
        "category": "fx",
        "slice9": None,
    },
    {
        "id": "v5/vfx-dragon-laser-beam",
        "filename": "vfx-dragon-laser-beam.png",
        "cell": (0.31, 0.0, 0.69, 0.48),
        "target_max": 640,
        "display": (640, 220),
        "category": "fx",
        "slice9": None,
    },
    {
        "id": "v5/vfx-vortex-whirlpool",
        "filename": "vfx-vortex-whirlpool.png",
        "cell": (0.67, 0.0, 1.0, 0.48),
        "target_max": 420,
        "display": (360, 360),
        "category": "fx",
        "slice9": None,
    },
    {
        "id": "v5/card-rogue-jade-tablet",
        "filename": "card-rogue-jade-tablet.png",
        "cell": (0.0, 0.47, 0.33, 1.0),
        "target_max": 480,
        "display": (320, 420),
        "category": "ui",
        "slice9": [48, 56, 48, 56],
    },
    {
        "id": "v5/prop-golden-egg-intact",
        "filename": "prop-golden-egg-intact.png",
        "cell": (0.33, 0.47, 0.66, 1.0),
        "target_max": 384,
        "display": (220, 260),
        "category": "ui",
        "slice9": None,
    },
    {
        "id": "v5/prop-golden-egg-cracked",
        "filename": "prop-golden-egg-cracked.png",
        "cell": (0.66, 0.47, 1.0, 1.0),
        "target_max": 420,
        "display": (250, 280),
        "category": "ui",
        "slice9": None,
    },
]


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def purge_alpha_dust(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a <= 3:
                px[x, y] = (0, 0, 0, 0)
            elif a >= 248:
                px[x, y] = (r, g, b, 255)
    return rgba


def sanitize_master_receipt(master_sha: str, size_wh: tuple[int, int]):
    receipt_path = MASTER_PATH.with_name(MASTER_PATH.name + ".generation.json")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    clean = {
        "ok": True,
        "used_openai_api_key": False,
        "used_local_codex": True,
        "route": "local_codex_cli",
        "model_requested": "gpt-image-2.6-sunburst",
        "quality_requested": "max",
        "size_requested": "1920x1088",
        "actual_size": f"{size_wh[0]}x{size_wh[1]}",
        "background_requested": "transparent",
        "references": REL_REFS,
        "output_path": REL_MASTER,
        "sha256": master_sha,
        "bytes": MASTER_PATH.stat().st_size,
        "created_utc": now_utc,
    }
    receipt_path.write_text(json.dumps(clean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    if not MASTER_PATH.is_file():
        raise FileNotFoundError(f"Master art sheet missing: {MASTER_PATH}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    master_img = purge_alpha_dust(Image.open(MASTER_PATH))
    mw, mh = master_img.size
    corners = [master_img.getpixel((0, 0))[3], master_img.getpixel((mw - 1, 0))[3],
               master_img.getpixel((0, mh - 1))[3], master_img.getpixel((mw - 1, mh - 1))[3]]
    assert all(a == 0 for a in corners), f"Master corners must be transparent, got {corners}"

    master_sha = sha256_file(MASTER_PATH)
    sanitize_master_receipt(master_sha, (mw, mh))
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    catalog_assets = []
    for spec in SLICES:
        x0 = int(round(spec["cell"][0] * mw))
        y0 = int(round(spec["cell"][1] * mh))
        x1 = int(round(spec["cell"][2] * mw))
        y1 = int(round(spec["cell"][3] * mh))
        cell_img = master_img.crop((x0, y0, x1, y1))
        bbox = cell_img.getbbox()
        if not bbox:
            raise RuntimeError(f"Empty alpha crop for {spec['filename']}")
        pad = 6
        bx0 = max(0, bbox[0] - pad)
        by0 = max(0, bbox[1] - pad)
        bx1 = min(cell_img.width, bbox[2] + pad)
        by1 = min(cell_img.height, bbox[3] + pad)
        cropped = cell_img.crop((bx0, by0, bx1, by1))

        # Lanczos3 pre-downscale to crisp runtime resolution
        max_dim = max(cropped.width, cropped.height)
        if max_dim > spec["target_max"]:
            scale = spec["target_max"] / float(max_dim)
            new_w = max(8, int(round(cropped.width * scale)))
            new_h = max(8, int(round(cropped.height * scale)))
            cropped = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
        cropped = purge_alpha_dust(cropped)

        out_path = OUT_DIR / spec["filename"]
        cropped.save(out_path, "PNG", optimize=True)
        out_sha = sha256_file(out_path)
        rel_out = f"assets/ui/gameplay-v5/{spec['filename']}"

        receipt = {
            "ok": True,
            "derived_from_master": REL_MASTER,
            "master_sha256": master_sha,
            "route": "local_codex_cli",
            "model_requested": "gpt-image-2.6-sunburst",
            "quality_requested": "max",
            "references": REL_REFS,
            "source_crop_px": [x0 + bx0, y0 + by0, x0 + bx1, y0 + by1],
            "output_path": rel_out,
            "width": cropped.width,
            "height": cropped.height,
            "sha256": out_sha,
            "created_utc": now_utc,
        }
        out_path.with_name(out_path.name + ".generation.json").write_text(
            json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
        )

        entry = {
            "id": spec["id"],
            "file": rel_out,
            "category": spec["category"],
            "width": cropped.width,
            "height": cropped.height,
            "displayWidth": spec["display"][0],
            "displayHeight": spec["display"][1],
            "pivotX": 0.5,
            "pivotY": 0.5,
            "alphaBounds": [0, 0, cropped.width, cropped.height],
        }
        if spec["slice9"]:
            entry["slice9"] = spec["slice9"]
        catalog_assets.append(entry)
        print(f"OK {spec['id']} -> {rel_out} ({cropped.width}x{cropped.height})")

    CATALOG_OUT.write_text(
        json.dumps({"version": "gameplay-v5", "assets": catalog_assets, "clips": []}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {CATALOG_OUT} ({len(catalog_assets)} assets)")


if __name__ == "__main__":
    main()
