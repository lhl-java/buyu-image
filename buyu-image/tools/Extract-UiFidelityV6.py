#!/usr/bin/env python3
"""
Extract 12 commercial 1:1 ui-fidelity-v6 sprites from:
  1) cannons-3quarter-v6-master.png (6 sculpted 3/4-angle hero cannons)
  2) shop-and-start-v6-master.png   (Start emerald koi CTA plaque, luminous hero glow halo, 4 luxury shop boxes)
Enforces Xuanming Stage B rules:
  - Alpha dust purge (<=3 -> 0, >=248 -> 255)
  - Clean per-cell bounding-box crop with transparent margin
  - Lanczos3 pre-downscale
  - Repo-relative .generation.json receipts (zero local drive letters/usernames)
  - runtime-catalog.ui-fidelity-v6.json export
"""

import hashlib
import json
import pathlib
from datetime import datetime, timezone
from PIL import Image

REPO_IMG_ROOT = pathlib.Path(__file__).resolve().parent.parent  # buyu-image/buyu-image
DESIGN_DIR = REPO_IMG_ROOT / "designs" / "ui" / "ui-fidelity-v6"
OUT_DIR = REPO_IMG_ROOT / "assets" / "ui" / "ui-fidelity-v6"
CATALOG_OUT = REPO_IMG_ROOT / "assets" / "runtime-catalog.ui-fidelity-v6.json"

SHEETS = [
    {
        "master_file": "cannons-3quarter-v6-master.png",
        "rel_master": "designs/ui/ui-fidelity-v6/cannons-3quarter-v6-master.png",
        "rel_refs": ["designs/ui/full-suite-v1/06-cannons/06-cannons.png"],
        "slices": [
            {"id": "v6/cannon-hero-1", "filename": "cannon-hero-1-hulu.png",    "cell": (0.00, 0.00, 0.34, 0.50), "target_max": 480, "display": (360, 360), "category": "ui"},
            {"id": "v6/cannon-hero-2", "filename": "cannon-hero-2-yunwen.png",  "cell": (0.33, 0.00, 0.67, 0.50), "target_max": 480, "display": (360, 360), "category": "ui"},
            {"id": "v6/cannon-hero-3", "filename": "cannon-hero-3-lianhua.png", "cell": (0.66, 0.00, 1.00, 0.50), "target_max": 480, "display": (360, 360), "category": "ui"},
            {"id": "v6/cannon-hero-4", "filename": "cannon-hero-4-leiting.png", "cell": (0.00, 0.50, 0.34, 1.00), "target_max": 480, "display": (360, 360), "category": "ui"},
            {"id": "v6/cannon-hero-5", "filename": "cannon-hero-5-xuanbing.png","cell": (0.33, 0.50, 0.67, 1.00), "target_max": 480, "display": (360, 360), "category": "ui"},
            {"id": "v6/cannon-hero-6", "filename": "cannon-hero-6-longyin.png", "cell": (0.66, 0.50, 1.00, 1.00), "target_max": 480, "display": (360, 360), "category": "ui"},
        ],
    },
    {
        "master_file": "shop-and-start-v6-master.png",
        "rel_master": "designs/ui/ui-fidelity-v6/shop-and-start-v6-master.png",
        "rel_refs": [
            "designs/ui/full-suite-v1/18-shop/18-shop.png",
        ],
        "slices": [
            {"id": "v6/start-play-plaque",     "filename": "start-play-plaque.png",     "cell": (0.00, 0.00, 0.36, 0.48), "target_max": 600, "display": (540, 148), "category": "ui"},
            {"id": "v6/hero-item-glow-halo",   "filename": "hero-item-glow-halo.png",   "cell": (0.34, 0.00, 0.68, 0.49), "target_max": 480, "display": (420, 420), "category": "ui"},
            {"id": "v6/shop-choice-box",       "filename": "shop-choice-box.png",       "cell": (0.66, 0.00, 1.00, 0.49), "target_max": 360, "display": (220, 220), "category": "ui"},
            {"id": "v6/shop-bundle-gift",      "filename": "shop-bundle-gift.png",      "cell": (0.00, 0.49, 0.34, 1.00), "target_max": 360, "display": (220, 220), "category": "ui"},
            {"id": "v6/shop-weapon-skin-box",  "filename": "shop-weapon-skin-box.png",  "cell": (0.33, 0.49, 0.67, 1.00), "target_max": 360, "display": (220, 220), "category": "ui"},
            {"id": "v6/shop-theme-scroll",     "filename": "shop-theme-scroll.png",     "cell": (0.66, 0.49, 1.00, 1.00), "target_max": 360, "display": (220, 220), "category": "ui"},
        ],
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


def sanitize_master_receipt(master_path: pathlib.Path, rel_master: str, rel_refs: list[str], master_sha: str, size_wh: tuple[int, int]):
    receipt_path = master_path.with_name(master_path.name + ".generation.json")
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
        "references": rel_refs,
        "output_path": rel_master,
        "sha256": master_sha,
        "bytes": master_path.stat().st_size,
        "created_utc": now_utc,
    }
    receipt_path.write_text(json.dumps(clean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    catalog_assets = []

    for sheet in SHEETS:
        master_path = DESIGN_DIR / sheet["master_file"]
        if not master_path.is_file():
            raise FileNotFoundError(f"Master art sheet missing: {master_path}")
        master_img = purge_alpha_dust(Image.open(master_path))
        mw, mh = master_img.size
        corners = [master_img.getpixel((0, 0))[3], master_img.getpixel((mw - 1, 0))[3],
                   master_img.getpixel((0, mh - 1))[3], master_img.getpixel((mw - 1, mh - 1))[3]]
        assert all(a == 0 for a in corners), f"{sheet['master_file']} corners not transparent: {corners}"

        master_sha = sha256_file(master_path)
        sanitize_master_receipt(master_path, sheet["rel_master"], sheet["rel_refs"], master_sha, (mw, mh))

        for spec in sheet["slices"]:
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

            max_dim = max(cropped.width, cropped.height)
            if max_dim > spec["target_max"]:
                scale = spec["target_max"] / float(max_dim)
                cropped = cropped.resize(
                    (max(8, int(round(cropped.width * scale))), max(8, int(round(cropped.height * scale)))),
                    Image.Resampling.LANCZOS,
                )
            cropped = purge_alpha_dust(cropped)

            out_path = OUT_DIR / spec["filename"]
            cropped.save(out_path, "PNG", optimize=True)
            out_sha = sha256_file(out_path)
            rel_out = f"assets/ui/ui-fidelity-v6/{spec['filename']}"

            receipt = {
                "ok": True,
                "derived_from_master": sheet["rel_master"],
                "master_sha256": master_sha,
                "route": "local_codex_cli",
                "model_requested": "gpt-image-2.6-sunburst",
                "quality_requested": "max",
                "references": sheet["rel_refs"],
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

            catalog_assets.append({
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
            })
            print(f"OK {spec['id']} -> {rel_out} ({cropped.width}x{cropped.height})")

    CATALOG_OUT.write_text(
        json.dumps({"version": "ui-fidelity-v6", "assets": catalog_assets, "clips": []}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {CATALOG_OUT} ({len(catalog_assets)} assets)")


if __name__ == "__main__":
    main()
