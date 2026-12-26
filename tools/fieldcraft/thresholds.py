"""Settle ordinary reciprocal DS steps just inside the receiving room.

Use the existing address for every trigger. A wide sill may have multiple
return cells, so a centred lane never borrows a neighbouring exit. Preserve
scripted platforms, puzzles and the original event anchors.
"""
import json
from collections import Counter,defaultdict
from .plan import ROOT,write_json

SHIFTS={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
# An unambiguous interior has only one direction free. These rooms need
# an explicitly chosen bearing. In particular, storage back doors turn left.
BEARINGS={
    ("341",17,21):"up",("66",28,18):"left",
    ("22",11,3):"left",("23",11,3):"left",("24",11,3):"left",
    ("29",15,20):"up",("66",22,6):"down",("66",9,25):"up",
    ("206",21,44):"down",("206",21,34):"down",("207",14,30):"up",("231",23,51):"down",("231",23,50):"down",
    ("339",19,22):"up",("340",13,10):"down",("457",16,17):"down",
    ("celestial",14,8):"down",("castelia",71,30):"down",
    ("giant_chamber",16,29):"up",("giant_chamber",16,30):"up",("skyarrow_bridge",111,16):"down",
    ("victory",53,16):"down",("route_23",75,5):"down",("route_23",123,19):"down",
    ("553",11,16):"up",("553",11,2):"down",("556",12,20):"up",
    ("554",11,5):"up",("557",8,9):"right",("colress_lab",7,14):"up",
    ("561",15,21):"down",("561",26,10):"left",("561",4,10):"right",
}
for y in (7,12):
    BEARINGS["553",4,y]="right"
    BEARINGS["553",18,y]="left"
for z in (559,560,575,576,577,578):
    for x in ((2,10) if z<576 else (21,29)):
        BEARINGS[str(z),x,2]="down"
        BEARINGS[str(z),x,8]="up"
SPECIAL={79,81,84,86}


def unoccupied(m,x,y):
    if not (0<=x<m["size"][0] and 0<=y<m["size"][1]):return False
    ph=m["physics"]
    for name in ("collision","water","climb","ledge","waterfall"):
        if ph.get(name) and ph[name][y][x]:return False
    for key in ("warps","npcs","objects","unova_cast"):
        for npc in m.get(key,[]):
            if npc.get("at")!=[x,y] or npc.get("pass_through"):continue
            # Guard vanishes before players can enter this basement.
            if npc.get("source_script")=="CommonScript_BlockPokecenterBasement":continue
            return False
    return True


def address(source,w,m):
    target=w["to"]
    origin=target.get("arrival_from",target["at"])
    def return_step(at):
        return any(v["at"]==at and v.get("trigger")=="step" and
                   source["id"] in (v["to"]["map"],v["to"].get("unova_phase_exit",{}).get("target",{}).get("map"),
                                    *(q["map"] for q in v["to"].get("unova_dock_returns",{}).values()))
                   for v in m["warps"])
    if not return_step(origin):return
    name=m["id"]
    if name.startswith("sinnoh_"):
        if "_pokecenter_" not in name and not name.startswith("sinnoh_veilstone_store_"):return
        if not w.get("source_warp","").startswith("WARP"):return
    else:
        if w.get("source_warp") not in ("elevator","frigate_warp_pad") and not w.get("source_warp","").startswith("native"):return
        if "_zone_" in name:
            name=name.split("_zone_")[1]
            if int(name) in SPECIAL:return
        else:
            name=name.removeprefix("unova_")
            if name.isnumeric():name="route_"+name
    x,y=origin
    # The left tile is occupied by a coaster switch / studio actor.
    if (name,x,y) in (("bw_gym_nimbasa",13,45),("568",13,21)):
        x+=1
        assert return_step([x,y])
    choices={side:[x+i,y+j] for side,(i,j) in SHIFTS.items() if unoccupied(m,x+i,y+j)}
    side="down" if w.get("source_warp")=="elevator" else BEARINGS.get((name,x,y))
    if not side and w.get("settled") and target.get("facing") in choices:side=target["facing"]
    if not side and len(choices)==1:side=next(iter(choices))
    if side not in choices:raise ValueError((source["id"],name,x,y,side,choices))
    return [x,y],choices[side],side


def settle(rel):
    files=sorted((ROOT/"content"/rel).glob("*.json"))
    data={f.stem:json.loads(f.read_bytes()) for f in files}
    changed=set()
    assigned=defaultdict(set)
    if "platinum" in rel:
        hall=data["sinnoh_pokemon_league_champion_room"]
        # Its approach used to exist only for the auto-walk cutscene.
        # Open the depicted stairs, without bypassing the next story gate.
        for x in (7,8,9):
            for y in (*range(3,5),*range(12,18)):
                hall["physics"]["collision"][y][x]=0
        changed.add(hall["id"])
    amounts=Counter()
    for source in data.values():
        if source.get("unova_technical"):continue
        for w in source["warps"]:
            t=w["to"]
            m=data.get(t["map"])
            if not m or m is source or m.get("unova_technical"):continue
            if "arrival_from" in t and not w.get("settled"):continue
            result=address(source,w,m)
            if not result:
                if w.get("settled"):raise ValueError((source["id"],"missing return",w))
                continue
            sill,at,face=result
            t.update(at=at,facing=face,arrival_from=sill)
            w["settled"]=True
            changed.add(source["id"])
            assigned[m["id"]].add(tuple(at))
            amounts[face]+=1
    # Already-correct addresses matter just as much as corrected ones.
    # A plot NPC spawned on a normal outdoor doorstep can make a save
    # reload at the town spawn instead of the exact place it was written.
    # Do not reserve internal machinery (train carriages and lifts).
    for source in data.values():
        if not source.get("unova_native") or source.get("unova_technical"):continue
        for warp in source["warps"]:
            target=warp["to"]
            mid=target.get("map")
            if mid!=source["id"] and mid in data and len(target.get("at",[]))==2:
                assigned[mid].add(tuple(target["at"]))
    for mid,m in data.items():
        if not m.get("unova_native"):continue
        if mid in assigned:
            m["clear_entries"]=sorted(assigned[mid])
            changed.add(mid)
        elif "clear_entries" in m:
            del m["clear_entries"]
            changed.add(mid)
    for mid in sorted(changed):write_json(ROOT/"content"/rel/(mid+".json"),data[mid])
    print(rel,"step landings",sum(amounts.values()),"rooms",len(assigned))


def assemble():
    for rel in ["platinum_native/maps","unova_native/bw","unova_native/b2"]:settle(rel)


if __name__=="__main__":
    assemble()
