"""Turn the portrait photo into an ink-on-paper halftone plate."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

SRC = Path("assets/portrait-source.jpg")
OUT = Path("assets/portrait-q64.png")
PREVIEW = Path("assets/preview/portrait-preview.png")

# Head-and-shoulders crop, matched to the 380 x 496 portrait window (0.766).
# A little headroom keeps the hair off the top edge and reads as a real print.
CROP = (150, 92, 505, 555)
OUT_W, OUT_H = 720, 940
SPACING = 5
MAX_R = SPACING * 0.55

TOP = (40, 34, 25)         # warm black ink
BOTTOM = (64, 58, 49)      # slightly lighter ink at the shoulders


def make_plate() -> Image.Image:
    img = (
        Image.open(SRC)
        .convert("RGB")
        .crop(CROP)
        .resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    )
    gray = ImageOps.autocontrast(ImageOps.grayscale(img), cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.0)
    gray = ImageEnhance.Brightness(gray).enhance(1.04)

    plate = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(plate)
    px = gray.load()

    for y in range(SPACING // 2, OUT_H, SPACING):
        for x in range(SPACING // 2, OUT_W, SPACING):
            lum = px[x, y] / 255.0
            # Shadows carry the ink, highlights stay as bare paper.
            darkness = max(0.0, min(1.0, (0.94 - lum) / 0.82)) ** 1.10
            radius = MAX_R * darkness
            if radius < 0.35:
                continue
            t = y / OUT_H
            color = tuple(
                int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3)
            )
            alpha = int(255 * 0.86 * (0.40 + 0.60 * darkness))
            draw.ellipse(
                (x - radius, y - radius, x + radius, y + radius),
                fill=(*color, alpha),
            )

    return plate


def main() -> None:
    if not SRC.exists():
        raise SystemExit(
            f"Missing {SRC}. This file is intentionally not committed; drop a "
            "local photo there (EXIF stripped) and run the script again."
        )
    plate = make_plate()
    # A 64-colour palette keeps the halftone under 25 KB while preserving alpha.
    quantized = plate.quantize(colors=64, method=Image.Quantize.FASTOCTREE)
    quantized.save(OUT, optimize=True)
    print(f"{OUT}: {OUT.stat().st_size:,} bytes")

    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    bg = Image.new("RGB", (OUT_W, OUT_H), (243, 238, 227))
    bg.paste(plate, (0, 0), plate)
    bg.save(PREVIEW)
    print(f"{PREVIEW}: {PREVIEW.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
