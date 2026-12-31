"""Generate a synthetic sprite sheet; no borrowed or personal artwork."""
from pathlib import Path
from PIL import Image, ImageDraw
import sys

out = Path(sys.argv[1] if len(sys.argv) > 1 else "demo.png")
sheet = Image.new("RGBA", (240, 160))
draw = ImageDraw.Draw(sheet)
for i, (x, y, height) in enumerate([(52, 30, 42), (165, 18, 51), (60, 99, 38), (180, 94, 46)]):
    draw.ellipse((x-18, y, x+18, y+height), fill=(74, 155, 216, 255))
    draw.ellipse((x-9, y+10, x-4, y+15), fill=(20, 35, 50, 255))
    draw.ellipse((x+4, y+10, x+9, y+15), fill=(20, 35, 50, 255))
    draw.line((x-5, y+25, x+5, y+25), fill=(20, 35, 50, 255), width=2)
sheet.save(out)
