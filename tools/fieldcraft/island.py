"""Steps, doors and residents for the islands using the native physics format."""
from collections import defaultdict
from copy import deepcopy
from functools import lru_cache
import numpy as np
from PIL import ImageDraw
from .plan import (Plan, VECTORS, FACES, ROOT, adjacent, cells, footprint, raw_prop,
                   WET, STONE, pack, read, graphic, sprite, write_image)

ISLANDS = {}


@lru_cache(None)
def edition_items():
    """Keep the original keys for pickups in all four editions, including daily berries."""
    spots=defaultdict(set)
    for region in read("alola_berries").values():
        for mid,entries in region.items():
            spots[mid].update(tuple(e["at"]) for e in entries)
    for mid,edits in read("alola_ground").items():
        spots[mid].update(tuple(e["at"]) for e in edits.get("add",[]))
    for region in read("alola_machines").values():
        for info in region.values():
            if info["kind"]=="field" and "at" in info:
                spots[info["map"]].add(tuple(info["at"]))
    return spots


def island(name,base="lawn",path="promenade",rim="hedge",*,size=None,spawn=None,editions=False):
    mid="alola_"+name
    def register(fn):
        def build(data):
            if size:data["size"]=list(size)
            if spawn:data["spawn"]=list(spawn)
            p=Island(mid,data,base,path,rim)
            fn(p)
            if editions:
                p.ultra_variant=Island(mid,deepcopy(data),base,path,rim)
                p.ultra_variant.ultra=True
                fn(p.ultra_variant)
            return p
        ISLANDS[mid]=build
        return fn
    return register


def landmark(k):
    return "island_landmarks/"+k


class Island(Plan):
    def __init__(self,mid,data,base,path,rim):
        trainers={tuple(t["at"]) for t in data.get("alola_trainer_tiles",[])}
        super().__init__(mid,data,base,path,rim,cast=trainers)
        self.objects.extend(o for o in data["objects"] if o.get("kind")=="sign" and (o.get("alola_club") or o.get("alola_pelago")))
        self.objects=[o for o in self.objects if "surf_from" not in o and "behind_reef" not in o]
        self.tide_pockets=[]
        self.extra_people=[]
        self.marks=[]
        self.fixed_items=edition_items()[mid] | {tuple(t["at"]) for t in data.get("alola_item_tiles",[])}
        self.meeting.update(self.fixed_items)
        self.data.pop('alola_staging',None)
        self.data.pop("alola_swims",None)
        self.data.pop("bus_stop",None)
        self.positions={}
        self.ultra=False
        self.ultra_variant=None

    def house(self,dest,x,y,style,apron=2):
        """(x,y) is the outside door mat. The whole facade sits one cell above it."""
        w=self.warp(dest)
        w["at"]=[x,y]
        self.exits[w["to"]["map"]]=((x,y+1),"down")
        self.doorsteps.add((x,y+1))
        self.front(x,y-1,style)
        from .forecourts import approach
        approach(self,x,y,apron)
        self.marks.append(((x,y),0,"mat"))

    def venue(self,dest,x,y,half,height,painter):
        """A purpose-built facade uses the same door/return contract as a tile house."""
        self.warp(dest)["at"]=[x,y]
        self.exits[self.warp(dest)["to"]["map"]]=((x,y+1),"down")
        self.doorsteps.add((x,y+1))
        extent=(x-half,y-height,x+half,y-1)
        self.cover.update(cells(*extent))
        self.hard.update(cells(*extent))
        self.buildings.append((*extent,dest))
        self.shadows.append(extent)
        # Preserve the full depth of a plaza. The third row of a custom
        # portico must not paint a dirt stripe between two paved rows.
        from .forecourts import APRONS
        surface=APRONS.get(self.id,{}).get(x,self.path)
        self.square(surface,(x-2,y,x+2,y+2))
        from .venues import install
        install(self,dest,x,y,half,height,painter)
        self.marks.append(((x,y),0,"mat"))

    def front(self,x,y,style):
        prop=raw_prop(style,x,y)
        l,t,r,b=footprint(prop)
        self.props.append(prop)
        self.shadows.append((l,t,r,b))
        self.cover.update(cells(l,t,r,b))
        self.hard.update(cells(l,t,r,b))
        self.buildings.append((l,t,r,b,style))

    def jetty(self,dest,x,y,direction,kind="teak",*,symbol="ship"):
        """A single endpoint on a broad landing. There is always space to disembark."""
        w=self.warp(dest)
        w["at"]=[x,y]
        d=FACES.index(direction)
        dx,dy=VECTORS[d]
        self.exits[w["to"]["map"]]=((x-dx,y-dy),FACES[(d+2)%4])
        self.marks.append(((x,y),d,symbol))
        self.square(kind,(x-1,y-1,x+1,y+1))

    def exit(self,dest,point,*,width=3,kind=None,length=3):
        super().exit(dest,point,width=width,kind=kind,length=length)
        face=self.exits[self.warp(dest)["to"]["map"]][1]
        self.marks.append((point,(FACES.index(face)+2)%4,"path"))

    def arch(self,x,y,style="gate"):
        # The opening and the beam are traversable, only the two uprights are solid.
        obj=raw_prop(landmark(style),x,y)
        self.props.append(obj)
        self.hard.update(((x-2,y),(x+2,y)))
        self.cover.update(cells(x-2,y-3,x+2,y-2)|{(x-2,y-1),(x+2,y-1)})

    def object(self,style,*points,depth=1):
        for x,y in points:
            obj=raw_prop(landmark(style),x,y)
            l,t,r,b=footprint(obj)
            self.install(obj)
            if depth>1:self.hard.update(cells(l,b-depth+1,r,b))

    def pocket(self,launch,reef,prize):
        """The prize is on a sandbar. A contiguous water channel leads to the reef."""
        self.tide_pockets.append((launch,reef,prize))
        self.meeting.add(launch)

    def check_pockets(self):
        for launch,reef,prize in self.tide_pockets:
            x,y=reef
            occupied=self.warpcells | self.cast | self.interactions
            inside=self.flood(occupied,swim=True)
            outside=self.flood(occupied|{reef},swim=True)
            if (prize in outside or prize not in inside or reef not in inside or launch not in self.full or
                self.tiles[y,x]!=2 or self.tiles[prize[1],prize[0]]!=0 or
                any(v in outside for v in adjacent(prize))):
                self.problems.append(("unguarded or inaccessible tidal pocket",prize))
            flag=f"a_{self.id}_reef_{x}_{y}"
            self.objects.extend([
                {"at":list(reef),"kind":"rock","sprite":"rock","alola_reef":True,"flag":flag,
                    "surf_from":list(launch)},
                {"at":list(prize),"kind":"item","flag":flag+"_pearl","behind_reef":flag,
                    "name":"大珍珠","alola_pickup":{"key":"BIG_PEARL","name":"大珍珠","qty":1,"note":""}},
            ])

    def palms(self,*points):
        self.prop("palm",*points)

    def stations(self,posts):
        """Reposition an existing trainer by identity. Battle flags stay stable."""
        spots=self.data.get("alola_trainer_tiles",[])
        if set(posts) != {t["id"] for t in spots}:
            raise ValueError((self.id,"mismatched trainer roster"))
        for row in spots:
            x,y,face=posts[row["id"]]
            row.update(at=[x,y],facing=face)
        self.actors={tuple(t["at"]) for t in spots}
        if len(self.actors)!=len(spots):raise ValueError((self.id,"stacked trainers"))

    def cast_at(self,story,side,trainer,extra=()):
        # Reserve the union of the mutually exclusive day/night and edition rosters.
        if not (len(story)==6 and len(side)==12 and len(trainer)==10):
            raise ValueError((self.id,"incomplete roster"))
        locs={"story":story[0]}
        for prefix,seq in [("guest",story[1:]),("side",side),("trainer",trainer)]:
            locs.update({prefix+str(i):pt for i,pt in enumerate(seq,1)})
        self.positions=locs
        self.extra_people=list(extra)

    def ripple(self,slot,launch):
        xy=self.positions[slot]
        self.swimmers[xy]=launch
        self.meeting.add(launch)
        self.data.setdefault("alola_swims",{})[slot]=list(launch)

    def stage(self,**events):
        """Only one cast stands here at a time. Slots are checked with the
        union of all other roles, just like ordinary resident positions."""
        cuts=self.data.setdefault("alola_staging",{})
        for event,group in events.items():
            poses=[pair.split() for pair in group.split(",")]
            if len({a[0] for a in poses})!=len(poses):raise ValueError((self.id,event))
            for anchor,direction in poses:
                if anchor not in self.positions or direction not in FACES:
                    raise ValueError((self.id,event,anchor,direction))
            cuts[event]=poses

    def roster(self,story,side=(),guests=(),trainer=(),extra=()):
        """Hand-place the active cast. Spare slots are assigned after landscaping."""
        self.positions={"story":story}
        for prefix,seq in (("guest",guests),("side",side),("trainer",trainer)):
            self.positions.update({prefix+str(i):pt for i,pt in enumerate(seq,1)})
        self.extra_people=list(extra)

    def reserve_cast(self):
        from .tiles import speckle
        unused=[k for k in self.data["alola_anchors"] if k not in self.positions]
        if not unused:return

        # Keeping all 28 stage marks is important. Some are used only by a
        # single version or postgame event. They mustn't take up the centre
        # of a route, hide behind a tree or close a narrow bridge.
        available=self.full.copy()
        skip=self.reserved | self.cover | self.accents.keys() | self.habitat.keys() | self.landings | self.deck
        if self.data.get("running_lines"):
            skip.update((int(x),int(y)) for y,x in zip(*np.where(self.road=="claypath")))
        for pt in self.inbound | self.doorsteps | self.warpcells | {self.spawn}:
            skip.update(adjacent(pt))
        at_edge=set()
        for pt in self.cast:at_edge.update(adjacent(pt))
        def cost(pt):
            x,y=pt
            return (self.is_lane(pt),not any(self.is_lane(n) for n in adjacent(pt)),
                    (x+y)%2, speckle(x,y,self.salt), pt)

        def reroute(pt,marked):
            # If every neighbouring path can detour locally we needn't search
            # the whole map after each placement.
            x,y=pt
            ring=cells(x-1,y-1,x+1,y+1) & available
            ring.discard(pt)
            if marked:ring={n for n in ring if self.is_lane(n)}
            exits=ring.intersection(adjacent(pt))
            if len(exits)<2:return False
            first=next(iter(exits))
            reached={first}
            queue=[first]
            for n in queue:
                for q in adjacent(n):
                    if q in ring and q not in reached:
                        reached.add(q)
                        queue.append(q)
            return exits<=reached

        for q in sorted((pt for pt in available-skip if self.tiles[pt[1],pt[0]]==0),key=cost):
            if q in at_edge or not reroute(q,False) or self.is_lane(q) and not reroute(q,True):continue
            # A book on a long table may only be readable from one side.
            # Never use its final approach as a spare role, even on a wide aisle.
            if any(not any(a!=q and a in available for a in adjacent(panel))
                   for panel in adjacent(q) if panel in self.interactions):continue
            self.positions[unused.pop(0)]=q
            self.actors.add(q)
            self.cast.add(q)
            self.reserved.add(q)
            available.remove(q)
            at_edge.update(adjacent(q))
            if not unused:break
        if unused and self.indoor:
            # Small furnished rooms have no grass verges for spare roles.
            # Two actors can stand alongside each other if every actor,
            # prop, stair and seat still has a connected approach.
            protected=self.seat_access | self.landings | self.inbound | self.meeting | self.doorsteps
            for q in sorted(available-skip-protected,key=cost):
                if not unused:break
                if self.tiles[q[1],q[0]]!=0:continue
                pending=self.cast | {q}
                rest=self.flood(self.warpcells | pending)
                if rest!=available-{q}:continue
                if any(not any(v in rest for v in adjacent(t))
                       for t in pending | self.interactions | self.warpcells):continue
                road=self.flood(self.warpcells | pending,roads=True)
                if not (self.inbound | self.doorsteps)<=road:continue
                self.positions[unused.pop(0)]=q
                self.actors.add(q)
                self.cast.add(q)
                self.reserved.add(q)
                available=rest
        if unused:
            self.problems.append(("not enough safe event slots",len(unused)))
            return
        self.verify()


    def prepare(self):
        # Landmarks have explicit footprints. Every conversation spot must also
        # still have a free neighbour with all potential residents in the scene.
        if not self.positions.keys()<=self.data["alola_anchors"].keys():
            raise ValueError((self.id,"mismatched event anchors"))
        self.data.pop("street_overflow",None)
        if self.extra_people:
            self.data["street_overflow"]=[list(v) for v in self.extra_people]
        # A clinic PC is a fixed terminal, not a person. Keep the anchor
        # for the service resolver, and reserve its approach separately.
        group=[pt for name,pt in self.positions.items() if name!="pc"]+self.extra_people
        if "pc" in self.positions:
            x,y=self.positions["pc"]
            if (x,y) not in self.hard:raise ValueError((self.id,"missing terminal"))
            self.meeting.add((x,y+1))
        for point in group:
            if point in self.actors:self.problems.append(("duplicate cast",point))
            self.actors.add(point)
        from . import markets
        markets.outfit(self)
        self.feature(self.thresholds)
        super().prepare()
        self.reserve_cast()
        markets.inspect(self)
        self.check_pockets()
        self.data["alola_anchors"]={k:list(self.positions[k]) for k in self.data["alola_anchors"] if k in self.positions}
        if self.ultra_variant:
            alt=self.ultra_variant
            alt.inbound=self.inbound
            alt.prepare()
            self.problems.extend(alt.problems)
            if (not np.array_equal(self.tiles,alt.tiles) or self.positions!=alt.positions
                    or self.exits!=alt.exits or self.props!=alt.props):
                self.problems.append(("inconsistent version geometry",self.id))
        if {w["to"]["map"] for w in self.warps}!=set(self.exits):
            self.problems.append(("unplaced exit", {w["to"]["map"] for w in self.warps}-set(self.exits)))
        for pos in sorted(self.fixed_items):
            if pos not in self.full:self.problems.append(("pickup",pos))
        if len(self.warpcells)!=len(self.warps):self.problems.append(("overlapping portals",self.id))

    def thresholds(self,im):
        pen=ImageDraw.Draw(im)
        for (x,y),d,kind in self.marks:
            u,v=x*16+8,y*16+8
            if kind=="mat":
                pen.rectangle((u-9,v-8,u+8,v+2),fill="#6b4c49")
                pen.rectangle((u-8,v-7,u+7,v),fill="#bd6248")
                for i in (-4,-1):pen.line((u-8,v+i,u+7,v+i),fill="#ffd597")
                continue
            if kind=="ship":
                pen.ellipse((u-9,v-9,u+9,v+9),fill="#2f6f78",outline="#fff1c8",width=2)
                pen.line((u-5,v+2,u+5,v+2,u+3,v+4,u-3,v+4,u-5,v+2),fill="#ffe394",width=2)
                pen.polygon([(u-1,v-5),(u-1,v),(u-5,v)],fill="white")
                pen.polygon([(u+1,v-5),(u+1,v),(u+4,v)],fill="#ffba87")
                continue
            dx,dy=VECTORS[d]
            for dist in (-3,2):
                for shift,colour in [(1,"#705153"),(0,"#fff7c9")]:
                    pen.line([(u+dx*(dist+a)-dy*b,v+dy*(dist+a)+dx*b+shift) for a,b in [(-2,-5),(1,0),(-2,5)]],fill=colour,width=2)

    def commit(self,root):
        super().commit(root)
        # Native maps read their height/grass/sea from physics, never from tiles.
        self.data.pop("tiles")
        meta={"size":[self.w,self.h],"collision":(self.tiles==1).astype(int).tolist()}
        # A cave's ordinary floor can be an encounter surface too.
        if self.data["physics"].get("wild_any") or self.id=="alola_megamart_134":
            meta["wild_any"]=True
        for name,k in [("grass",11),("water",2)]:
            if np.any(self.tiles==k):
                meta[name]=(self.tiles==k).astype(int).tolist()
        if getattr(self,"ride_puzzle",False):
            meta["hole"]=self.data["physics"]["hole"]
            if self.data["physics"]!=meta:raise ValueError((self.id,"puzzle collision changed"))
        self.data["physics"]=meta
        if self.ultra_variant:
            fname=self.data["alola_image"]+"_ultra"
            write_image(root/"assets/alola/maps"/(fname+".png"),self.ultra_variant.render())
            self.data["ultra_image"]=fname
        self.remap_origins()

    def remap_origins(self):
        # The old library upstairs used one tile for both spawn and
        # stair. Prefer its exact return landing over the room default.
        origins=self.data["street_origins"]
        landing={}
        for key,old in origins.items():
            if key=="spawn" or key not in self.exits:continue
            new=list(self.exits[key][0])
            if landing.setdefault(tuple(old),new)!=new:
                raise ValueError((self.id,"two return doors on one old tile",old))
        landing.setdefault(tuple(origins["spawn"]),list(self.spawn))
        self.data["street_relocations"]=sorted(landing.items())
