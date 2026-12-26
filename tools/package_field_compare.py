#!/usr/bin/env python3
"""Bundle the 4.69 Android field comparison into one offline HTML file."""
import argparse
import base64
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "doc/field-audit/4.69/compare.html"
PREVIEW = ROOT / ".github/preview/v4.69"
PLACEHOLDER = "const pictures={};"


def bundle(src, folder, target):
    if src.resolve() == target.resolve():
        raise ValueError("Use a separate output path for the offline edition")
    html = src.read_text(encoding="utf-8")
    if html.count(PLACEHOLDER) != 1:
        raise ValueError("Expected an unbundled comparison page")
    data = html.split('<script id="frames" type="application/json">', 1)[1].split("</script>", 1)[0]
    rows = json.loads(data)
    if not rows or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Map ids must be present and unique")
    pictures = {}
    moved = 0
    for row in rows:
        key = row["id"]
        if not re.fullmatch("[a-z0-9_]+", key):
            raise ValueError(key)
        moved += row["old"] != row["now"]
        for version in ("d68_", "d69_"):
            name = version + key
            image = (folder / (name + ".png")).read_bytes()
            if not image.startswith(b"\x89PNG\r\n\x1a\n") or struct.unpack(">II", image[16:24]) != (1080, 720):
                raise ValueError("Expected 1080 x 720 Android screenshot in " + name)
            pictures[name] = "data:image/png;base64," + base64.b64encode(image).decode("ascii")
    payload = "const pictures=" + json.dumps(pictures, separators=(",", ":")) + ";"
    target.write_text(html.replace(PLACEHOLDER, payload), encoding="utf-8")
    print(f"{len(rows)} locations, {moved} adjusted arrivals, {len(pictures)} screenshots, {target.stat().st_size} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    bundle(SOURCE, PREVIEW, options.output)
