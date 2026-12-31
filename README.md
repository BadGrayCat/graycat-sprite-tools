# GrayCat Sprite Tools

A contour-aware sprite-sheet extraction utility for independent 2D animation developers. It grew out of the sprite preparation pipeline in the GrayCat Pet iOS prototype, where rigid grid cropping could cut off ears, hands and other features. Every animation frame should retain the full silhouette, while remaining aligned on a consistent stage.

## Features

- Extracts connected foreground silhouettes from transparent RGBA sprite sheets.
- Assigns each silhouette to a nominal grid cell using its center rather than clipping it to that cell.
- Preserves soft alpha edges near the silhouette and isolates neighboring sprites.
- Uses the **same scale** for all frames, centers them horizontally and anchors them to a common bottom baseline.
- Emits transparent PNG frames and a JSON geometry manifest.
- Reports ambiguous or missing components instead of silently exporting damaged assets.
- Runs locally; no network calls, API tokens, accounts, private assets or telemetry.

## Quick start

Python 3.10 or newer:

```sh
python -m pip install .
python examples/make_demo.py demo.png
graycat-sprites demo.png frames --columns 2 --rows 2
```

The demo generates four simple synthetic characters. You may also use your own transparent PNG sprite sheet. Each cell should contain exactly one connected foreground silhouette above the chosen alpha threshold. Disconnected accessories, opaque backgrounds, and overlapping foregrounds are not supported; review the result visually. Tune `--threshold`, `--min-area`, `--halo`, `--size`, `--padding`, `--baseline` and `--alpha-floor` for your source. The output directory can exist but the CLI refuses to overwrite its frame or manifest files.

## Python API

```python
from PIL import Image
from graycat_sprites import extract_sprites

with Image.open("sprites.png") as sheet:
    frames = extract_sprites(sheet, columns=5, rows=6, padding=32)
for frame in frames:
    frame.image.save(f"pose-{frame.index:02d}.png")
    print(frame.metadata())
```

Coordinate bounds are half-open (left, top, right, bottom), in source pixels. The output manifest stores each source and crop rectangle, target offset, output canvas size and a shared scale. For a grid where artwork crosses nominal cell boundaries but remains physically separated, the alpha contour is used rather than an arbitrary crop grid.

## Development

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Please describe any extraction defect with a minimal, synthetic or appropriately licensed source sheet. Do not include personal data or copyrighted assets that you cannot share.

The original commercial/private application and its artwork are **not** included. This project is independently usable and is intended for continued maintenance. Contributions improving extraction, validation, documentation and accessibility are welcome.

License: MIT.
