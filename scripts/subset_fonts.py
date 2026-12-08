"""Create the small, self-contained WOFF2 fonts embedded in the profile SVGs."""
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

CHARS = (
    "".join(chr(c) for c in range(32, 127))
    + "·—–’“”‘’°×→←↑↓↗↘•…©"
)
OUT = Path("assets/fonts")

JOBS = [
    ("assets/fonts/src/SpaceGrotesk.ttf", 400, "SpaceGrotesk-Regular.woff2"),
    ("assets/fonts/src/SpaceGrotesk.ttf", 600, "SpaceGrotesk-SemiBold.woff2"),
    ("assets/fonts/src/JetBrainsMono.ttf", 400, "JetBrainsMono-Regular.woff2"),
    ("assets/fonts/src/InstrumentSerif.ttf", 400, "InstrumentSerif-Regular.woff2"),
]


def main() -> None:
    for src, weight, name in JOBS:
        font = TTFont(src)
        if "fvar" in font:
            instance = instantiateVariableFont(font, {"wght": weight})
        else:
            instance = font
        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = ["kern", "liga", "calt", "ccmp", "mark", "mkmk"]
        options.name_IDs = ["*"]
        options.name_legacy = True
        options.name_languages = ["*"]
        options.notdef_outline = True
        options.drop_tables += ["DSIG"]
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(text=CHARS)
        subsetter.subset(instance)
        instance.flavor = "woff2"
        instance.save(OUT / name)
        print(f"{name}: {(OUT / name).stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
