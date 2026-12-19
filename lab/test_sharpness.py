import unittest
from PIL import Image, ImageDraw, ImageFilter
from sharpness import screen

class SharpnessTests(unittest.TestCase):
    def test_selective_focus(self):
        im = Image.new("L", (600, 600))
        draw = ImageDraw.Draw(im)
        for x in range(0, 600, 40):
            draw.rectangle((x, 0, x+19, 599), fill=240)
        soft = im.filter(ImageFilter.GaussianBlur(6))
        self.assertEqual(screen(soft)["decision"], "hold")
        soft.paste(im.crop((0, 0, 160, 160)), (0, 0))
        self.assertEqual(screen(soft)["decision"], "keep")

    def test_blank(self):
        self.assertEqual(screen(Image.new("L", (600, 600)))["decision"], "review")
