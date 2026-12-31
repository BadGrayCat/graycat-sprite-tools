from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image
from .extract import ExtractionError, extract_sprites


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract aligned transparent sprite frames.")
    parser.add_argument("sheet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--columns", type=int, required=True)
    parser.add_argument("--rows", type=int, required=True)
    parser.add_argument("--size", type=int, default=384)
    parser.add_argument("--padding", type=int, default=32)
    parser.add_argument("--baseline", type=int)
    parser.add_argument("--threshold", type=int, default=150)
    parser.add_argument("--min-area", type=int, default=50)
    parser.add_argument("--halo", type=int, default=6)
    parser.add_argument("--alpha-floor", type=int, default=0)
    args = parser.parse_args()
    try:
        with Image.open(args.sheet) as image:
            frames = extract_sprites(image, columns=args.columns, rows=args.rows,
                                     size=args.size, padding=args.padding, baseline=args.baseline,
                                     threshold=args.threshold, min_area=args.min_area,
                                     halo=args.halo, alpha_floor=args.alpha_floor)
        args.output.mkdir(parents=True, exist_ok=True)
        paths = [args.output / f"frame-{f.index:03}.png" for f in frames]
        report = args.output / "frames.json"
        if any(p.exists() for p in [*paths, report]):
            raise ExtractionError("refusing to overwrite existing output files")
        for frame, path in zip(frames, paths):
            frame.image.save(path)
        report.write_text(json.dumps([f.metadata() for f in frames], indent=2) + "\n")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(f"Extracted {len(frames)} frames to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
