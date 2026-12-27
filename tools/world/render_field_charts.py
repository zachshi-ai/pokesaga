"""Pixel charts for the game's own walking directory.

Coordinates are percentages on the 308×217 player display. Coastlines are traced
independently of the route overlay: zoom, pan and selected steps stay live.
"""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
W, H = 308, 217
SIZE = (W, H)
Y, X = np.mgrid[:H, :W]
SX, SY = X*100/W, Y*100/H
AXIS = np.array([W, H])/100


def pos(a, b):
    return round(a*W/100), round(b*H/100)


def coords(word):
    return [pos(*map(float, v.split(","))) for v in word.split()]


def palette(series):
    return [tuple(bytes.fromhex(word)) for word in series.split()]


def noise(rng, width):
    raw = (rng.uniform(0, 255, (round(width*H/W), width))).astype("uint8")
    return np.asarray(Image.fromarray(raw).resize(SIZE, Image.Resampling.BICUBIC))/127.5-1


def mask(shapes, ponds=(), rivers=()):
    img = Image.new("L", SIZE)
    ctx = ImageDraw.Draw(img)
    for poly in shapes:
        ctx.polygon(coords(poly), fill=255)
    for x, y, dx, dy in ponds:
        ctx.ellipse([pos(x-dx, y-dy), pos(x+dx, y+dy)], fill=0)
    for way, width in rivers:
        ctx.line(coords(way), fill=0, width=width, joint="curve")
    return img


def relief(areas, hills, groves, water=(), streams=(), *, seed, snow=None, sand=None, warm=False):
    rng = np.random.default_rng(seed)
    land = mask(areas, water, streams)
    mix = noise(rng, 17)
    small = noise(rng, 54)
    ridge = noise(rng, 109)
    fade = np.asarray(land.filter(ImageFilter.GaussianBlur(2.5)))/255
    edge = fade + (mix*.09 + small*.16 + ridge*.06)*np.minimum(1, fade*7)
    height = np.zeros_like(edge)
    woodland = np.zeros_like(edge)
    for x, y, rx, ry, amount in hills:
        level = 1 - np.hypot((SX-x)/rx, (SY-y)/ry)
        height = np.maximum(height, level*amount)
    height += mix*.07+small*.065+ridge*.05
    for x, y, rx, ry in groves:
        woodland = np.maximum(woodland, 1 - np.hypot((SX-x)/rx, (SY-y)/ry))
    woodland += small*.19 + ridge*.14
    sea = "3389ac 4fabc0 8ccfc9 e3ebb9" if warm else "437da4 549bb9 85c4cc d3e5cc"
    lookup = palette(sea+" b4d487 a4cb79 88bb71 68a56b 508f67 3d7f60 347361"+
                     " a1af76 bca878 debe82 f2d89f d9eded aff0ec"+
                     " 94aaa8 c9dbd1 e6ede4 fcf2da d0ac79 e7c68a 669dad")
    tone = np.zeros((H, W), dtype=np.uint8)
    tone[edge>.08] = 1
    tone[edge>.24] = 2
    tone[edge>.40] = 3
    ground = edge>.52
    level = np.clip((mix*1.05+small*.60+ridge*.45+1.3).astype(int), 0, 2)
    tone[ground] = (level+4)[ground]
    for i, v in enumerate([.18, .34, .53, .76]):
        tone[ground & (woodland>v)] = 7+i
    for i, v in enumerate([.21, .36, .53, .69, .9]):
        tone[ground & (height>v)] = 11+i
    if snow:
        x, y, dx, dy = snow
        cold = 1-np.hypot((SX-x)/dx, (SY-y)/dy) + mix*.075 + small*.055
        for i, v in enumerate([.05, .18, .37, .64]):
            tone[ground & (cold+(height*.38)>v) & (cold>-.1)] = 17+i
    if sand:
        for x, y, dx, dy in sand:
            dunes = 1-np.hypot((SX-x)/dx, (SY-y)/dy)+mix*.095+small*.093
            tone[ground & (dunes>.03)] = 21
            tone[ground & (dunes>.19)] = 22
    out = np.array(lookup, dtype=np.uint8)[tone]
    light = (Y % 11 == 0) & (edge<.05) & (small>.05)
    out[light] = np.array(lookup[1])
    image = Image.fromarray(out)
    ctx = ImageDraw.Draw(image)
    rng = random.Random(seed)
    for _ in range(1200):
        x, y = rng.randrange(4, W-4), rng.randrange(6, H-5)
        v = tone[y, x]
        if v in (0, 1) and rng.random()<.21:
            ctx.line((x-2, y, x+1, y), lookup[v+1])
            ctx.point((x+2, y-1), lookup[v+1])
        if v in (8, 9, 10) and rng.random()<.85:
            ctx.polygon([(x, y-3), (x-2, y+1), (x+2, y+1)], fill="#286653")
            ctx.line((x-1, y-1, x, y-3), fill="#84bd75")
        if v == 22 and rng.random()<.38:
            ctx.line([(x-2, y+1), (x, y), (x+2, y+1)], fill="#f8de9b")
    return image


def mountain(image, x, y, w, cold=False, volcano=False):
    u, v = pos(x, y)
    ctx = ImageDraw.Draw(image)
    light, dark, cap = ("#e7efe5", "#83a5a6", "#fff9e6") if cold else ("#d5bb80", "#9b8366", "#ffe3a5")
    ctx.polygon([(u-w, v), (u, v-w-1), (u+w, v)], fill=dark)
    ctx.polygon([(u-w, v), (u, v-w-1), (u-1, v-2)], fill=light)
    ctx.polygon([(u-3, v-w+3), (u, v-w-1), (u+3, v-w+3), (u, v-w+2)], fill=cap)
    if volcano:
        ctx.ellipse((u-3, v-w-2, u+4, v-w+1), fill="#773e42")
        ctx.line((u-2, v-w-1, u+1, v-w-1), fill="#fa8655")


def save(key, image):
    image.convert("RGB").save(ROOT / "assets/atlas" / (key+".webp"), lossless=True, method=6)


def mountain_province():
    mainland = [
        "3,77 5,65 14,68 17,55 20,42 28,38 27,31 30,25 23,18 23,11 33,4 42,4 50,8 47,20 43,27 47,38 55,37 56,43 66,43 74,46 81,52 84,62 96,72 95,81 84,83 82,80 71,89 65,90 62,88 56,90 51,92 46,87 43,89 36,83 29,86 23,88 20,87 16,94 9,92",
        "26,96 27,92 37,88 41,93 38,97 32,97",
        "62,35 61,29 67,22 72,23 73,16 78,10 82,14 82,22 87,24 85,30 90,36 87,44 83,45 78,40 78,34 71,32 71,41 65,40",
        "85,52 84,45 89,43 96,43 97,52 92,53 91,59 86,58",
        "92,12 91,9 94,6 97,9 96,14 93,14",
        "9,46 11,40 18,39 17,47 14,51 10,50",
        "5,22 4,17 9,14 10,17 7,20 10,22",
        "15,15 20,17 21,24 15,23 18,19",
    ]
    hills = [(41, 53, 9, 40, 1.15), (38, 69, 8, 22, .87), (34, 80, 9, 10, .74),
             (76, 18, 9, 15, .93), (68, 32, 9, 16, .74), (72, 57, 14, 13, .8),
             (40, 12, 20, 27, .9), (48, 42, 11, 12, .72), (87, 49, 10, 13, .84), (14, 45, 6, 14, .88)]
    image = relief(mainland, hills, [(27, 51, 9, 17), (65, 70, 12, 14), (57, 52, 8, 17),
                    (9, 81, 12, 15), (78, 65, 5, 12), (47, 83, 12, 7)],
                    [(9, 79, 3.5, 3.3), (28, 13, 4.4, 3.7), (68, 70, 4.4, 5.1), (79, 64, 2.7, 2.4)],
                    [("7,60 8,73 7,77 4,84", 3), ("25,53 24,63 30,66 29,70 25,71 18,72 1,74", 4),
                     ("58,73 60,78 66,79 65,82 63,94", 3), ("70,19 73,28 79,26 93,26", 3)], seed=211,
                    snow=(33, 14, 19, 25), sand=[(82, 32, 4, 10)])
    for x, y, w in [(36, 14, 9), (38, 20, 10), (40, 32, 9), (42, 40, 10), (41, 47, 10),
                    (42, 54, 12), (41, 61, 10), (40, 65, 7), (36, 80, 6), (78, 19, 11), (82, 24, 8)]:
        mountain(image, x, y, w, y<48 and x<68 or y==54, x==78)
    save("sinnoh", image)


def river_delta(later):
    masses = [
        "4,16 7,11 16,12 22,6 35,10 42,3 55,9 64,0 79,2 94,8 99,15 96,21 89,25 97,39 91,40 88,45 85,50 89,56 85,70 93,68 96,73 91,76 85,75 85,84 82,100 77,96 77,81 73,74 59,74 56,69 60,60 59,54 57,59 57,70 53,74 53,82 47,84 44,77 37,68 39,61 40,56 37,54 34,63 27,64 19,61 12,48 16,42 12,32 7,32",
        "5,24 12,28 5,33 3,32", "63,92 61,87 66,81 69,86 69,94", "38,94 39,89 43,90 44,95",
    ]
    # The western shore exists during both chapters, but the port and
    # mountain pass are developed only on the second chart.
    if later:
        masses += ["7,98 3,82 9,75 15,79 22,68 33,65 36,70 35,85 31,88 23,84 19,95 15,91 10,98",
                   "71,37 70,30 78,24 85,33 87,41 79,43"]
    hills = [(26, 33, 14, 24, .9), (33, 28, 16, 22, .82), (45, 16, 11, 15, .74),
             (63, 10, 14, 14, .97), (79, 37, 17, 13, .97), (83, 12, 16, 11, .85),
             (13, 90, 19, 16, .82), (24, 52, 12, 8, .59), (75, 19, 11, 9, .8)]
    rivers = [("42,7 42,20 48,26 45,35 40,47 35,51 36,62 39,70 41,83", 9),
              ("65,18 66,27 65,33 61,41 63,52 59,57 58,63 57,71 54,75", 8),
              ("14,28 18,24 23,26 20,33 24,38 21,47 28,51 35,51 38,56", 3),
              ("75,4 79,10 74,17 61,19 48,22 38,19 31,18", 3),
              ("64,57 70,55 74,57 78,69 84,65 90,64", 3)]
    image = relief(masses, hills, [(74, 52, 10, 14), (81, 59, 8, 16), (62, 67, 8, 9),
                    (20, 44, 6, 16), (33, 18, 12, 8), (55, 39, 18, 19), (85, 21, 14, 10),
                    (22, 80, 9, 10), (81, 84, 6, 14)], [(47, 37, 4, 6), (86, 15, 3, 3)], rivers,
                    seed=241, sand=[(46, 67, 9, 9)], snow=(64, 7, 10, 10))
    for x, y, w in [(62, 10, 10), (68, 12, 8), (32, 24, 10), (23, 39, 7),
                    (26, 35, 9), (30, 28, 8), (78, 39, 9), (81, 36, 9), (85, 38, 6)]:
        mountain(image, x, y, w, y<27)
    ctx = ImageDraw.Draw(image)
    # Small outlines of wharves, parallel runways and stadium tiers.
    for x, y in [(51, 79), (48, 80), (47, 77), (52, 76)] + ([(32, 78), (30, 79)] if later else []):
        a, b = pos(x, y)
        ctx.line((a, b, a, b+12), fill="#755f50", width=3)
        ctx.line((a, b, a, b+11), fill="#ead198")
    for x, y in [(17, 30)]+([(74, 36)] if later else []):
        a, b = pos(x, y)
        ctx.line((a-4, b+5, a+4, b-5), fill="#657d79", width=3)
        ctx.line((a-4, b+5, a+4, b-5), fill="#d9e0c9", width=1)
    for x, y in [(48, 52), (52, 52)]:
        a, b = pos(x, y)
        ctx.rounded_rectangle((a-4, b-3, a+4, b+3), radius=3, fill="#95b476", outline="#e0ecbd")
    save("unova_b2" if later else "unova", image)


def archipelago():
    islands = [
        "3,14 6,6 13,4 18,1 28,2 34,5 37,17 33,20 40,27 42,38 36,41 31,35 25,37 19,42 14,37 8,35 6,26 9,22",
        "47,78 52,72 53,61 58,55 52,48 55,42 61,40 61,33 65,34 68,44 77,49 72,54 76,61 70,63 75,75 67,74 63,80 58,86 50,90",
        "62,18 66,5 73,7 79,11 84,16 83,20 90,21 88,26 95,29 90,38 83,41 78,42 79,45 73,41 69,35 70,31 65,28 67,24 61,23",
        "10,76 15,71 21,65 21,60 28,53 34,58 40,61 38,70 39,78 34,82 35,91 30,90 26,88 22,85 15,92 11,82",
        "2,84 6,81 7,86 3,88", "46,63 48,59 50,60 51,65", "44,40 48,40 49,51 44,51",
    ]
    image = relief(islands, [(22, 14, 14, 17, .77), (34, 30, 10, 10, .74),
                    (72, 52, 9, 14, .93), (65, 62, 11, 17, .7), (72, 28, 10, 16, .84),
                    (86, 34, 9, 12, .75), (25, 73, 12, 14, .84), (31, 60, 12, 9, .82)],
                    [(28, 11, 7, 14), (13, 11, 7, 10), (60, 45, 8, 15), (62, 77, 14, 10),
                     (31, 80, 10, 11), (77, 19, 13, 18), (22, 74, 10, 16)],
                    [(82, 26, 3, 4), (57, 45, 3, 4), (27, 67, 3, 2), (27, 20, 3, 4)],
                    [("31,65 23,67 29,71 25,80 16,86", 3), ("65,58 60,63 54,60", 2)],
                    seed=113, warm=True, sand=[(81, 33, 6, 6), (27, 75, 8, 8)])
    for x, y in [(73, 31), (72, 54), (22, 16), (26, 76)]:
        mountain(image, x, y, 11, x==73, x==72)
    ctx = ImageDraw.Draw(image)
    a, b = pos(46, 45)
    ctx.rounded_rectangle((a-6,b-8,a+6,b+9), radius=4, fill="#c6e1d5", outline="#f9efcc", width=2)
    ctx.rectangle((a-3,b-4,a+3,b+6), fill="#6ea7a6")
    for x, y in [(15, 66), (12, 60), (17, 57), (20, 51), (11, 69)]:
        a, b = pos(x, y)
        ctx.ellipse((a-5,b-4,a+5,b+4), fill="#5b638f", outline="#afb8ee")
    save("alola", image)


def special_charts():
    import json
    guide = json.loads((ROOT / "content/street_guide.json").read_text())
    for area, pair in [("ultra", "373968 202e58"), ("aether", "418db2 62b8c0"),
                       ("distortion", "29314c 553e66"), ("dream", "658eb4 c0b8cc")]:
        rng = random.Random(10)
        top, bottom = palette(pair)
        image = Image.new("RGB", SIZE)
        ctx = ImageDraw.Draw(image)
        for y in range(H):
            f = (y//10)*10/H
            ctx.line((0,y,W,y), fill=tuple(round(a*(1-f)+b*f) for a,b in zip(top,bottom)))
        for _ in range(130):
            u, v = rng.randrange(W), rng.randrange(H)
            if area=="aether":
                ctx.line((u,v,u+6,v), fill="#90c9d6")
            elif area=="dream" and rng.random()<.2:
                ctx.ellipse((u-18,v,u+14,v+12), fill="#adc6dd")
                ctx.ellipse((u-4,v+3,u+24,v+12), fill="#adc6dd")
            else:
                ctx.point((u,v), fill="#d8dae0")
                if rng.random()<.08:
                    ctx.line((u,v-2,u,v+2), fill="#fff9ca")
                    ctx.line((u-2,v,u+2,v), fill="#fff9ca")
        pins = {p["id"]:pos(*p["pos"]) for p in guide[area]["locations"]}
        if area=="aether":
            for a,b in guide[area]["connections"]:
                ctx.line((pins[a],pins[b]), fill="#438295", width=12)
                ctx.line((pins[a],pins[b]), fill="#c6e4de", width=9)
        for mid,(x,y) in pins.items():
            name = mid.split("_",1)[-1]
            if area=="aether":
                for inset, ink in ((0,"#315d77"), (2,"#7ba9b0"), (5,"#d0ede6"), (7,"#fff9d9")):
                    ctx.rounded_rectangle((x-31,y-17-inset,x+31,y+22-inset), radius=10, fill=ink)
                for u in range(x-22,x+24,5):
                    ctx.line((u,y+17,u+1,y+18), fill="#355d77")
                ctx.rounded_rectangle((x-26,y-19,x+26,y+11), radius=8,
                                      fill={"conservation":"#6cba8a","mansion":"#e4c597","lab":"#8cbaba"}.get(name,"#a6d9ce"))
                ctx.line((x-15,y-13,x+15,y-13), fill="#efffff", width=2)
            elif area=="distortion":
                for u in range(x-30,x+31,6):
                    dy = rng.randint(0,16)
                    ctx.polygon([(u,y),(u+5,y-3),(u+5,y+14+dy),(u,y+15+dy)], fill="#626486" if u%4 else "#404669")
                ctx.polygon([(x-33,y-4),(x-18,y-17),(x+14,y-20),(x+35,y-3),(x+19,y+12),(x-21,y+10)],
                            fill="#817a94", outline="#b5adc0", width=2)
                if name=="cascade":
                    for u in range(x-16,x+13,3):
                        ctx.line((u,y,u,y-rng.randrange(21,80)), fill=rng.choice(["#71b6d5","#8cddea","#729ac0"]),width=3)
                else:
                    for u in [x-13,x+11]:
                        ctx.rectangle((u-3,y-20,u+3,y-2), fill="#575471")
                        ctx.line((u-3,y-21,u+3,y-21), fill="#e5cf99",width=3)
            elif area=="ultra":
                tone = {"megalopolis":"#8bb7c9","tower":"#d8bea5","plant":"#7dbab8","crater":"#db8364",
                        "desert":"#e7b681","forest":"#80b79c"}[name]
                for r in (34,27):
                    ctx.ellipse((x-r,y-r+9,x+r,y+r-9), outline="#676e98")
                ctx.polygon([(x-24,y), (x-13,y-14),(x+13,y-14),(x+24,y),(x+13,y+14),(x-13,y+14)],
                            fill=tone, outline="#d4e0dc",width=2)
                if name in ("tower","megalopolis","plant"):
                    for offset in (-14,-7,0,7,14):
                        high = (39 if name=="tower" else 22)-abs(offset)
                        ctx.rectangle((x+offset-2,y-high,x+offset+2,y+7), fill="#435477")
                        ctx.line((x+offset,y-high,x+offset,y-2), fill="#dfebe0")
                else:
                    mountain(image, x*100/W, (y+4)*100/H, 14, False, name=="crater")
            else:
                ctx.ellipse((x-32,y-12,x+32,y+23), fill="#7192ac")
                ctx.ellipse((x-32,y-18,x+32,y+15), fill="#79b494", outline="#f4e4c1", width=3)
                if name=="oak":
                    ctx.rectangle((x-4,y-17,x+4,y+6), fill="#996d49")
                    for u in [-9,9,0]:
                        v = y-26 + abs(u)
                        ctx.ellipse((x+u-12,v-12,x+u+12,v+12),fill="#bfdf96",outline="#548b72", width=2)
                elif name in ("manor","village"):
                    ctx.rectangle((x-11,y-14,x+10,y+2), fill="#fff0ce")
                    ctx.polygon([(x-14,y-12),(x,y-25),(x+14,y-12)],fill="#946688" if name=="manor" else "#de8765")
                else:
                    ctx.ellipse((x-23,y-12,x+23,y+9), fill="#6ba5bb" if name=="sea" else "#eaf1ea")
        save(area, image)


if __name__ == "__main__":
    mountain_province()
    river_delta(False)
    river_delta(True)
    archipelago()
    special_charts()
