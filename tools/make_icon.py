"""Draws the app icon (ui/icon.ico): a dark rounded square with a laptop outline."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
S = 1024

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((40, 40, S - 40, S - 40), radius=230, fill=(24, 24, 26, 255))
w = 54
d.rounded_rectangle((262, 300, S - 262, 640), radius=44, outline=(255, 255, 255, 255), width=w)
d.rounded_rectangle((190, 712, S - 190, 712 + w), radius=w // 2, fill=(255, 255, 255, 255))
img.save(ROOT / "ui" / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
img.resize((256, 256), Image.LANCZOS).save(ROOT / "docs" / "icon.png")
print("ok")
