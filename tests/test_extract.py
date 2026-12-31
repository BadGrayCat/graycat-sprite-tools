import tempfile
import unittest
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from graycat_sprites import ExtractionError, extract_sprites


def sheet():
    image = Image.new("RGBA", (160, 100))
    painter = ImageDraw.Draw(image)
    painter.rectangle((20, 15, 44, 60), fill=(255, 20, 0, 255))
    painter.rectangle((100, 25, 139, 75), fill=(0, 20, 255, 255))
    return image


class ExtractionTests(unittest.TestCase):
    def test_alignment_and_shared_scale(self):
        frames = extract_sprites(sheet(), columns=2, rows=1, size=96, padding=8, halo=0)
        self.assertEqual(len(frames), 2)
        self.assertEqual(frames[0].scale, frames[1].scale)
        for f in frames:
            self.assertEqual(f.image.size, (96, 96))
            l,t,r,b = f.image.getchannel("A").getbbox()
            self.assertEqual(b, 88)
            self.assertGreaterEqual(min(l,t,96-r,96-b), 8)
        self.assertLess(frames[0].image.getchannel("A").getbbox()[2] - frames[0].image.getchannel("A").getbbox()[0],
                        frames[1].image.getchannel("A").getbbox()[2] - frames[1].image.getchannel("A").getbbox()[0])

    def test_missing_cell(self):
        with self.assertRaisesRegex(ExtractionError, "missing"):
            extract_sprites(sheet(), columns=3, rows=1)

    def test_duplicate_cell(self):
        image = sheet()
        ImageDraw.Draw(image).rectangle((50, 15, 60, 28), fill=(0, 255, 0, 255))
        with self.assertRaisesRegex(ExtractionError, "multiple"):
            extract_sprites(image, columns=2, rows=1)

    def test_halo_keeps_faint_edge_but_not_noise(self):
        image = sheet()
        image.putpixel((19, 20), (255, 20, 0, 80))
        image.putpixel((5, 5), (255, 255, 255, 80))
        frame = extract_sprites(image, columns=2, rows=1, size=96, padding=8, halo=3)[0]
        self.assertGreater(frame.image.getchannel("A").getbbox()[0], 0)
        self.assertFalse(any(r > 0 and g > 100 and b > 100 and a > 0 for r,g,b,a in __import__("numpy").asarray(frame.image).reshape(-1,4)))

    def test_invalid_parameters(self):
        with self.assertRaises(ExtractionError):
            extract_sprites(sheet(), columns=0, rows=1)

    def test_cli_and_non_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); sheet().save(d/"sheet.png")
            cmd = [sys.executable, "-m", "graycat_sprites.cli", str(d/"sheet.png"), str(d/"out"), "--columns", "2", "--rows", "1"]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertTrue((d/"out/frame-000.png").exists())
            self.assertTrue((d/"out/frames.json").exists())
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
