#!/usr/bin/env python3
"""Rebuild the seven land crossings and both optional worlds from local art."""
from argparse import ArgumentParser
from pathlib import Path
import json

from build_fieldcraft import preview
from fieldcraft.plan import Plan, path_for, write_json, ROOT
from fieldcraft.entryways import signs
from fieldcraft.wayfarers import ROUTES


def destination(source, target):
    """Use the surveyed terminus, including the BW dock before the port moves."""
    region, mid = target["region"], target["map"]
    if region not in ("unova", "sinnoh", "kalos") or "_pass_" in mid:
        return target
    folder = {"unova":"unova_native/b2", "sinnoh":"platinum_native/maps",
              "kalos":"regions/kalos/maps"}[region]
    m = json.loads((ROOT/"content"/folder/(mid+".json")).read_bytes())
    gates = [w for w in m["warps"] if w.get("atlas")=="world" and w["to"]["map"]==source]
    assert len(gates)==1, (source, mid, gates)
    w = gates[0]
    face = {"up":"down", "down":"up", "right":"left", "left":"right"}[w["trigger"]]
    x,y = w["at"]
    # Kalos entrances are one stride inside the lip. DS routes use
    # directional gates you can stand on, with a second step to return.
    if region=="kalos":
        assert face=="down"
        y+=1
    native = "platinum" if region=="sinnoh" else region
    return {**target, "at":[x,y], "facing":face, native+"_native":True}


def update_guides():
    # Arrival by transporter is beside the guide. Regular map entries keep
    # their own clear apron, and saves in the district are never relocated.
    path = ROOT / "content/world_destinations.json"
    book = json.loads(path.read_bytes())
    for region in ("dream", "distortion"):
        area = book["regions"][region]
        hub = area["hub"]
        field = json.loads(path_for(hub["map"]).read_bytes())
        guide, = [n for n in field["npcs"] if n.get("transit") and n.get("atlas") == "world"]
        x, y = guide["at"]
        assert guide["facing"] == "left"
        at = [x-1, y]
        assert not any(n["at"] == at for n in field["warps"] + field["npcs"])
        hub.update(at=at, npc_at=guide["at"], facing="right")
        for pin in area["locations"]:
            if pin["map"] == hub["map"]:
                pin["at"] = at
    write_json(path, book)


def build(keys, folder=None, grid=False):
    documents = {mid: json.loads(path_for(mid).read_bytes()) for mid in ROUTES}
    plans = {}
    for mid in keys:
        m = documents[mid]
        base, pavement, rim, lay = ROUTES[mid]
        m["hoenn_art"] = {"p": [], "scene": [f"res://assets/street_layers/passages/{mid}.png", 0, 0]}
        m.pop("art_props", None)
        if mid == "dream_cottage":
            m.update(size=[15, 12], spawn=[7, 10], street_relocations=[[[3, 6], [7, 10]], [[4, 6], [8, 10]]])
        p = Plan(mid, m, base, pavement, rim, cast=())
        if mid == "dream_village":
            p.warp("cottage")["to"]["at"] = [7, 10]
        lay(p)
        if not p.indoor:
            for warp in list(p.warps):
                if warp.get("trigger") == "door":
                    continue
                x, y = warp["at"]
                warp["to"] = destination(mid,warp["to"])
                dest = warp["to"]["map"]
                p.exit(dest, (x, y), kind=p.terrain((x, y)))
        # Preserve the original trigger and the receiving side of every
        # international connection. Only the cottage interior moved.
        p.inbound.update(pair[0] for pair in p.exits.values())
        if not p.indoor:
            m["street_arrivals"] = [[x,y,face] for (x,y),face in p.exits.values()]
        p.prepare()
        if p.base == "crag":
            for key,x,y,anchor in p.props:
                if p.bearings.get((key,x,y))==() or "/gulls_" in key:continue
                for u in p.bearings.get((key,x,y),(x,)):
                    if p.terrain((u,y))=="crag":
                        p.problems.append(("unsupported prop",key.split("/")[-1],u,y))
        signs(p, documents)
        plans[mid] = p
        if p.problems:
            print(mid, len(p.problems), p.problems[:8])
        if folder:
            preview(p, folder, grid)
    if any(p.problems for p in plans.values()):
        raise SystemExit(1)
    if folder is None:
        for mid, p in plans.items():
            p.commit(ROOT)
            # The plan writes stairs and decks before walkways on a first
            # pass. Keep this key order when regenerating a published map.
            for k in ("stairways","bridges"):
                if k in p.data:
                    p.data[k]=p.data.pop(k)
            write_json(path_for(mid), p.data)
        update_guides()
    print(len(plans), "maps", sum(len(p.warps) for p in plans.values()), "warp cells",
          sum(len(p.npcs) for p in plans.values()), "actors", sum(len(p.objects) for p in plans.values()), "points of interest")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--grid", action="store_true")
    args = parser.parse_args()
    if args.preview:
        args.preview.mkdir(exist_ok=True, parents=True)
    elif args.ids:
        parser.error("Publish both sides of all crossings together.")
    build(args.ids or ROUTES, args.preview, args.grid)
