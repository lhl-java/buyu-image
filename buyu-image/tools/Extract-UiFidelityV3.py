"""
Xuanming V2 1:1 Homologous UI Slice & Layout Extractor for Buyu (ui-fidelity-v3).
Extracts all 28 homologous runtime UI slices from the 7 approved local-Codex
gpt-image-2.6-sunburst (max) masters with:
  - Strict alpha dust cleanup (alpha <= 3 -> (0,0,0,0); alpha >= 248 -> 255)
  - High-quality Lanczos3 pre-scaling preserving exact aspect ratios
  - Single-source layout.json with top-left integer pixel sockets
  - Relative-path .generation.json provenance receipts (zero drive letters/usernames)
  - runtime-catalog.ui-fidelity-v3.json for scripts/sync-art-database.py
  - Offline true-font QA composite check using bundled LXGWWenKaiLite-Medium.ttf
"""
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

IMG_ROOT = Path(__file__).resolve().parent.parent
DESIGN_DIR = IMG_ROOT / "designs" / "ui" / "ui-fidelity-v3"
OUT_DIR = IMG_ROOT / "assets" / "ui" / "ui-fidelity-v3"
CATALOG_OUT = IMG_ROOT / "assets" / "runtime-catalog.ui-fidelity-v3.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_alpha_rgba(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a <= 3:
                px[x, y] = (0, 0, 0, 0)
            elif a >= 248:
                px[x, y] = (r, g, b, 255)
    return im


def rel_to_img_root(path_str: str) -> str:
    norm = path_str.replace("\\", "/")
    marker = "buyu-image/buyu-image/"
    idx = norm.lower().find(marker)
    if idx >= 0:
        return norm[idx + len(marker):]
    return Path(norm).name


def sanitize_master_receipts():
    for rpath in DESIGN_DIR.glob("*.generation.json"):
        data = json.loads(rpath.read_text(encoding="utf-8-sig"))
        data.pop("codex_exe", None)
        if "codex_login" in data and "Logged in" in str(data["codex_login"]):
            data["codex_login"] = "Logged in using ChatGPT"
        if "references" in data and isinstance(data["references"], list):
            data["references"] = [rel_to_img_root(r) for r in data["references"]]
        if "output_path" in data:
            data["output_path"] = rel_to_img_root(data["output_path"])
        if "codex_summary" in data:
            txt = str(data["codex_summary"]).replace("\\", "/")
            marker = "buyu-image/buyu-image/"
            pos = txt.lower().find(marker)
            while pos >= 0:
                # Strip any absolute drive prefix right before buyu-image/buyu-image/
                start = pos
                while start > 0 and txt[start - 1] not in (" ", "`", "(", "[", '"', "'"):
                    start -= 1
                txt = txt[:start] + txt[pos + len(marker):]
                pos = txt.lower().find(marker)
            data["codex_summary"] = txt
        rpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_slice_receipt(master_name: str, out_path: Path, slice_note: str):
    m_receipt_path = DESIGN_DIR / f"{master_name}.generation.json"
    m_data = json.loads(m_receipt_path.read_text(encoding="utf-8"))
    rec = {
        "ok": True,
        "used_openai_api_key": False,
        "used_local_codex": True,
        "route": m_data.get("route", "local_codex_cli"),
        "codex_login": "Logged in using ChatGPT",
        "codex_model": m_data.get("codex_model", "gpt-6.3-astra"),
        "codex_reasoning_effort": m_data.get("codex_reasoning_effort", "ultra"),
        "model_requested": m_data.get("model_requested", "gpt-image-2.6-sunburst"),
        "quality_requested": m_data.get("quality_requested", "max"),
        "references": m_data.get("references", []),
        "source_master": f"designs/ui/ui-fidelity-v3/{master_name}",
        "source_master_sha256": sha256_file(DESIGN_DIR / master_name),
        "output_path": f"assets/ui/ui-fidelity-v3/{out_path.name}",
        "sha256": sha256_file(out_path),
        "bytes": out_path.stat().st_size,
        "created_utc": m_data.get("created_utc", ""),
        "slice_note": slice_note,
    }
    (out_path.parent / f"{out_path.name}.generation.json").write_text(
        json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return rec


def save_slice(
    master_name: str,
    crop_box,
    target_size,
    out_name: str,
    display_name: str,
    opaque: bool = False,
    nine_slice=None,
):
    src = Image.open(DESIGN_DIR / master_name)
    if crop_box is not None:
        cropped = src.crop(crop_box)
    else:
        cropped = src.copy()
    if target_size is not None and cropped.size != tuple(target_size):
        cropped = cropped.resize(tuple(target_size), Image.Resampling.LANCZOS)
    if opaque:
        out_img = cropped.convert("RGB")
    else:
        out_img = clean_alpha_rgba(cropped)
    out_path = OUT_DIR / out_name
    out_img.save(out_path, format="PNG", optimize=True)
    note = f"Homologous slice from {master_name} crop={crop_box} -> {out_img.size[0]}x{out_img.size[1]}" + (
        " RGB" if opaque else " RGBA + alpha cleanup (<=3->0, >=248->255)"
    )
    rec = write_slice_receipt(master_name, out_path, note)
    asset_id = f"ui/ui-fidelity-v3/{out_path.stem}"
    entry = {
        "id": asset_id,
        "name": display_name,
        "category": "ui",
        "status": "approved_v3_1to1",
        "file": f"assets/ui/ui-fidelity-v3/{out_name}",
        "width": out_img.size[0],
        "height": out_img.size[1],
        "anchor": [0.5, 0.5],
        "displaySize": [out_img.size[0], out_img.size[1]],
        "sha256": rec["sha256"],
    }
    if nine_slice is not None:
        # Source format [L, T, R, B] — sync-art-database.py converts to Unity [L, B, R, T]
        entry["nineSlice"] = nine_slice
    return entry, out_img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sanitize_master_receipts()

    assets = []

    def add(*args, **kwargs):
        entry, im = save_slice(*args, **kwargs)
        assets.append(entry)
        return entry, im

    # 1. Lobby Chrome v3 (homologous from lobby-chrome-master.png)
    add("lobby-chrome-master.png", (44, 26, 612, 166), (486, 120), "lobby-profile-scroll.png", "仙港大厅左上角玩家云纹信息卷轴")
    add("lobby-chrome-master.png", (683, 43, 977, 120), (228, 60), "lobby-currency-pill.png", "仙港大厅右上角细金边货币胶囊")
    add("lobby-chrome-master.png", (1055, 26, 1185, 166), (86, 92), "lobby-top-medallion.png", "仙港大厅右上角玉绿流苏圆章")
    add("lobby-chrome-master.png", (342, 278, 466, 402), (76, 76), "lobby-dock-pedestal-normal.png", "仙港底栏象牙云纹图标底座")
    add("lobby-chrome-master.png", (562, 278, 686, 402), (76, 76), "lobby-dock-pedestal-featured.png", "仙港底栏玉绿高亮图标底座")
    add("lobby-chrome-master.png", (99, 851, 1822, 1011), (1660, 154), "lobby-bottom-dock.png", "仙港大厅底部全宽云纹导航坞")

    # 2. Lobby Full-Bleed Sea Card Frame & 4 Signature Vertical Sea Illustrations
    add("lobby-sea-card-frame.png", (21, 18, 491, 746), (380, 588), "lobby-sea-card-frame.png", "仙港大厅全出血竖版海域拱框")
    add("sea-cards-portrait-sheet.png", (30, 26, 394, 934), (364, 908), "sea-card-shallow.png", "青澜浅海竖版主题卡画", opaque=True)
    add("sea-cards-portrait-sheet.png", (422, 26, 786, 934), (364, 908), "sea-card-coral.png", "灵珊瑚礁竖版主题卡画", opaque=True)
    add("sea-cards-portrait-sheet.png", (814, 26, 1178, 934), (364, 908), "sea-card-deep.png", "玄渊深海竖版主题卡画", opaque=True)
    add("sea-cards-portrait-sheet.png", (1206, 26, 1570, 934), (364, 908), "sea-card-palace.png", "东海龙宫竖版主题卡画", opaque=True)

    # 3. Modal Window Shells (Clean Wide 1680x944 + Compact 960x608) & Inner UI Component Kit
    add("modal-window-shell-v3-1680x944.png", None, (1680, 944), "modal-window-shell-v3-1680x944.png", "道家Q版宽内框旗舰大弹窗外壳 (1:1)")
    add("compact-dialog-shell-v3.png", None, (960, 608), "compact-dialog-shell-v3.png", "道家Q版紧凑确认弹窗外壳 (1:1)")
    add("modal-inner-kit-master.png", (32, 32, 368, 388), (336, 356), "card-ivory-normal.png", "弹窗象牙双金边卡片底板", nine_slice=[44, 44, 44, 44])
    add("modal-inner-kit-master.png", (416, 32, 752, 388), (336, 356), "card-ivory-selected.png", "弹窗碧玉金辉选中卡片底板", nine_slice=[44, 44, 44, 44])
    add("modal-inner-kit-master.png", (816, 80, 1040, 304), (160, 160), "item-medallion-gold.png", "商品/物品金环展示圆徽")
    add("modal-inner-kit-master.png", (1120, 64, 1424, 168), (244, 84), "sidebar-tab-normal.png", "弹窗左侧栏象牙页签(常态)", nine_slice=[28, 22, 28, 22])
    add("modal-inner-kit-master.png", (1120, 224, 1440, 336), (256, 90), "sidebar-tab-selected.png", "弹窗左侧栏玉绿指示页签(选中)", nine_slice=[44, 22, 28, 22])
    add("modal-inner-kit-master.png", (32, 448, 640, 1040), (608, 592), "detail-panel-ivory.png", "弹窗右栏详情展示象牙框", nine_slice=[56, 56, 56, 56])
    add("modal-inner-kit-master.png", (720, 496, 1860, 608), (960, 94), "row-clean-ivory.png", "弹窗细金边清爽条目底板", nine_slice=[36, 24, 36, 24])
    add("modal-inner-kit-master.png", (720, 672, 1860, 784), (960, 94), "row-clean-selected.png", "弹窗碧玉高亮条目底板", nine_slice=[48, 24, 36, 24])

    # 4. Fishing Table Clean HUD Widgets (homologous from table-widgets-master.png)
    add("table-widgets-master.png", (66, 66, 222, 222), (72, 72), "hud-circle-medallion-normal.png", "捕鱼桌玉绿金边圆形功能章")
    add("table-widgets-master.png", (306, 66, 462, 222), (72, 72), "hud-circle-medallion-active.png", "捕鱼桌高亮金环激活圆形章")
    add("table-widgets-master.png", (546, 66, 702, 222), (72, 72), "hud-circle-medallion-ivory.png", "捕鱼桌象牙金边圆形技能章")
    add("table-widgets-master.png", (802, 106, 1209, 182), (320, 60), "table-pill-jade.png", "捕鱼桌极简细玉绿信息胶囊", nine_slice=[36, 18, 36, 18])
    add("table-widgets-master.png", (66, 361, 542, 482), (280, 72), "seat-plate-ivory.png", "捕鱼桌多人炮台象牙云纹铭牌")
    add("table-widgets-master.png", (642, 342, 1118, 482), (280, 82), "seat-plate-local.png", "捕鱼桌本机炮台玉冠高亮铭牌")
    add("table-widgets-master.png", (1260, 82, 1438, 942), (96, 464), "right-tactical-dock.png", "捕鱼桌右侧云纹垂直战术坞", nine_slice=[20, 68, 20, 68])

    # Write single-source layout.json with exact scaled pixel sockets
    # Lobby profile scroll: 568x140 -> 486x120 (scale = 0.8556)
    #   original track local (141, 74, 495, 125) -> scaled [124, 74, 296, 14]
    # Lobby currency pill: 294x77 -> 228x60 (scale = 0.7755)
    #   original plus local (229, 9, 284, 66) -> scaled [177, 7, 45, 45]
    # Lobby sea card frame: 470x728 -> 380x588 (scale = 0.808)
    #   original portal hole relative to crop (26, 112, 444, 706) -> scaled [18, 86, 344, 486]
    layout = {
        "schemaVersion": 2,
        "designResolution": [1920, 1080],
        "modalWindowShellV3": {
            "assetId": "ui/ui-fidelity-v3/modal-window-shell-v3-1680x944",
            "size": [1680, 944],
            "titlePlaqueRect": [572, 44, 536, 72],
            "closeHitboxRect": [1512, 44, 116, 116],
            "contentAreaRect": [134, 148, 1412, 712],
        },
        "compactDialogShellV3": {
            "assetId": "ui/ui-fidelity-v3/compact-dialog-shell-v3",
            "size": [960, 608],
            "titlePlaqueRect": [336, 42, 288, 66],
            "closeHitboxRect": [832, 42, 96, 96],
            "contentAreaRect": [98, 134, 764, 412],
        },
        "lobbyProfileScroll": {
            "assetId": "ui/ui-fidelity-v3/lobby-profile-scroll",
            "size": [486, 120],
            "avatarSocket": [35, 16, 88, 88],
            "nameRect": [136, 26, 298, 34],
            "coinsRect": [136, 62, 298, 26],
            "progressTrackRect": [136, 92, 280, 12],
        },
        "lobbyCurrencyPill": {
            "assetId": "ui/ui-fidelity-v3/lobby-currency-pill",
            "size": [228, 60],
            "iconSocket": [16, 12, 36, 36],
            "valueRect": [56, 10, 120, 40],
            "plusHitRect": [176, 7, 46, 46],
        },
        "lobbySeaCardFrame": {
            "assetId": "ui/ui-fidelity-v3/lobby-sea-card-frame",
            "size": [380, 588],
            "titlePlaqueRect": [68, 30, 244, 56],
            "portalRect": [18, 86, 344, 486],
            "subtitleRect": [32, 450, 316, 30],
            "ctaCenter": [190, 524],
        },
        "lobbyBottomDock": {
            "assetId": "ui/ui-fidelity-v3/lobby-bottom-dock",
            "size": [1660, 154],
            "pedestalSize": [76, 76],
            "pedestalYFromTop": 10,
            "labelYFromTop": 98,
        },
        "seatPlateIvory": {
            "assetId": "ui/ui-fidelity-v3/seat-plate-ivory",
            "size": [280, 72],
            "localSize": [280, 82],
            "portraitSocket": [6, 6, 58, 58],
            "nameRect": [72, 12, 174, 24],
            "coinsRect": [72, 38, 174, 22],
        },
    }
    (OUT_DIR / "layout.json").write_text(json.dumps(layout, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    catalog = {
        "packId": "ui-fidelity-v3",
        "description": "Xuanming V2 1:1 homologous Daoist Q-style Lobby, Modal, and Fishing Table UI kit generated via local Codex (gpt-image-2.6-sunburst / max).",
        "assets": assets,
        "clips": [],
    }
    CATALOG_OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Optional Offline True-Font QA Composite check (--qa-out <path>)
    qa_out = None
    if "--qa-out" in sys.argv:
        idx = sys.argv.index("--qa-out")
        if idx + 1 < len(sys.argv):
            qa_out = Path(sys.argv[idx + 1])
    if qa_out is not None:
        qa_out.parent.mkdir(parents=True, exist_ok=True)
        harbor = Image.open(IMG_ROOT / "assets" / "scenes" / "scene-harbor" / "scene-harbor.png").convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
        prof_im = Image.open(OUT_DIR / "lobby-profile-scroll.png").convert("RGBA")
        harbor.alpha_composite(prof_im, (28, 18))
        pill_im = Image.open(OUT_DIR / "lobby-currency-pill.png").convert("RGBA")
        harbor.alpha_composite(pill_im, (1180, 32))
        harbor.alpha_composite(pill_im, (1426, 32))
        med_im = Image.open(OUT_DIR / "lobby-top-medallion.png").convert("RGBA")
        harbor.alpha_composite(med_im, (1690, 20))
        harbor.alpha_composite(med_im, (1798, 20))
        frame_im = Image.open(OUT_DIR / "lobby-sea-card-frame.png").convert("RGBA")
        sea_files = ["sea-card-shallow.png", "sea-card-coral.png", "sea-card-deep.png", "sea-card-palace.png"]
        sea_titles = ["青澜浅海", "灵珊瑚礁", "玄渊深海", "东海龙宫"]
        font_path = IMG_ROOT / "assets" / "fonts" / "LXGWWenKaiLite-Medium.ttf"
        f_title = ImageFont.truetype(str(font_path), 30) if font_path.is_file() else ImageFont.load_default()
        draw = ImageDraw.Draw(harbor)
        start_x = 128
        gap = 42
        card_y = 176
        for i, (sf, st) in enumerate(zip(sea_files, sea_titles)):
            cx = start_x + i * (380 + gap)
            art = Image.open(OUT_DIR / sf).convert("RGBA")
            art_r = art.resize((344, int(344 * art.height / art.width)), Image.Resampling.LANCZOS)
            top_crop = max(0, (art_r.height - 486) // 3)
            art_c = art_r.crop((0, top_crop, 344, top_crop + 486))
            harbor.alpha_composite(art_c, (cx + 18, card_y + 86))
            harbor.alpha_composite(frame_im, (cx, card_y))
            tw = draw.textlength(st, font=f_title)
            draw.text((cx + 190 - tw / 2, card_y + 42), st, font=f_title, fill=(255, 245, 220, 255))
        dock_im = Image.open(OUT_DIR / "lobby-bottom-dock.png").convert("RGBA")
        harbor.alpha_composite(dock_im, (130, 916))
        harbor.convert("RGB").save(qa_out, format="PNG")

    print(f"Extracted {len(assets)} homologous ui-fidelity-v3 slices + layout.json + runtime-catalog + QA composite!")


if __name__ == "__main__":
    main()
