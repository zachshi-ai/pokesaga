#!/usr/bin/env python3
"""Trace regional paths from a single starting district.

An isolated floor with doors can look fine in per-room or per-exit tests.
Split each map into walkable components before traversing the inter-map
graph. Allow all field moves and combine unlock states, services and
scripted links. This is an upper bound, complementary to the controller
and fresh-save tests. Temporary actors are checked separately in Godot.
"""

import argparse
from collections import defaultdict, deque
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

from fieldcraft.districts import pickups

ROOT = Path(__file__).resolve().parents[1] / "content"
REGIONS = {
    "bw": ("unova_nuvema", ["unova_native/bw", "regions/dream/maps"]),
    "b2": ("unova_aspertia", ["unova_native/b2", "regions/dream/maps"]),
    "sinnoh": ("sinnoh_twinleaf", ["platinum_native/maps", "platinum_native/flower",
                                   "regions/distortion/maps"]),
    "kalos": ("kalos_vaniville", ["regions/kalos/maps"]),
    "alola": ("alola_iki", ["regions/alola/maps", "regions/aether/maps", "regions/ultra/maps"]),
    "galar": ("galar_postwick", ["regions/galar/maps", "regions/armor/maps", "regions/crown/maps"]),
}
DIRECTIONS = ((0, -1), (1, 0), (0, 1), (-1, 0))


def read(path):
    return json.loads(path.read_bytes())


def files_for(tag):
    for name in REGIONS[tag][1]:
        yield from sorted((ROOT / name).glob("*.json"))
    if tag in ("bw", "b2", "sinnoh"):
        region = "sinnoh" if tag == "sinnoh" else "unova"
        yield from sorted((ROOT / "regions" / region / "maps").glob(region + "_pass_*.json"))


def maps_for(tag):
    entry = REGIONS[tag][0]
    docs = {}
    for path in files_for(tag):
        m = read(path)
        if path.stem in docs:
            # Use the endgame shoreline here. test_field_seams.gd exercises both phases.
            assert docs[path.stem]["platinum_flower"] == "closed" and m["platinum_flower"] == "open"
        docs[path.stem] = m
    return entry, docs


def floor_components(m):
    p = m.get("physics", {})
    if "collision" in p:
        floor = np.asarray(p["collision"]) == 0
        if not p.get("elevation"):
            floor |= np.asarray(p.get("water", 0)) == 1
        if "climb" in p:
            floor &= np.asarray(p["climb"]) == 0
        for l, t, r, b in m.get("unova_drifts", {}).get("steps", ()):
            floor[t:b+1, l:r+1] = True
    else:
        floor = ~np.isin(m["tiles"], [1, 6, 7])
    assert floor.shape == tuple(reversed(m["size"]))
    # A step consumes the walk. Do not route through it to get to a
    # different door. Directional links underfoot remain valid floor.
    for warp in m.get("warps", []):
        if warp.get("trigger", "step") in ("step", "door", "panel"):
            x, y = warp["at"]
            if 0 <= x < floor.shape[1] and 0 <= y < floor.shape[0]:
                floor[y, x] = False
    for x, y in m.get("galar_facility", {}).get("returns", []):
        floor[y, x] = False
    return ndimage.label(floor)[0]


def reach(edges, seed):
    reached = set(seed)
    queue = deque(seed)
    while queue:
        for dest in edges[queue.popleft()]:
            if dest not in reached:
                reached.add(dest)
                queue.append(dest)
    return reached


class Survey:
    def __init__(self, tag):
        self.tag = tag
        self.entry, self.docs = maps_for(tag)
        self.maps = {k: floor_components(m) for k, m in self.docs.items()}
        self.edge = defaultdict(set)
        self.back = defaultdict(set)
        self.exits = defaultdict(list)
        self.arrivals = defaultdict(set)
        self.landings = defaultdict(set)
        self.phases = defaultdict(set)
        self.permanent = set()
        if tag == "sinnoh":
            book = read(ROOT / "sinnoh_campaign.json")
            self.permanent = {name for name, hidden in book["initial_visibility"].items()
                              if hidden and not any(name in step for step in book["changes"].values())}
            self.actors = book["actors"]
        self.items = defaultdict(list)
        self.objects = []
        self.technical = set()
        self.cliffs = []
        self.connect()
        origin = self.spawn(self.entry)
        assert origin, (tag, self.entry)
        self.reached = reach(self.edge, origin)
        self.returned = reach(self.back, origin)

    def node(self, k, x, y):
        grid = self.maps[k]
        if 0 <= x < grid.shape[1] and 0 <= y < grid.shape[0] and grid[y, x] > 0:
            return {(k, int(grid[y, x]))}
        return set()

    def cells(self, k, pt, adjacent=False):
        if not pt or len(pt) != 2 or k not in self.maps:
            return set()
        x, y = pt
        exact = self.node(k, x, y)
        if exact and not adjacent:
            return exact
        return set().union(*(self.node(k, x+dx, y+dy) for dx, dy in DIRECTIONS))

    def spawn(self, k):
        return self.cells(k, self.docs.get(k, {}).get("spawn"))

    def link(self, src, dst):
        for s in src:
            self.edge[s].update(dst)
        for t in dst:
            self.back[t].update(src)

    def moves(self, k, m):
        def path(x, y, a, b):
            self.link(self.node(k, x, y), self.node(k, a, b))

        if k == "sinnoh_amity_square":
            for trigger, landing in read(ROOT / "sinnoh_contests.json")["huts"].items():
                self.link(self.cells(k, tuple(map(int, trigger.split(",")))), self.cells(k, landing))
        for station in m.get("galar_facility", {}).get("cups", []):
            x, y = station["at"]
            path(x, y+1, *station["landing"])
        for x, y in m.get("galar_facility", {}).get("returns", []):
            path(x, y-1, x, y+1)
        ph = m.get("physics", {})
        if "climb" in ph:
            plane = np.asarray(ph["climb"])
            rows, cols = plane.shape
            for y, x in zip(*np.nonzero(plane)):
                dx, dy = (0, 1) if plane[y, x] == 75 else (1, 0)
                if y >= dy and x >= dx and plane[y-dy, x-dx] == plane[y, x]:
                    continue
                a, b = x, y
                while b < rows and a < cols and plane[b, a] == plane[y, x]:
                    a += dx
                    b += dy
                if not self.node(k, x-dx, y-dy) or not self.node(k, a, b):
                    self.cliffs.append((k, int(x), int(y)))
                path(x-dx, y-dy, a, b)
                path(a, b, x-dx, y-dy)
        if "ledge" in ph:
            ledge = np.asarray(ph["ledge"])
            for y, x in zip(*np.nonzero(ledge)):
                for bit, (dx, dy) in zip((1, 4, 2, 8), DIRECTIONS):
                    if int(ledge[y, x]) & bit:
                        path(x-dx, y-dy, x+dx, y+dy)
        for x, y, a, b, *fast in m.get("platinum_ramps", m.get("kalos_ramps", [])):
            path(x, y, a, b)
            if len(fast) == 2:
                path(x, y, *fast)


    def targets(self, k, w):
        t = w["to"]
        if w.get("atlas") == "world" and "_pass_" in k:
            key = t["map"]
            if self.tag == "bw":
                key = {"unova_aspertia": "unova_nuvema",
                       "unova_virbank": "unova_castelia"}.get(key, key)
            endpoint = self.docs.get(key, {})
            if endpoint.get("platinum_native") or endpoint.get("unova_native"):
                for r in endpoint["warps"]:
                    if r.get("atlas") == "world" and r["to"]["map"] == k:
                        t = dict(t, map=key, at=r["at"])
                        break
        yield t
        for option in (*t.get("platinum_alternates", {}).values(),
                       *t.get("unova_dock_returns", {}).values(),
                       *t.get("unova_stadium_days", [])):
            yield {**t, **option}
        if t.get("unova_phase_exit"):
            yield {**t, **t["unova_phase_exit"]["target"]}
        if k == "galar_wyndon" and t.get("map") == "galar_rose":
            yield dict(t, map="galar_battle_tower")

    def connect(self):
        for k, m in self.docs.items():
            if m.get("unova_technical") or m.get("platinum_technical"):
                self.technical.add(k)
                continue
            self.moves(k, m)
            used = set()
            for w in m.get("warps", []):
                x, y = w["at"]
                direction = w.get("trigger", "step")
                native = "unova_native" in m or "platinum_native" in m
                independent = native and direction in ("up", "down", "left", "right")
                key = (x, y, direction if independent else "")
                if key in used:
                    continue
                used.add(key)
                if direction == "door":
                    src = self.cells(k, (x, y+1))
                else:
                    src = self.cells(k, (x, y))
                for node in src:
                    self.exits[node].append([x, y, w["to"].get("map")])
                variants = w["to"].get("platinum_alternates", {})
                for mid in variants:
                    self.phases[mid].update(set(variants) - {mid})
                for target in self.targets(k, w):
                    dst = self.cells(target.get("map"), target.get("at"))
                    self.link(src, dst)
                    if dst and target.get("at"):
                        self.landings[target["map"], tuple(target["at"])].update(src)
                    for node in dst:
                        self.arrivals[node].add((k, x, y))
            for field in ("unova_script_links", "platinum_script_links"):
                for target in m.get(field, []):
                    self.link(self.spawn(k), self.spawn(target))
            for stop in m.get("lift_stops", []):
                self.link(self.spawn(k), self.cells(stop.get("map"), stop.get("at")))
            if "unova_zone" in m:
                for x, y in sorted(pickups(m)):
                    for node in self.cells(k, (x, y)):
                        self.items[node].append([x, y])
            for kind in ("npcs", "objects"):
                for obj in m.get(kind, []):
                    at = obj.get("at", [])
                    if len(at) != 2 or not (0 <= at[0] < m["size"][0] and 0 <= at[1] < m["size"][1]):
                        continue
                    name = (obj.get("source_script") or obj.get("local_id") or
                            obj.get("name") or obj.get("kind", ""))
                    self.objects.append((k, at, name, kind, obj))

    def approaches(self, k, at, person):
        cells = self.cells(k, at, True)
        if not person or cells & self.reached:
            return cells
        m = self.docs[k]
        table = m.get("physics", {}).get("counter", [])
        x, y = at
        for dx, dy in DIRECTIONS:
            i, j = x+dx, y+dy
            if not (0 <= i < m["size"][0] and 0 <= j < m["size"][1]):
                continue
            # A step mat may be stood on *after arrival* only. Do not
            # infer a walk through it to an adjacent floor component.
            if not self.node(k, i, j):
                cells |= self.landings.get((k, (i, j)), set())
            if [i, j] in m.get("service_counters", []) or (table and table[j][i]):
                cells |= self.node(k, i+dx, j+dy)
        return cells

    def report(self):
        live = set(self.docs) - self.technical
        entered = {k for k, _ in self.reached}
        returned = {k for k, _ in self.returned}
        objects = []
        phase_items = []
        hidden = []
        for k, at, name, kind, obj in self.objects:
            if k not in entered or self.approaches(k, at, kind == "npcs") & self.reached:
                continue
            flag = obj.get("source_flag")
            if (kind == "npcs" and flag in self.permanent and not obj.get("source_script")
                    and obj.get("local_id") not in self.actors.get(self.docs[k]["source_id"], {})):
                hidden.append((k, at, name, flag))
                continue
            if (kind == "npcs" and name.startswith("VisibleItems_") and flag
                    and flag.startswith("FLAG_OBTAINED_")):
                # Only accept the same item, same pickup flag and position
                # in a reachable phase of this exact entrance. Replaying
                # all three pickups is covered by test_sinnoh_lake_routes.
                other = next((mid for mid in sorted(self.phases[k] & entered)
                              if self.approaches(mid, at, True) & self.reached
                              and any(actor.get("at") == at and actor.get("source_script") == name
                                      and actor.get("source_flag") == flag
                                      for actor in self.docs[mid].get("npcs", []))), None)
                if other:
                    phase_items.append((k, at, name, other))
                    continue
            objects.append((k, at, name))
        pieces = []
        sea = []
        both = self.reached & self.returned
        for node in sorted(set(self.exits) | set(self.items) | set(self.arrivals)):
            k, num = node
            if k not in live or k not in entered or node in both:
                continue
            mask = self.maps[k] == num
            y, x = np.argwhere(mask)[0]
            row = dict(map=k, start=[int(x), int(y)], size=int(mask.sum()),
                       can_enter=node in self.reached, can_leave=node in self.returned,
                       doors=self.exits[node], items=self.items[node],
                       arrivals=sorted(self.arrivals[node]))
            water = self.docs[k].get("physics", {}).get("water")
            # Keep unreachable sea outside the reef visible in the report.
            # A water-only component reachable from shore must have a return.
            if (water and np.all(np.asarray(water)[mask]) and not row["items"]
                    and node not in self.reached):
                sea.append(row)
            else:
                pieces.append(row)
        return dict(maps=len(live), entry=self.entry, unreachable=sorted(live-entered),
                    no_return=sorted((entered & live) - returned), cliffs=self.cliffs,
                    pieces=pieces, offshore=sea, phase_items=phase_items, hidden=hidden, inspect=objects)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--regions", nargs="+", choices=REGIONS, default=list(REGIONS))
    args = parser.parse_args()
    results = {}
    errors = 0
    for tag in args.regions:
        result = Survey(tag).report()
        results[tag] = result
        print(tag, result["maps"], *(f"{key}={len(val)}" for key, val in result.items()
                                      if isinstance(val, list)), flush=True)
        errors += sum(len(result[k]) for k in ("unreachable", "no_return", "cliffs", "pieces", "inspect"))
    if args.report:
        args.report.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    raise SystemExit(int(errors > 0))


if __name__ == "__main__":
    main()
