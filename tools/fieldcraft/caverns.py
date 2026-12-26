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
