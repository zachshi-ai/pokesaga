"""Pedestrian layers for native maps.

Preserve the surveyed movement grid, directed thresholds, scenery references,
event positions and pickup IDs. New drawings can cover ground only. Cliffs,
waterfalls, stairs, tall grass, rails and puzzle surfaces can be left exposed.
"""
import base64
import json
from functools import lru_cache
from pathlib import Path
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from . import bungalows,frontage,civic,porches,marina,monuments
from .plan import Plan, ROOT, cells, raster, FACES, VECTORS, adjacent, raw_prop, footprint, anchors, pack
from .tiles import sprite, rail, speckle, surface, BOND, WET, STONE

BUILDERS={}
PATHS={"sinnoh":"platinum_native/maps/sinnoh_","bw":"unova_native/bw/unova_",
       "b2":"unova_native/b2/unova_","kalos":"regions/kalos/maps/kalos_",
       "johto":"hgss/maps/"}


def local(region,mid):
    return ROOT/"content"/(PATHS[region]+mid+".json")


def street(region,names,base="lawn",path="trail",*,yards=False,snow=False,survey=None):
    def register(fn):
        for rid in region.split():
            for name in names.split():
                key=rid+"_"+name
                def build(doc,key=key,rid=rid):
                    if survey is not None:survey(key,doc)
                    p=Native(key,rid,doc,base,path,yards= yards,snow=snow)
                    fn(p)
                    return p
                if key in BUILDERS:raise KeyError("duplicate field "+key)
                BUILDERS[key]=(local(rid,name),build)
        return fn
    return register


def coords(mask):
    ys,xs=np.nonzero(mask)
    return set(zip(xs.tolist(),ys.tolist()))


def atlas_indices(art,key="t"):
    if not art.get(key):return np.zeros(tuple(reversed(art["s"])),dtype=np.uint16)
    return np.frombuffer(zlib.decompress(base64.b64decode(art[key])),dtype="<u2").reshape(tuple(reversed(art["s"])))


class Native(Plan):
    def __init__(self,key,rid,doc,base,path,*,yards,snow):
        super().__init__(key,doc,base,path,cast=set())
        self.region=rid
        self.art=doc["hoenn_art"]
        self.original=atlas_indices(self.art)
        self.cross_grass=False
        ph=doc["physics"]
        zero=np.zeros((self.h,self.w),dtype=bool)
        def flag(name):
            return np.asarray(ph.get(name,zero),bool)
        self.fixed=flag("collision")
        self.wet=flag("water")|flag("garden_pool")
        self.encounters=flag("grass")
        self.step=self.encounters|flag("ledge")|flag("climb")|flag("waterfall")
        self.dry=~(self.fixed|self.wet)
        self.expose=zero.copy()
        self.deposit=zero.copy()
        self.underlay=zero.copy()
        self.yards=yards
        self.corners=zero.copy()
        self.reveal_water=False
        self.objects=doc.get("objects",[])
        # Rebuild marked posts from their plans before reserving seats.
        # Otherwise a sign can exclude its own supporting fence on rebuild.
        if rid=="sinnoh":self.objects[:]=[o for o in self.objects if not o.get("street_notice")]
        self.warps=doc.get("warps",[])
        self.npcs=doc.get("npcs",[])
        self.ports={tuple(t["at"]) for t in self.warps if self.inside(t["at"])}
        self.guests={tuple(t["at"]) for t in self.npcs if "at" in t}
        for name in ("kalos_anchors","unova_anchors"):
            for spot in doc.get(name,{}).values():
                if isinstance(spot,list) and len(spot)==2 and type(spot[0])==int:
                    self.guests.add(tuple(spot))
        self.reserved=self.ports|self.guests|{self.spawn}|{tuple(t["at"]) for t in self.objects if "at" in t}
        self.hard=coords(self.fixed|self.wet)
        self.keep=zero.copy()
        self.targets=set()
        self.additions=[]
        self.mats=[]
        self.arrows=[]
        self.skip_path=set()
        # Keep a separate, immutable native layer. Recompiling must not
        # accumulate shadow stamps, replace an exit or push any character.
        updated=[]
        # The cabanas use a separate door at the same depth. Draw it
        # after the wall, even when the source scene listed it first.
        def door_pass(r):
            leaf=r[0].split("/")[-1]
            return leaf.startswith("aae7f4cb") or leaf[:8] in civic.DOORS or leaf in ("civic_sliding.png","field_glass.png") or leaf.startswith("8887773e")
        for row in sorted(self.loaded,key=door_pass):
            n,x,y=row[:3]
            a=row[3] if len(row)>3 else anchors()[n]
            vessel=marina.identify(self,n,x,y,a)
            if vessel:
                row=vessel
                n,x,y,a=row
            model=n.split("/")[-1][:8]
            relic=monuments.replace(self,model,x,y) if rid=="sinnoh" else None
            if relic:
                row=relic
                n,x,y,a=row
            if n.startswith("res://assets/platinum_native/scenery/") and model in civic.MODELS:
                name,width,height=civic.select(model,self.id.removeprefix("sinnoh_"))
                assert sprite(n).size==(width,height)
                n=bungalows.uri(name)
                row=[n,x,y,a]
            if n=="mart":
                n=bungalows.uri("k_mart")
                a=[24,70]
                row=[n,x,y,a]
            if n.startswith("res://assets/platinum_native/scenery/") and n.split("/")[-1][:8] in bungalows.HOMES:
                info=bungalows.HOMES[n.split("/")[-1][:8]]
                assert sprite(n).size==info[1:3]
                n=bungalows.uri(info[0])
                row=[n,x,y,a]
            if n.startswith("res://assets/platinum_native/scenery/") and n.split("/")[-1][:8] in frontage.STYLES:
                name,width,height=frontage.select(n.split("/")[-1][:8],self.warps,x,y)
                assert sprite(n).size==(width,height)
                n=bungalows.uri(name)
                row=[n,x,y,a]
            if n=="res://assets/platinum_native/scenery/8887773eaa6340ea0c0e5767.png":
                n="res://assets/emerald/field/field_glass.png"
                row=[n,x,y,a]
            if rid=="sinnoh" and n in porches.TREES:
                row=porches.woodland(self,n,x,y,snow)
                n,_,_,a=row
            elif snow and n=="tree":
                # Keep the exact bottom centre and collision of each tree.
                n="res://assets/switch_fields/props/snowtree.png"
                if y<46 and speckle(x//6,y//7,23)%5 in (0,1):
                    n="res://assets/galar/landmarks/snow_fir.png"
                tree=sprite(n)
                a=[tree.width//2,tree.height]
                row=[n,x,y,a]
            self.props.append([n,x,y,a])
            updated.append(row)
        if rid=="sinnoh":
            from .sills import orient
            for rows in (updated,self.props):
                for r in rows:
                    if len(r)==4:orient(self,r)
        self.art["p"]=updated
        # A separate opaque-black material was baked into these DS renderings.
        # Name the exact shaded props so pure black on unrelated art is safe.
        cast_shadows=[]
        for n in sorted({r[0] for r in updated if r[0].startswith("res://assets/platinum_native/scenery/")}):
            img=np.asarray(sprite(n))
            if ((img[:,:,:3].max(2)==0)&(img[:,:,3]==255)).sum()>100:cast_shadows.append(n)
        if cast_shadows:self.art["shadow_models"]=cast_shadows
        else:self.art.pop("shadow_models",None)
        for w in self.warps:
            x,y=w["at"]
            if w.get("trigger")=="door":
                self.targets.add((x,y+1))
                self.reserved.add((x,y+1))
            else:self.targets.add((x,y))
        self.substrate=None
        self.depth=[]
        self.road_requests=[]
        self.voyages=[]

    def retire_sheet(self,*models):
        """Drop water rectangles from the prop pass, retaining their raw
        registration for builds from either old or already-updated maps."""
        def active(row):return row[0].split("/")[-1][:8] not in models
        items=self.art["p"]+self.art.get("water_sources",[])
        self.art["water_sources"]=[row for row in items if not active(row)]
        self.art["p"]=[row for row in items if active(row)]
        self.props=[row for row in self.props if active(row)]
        if not self.art["water_sources"]:raise ValueError((self.id,models))

    def preserve(self,*rects):
        """A cliff, bridge, track, shore or animated field surface."""
        for l,t,r,b in rects:self.expose[max(0,t):b+1,max(0,l):r+1]=True

    def existing(self,*rects):
        """Include a painted bridge, passage or flight of steps in the walk
        without covering its native drawing."""
        for l,t,r,b in rects:
            self.keep[max(0,t):b+1,max(0,l):r+1]=True

    def paving(self,*rects):
        """Continue a surface underneath solid scenery and on both sides of stairs.
        Doesn't change walkability or cover legible water and event tiles."""
        for l,t,r,b in rects:
            self.underlay[max(0,t):b+1,max(0,l):r+1]=True

    def repaint(self,*rects):
        for l,t,r,b in rects:self.deposit[max(0,t):b+1,max(0,l):r+1]=True

    def roadbed(self,*rects):
        # Use this in an existing stone plaza. Only the requested area changes.
        for l,t,r,b in rects:
            self.corners[max(0,t):b+1,max(0,l):r+1]=True

    def doormat(self,x,y,kind="cocoa"):
        """A small sill immediately below the native door, leaving the route clear."""
        if not self.inside((x,y)) or not self.dry[y,x] or self.step[y,x]:
            self.problems.append(("wet or obstructed doorstep",x,y))
            return
        self.mats.append((x,y,kind))

    def arrow(self,x,y,face):
        if (x,y) not in self.ports or not self.dry[y,x]:
            self.problems.append(("unmatched arrow",x,y))
            return
        self.arrows.append((x,y,FACES.index(face)))

    def doors(self,*points,length=2,material=None,mat="cocoa"):
        for x,y in points:
            if (x,y) not in self.ports:raise ValueError((self.id,"unknown door",x,y))
            self.lane(2,(x,y+1),(x,y+length),k=material)
            self.doormat(x,y+1,mat)

    def boundary(self):
        groups={}
        for w in self.warps:
            face=w.get("trigger")
            if face not in FACES or w.get("source_warp")=="ledge_scree":continue
            x,y=w["at"]
            if self.inside((x,y)) and self.dry[y,x] and not self.step[y,x]:
                groups.setdefault((face,w["to"]["map"]),[]).append((x,y))
        for (face,name),pts in groups.items():
            marked=[pt for pt in pts if self.is_lane(pt) and not self.expose[pt[1],pt[0]]]
            mid=sorted(marked or pts)[len(marked or pts)//2]
            self.arrow(*mid,face)

    def ornament(self,key,x,y,*,offset=None):
        """A physical object must use existing collision, never cover a scripted mark."""
        obj=raw_prop(key,x,y,offset)
        l,t,r,b=footprint(obj)
        body=cells(l,t,r,b)
        feet=cells(l,b,r,b)
        if body & self.reserved or not feet<=self.hard or any(not self.inside(q) or self.wet[q[1],q[0]] for q in feet):
            self.problems.append(("unsuitable decoration",key,x,y))
        self.cover.update(body)
        self.additions.append(obj)
        self.props.append(obj)

    def counter(self,*tiles):
        """Talk across one blocked tile, without opening the barrier."""
        grid=self.data["physics"].setdefault("counter",[[0]*self.w for _ in range(self.h)])
        for x,y in tiles:
            if not self.inside((x,y)) or not self.fixed[y,x] or self.wet[y,x]:
                self.problems.append(("invalid counter",x,y))
                continue
            grid[y][x]=1

    def hedge(self,kind,*rects):
        for rect in rects:
            for x,y in sorted(cells(*rect)):
                if not self.inside((x,y)) or self.wet[y,x] or not self.fixed[y,x] or (x,y) in self.reserved:
                    self.problems.append(("railing outside fence line",x,y))
                    continue
                self.fences[(x,y)]=kind

    def linking(self,points):
        """Record a pair or sequence of landmarks that must share a marked path."""
        self.road_requests.append(points)

    def sail(self,*points):
        """Verify the entry bank, portages and return landing under Surf."""
        for x,y in points:
            if not self.inside((x,y)) or not (self.wet[y,x] or self.dry[y,x]):
                self.problems.append(("invalid channel",x,y))
        self.voyages.append(points)

    def prepare(self):
        if self.region in ("bw","b2"):
            from . import depots
            depots.fit(self)
            from .mainstreet import set_fronts
            set_fronts(self)
            from . import twin_pass
            twin_pass.prepare(self)
            from . import harbour_walk
            harbour_walk.prepare(self)
            from . import treeline
            treeline.prepare(self)
            from . import streetside
            streetside.prepare(self)
        if self.region=="sinnoh":
            from .junctions import apron,sight
            apron(self)
            sight(self)
            from . import outcrops,ridgeways
            monuments.spills(self)
            outcrops.prepare(self)
            ridgeways.prepare(self)
            porches.roots(self)
            if hasattr(self,"rim_posts"):self.depth.append(self.rim_posts)
        self.warpcells=self.ports
        self.cast=self.guests
        self.interactions={tuple(n["at"]) for n in self.objects if "at" in n}
        self.inbound=self.targets
        # A signed itinerary may deliberately go through tall grass. The
        # vegetation is never painted over, converted to a free road, or
        # removed from the game's encounter or collision grids.
        through=self.dry & self.encounters & (self.road!="") & self.cross_grass
        legal=self.dry & ~self.step & ~self.expose
        paint=legal
        if hasattr(self,"scree"):
            paint=legal | (through & self.scree & ~self.expose)
        self.road[~paint]=""
        # A single leftover road pixel in a garden is not a footpath.
        segments,n=ndimage.label((self.road!="")|through)
        area=np.bincount(segments.ravel())
        solo=coords((self.road!="")&(area[segments]==1))
        for x,y in solo-self.targets:self.road[y,x]=""
        reserved=self.reserved|self.cover
        self.accents={pt:k for pt,k in self.accents.items() if self.inside(pt) and
            legal[pt[1],pt[0]] and not self.is_lane(pt) and pt not in reserved and not self.keep[pt[1],pt[0]]}
        self.tiles=np.zeros_like(self.land,np.uint8)
        self.tiles[self.fixed]=1
        self.tiles[self.wet]=2
        self.tiles[self.encounters]=11
        if self.yards:
            self.deposit|=legal
        self.deposit|=self.corners & legal
        self.deposit|=self.road!=""
        self.deposit[self.expose|self.step|self.wet|self.fixed]=False
        for pt in self.accents:self.deposit[pt[1],pt[0]]=True
        self.deposit|=self.underlay & ~self.wet & ~self.step & ~self.expose
        if self.reveal_water:
            self.deposit|=self.wet & ~self.expose
        self.deposit[self.keep]=False
        # A path may cross local triggers but never cut over a wall, water, a
        # trainer stage or the middle of an encounter patch.
        self.paths=(self.road!="")|through
        if hasattr(self,"visit"):self.paths|=self.visit
        self.network=coords(self.paths)
        if hasattr(self,"grass_spur"):
            x,y,r,b=self.grass_spur
            self.road[y:b+1,x:r+1]=""
        if getattr(self,"rural",False):
            # Keep the walking survey across encounters. Gravel confined
            # to one or two open cells in a grass plot reads as broken
            # paving. Continue the turf instead, except at real entrances.
            visible,_=ndimage.label(self.road!="")
            protected={visible[y,x] for x,y in self.ports}|{visible[y,x] for x,y,_ in self.mats}
            small=(np.bincount(visible.ravel())[visible]<5)&(visible>0)
            self.road[small&~np.isin(visible,list(protected))]=""
        active=self.paths.copy()
        for w in self.warps:
            if w.get("trigger") in FACES:continue
            x,y=w["at"]
            if self.inside((x,y)):active[y,x]=False
        components,_=ndimage.label(active)
        for request in self.road_requests:
            current=0
            for x,y in request:
                label=int(components[y,x])
                if label==0 or current and label!=current:
                    self.problems.append(("route break",request[0],(x,y)))
                current=current or label
        self.walk=coords(self.dry)
        self.full=self.walk
        for x,y,kind in self.mats:
            if not self.is_lane((x,y)) and (x,y) not in self.skip_path:
                self.problems.append(("doorway without a lane",x,y))
        if self.network & self.hard:self.problems.append(("path flooded",len(self.network&self.hard)))
        missing=self.expose & (self.road!="")
        if np.any(missing):self.problems.append(("protected route",int(missing.sum())))

    def jamb(self,x,y):
        """Screen y where the visible facade meets the paving.
        Some source models end a whole cell north of their door marker.
        Inspect only the pixels in the door opening, not the roof overhang.
        """
        u,v=x*16+8,y*16
        limit=0
        for key,px,py,(ax,ay) in self.props:
            if abs(x-px)>8 or abs(py-y)>4 or key=="sign" or key in porches.TREES:continue
            img=sprite(key)
            l,t=px*16+8-ax,(py+1)*16-ay
            if img.width<16 or not l+4<=u<l+img.width-4:continue
            # Ground shadows extend farther than the visible doorstep.
            # Do not let their alpha stretch the sill into the street.
            column=img.getchannel("A").crop((u-l-3,0,u-l+4,img.height))
            bb=column.point(lambda a:255 if a>=128 else 0).getbbox()
            if bb and -21<=t+bb[3]-v<=8:
                limit=max(limit,t+bb[3])
        return limit or v

    def draw_layer(self):
        pic=self.render()
        mask=Image.fromarray(self.deposit.astype(np.uint8)*255).resize(pic.size,Image.Resampling.NEAREST)
        pic.putalpha(mask)
        if self.substrate:pic=self.substrate(self,pic)
        draw=ImageDraw.Draw(pic)
        for x,y,kind in self.mats:
            u,v=16*x+8,self.jamb(x,y)
            # Continue the path from the sprite's feet to the first walkable
            # cell. No mat floating on a patch of grass in front of a building.
            material=self.road[y,x] or self.path
            swatch=surface(material)
            for start in range(v,16*y+10,16):
                strip=swatch.crop((0,0,16,min(16,16*y+10-start)))
                pic.paste(strip,(u-8,start))
            ink,body,trim={"cocoa":("#654e43","#ae7055","#e6ba7e"),
                "slate":("#464859","#6a8286","#c5d7c6"),
                "snow":("#567280","#8bb6c3","#dcf8ff"),
                "rose":("#77474d","#b5605c","#ffdb96")}[kind]
            draw.rectangle((u-9,v,u+8,v+4),fill=body,outline=ink)
            draw.line((u-7,v+1,u+6,v+1),fill=trim)
        for x,y,d in self.arrows:
            u,v=x*16+8,y*16+8
            dx,dy=VECTORS[d]
            for step in (-3,2):
                for shift,color in [(1,"#6c6250"),(0,"#fffaec")]:
                    draw.line([(u+dx*(step+a)-dy*b,v+dy*(step+a)+dx*b+shift)
                               for a,b in ((-2,-4),(1,0),(-2,4))],fill=color,width=2)
        for (x,y),kind in self.fences.items():
            links=sum(1<<i for i,n in enumerate(adjacent((x,y))) if self.fences.get(n)==kind)
            pic.alpha_composite(rail(kind,links,speckle(x,y,self.salt)%8),(x*16,y*16))
        for fn in self.depth:fn(pic)
        if self.region=="sinnoh":
            from .profile import endpoints
            from .estuaries import coast
            coast(self,pic)
            from . import shallows, groves
            groves.undergrowth(self,pic)
            shallows.finish(self,pic)
            if self.id=="sinnoh_stark":
                from .volcanic_rim import crater
                crater(self,pic)
            endpoints(self,pic)
            from . import threshold_paving
            threshold_paving.finish(self,pic)
        if self.region in ("bw","b2") and self.art.get("neighbours"):
            from .tideways import shore
            shore(self,pic)
            from .borders import finish
            finish(self,pic)
            if self.id=="b2_virbank":
                from .matrix_links import studio_door
                studio_door(pic,0)
        if self.region in ("bw","b2"):
            from .waterline import trim
            trim(self,pic)
            from . import windbreaks
            windbreaks.finish(self,pic)
        if self.region=="kalos":
            from .woodland_routes import brooks
            brooks(self,pic)
        from .impressions import record
        record(self,pic)
        return pic
