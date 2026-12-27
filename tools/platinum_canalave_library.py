"""Five-tile Canalave Library and the two paved quays of Platinum's C02 map."""
import base64
import json
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from platinum_layout import ROOT


def facade():
    """A copper-roofed reading hall on the west quay. The book over the
    entrance is visible from the drawbridge even when the roof is off screen.
    The five-cell footprint and lower centre line are the physical frontage.
    """
    pic = Image.new("RGBA", (80, 97))
    p = ImageDraw.Draw(pic)
    edge, ink, shade = "#3c4958", "#655e59", "#988672"
    stone, trim, ivory = "#d0b999", "#e7d7b4", "#fff0c6"
    deep, copper, sun = "#315d6a", "#3f838a", "#83b9b0"
    gold, brass = "#f2cf79", "#b98247"
    box, line = p.rectangle, p.line

    # A recessed masonry wall and two projected book stacks.
    box((4,31,75,93), fill=shade, outline=edge)
    box((6,34,72,89), fill=stone)
    for y in range(42,90,6):
        line((6,y,72,y),fill="#c1a988")
        for x in range(7+(y//6%2)*6,72,12):
            line((x,y+1,x,y+5),fill="#c1a988")
    for y in (36,60,89):
        box((3,y,75,y+3),fill=shade,outline=ink)
        line((4,y,74,y),fill=trim)
    for x in (5,24,49,68):
        box((x,35,x+6,89),fill=shade,outline=ink)
        box((x+1,37,x+4,88),fill=trim)
        line((x+1,37,x+1,87),fill=ivory)
        for y in (38,44,50,56,62,68,74,80,86):
            line((x+1,y,x+4,y),fill=stone)
        for y in (37,60,86):
            box((x-1,y,x+7,y+3), fill=stone, outline=ink)
            line((x,y+1,x+6,y+1),fill=trim)

    # Slate undercut below a ridged hipped roof. Short seams, no vertical stripes.
    for x in (9,63):
        box((x,3,x+7,25),fill=stone,outline=edge)
        box((x-1,2,x+8,6),fill=shade,outline=edge)
        line((x,3,x+7,3),fill=trim)
        line((x+1,8,x+1,23),fill=ivory)
    p.polygon([(0,31),(13,8),(66,8),(79,31),(79,37),(0,37)],fill=edge)
    for y in range(10,32):
        offset=2+int((31-y)*0.58)
        base=["#5f9d9f","#529496","#43848b","#3a757f"][min(3,(y-10)//6)]
        line((offset,y,79-offset,y),fill=base if (y-10)%6 else sun)
        if (y-10)%6 not in (0,5):
            for x in range(9+(y//6%2)*6,78,12):
                if offset+2<=x<77-offset:
                    p.point((x,y),fill=copper)
        p.point((offset,y),fill=sun)
        p.point((78-offset,y),fill=deep)
    for y,c in ((31,deep),(32,sun),(33,copper),(34,deep),(36,trim)):
        line((1,y,78,y),fill=c)
    for x in range(4,78,5):
        line((x,36,x,38),fill=shade)

    def casement(cx,cy):
        # Arched windows divided by the balcony moulding, lit from the west.
        for r,c in ((6,ink),(5,trim),(4,edge)):
            p.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
            box((cx-r,cy,cx+r,cy+10),fill=c)
        box((cx-3,cy-1,cx+3,cy+9),fill="#5b7b8e")
        box((cx-2,cy-3,cx+2,cy+5),fill="#7ea4b0")
        line((cx-3,cy+2,cx+1,cy-2),fill="#bde1d3",width=2)
        line((cx-2,cy+7,cx+3,cy+2),fill="#98bfc4")
        line((cx,cy-3,cx,cy+9),fill=edge)
        line((cx-3,cy+2,cx+3,cy+2),fill=deep)
        box((cx-7,cy+11,cx+7,cy+13), fill=shade,outline=ink)
        line((cx-6,cy+11,cx+6,cy+11),fill=ivory)
    for cx in (17,61):
        casement(cx,46)
        casement(cx,71)
    box((28,34,51,89),fill=stone,outline=ink)
    # The stairs tower stands out against the recessed stacks.
    p.polygon([(23,33),(39,16),(40,16),(56,33),(56,38),(23,38)],fill=edge)
    p.polygon([(26,34),(39,20),(40,20),(53,34)],fill=trim)
    line((22,35,39,17,40,17,57,35),fill=deep,width=3)
    line((22,33,39,15,40,15,57,33),fill=sun)
    for x in (30,46):
        box((x,38,x+3,66),fill=trim,outline=shade)
    for r,c in ((6,ink),(5,gold),(4,deep),(3,"#86b5be")):
        p.ellipse((39-r,30-r,40+r,31+r),fill=c)
    line((40,28,40,34),fill=deep)
    line((36,31,43,31),fill=deep)
    casement(39,44)

    # Deep entrance, book sign over the portico and two amber wall lamps.
    box((28,67,51,94),fill=ink,outline=edge)
    box((31,70,48,93),fill="#614840",outline=edge)
    for x in (32,40):
        box((x,72,x+6,91),fill="#995e48")
        box((x+1,73,x+5,83),fill="#62828c",outline=ink)
        line((x+2,76,x+4,74),fill="#c2dfd8")
        line((x+1,86,x+5,86),fill=brass)
    for x in (37,42):
        line((x,83,x,85),fill=gold)
    for x in (25,50):
        box((x,69,x+4,92),fill=stone,outline=ink)
        line((x+1,70,x+1,91),fill=ivory)
        box((x-1,73,x+5,80),fill=brass,outline=edge)
        box((x+1,74,x+3,78),fill=gold)
        line((x+1,75,x+1,78),fill=ivory)
        box((x-1,89,x+5,93),fill=shade,outline=ink)
        line((x,90,x+4,90),fill=trim)
    p.polygon([(19,65),(26,57),(53,57),(60,65),(60,70),(19,70)],fill=edge)
    p.polygon([(21,65),(27,59),(52,59),(58,65)],fill=copper)
    line((20,66,59,66),fill=sun)
    line((20,68,59,68),fill=deep)
    box((29,55,50,69),fill=deep,outline=edge)
    box((30,56,49,68),outline=brass)
    from platinum_library_furniture import open_book
    open_book(p,33,60)
    line((39,66,39,68),fill="#bd5646")
    for y,c in enumerate((edge,stone,trim,shade,edge),92):
        line((30, y,49, y),fill=c)
    # Deep eaves above a narrow plot. An inset row of five tall lit panes
    # separates the clock floor and the street door. The cornices project
    # over the side paths but the foot of the building stays five tiles.
    face = Image.new("RGBA", (92, 125))
    face.alpha_composite(pic.crop((0, 0, 80, 61)), (6, 0))
    face.alpha_composite(pic.crop((0, 50, 80, 97)), (6, 78))
    p = ImageDraw.Draw(face)
    box, line = p.rectangle, p.line
    box((9,60,82,84), fill=edge)
    box((11,60,80,83), fill="#b38a68")
    box((12,62,79,80), fill=deep)
    for x in (14,27,40,53,66):
        box((x-1,62,x+12,80),fill=ink,outline=edge)
        box((x,63,x+11,79), fill="#577384")
        box((x,64,x+11,70), fill="#77a5b0")
        for dx in (0,6):
            line((x+dx,69,x+dx+4,65),fill="#b1dfd9",width=2)
            line((x+dx,75,x+dx+3,72),fill="#87b5b8")
        line((x+5,64,x+5,78),fill=deep,width=2)
        line((x,71,x+11,71),fill=ink)
        box((x+11,62,x+13,80),fill=ink)
        line((x+12,63,x+12,79),fill=ivory)
    for x in (9,78):
        box((x,60,x+4,83),fill=ink,outline=edge)
        box((x+1,60,x+3,80),fill=stone)
        line((x+1,62,x+1,79),fill=ivory)
    for y in (57,79):
        box((6,y,85,y+5),fill=edge)
        for dy,colour in enumerate((trim,ivory,stone,shade)):
            line((7,y+dy+1,84,y+dy+1),fill=colour)
        for x in range(10,85,7):
            line((x,y+3,x+2,y+3),fill=brass)
    # Chamfered copper roof caps over the ends of the stacks.
    for flip in (False,True):
        x = 10 if not flip else 81
        v = -1 if flip else 1
        p.polygon([(x+10*v,9),(x-9*v,30),(x-9*v,37),(x+5*v,37),(x+10*v,23)],
                  fill=deep,outline=edge)
        for y in range(15,34,5):
            e=x+10*v-((y-9)*19//21)*v
            line((x+9*v,y,e,y),fill=sun)
            line((x+9*v,y+1,e,y+1),fill=copper)
        line((x+10*v,9,x-9*v,30),fill=edge,width=2)
        line((x+10*v,10,x-8*v,31),fill=sun)
        line((x+5*v,36,x-8*v,36),fill=ivory)
        box((x-3,38,x+3,56),fill=shade,outline=edge)
        box((x-2,39,x+1,55),fill=trim)
        line((x-2,40,x-2,54),fill=ivory)
        for y in (40,54,85):
            box((x-4,y,x+4,y+3),fill=stone,outline=ink)
            line((x-3,y+1,x+3,y+1),fill=ivory)
        # Narrow baskets of cascading foliage under the lower windows.
        cx = x + v*13
        box((cx-7,107,cx+7,114),fill=ink,outline=edge)
        line((cx-6,112,cx+6,112),fill=brass)
        for offset,h in [(-5,0),(-1,2),(3,1),(6,0)]:
            a = cx+offset
            p.ellipse((a-3,106-h,a+2,110),fill="#316863")
            line((a-2,107-h,a+1,107-h),fill="#79ae62",width=2)
            p.point((a,106-h),fill="#ffb172" if h else ivory)
    # Recessed portico with an enamel emblem on top of the cornice.
    box((34,82,57,98), fill=deep,outline=edge)
    box((35,83,56,97),outline=brass)
    open_book(p,39,87)
    line((45,94,45,96),fill="#d35845")
    return face


def harbour_house(original):
    # Retain the tiled central doorway, inset facade and adjacent window of
    # Platinum C2_H01A. Its old plain-blue roof lost the source lighting.
    rgba = np.array(original)
    rgb = rgba[:, :, :3]
    y, x = np.indices(rgba.shape[:2])
    visible = rgba[:, :, 3] > 128
    roof = visible & (y < 51) & (rgb[:, :, 2].astype(int) > rgb[:, :, 0].astype(int)+35)
    with Image.open(ROOT / "assets/emerald/field/home_blue.png") as home:
        shingles = np.asarray(home.convert("L").crop((7,12,23,28)), dtype=int)
    value = shingles[y%16, x%16]
    value = (value-shingles.mean())*.40 + np.select([y < 5, y < 23, y < 36], [8,4,0], default=-7)
    rgb[roof] = np.asarray((83,112,149)) + value[roof, None].astype(int)
    eave = roof & ~ndimage.binary_erosion(roof)
    rgb[eave] = (60,84,111)
    glass = (x > 40) & (y > 56) & (y < 73) & visible & (rgb[:,:,2] > 196)
    rgb[glass] = np.array((129,162,176)) + ((x[glass]+y[glass])%9==0)[:,None] * 35
    return Image.fromarray(rgba)


def quays(bg):
    # The original road and land shaders share a compound cross-in-square
    # motif. Recover their two surface masks before the town is indexed so
    # planters, pier timbers, retaining walls and the actual shore survive.
    pixels = np.array(bg)
    rgb = pixels[:, :, :3]
    def matches(colors):
        mask = np.zeros(rgb.shape[:2], dtype=bool)
        for color in colors:
            mask |= np.all(rgb == color, axis=2)
        return mask

    street = matches([(165,198,189), (148,189,173), (140,173,165), (132,165,148)])
    court = matches([(206,222,206), (198,214,189), (181,206,181), (181,198,173)])
    water = matches([(41,115,231), (33,107,214), (99,165,255), (74,148,247)])
    y, x = np.indices(street.shape)
    # Use the actual Slateport water and granite setts, resolved through GBA
    # map coordinates so rearranging the baked tile atlas cannot change the art.
    map_data = json.loads((ROOT / "content/hoenn_native/maps/hoenn_slateport.json").read_bytes())
    width, height = map_data["size"]
    ids = np.frombuffer(zlib.decompress(base64.b64decode(map_data["hoenn_art"]["t"])),
                        dtype="<u2").reshape(height, width)
    def slateport(x, y):
        tile = int(ids[y, x])
        if tile >= 49152:
            tile -= 49152
            tx, ty = tile % 8 * 128, tile // 8 * 16
            name = "water"
        else:
            tx, ty = tile % 64 * 16, tile // 64 * 16
            name = "tiles"
        with Image.open(ROOT / f"assets/hoenn_native/{name}.png") as sheet:
            return np.asarray(sheet.crop((tx, ty, tx+16, ty+16)).convert("L"), dtype=int)
    # Retain the original streets connecting all entrances. Reduce the width
    # of the dark paving at the library into a single approach from the bridge.
    frontage = (x >= 14) & (x < 158) & (y >= 173) & (y < 309)
    aisle = (x >= 72) & (x < 105) & (y >= 224)
    all_paving = street | court
    # The tiny crenellations in the old border came from the flower motif in
    # its texels. Follow the centres of the native surfaces to a clean curb.
    road = ndimage.gaussian_filter(street.astype(float), 3.5) >= 0.46
    road = all_paving & road & (~frontage | aisle)
    pavement = all_paving & ~road
    # Long limestone flags on the civic court; the streets use Slateport's
    # smaller granite setts with the colours of Canalave's waterfront.
    width, height = 19, 10
    row = y // height
    offset = (x + width // 2 * (row % 2)) % width
    block = (x + width // 2 * (row % 2)) // width
    tone = ((block * 17 + row * 23 + (row // 3) * 5) % 5) - 2
    rgb[pavement] = (np.array((198,202,186)) + 2 * tone[pavement, None])
    rgb[pavement & ((y % height == 0) | (offset == 0))] = (181,187,173)
    rgb[pavement & (y % height == 1) & (offset > 1) & (offset < width - 3)] = (205,208,191)
    cobble = slateport(12,14)
    grain = (cobble - cobble.mean()) * .40
    rgb[road] = (np.array((166,184,177)) + grain[y[road] % 16, x[road] % 16, None])
    boundary = pavement & ndimage.binary_dilation(road)
    rgb[boundary] = (149,163,154)
    rgb[pavement & ndimage.binary_dilation(boundary) & ~boundary] = (212,212,192)

    # Fountain plinth, the landing under the doors, and waterside wear.
    fountain = ((x-32)/21.0)**2 + ((y-274)/15.0)**2
    rgb[all_paving & (fountain < 1.08) & (fountain > .89)] = (157,170,161)
    rgb[all_paving & (fountain < .89) & (fountain > .76)] = (216,216,194)
    landing = all_paving & (abs(x-88) <= 18) & (y >= 236) & (y < 243)
    rgb[landing] = (195,195,175)
    rgb[landing & ((x-71)%12 == 0)] = (177,182,166)
    rgb[landing & (y == 241)] = (215,213,190)
    rgb[landing & (y == 242)] = (163,172,158)

    sea = slateport(38,1)
    swell = (sea - sea.mean()) * .39
    distance = ndimage.distance_transform_edt(water)
    shore = np.clip(1-distance/15, 0, 1)
    sea_level = (swell[y%16, x%16] + shore * 11).astype(int)
    rgb[water] = np.array((80,146,180)) + sea_level[water, None]
    # Occasional short broken crests over the softer native wave forms.
    for row in range(bg.height // 12):
        for col in range(bg.width // 29):
            px = 29*col + (row*11 + 7*col*col) % 24
            py = 12*row + (row*7 + col*3) % 9
            for dy, dx, span, color in [(0,0,3,(115,174,195)), (1,3,4,(109,167,191))]:
                sy, sx = py+dy, px+dx
                crest = rgb[sy, sx:sx+span]
                crest[water[sy, sx:sx+span]] = color
    return Image.fromarray(pixels)


def bridge_layers(parts):
    # C2_S03A/B each contain their rolling deck, railings, cables and tower.
    # The horizontal floor faces are below the player's feet. Sort the far
    # rail against its own waterline, independent of the two near-side towers.
    layers = {"deck": [], "rear": [], "front": []}
    for material, xyz, uv, indices, texture in parts:
        tris = indices.reshape(-1, 3)
        points = xyz[tris]
        deck = points[:, :, 1].max(axis=1) <= .01
        rear = ~deck & (points[:, :, 2].max(axis=1) < 0)
        for key, keep in (("deck", deck), ("rear", rear), ("front", ~deck & ~rear)):
            if not keep.any():
                continue
            used, index = np.unique(tris[keep].ravel(), return_inverse=True)
            layers[key].append((material, xyz[used], uv[used],
                                np.ascontiguousarray(index, dtype="uint32"), texture))
    return layers
