"""Align item positions to the playable version of each district.

Rows have an absolute position, a persistent event number, a key and a
quantity. A shared event in two layouts is still a single reward.
"""
from pathlib import Path
import json
from .plan import ROOT


# Absolute coordinates keyed by event. Preserve both visible and hidden
# quantities and all flags, even when a scene is replaced.
PLACEMENTS={
    ("b2","route_4"):{
        7050:(432,539),8142:(398,564),8143:(407,550),
        8144:(432,549),8145:(431,569),8146:(428,543)},
    ("b2","route_20"):{8211:(145,642)},
    ("bw","107"):{8020:(99,296)},
    ("b2","mistralton_city"):{8020:(99,296)},
    ("b2","black_city"):{8016:(43,38)},
    ("bw","199"):{8070:(47,29),8068:(27,16)},
    ("bw","205"):{7008:(177,146)},
    ("b2","dragonspiral_tower"):{7238:(177,146)},
    ("b2","reversal_mountain"):{7115:(679,300)},
    ("b2","strange_house_2"):{7113:(25,12)},
}


# These gallery and cliff positions are represented in projected rail
# coordinates, not the source grid. Give each previously empty field
# event one optional supply. These are PokeSaga's own reward choices.
RAIL_REWARDS={
    ("bw",209):{7013:"SHINY_STONE"},
    ("bw",211):{7010:"STARDUST",7011:"STAR_PIECE",7014:"REVIVE"},
    ("bw",214):{7135:"MAX_REVIVE",7136:"ULTRA_BALL",7137:"RARE_CANDY",7138:"FULL_RESTORE",7139:"NUGGET",7140:"MAX_POTION"},
    ("b2",209):{7233:"SHINY_STONE",7235:"STARDUST"},
    ("b2",211):{7230:"STAR_PIECE",7231:"DRAGON_SCALE",7234:"MAX_REVIVE"},
}


def rail_items(field):
    for (era,number),items in RAIL_REWARDS.items():
        name="victory" if number==214 else era+"_zone_"+str(number)
        zone=ROOT/("content/unova_native/"+era+"/unova_"+name+".json")
        m=json.loads(zone.read_bytes())
        group=str(m["unova_event_bank"]) if era=="bw" else m["unova_zone"]
        rows=field[era].setdefault(group,[])
        for key,value in items.items():
            actor,=[r for r in m["unova_cast"] if r["model"]==110 and r["script"]==key]
            if any(r[2]==key for r in rows):continue
            x,y=actor["source_at"]
            rows.append([x,y,key,value,1])


def mineral_sidings(field):
    """One-time optional rewards in the four ore sidings. No story keys."""
    slots=field["b2"].setdefault("driftveil_city_gym",[])
    for x,y,number,name in [(16,30,7810,"HARD_STONE"),(46,30,7811,"IRON"),
                            (16,63,7812,"REVIVE"),(46,63,7813,"NUGGET")]:
        if not any(r[2]==number for r in slots):
            assert not any(r[2]==number for rows in field["b2"].values() for r in rows)
            slots.append([x,y,number,name,1])


    slots=field["b2"].setdefault("opelucid_city_gym",[])
    if not any(r[2]==7814 for r in slots):
        assert not any(r[2]==7814 for rows in field["b2"].values() for r in rows)
        slots.append([4,16,7814,"DRAGON_SCALE",1])


def align(field):
    # The alternate construction site has no independent map in this
    # project. Move only its six otherwise unobtainable events. Three
    # others already have the same ID and reward on the open road.
    b2=field["b2"]
    other=b2["route_4_16"]
    single=PLACEMENTS["b2","route_4"]
    b2["route_4"].extend(r for r in other if r[2] in single)
    other[:]=[r for r in other if r[2] not in single]
    # The local game never connects to another player's wireless
    # map. Each Pass Orb can instead be found at the corresponding
    # street, with its original receipt and the same global coordinate.
    gate_names=["nimbasa_city","driftveil_city","mistralton_city","icirrus_city","opelucid_city","black_city","white_forest"]
    gate_names+=["route_"+str(i) for i in (5,6,7,8,9,11,12,13,14,15,16)]
    gate_names+=["lacunosa_town","undella_town"]
    places=[62,96,107,113,120,0,424,329,331,337,345,348,365,368,370,374,378,383,406,412]
    for name,src,dst in zip(gate_names,(*range(289,296),*range(304,317)),places):
        for era,before,after in (("bw",str(src),str(dst)),("b2",name+"_gate",name)):
            raw=field[era].setdefault(before,[])
            assert all(r[3]=="PASS_ORB" for r in raw)
            field[era].setdefault(after,[]).extend(raw)
            raw.clear()
    # Corresponding rooms in the active chapter instead of a
    # disconnected ship deck, a closed building.
    for before,after,scripts in [
        ("route_4_13","route_4_9",[7052]),
        ("plasma_frigate_13","plasma_frigate_10",[7193])]:
        rows=b2[before]
        b2.setdefault(after,[]).extend(r for r in rows if r[2] in scripts)
        rows[:]=[r for r in rows if r[2] not in scripts]
    for (era,zone),events in PLACEMENTS.items():
        rows=field[era][zone]
        for script,position in events.items():
            row,=[r for r in rows if r[2]==script]
            row[:2]=position
    rail_items(field)
    mineral_sidings(field)
    return field


def update():
    f=ROOT/"content/unova_side_items.json"
    db=json.loads(f.read_bytes())
    align(db["pickups"])
    f.write_text(json.dumps(db,ensure_ascii=False,separators=(",",":"))+"\n")


if __name__=="__main__":update()
