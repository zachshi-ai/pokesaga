"""Audit the native DS field registries and replay old offstage arrivals in Godot."""

import argparse
import base64
from collections import Counter
from functools import lru_cache
import json
import os
from pathlib import Path
import tempfile
import zlib

import numpy as np
from PIL import Image

from campaign_route import ROOT, Routes
from test_kanto_journey import Player
from unova_first_routes import OPENING
from unova_transit_art import INDEX, PLACES


@lru_cache(96)
def image(uri):
    with Image.open(ROOT / uri.removeprefix("res://")) as f:
        im = f.convert("RGBA")
    assert max(im.size) <= 4096, (uri, im.size)
    return im


def audit():
    counts = Counter()
    for folder in ("platinum_native/maps", "platinum_native/flower", "unova_native/bw", "unova_native/b2"):
        for path in sorted((ROOT / "content" / folder).glob("*.json")):
            doc = json.loads(path.read_bytes())
            name = doc["id"]
            art = doc["hoenn_art"]
            w, h = doc["size"]
            assert art["s"] == doc["size"]
            tiles = np.frombuffer(zlib.decompress(base64.b64decode(art["t"])), dtype="<u2").reshape(h, w)
            atlas = Image.open(
                ROOT
                / (
                    "assets/unova/tiles.png"
                    if folder.startswith("unova")
                    else "assets/platinum_native/tiles.png"
                )
            )
            assert tiles.max() < atlas.width * atlas.height // 256, (folder, name, tiles.max())
            atlas.close()
            scene = art.get("scene", [])
            if scene:
                uri, ox, oy = scene
                img = image(uri)
                assert ox < img.width + w * 16 and oy < img.height + h * 16 and img.getbbox(), (name, scene)
                # These DS lifts and unlit platforms used to put the avatar on a
                # completely black patch of the source model at a legitimate door.
                landing = {
                    "sinnoh_hearthome_city_dp_gym_leader_room": (9, 12),
                    "unova_b2_zone_596": (4, 22),
                }.get(name)
                if landing:
                    x, y = landing
                    sample = img.crop((x * 16 + 4 - ox, y * 16 + 4 - oy, x * 16 + 12 - ox, y * 16 + 12 - oy))
                    rgb = np.array(sample)
                    assert rgb[:, :, 3].min() == 255 and rgb[:, :, :3].max(2).min() > 24, name
                if folder.startswith("unova") and name in OPENING[path.parent.name]:
                    assert "/landmarks/" in uri
            elif name in ("unova_ranch_lodge", "unova_trail_hut", "unova_windmill_home"):
                assert folder == "unova_native/b2" and art["street_backdrop"]
                uri, ox, oy = art["street_layer"]
                painted = image(uri)
                assert (ox, oy) == (0, 0) and painted.size == (w*16, h*16)
                assert painted.getchannel("A").getextrema() == (255, 255)
                assert len(set(painted.getdata())) >= 32 and doc["npcs"]
                assert sorted(row["at"] for row in doc["warps"]) == [[6,9],[7,9],[8,9]]
                for u, v in [(6,9),(7,9),(8,9),tuple(doc["spawn"])]:
                    assert not doc["physics"]["collision"][v][u]
                counts["painted annexes"] += 1
            elif folder.startswith("unova"):
                assert name in PLACES, (folder, name, "missing scene")
                walk = np.asarray(doc["physics"]["collision"]) == 0
                assert np.isin(tiles[walk], list(INDEX.values())).all(), (folder, name, "unpainted walkway")
            elif name == "sinnoh_underground":
                assert len(np.unique(tiles)) >= 300 and doc["size"] == [480, 480]
            else:
                assert (
                    name in ("sinnoh_206", "sinnoh_villa")
                    or name.startswith("sinnoh_pokemon_league_")
                    or doc.get("platinum_gym")
                    or doc.get("platinum_ride_tile")
                ), (folder, name, "missing scene")
            props = art["p"] + art.get("street_props", [])
            for p in props:
                if p[0].startswith("res://"):
                    assert (ROOT / p[0][6:]).is_file() and len(p) == 4, (name, p)
            if name == "sinnoh_canalave":
                # The DS drawbridge mesh used to put an opaque deck over the
                # player's entire sprite. The central span has no overhead truss.
                for x in (14, 15):
                    for y in (20, 21):
                        px, py = x*16+8, (y+1)*16-12
                        for prop in art["p"]:
                            uri, cx, cy = prop[:3]
                            if not uri.startswith("res://") or cy < y:
                                continue
                            ax, ay = prop[3]
                            u, v = px-(cx*16+8-ax), py-((cy+1)*16-ay)
                            sprite = image(uri)
                            if 0 <= u < sprite.width and 0 <= v < sprite.height:
                                assert sprite.getpixel((u,v))[3] < 128, (name, "deck covers player", x, y)
            if name in ("sinnoh_library", "sinnoh_canalave_library_2f", "sinnoh_canalave_library_3f"):
                # The native 32x32 matrix includes unused cells south of the room.
                # Centering the camera on that entire matrix hides the back wall on entry.
                left, top, right, bottom = art["camera_bounds"]
                assert 240 <= right-left <= 344 and 160 <= bottom-top <= 204
                assert scene and "/platinum_native/library/" in scene[0]
                for warp in doc["warps"]:
                    x, y = warp["at"]
                    px, py = x*16+8, y*16+8
                    assert left <= px < right and top <= py < bottom
                    assert img.getpixel((px-ox,py-oy))[3] == 255, (name, warp)
            if name == "unova_castelia":
                # Both copies of a street mouth must read as transitions, including
                # diagonal entrances around the original city's curved harbour rail.
                from unova_castelia import DOCKS, SIGNS, number

                signs = [obj for obj in doc["objects"] if obj.get("castelia_board")]
                assert {obj["text"] for obj in signs} == set(SIGNS.values()), folder
                warps = {tuple(w["at"]) for w in doc["warps"]}
                for sign in signs:
                    x, y = sign["at"]
                    assert doc["physics"]["collision"][y][x] and (x, y) not in warps
                    assert ["sign", x, y] in art["p"], (folder, sign)
                for warp in doc["warps"]:
                    n = number(warp)
                    if n in SIGNS:
                        x, y = warp["at"]
                        assert (
                            tiles[y, x]
                            == INDEX["quay_planks" if n in DOCKS else "street_inlay"]
                        ), warp
            if name in ("unova_12", "unova_14"):
                from unova_building_art import ROUTE_GATES

                door, view = ROUTE_GATES[name]
                assert any(w["at"] == list(door) for w in doc["warps"]), (folder, name)
                if name == "unova_12":
                    # This gate now sits on the pedestrian layer. Check
                    # its aperture, lintel, two posts and actual approach.
                    uri, dx, dy = art["street_layer"]
                    layer = image(uri)
                    left, top = door[0]*16+8-dx-85, door[1]*16+8-dy-78
                    def sample(box):
                        return list(layer.crop((left+box[0], top+box[1], left+box[2], top+box[3])).getdata())
                    assert sample((67, 53, 86, 83)).count((23, 41, 64, 255)) > 425, (folder, name, "door")
                    for column in (57, 87):
                        # The blue approach arrow overlays the right foot.
                        assert sample((column, 53, column+6, 67)).count((255, 222, 151, 255)) == 56
                    assert sample((57, 45, 92, 53)).count((68, 100, 75, 255)) > 95
                    assert not any(doc["physics"]["collision"][14][x] for x in (7, 8))
                else:
                    assert any(p[1:3] == list(door) and p[0].endswith("route_gate_"+view+".png")
                               for p in art["p"]), (folder, name)
            if name == "unova_black_city":
                # The DS cloud texture used to fill four opaque white patches.
                for pos in ((120,246), (628,246), (120,704), (628,704)):
                    assert min(img.getpixel(pos)[:3]) < 225, (folder, name, pos)
                if folder == "unova_native/b2":
                    tower = next(p for p in props if p[1:3] == [9,13])
                    assert image(tower[0]).height <= 96, (folder, name, "blocked street view")
            if name == "unova_mistralton":
                # The Pokémon Center and its DS door remain at the native entrance.
                elevation = [
                    p for p in art["p"] if "/elevations/" in p[0] and p[1:3] == [44, 48]
                ]
                assert any(image(p[0]).height >= 100 for p in elevation), (folder, name)
                lobby = next(w["to"] for w in doc["warps"] if w["at"] == [44, 48])
                assert lobby["at"] == [7, 18], (folder, name, lobby)
            migrated = doc.get("platinum_previous_spawn", doc.get("unova_previous_spawn"))
            if migrated:
                assert migrated != doc["spawn"], (name, migrated)
                x, y = doc["spawn"]
                assert not doc["physics"]["collision"][y][x] and not any(
                    a["at"] == [x, y] for a in [*doc["warps"], *doc["npcs"]]
                ), (folder, name, doc["spawn"])
                if scene:
                    assert img.getpixel((x * 16 + 8 - ox, y * 16 + 8 - oy))[3] > 128, (
                        folder,
                        name,
                        "offstage spawn",
                    )
                else:
                    assert tiles[y, x] != 0, (folder, name, "offstage tile spawn")
                counts["fixed arrivals"] += 1
            counts[folder] += 1
    assert [
        counts[x]
        for x in ("platinum_native/maps", "platinum_native/flower", "unova_native/bw", "unova_native/b2")
    ] == [551, 3, 426, 619], counts
    assert counts["painted annexes"] == 3
    print("DS REGISTRY PASS", dict(counts))


def migration(godot, pack):
    args = [godot, "--headless", "--fixed-fps", "60"] + (
        ["--main-pack", str(pack.resolve())] if pack else ["--path", str(ROOT)]
    )
    routes = Routes(())
    with tempfile.TemporaryDirectory(prefix="ds-map-migration-") as temp:
        folder = Path(temp)
        save = folder / "save.json"
        env = dict(os.environ, POKESAGA_CHAPTER_TEST_DIR=temp)

        def launch(startup=()):
            return Player(routes, args, env, folder, startup)

        def close(player):
            player.do("quit")
            assert player.process.wait(timeout=20) == 0

        p = launch(["--", "new-sinnoh"])
        try:
            p.do("save")
            template = json.loads(save.read_bytes())
        finally:
            close(p)
        # A legitimate Unova old save has already accepted its chapter. Start through
        # the regular starter selection to retain that prerequisite during load testing.
        from test_unova_journey import UnovaPlayer, UnovaRoutes

        unova_folder = folder / "unova"
        unova_folder.mkdir()
        unova_env = dict(os.environ, POKESAGA_CHAPTER_TEST_DIR=str(unova_folder))
        unova = UnovaPlayer(UnovaRoutes(), args, unova_env, unova_folder, ["--", "new-unova", "unova-boxed"])
        step = argparse.Namespace(
            result_save=None,
            checkpoints=None,
            stop_at="u1_first_battle",
            transfer="boxed",
            with_alder=False,
            verify_memory=False,
        )
        try:
            unova.run(unova_folder, step)
            unova_template = json.loads((unova_folder / "save.json").read_bytes())
        finally:
            unova.finish()
        for file in (
            "platinum_native/maps/sinnoh_contest_hall_lobby",
            "platinum_native/maps/sinnoh_library",
            "platinum_native/maps/sinnoh_old_chateau_dining_area",
            "platinum_native/maps/sinnoh_trophy_garden",
            "unova_native/bw/unova_bw_zone_92",
        ):
            doc = json.loads((ROOT / "content" / (file + ".json")).read_bytes())
            old = doc.get("platinum_previous_spawn", doc.get("unova_previous_spawn"))
            fixture = dict(
                unova_template if doc["region"] == "unova" else template,
                region=doc["region"],
                map=doc["id"],
                pos=old,
            )
            save.write_text(json.dumps(fixture, ensure_ascii=False))
            for _ in range(2):
                p = launch()
                try:
                    assert p.pos == (doc["id"], *doc["spawn"]), (file, p.pos, doc["spawn"])
                    p.do("save")
                    record = json.loads(save.read_bytes())
                    assert record["pos"] == doc["spawn"] and record["party"] == fixture["party"]
                finally:
                    close(p)
        from scipy.ndimage import label
        for era in ("bw", "b2"):
            map_id = f"unova_{era}_zone_245"
            path = ROOT / f"content/unova_native/{era}/{map_id}.json"
            doc = json.loads(path.read_bytes())
            terrain = np.asarray(doc["physics"]["collision"])
            components, _ = label(terrain == 0)
            sx, sy = doc["spawn"]
            for previous in ([1, 18], [1, 114], [97, 146]):
                fixture = dict(
                    unova_template, region="unova", map=map_id, pos=previous,
                    flags=dict(unova_template["flags"], u2_started=era == "b2"),
                )
                save.write_text(json.dumps(fixture, ensure_ascii=False))
                actual = None
                for _ in range(2):
                    p = launch()
                    try:
                        room, x, y = p.pos
                        assert room == map_id and components[y, x] == components[sy, sx]
                        assert [x, y] != previous and actual in (None, p.pos)
                        actual = p.pos
                        p.do("save")
                        assert json.loads(save.read_bytes())["party"] == fixture["party"]
                    finally:
                        close(p)
        print("DS OLD SAVE PASS five scenery arrivals and six stranded Abyssal records "
              "reloaded twice; position and party retained")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--godot")
    ap.add_argument("--pack", type=Path)
    args = ap.parse_args()
    audit()
    if args.godot:
        migration(args.godot, args.pack)
