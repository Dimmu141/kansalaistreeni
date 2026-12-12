"""Build the landing page's images and font into play/site/assets from the Play graphics.

    python scripts/build-site-assets.py

Screenshots are resized to 540 px wide WebP. Screenshot 6 is left out because it
still says eight support languages.
"""
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "play"
ASSETS = PLAY / "site" / "assets"
SCREENSHOTS = ["1-home-fi", "2-path-fi", "3-explain-fi", "5-exam-fi", "4-results-fi"]


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name in SCREENSHOTS:
        with Image.open(PLAY / "screenshots" / f"{name}.png") as image:
            image = image.convert("RGB")
            image.thumbnail((540, 1080), Image.LANCZOS)
            image.save(ASSETS / f"{name}.webp", "WEBP", quality=82, method=6)
    with Image.open(PLAY / "icon-512.png") as icon:
        icon = icon.convert("RGBA")
        icon.resize((192, 192), Image.LANCZOS).save(ASSETS / "icon-192.png", optimize=True)
        icon.resize((32, 32), Image.LANCZOS).save(ASSETS / "favicon-32.png", optimize=True)
        icon.resize((180, 180), Image.LANCZOS).convert("RGB").save(ASSETS / "apple-touch-icon.png", optimize=True)
    with Image.open(PLAY / "feature-graphic.png") as graphic:
        graphic.convert("RGB").save(ASSETS / "og-image.jpg", "JPEG", quality=85, optimize=True)
    shutil.copyfile(ROOT / "app" / "src" / "main" / "res" / "font" / "figtree.ttf", ASSETS / "figtree.ttf")
    for path in sorted(ASSETS.iterdir()):
        print(f"{path.name:24} {path.stat().st_size // 1024:>4} KB")


if __name__ == "__main__":
    main()
