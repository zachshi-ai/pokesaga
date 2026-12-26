"""Render field cells from the project's own 16-pixel atlas and connected edge tiles.

A surface is a material, never an arbitrary chip ID. Neighbour bits select the
outer/inner corners. This keeps lanes continuous when they meet a different
plaza, a stair, or a boardwalk. No ROM, source packs or editor cache required.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"


@lru_cache(None)
def sprite(key):
    path = ROOT / key[6:] if key.startswith("res://") else ASSETS / "emerald/field" / (key + ".png")
    return Image.open(path).convert("RGBA")


@lru_cache(None)
def chip(n):
    x, y = n % 64 * 16, n // 64 * 16
    return sprite("res://assets/hoenn_native/tiles.png").crop((x, y, x + 16, y + 16)).convert("RGB")


# Low-contrast floors let small 16/32 px figures read against the surface.
BOND = {
    "brick": ("#ae7862", "#d39570", "#e2a37b", "#cc8965"),
    "promenade": ("#bdab8a", "#dfccaa", "#f0dfbc", "#d9c4a0"),
    "pavers": ("#9ca0a1", "#c3c5bf", "#d8d8cf", "#b9bdbb"),
    "basalt": ("#656579", "#898899", "#a09daa", "#828299"),
    "plank": ("#815743", "#bd8960", "#dfb47e", "#b57d51"),
    "teak": ("#855e49", "#ce9963", "#e4b87c", "#c89161"),
    "sandstone": ("#b68966", "#d8a976", "#efc28e", "#cb9b6c"),
    "rose": ("#bf8e7b", "#e4b69b", "#f4ccb0", "#dcaa90"),
    "quay": ("#80939f", "#abbcc1", "#cadae0", "#a4b4ba"),
    "slate": ("#545668", "#74788b", "#9296a6", "#717386"),
    "frost": ("#99aabd", "#beccdc", "#dae4f0", "#b4c4da"),
    "clay": ("#946360", "#bc8170", "#d7957d", "#b8796a"),
}
NATIVE = {"lawn": 1828, "meadow": 1940, "trail": 1909, "sand": 1909,
          "shingle": 286, "tile": 8697, "mosaic": 9453, "dune": 7876, "loam": 3935}
GRASS = {"lawn", "meadow", "pine", "moss", "shadow", "fern"}
LOOSE = {"trail", "snowpath", "dirt", "ash", "shell", "mist", "quartz", "dunes", "claypath"}
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
CORNERS = ((9, 0, 0), (3, 1, 0), (6, 1, 1), (12, 0, 1))
WET = {"water", "sea", "deep", "icewater", "canal", "pool"}
WATER = {
    "water": ("#5e9cde", "#79b8ef", "#9edfee", "#478ace"),
    "sea": ("#488aca", "#66b7dd", "#a2eaf3", "#467bbe"),
    "deep": ("#486ec1", "#638cd5", "#9bcbe7", "#3e60b0"),
    "icewater": ("#5687bc", "#74accf", "#b1daec", "#4875a9"),
    "canal": ("#527da8", "#68a2c5", "#9ad5ea", "#446993"),
    "pool": ("#47a0b6", "#68c4d2", "#aff0ef", "#448eaa"),
}
TINTS = {
    "moss": (1828, "#708741", 0.60), "fern": (1828, "#54854c", 0.51),
    "pine": (1828, "#346355", .53), "shadow": (1828, "#2c374f", .75),
    "snow": (1940, "#f4faff", .83), "drift": (1940, "#b6d4ec", .81),
    "ice": (1828, "#9accf2", .78), "snowpath": (1909, "#a6c7e9", .86),
    "ash": (1909, "#776565", .67), "dirt": (1909, "#a76c49", .41),
    "mist": (1909, "#605773", .66), "shell": (1909, "#fff6d2", .48),
    "quartz": (286, "#ac9b8e", .66), "dunes": (1909, "#cc8846", .45),
    "claypath": (1909, "#cd8653", .62), "silt": (3935, "#90876a", .52),
    "cave": (273, "#73616a", .58), "limestone": (286, "#91ac9d", .66),
    "marl": (286, "#9d7055", .36), "garden": (1828, "#a5cf55", .51),
    "yard": (1909, "#707287", .75), "court": (1940, "#6cc093", .44),
    "dust": (1909, "#dfae69", .54),
}
STONE = {
    "bluff": ("#594247", "#986454", "#bc8869", "#dca882", "#dfb28e"),
    "crag": ("#403748", "#645165", "#80697b", "#a68b90", "#94808b"),
    "chalk": ("#705543", "#b07c51", "#d69d6a", "#edbb82", "#eac590"),
    "bank": ("#664d44", "#936247", "#b78662", "#d4996f", "#8dc886"),
    "snowbank": ("#546780", "#8191a8", "#acbfd4", "#d2e0ec", "#e8f3f7"),
    "icewall": ("#354065", "#4e729b", "#81afc6", "#b4dfef", "#cadfec"),
    "wall": ("#545266", "#6d707f", "#9093a0", "#b4b8c0", "#ced1d1"),
    "brickwall": ("#664855", "#804e4b", "#ab6d5a", "#cc8d68", "#ebac7b"),
}


def speckle(x, y, salt=0):
    n = (x * 0x4f1bbcdc + y * 0x1d4637 + salt * 0x712d) & 0xffffffff
    n = ((n ^ (n >> 16)) * 0x45d9f3b) & 0xffffffff
    return n ^ (n >> 16)


@lru_cache(None)
def surface(k, v=0):
    if k in NATIVE:
        tile = chip(NATIVE[k]).copy()
    elif k in TINTS:
        n, color, amount = TINTS[k]
        tile = Image.blend(chip(n), Image.new("RGB", (16, 16), color), amount)
    elif k in BOND:
        low, fill, high, alt = BOND[k]
        tile = Image.new("RGB", (16, 16), fill)
        pen = ImageDraw.Draw(tile)
        wood = k in ("plank", "teak")
        for y in (0, 8):
            seam = (12 if y == 0 else 4) if not wood else (15 if v == 1 else -1)
            if (v+y//8) % 5 == 2:
                pen.rectangle((0, y, 15, y+7), fill=alt)
            pen.line((0, y, 15, y), fill=high)
            pen.line((0, y+7, 15, y+7), fill=low)
            if seam >= 0:
                pen.line((seam, y, seam, y+6), fill=low)
                pen.point(((seam+1) % 16, y+1), fill=high)
                if wood:
                    pen.point((13, y+4), fill=low)
            if wood:
                x = (v*5+y) % 10
                pen.line((x, y+4, x+4, y+4), fill=alt)
        if k == "teak":
            tile = tile.transpose(Image.Transpose.TRANSPOSE)
    elif k in WET:
        low, fill, high, shade = WATER[k]
        tile = Image.new("RGB", (16, 16), low)
        pen = ImageDraw.Draw(tile)
        if v in (1, 4, 5):
            y = 3 if v == 1 else 10
            pen.line((2, y+1, 4, y+1, 5, y, 10, y), fill=fill)
            pen.line((11, y+1, 13, y+1), fill=fill)
            if v == 5:
                pen.line((5, y, 8, y), fill=high)
                pen.line((7, y+3, 10, y+3), fill=shade)
        if v == 2:
            pen.line((7, 4, 10, 4), fill=fill)
            pen.point((12, 3), fill=fill)
    elif k in STONE:
        low, mid, fill, high, cap = STONE[k]
        tile = Image.new("RGB", (16, 16), cap)
        pen = ImageDraw.Draw(tile)
        if k == "snowbank":
            if v in (1,3,6):pen.line((1, 9, 8, 9, 10, 8), fill=high)
        elif k == "bank":
            tile = surface("fern",v).copy()
            pen = ImageDraw.Draw(tile)
            if v in (0,3,5):
                pen.line((2,10,4,12,8,12,11,10),fill="#558a64")
                pen.line((4,10,7,11,10,9),fill="#9fce80")
        elif k in ("wall", "brickwall"):
            tile = surface("slate" if k=="wall" else "clay", v)
        elif v in (0, 1, 3, 4, 6):
            pen.line((2, 9, 6, 9, 8, 7), fill=high)
            pen.point((11, 7), fill=fill)
            if v in (1, 3):
                pen.polygon([(4,9),(6,5),(10,4),(13,8),(13,10),(7,11)],fill=fill)
                pen.line((4,9,7,5,11,5),fill=high)
                pen.line((8,10,10,9,12,9),fill=mid)
    else:
        raise KeyError(k)
    pen = ImageDraw.Draw(tile)
    if k in GRASS | {"garden"} and v in (2, 5):
        dark, light = {"shadow": ("#364450","#687481"), "pine": ("#4b805d","#78ae91"),
                       "fern": ("#558452","#8abb79"), "moss": ("#558452","#8abb79"),
                       "garden": ("#6f9e45","#b0de72")}.get(k, ("#4fa574","#b0e39a"))
        y = 6 if v == 2 else 11
        for x in (4, 7, 10):
            pen.line((x-1, y-2, x, y), fill=dark)
            pen.point((x+1, y-1), fill=light)
    if k in ("ice","snow","drift") and v in (0, 3):
        pen.line((3,12,8,12,11,10), fill="#ffffff" if k!="ice" else "#bce0fb")
    if k in LOOSE | {"sand", "dust"} and v == 4:
        c = tile.getpixel((3, 3))
        pen.line((10, 3, 12, 3), fill=tuple(max(0, i-22) for i in c))
        pen.point((6, 6), fill=tuple(max(0, i-17) for i in c))
    return tile


@lru_cache(None)
def corner_mask(edge, inside, roundness):
    """One crisp pixel mask per NSEW neighbourhood, with concave corners too."""
    m = Image.new("L", (16,16), 255)
    p = ImageDraw.Draw(m)
    for i, (both, right, down) in enumerate(CORNERS):
        def pt(u, v):
            return 15-u if right else u, 15-v if down else v
        if edge & both == both:
            for j in range(roundness):
                p.line((pt(0,j),pt(roundness-j-1,j)),fill=0)
        elif not edge & both and inside & (1 << i):
            p.point(pt(0,0), fill=255)
    return m


@lru_cache(None)
def joined(k, base, edge, inner, v, curb=0):
    """The edge is cut into the walking cell, never into the door next to it."""
    tile = surface(k, v).copy()
    if not edge and not inner:
        return tile
    p = ImageDraw.Draw(tile)
    if k in STONE:
        low, mid, fill, high, cap = STONE[k]
        if edge & NORTH:
            if k not in ("brickwall","wall","bank"):
                p.polygon([(0,0),(15,0),(15,6),(11,5),(9,7),(3,4),(0,6)],fill=fill)
                p.line((0,5,3,3,9,6,11,4,15,5),fill=high)
            p.line((0,0,15,0), fill=mid)
            p.line((1,1,14,1), fill=high)
        if edge & SOUTH:
            brick = k in ("wall", "brickwall")
            p.rectangle((0,3,15,15),fill=mid)
            if brick:
                for y in (4, 9):
                    p.rectangle((0,y,15,y+3),fill=fill)
                    x = 3 if y==9 else 11
                    p.line((x,y,x,y+3),fill=mid)
                    p.line((x+1,y,x+1,y+3),fill=high)
                p.line((0,2,15,2),fill=high)
            else:
                for x in (-5, 3, 11):
                    p.polygon([(x,6),(x+3,3),(x+7,4),(x+6,9),(x+3,12),(x,11)],fill=fill)
                    p.line((x+1,9,x+1,6,x+3,4,x+5,4), fill=high)
                    p.line((x+6,10,x+4,13,x+2,13), fill=low)
                p.line((0,2,5,2,6,3,9,3,10,2,15,2),fill=high)
            p.line((0,14,15,14),fill=low)
            p.line((0,15,15,15),fill=mid)
        for x, d in ((0, WEST), (15, EAST)):
            if edge & d:
                p.line((x,0,x,15),fill=mid)
                p.line((1 if x==0 else 14,1,1 if x==0 else 14,13),fill=fill)
        return tile
    if k in WET:
        _, surf, foam, depth = WATER[k]
        for side in (NORTH,EAST,SOUTH,WEST):
            if not edge & side:
                continue
            bank = Image.new("RGBA", (16,16))
            q = ImageDraw.Draw(bank)
            if k in ("canal","pool"):
                q.rectangle((0,0,15,4), fill="#64667a")
                q.line((0,1,15,1), fill="#b4b1af")
                q.line((0,2,15,2), fill="#999292")
                q.line((6,1,6,3), fill="#5f6571")
                q.line((0,5,15,5), fill=depth)
            else:
                q.rectangle((0,0,15,3), fill=surf)
                q.line((0,1,3,1,4,2,8,2,9,1,15,1), fill=foam)
                q.line((0,0,15,0), fill=foam)
                if v%2: q.line((7,4,10,4),fill=surf)
            bank = bank.rotate({1:0,2:-90,4:180,8:90}[side])
            tile.paste(bank, (0,0), bank)
        for i,(bits,dx,dy) in enumerate(CORNERS):
            if inner & (1<<i) and not (bits & edge):
                x,y = dx*15,dy*15
                p.rectangle((x-2,y-2,x+2,y+2),fill=surf)
                p.point((x,y),fill=foam)
        return tile
    if curb:
        shade, line = ("#856954","#e6c397") if k in ("brick","sandstone","plank","teak","clay") else ("#777888","#e2ded3")
        for d in (0,1,2):
            c = (shade, line, shade)[d]
            if edge & NORTH: p.line((0,d,15,d),fill=c)
            if edge & SOUTH: p.line((0,15-d,15,15-d),fill=c)
            if edge & EAST: p.line((15-d,0,15-d,15),fill=c)
            if edge & WEST: p.line((d,0,d,15),fill=c)
    elif k in LOOSE:
        color = tile.getpixel((2, 7))
        rim = tuple(max(0, i-16) for i in color)
        if edge & NORTH: p.line((0,0,15,0), fill=rim)
        if edge & EAST: p.line((15,0,15,15), fill=rim)
        if edge & SOUTH: p.line((0,15,15,15), fill=rim)
        if edge & WEST: p.line((0,0,0,15), fill=rim)
    return Image.composite(tile, surface(base, v), corner_mask(edge,inner,1 if curb else 6 if k in LOOSE else 4))


@lru_cache(None)
def rail(kind, links, v):
    """Solid edge details share one collision cell with their base."""
    tile = Image.new("RGBA",(16,16))
    p = ImageDraw.Draw(tile)
    if kind == "hedge":
        # A continuous clipped top and a darker recess underneath. Cap
        # exposed ends only. The north and south arms run through the
        # tile boundary even at T-junctions with the lengthwise hedge.
        for offset,depth,inset,color in [(3,12,1,"#315348"),(2,11,1,"#366743"),
                                         (1,10,1,"#387c43"),(1,9,2,"#579745"),
                                         (2,7,3,"#83ba4a")]:
            l,r=inset,15-inset
            p.rounded_rectangle((l,offset,r,offset+depth),radius=2,fill=color)
            if links&NORTH:p.rectangle((l,0,r,offset+4),fill=color)
            if links&SOUTH:p.rectangle((l,offset+4,r,15),fill=color)
            if links&WEST:p.rectangle((0,offset,8,offset+depth),fill=color)
            if links&EAST:p.rectangle((8,offset,15,offset+depth),fill=color)
        for i,(x,y) in enumerate(((4,4),(11,4),(8,7),(3,9),(12,9))):
            y+=(v>>i)&1
            p.line((x-1,y+1,x+1,y+1),fill="#467e3f")
            p.line((x-2,y,x+1,y),fill="#a4cf54" if i<3 else "#6dae49")
            p.line((x-1,y-1,x,y-1),fill="#dbed80" if i<3 else "#9bd457")
        if links&NORTH:
            p.line((7,1,9,1),fill="#b9de62")
            p.point((8,2),fill="#529443")
        if links&SOUTH:
            for x,y in [(7,11),(10,14),(5,14)]:
                p.line((x-1,y+1,x+1,y+1),fill="#4e923a")
                p.line((x-1,y,x+1,y),fill="#bcdf5c")
        if v in (1,5):
            p.rectangle((8,6,10,8),fill="#ffc082")
            p.point((9,7),fill="#ef7452")
        return tile
    palettes = {
        "fence": ("#67494a","#be7e50","#f1bb77"),
        "white": ("#6c6874","#ebe3c3","#fffae7"),
        "iron": ("#434659","#83879b","#c6cad7"),
        "piling": ("#635049","#ad7f53","#efc491"),
        "frost": ("#545e78","#a3b3c4","#f6fbff"),
    }
    a, b, c = palettes[kind]
    if links & (NORTH | SOUTH):
        y0,y1=(0 if links & NORTH else 7),(15 if links & SOUTH else 11)
        p.rectangle((5,y0,10,y1),fill=a)
        p.rectangle((6,y0,8,y1),fill=b)
        p.line((6,y0,6,y1), fill=c)
    if links & (EAST | WEST):
        x0,x1=(0 if links & WEST else 6),(15 if links & EAST else 10)
        for y in ((5,10) if kind!="piling" else (8,)):
            p.rectangle((x0,y,x1,y+3),fill=a)
            p.line((x0,y+1,x1,y+1),fill=c)
            p.line((x0,y+2,x1,y+2),fill=b)
    p.rectangle((4,3,10,14),fill=a)
    p.rectangle((5,4,9,12),fill=b)
    p.line((5,4,5,11),fill=c)
    p.rectangle((4,2,10,6),fill=a)
    p.rectangle((5,3,9,5),fill=c)
    p.line((6,5,9,5),fill=b)
    return tile


@lru_cache(None)
def meadow_sprig(number):
    """The field atlas embeds the lawn in the flower animation. Only transfer foliage."""
    patch=chip(number)
    ink=np.asarray(patch)
    base=np.asarray(chip(1828))
    colors=np.unique(base.reshape((-1,3)),axis=0)
    transparent=(ink[:,:,None,:]==colors).all(axis=-1).any(axis=-1)
    result=patch.convert("RGBA")
    result.putalpha(Image.fromarray((~transparent).astype(np.uint8)*255))
    return result
