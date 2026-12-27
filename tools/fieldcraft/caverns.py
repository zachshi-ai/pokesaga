"""Sinnoh rock galleries.

Keep the matrix origins so that warps, pickups, followers and older saves
remain in the same coordinate frame. Don't turn the unpainted cells of a
DS matrix into a new floor. Static ladders and the two lips of a one-way
drop belong to distinct walking itineraries.
"""
from collections import defaultdict
from functools import lru_cache
import json

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from .native import street,coords
from .karst import BEDROCK,chamber,daylight,stair,steps,vein,lip,tooth
from .plan import ROOT,adjacent
from .tiles import speckle


@lru_cache(None)
def arrivals():
    by_map=defaultdict(set)
    for folder in ("platinum_native/maps","platinum_native/flower","regions/distortion/maps"):
        for path in sorted((ROOT/"content"/folder).glob("*.json")):
            for edge in json.loads(path.read_bytes()).get("warps",[]):
                dest=edge["to"]
                if "at" in dest:by_map[dest["map"]].add(tuple(dest["at"]))
    return by_map


def exclude_void(doc,*,keep=(),exclude=(),single=False):
    ph=doc["physics"]
    blocked=np.array(ph["collision"],bool)
    labels,n=ndimage.label(~blocked|np.asarray(ph.get("water",False),bool))
    protected=arrivals()[doc["id"]]|{tuple(doc["spawn"])}|set(keep)
    protected.update(tuple(r["at"]) for k in ("warps","npcs","objects") for r in doc.get(k,[]) if "at" in r)
    h,w=blocked.shape
    held={labels[y,x] for x,y in protected if 0<=x<w and 0<=y<h}|{0}
    gone=set(range(1,n+1))-held if single else {labels[y,x] for x,y in exclude}-{0}
    if gone&held:raise ValueError((doc["id"],"occupied area",gone&held))
    void=np.isin(labels,list(gone))
    if void.any():
        ph["collision"]=(blocked|void).astype(int).tolist()
        if "grass" in ph:ph["grass"]=(np.array(ph["grass"],bool)&~void).astype(int).tolist()


def drops(d,p,skip=()):
    for y,line in enumerate(p.data["physics"].get("ledge",[])):
        for x,direction in enumerate(line):
            if not direction or (x,y) in skip:continue
            dx,dy={1:(0,-1),2:(0,1),4:(1,0),8:(-1,0)}[direction]
            takeoff=x-dx,y-dy
            if not p.inside(takeoff) or not p.dry[y-dy,x-dx]:continue
            if not any(p.inside((x+i*dx,y+i*dy)) and p.dry[y+i*dy,x+i*dx] for i in range(1,5)):continue
            lip(d,x,y,{1:"up",2:"down",4:"right",8:"left"}[direction])


def track(pic,x,y,r):
    """A pair of wire-bound trestles above the dig, clear of the floor."""
    d=ImageDraw.Draw(pic)
    t=y*16
    for a in range(x*16,(r+1)*16,4):
        d.rectangle((a,t,a+3,t+14),fill="#af6944",outline="#513640")
        d.line((a+1,t+3,a+1,t+12),fill="#e8b478")
        if a%16==0:
            d.rectangle((a,t-1,a+1,t+15),fill="#5c4442")
    for off in (0,13):
        d.line((x*16-3,t+off,(r+1)*16+2,t+off),fill="#643e45",width=3)
        d.line((x*16-4,t+off,(r+1)*16+3,t+off),fill="#ebc38b")
        for a in range(x*16,(r+1)*16+1,32):
            d.rectangle((a-2,t+off-3,a+2,t+off+2),fill="#a66847",outline="#543544")
            d.line((a-1,t+off-2,a+1,t+off-2),fill="#f7dcab")


def tracks(p):
    # The path grid constrains the field tests. It does not change either
    # the encounter table or the cover of the gravel in the final drawing.
    p.visit=p.dry.copy()
    p.data["street_disjoint"]=True


def axle(pic,x,y,dx,dy):
    """Amber launch board, low and high gear tyre marks, reversible lip."""
    d=ImageDraw.Draw(pic)
    def pt(a,b):
        return x*16+8+dx*a-dy*b,y*16+8+dy*a+dx*b
    for j in range(8,24):
        paint=("#543237","#97604b","#c67a42","#e59948")[min(3,j-8)]
        d.line([pt(j,-7),pt(j,7)],fill=paint)
    for side in (-7,7):d.line([pt(8,side),pt(23,side)],fill="#63343b",width=2)
    for i in (10,16):
        d.line([pt(i,-4),pt(i+4,0),pt(i,4)],fill="#814037",width=4)
        d.line([pt(i,-4),pt(i+4,0),pt(i,4)],fill="#fff3a9",width=2)
    for lead,size in ((32,1),(64,2)):
        for side in (-4,4):
            d.line([pt(lead-6,side),pt(lead+6,side)],fill="#825541",width=2)
            for a in range(size):
                d.line([pt(lead-a*4,side-1),pt(lead-a*4,side+1)],fill="#ffd68e")


PADS=((7,39,0,-1),(7,28,0,-1),(7,17,0,-1),(7,10,0,-1),(30,4,1,0))


def ramps(key,doc):
    if key.endswith("_1f"):
        exclude_void(doc,single=True)
        return
    # A blank rectangle around the chamber, and the one empty tile
    # beneath the SE cliff, have neither a landing nor an item.
    doc["spawn"]=[16,39]
    exclude_void(doc,exclude=[(0,0),(37,39)])
    ph=doc["physics"]
    doc["platinum_gears"]=True
    doc["platinum_ramps"]=[]
    def cell(x,y,wall,ledge=0):
        ph["collision"][y][x]=int(wall)
        ph["grass"][y][x]=0
        ph["ledge"][y][x]=ledge
    for x,y,dx,dy in PADS:
        doc["platinum_ramps"].append([x,y,x+2*dx,y+2*dy,x+4*dx,y+4*dy])
        cell(x+dx,y+dy,True,2 if dy<0 else 8)
    # A missed jump always has a way back. The short jump to the
    # NE shelf gives access to the candy, the long one to the stairs.
    for q in ((7,25),(7,14),(12,15)):
        cell(*q,True,2)
    for q in ((7,15),(35,4),(40,8),(32,15)):
        cell(*q,False)
    for q in ((33,4),(34,5)):
        cell(*q,True)
    for x,y,u,v,a,b in doc["platinum_ramps"]:
        assert not any(ph["collision"][j][i] for i,j in ((x,y),(u,v),(a,b)))


@street("sinnoh","wayward_cave_1f wayward_cave_b1f","cave","cave",survey=ramps)
def wayward(p):
    tracks(p)
    if p.id.endswith("_1f"):
        chamber(p,"limestone",{(28,54):False,(55,54):False})
        def openings(pic):
            seams(p,pic,[(30,52,0),(56,52,2),(40,42,1),(18,40,0),(7,26,0),(8,1,0),
                         (26,1,0),(24,14,0),(34,25,1),(43,25,1),(44,14,1),(46,1,1),
                         (58,26,1),(76,26,2),(81,36,2),(90,25,2),(88,7,2),(70,7,2),(66,37,2)])
            d=ImageDraw.Draw(pic)
            for q in ((41,53),(30,55)):daylight(d,*q)
            # Two warm mineral seams at the southern forks. Keep the
            # search for the lost traveller distinct from the bike course.
            for x,y in ((41,46),(53,50),(7,35),(28,26),(50,10),(72,7),(86,23)):
                if p.fixed[y,x]:vein(d,x,y,"limestone")
        p.depth.append(openings)
        p.linking([(41,53),(41,48),(42,44)])
        p.linking([(30,55),(28,54)])
        p.linking([(55,54),(56,54)])
        return
    p.retire_sheet("dbb8082b")
    chamber(p,"limestone",{(16,40):True,(43,38):True},flights=[(38,20,39,22),(38,29,39,31),(38,36,39,37)])
    def catwalk(pic):
        seams(p,pic,[(14,38,0),(5,28,0),(6,15,0),(5,5,0),(24,3,3),(15,14,3),(24,22,3),
                     (33,22,3),(37,3,2),(41,8,2),(42,36,2)])
        d=ImageDraw.Draw(pic)
        track(pic,16,6,25)
        track(pic,15,13,22)
        drops(d,p,{(x+a,y+b) for x,y,a,b in PADS})
        for pad in PADS:axle(pic,*pad)
        for x,y in ((3,10),(4,39)):tooth(pic,p,"limestone",x,y,33)
    p.depth.append(catwalk)
    for section in [
        [(16,40),(7,39),(5,39)],[(7,35),(7,28),(12,28),(33,24)],
        [(7,24),(7,17)],[(7,13),(7,10),(4,10),(11,10),(21,10)],
        [(7,6),(25,6),(30,4)],[(32,4),(32,8)],[(34,4),(40,8),(39,32),(43,38)],
        [(35,17),(32,15),(31,15),(25,15)],[(24,17),(25,21)],
    ]:p.linking(section)

# The traveller's path crosses three mineral belts. The two tiny entrances
# that connect to the cycle course share a colour with the far side of
# their own stairs. No trail marks reveal the dead ends of this maze.
BANDS=(
    ("#67415a","#a34e59","#ec8067","#ffc879"),
    ("#49417d","#6859a0","#aa84da","#f3d2ff"),
    ("#294e66","#357b8f","#64c0ae","#bdfff1"),
    ("#784853","#bc7357","#e39d60","#ffe3a1"),
)


def seams(p,pic,sites):
    from .summits import crags
    crags(p,pic,"limestone")
    d=ImageDraw.Draw(pic)
    seen=set()
    held=p.ports|p.guests|p.interactions
    face=coords(p.fixed & np.roll(p.dry,-1,axis=0))
    for x,y,index in sites:
        near=[(u,v) for u,v in face if (u,v) not in held and
              0<u<p.w-1 and 0<v<p.h-1 and p.fixed[v-1,u] and
              not {(u-1,v),(u+1,v),(u,v-1)}&held and abs(x-u)+abs(y-v)<7]
        if not near:raise ValueError((p.id,"no wall",x,y))
        a,b=min(near,key=lambda q:(abs(q[0]-x)+abs(q[1]-y),abs(q[1]-y),q))
        assert (a,b) not in seen
        seen.add((a,b))
        ox,oy=16*a+8,16*b+14
        edge,shadow,body,light=BANDS[index]
        d.ellipse((ox-7,oy-4,ox+6,oy+1),fill="#312734")
        for i,h in ((-4,9),(2,14),(0,7),(5,5)):
            u=ox+i;v=oy-h
            k=-1 if i<0 else 1
            d.polygon([(u-2,oy),(u-3,v+5),(u+k,v),(u+3,v+3),(u+2,oy)],
                      fill=shadow,outline="#292738")
            d.polygon([(u-2,v+5),(u+k,v+1),(u+1,v+4),(u,oy-1)],fill=body)
            d.line((u-2,v+5,u+k,v+2,u+1,v+3),fill=light)
            d.line((u+2,v+4,u+1,oy-1),fill=edge)
            d.point((u+k,v+2),fill="#fff6df")
        if index in (1,2):
            d.line((ox-6,oy-13,ox-4,oy-13),fill=light)
            d.line((ox-5,oy-14,ox-5,oy-12),fill=light)
