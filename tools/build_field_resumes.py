#!/usr/bin/env python3
"""Generate compact same-walkway and same-water returns for 4.69 -> 4.70.

Use the *previous* release APK, not a partially regenerated checkout. Each
alternative must be connected by a walk on the previous plan, end on a
matching, still walkable surface and leave room for the next step. Never
take a shortcut across a wall, a warp, a ledge or a story obstruction.
"""
from collections import Counter, deque
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy import ndimage

from audit_field_upgrade import REGIONS, ROOT, files_for, landing_masks

OFFSETS = ((0, 1), (-1, 0), (1, 0), (0, -1))
PLUS = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=np.uint8)


def avoid(m, shape):
    mask = np.zeros(shape, bool)
    for k in ("objects", "unova_cast"):
        for v in m.get(k, []):
            if len(v.get("at", [])) != 2:
                continue
            x, y = v["at"]
            if 0 <= y < shape[0] and 0 <= x < shape[1]:
                mask[y, x] = True
    for x, y in m.get("street_actors", []):
        if 0 <= y < shape[0] and 0 <= x < shape[1]:
            mask[y, x] = True
    for name in ("ledge", "ice", "waterfall", "climb"):
        item = np.asarray(m.get("physics", {}).get(name))
        if item.shape == shape:
            mask |= item != 0
    return mask


def nearest(x, y, road, safe, degree, avoid_new):
    queue = deque([(x, y, 0)])
    tried = {(x, y)}
    choices = []
    while queue:
        u, v, distance = queue.popleft()
        if len(choices) >= 5 and distance > choices[-1][1]:
            break
        if distance and safe[v, u]:
            choices.append((bool(avoid_new[v, u]), distance, -int(degree[v, u]), v < y, u, v))
        if distance >= 24:
            continue
        for dx, dy in OFFSETS:
            a, b = u + dx, v + dy
            if 0 <= a < road.shape[1] and 0 <= b < road.shape[0] and road[b, a] and (a, b) not in tried:
                tried.add((a, b))
                queue.append((a, b, distance + 1))
    return sorted(choices)[:3]


def mapping(path, old, new, counts, missing):
    rows = []
    before = landing_masks(old, previous=True)
    now = landing_masks(new)
    old_avoid, new_avoid = avoid(old, before[0].shape), avoid(new, now[0].shape)
    for wet, (prior, current) in enumerate(zip(before, now)):
        if not prior.any():
            continue
        assert prior.shape == current.shape, path
        need = prior & (~current | (new_avoid & ~old_avoid))
        if not need.any():
            continue
        degree = ndimage.convolve((current & ~new_avoid).astype(np.uint8), PLUS, mode="constant")
        usable = current & (degree > 0)
        road = prior & ~old_avoid
        for y, x in np.argwhere(need).tolist():
            choices = nearest(x, y, road, usable, degree, new_avoid)
            if not choices:
                # A resident's planned route is not necessarily occupied.
                # In this case try again, without traversing a wall or door.
                choices = nearest(x, y, prior, usable, degree, new_avoid)
            if not choices:
                missing.append((path.stem, x, y, wet, bool(current[y, x])))
                continue
            counts[choices[0][1]] += 1
            rows.append([x, y, wet, *[c for row in choices for c in row[-2:]]])
    return rows


def build(archive):
    seen = set()
    out = {}
    counts = Counter()
    missing = []
    for tag in REGIONS:
        for path in files_for(tag):
            if path in seen:
                continue
            seen.add(path)
            new = json.loads(path.read_bytes())
            if "footpaths" not in new and "walkways" not in new:
                continue
            key = "assets/content/" + path.relative_to(ROOT).as_posix()
            old = json.loads(archive.read(key))
            rows = mapping(path, old, new, counts, missing)
            if rows:
                name = new.get("unova_era", "") + "/" + path.stem + "/" + new.get("platinum_flower", "")
                assert name not in out
                out[name] = rows
    print(len(out), "maps", sum(counts.values()), "positions by distance", sorted(counts.items()))
    print(len(missing), "no match", missing[:35])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT/"field_returns.json")
    args = parser.parse_args()
    with ZipFile(args.previous) as archive:
        out = build(archive)
    args.output.write_text(json.dumps(out, sort_keys=True, separators=(",", ":"))+"\n")
