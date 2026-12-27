"""Subset Noto Sans CJK SC to text used by the game. Pass the Sans2.004 Regular OTF."""
import argparse
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from asset_paths import project_path
import field_symbols

FONTS = Path(project_path("assets/fonts"))


def onscreen():
    chars = set(range(32, 127))
    for folder, pattern in [("core","*.gd"), ("scenes","*.gd"), ("content","*.json")]:
        for path in Path(project_path(folder)).rglob(pattern):
            chars.update(map(ord, path.read_text()))
    return {c for c in chars if c >= 32}


def check():
    required = onscreen()
    available = set()
    for face in ("field-sans.otf", "field-symbols.ttf"):
        with TTFont(FONTS/face) as font:
            available.update(font.getBestCmap())
    missing = "".join(map(chr,sorted(required-available)))
    print(f"UI text: {len(required)} distinct characters, missing {len(missing)} {missing}")
    if missing:
        raise SystemExit(1)


def build(source):
    chars = onscreen()
    # Box names and search terms are typed by the player. Web builds cannot
    # rely on the host having a usable Chinese font for arbitrary names.
    for lead in range(0xb0,0xf8):
        row = b"".join(bytes([lead, trail]) for trail in range(0xa1,0xff))
        chars.update(map(ord,row.decode("gb2312",errors="ignore")))
    chars.update(range(0x3000,0x3100))
    chars.update(range(0xff01,0xff5f))
    opts = subset.Options()
    opts.recalc_timestamp = False
    font = TTFont(source, recalcTimestamp=False)
    comp = subset.Subsetter(options=opts)
    comp.populate(unicodes=sorted(chars))
    comp.subset(font)
    for record in font["name"].names:
        if record.nameID in (1, 3, 4, 6, 16):
            name = "PokeSagaFieldSans" if record.nameID in (3,6) else "PokeSaga Field Sans"
            record.string = name.encode(record.getEncoding())
    out = FONTS/"field-sans.otf"
    out.parent.mkdir(parents=True, exist_ok=True)
    font.save(out)
    field_symbols.build(FONTS/"field-symbols.ttf")
    print(f"{len(font.getBestCmap())} glyph mappings, {out.stat().st_size} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path,nargs="?")
    parser.add_argument("--check",action="store_true",help="Check the fonts already in the build.")
    arguments = parser.parse_args()
    if not arguments.check:
        if not arguments.source:
            parser.error("Provide an OTF or use --check")
        build(arguments.source)
    check()
