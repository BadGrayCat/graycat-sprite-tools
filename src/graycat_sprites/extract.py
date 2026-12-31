"""Isolate connected alpha silhouettes; align all frames without per-frame scaling."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, find_objects, label


class ExtractionError(ValueError):
    """Malformed or ambiguous source sheet."""


@dataclass(frozen=True)
class Frame:
    index: int
    image: Image.Image
    source_bounds: tuple[int, int, int, int]
    crop_bounds: tuple[int, int, int, int]
    offset: tuple[int, int]
    scale: float

    def metadata(self) -> dict[str, Any]:
        return {"index": self.index, "source_bounds": list(self.source_bounds),
                "crop_bounds": list(self.crop_bounds), "offset": list(self.offset),
                "size": list(self.image.size), "scale": self.scale}


def extract_sprites(sheet: Image.Image, *, columns: int, rows: int,
                    size: int = 384, padding: int = 32, baseline: int | None = None,
                    threshold: int = 150, min_area: int = 50, halo: int = 6,
                    alpha_floor: int = 0) -> list[Frame]:
    """Extract one strong connected foreground per nominal grid cell, in row order.

    All sprites share a scale and baseline, preserving relative character sizes.
    Transparent edge pixels within the halo are retained; adjacent objects are masked.
    Ambiguous or missing cells and overlapping contour bounds fail explicitly.
    """
    if columns < 1 or rows < 1 or size < 1 or not 0 <= padding < size / 2:
        raise ExtractionError("invalid grid or output size/padding")
    if not 0 <= alpha_floor < threshold <= 254 or min_area < 1 or halo < 0:
        raise ExtractionError("invalid alpha threshold, min_area or halo")
    baseline = size - padding if baseline is None else baseline
    if not padding < baseline <= size - padding:
        raise ExtractionError("baseline must leave top and bottom padding")
    rgba = np.asarray(sheet.convert("RGBA")).copy()
    h, w = rgba.shape[:2]
    alpha = rgba[:, :, 3]
    components, count = label(alpha > threshold)
    counts = np.bincount(components.ravel())
    boxes: dict[int, tuple[int, int, int, int, int]] = {}
    for ident, obj in enumerate(find_objects(components), start=1):
        if obj is None or counts[ident] < min_area:
            continue
        yy, xx = obj
        col = min(columns - 1, int((xx.start + xx.stop) / 2 * columns / w))
        row = min(rows - 1, int((yy.start + yy.stop) / 2 * rows / h))
        index = row * columns + col
        if index in boxes:
            raise ExtractionError(f"multiple foreground components in cell {index}")
        boxes[index] = (xx.start, yy.start, xx.stop, yy.stop, ident)
    missing = sorted(set(range(rows * columns)) - boxes.keys())
    if missing:
        raise ExtractionError(f"missing foreground in cells {missing}")
    crops = {}
    for index, (x1, y1, x2, y2, ident) in boxes.items():
        for margin in range(halo, -1, -1):
            l, t, r, b = max(0, x1-margin), max(0, y1-margin), min(w, x2+margin), min(h, y2+margin)
            if not any(j != ident and l < x4 and r > x3 and t < y4 and b > y3
                       for x3, y3, x4, y4, j in boxes.values()):
                crops[index] = (l, t, r, b)
                break
        else:
            raise ExtractionError(f"overlapping bounding boxes at cell {index}")
    max_width = max(r-l for l,t,r,b in crops.values())
    max_height = max(b-t for l,t,r,b in crops.values())
    scale = min((size - 2 * padding) / max_width, (baseline - padding) / max_height)
    frames = []
    for index in range(rows * columns):
        l, t, r, b = crops[index]
        ident = boxes[index][4]
        pixels = rgba[t:b, l:r].copy()
        mask = components[t:b, l:r] == ident
        if halo:
            mask = binary_dilation(mask, iterations=halo)
        clean_alpha = (pixels[:, :, 3].astype(np.float32) - alpha_floor) * 255 / (255 - alpha_floor)
        pixels[:, :, 3] = np.where(mask, np.clip(np.rint(clean_alpha), 0, 255), 0).astype(np.uint8)
        pixels[pixels[:, :, 3] == 0, :3] = 0
        sw, sh = max(1, round((r-l)*scale)), max(1, round((b-t)*scale))
        source = Image.fromarray(pixels).resize((sw, sh), Image.Resampling.LANCZOS)
        out = Image.new("RGBA", (size, size))
        ox, oy = (size-sw)//2, baseline-sh
        out.paste(source, (ox, oy))
        frames.append(Frame(index, out, boxes[index][:4], crops[index], (ox, oy), scale))
    return frames
