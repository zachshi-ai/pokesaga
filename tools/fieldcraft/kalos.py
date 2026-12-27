"""Kalos. Lay out walks from the return side of a door, not from the
projected centre of its old 3D model. Coordinates use the field grid.
"""
from collections import defaultdict
from functools import lru_cache
import json
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .native import street,coords
from .districts import reset,fixture,rail,notice,building
from .karst import snug
from .plan import ROOT,cells,raster,adjacent,raw_prop,footprint,VECTORS,FACES
from .tiles import BOND,WET,sprite,surface,rail as fence,speckle


@lru_cache(None)
def index():
    def data(file):return json.loads((ROOT/("content/kalos_"+file+".json")).read_bytes())
    live=defaultdict(set)
    scenes=defaultdict(dict)
    for e in data("campaign")["events"]:
        mid=e["map"]
        if e.get("positions"):scenes[mid][e["id"]]=e["positions"]
        else:
            live[mid].add(e["anchor"])
            for i in range(len(e.get("guests",[]))):live[mid].add("guest"+str(i+1))
        if e.get("resident"):live[mid].add(e["anchor"])
    for e in data("side")["events"]:
        for destination in e.get("hiding_places",[e["map"]]):live[destination].add(e["anchor"])
    for name in ("zone_71 zone_18 zone_52 zone_162 zone_26 center_shalour center_coumarine center_laverre "
                 "center_dendemille center_anistar zone_42 center_snowbelle hotel zone_125").split():
        live["kalos_"+name].add("guest5")
    return live,scenes,data("pickups"),data("route_trainers")


# When both maps have a south lip, the imported door convention put
# the player a square *behind* the return threshold. One step north
# immediately bounced the player back. Land inside the destination.
RETURNS={
    ("forest","3"):(69,39,"up"),
    ("santalune","3"):(45,6,"down"),
    ("3","santalune"):(85,83,"up"),
    ("santalune","4"):(82,124,"up"),
    ("4","santalune"):(83,40,"down"),
    ("santalune","22"):(4,44,"right"),
    ("22","santalune"):(101,44,"left"),
    ("chamber_emptiness","22"):(62,58,"down"),
    ("22","chamber_emptiness"):(16,35,"up"),
}


MATCHES={}


def outlets(a,b,*pairs,reverse=None):
    """A street, path or stair with more than one distinct return lane.
    Preserve the exit metadata and imported order in both directions."""
    assert not reverse or sorted(reverse)==list(range(len(pairs)))
    if (a,b)in MATCHES or (b,a)in MATCHES:raise ValueError((a,b))
    MATCHES[a,b]=pairs
    MATCHES[b,a]=[(pairs[i][1],pairs[i][0])for i in (reverse or range(len(pairs)))]


def remap_rows(src,doc):
    for (origin,dst),pairs in MATCHES.items():
        if src!=origin:continue
        rows=[w for w in doc["warps"]if w["to"]["map"]=="kalos_"+dst]
        if not rows or len(rows)>len(pairs):
            raise ValueError((src,dst,len(rows),len(pairs)))
        while len(rows)<len(pairs):
            copy=dict(rows[0],to=dict(rows[0]["to"]),source_warp=f"lane_{dst}_{len(rows)}")
            rows.append(copy)
            doc["warps"].append(copy)
        for w,(u,v) in zip(rows,pairs):
            x,y,f=u
            if (src,dst) in PORTS or (src,dst) in RETURNS:raise ValueError((src,dst))
            a,b,g=v
            i=FACES.index(g)
            dx,dy=VECTORS[i]
            w["at"]=[x,y]
            w["to"].update(at=[a-dx,b-dy],facing=FACES[(i+2)%4])


PORTS={}
BROAD=set()


def extra_lanes(src,dst):
    x,y,f=PORTS[src,dst]
    a,b,g=RETURNS[src,dst]
    dx,dy=VECTORS[FACES.index(f)]
    i,j=VECTORS[FACES.index(g)]
    for side in (-1,1):
        yield [x-side*dy,y+side*dx],[a-side*j,b+side*i],side


def threshold(source,dest,x,y,face="up"):
    """Tie a new frontage to its exit in the opposite map. The reverse
    trip never drops a player behind a door, even after a partial build."""
    key=source,dest
    if key in PORTS:raise ValueError(key)
    PORTS[key]=(x,y,face)
    d=FACES.index(face)
    a,b=VECTORS[d]
    RETURNS[dest,source]=(x-a,y-b,FACES[(d+2)%4])


def move_portals(mid,doc):
    remap_rows(mid[6:],doc)
    reset(mid,doc)
    doc["objects"]=[o for o in doc["objects"] if not o.get("street_gate")]
    doc.pop("kalos_ramps",None)
    doc.pop("kalos_casting",None)
    doc.pop("kalos_ride",None)
    doc["physics"].pop("saddle",None)
    if doc.pop("kalos_sockets",None):
        for key in ("strength_pits","hole"):doc["physics"].pop(key,None)
    doc["warps"]=[w for w in doc["warps"] if not w.get("boulevard_lane")]
    for w in doc["warps"]:
        key=mid[6:],w["to"]["map"][6:]
        if key in PORTS:
            x,y,_=PORTS[key]
            w["at"]=[x,y]
    for w in doc["warps"][:]:
        key=mid[6:],w["to"]["map"][6:]
        if key not in BROAD:continue
        for origin,arrival,index in extra_lanes(*key):
            doc["warps"].append(dict(w,at=origin,to=dict(w["to"],at=arrival),
                source_warp=str(w["source_warp"])+"_lane"+str(index),boulevard_lane=index))


def coordinate_exits(published):
    """An interior with no art changes still leads to its own door."""
    from .native import local
    from .plan import write_json
    keys={k[6:] for k in published if k.startswith("kalos_")}
    for src,dest in sorted(RETURNS):
        if (src,dest) in BROAD and (dest in keys)!=(src in keys):
            # Other districts already have matching side lanes. Only a new
            # pair needs to be compiled together.
            continue
        if dest not in keys or src in keys:continue
        f=local("kalos",src)
        doc=json.loads(f.read_bytes())
        x,y,face=RETURNS[src,dest]
        chosen=[w["to"] for w in doc["warps"] if w["to"]["map"]=="kalos_"+dest]
        if not chosen:raise ValueError((src,dest,"no return"))
        for t in chosen:t.update(at=[x,y],facing=face)
        write_json(f,doc)
    from .wayposts import label_exits
    label_exits(keys)


@lru_cache(None)
def landings():
    from .native import local
    found=defaultdict(set)
    for f in sorted(local("kalos","").parent.glob("*.json")):
        doc=json.loads(f.read_bytes())
        remap_rows(f.stem[6:],doc)
        for w in doc["warps"]:
            t=w["to"]
            if len(t.get("at",[]))!=2:continue
            key=f.stem[6:],t["map"][6:]
            found[t["map"]].add(tuple(RETURNS.get(key,t["at"])[:2]))
    for src,dst in BROAD:
        found["kalos_"+dst].update(tuple(to) for _,to,_ in extra_lanes(src,dst))
    return found


def quarter(keys,base="lawn",path="trail",*,kind="outdoor"):
    def register(fn):
        @street("kalos",keys,base,path,survey=move_portals)
        def install(p):
            m=p.data
            zone=m['kalos_zone']
            live,scenes,items,trainers=index()
            p.attendees=set(live[p.id])
            if zone in [110,117,126,135,140,141,146]:p.attendees.add("guest4")
            if m.get("kalos_center"):p.attendees.update(["nurse","mart"])
            p.parties=parties=trainers.get(p.id,trainers.get(str(zone),[]))
            p.attendees.update("trainer"+str(i+1) for i in range(len(parties)))
            p.scripted=dict(scenes[p.id])
            p.pick={tuple(r["at"]) for r in items.get(p.id,[])}
            p.art.pop("prop_cycles",None)
            p.paired_props=[]
            p.artists=[]
            p.swimmers=set()
            p.arrivals=landings().get(p.id,set())
            for w in p.warps:
                t=w["to"]
                key=p.id[6:],t["map"][6:]
                if key in RETURNS:
                    x,y,face=RETURNS[key]
                    t.update(at=t["at"] if w.get("boulevard_lane") else [x,y],facing=face)
            p.support=set()
            p.interior=kind=="inside"
            m["kalos_cycling"]=kind=="outdoor" and base not in ("cave","cavern","stone","shale")
            p.stage=[]
            p.access={}
            p.door_art=[]
            p.rebuilt=False
            p.islands=False
            p.decorative=patch(p)
            p.routes_only=kind=="survey"
            p.cross_grass=True
            p.rural=not p.interior
            p.trails=[]
            m.pop("street_refuges",None)
            m.pop("kalos_staging",None)
            m.pop("kalos_facades",None)
            m.pop("kalos_trainer_facing",None)
            pin(p)
            fn(p)
            close(p)
        return fn
    return register


def pin(p,*,spawn=None,meet=None,stage=None,train=None,**anchors):
    """Move only the listed duties. A scripted party can share a spot with
    a later, mutually exclusive event. Reserve both for terrain design."""
    if spawn is not None:
        p.spawn=tuple(spawn)
        p.data["spawn"]=list(spawn)
    if meet:
        for i,q in enumerate(meet):anchors["guest"+str(i) if i else "story"]=q
    if stage:
        for key,pts in stage.items():
            p.data.setdefault("kalos_staging",{})[key]=[list(v) for v in pts]
            p.scripted[key]=pts
    if train is not None:
        assert len(train)==len(p.parties),(p.id,len(train),len(p.parties))
        for i,record in enumerate(train):
            x,y,face=record
            anchors["trainer"+str(i+1)]=(x,y)
            p.data.setdefault("kalos_trainer_facing",[]).append(face)
    h=p.data["kalos_anchors"]
    h.update({k:list(v) for k,v in anchors.items()})
    p.guests={tuple(h[k]) for k in p.attendees if k in h}|{tuple(r["at"])for r in p.npcs}
    for group in p.scripted.values():p.guests.update(map(tuple,group))
    p.reserved=p.ports|p.guests|{p.spawn}|p.pick|{tuple(r["at"])for r in p.objects}
    p.reserved.update(p.arrivals)
    p.reserved.update(p.targets)


def patch(p,*rects):
    mask=np.zeros((p.h,p.w),bool)
    for x,y,r,b in rects:mask[max(0,y):b+1,max(0,x):r+1]=True
    return mask


def strip(p,width,*pts):return raster(p.w,p.h,"line",pts,width).copy()
def poly(p,*pts):return raster(p.w,p.h,"polygon",pts).copy()
def oval(p,*rects):
    mask=patch(p)
    for rect in rects:mask|=raster(p.w,p.h,"ellipse",rect)
    return mask


def route(p,width,*pts,k=None):
    if k in ("trail","brick","dirt") and p.path in BOND:
        # A garden path stops at the kerb. Its endpoint is often given
        # on the centre line of the avenue as a convenient routing anchor.
        ink=strip(p,width,*pts)
        p.road[ink&~np.isin(p.road,tuple(BOND))]=k
    elif k=="dirt" and p.path=="trail":
        p.road[strip(p,width,*pts)&(p.road=="")]=k
    else:p.lane(width,*pts,k=k)
    p.trails.extend(pts)


def habitat(p,mask,kind="grass"):
    if kind!="grass":
        p.data["physics"][kind]=mask.astype(int).tolist()
    p.encounters|=mask
    p.step|=mask


def layout(p,ground,*,water=None,bank="bank",liquid="water",grass=None,forest=None,trees="tree"):
    """Build a continuous grade. No impassable tile is unmarked ground."""
    p.rebuilt=True
    p.data.pop("street_disjoint",None)
    p.encounters.fill(False)
    p.step.fill(False)
    ph=p.data["physics"]
    for k in ("yellow_flowers","red_flowers","purple_flowers","rough_terrain","ambush_bush","ambush_dust","ambush_shadow","grass","water"):ph.pop(k,None)
    p.wet=patch(p) if water is None else water
    p.dry=ground&~p.wet
    p.substrate_floor=p.dry.copy()
    p.fixed=~(p.dry|p.wet)
    p.hard=coords(~p.dry)
    p.land[p.fixed]=bank
    p.land[p.wet]=liquid
    if grass is not None:habitat(p,grass&p.dry)
    if forest is not None:woods(p,forest&p.fixed,trees)


def woods(p,mask,kind="tree"):
    """Trees have an opaque foot on the boundary and a crown over its own
    upper bank. Conserve sightlines on the north lip and by doorsteps."""
    from .nursery import crown,stand,undergrowth,pollard
    from .woodland_routes import forest
    ice=kind=="snow"
    old=sprite("res://assets/switch_fields/props/snowtree.png") if ice else None
    low_trees={}
    p.land[mask]="drift" if kind=="snow" else "pine"
    def canopy(pic):
        # An irregular rim uses small shrubs where two bases would not fit.
        inside=ndimage.binary_erosion(mask)
        filled=patch(p)
        skip=p.cover|p.reserved
        for y in range(1,p.h):
            row=(y//2+p.salt)%2
            for x in range(row,p.w-1,2):
                if not mask[y,x] or not mask[y,x+1]:continue
                rim=y+1==p.h or not mask[y+1,x] or not mask[y+1,x+1]
                if not rim and y%2==0:continue
                if (x,y) in skip or (x+1,y) in skip:continue
                if not mask[y-1,x] or not mask[y-1,x+1]:continue
                if y>1 and (not mask[y-2,x] or not mask[y-2,x+1]):continue
                k=stand(p,x,y,ice)
                v=speckle(x,y,p.salt)
                art=forest(p,x,y,k,old if ice else crown(k))
                if rim and v%5==2:
                    if k not in low_trees:low_trees[k]=pollard(k,False)
                    art=low_trees[k]
                if art.width>32:raise ValueError((kind,art.size))
                pic.paste(art,(x*16+16-art.width//2,y*16+16-art.height),art)
                filled[y-1:y+1,x:x+2]=True
        low=mask&~inside&~filled
        for x,y in sorted(coords(low)):
            if (x,y) in p.support or (x,y) in p.cover:continue
            if ice:
                # An irregular edge is still deep snow and vegetation,
                # not a stray post or a run of fences through the trees.
                d=ImageDraw.Draw(pic)
                a=x*16;b=y*16
                for i,j in [(4,7),(10,6),(7,10)]:
                    u=a+i;v=b+j+speckle(x+i,y,71)%2
                    d.ellipse((u-5,v-5,u+5,v+4),fill="#5c7d81",outline="#526181")
                    d.arc((u-4,v-4,u+4,v+3),20,150,fill="#9cbdba",width=2)
                    d.ellipse((u-4,v-6,u+4,v),fill="#b9d7ef",outline="#8da7c2")
                    d.line((u-3,v-4,u,v-5,u+2,v-4),fill="#fbffff",width=2)
            else:
                chip=undergrowth(stand(p,x,y),speckle(x,y,4)%9)
                pic.paste(chip,(x*16,y*16),chip)
    p.feature(canopy)


def resident(p,x,y,gfx,name,line,face="down"):
    if not p.dry[y,x] or (x,y)in p.reserved:raise ValueError((p.id,'resident',name,x,y))
    if not (ROOT/"assets/npc"/(gfx+".png")).is_file():raise KeyError(gfx)
    p.npcs.append(dict(at=[x,y],name=name,local_id=f"street_{x}_{y}",
                       facing=face,gfx=gfx,lines=[line],street_resident=True))
    p.guests.add((x,y))
    p.reserved.add((x,y))


def marker(p,x,y,face,to=None):
    """Mark the actual boundary. Keep a free approach on the return side."""
    if (x,y) not in p.ports:raise ValueError((p.id,x,y))
    if to and not any(w["to"]["map"]=="kalos_"+to and w["at"]==[x,y] for w in p.warps):
        raise ValueError((p.id,"wrong boundary",x,y,to))
    dx,dy=VECTORS[FACES.index(face)]
    p.access[(x,y)]=(x-dx,y-dy)
    if p.dry[y,x]:p.arrow(x,y,face)
    if to and (p.id[6:],to)in BROAD:runout(p,x,y,face)


def signs(p,*points):
    for x,y,text in points:notice(p,x,y,text)


def place(p,key,*pts,**opts):
    for x,y in pts:fixture(p,key,x,y,**opts)


def field_greens(p):
    """Grass, blossom patches and scree are encounter cells, never verge detail."""
    if not p.encounters.any():return
    key={"drift":"snow","snow":"snow","fern":"shade","pine":"shade","moss":"shade"}.get(p.base,"green")
    ph=p.data["physics"]
    colors={
        "yellow_flowers":("#f6d758","#fff3ae","#bc7438"),
        "purple_flowers":("#ad87df","#e7bcfb","#6c5099"),
        "red_flowers":("#ee6751","#ffb2a2","#ac4155")}
    for x,y in coords(p.encounters):
        if not p.dry[y,x]:raise ValueError((p.id,'wet grass or fence',x,y))
        if ph.get("rough_terrain") and ph["rough_terrain"][y][x]:continue
        if "wild_any" not in ph and not any(ph.get(typ) and ph[typ][y][x] for typ in ("ambush_bush","ambush_shadow","ambush_dust")):
            p.habitat[x,y]=key
    def flowers(pic):
        d=ImageDraw.Draw(pic)
        for field in ("ambush_bush","ambush_dust","ambush_shadow"):
            if field not in ph or (field=="ambush_shadow" and p.art.get("flight_shadows")):continue
            for x,y in sorted(coords(np.array(ph[field]))):
                u,v=x*16+8,y*16+8
                if field=="ambush_bush":
                    for i,j in [(-4,2),(4,2),(0,-3)]:
                        d.ellipse((u+i-4,v+j-4,u+i+3,v+j+3),fill="#438f44",outline="#255741")
                        d.line((u+i-2,v+j-2,u+i,v+j-3,u+i+1,v+j-2),fill="#9ad963",width=2)
                        d.point((u+i+1,v+j),fill="#ffeeb5")
                elif field=="ambush_dust":
                    for i,j in [(-4,-1),(4,1),(0,4),(1,-5)]:
                        d.arc((u+i-4,v+j-2,u+i+3,v+j+2),80,335,fill="#cbb393",width=2)
                        d.point((u+i,v+j-1),fill="#f5d9bd")
                else:
                    d.ellipse((u-7,v-4,u+6,v+5),fill="#4f4454",outline="#6b5e6f")
                    d.arc((u-5,v-2,u+4,v+2),170,370,fill="#352e47",width=2)
        for field,(c,lit,dark) in colors.items():
            if not ph.get(field):continue
            for x,y in sorted(coords(np.array(ph[field]))):
                for i,j in ((4,6),(11,3),(9,12)):
                    u=x*16+i;v=y*16+j+speckle(x+i,y+j,6)%2
                    d.line((u-2,v+1,u+2,v+1),fill=dark,width=2)
                    d.line((u-2,v,u+2,v),fill=c,width=2)
                    d.line((u-1,v-2,u+1,v-2),fill=lit,width=2)
                    d.point((u,v),fill="#ffef9c")
    if ph.get("rough_terrain") and not p.data.get("kalos_ride") and not getattr(p,"rough_painted",False):
        from .calanques import loose_stone
        loose_stone(p,np.asarray(ph["rough_terrain"],bool),p.road!="")
    p.depth.append(flowers)


def close(p):
    from .nursery import align
    from .woodland_routes import verges
    verges(p)
    if p.interior:
        from .hallmarks import reception_halls
        reception_halls(p)
        from .kalos_crafts import workshops
        workshops(p)
    if p.id in ("kalos_ambrette_aquarium","kalos_ambrette_fossil_lab","kalos_battle_chateau"):
        from .hallmarks import visitors
        visitors(p)
    from . import rosettes,fontaines,shelters
    shelters.fit(p)
    rosettes.finish(p)
    from .plinths import foundations,setbacks
    fontaines.fit(p)
    setbacks(p)
    align(p)
    if p.rebuilt:
        painted=np.isin(p.land,list(WET))
        error=(p.dry&painted)|(p.wet&~painted)
        if error.any():raise ValueError((p.id,"shore and terrain mismatch",sorted(coords(error))[:8]))
        for x,y in p.support:
            if p.road[y,x] in BOND:p.land[y,x]=p.road[y,x]
        ph=p.data["physics"]
        ph["collision"]=p.fixed.astype(int).tolist()
        if p.wet.any():ph["water"]=p.wet.astype(int).tolist()
        if p.encounters.any():ph["grass"]=p.encounters.astype(int).tolist()
        field_greens(p)
        p.data.pop("kalos_furnishings",None)
        p.data.pop("kalos_furniture_feet",None)
        if p.artists:
            p.data["kalos_furnishings"]=[m for m,_ in p.artists]
            p.data["kalos_furniture_feet"]=sorted(q for _,feet in p.artists for q in feet)
        def opaque(p,pic):
            pic.putalpha(255)
            return pic
        p.substrate=opaque
        snug(p,p.dry|p.wet,pad=getattr(p,"border",(6,7,6,5)))
        if p.door_art:
            p.depth.append(lambda im:foundations(p,im))
            p.data["kalos_facades"]=p.door_art
            city=p.data.get("kalos_cab")
            looks=[]
            for x,y,l,t,r,key in p.door_art:
                h=sprite(key).height
                # Keep the whole sill and a few steps of approach in frame.
                looks.append([x,y+2,max(8,r-l+6),8,min(92 if getattr(p,"palatial",False) else 60,max(20,h-69))])
            p.art["field_framing"]={"zoom":p.palatial if getattr(p,"palatial",False) else 1.36 if "prism_tower" in p.art else 1.32 if city and max(sprite(r[-1]).height for r in p.door_art)>155 else 1.44 if city else 1.64,
                                   "views":looks}
            from .entryways import avenue as frame_avenue
            frame_avenue(p)
        elif not p.interior:
            p.art["field_framing"]={"zoom":1.66 if p.w>=75 else max(1.8,480/(p.w*16))}
        if getattr(p,"scenic",None):
            p.art["field_framing"].setdefault("views",[]).extend(p.scenic)
            p.art["field_framing"]["zoom"]=getattr(p,"scenic_zoom",p.art["field_framing"]["zoom"])
    elif p.data.get("street_blocked"):
        p.data["physics"]["collision"]=p.fixed.astype(int).tolist()
    if p.rebuilt or p.data.get("street_blocked"):
        p.data.update(street_plan=1,street_actors=sorted(p.guests))
    # Warp triggers are sinks. The next step must always come from
    # the local neighbourhood, never from a guessed destination.
    floor=p.dry.copy()
    for w in p.warps:
        if w["trigger"] not in FACES:
            x,y=w["at"]
            floor[y,x]=False
    for n in p.npcs:
        x,y=n["at"]
        floor[y,x]=False
    for n in p.objects:
        if n.get("kind")=="sign":
            x,y=n["at"]
            floor[y,x]=False
    for gate in p.objects:
        if "street_gate" not in gate:continue
        stand=tuple(gate["street_gate"])
        x,y=stand
        if not p.inside(stand) or not floor[y,x] or stand in p.guests or stand in p.ports:
            raise ValueError((p.id,"obstructed approach",gate["kind"],gate["at"],stand))
    labels,count=ndimage.label(floor)
    valid=labels[p.spawn[1],p.spawn[0]]
    if not valid:raise ValueError((p.id,"invalid spawn",p.spawn))
    # A saved spot in an unused rendering margin is not a shortcut.
    # Split levels and interiors with stairs need explicit separate walks.
    p.visit=floor
    targets=p.pick|{p.spawn}|p.arrivals
    def clear(q):return p.inside(q) and floor[q[1],q[0]]
    def nearest(q):
        opts=[u for u in adjacent(q) if clear(u)]
        if p.data.get("frozen_floor"):
            opts=[v for v in opts if not ph["slide"][v[1]][v[0]]]
        if not opts:raise ValueError((p.id,"no adjacent square",q))
        return min(opts,key=lambda t:(t in p.guests,not p.is_lane(t),t[1]<=q[1],t))
    for w in p.warps:
        x,y=q=tuple(w["at"])
        if p.wet[y,x]:continue
        if w['trigger']=='door':u=(x,y+1)
        elif w['trigger'] in FACES:u=q
        elif q in p.access:u=p.access[q]
        else:u=nearest(q)
        if not clear(u):raise ValueError((p.id,q,'blocked approach',u))
        targets.add(u)
    for q in p.guests:
        if q in p.swimmers:
            if not p.wet[q[1],q[0]] or not any(p.wet[b,a] for a,b in adjacent(q)):raise ValueError((p.id,"stranded swimmer",q))
            continue
        if not p.inside(q) or not p.dry[q[1],q[0]] or q in p.ports or q in p.arrivals:
            raise ValueError((p.id,"misplaced actor",q))
        targets.add(nearest(q))
    for o in p.objects:
        if o.get("street_notice"):targets.add(nearest(tuple(o["at"])))
    h=p.data["kalos_anchors"]
    used=set(p.reserved)
    allowed=coords(labels==valid)-used
    # Reserve idle casting slots in the same room. No story or trainer
    # key can be moved by this pass.
    for name in sorted(h):
        if name in p.attendees or name in ("nurse","mart","pc"):continue
        q=tuple(h[name])
        if q not in allowed or not any(clear(n) for n in adjacent(q)):
            if not allowed:continue
            q=min(allowed,key=lambda u:((u[0]-q[0])**2+(u[1]-q[1])**2,u))
            h[name]=list(q)
        allowed.discard(q)
    marker_groups=defaultdict(set)
    for pt in targets:
        x,y=pt
        if p.wet[y,x] and pt in p.arrivals:continue
        if not clear(pt):
            if pt in p.pick:pt=nearest(pt)
            else:raise ValueError((p.id,"invalid destination",pt))
        marker_groups[labels[pt[1],pt[0]]].add(pt)
    for stops in marker_groups.values():
        at=min(stops&({p.spawn}|p.arrivals) or stops)
        order=[]
        stops=set(stops)
        while stops:
            stops.remove(at)
            order.append(at)
            if stops:at=min(stops,key=lambda q:(abs(q[0]-at[0])+abs(q[1]-at[1]),q))
        if len(order)==1:
            opts=[v for v in adjacent(order[0])if clear(v)]
            if not opts:raise ValueError((p.id,"isolated entry",order))
            order.append(opts[0])
        p.linking(order)
    if p.rebuilt and not p.data.get("street_disjoint"):
        # The back of an enclosed flower bed, an animal pen, or a buffer
        # between two woodland fences must not serve as a spawn location.
        # Keep the planted ground, but exclude it from foot traffic.
        usable,count=ndimage.label(floor|(p.wet&~p.decorative))
        main=usable[p.spawn[1],p.spawn[0]]
        for group in marker_groups.values():
            for x,y in group:
                if usable[y,x]!=main:raise ValueError((p.id,"stranded",x,y))
        protected=(floor&(usable!=main))|p.decorative
        if np.any(protected&p.encounters):raise ValueError((p.id,"enclosed grass",sorted(coords(protected&p.encounters))[:8]))
        for x,y in coords(protected):
            ph["collision"][y][x]=1
            if "water" in ph:ph["water"][y][x]=0
        p.visit&=~protected
    if p.rebuilt and len(marker_groups)>1 and not p.islands and not p.data.get("street_disjoint"):
        raise ValueError((p.id,'disconnected areas',list(map(sorted,marker_groups.values()))))


def front(p,mid,style,*,door=None,depth=None,mat="cocoa",pave=None,width=None):
    """The trigger is in the face of a full-height facade. Entry requires
    a north step from its sill. Crossing a pavement sideways stays outside."""
    link=[w for w in p.warps if w['to']['map']=="kalos_"+str(mid) and (not door or tuple(w['at'])==door)]
    if len(link)!=1:raise ValueError((p.id,mid,door,len(link)))
    w=link[0]
    x,y=q=tuple(w["at"])
    key="res://assets/street_layers/architecture/k_"+style[1:]+".png" if style.startswith("$") else (
        building(style[1:]) if style.startswith("@") else style)
    offset=(24,70) if style=="$mart" else None
    prop=raw_prop(key,x,y,offset)
    l,t,r,b=footprint(prop)
    if width is not None:l,r=x-width//2,x+(width-1)//2
    if depth is None:depth=min(5,b-t+1)
    foot=cells(l,y-depth+1,r,y)
    if foot&(p.arrivals|p.guests|p.pick|{p.spawn}):
        raise ValueError((p.id,mid,"doorbase",sorted(foot&(p.arrivals|p.guests|p.pick|{p.spawn}))))
    p.reserved.discard(q)
    if q in p.targets:p.targets.discard(q)
    fixture(p,key,x,y,depth=depth,anchor=offset,width=width)
    p.reserved.add(q)
    w["trigger"]="door"
    p.targets.add((x,y+1))
    p.access[q]=(x,y+1)
    p.reserved.add((x,y+1))
    p.doormat(x,y+1,mat)
    if pave:
        p.lane(2,(x,y+1),(x,y+2),k=pave)
    else:
        # Preserve the street or forecourt already running past this
        # door. Only fill bare cells in the short approach.
        apron=strip(p,2,(x,y+1),(x,y+2))
        apron_type=p.road[y+1,x] or p.road[y+2,x] or p.path
        p.road[apron&(p.road=="")]=apron_type
    p.door_art.append([x,y,l,y-depth+1,r,key])
    return x,y


def outdoor_fixtures(p,*,trees=(),lamps=(),seats=(),urns=()):
    place(p,"tree",*trees,width=2)
    place(p,"streetlamp",*lamps)
    place(p,"bench",*seats)
    place(p,"planter_compact",*urns)


def avenue(p,foot,park=(),sea=None,*,rim="bank",liquid="water",extra=(),level=None):
    """Opening the avenue, the front gardens, and the setbacks required
    by the landmarks in this block. Keep the intervening lots separate."""
    floor=ndimage.binary_dilation(p.road!="",iterations=foot) if foot else p.road!=""
    if len(park):floor|=park
    if len(extra):floor|=patch(p,*extra)
    if level is not None:floor&=level
    if sea is not None:floor&=~sea
    forest=~floor if rim=="grove" else None
    layout(p,floor,water=sea,forest=forest,bank="bank" if forest is not None else rim,liquid=liquid)


def replace_opening(p):
    # Four early fields used terrain pictures plus a separate prop pass.
    # The new layout provides both, and preserves script identities.
    p.art["p"]=[]
    p.props=[]
    p.objects[:]=[o for o in p.objects if o.get("kind")!="sign"]


def seat(p,x,y,lore):
    if not any(n[1:3]==[x,y] and n[0].endswith("/bench.png") for n in p.props):
        fixture(p,"bench",x,y)
    p.objects.append(dict(kind="sign",at=[x,y],text=lore,street_notice=True,bridge_seat=True,
                          seat_prompt="要和伙伴在长椅上歇一会儿吗？"))
    p.reserved.add((x,y))


def patio(p,x,y):
    """A small cafe table and two bentwood seats. The full underside
    blocks movement so the player cannot stride over a chair."""
    from .districts import support
    band=cells(x-2,y-1,x+1,y)
    support(p,band)
    p.cover.update(band)
    def cafe(pic):
        d=ImageDraw.Draw(pic)
        u,v=16*x,16*y
        tan,edge="#b3724c","#603f43"
        d.ellipse((u-31,v-3,u+31,v+14),fill="#9f8770")
        for side in [-1,1]:
            a=u+24*side
            for b in (a-4,a+4):
                d.line((b,v+3,b,v+11),fill=edge,width=2)
            d.rounded_rectangle((a-6,v-13,a+6,v+6),radius=3,fill=tan,outline=edge)
            d.rectangle((a-5,v-2,a+5,v+3),fill="#ba5047" if side<0 else "#42807e",outline=edge)
            for i in (-3,0,3):d.line((a+i,v-11,a+i,v-5),fill="#ffdf86",width=2)
        d.rectangle((u-4,v,u+4,v+12),fill=tan,outline=edge)
        d.line((u-9,v+12,u+9,v+12),fill=edge,width=2)
        for j,color in [(3,edge),(2,"#ce9563"),(1,"#9f6051"),(0,"#fbe6b5")]:
            d.ellipse((u-15,v-14+j,u+15,v+5+j),fill=color,outline=edge)
        d.rectangle((u-4,v-13,u+4,v+3),fill="#f0b59a")
        for j in range(-9,4,5):d.line((u-4,v+j,u+4,v+j),fill="#fff7d6")
        for i in (-8,8):
            d.ellipse((u+i-3,v-6,u+i+3,v),fill="#ecf1e8",outline=tan)
            d.rectangle((u+i-2,v-8,u+i+2,v-5),fill="#88c1b9",outline=edge)
        for i,j in ((0,-12),(-3,-9),(3,-9)):
            d.ellipse((u+i-2,v+j-3,u+i+2,v+j+1),fill="#ec6d46",outline="#934550")
            d.point((u+i,v+j-1),fill="#fffbb0")
    p.feature(cafe)


def cave(p,x,y,to,*,slope=(4,4,5),theme="limestone"):
    """The arched lip is centred on the warp, with a real rock cut
    joined to both sides. Keep the top and the brow on solid cells."""
    from .karst import BEDROCK
    from .tiles import STONE
    from .districts import support
    marker(p,x,y,"up",to)
    left,right,depth=slope
    rocks=set()
    for z in range(depth):
        for dx in range(-left,right+1):
            edge=left if dx<0 else right
            if p.id=="kalos_cyllage" and dx<=0 and z==depth-1:
                rocks.add((x+dx,y-z))
                continue
            if abs(dx)==edge and z>=depth-1:continue
            if depth>=5 and abs(dx)==edge-1 and z==depth-1:continue
            if z==0 and (not dx or (abs(dx)>1 and (abs(dx)*3+p.salt)%4==1 and abs(dx)==edge)):continue
            rocks.add((x+dx,y-z))
    support(p,rocks)
    if p.id in ("kalos_8","kalos_9","kalos_cyllage","kalos_village","kalos_18","kalos_22","kalos_victory"):
        if not hasattr(p,"cave_banks"):p.cave_banks={}
        p.cave_banks.update({q:"crag" if theme=="shale" else "bluff" for q in rocks})
    palette=BEDROCK[theme]
    frozen=theme=="glacier"
    def bluff(pic):
        d=ImageDraw.Draw(pic)
        tone="snowbank" if frozen else "crag" if theme=="shale" else "bluff" if p.id in ("kalos_8","kalos_9","kalos_cyllage") else "bank"
        edge,shade,stone,light,top=STONE[tone]
        # The open edge curves back into the hill at the ends. Several
        # narrow facets share one lip, with no wall-tile grid above it.
        a=x*16+8;b=y*16+14
        for i in range(x-left,x+right+1):
            low=y if i==x else max(j for k,j in rocks if k==i)
            high=min(j for k,j in rocks if k==i)
            v=speckle(i,low,142)
            cap=(low+1)*16-1
            u=i*16
            for j in range(high,low+1):
                if tone=="bank" and j<low-2:continue
                if getattr(p,"cave_banks",{}).get((i,j))==tone:continue
                pic.paste(surface(tone,(v+j)%7),(u,j*16))
            span=left if i<x else right
            for dx in [0,8]:
                q=u+dx
                side=abs(q+4-a)
                h=max(11,43-side*23//(span*16+8)+(v+dx//3)%5)
                h=min(h,cap-high*16-1)
                t=cap-h
                foot=cap-1-(v+dx)%3
                trim=5 if side>span*16 else 0
                first=not dx and i==x-left
                last=dx and i==x+right
                pts=[(q,t+2),(q+4,t),(q+7,t+1),(q+7,foot-trim),(q+3,foot),(q,foot-2)]
                d.polygon(pts,fill=shade)
                d.line((q,t+2,q+4,t,q+7,t+1),fill=light,width=3)
                d.line((q,t+4,q+4,t+2,q+7,t+3),fill=stone,width=2)
                d.polygon([(q+1,t+4),(q+4,t+3),(q+5,t+6),(q+4,foot-7),(q+2,foot-4)],fill=stone)
                d.line((q+1,t+5,q+2,t+h//3,q+1,foot-5),fill=light)
                d.line((q+7,t+4,q+6,t+h//2,q+7,foot-2),fill=edge if v%2 else shade)
                d.line((q,foot-2,q+3,foot,q+7,foot-trim),fill=edge,width=2)
                if h>23:
                    mid=t+h//2+(v+dx)%4
                    d.line((q+1,mid,q+5,mid-2,q+7,mid),fill=shade,width=2)
                    if v%3==2:d.line((q+1,mid+4,q+3,mid),fill=edge)
                if tone=="bank":
                    d.line((q,t+1,q+3,t,q+7,t+1),fill="#699c51",width=4)
                    d.line((q,t-1,q+4,t-2,q+7,t-1),fill="#b4d66a",width=2)
                    if v%3==1:d.line((q+3,t,q+4,t+6,q+3,t+8),fill="#577951",width=2)
                if frozen:
                    d.line((q,t,q+4,t-1,q+7,t),fill="#f7ffff",width=4)
                    d.polygon([(q,t+1),(q+2,t+6+v%5),(q+4,t)],fill="#d2faf9")
                if first:d.line((q,t+2,q,foot-2),fill=edge)
                if last:d.line((q+7,t+1,q+7,foot-2),fill=edge)
        if tone=="bank":
            shrub=sprite("tree")
            for dx in range(-left+1,right,2):
                if abs(dx)<2 and depth<5:continue
                if (x+dx,y-3) not in rocks:continue
                if any((x+dx+sx,y-4) in p.reserved or p.road[y-4,x+dx+sx] for sx in (-1,0,1)):continue
                pic.paste(shrub,(a+dx*16-shrub.width//2,b-37-shrub.height),shrub)
        if p.id in ("kalos_cyllage","kalos_9","kalos_8","kalos_22"):
            from .relief import ledge
            for i,j in ((-3,-3),(0,-4)) if p.id!="kalos_cyllage" else ((-3,-3),(-2,-5)):
                ledge(d,a+i*16,b+j*16,tone,speckle(x+i,y+j,13))
        # Flat threshold, dark throat, uneven stone cheeks and capstone.
        for w,c in [(20,palette[1]),(17,palette[4]),(14,palette[2]),(12,palette[0]),(10,"#111426")]:
            d.polygon([(a-w,b),(a-w,b-11),(a-w+3,b-w-8),(a-w//2,b-w-13),(a+2,b-w-15),
                       (a+w//2,b-w-14),(a+w-2,b-w-9),(a+w,b-13),(a+w,b)],fill=c)
        for sign in [-1,1]:
            for i in range(3):
                u=a+sign*(16-i);h=b-4-i*7
                d.rectangle((u-3,h-4,u+3,h+2),fill=palette[4],outline=palette[1])
                d.line((u-2,h-3,u+2,h-3),fill=palette[5])
        if frozen:
            for dx,n in [(-12,4),(-8,8),(-4,4),(2,6),(8,4),(12,9)]:
                d.polygon([(a+dx-2,b-28),(a+dx+2,b-28),(a+dx,b-28+n)],fill="#d7ffff")
        for i in range(2):
            d.rectangle((a-9-i,b-5+i*4,a+9+i,b-2+i*4),fill=palette[4],outline=palette[1])
            d.line((a-8-i,b-4+i*4,a+8+i,b-4+i*4),fill=palette[5])
        if to=="cave":
            from .dripstone import lamp
            upper=p.id=="kalos_cyllage" or (p.id=="kalos_7_west" and y<90)
            lamp(d,a-18,b-12,int(upper))
    p.depth.append(bluff)


def flowers(p,color,*beds):
    mask=patch(p,*beds)&p.dry&(p.road=="")&~p.encounters
    for x,y in p.reserved|p.cover:
        if p.inside((x,y)):mask[y,x]=False
    habitat(p,mask,color+"_flowers")


def cascade(p,x,y,r,b):
    """The two pools meet through a real, directional Waterfall lane."""
    from .promenades import waterfall
    assert not p.dry[y:b+1,x-1:r+2].any()
    assert p.fixed[y:b+1,x-1].all() and p.fixed[y:b+1,r+1].all(),p.id
    waterfall(p,x,y,r,b,[])
    from .springs import cascade as flowing
    flowing(p,x,y,r,b)


def lining(p,room,*,windows=(),north=(),south=(),palette=2):
    """Frame a non-rectangular gallery. The northern wall stands on two
    blocked rows. Side cutaways have an eight-pixel edge and a plinth."""
    from .habitation import DARK,INK,PALE,PALETTES,casement,doormat
    theme=PALETTES[palette]
    paper,edge,fabric,trim,mat=theme
    def walls(pic):
        d=ImageDraw.Draw(pic)
        outline=Image.fromarray((~room).astype(np.uint8)*255).resize(pic.size,Image.Resampling.NEAREST)
        pic.paste(DARK,(0,0,pic.width,pic.height),outline)
        for x,y in sorted(coords(room),key=lambda q:q[::-1]):
            u,v=x*16,y*16
            if y+1==p.h or not room[y+1,x]:
                d.rectangle((u,v+16,u+15,v+23),fill=edge)
                d.line((u,v+18,u+15,v+18),fill=trim,width=2)
            for dx,a in ((-1,u-9),(1,u+16)):
                if not p.inside((x+dx,y)) or not room[y,x+dx]:
                    d.rectangle((a,v,a+8,v+15),fill=edge)
                    d.rectangle((a+2,v,a+6,v+15),fill=trim)
                    d.line((a+2,v+1,a+6,v+1),fill=paper)
                    d.line((a+2,v+15,a+6,v+15),fill=edge)
            if y<1 or not room[y-1,x]:
                depth=16 if y>1 and room[y-2,x] else 32
                d.rectangle((u,v-depth,u+15,v-1),fill=edge)
                d.rectangle((u,v-depth+3,u+15,v-8),fill=paper)
                d.line((u,v-depth+3,u,v-8),fill=trim)
                d.line((u,v-6,u+15,v-6),fill=INK,width=2)
                d.line((u,v-4,u+15,v-4),fill=trim)
        for x,y,w in windows:casement(d,x*16+2,y*16-27,w*16-4,theme)
        for x,y in north:
            u=x*16+8;v=y*16
            d.rectangle((u-12,v-29,u+11,v-1),fill=fabric,outline=INK,width=2)
            d.rectangle((u-9,v-26,u+8,v-1),fill=DARK,outline=trim)
            d.line((u-11,v-28,u+10,v-28),fill=PALE)
            d.rectangle((u-10,v-1,u+9,v+2),fill=trim,outline=edge)
        for x,y in south:doormat(d,x,y,1,theme)
    p.feature(walls)


def obstacle(p,x,y,kind,access):
    """An optional spur has a visible obstacle. The gate can be tested
    before taking the normal circuit with access to the whole field."""
    if kind not in ("cut","rock") or (x,y) in p.reserved or not p.dry[y,x] or access not in adjacent((x,y)):
        raise ValueError((p.id,kind,x,y,access))
    p.objects.append(dict(kind=kind,at=[x,y],street_gate=list(access)))
    p.reserved.add((x,y))


def runout(p,x,y,face,width=3,railings=False,distance=18):
    """Extend the view past the seam. Only the arrow is a trigger.
    Stop at an edge, never paint over another walk or a second exit."""
    dx,dy=VECTORS[FACES.index(face)]
    half=width//2
    limit=half+int(railings)
    def draw(pic):
        bands=[]
        for i in range(-limit,limit+1):
            if abs(i)>half:
                key="piling" if railings is True else railings
                bands.append([fence(key,5 if dy else 10,j) for j in (0,1,2)])
            else:
                # Use the first full strip inside the road. It has kerbs
                # on the outside only and no gate arrows.
                l=(x-dx-dy*i)*16
                t=(y-dy+dx*i)*16
                bands.append([pic.crop((l,t,l+16,t+16))]*3)
        for k in range(1,distance+1):
            line=[(x+dx*k-dy*i,y+dy*k+dx*i)for i in range(-limit,limit+1)]
            if not all(p.inside(v) and v not in p.cover and v not in p.ports and not p.dry[v[1],v[0]] for v in line):break
            for j,(a,b)in enumerate(line):
                tile=bands[j][k%3]
                pic.paste(tile,(16*a,16*b),tile)
    p.depth.append(draw)


def pond(p,mask):
    """A fishing-only bank. It permits a cast through the same front
    tile as regular water without offering Surf or accepting a rider."""
    p.decorative|=mask
    p.data["kalos_casting"]=[list(q)for q in sorted(coords(mask&ndimage.binary_dilation(p.dry)))]


def socket(p,stone,hole):
    a,b=stone;x,y=hole
    start=(a+a-x,b+b-y)
    if stone not in adjacent(hole):raise ValueError((p.id,"distant socket",stone,hole))
    if any(q in p.reserved or not p.dry[q[1],q[0]] for q in (stone,hole,start)):
        raise ValueError((p.id,"no run-up",stone,hole,start))
    for q in adjacent(stone):
        if q not in (start,hole) and p.dry[q[1],q[0]]:
            raise ValueError((p.id,"side push",stone,q))
    p.data.setdefault("kalos_sockets",[]).append([stone,hole])
    p.objects.append(dict(kind="boulder",at=list(stone),street_gate=list(start)))
    p.reserved.update((start,stone,hole))
    ph=p.data["physics"]
    if not ph.get("strength_pits"):ph["hole"]=patch(p).astype(int).tolist()
    ph["hole"][y][x]=1
    ph.setdefault("strength_pits",[]).append([list(hole)])


def rise(p,l,t,r,b,left,right,kind="stone"):
    """Connect walkable stairs to both shoulders of the terrace. Keep
    exposed shoulders solid for their entire height. Each end returns
    to grade or meets a cliff, a facade, a hedge or a fence."""
    from .districts import support
    from .details import stairs
    for a,c in ((l-left,l-1),(r+1,r+right)):
        if a>c:continue
        support(p,cells(a,t,c,b))
    if not p.dry[t:b+1,l:r+1].all():raise ValueError((p.id,"blocked staircase",l,t))
    def terrace(pic):
        d=ImageDraw.Draw(pic)
        shade,stone,cap,glint,moss={
            "stone":("#635966","#97877b","#c8b99e","#ece0be","#898571"),
            "rock":("#714c43","#ad7357","#d69a69","#f1c98b","#9a7146"),
            "grass":("#5b5646","#9b7558","#729953","#adde74","#567f48"),
            "snow":("#516587","#92a6bf","#cee2ec","#f2fff9","#a1d0de"),
            "steel":("#384360","#72839d","#8994b8","#d5e5e7","#435671")
        }[kind]
        y=t*16;v=(b+1)*16-1
        for a,c in ((l-left,l-1),(r+1,r+right)):
            if a>c:continue
            u=a*16;w=c*16+15
            d.rectangle((u,y,w,v),fill=shade)
            for i,h in enumerate(range(y+3,v-2,8)):
                for j in range(u-11*(i%2),w,21):
                    x=max(j,u+1);z=min(j+19,w-1)
                    if z-x<1:continue
                    d.rectangle((x,h,z,min(v-2,h+6)),fill=stone)
                    d.line((x,h,z,h),fill=cap)
                    d.line((x,h+1,x,min(h+6,v-2)),fill=moss)
            for i in range(u,w,6):
                k=3+speckle(i,y,36)%4
                d.rectangle((i,y,min(w,i+5),y+k),fill=cap)
                d.line((i,y+k+1,min(w,i+5),y+k+1),fill=moss)
            d.line((u,y+1,w,y+1),fill=glint,width=2)
            for q in (u,w-4):
                d.rectangle((q,y,q+4,v-2),fill=moss,outline=shade)
                d.rectangle((q-1,y-1,q+5,y+4),fill=cap,outline=shade)
                d.line((q,y,q+4,y),fill=glint)
    p.feature(terrace)
    stairs(p,l,t,r,b)
