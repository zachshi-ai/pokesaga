#!/usr/bin/env python3
"""Build the in-game walking directory. A marker is not a travel permission.

Keep the two Unova maps separate. Only traverse actual field transitions,
and do not connect ports through the moving ship. Store the first way out
and any intermediate doors so the phone UI can explain a leg of the trip.
"""
from collections import defaultdict, deque
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "content"
AREAS = ("sinnoh", "bw", "b2", "kalos", "alola", "galar", "armor", "crown",
         "distortion", "dream", "aether", "ultra")


def read(path):
    return json.loads(path.read_bytes())


def fields(key):
    domain = "unova" if key in ("bw", "b2") else key
    paths = ROOT / "regions" / domain / "maps"
    files = list(paths.glob("*.json"))
    if domain in ("unova", "sinnoh"):
        files = list(paths.glob(domain + "_pass_*.json"))
        native = "platinum_native/maps" if domain == "sinnoh" else "unova_native/" + key
        files += list((ROOT / native).glob("*.json"))
    rooms = {}
    for path in sorted(files):
        value = read(path)
        if (value.get("unova_technical") or value.get("platinum_technical")) and not value.get("footpaths"):
            continue
        rooms[path.stem] = value
    return rooms


# Streets have matrix origins. Isolated interior floors have local origins,
# so their symbols belong at an entrance, not at (0, 0) on the mainland.
SINNOH = {
    "acuity": (246, 220), "forest": (237, 529), "gate": (259, 752),
    "coronet": (370, 720), "mt_coronet_1f_north_room_1": (399, 527),
    "mt_coronet_2f": (347, 669), "mt_coronet_outside_north": (362, 603),
    "spear": (400, 592), "distortion_world_1f": (416, 645),
    "library": (32, 695), "mine": (285, 819), "tower": (536, 653),
    "marsh": (610, 772), "ruins": (625, 653), "temple": (365, 176),
    "lighthouse": (900, 781), "valor": (649, 711), "victory": (852, 538),
    "verity": (31, 788), "spring": (773, 651), "turnback_cave_entrance": (784, 607),
    "pass_distortion_threshold": (812, 679), "pass_hisui_jubilife": (470, 454),
    "old_chateau": (233, 476), "amity_square": (469, 648), "trophy_garden": (515, 790),
    "galactic_hq_1f": (699, 545), "pal_park": (328, 907), "battle_frontier": (639, 390),
    "wayward_cave_1f": (295, 599), "flower_paradise": (914, 195),
    "eterna_forest_outside": (250, 572), "league": (851, 580),
}
EXTERIOR = """acuity_lakefront verity_lakefront valor_lakefront spring_path
    route_204_north route_205_north route_210_north route_211_east route_212_south
    fuego_ironworks_outside fullmoon_island newmoon_island seabreak_path""".split()
KALOS = {"7_west": (26, 58), "palace": (26, 43), "flare_hq": (6, 44), "flare_labs": (56, 31),
         "lumiose_north": (50, 28), "lumiose_plazas_north": (52, 32), "tower": (49, 34), "chamber_emptiness": (69, 62), "lumiose_north_east": (57, 37),
         "lumiose_south_west": (48, 41), "lumiose_plazas_south": (53, 43),
         "coumarine_hill": (38, 31), "sycamore_lab_lobby": (46, 36), "terminus_cave": (95, 33)}
ALOLA = {"mahalo_bridge": (25, 14), "mahalo": (21, 12), "farthest_hollow": (40, 36),
         "melemele_meadow": (27, 5), "seaward_cave": (31, 6), "cavern_den": (15, 4),
         "wela_den": (75, 51), "brooklet_den": (55, 46), "malie_garden": (84, 17),
         "lake_sunne": (64, 19), "lake_moone": (64, 24), "altar": (21, 64), "moone": (25, 62),
         "ultra_deep_sea": (17, 57), "poni_wormhole": (12, 60), "megalopolis": (15, 66),
         "megalo_tower": (11, 69), "aether_docks": (46, 50), "aether_entrance": (46, 44),
         "pass_aether_dock": (46, 38), "pass_ultra_megalopolis": (20, 51),
         "pass_hoenn_pacifidlog": (7, 95), "pelago_abeens": (49, 62), "festival_plaza": (8, 34),
         "big_wave_beach": (6, 13), "heahea_beach": (51, 70), "ulaula_beach": (92, 33),
         "poni_beach": (12, 77), "shady_house": (68, 7), "haina": (80, 33), "lanakila": (73, 34),
         "royal_dome": (72, 56), "14": (77, 44), "resolution_cave": (31, 67)}
NAMES = {"sinnoh_gate": "黑金闸口", "sinnoh_pastoria": "野原市",
         "sinnoh_204": "204号道路·南段", "sinnoh_205": "205号道路·南段", "sinnoh_210": "210号道路·南段",
         "sinnoh_211": "211号道路·西段", "sinnoh_212": "212号道路·北段", "sinnoh_coronet": "天冠山·南", "sinnoh_mt_coronet_1f_north_room_1": "天冠山·北",
         "sinnoh_galactic_hq_1f": "银河队基地", "sinnoh_fuego_ironworks_outside": "多多罗钢铁厂",
         "sinnoh_wayward_cave_1f": "迷幻洞窟", "sinnoh_distortion_world_1f": "毁坏的世界",
         "sinnoh_turnback_cave_entrance": "归途洞窟", "sinnoh_mt_coronet_2f": "天冠山·中段", "kalos_flare_hq": "闪焰队秘密基地", "kalos_coumarine_hill": "比翼市·山顶",
         "kalos_coumarine": "比翼市·海滨", "kalos_lumiose": "密阿雷市·南侧大道",
         "kalos_flare_labs": "弗拉达利研究所", "kalos_sycamore_lab_lobby": "布拉塔诺研究所",
         "alola_hauoli": "好奥乐市", "alola_hauoli_outskirts": "好奥乐市郊",
         "alola_1": "1号道路"}


SPECIAL = {
    "distortion": {"threshold": (20, 29), "pillars": (69, 20), "altar": (29, 78), "cascade": (81, 69)},
    "aether": {"dock": (69, 81), "conservation": (50, 26), "lab": (29, 67), "lobby": (69, 50), "mansion": (20, 21)},
    "ultra": {"megalopolis": (17, 36), "tower": (54, 34), "plant": (81, 15), "crater": (16, 71),
              "desert": (46, 79), "forest": (80, 69)},
    "dream": {"village": (54, 17), "oak": (15, 22), "manor": (39, 57), "sea": (35, 81), "sky": (82, 77)},
}


def markers(key, base, rooms):
    pins = {p["map"]: p.copy() for p in base["locations"]}
    add = dict.fromkeys([*SINNOH, *EXTERIOR]) if key == "sinnoh" else {
        "kalos": KALOS, "alola": ALOLA, "b2": {"b2_zone_508": (24, 42), "b2_zone_202": (33, 33)}}.get(key, {})
    for short in add:
        mid = ("unova" if key == "b2" else key) + "_" + short
        room = rooms[mid]
        kind = "route" if short.startswith("route_") or short == "7_west" else "landmark"
        pins.setdefault(mid, {"map": mid, "id": mid, "name": room["name"], "kind": kind, "at": room["spawn"]})
    for mid, p in pins.items():
        room = rooms[mid]
        short = mid.split("_", 1)[1]
        if mid in NAMES:
            p["name"] = NAMES[mid]
        if key in ("sinnoh", "kalos", "alola") and mid != base["hub"]["map"]:
            p["at"] = room["spawn"]
        if key == "sinnoh":
            if short in SINNOH:
                x, y = SINNOH[short]
            else:
                a, b = room["platinum_origin"]
                assert a and b, mid
                x, y = a + room["size"][0]/2, b + room["size"][1]/2
            p["pos"] = [round(x/10 + 3, 2), round((y - 145)*.116 + 4, 2)]
        elif key in SPECIAL:
            p["pos"] = list(SPECIAL[key][short])
        elif short in add:
            p["pos"] = list(add[short])
    return pins


def separate(pins):
    """Displace only colliding marks. The limit is in 308 x 217 screen pixels."""
    fixed = []
    for p in sorted(pins.values(), key=lambda p: p["kind"] not in ("town", "city", "route")):
        x, y = p["pos"]
        options = [(a, b) for a in range(-6, 7) for b in range(-8, 9)]
        for a, b in sorted(options, key=lambda ab: (ab[0]*3.08)**2 + (ab[1]*2.17)**2):
            if not (2 <= x+a <= 98 and 3 <= y+b <= 97):
                continue
            if all(math.hypot(3.08*(x+a-u), 2.17*(y+b-v)) >= 9.5 for u, v in fixed):
                p["pos"] = [round(x+a, 2), round(y+b, 2)]
                fixed.append(p["pos"])
                break
        else:
            raise ValueError(p["id"])


def direct_links(key, rooms):
    graph = {mid: {} for mid in rooms}
    for mid, room in rooms.items():
        section = read(ROOT / "platinum_native/flower" / (mid + ".json")) if room.get("platinum_flower") == "closed" else room
        for row in section.get("warps", []):
            dest = row["to"]["map"]
            if key == "bw" and "_pass_" in mid:
                dest = {"unova_virbank": "unova_castelia", "unova_aspertia": "unova_nuvema"}.get(dest, dest)
            if dest in rooms and dest != mid:
                graph[mid].setdefault(dest, row)
        for dest in room.get("unova_script_links", []):
            if dest in rooms and dest != mid:
                graph[mid].setdefault(dest, {"via": "交谈"})
    if key == "sinnoh":
        graph["sinnoh_vista_lighthouse_elevator"]["sinnoh_lighthouse"] = {"via": "电梯上行"}
    return graph


def hosts(key, rooms, pins, graph, base):
    # Follow return doors, including all intermediate stairwells and lifts.
    rev = defaultdict(set)
    for a in graph:
        for b in graph[a]:
            rev[b].add(a)
    seen = {k: k for k in pins}
    order = deque(sorted(pins, key=lambda k: (pins[k]["kind"] not in ("town", "city"), k)))
    while order:
        mid = order.popleft()
        for origin in sorted(rev[mid]):
            if origin not in seen:
                seen[origin] = seen[mid]
                order.append(origin)
    seen.update(base.get("indoor", {}))
    if key == "sinnoh":
        for k in rooms:
            for prefix, parent in (("great_marsh_", "marsh"), ("spear_pillar_", "spear"),
                                   ("distortion_world_", "distortion_world_1f"),
                                   ("lake_verity_", "verity"), ("lake_acuity_", "acuity"), ("lake_valor_", "valor"),
                                   ("turnback_cave_", "turnback_cave_entrance")):
                if k.startswith("sinnoh_" + prefix):
                    seen[k] = "sinnoh_" + parent
        seen["sinnoh_distortion_world_turnback_cave_room"] = "sinnoh_turnback_cave_entrance"
    if key == "b2":
        # Their actual locations depend on a saved entrance or the ship's berth.
        seen["unova_b2_zone_518"] = "unova_5"
        seen["unova_b2_zone_564"] = "unova_b2_zone_238"
    assert all(seen.get(k) in pins for k in rooms), sorted(k for k in rooms if seen.get(k) not in pins)
    return {k: seen[k] for k in sorted(rooms) if k not in pins}


def via(room, warp):
    if warp.get("via"):
        return warp["via"]
    if warp.get("to", {}).get("unova_dive"):
        return "潜水"
    x, y = warp["at"]
    w, h = room["size"]
    exits = ((y/h, "北"), ((w-1-x)/w, "东"), ((h-1-y)/h, "南"), (x/w, "西"))
    d, direction = min(exits)
    kind = warp.get("trigger")
    if kind in ("left", "up", "right", "down"):
        direction = {"left": "西", "up": "北", "right": "东", "down": "南"}[kind]
    elif d > .33:
        direction = "中"
    mode = "侧" if direction != "中" else "部"
    if warp["to"].get("sea_connection") or warp["to"].get("surf_arrival"):
        return direction + mode + "水路"
    return direction + mode + ("门" if kind == "door" else "出口")


def routes(key, rooms, pins, graph):
    paths = {k: {} for k in pins}
    for start in pins:
        queue = deque([(start, [])])
        visited = {start}
        while queue:
            mid, path = queue.popleft()
            for end, warp in sorted(graph[mid].items()):
                if end in visited:
                    continue
                # Each gangway is one entrance to the same interiors. At a given
                # time all the doors back out lead to the ship's current berth.
                if key == "b2" and "frigate" in rooms[end].get("unova_zone", ""):
                    continue
                visited.add(end)
                meta = {k: v for k, v in warp.get("to", {}).items()
                        if k in ("kalos_requires", "kalos_denied", "unova_requires", "unova_denied")}
                hops = path + [{"map": end, "via": via(rooms[mid], warp), **meta}]
                if end in pins:
                    paths[start][end] = hops
                else:
                    queue.append((end, hops))
    if key == "sinnoh":
        for a, b, label, back in (
            ("canalave", "iron_island", "西岸乘船", "乘船"),
            ("canalave", "fullmoon_island", "西岸乘船", "乘船"),
            ("canalave", "newmoon_island", "旅馆入梦", "梦境"),
            ("snowpoint", "fight", "码头乘船", "码头乘船"),
            ("spear", "distortion_world_1f", "时空裂缝", "时空裂缝"),
        ):
            a, b = "sinnoh_"+a, "sinnoh_"+b
            paths[a][b] = [{"map": b, "via": label}]
            paths[b][a] = [{"map": a, "via": back}]
    # These services join actual doors or scripts, not footpaths on the mainland.
    rides = []
    if key in ("bw", "b2"):
        rides = [("castelia", key + "_zone_235", "自由码头"), ("castelia", key + "_zone_52", "游览船"),
                 (key + "_zone_66", key + "_zone_418", "8号线")]
        if key == "b2":
            rides += [("virbank", "castelia", "渡轮"), ("mistralton", "lentimas", "客机"),
                      ("mistralton", "b2_zone_584", "客机")]
    elif key == "kalos":
        rides = [("lumiose_north_east", "kiloude", "高铁"), ("coumarine", "coumarine_hill", "单轨列车")]
    elif key == "alola":
        rides = [(a, b, "渡轮") for a, b in [("hauoli_marina", "heahea"), ("hauoli_marina", "malie"),
                 ("malie", "seafolk"), ("aether_docks", "hano"), ("aether_docks", "malie"), ("aether_docks", "seafolk")]]
        rides += [("big_wave_beach", "heahea_beach", "冲浪"), ("heahea_beach", "ulaula_beach", "冲浪"),
                  ("ulaula_beach", "poni_beach", "冲浪")]
        # The two altars are alternatives. Walking back through their common
        # room does not let you jump into the other edition of the quest.
        for a, b in (("alola_altar", "alola_moone"), ("alola_moone", "alola_altar")):
            paths[a].pop(b, None)
    prefix = ("unova" if key in ("bw", "b2") else key) + "_"
    for left, right, label in rides:
        for a, b in ((left, right), (right, left)):
            steps = paths[prefix+a][prefix+b]
            steps[0]["via"] = label
    return paths


def order(p, hub):
    if p["map"] == hub:
        return (0, "")
    kind = {"town": 1, "city": 1, "route": 2, "landmark": 3, "facility": 3, "crossing": 4}.get(p["kind"], 3)
    return kind, re.sub(r"\d+", lambda m: m[0].zfill(4), p["name"])


def build(key, base):
    rooms = fields(key)
    titles = {k: v["name"] for k, v in rooms.items()}
    if key in ["galar", "armor", "crown"]:
        return {"titles": titles}
    pins = markers(key, base, rooms)
    separate(pins)
    graph = direct_links(key, rooms)
    indoor = hosts(key, rooms, pins, graph, base)
    links = routes(key, rooms, pins, graph)
    hints = {a: {b: steps[0]["via"] for b, steps in legs.items()} for a, legs in links.items()}
    edges = sorted({tuple(sorted((a, b))) for a in hints for b in hints[a]})
    result = {"locations": sorted(pins.values(), key=lambda p: order(p, base["hub"]["map"])),
              "titles": titles, "indoor": indoor, "connections": edges, "steps": links, "approaches": hints, "sea": []}
    if key == "b2":
        result["ship"] = [mid for mid, m in rooms.items() if "frigate" in m.get("unova_zone", "")]
    return result


def street_numbers(key, base):
    # The earlier regions have their own road pens. Index levels and shops
    # without redrawing those routes. Many Kanto towns share a single field.
    rooms = fields(key)
    if key in ("johto", "hoenn"):
        source = "hgss" if key == "johto" else "hoenn_native"
        for file in sorted((ROOT / source / "maps").glob("*.json")):
            rooms[file.stem] = read(file)
        if key == "johto":
            for mid in read(ROOT / source / "registry.json")["merged"]:
                rooms.pop(mid, None)
    pins = defaultdict(list)
    for p in base["locations"]:
        pins[p["map"]].append(p)
    rev = defaultdict(set)
    owners = {}
    for mid, m in rooms.items():
        if mid in pins:
            continue
        for row in m.get("warps", []):
            to = row.get("to", {})
            if to.get("region") != key:
                continue
            dest = to.get("map")
            if dest in pins:
                nearest = min(pins[dest], key=lambda p: math.dist(p["at"], to["at"]))
                owners.setdefault(mid, nearest["id"])
            elif dest in rooms:
                rev[dest].add(mid)
    near = deque(sorted(owners))
    while near:
        current = near.popleft()
        for other in sorted(rev[current]):
            if other not in owners:
                owners[other] = owners[current]
                near.append(other)
    titles = {k: v["name"] for k, v in rooms.items() if k in pins or k in owners}
    return {"indoor": owners, "titles": titles}


def publish():
    world = read(ROOT / "world_destinations.json")["regions"]
    common = read(ROOT / "unova_atlas.json")
    data = {}
    for key in AREAS:
        base = common[key] if key in ("bw", "b2") else world[key]
        data[key] = build(key, base)
    for key, base in world.items():
        if key not in data and key != "unova":
            data[key] = street_numbers(key, base)
    (ROOT / "street_guide.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False)+"\n")


if __name__ == "__main__":
    publish()
