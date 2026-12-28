"""Field plan compiler. All positions and reserved spaces are in movement cells."""
import base64
import io
import os
import json
import zlib
from collections import Counter, defaultdict, deque
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from .relief import finish
from . import boroughs, furniture, aquatics
from .tiles import (ROOT, STONE, GRASS, WET, BOND, LOOSE, rail, joined, sprite,
                    chip, speckle, surface, meadow_sprig)

VECTORS = ((0,-1),(1,0),(0,1),(-1,0))
DIAGONALS = ((-1,-1),(1,-1),(1,1),(-1,1))
FACES = ("up", "right", "down", "left")


def read(name):
    return json.loads((ROOT / "content" / (name + ".json")).read_bytes())


def path_for(mid):
    return ROOT / "content/regions" / mid.split("_")[0] / "maps" / (mid + ".json")


def write_json(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    content = (json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    write_changed(path,content)


def write_changed(path,content):
    """Keep running game previews and importers from seeing a partial resource."""
    if path.exists() and path.read_bytes()==content:return
    temp=path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        temp.write_bytes(content)
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def write_image(path,image,**opts):
    buffer=io.BytesIO()
    image.save(buffer,format=Image.registered_extensions()[path.suffix.lower()],**opts)
    write_changed(path,buffer.getvalue())


def pack(data):
    return base64.b64encode(zlib.compress(data, 9)).decode()


def adjacent(xy):
    for dx,dy in VECTORS:
        yield xy[0]+dx, xy[1]+dy


def cells(left, top, right, bottom):
    return {(x,y) for x in range(left,right+1) for y in range(top,bottom+1)}


def raster(w, h, mode, coords, width=1):
    image = Image.new("1", (w,h))
    d = ImageDraw.Draw(image)
    if mode == "line":
        # Cardinal movement needs the inside step at a diagonal bend.
        for (x,y),(u,v) in zip(coords,coords[1:]):
            n=max(abs(u-x),abs(v-y),1)
            px,py=x,y
            for j in range(1,n+1):
                qx=x+round((u-x)*j/n)
                qy=y+round((v-y)*j/n)
                d.line([(px,py),(qx,py),(qx,qy)],1)
                px,py=qx,qy
        if width > 1:
            grid = np.asarray(image)
            out = np.zeros_like(grid)
            for dy in range(-((width-1)//2),width//2+1):
                for dx in range(-((width-1)//2),width//2+1):
                    out[max(0,dy):h+dy,max(0,dx):w+dx] |= grid[max(0,-dy):h-dy,max(0,-dx):w-dx]
            return out
        for x,y in coords:
            d.rectangle((x-(width-1)//2,y-(width-1)//2,x+width//2,y+width//2),fill=1)
    else:
        getattr(d,mode)(coords,fill=1)
    return np.asarray(image)


@lru_cache(None)
def actors():
    result = defaultdict(set)
    for key in ("galar_campaign","galar_later_campaign","galar_later_field","galar_expansion"):
        book = read(key)
        for event in book if isinstance(book,list) else book.get("events",[])+book.get("side_events",[]):
            for n in [event]+event.get("guests",[]):
                result[event["map"]].add(tuple(n["at"]))
        for mid, group in ([] if isinstance(book,list) else book.get("trainers",{}).items()):
            result[mid].update(tuple(t["at"]) for t in group)
    result["crown_slippery"].add((9,7))
    result["armor_cave"].add((14,15))
    return result


@lru_cache(None)
def anchors():
    return read("emerald_fields")["anchors"]


SHORTCUTS = {
    "bench":"galar/street/bench", "wheel":"galar/street/wheel", "pipes":"galar/street/pipes",
    "pier":"galar/street/gatepier", "hoist":"galar/street/hoist", "kiln":"galar/street/chimney",
    "fir":"galar/landmarks/snow_fir", "pine":"switch_fields/props/snowtree",
    "umbra":"switch_fields/props/mushwood", "palm":"alola/streets/palm",
    "canvas":"alola/streets/market_canopy", "goods":"alola/streets/market_goods",
    "wooloo":"galar/postwick/wooloo", "idol":"island_landmarks/ruin_idol",
    "shard":"island_landmarks/ice_shard", "lilies":"island_landmarks/lilies",
    "mangrove":"island_landmarks/mangrove", "boat":"island_landmarks/canoe",
    "fire":"island_landmarks/braziers", "dojo":"galar/landmarks/master_dojo",
    "blossom":"galar/districts/dyna_tree", "shrine":"galar/landmarks/crown_shrine",
    "altarpost":"galar/landmarks/shrine_column", "lantern":"streetlamp",
}


# Planted/decorative positions are survey pins. A plant can move a few cells
# within its bed to clear a door or a real path. Architecture never moves here.
VERGE = {"tree","fir","palm","berry","cactus","sunflower","bulb","bamboo",
         "stump","log","hay","rock","boulder","crystal","ore","fossil","cairn",
         "standing","quarry","tent","camp","campbig","driftwood","wooloo"}
FURNITURE = {"bench","streetlamp","crate","planter","column"}


def graphic(name):
    if name.startswith("res://"):
        return name
    key = SHORTCUTS.get(name, name)
    if key in anchors():
        return key
    return "res://assets/" + (key if "/" in key else "switch_fields/props/" + key) + ".png"


def raw_prop(key, x, y, anchor=None):
    key = graphic(key)
    if anchor is None:
        anchor = anchors().get(key)
    if anchor is None:
        im = sprite(key)
        anchor = [im.width//2, im.height]
    return [key, x, y, list(anchor)]


def footprint(prop,prepared=None):
    name,x,y,(ax,ay) = prop
    image = prepared or sprite(name)
    if name.startswith(boroughs.PREFIX):
        left=x-ax//16
        return left,y+1-boroughs.depth(name),left+image.width//16-1,y
    l,t,r,b = image.getbbox()
    # Project the actual opaque extent, not a nominal box including the shadow margin.
    first = x+(8-ax+l+4)//16
    last = x+(8-ax+r-5)//16
    top = y+1+(t-ay+2)//16
    return first, top, last, y


class Plan:
    def __init__(self, mid, data, base="lawn", path="trail", rim="hedge", *, cast=None):
        self.id, self.data = mid, data
        self.w, self.h = data["size"]
        self.base, self.path, self.rim = base, path, rim
        self.salt = zlib.crc32(mid.encode())
        self.land = np.full((self.h,self.w),base,dtype=object)
        self.road = np.full_like(self.land, "")
        self.hard, self.cover, self.doorsteps, self.habitat = set(), set(), set(), {}
        self.fences, self.props, self.accents, self.shadows = {}, [], {}, []
        self.buildings, self.sites, self.plantings, self.pictures = [], [], [], []
        self.spawn = tuple(data["spawn"])
        self.actors = actors()[mid].copy() if cast is None else set(cast)
        self.npcs = [n for n in data["npcs"] if not n.get("neighbour")]
        self.objects = [o for o in data["objects"] if o.get("kind")!="sign" and not o.get("wayside")]
        self.warps = [w for w in data["warps"] if not w.get("lane")]
        self.exits = {}
        self.inbound = set()
        self.loaded = list(data["hoenn_art"]["p"])
        self.problems = []
        self.shores = set()
        self.water_travel = data.get("galar_water_approach",False) or mid=="galar_circhester_bay"
        self.meeting = set()
        self.custom = []
        self.landscape = []
        self.seats = []
        self.waters = []
        self.seat_access = set()
        self.cushions = set()
        self.bearings = {}
        self.spans = []
        self.flights = []
        self.landings = set()
        self.swimmers={}
        self.sheets = {}
        self.indoor = False

    def short(self, dest):
        return dest.removeprefix(self.id.split("_")[0]+"_")

    def warp(self, dest):
        for w in self.warps:
            if dest == self.short(w["to"]["map"]) or dest == w["to"]["map"]:
                return w
        raise KeyError((self.id, dest))

    def inside(self,p):
        return 0 <= p[0] < self.w and 0 <= p[1] < self.h

    def shell(self,p):
        x,y = p
        return x in (0,self.w-1) or y in (0,self.h-1)

    def box(self, k, *rects):
        for l,t,r,b in rects:
            self.land[max(t,0):b+1,max(0,l):r+1] = k

    def oval(self, k, *rects):
        for r in rects:
            self.land[raster(self.w,self.h,"ellipse",r)] = k

    def shape(self, k, *points):
        self.land[raster(self.w,self.h,"polygon",points)] = k

    def river(self, k, width, *points):
        self.land[raster(self.w,self.h,"line",points,width)] = k

    def lane(self, width, *points, k=None):
        self.road[raster(self.w,self.h,"line",points,width)] = k or self.path

    def square(self, k, *rects):
        for l,t,r,b in rects:
            self.road[max(0,t):b+1,max(0,l):r+1] = k or self.path

    def plaza(self, k, *rects):
        for rect in rects:
            self.road[raster(self.w,self.h,"ellipse",rect)] = k or self.path

    def verge(self,k,*rects):
        """Carve a planting pocket out of the intersection of broad paths."""
        self.box(k,*rects)
        for l,t,r,b in rects:
            self.road[max(0,t):b+1,max(0,l):r+1]=""

    def is_lane(self,p):
        return self.inside(p) and bool(self.road[p[1],p[0]])

    def base_at(self,p):
        return self.land[p[1],p[0]]

    def terrain(self,p):
        return self.road[p[1],p[0]] or self.base_at(p)

    def field(self, k, *rects):
        for r in rects:
            ys,xs = raster(self.w,self.h,"ellipse",r).nonzero()
            self.habitat.update({(int(x),int(y)):k for x,y in zip(xs,ys)})

    def people(self, *points):
        if len(points) != len(self.npcs):
            raise ValueError((self.id, "npcs", points, self.npcs))
        for n,p in zip(self.npcs,points):
            n["at"] = list(p[:2])
            n["facing"] = p[2] if len(p)>2 else "down"

    def visitor(self, x,y, name, gfx, line, facing="down"):
        if not (ROOT / "assets/npc" / (gfx+".png")).exists():
            raise KeyError(gfx)
        self.npcs.append(dict(name=name,at=[x,y],gfx=gfx,neighbour=True,lines=[line],facing=facing))

    def supply(self, x,y, name):
        self.objects.append(dict(kind="item",name=name,category="heal",at=[x,y],wayside=True))

    def notice(self, x,y, text):
        self.objects.append(dict(kind="sign", at=[x,y],text=text))

    def points(self, *coords):
        self.meeting.update(coords)

    def doorway(self, dest, pos=None, *, image=None, depth=None, front=0):
        """Relocate the usable door and its facade as a unit, preserving the room ID."""
        warp = self.warp(dest)
        old = warp["at"]
        x,y = pos or old
        if not image:
            match = [p for p in self.loaded if p[1:3]==old]
            if not match:
                raise ValueError((self.id, dest, "no facade", old))
            src = max(match, key=lambda p:sprite(p[0]).width)
            image = raw_prop(src[0],x,y,src[3] if len(src)>3 else None)
        elif isinstance(image,str):
            image = raw_prop(image,x,y)
        left,top,right,bottom = footprint(image)
        depth = depth or min(y-top+1,3)
        self.props.append(image)
        self.shadows.append((left,top,right,bottom))
        self.cover.update(cells(left,top,right,bottom))
        self.hard.update(cells(left,bottom-depth+1,right,bottom))
        self.hard.update(cells(left,top,right,bottom-depth))
        self.buildings.append((left,top,right,bottom, dest))
        self.sites.append({"kind":image[0].split("/")[-1].split(".")[0],"at":[x,y]})
        warp["at"] = [x,y]
        if warp.get("trigger")!="door":
            self.hard.discard((x,y))
            self.road[y,x] = self.path
        self.doorsteps.add((x,y+1))
        self.exits[warp["to"]["map"]]=((x,y+1),"down")
        if front:
            self.square(self.path,(x-1,y+1,x+1,y+front))

    def exit(self, dest, point=None, *, width=3, kind=None, length=2):
        """Allow a three-cell approach. Keep one canonical warp for game scripts."""
        w = self.warp(dest)
        x,y = point or w["at"]
        d = 0 if y==0 else 1 if x==self.w-1 else 2 if y==self.h-1 else 3 if x==0 else -1
        if d<0:
            raise ValueError((self.id,"not a boundary",dest,(x,y)))
        dx,dy = VECTORS[d]
        ws = [r for r in self.warps if r["to"]["map"]==w["to"]["map"]]
        if len(ws)>1 and point is None:
            x,y = sorted([r["at"] for r in ws])[len(ws)//2]
        for other in ws[1:]:
            self.warps.remove(other)
        w["at"]=[x,y]
        if w.get("trigger") in FACES:
            w["trigger"]=FACES[d]
        self.exits[w["to"]["map"]] = ((x-dx,y-dy),FACES[(d+2)%4])
        for i in range(-width//2+1,width//2+1):
            u,v = x+i*dy,y-i*dx
            if i:
                self.warps.append({**w,"at":[u,v],"lane":True,"to":dict(w["to"])})
            for j in range(length):
                self.road[v-j*dy,u-j*dx] = kind or self.path

    def prop(self, key, *points, size=None, anchor=None, solid=True):
        for x,y in points:
            if aquatics.defer(self,"canoe" if key=="boat" else key,x,y,solid):continue
            obj=raw_prop(key,x,y,anchor)
            if solid and size is None and key in VERGE | FURNITURE:
                self.landscape.append((key, obj))
            else:
                self.install(obj,solid,size)

    def install(self,obj,solid=True,size=None):
        l,t,r,b = footprint(obj)
        self.props.append(obj)
        if not solid:
            return
        self.cover.update(cells(l,t,r,b))
        x,y=obj[1:3]
        if size is None:
            support=tuple(furniture.supports(obj[0],x,l,r))
            self.hard.update((u,b) for u in support)
        else:
            width,height=size
            left=x-(width-1)//2
            support=tuple(range(left,left+width))
            self.hard.update(cells(left,y-height+1,left+width-1,y))
        self.bearings[obj[0],x,y]=support

    def plant(self):
        for key,obj in self.landscape:
            name,x,y,anchor=obj
            if key=="bench" and not self.indoor:
                furniture.place_seat(self,(x,y))
                continue
            shelter=key in {"camp","campbig","tent"}
            l,t,r,b=footprint(obj)
            options=[]
            for dx in range(-3,4):
                for dy in range(-3,4):
                    if dx*dx+dy*dy>10:
                        continue
                    foot=cells(l+dx,b+dy,r+dx,b+dy)
                    over=cells(l+dx,t+dy,r+dx,b+dy)
                    if shelter:
                        front=(x+dx,y+dy+1)
                        if not self.inside(front) or self.shell(front) or self.terrain(front) in STONE.keys()|WET:continue
                        if front in self.hard|self.cover|self.fences.keys()|self.reserved:continue
                        # Canvas begins above the sleeping mat. Keep it clear
                        # of actors and signs even when the tent flaps open.
                        if over & (self.hard|self.cover) or any(q in self.reserved for q in cells(l+dx,b+dy-1,r+dx,b+dy)):continue
                    if foot & self.hard or over & self.reserved or foot & self.fences.keys() or foot & self.landings:
                        continue
                    if any(not self.inside(q) or self.shell(q) or self.terrain(q) in WET for q in foot):
                        continue
                    if key in VERGE and any(self.is_lane(q) for q in foot):
                        continue
                    if key not in ("ore","crystal","quarry","cairn","rock","boulder","column","standing","streetlamp") and any(self.terrain(q) in STONE and not (key in ("tree","berry","fir") and self.terrain(q) in ("bank","snowbank")) for q in foot):
                        continue
                    score=dx*dx+dy*dy+int(bool(foot & self.cover))*4+int(bool(over & self.hard))*2
                    if key in FURNITURE and not self.indoor:
                        score+=sum(furniture.risk(self,*pt) for pt in foot)
                    # Prefer placing a tree where its crown frames the route.
                    if key in VERGE:
                        score += min(13, 5*sum(self.is_lane(q) for q in over))
                    options.append((score,dx,dy))
            if not options:
                self.problems.append(("no suitable verge",key,x,y))
                continue
            _,dx,dy=min(options)
            self.install([name,x+dx,y+dy,anchor])
            if shelter:
                u,v=x+dx,y+dy
                front=(u,v+1)
                self.meeting.add(front)
                for q in cells(u-1,v-1,u+1,v+1):
                    self.habitat.pop(q,None)
                    self.accents.pop(q,None)
                from .waymarks import rug
                self.feature(rug(u,v,self.id.startswith("alola_")))
                self.reserved.update(((u,v),front))
                self.interactions.add((u,v))
                if self.id.startswith("alola_"):
                    self.notice(u,v,"沙漠补给站" if self.id.startswith("alola_haina") else "海滩救护站")
                else:self.notice(u,v,"露营地")
                self.objects[-1].update(reading=True,camp_shelter=True)

    def inspect_sites(self):
        occupied={}
        for obj in self.props:
            key,x,y,anchor=obj
            name=key.split("/")[-1].split(".")[0]
            if name.startswith(("rapids_","gulls_")):continue
            if name=="passenger_ferry":
                if any(not self.inside(pt) or self.terrain(pt) not in WET for pt in cells(*footprint(obj))):
                    self.problems.append(("ship on land",x,y))
                continue
            if name in aquatics.KINDS.keys() | {"ice_shard","viaduct"}:
                continue
            left,top,right,bottom=footprint(obj,self.sheets.get(key))
            for col in self.bearings.get((key,x,y),furniture.supports(key,x,left,right)):
                foot=col,bottom
                if self.inside(foot) and self.terrain(foot) in WET:
                    self.problems.append(("wet footing",name,foot))
                if foot in occupied:
                    self.problems.append(("shared footing",occupied[foot],name,foot))
                occupied[foot]=name

    def rail(self,style,*points):
        ys,xs = raster(self.w,self.h,"line",points).nonzero()
        for x,y in zip(xs,ys):
            pt=(int(x),int(y))
            self.fences[pt]=style

    def bed(self,k,*rects):
        for r in rects:
            for pos in sorted(cells(*r)):
                self.accents[pos]=k

    def grove(self,k,*rects):
        for rect in rects:
            self.plantings.append((k,rect))

    def feature(self,func):
        self.custom.append(func)


    def prepare(self):
        from .station_yards import alignment
        alignment(self)
        from .forecourts import join
        if not self.indoor:join(self)
        self.warpcells = {tuple(w["at"]) for w in self.warps}
        self.cast = self.actors | {tuple(n["at"]) for n in self.npcs}
        self.interactions = {tuple(o["at"]) for o in self.objects}
        self.reserved = (self.meeting | self.warpcells | self.cast | self.doorsteps |
                         self.interactions | self.inbound | {self.spawn})
        self.reserved.update(p for p,_ in self.exits.values())
        # The point directly south of the arrival is the run-up to a
        # door, even for a building with an external mat. Put benches,
        # movable planters and railings to the side of this line.
        self.run_up=set()
        if not self.indoor:
            for l,t,r,b,room in self.buildings:
                for w in self.warps:
                    x,y=w["at"]
                    if l<=x<=r and b<=y<=b+2:self.run_up.add((x,y+2))
            self.reserved.update(self.run_up)
        for o in self.objects:
            if o.get("kind") == "sign" and not o.get("reading"):
                self.prop("sign",tuple(o["at"]))
        from . import decks
        decks.bind(self)
        aquatics.locate(self)
        fixed=self.reserved
        self.reserved=fixed|self.deck
        self.plant()
        self.reserved-=self.deck-fixed
        self.data.pop("stairways",None)
        if self.flights:self.data["stairways"]=self.flights
        # A one-cell hole between road segments is not a planter. Complete it
        # with the dominant surrounding material, preserving intentional beds.
        bare = (self.land != "") & (self.road == "")
        paved = self.road != ""
        holes = bare[1:-1,1:-1] & paved[:-2,1:-1] & paved[2:,1:-1] & paved[1:-1,:-2] & paved[1:-1,2:]
        for row,col in zip(*np.nonzero(holes)):
            x,y = int(col)+1,int(row)+1
            pt = x,y
            if pt in self.cover or pt in self.reserved or pt in self.fences or pt in self.accents:
                continue
            if self.terrain(pt) not in STONE.keys() | WET:
                self.road[y,x] = Counter(self.terrain(q) for q in adjacent(pt)).most_common(1)[0][0]
        self.inspect_sites()
        for x,y in sorted(self.reserved):
            if not self.inside((x,y)):
                self.problems.append(("out of bounds",x,y))
                continue
            if (x,y) in self.cover and (x,y) not in self.interactions | self.warpcells:
                self.problems.append(("hidden by prop",x,y))
            if self.terrain((x,y)) in STONE.keys() | WET:
                if (x,y) in self.swimmers and self.terrain((x,y)) in WET:continue
                if self.terrain((x,y)) in WET and any(o.get("alola_reef") and tuple(o["at"])==(x,y) for o in self.objects):continue
                self.problems.append(("wet or wall",x,y))
        conflicts=self.interactions & (self.cast | self.doorsteps | self.warpcells | self.inbound | {self.spawn})
        if conflicts or len(self.interactions)!=len(self.objects):
            self.problems.append(("interaction overlap", conflicts))
        for r,box in enumerate(self.buildings):
            x,y,x1,y1,name=box
            if any(self.terrain(q) in WET for q in cells(x,y,x1,y1)):
                self.problems.append(("building over water",name))
            # A road overlay cannot conceal a lot accidentally placed at
            # sea. Only Seafolk's buildings on timber decks are afloat.
            hidden_water=[q for q in cells(x,y,x1,y1) if self.base_at(q) in WET]
            if hidden_water and not (self.id=="alola_seafolk" and
                    all(self.terrain(q) in ("plank","teak") for q in hidden_water)):
                self.problems.append(("submerged foundation",name,sorted(hidden_water)[0]))
            for u,v,u1,v1,other in self.buildings[:r]:
                if x<=u1 and u<=x1 and y<=v1 and v<=y1:
                    self.problems.append(("building overlap",name,other))
        edge = cells(0,0,self.w-1,self.h-1)-cells(1,1,self.w-2,self.h-2)
        for p in edge-self.warpcells:
            if self.terrain(p) not in STONE.keys() | WET and p not in self.hard:
                # Close a cave mouth with the rock the passage was cut from.
                # Reserve only the marked outgoing files, keeping explicit rails.
                natural_end=(self.base in {"bluff","crag","chalk","icewall","snowbank"}
                             and (self.rim=="hedge" or hasattr(self,"strata")))
                if natural_end and p not in self.fences and p not in self.reserved:
                    x,y=p
                    self.land[y,x]=self.base
                    self.road[y,x]=""
                else:
                    self.fences.setdefault(p,self.rim)
        from .wayside import woodland,stand
        build_cover=set(self.cover)
        for key,rect in self.plantings:
            x1,y1,x2,y2 = rect
            for y in range(y2,y1-1,-2):
                for x in stand(self,key,rect,y):
                    foot = cells(x-1,y-1,x,y)
                    over = cells(x-1,y-2,x,y)
                    if any(not self.inside(p) or self.terrain(p) in STONE.keys() | WET or self.is_lane(p) for p in foot):
                        continue
                    if over & self.reserved or foot & (self.hard | build_cover | self.accents.keys()):
                        continue
                    if any(self.is_lane(p) for p in over):
                        continue
                    kind=woodland(self,key,x,y)
                    im=sprite(graphic(kind))
                    canopy=raw_prop(kind,x,y,[8+im.width//2,im.height])
                    self.props.append(canopy)
                    self.bearings[canopy[0],x,y]=(x-1,x)
                    self.hard.update(foot)
                    self.cover.update(over)
        avoid=self.hard | self.reserved
        self.fences = {p:k for p,k in self.fences.items() if self.inside(p)
                       and p not in avoid and self.terrain(p) not in STONE.keys() | WET}
        # A lamp or a trunk may consume an end cap. Avoid leaving a loose post behind.
        self.fences = {pt:k for pt,k in self.fences.items() if self.shell(pt)
                       or any(self.fences.get(q)==k for q in adjacent(pt))}
        self.hard.update(self.fences)
        # These cells are the single source of truth for both grass and encounters.
        avoid=self.hard | self.reserved | self.cover
        self.habitat = {p:k for p,k in self.habitat.items() if self.inside(p) and not self.is_lane(p)
                        and p not in avoid and self.terrain(p) not in STONE.keys() | WET}
        self.habitat = {p:k for p,k in self.habitat.items() if sum(n in self.habitat for n in adjacent(p))>=2}
        self.accents = {p:k for p,k in self.accents.items() if self.inside(p) and not self.is_lane(p)
                        and p not in avoid and p not in self.habitat
                        and self.terrain(p) not in STONE.keys() | WET}
        self.tiles = np.zeros_like(self.land, dtype=np.uint8)
        for y,x in np.ndindex(self.tiles.shape):
            pt = (int(x),int(y))
            k = self.terrain(pt)
            if pt in self.hard or k in STONE:
                self.tiles[y,x] = 1
            elif k in WET:
                self.tiles[y,x] = 1 if aquatics.enclosed(self,k) else 2
            elif pt in self.habitat:
                self.tiles[y,x] = 11
        from . import risers
        risers.build(self)
        self.verify()

    def flood(self, blocked, roads=False, swim=False):
        start=self.spawn
        visited={start}
        q=deque([start])
        while q:
            p=q.popleft()
            for other in adjacent(p):
                if other in visited or other in blocked or not self.inside(other):
                    continue
                if roads and not self.is_lane(other):
                    continue
                x,y=other
                t=self.tiles[y,x]
                if t == 1 or (t == 2 and not swim):
                    continue
                visited.add(other)
                q.append(other)
        return visited

    def verify(self):
        mandatory = self.inbound | {self.spawn} | self.doorsteps | self.meeting
        occupied = {tuple(n["at"]) for n in self.npcs}
        if len(occupied) != len(self.npcs) or occupied & self.actors:
            self.problems.append(("actors overlap", sorted(occupied & self.actors)))
        if self.cast & (mandatory | self.warpcells):
            self.problems.append(("actor on arrival",sorted(self.cast & (mandatory | self.warpcells))))
        blocked = self.warpcells | occupied
        # Test the sum of story rosters as well as an empty map. Mutually exclusive
        # guests can share a spot. The in-engine replay tests actual appearances.
        self.walk = self.flood(blocked,swim=self.water_travel)
        self.full = self.flood(blocked | self.cast, swim=self.water_travel)
        from . import decks
        decks.verify(self)
        for pt in sorted(self.seat_access):
            if pt not in self.full:self.problems.append(("inaccessible bench",pt))
        for pt in sorted(self.landings):
            if pt not in self.full or pt in self.interactions or self.tiles[pt[1],pt[0]]!=0:
                self.problems.append(("blocked stair or landing",pt))
        self.network = self.flood(blocked, roads=True)
        for pt in self.run_up - self.cast:
            if pt not in self.full:self.problems.append(("blocked approach",pt))
        if not self.water_travel:
            busy = self.flood(blocked | self.cast, roads=True)
            for pt in sorted((self.doorsteps | self.inbound) - busy):
                self.problems.append(("street cut by story",pt))
            rows,cols=np.nonzero((self.road!="") & (self.tiles==0))
            marked=set(zip(cols.tolist(),rows.tolist()))
            for pt in sorted(marked-blocked-self.network):
                self.problems.append(("isolated road",pt))
        for p in sorted(mandatory):
            if p not in self.full or p in blocked or self.tiles[p[1],p[0]] not in (0,11):
                self.problems.append(("arrival",p))
        # Ride puzzles have their own submerged passages. Check them against
        # the swim component and keep dialogue and signs on the dry component.
        afloat=self.flood(blocked | self.cast,swim=True) if getattr(self,"ride_puzzle",False) else set()
        water_objects={tuple(o["at"]) for o in self.objects if o.get("kind") in ("boulder","rock","item")} if afloat else set()
        for (x,y),(u,v) in self.swimmers.items():
            # One continuous strip from a public bank. Require open water
            # all around the actor to prevent speaking from the wrong shore.
            if (x,y) not in self.cast or (u,v) not in self.full or self.tiles[v,u]!=0 or (u!=x and v!=y):
                self.problems.append(("missing surf launch",(u,v),(x,y)))
            strip=cells(min(x,u),min(y,v),max(x,u),max(y,v))-{(u,v)}
            if (len(strip)<3 or any(self.tiles[j,i]!=2 for i,j in strip|set(adjacent((x,y))))
                    or strip & ((self.cast-{(x,y)})|self.interactions|self.warpcells)):
                self.problems.append(("interrupted swim",(u,v),(x,y)))
        for p in sorted(self.cast | self.interactions):
            if p in self.swimmers:continue
            surface=afloat if p in water_objects else self.full
            if not any(q in surface for q in adjacent(p)):
                self.problems.append(("talk",p))
            if p in self.cast and self.tiles[p[1],p[0]] != 0:
                self.problems.append(("actor on obstruction",p))
        for warp in self.warps:
            p=tuple(warp["at"])
            q=(p[0],p[1]+1)
            door=warp.get("trigger")=="door"
            if door:
                if q not in self.full:
                    self.problems.append(("door",p))
            elif not any(o in self.full for o in adjacent(p)) or self.tiles[p[1],p[0]]!=0:
                self.problems.append(("exit",p))
            if not self.water_travel and ((door and q not in self.network) or
                    (not door and (not self.is_lane(p) or not any(o in self.network for o in adjacent(p))))):
                self.problems.append(("missing road",p))
        if self.habitat.keys() - self.walk:
            self.problems.append(("grass isolated",sorted(self.habitat.keys()-self.walk)[:4]))
        if not self.is_lane(self.spawn):
            self.problems.append(("no landing path",self.spawn))

    def render(self):
        im=Image.new("RGB",(self.w*16,self.h*16))
        for y in range(self.h):
            for x in range(self.w):
                p=(x,y)
                k=self.terrain(p)
                if self.indoor:
                    # The indoor navigation mask is invisible. Planks continue
                    # under carpet and fixtures, including narrow furniture aisles.
                    k=self.base_at(p)
                    if self.is_lane(p) and k in STONE:k=self.base
                    im.paste(surface(k,speckle(x,y,self.salt)%8),(x*16,y*16))
                    continue
                if k in BOND:
                    # Match the plaza from both sides. An unmarked pavement
                    # surrounded by road is still paving. Treating each type
                    # separately cuts corner holes into the underlying lawn.
                    equivalent=lambda q:self.terrain(q) in BOND
                elif self.is_lane(p):
                    equivalent=self.is_lane
                elif k in WET:
                    equivalent=lambda q:self.terrain(q) in WET
                else:
                    equivalent=lambda q:self.terrain(q)==k
                edge=sum(1<<i for i,q in enumerate(adjacent(p)) if self.inside(q) and not equivalent(q))
                inner=sum(1<<i for i,(dx,dy) in enumerate(DIAGONALS) if self.inside((x+dx,y+dy)) and not equivalent((x+dx,y+dy)))
                v=speckle(x,y,self.salt)%8
                base=self.base_at(p) if self.is_lane(p) else self.base
                # Round paths onto their local substrate. Backing an unpaved
                # beach with the map-wide lawn exposes triangles of turf at
                # every rock, water or path corner even far from a meadow.
                if not self.is_lane(p) and k!=base and edge and not any(
                    self.inside(q) and self.terrain(q)==base for q in adjacent(p)
                ):base=k
                if base in STONE or base in WET: base=k
                if k in WET:tile=aquatics.bank(k,base,edge,inner,v,aquatics.enclosed(self,k))
                else:tile=joined(k,base,edge,inner,v, self.is_lane(p) and k in BOND)
                im.paste(tile,(x*16,y*16))
        finish(self,im)
        from .wayside import shoulders
        shoulders(self,im)
        from . import decks
        decks.trim(self,im)
        if hasattr(self,"track_underlay"):
            from .jogging import dress
            dress(self,im)
        for x,y,r,b in self.shadows:
            pen=ImageDraw.Draw(im,"RGBA")
            pen.polygon([(x*16,b*16+10),(x*16+9,b*16+19),(r*16+21,b*16+19),
                         (r*16+19,b*16+5),(x*16,b*16+5)],fill=(42,49,68,80))
        for (x,y),k in self.fences.items():
            links=sum(1<<i for i,n in enumerate(adjacent((x,y))) if self.fences.get(n)==k)
            layer=rail(k,links,speckle(x,y,self.salt)%8)
            im.paste(layer,(x*16,y*16),layer)
        from .groves import wild_border, flowers
        wild=wild_border(self)
        for (x,y),k in self.accents.items():
            v=speckle(x,y,self.salt)
            if k=="golden":continue # Melemele's blooms share one pass with the tall grass.
            if k in ("rose","iris","mix"):
                idx=3527 if k=="rose" or (k=="mix" and v%3) else 3531
                tile=flowers(self,x,y,k) if wild else meadow_sprig(idx+v%4)
                im.paste(tile,(x*16,y*16),tile)
            elif k=="crop":
                tile=meadow_sprig(4221)
                im.paste(tile,(x*16,y*16),tile)
            else:
                art=sprite(graphic(k))
                im.paste(art,(x*16+8-art.width//2,y*16+16-art.height),art)
        for (x,y),kind in self.habitat.items():
            if kind=="drifts":
                from .sandsea import burrow
                burrow(self,im,x,y)
                continue
            blades=sprite("res://assets/galar/habitats/"+kind+".png")
            im.paste(blades,(x*16,y*16),blades)
        for func in self.custom:
            func(im)
        from .forecourts import steps
        steps(self,im)
        return im

    def commit(self, root):
        art=self.data["hoenn_art"]
        if self.indoor or getattr(self,"sheltered",False):art["indoor_light"]=True
        else:art.pop("indoor_light",None)
        self.data.pop("bridges",None)
        if self.spans:self.data["bridges"]=[r[:4] for r in self.spans]
        art.pop("seats",None)
        seats=[[x,y,a-x,b-y] for _,bench,face in self.seats
               for (x,y),(a,b) in zip(bench,face)]
        # Finalise after the alternate island rosters have placed their guests.
        # A fixed couch can still have a person or a readable paper in front.
        occupied=self.interactions | self.cast | self.warpcells | getattr(self,"fixed_items",set())
        for x,y in sorted(self.cushions):
            foot=x,y+1
            if foot not in self.full or foot in occupied or (x,y) in occupied:continue
            if self.tiles[y+1,x]!=0 or self.tiles[y,x] in (0,2,11):continue
            seats.append([x,y,0,1])
        if seats:art["seats"]=seats
        art["p"]=sorted(self.props,key=lambda p:(p[2],p[1]))
        art["s"]=[self.w,self.h]
        art["t"]=pack(bytes(2*self.w*self.h))
        art.pop("a",None)
        filename=root / art["scene"][0][6:]
        filename.parent.mkdir(parents=True,exist_ok=True)
        from .impressions import record
        art_image=self.render()
        record(self,art_image)
        if self.data.get("arena_lobby"):
            from .arena_halls import edition
            edition(self,art_image)
        for key,texture in self.sheets.items():
            sheet=root/key[6:]
            sheet.parent.mkdir(parents=True,exist_ok=True)
            write_image(sheet,texture)
        write_image(filename,art_image)
        if self.id.startswith("alola_"):
            from .waymarks import backdrops
            backdrops(self,art_image,root)
        self.data.update(tiles=self.tiles.tolist(),npcs=self.npcs,objects=self.objects,warps=self.warps,
                         street_plan=1, street_actors=sorted(self.actors), walkways=pack(np.packbits((self.road!="") & (self.tiles==0),bitorder="little").tobytes()))
        if self.id=="galar_tower_summit":
            # This square is free between the two summit encounters.
            # Only move a returning player if the new guest is present.
            self.data["street_refuges"]=[[14,7,13,7]]
        if "switch_sites" in self.data:
            self.data["switch_sites"]=self.sites
        if "galar_atlas_ports" in self.data:
            for target, info in self.data["galar_atlas_ports"].items():
                if target in self.exits:
                    landing, face = self.exits[target]
                    info.update(at=self.warp(target)["at"],land=list(landing),path=[list(landing)],
                                side={"down":"N","up":"S","right":"W","left":"E"}[face])
