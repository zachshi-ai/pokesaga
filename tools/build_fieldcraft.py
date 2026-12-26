#!/usr/bin/env python3
"""Compile street and room plans into the matching in-game maps and collision.

Run 'python3 tools/build_fieldcraft.py --preview /tmp/fields' to see the
individual layouts without touching the game. Without --preview a build is
only published if every door/arrival and every registered actor has an approach.
"""
import argparse
import json
from pathlib import Path
from PIL import ImageDraw

from fieldcraft.plan import ROOT, path_for, write_json, write_image, sprite, anchors, read, FACES, VECTORS
from fieldcraft.chart import LOCATIONS, chart_art, route_chart
from fieldcraft.towns import TOWNS
from fieldcraft.routes import ROUTES
import fieldcraft.wilds
import fieldcraft.isle
import fieldcraft.crown
from fieldcraft.island import ISLANDS
import fieldcraft.island_towns
import fieldcraft.island_halls
import fieldcraft.island_waters
import fieldcraft.bays
import fieldcraft.trails
import fieldcraft.island_landmarks
import fieldcraft.shops
import fieldcraft.melemele
import fieldcraft.shrines
import fieldcraft.hauoli
import fieldcraft.campus
import fieldcraft.ohana
import fieldcraft.island_care
import fieldcraft.island_inns
import fieldcraft.stockyards
import fieldcraft.golden_fields
import fieldcraft.island_memories
import fieldcraft.grottos
import fieldcraft.tidewater
import fieldcraft.harvest_path
import fieldcraft.brooklet_trials
import fieldcraft.firewalk
import fieldcraft.stargazers
import fieldcraft.sandsea
import fieldcraft.poni
import fieldcraft.canyon
import fieldcraft.poni_east
import fieldcraft.lanakila
import fieldcraft.skyline
import fieldcraft.wormholes
import fieldcraft.outposts
import fieldcraft.galar_centers
import fieldcraft.galar_care
import fieldcraft.postwick_rooms
import fieldcraft.ticket_halls
import fieldcraft.country_rooms
import fieldcraft.galar_style
import fieldcraft.galar_market
import fieldcraft.galar_inns
import fieldcraft.arena_halls
import fieldcraft.turnstiles
import fieldcraft.upper_storeys
import fieldcraft.gym_fields
import fieldcraft.gym_missions
import fieldcraft.isle_styles
import fieldcraft.den_survey

BUILDERS = {**TOWNS, **ROUTES}


def preview(p, folder, mark):
    im = p.render().convert("RGBA")
    for row in sorted(p.props, key=lambda r:r[2]):
        n,x,y=row[:3]
        ax,ay = row[3] if len(row)>3 else anchors()[n]
        picture=p.sheets.get(n) or sprite(n)
        im.alpha_composite(picture,(x*16+8-ax,(y+1)*16-ay))
    for obj in p.objects:
        if obj.get("kind")=="item":
            x,y=obj["at"]
            im.alpha_composite(sprite("pickup"),(x*16,y*16))
    for npc in p.npcs:
        x,y=npc["at"]
        f="res://assets/npc/"+npc["gfx"]+".png"
        if not (ROOT/f[6:]).exists():
            continue
        tex=sprite(f)
        if npc.get("field_prop"):
            tex=sprite(npc["field_prop"])
        elif tex.width>32:
            tex=tex.crop((0,0,16,32))
        im.alpha_composite(tex,(x*16+8-tex.width//2,(y+1)*16-tex.height))
    im.convert("RGB").save(folder/(p.id+".png"))
    if mark:
        pen=ImageDraw.Draw(im)
        for batch,color in [(p.warpcells,"orange"),(p.actors,"#fe52c0"),(p.inbound,"#54fdff"),({p.spawn},"#ffffff")]:
            for x,y in batch:
                pen.rectangle((x*16,y*16,x*16+15,y*16+15),outline=color,width=2)
        for x in range(0,p.w,2):
            pen.text((x*16,1),str(x),stroke_width=1,stroke_fill="black")
        for y in range(0,p.h,2):
            pen.text((0,y*16),str(y),stroke_width=1,stroke_fill="black")
        im.convert("RGB").save(folder/(p.id+"-grid.png"))


def construct(ids, builders=BUILDERS):
    maps = {}
    regions = ("alola","aether","ultra") if builders is ISLANDS else ("galar","armor","crown")
    for region in regions:
        for f in sorted((ROOT / "content/regions" / region / "maps").glob("*.json")):
            maps[f.stem] = json.loads(f.read_bytes())
    if builders is ISLANDS:
        fieldcraft.poni.include_home(maps)
        # Keep the position of pre-redraw arrivals, including the two off-island bridges.
        # These are read only by saves older than the street revision.
        for k in ids:
            if "street_origins" not in maps[k]:
                keys = {"spawn":maps[k]["spawn"]}
                for src,m in maps.items():
                    for w in m.get("warps",[]):
                        if w["to"]["map"]==k:
                            keys[src]=w["to"]["at"]
                maps[k]["street_origins"]=keys
        fieldcraft.lanakila.summit_move(maps)
    else:
        fieldcraft.arena_halls.include(maps)
    plans = {k:builders[k](maps[k]) for k in ids}
    if builders is not ISLANDS:
        # A save may be resting on any lane of a wide gate. The outgoing
        # room ID, not distance, tells us which new doorstep it belongs to.
        old=json.loads(Path(__file__).with_name("fieldcraft").joinpath("landings_468.json").read_bytes())
        for mid,p in plans.items():
            landing={}
            for key,prior in old.get(mid,{}).items():
                key=fieldcraft.arena_halls.legacy(mid,key)
                if key not in p.exits:continue
                new=list(p.exits[key][0])
                for xy in prior:
                    if xy==new:continue
                    if landing.setdefault(tuple(xy),new)!=new:
                        raise ValueError((mid,"two old gates on one tile",xy))
            p.data.pop("street_relocations",None)
            if landing:p.data["street_relocations"]=sorted(landing.items())
    changed = set(ids)
    for mid,p in plans.items():
        maps[mid]["warps"]=p.warps
    # Rewrite every stair/return mat, including multi-cell returns and edition-specific rooms.
    for mid,m in maps.items():
        for warp in m.get("warps",[]):
            t=warp["to"]
            p=plans.get(t["map"])
            if not p:
                continue
            if mid in p.exits:
                point,facing=p.exits[mid]
                if t["at"]!=list(point) or t.get("facing")!=facing:
                    changed.add(mid)
                t.update(at=list(point),facing=facing)
            p.inbound.add(tuple(t["at"]))
    # Before the water upgrade an old sea coordinate must lead to a real shore.
    # Two offshore charts only connect to other sea charts. Recover those saves
    # on the adjacent beach, never on a landlocked speck in the middle of the ocean.
    for mid,p in plans.items():
        if not p.data.get("galar_water_approach"):
            continue
        shores = [list(point) for dest,(point,_) in p.exits.items()
                  if not maps[dest].get("galar_water_approach")]
        p.data["street_shores"] = shores
        p.data.pop("street_harbour",None)
        if not shores:
            if mid not in ("armor_insular_sea","armor_honey_island"):
                raise ValueError((mid,"no landfall"))
            p.data["street_harbour"]="armor_challenge_beach"
    return plans,maps,changed


def align_hubs(plans, atlas):
    for mid,p in plans.items():
        region = atlas["regions"][mid.split("_",1)[0]]
        if region["hub"]["map"]!=mid:
            continue
        navigator, = (npc for npc in p.npcs if npc.get("transit"))
        x,y=navigator["at"]
        dx,dy=VECTORS[FACES.index(navigator["facing"])]
        at=x+dx,y+dy
        if at not in p.network or at not in p.full:
            raise ValueError((mid,"no walkable hub landing",at))
        region["hub"].update(npc_at=[x,y], at=list(at))
        for marker in region["locations"]:
            if marker["map"]==mid:
                marker["at"]=list(at)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids",nargs="*")
    parser.add_argument("--preview",type=Path)
    parser.add_argument("--grid",action="store_true")
    parser.add_argument("--islands",action="store_true",help="Build the native Alola streets")
    args=parser.parse_args()
    if args.preview:
        args.preview.mkdir(exist_ok=True,parents=True)
    builders=ISLANDS if args.islands else BUILDERS
    plans,maps,changed=construct(args.ids or builders,builders)
    failures=0
    from fieldcraft.entryways import signs
    for key,p in plans.items():
        p.prepare()
        signs(p,maps)
        if p.problems:
            print(key,p.problems[:20])
            failures+=len(p.problems)
        if args.preview:
            preview(p,args.preview,args.grid)
    print(len(plans),"maps,",sum(len(p.warps) for p in plans.values()),"warp cells,",
          sum(len(p.buildings) for p in plans.values()),"buildings,",sum(len(p.npcs) for p in plans.values()),
          "resident NPCs,",failures,"issues")
    if failures:
        raise SystemExit(1)
    atlas=read("world_destinations")
    align_hubs(plans,atlas)
    charts={}
    if args.islands:
        for loc in atlas["regions"]["alola"]["locations"]:
            if loc["map"] in plans:
                loc["at"]=list(plans[loc["map"]].spawn)
        if args.ids and not args.preview:
            parser.error("publish full islands together with the return landings")
    elif not args.ids:
        for region in LOCATIONS:
            coords,edges=route_chart(region,atlas,maps,plans)
            charts[region]=chart_art(region,coords,edges)
    elif not args.preview:
        parser.error("publish the full set so that reverse doors and the atlas stay in sync")
    for region,image in charts.items():
        folder=args.preview or ROOT/"assets/atlas"
        write_image(folder/(region+".webp"),image,lossless=True,method=6)
    if not args.preview:
        if not args.islands:
            from fieldcraft.galar_stock import FILE,icons
            write_image(ROOT/FILE,icons())
        write_json(ROOT/"content/world_destinations.json",atlas)
        base="alola" if args.islands else "galar"
        index=ROOT/"content/regions"/base/"region.json"
        region=json.loads(index.read_bytes())
        region["maps"]=sorted(set(region["maps"])|{k for k in plans if k.startswith(base+"_")})
        write_json(index,region)
        for p in plans.values():
            p.commit(ROOT)
        for k in sorted(changed):
            write_json(path_for(k),maps[k])


if __name__=="__main__":
    main()
