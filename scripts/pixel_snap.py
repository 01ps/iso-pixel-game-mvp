#!/usr/bin/env python3
"""Deterministic Pixel Snap, Unified Palette, Chroma-Key Removal, and Sheet Slicer.

Usage:
  python3 pixel_snap.py extract-palette input.png --width 640 --height 360 --colors 128 --out-img style_key_snapped.png --out-palette palette.json
  python3 pixel_snap.py snap input.png --palette palette.json --width 480 --height 270 --out output.png [--chroma-key #FF00FF] [--tolerance 65]
  python3 pixel_snap.py slice sheet.png --cols 8 --rows 1 --out-dir frames/ [--trim-bottom-pivot]
"""

import argparse
import json
import os
from typing import Tuple

import numpy as np
from PIL import Image


def parse_hex_color(hex_str: str) -> Tuple[int, int, int]:
    hex_str = hex_str.strip().lstrip("#")
    if len(hex_str) != 6:
        raise ValueError(f"Expected 6-digit hex color, got: {hex_str}")
    return (int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))


def remove_chroma_key(rgba: np.ndarray, key_rgb: Tuple[int, int, int], tolerance: float) -> np.ndarray:
    """Remove solid chroma-key background (e.g. #FF00FF) and clean border spill."""
    out = rgba.copy()
    rgb = out[:, :, :3].astype(np.float32)
    key = np.array(key_rgb, dtype=np.float32)
    dist = np.linalg.norm(rgb - key, axis=2)

    # Hard transparency for background pixels within tolerance
    bg_mask = dist <= tolerance
    out[bg_mask, 3] = 0

    # Clean semi-transparent / magenta-tinted fringe pixels right outside tolerance
    fringe_mask = (dist > tolerance) & (dist <= tolerance * 1.35) & (out[:, :, 3] > 0)
    if key_rgb == (255, 0, 255) and np.any(fringe_mask):
        # Suppress magenta spill by clamping red/blue toward green channel slightly
        r = out[:, :, 0].astype(np.float32)
        g = out[:, :, 1].astype(np.float32)
        b = out[:, :, 2].astype(np.float32)
        magenta_excess = np.minimum(r, b) - g
        spill = fringe_mask & (magenta_excess > 40)
        out[spill, 3] = 0

    # Enforce binary alpha (0 or 255) for crisp pixel art
    out[:, :, 3] = np.where(out[:, :, 3] >= 128, 255, 0).astype(np.uint8)
    return out


def block_snap_rgba(img: Image.Image, target_w: int, target_h: int) -> np.ndarray:
    """Snap a high-res image to exact pixel grid using median color per cell (no blur)."""
    rgba = np.array(img.convert("RGBA"))
    src_h, src_w, _ = rgba.shape

    y_edges = np.linspace(0, src_h, target_h + 1, dtype=int)
    x_edges = np.linspace(0, src_w, target_w + 1, dtype=int)

    out = np.zeros((target_h, target_w, 4), dtype=np.uint8)
    for y in range(target_h):
        y0, y1 = y_edges[y], max(y_edges[y] + 1, y_edges[y + 1])
        for x in range(target_w):
            x0, x1 = x_edges[x], max(x_edges[x] + 1, x_edges[x + 1])
            cell = rgba[y0:y1, x0:x1]
            alpha = cell[:, :, 3]
            opaque = alpha >= 128
            if np.mean(opaque) < 0.5:
                out[y, x] = (0, 0, 0, 0)
            else:
                opaque_rgb = cell[opaque][:, :3]
                out[y, x, :3] = np.median(opaque_rgb, axis=0).astype(np.uint8)
                out[y, x, 3] = 255
    return out


def map_to_palette(rgba: np.ndarray, palette_rgb: np.ndarray) -> np.ndarray:
    """Map every opaque pixel to the nearest color in palette_rgb (N x 3)."""
    out = rgba.copy()
    opaque_mask = out[:, :, 3] >= 128
    if not np.any(opaque_mask):
        return out

    pixels = out[opaque_mask][:, :3].astype(np.int32)
    pal = palette_rgb.astype(np.int32)

    # Chunked nearest-neighbor search to keep memory low
    mapped = np.empty_like(pixels, dtype=np.uint8)
    chunk_size = 16384
    for i in range(0, len(pixels), chunk_size):
        chunk = pixels[i : i + chunk_size]
        diff = chunk[:, None, :] - pal[None, :, :]
        dists = np.sum(diff * diff, axis=2)
        nearest_idx = np.argmin(dists, axis=1)
        mapped[i : i + chunk_size] = palette_rgb[nearest_idx]

    out[opaque_mask, :3] = mapped
    out[opaque_mask, 3] = 255
    out[~opaque_mask] = (0, 0, 0, 0)
    return out


def cmd_extract_palette(args: argparse.Namespace) -> None:
    img = Image.open(args.input).convert("RGBA")
    snapped = block_snap_rgba(img, args.width, args.height)
    snapped_img = Image.fromarray(snapped, mode="RGBA")

    # Quantize RGB using median cut (Pillow FASTOCTREE / MEDIANCUT)
    rgb_img = snapped_img.convert("RGB")
    quantized = rgb_img.quantize(colors=args.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = quantized.getpalette()[: args.colors * 3]
    palette_rgb = np.array(raw_pal, dtype=np.uint8).reshape(-1, 3)

    # Deduplicate palette entries
    palette_rgb = np.unique(palette_rgb, axis=0)

    final_rgba = map_to_palette(snapped, palette_rgb)
    Image.fromarray(final_rgba, mode="RGBA").save(args.out_img)

    palette_data = {
        "colors_count": int(len(palette_rgb)),
        "target_resolution": [args.width, args.height],
        "palette_rgb": palette_rgb.tolist(),
        "palette_hex": [f"#{r:02X}{g:02X}{b:02X}" for r, g, b in palette_rgb],
    }
    with open(args.out_palette, "w", encoding="utf-8") as f:
        json.dump(palette_data, f, indent=2)

    print(f"Saved snapped Style Key to {args.out_img} ({args.width}x{args.height})")
    print(f"Saved unified palette ({len(palette_rgb)} colors) to {args.out_palette}")


def cmd_snap(args: argparse.Namespace) -> None:
    img = Image.open(args.input).convert("RGBA")
    rgba = np.array(img)

    if args.chroma_key:
        key_rgb = parse_hex_color(args.chroma_key)
        rgba = remove_chroma_key(rgba, key_rgb, args.tolerance)
        img = Image.fromarray(rgba, mode="RGBA")

    snapped = block_snap_rgba(img, args.width, args.height)

    if args.palette:
        with open(args.palette, "r", encoding="utf-8") as f:
            pal_data = json.load(f)
        palette_rgb = np.array(pal_data["palette_rgb"], dtype=np.uint8)
        snapped = map_to_palette(snapped, palette_rgb)

    Image.fromarray(snapped, mode="RGBA").save(args.out)
    opaque = snapped[snapped[:, :, 3] == 255][:, :3]
    unique_colors = len(np.unique(opaque, axis=0)) if len(opaque) else 0
    print(f"Saved {args.out} ({args.width}x{args.height}, {unique_colors} unique opaque colors)")


def cmd_slice(args: argparse.Namespace) -> None:
    os.makedirs(args.out_dir, exist_ok=True)
    img = Image.open(args.input).convert("RGBA")
    w, h = img.size
    cell_w = w // args.cols
    cell_h = h // args.rows

    idx = 0
    for r in range(args.rows):
        for c in range(args.cols):
            box = (c * cell_w, r * cell_h, (c + 1) * cell_w, (r + 1) * cell_h)
            frame = img.crop(box)
            if args.trim_bottom_pivot:
                arr = np.array(frame)
                ys, xs = np.where(arr[:, :, 3] >= 128)
                if len(xs) > 0:
                    x_min, x_max = int(xs.min()), int(xs.max())
                    y_min, y_max = int(ys.min()), int(ys.max())
                    crop = frame.crop((x_min, y_min, x_max + 1, y_max + 1))
                    aligned = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
                    paste_x = (cell_w - crop.width) // 2
                    paste_y = cell_h - crop.height
                    aligned.paste(crop, (paste_x, paste_y))
                    frame = aligned
            out_path = os.path.join(args.out_dir, f"frame_{idx:02d}.png")
            frame.save(out_path)
            idx += 1

    print(f"Sliced {idx} frames ({cell_w}x{cell_h}) into {args.out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pixel Snap & Palette Tool for Isometric HD-2D MVP")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ext = sub.add_parser("extract-palette", help="Snap Style Key and extract master palette")
    p_ext.add_argument("input", help="Path to high-res Style Key image")
    p_ext.add_argument("--width", type=int, default=640)
    p_ext.add_argument("--height", type=int, default=360)
    p_ext.add_argument("--colors", type=int, default=128)
    p_ext.add_argument("--out-img", default="style_key_snapped.png")
    p_ext.add_argument("--out-palette", default="palette.json")
    p_ext.set_defaults(func=cmd_extract_palette)

    p_snap = sub.add_parser("snap", help="Snap asset to pixel grid and quantize to master palette")
    p_snap.add_argument("input", help="Path to input image")
    p_snap.add_argument("--palette", default="", help="Path to palette.json")
    p_snap.add_argument("--width", type=int, required=True)
    p_snap.add_argument("--height", type=int, required=True)
    p_snap.add_argument("--out", required=True)
    p_snap.add_argument("--chroma-key", default="", help="Hex background color to remove, e.g. #FF00FF")
    p_snap.add_argument("--tolerance", type=float, default=65.0)
    p_snap.set_defaults(func=cmd_snap)

    p_slice = sub.add_parser("slice", help="Slice a grid spritesheet into individual PNG frames")
    p_slice.add_argument("input", help="Path to spritesheet PNG")
    p_slice.add_argument("--cols", type=int, required=True)
    p_slice.add_argument("--rows", type=int, required=True)
    p_slice.add_argument("--out-dir", required=True)
    p_slice.add_argument("--trim-bottom-pivot", action="store_true", help="Align sprite feet to bottom-center")
    p_slice.set_defaults(func=cmd_slice)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
