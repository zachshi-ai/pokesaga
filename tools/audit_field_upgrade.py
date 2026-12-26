#!/usr/bin/env python3
"""Sample possible old save positions against the previous study APK.

Read local map JSON only. Connected floor here is a broad filter, not a
claim that every square could actually be reached in a particular story
state. Feed the result to test_field_upgrade.gd for engine-level checks.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy import ndimage

from audit_region_paths import REGIONS, ROOT, files_for


def terrain(doc):
    p = doc.get("physics", {})
    if "collision" in p:
        floor = np.asarray(p["collision"]) == 0
        water = np.zeros_like(floor)
        if "water" in p:
            water = np.asarray(p["water"]) == 1
        floor &= ~water
    else:
        floor = ~np.isin(doc["tiles"], [1, 2, 6, 7])
        water = np.asarray(doc["tiles"]) == 2
    return floor, water


def landing_masks(doc, previous=False):
    floor, water = terrain(doc)
    h, w = floor.shape
    doors = [d["at"] for d in doc.get("warps", [])]
    if previous:
        # Discard e.g. walkable but sealed exterior padding in the old matrix.
        components, count = ndimage.label(floor | water)
        connected = np.zeros(count + 1, bool)
        for x, y in [doc["spawn"], *doors]:
            for i, j in ((x, y), (x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if 0 <= i < w and 0 <= j < h:
                    connected[components[j, i]] = True
        floor &= connected[components]
        water &= connected[components]
    people = [n["at"] for n in doc.get("npcs", []) if "at" in n and not n.get("pass_through")]
    for x, y in doors + people:
        if 0 <= x < w and 0 <= y < h:
            floor[y, x] = water[y, x] = False
    return floor, water


def candidates(old, new, limit):
    h, w = np.minimum(old.shape, new.shape)
    changed = old.copy()
    changed[:h, :w] &= ~new[:h, :w]
    yx = np.argwhere(changed)
    if len(yx) <= limit:
        return yx[:, ::-1].tolist()
    # Start deep inside a new blockage and spread the remaining probes
    # across the field, keeping the selection deterministic.
    first = int(ndimage.distance_transform_cdt(changed)[changed].argmax())
    selected = []
    distances = np.full(len(yx), np.inf)
    for _ in range(limit):
        selected.append(yx[first, ::-1].tolist())
        distances = np.minimum(distances, np.square(yx - yx[first]).sum(axis=1))
        first = int(distances.argmax())
    return selected


def collect(apk, limit):
    seen = set()
    result = []
    stats = Counter()
    for tag in REGIONS:
        for path in files_for(tag):
            if path in seen:
                continue
            seen.add(path)
            new = json.loads(path.read_bytes())
            if "footpaths" not in new and "walkways" not in new:
                continue
            key = "assets/content/" + path.relative_to(ROOT).as_posix()
            stats["visited"] += 1
            if key not in apk.NameToInfo:
                stats["added"] += 1
                continue
            old = json.loads(apk.read(key))
            before = landing_masks(old, previous=True)
            now = landing_masks(new)
            # Test every affected square on small, otherwise unchanged fields.
            cap = limit if new.get("street_plan") else max(limit, 300)
            land, water = (candidates(a, b, cap) for a, b in zip(before, now))
            if not land and not water:
                stats["unchanged_positions"] += 1
                continue
            stats["changed"] += 1
            stats["dry"] += len(land)
            stats["wet"] += len(water)
            result.append([tag, new.get("region", path.stem.split("_")[0]), path.stem, land, water])
    return {"stats": dict(stats), "maps": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--per-terrain", default=4, type=int)
    args = parser.parse_args()
    if args.per_terrain < 1:
        parser.error("need at least one probe per changed terrain")
    with ZipFile(args.previous) as archive:
        result = collect(archive, args.per_terrain)
    print(result["stats"])
    args.output.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
