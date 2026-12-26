"""Emerald-scale furnishings for the three native Canalave Library floors."""

from PIL import Image, ImageColor, ImageDraw
from platinum_layout import ROOT
from platinum_library_furniture import casework, donor, reading_table, reception

FLOORS = ("sinnoh_library", "sinnoh_canalave_library_2f", "sinnoh_canalave_library_3f")
ART = ROOT / "assets/platinum_native/library"
EDGE = "#544e4b"
DARK = "#705b50"
WOOD = "#aa7f5e"
LIGHT = "#ceac81"
PAPER = "#efe4bc"


def timber(draw, rect):
    left, top, right, bottom = rect
    draw.rectangle(rect, fill=WOOD, outline=DARK)
    draw.line((left + 1, top + 1, right - 1, top + 1), fill=LIGHT)
    draw.line((left + 1, bottom - 1, right - 1, bottom - 1), fill="#916c53")


def write_png(name, img):
    file = ART / (name + ".png")
    img.save(file, optimize=True)
    return "res://" + str(file.relative_to(ROOT))


PALETTES = {
    1: ("#587d76", "#496763", "#70958a", "#60857b"),
    2: ("#536984", "#43566c", "#75899d", "#60758c"),
    3: ("#985a57", "#784b4a", "#bb7c68", "#a4655c"),
}


def floor_mark(draw, cx, cy, level):
    """A tiny enamel destination plate on the stair post. Seven pixels high."""
    glyph = {1: (2, 6, 2, 2, 2, 2, 7), 2: (7,1,1,7,4,4,7), 3: (7,1,1,7,1,1,7)}
    draw.rectangle((cx-8,cy-7,cx+8,cy+7),fill=EDGE,outline=DARK)
    draw.rectangle((cx-7,cy-6,cx+7,cy+6),fill=PALETTES[level][1],outline=LIGHT)
    for x,bits in ((cx-4,glyph[level]),(cx+1,(7,4,4,7,4,4,4))):
        for row,value in enumerate(bits):
            for col in range(3):
                if value & (4>>col):
                    draw.point((x+col,cy-3+row),fill="#fff0bd")


def stairs(pic, tile, right, level):
    """The player stands beside the first step and leaves *sideways*.
    To the left the stair climbs into the wall; to the right it descends
    below the balustrade. Each run has its own landing and destination.
    """
    x, y = tile
    cx, bottom = x*16+8, y*16+15
    p = ImageDraw.Draw(pic)
    left = cx+9 if right else cx-45
    p.rectangle((left-1,bottom-27,left+36,bottom),fill=EDGE,outline="#57453e")
    p.rectangle((left+1,bottom-25,left+35,bottom-2),fill="#46454a")
    for i in range(7):
        x=left+1+5*i
        y=bottom-1 if right else bottom-13+i*2
        p.rectangle((x,y-15,x+4,y),fill="#b7956d" if not right or i<3 else "#8b745b")
        p.line((x,y-15,x+4,y-15),fill=LIGHT)
        p.line((x+3,y-14,x+3,y-1),fill="#e4c999" if not right or i<4 else "#b29574")
        p.line((x+4,y-15,x+4,y),fill="#765848")
        p.line((x,y,x+4,y),fill=DARK)
        if not right:
            if i<6:
                p.rectangle((x,y+1,x+4,bottom),fill="#926b51")
                p.line((x,y+1,x,bottom),fill=WOOD)
        elif i>=2:
            p.rectangle((x,y-16,x+4,y-18+i*2),fill="#705e50" if i<5 else "#594e48")
    # Far rail and newels. Do not project a post over the standing space.
    for a in (0,34):
        px=left+a
        rise=0 if right else (12 if not a else 0)
        y=bottom-21-rise
        p.rectangle((px-1,y,px+2,y+6),fill=WOOD,outline=DARK)
        p.rectangle((px-2,y-2,px+3,y+1),fill=LIGHT,outline=DARK)
    start=bottom-(23 if right else 35)
    for i,c in enumerate((DARK, LIGHT, WOOD, DARK)):
        p.line((left,start+i,left+35,bottom-23+i),fill=c)
    dest=level-1 if right else level+1
    floor_mark(p,left+26 if right else left+9,bottom-25,dest)
    p.rectangle((cx-8,bottom-14,cx+7,bottom),fill=PALETTES[dest][0],outline=PALETTES[dest][1])
    p.line((cx-7,bottom-13,cx+6,bottom-13),fill=LIGHT)
    p.line((cx-7,bottom-1,cx+6,bottom-1),fill=LIGHT)
    dx=1 if right else -1
    for u in (-4,1):
        for offset,c in ((1,DARK),(0,"#ffebad")):
            p.line([(cx+dx*(u+t),bottom-8+v+offset) for t,v in
                    [(-1,-3),(2,0),(-1,3)]],fill=c,width=2)


def aisle_light(p,x,y):
    p.rectangle((x-3,y-4,x+3,y+7),fill=WOOD,outline=DARK)
    p.rectangle((x-4,y-3,x+4,y+2),fill=LIGHT,outline=DARK)
    p.rectangle((x-2,y-2,x+2,y+1),fill="#ffea9a")
    p.line((x-1,y-2,x-1,y+1),fill="#fffccc")
    p.line((x-1,y+5,x+1,y+5),fill=LIGHT)


def rug(pic, box, level):
    body,edge,inner,fleck = PALETTES[level]
    x, y, r, b = box
    p = ImageDraw.Draw(pic)
    p.rectangle((x + 1, y + 2, r + 1, b + 2), fill="#9b816c")
    p.rectangle(box, fill=body, outline=edge)
    p.rectangle((x + 1, y + 1, r - 1, b - 1), outline="#baa984")
    p.rectangle((x + 3, y + 3, r - 3, b - 3), outline="#c6b892")
    p.rectangle((x + 5, y + 5, r - 5, b - 5), outline=inner)
    # Low-contrast running stitches in the weave and a border motif scaled
    # to a footprint. The reading rugs extend *under* the groups of desks.
    for cy in range(y + 8, b - 6, 6):
        for cx in range(x + 8 + (cy % 4), r - 7, 7):
            p.line((cx, cy, cx + 1, cy), fill=fleck)
    for cx in range(x + 9, r - 5, 12):
        for cy in (y + 3, b - 3):
            p.line((cx - 2, cy, cx, cy - 1, cx + 2, cy), fill="#e0cfa5")
    for cy in range(y + 10, b - 6, 13):
        for cx in (x + 3, r - 3):
            p.point((cx, cy), fill="#eadbb3")


def background(level, doc):
    back = 48 if level < 3 else 32
    pic = Image.new("RGBA", (352, 200))
    p = ImageDraw.Draw(pic)
    p.rectangle((13, back - 28, 338, 198), fill="#514a49")
    # Real bedroom plank joints, set in the library's warm oak ramp. Stagger
    # the seams over multiple tiles instead of restarting the grid at each door.
    raw = donor("littleroot_west_home_2f", (48, 48, 64, 64))
    colors = sorted((v for _, v in raw.getcolors()), key=lambda rgb: sum(rgb[:3]))
    ramp = ("#a38366", "#b59975", "#bfa17c", "#c8ab84", "#ceb18b")
    recolor = {
        v: ramp[round(i * (len(ramp) - 1) / max(1, len(colors) - 1))]
        for i, v in enumerate(colors)
    }
    chip = Image.new("RGB", raw.size)

    chip.putdata([ImageColor.getrgb(recolor[c]) for c in raw.getdata()])
    for row, yy in enumerate(range(back, 192, 16)):
        for col, xx in enumerate(range(16, 336, 16)):
            pic.paste(
                chip.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if (row + col // 3) % 2
                else chip,
                (xx, yy),
            )
    # Fit the plank-end grain to the boards instead of a broad ruled floor.
    for row, y in enumerate(range(back + 1, 190, 8)):
        for x in range(20 + ((row * 19) % 43), 333, 48):
            p.line((x, y, x, y + 5), fill="#af8b64")
            p.point((x + 1, y + 1), fill="#d1ae81")
    top = back - 27
    p.rectangle((13, top, 338, back + 12), fill="#cdd0b7", outline=EDGE)
    p.rectangle((15, top + 1, 336, top + 3), fill="#786a60")
    p.line((15, top + 4, 336, top + 4), fill="#e5dfc6")
    for x in range(16, 336, 8):
        p.line((x, top + 6, x, back + 4), fill="#c1c6ad")
        for y in range(top + 7, back, 7):
            p.point((x + 2, y), fill="#d4d6bc")
    p.rectangle((14, back + 4, 337, back + 12), fill="#a38a69")
    p.line((15, back + 4, 336, back + 4), fill=LIGHT)
    for x in range(21, 330, 16):
        p.rectangle((x, back + 7, x + 12, back + 10), outline="#957d60")
    window = donor("em_rustboro_city_pokemon_school", (14, 13, 50, 39))
    for x in (39, 186, 277) if level < 3 else (38, 209, 281):
        pic.alpha_composite(window, (x, top + 5))
    for x in (14, 335):
        p.rectangle((x, top + 2, x + 2, 191), fill="#978268")
    if level == 1:
        # Entry and returns desk. The attendant stands *inside* the native U.
        rug(pic, (163, 110, 204, 191), level)
        reception(pic)
    else:
        rug(pic, (97, 110, 160, 174) if level == 2 else (32, 110, 213, 180), level)
    for x in ((99,240) if level<3 else (82,260)):
        aisle_light(p,x,top+14)
    floor_mark(p, 177 if level<3 else 141,top+14,level)
    for warp in doc["warps"]:
        if warp["trigger"] in ("left", "right"):
            stairs(pic, warp["at"], warp["trigger"] == "right",level)
    p.line((14, 191, 337, 191), fill="#a08462")
    p.rectangle((14, 192, 337, 197), fill="#867360")
    p.line((14, 193, 337, 193), fill="#aa9273")
    p.line((14, 197, 337, 197), fill=DARK)
    if level == 1:
        p.rectangle((175, 190, 192, 197), fill="#beaa89")
        p.line((175, 193, 192, 193), fill="#e4d4ad")
        for y in (176,181):
            p.line((179,y,184,y+3,189,y),fill="#f2d593",width=2)
    return pic


def dress_library(doc):
    level = FLOORS.index(doc["id"]) + 1
    ART.mkdir(parents=True, exist_ok=True)
    art = doc["hoenn_art"]
    picture = background(level, doc)

    art["camera_bounds"] = [10, 19 if level < 3 else 5, 342, 204]
    # Collision from the adjacent, unused floor extended into the
    # margin. It must never be chosen as a walkable landing on restore.
    for y,row in enumerate(doc["physics"]["collision"]):
        for x in range(len(row)):
            if x > 20 or y >= 12:
                row[x] = 1
    props = []
    # Stacks align with both faces of every original readable shelf; keep the
    # source BG events, script flags, stairs and receptionist untouched.
    wall, islands = {
        1: ([(1, 6, 4), (15, 20, 4)], [(1, 4, 9)]),
        2: ([(1, 2, 4), (15, 20, 4)], [(1, 4, 9), (13, 20, 9)]),
        3: ([(9, 12, 3), (17, 20, 3)], [(15, 20, 9)]),
    }[level]
    for deep, rows in ((False, wall), (True, islands)):
        for left, right, y in rows:
            width = (right - left + 1) * 16
            img = casework(width, deep)
            # Ambient shadow under each stack ends before the next walking tile.
            pen = ImageDraw.Draw(picture)
            pen.rectangle((left*16+2,(y+1)*16-2,(right+1)*16-3,(y+1)*16+1),fill="#967c64")
            uri = write_png(f"case_{width}_{'island' if deep else 'wall'}", img)
            props.append([uri, left, y, [8, img.height]])
    reading_tables = {1: (), 2: (7,), 3: (3, 7, 11)}
    for x in reading_tables[level]:
        img = reading_table()
        props.append([write_png("reading_table", img), x, 9, [8, img.height]])
    if level == 1:
        props.append(["plant_indoor", 20, 11])
    if level == 3:
        props.append(["plant_indoor", 1, 3])
    # The upper floors' wall plaques are also readable BG events.
    for obj in doc["objects"]:
        if obj.get("source_script", "").endswith("BgSign"):
            x, y = obj["at"]
            p = ImageDraw.Draw(picture)
            timber(p, (x * 16 + 1, y * 16 + 3, x * 16 + 14, y * 16 + 12))
            p.rectangle((x * 16 + 3, y * 16 + 5, x * 16 + 12, y * 16 + 10), fill=PAPER)
            p.line((x * 16 + 5, y * 16 + 7, x * 16 + 10, y * 16 + 7), fill="#98876d")
    art["scene"] = [write_png("floor_" + str(level), picture), 0, 0]
    art["p"] = sorted(props, key=lambda p: (p[2], p[1]))


def rebuild():
    """Rebuild only the architecture from local hand-painted pieces and art."""
    import json
    from platinum_layout import OUT, write
    from platinum_canalave_library import facade

    for mid in FLOORS:
        filename=OUT/"maps"/(mid+".json")
        doc=json.loads(filename.read_bytes())
        dress_library(doc)
        write(filename,doc)
    filename=OUT/"maps"/"sinnoh_canalave.json"
    doc=json.loads(filename.read_bytes())
    entry,=[row for row in doc["hoenn_art"]["p"] if row[1:3]==[5,15]]
    building=facade()
    entry[0]=write_png("quayside",building)
    entry[3]=[building.width//2,building.height+17]
    write(filename,doc)


if __name__=="__main__":
    rebuild()
