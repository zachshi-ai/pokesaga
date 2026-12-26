"""The three cave systems off Routes 3, 6 and 9.

Separate dry banks stay separate: a trail across a reservoir, a push
socket or a ledge is never a substitute for Surf, Strength or a jump.
"""
import numpy as np
from scipy import ndimage
from PIL import ImageDraw
from .habitation import each
from .districts import pickups
from .plan import adjacent
from .native import coords
from .karst import chamber,vein
from .relic import start,entry
from .peal import lamp
from .seals import ring
from .tiles import speckle
from .family import dist
from .east_unova import neighbors


def remove_seams(p,anchor):
    dry=p.dry.copy()
    for w in p.warps:
        if w["trigger"]=="step":
            x,y=w["at"]
            dry[y,x]=False
    label,n=ndimage.label(dry|p.wet)
    # These rooms have no separate lifts, hidden chambers or exits
    # on the other side of the unconnected matrix filler.
    void=(label>0)&(label!=label[anchor[1],anchor[0]])
    occupied=coords(void)&(p.arrivals|p.reserved|pickups(p.data))
    if occupied or (void&p.wet).any():raise ValueError((p.id,occupied))
    p.fixed[void]=True
    p.dry[void]=False
    p.hard=coords(p.fixed)
    p.step[void]=p.encounters[void]=False
    ph=p.data["physics"]
    ph["collision"]=p.fixed.astype(int).tolist()
    ph["grass"]=p.encounters.astype(int).tolist()
    ph["phenomena"]=["".join("0" if void[y,x] else code for x,code in enumerate(line))
                     for y,line in enumerate(ph["phenomena"])]


def walk_banks(p):
    ph=p.data["physics"]
    floor=p.dry.copy()
    units=set(p.guests)
    units.update(tuple(a["at"]) for a in p.data["unova_cast"] if a.get("at") and a["script"]<7000)
    blocked=units|{tuple(r["at"])for r in p.objects}
    blocked.update(tuple(w["at"]) for w in p.warps if w["trigger"]=="step")
    blocked.update(tuple(q)for row in ph.get("strength_pits",[])for q in row)
    for x,y in blocked:floor[y,x]=False
    labels,n=ndimage.label(floor)
    p.data["street_disjoint"]=True
    p.road[p.dry]="cave"
    goals=p.arrivals|pickups(p.data)|{p.spawn}
    for q in blocked:goals.update(adjacent(q))
    for i in range(1,n+1):
        area=coords(labels==i)
        if len(area)<2:continue
        stops=area&goals
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            stops.add(min(area,key=lambda q:(dx*q[0]+dy*q[1],q)))
        order=[min((p.arrivals&stops) or stops)]
        stops.remove(order[0])
        while stops:
            q=min(stops,key=lambda v:(dist(v,order[-1]),v))
            stops.remove(q)
            order.append(q)
        if len(order)>1:p.linking(order)


def minerals(pic,p,theme,rich=False):
    d=ImageDraw.Draw(pic)
    # Group seams at outcrops rather than dotting the whole floor.
    face=ndimage.binary_dilation(p.dry|p.wet)&p.fixed&~p.wet
    near={q for pt in p.ports for q in adjacent(pt)}
    for x,y in sorted(coords(face)):
        if y+1>=p.h or not p.dry[y+1,x] or (x,y)in near:continue
        if speckle(x,y,19)%(9 if rich else 18):continue
        if y and p.dry[y-1,x]:continue
        vein(d,x,y,theme,3)
    for x,y in sorted(pickups(p.data)):
        if p.fixed[y,x] and not p.wet[y,x]:vein(d,x,y,theme,2)


def tunnel(pic,p,theme,doors,rich=False):
    minerals(pic,p,theme,rich)
    d=ImageDraw.Draw(pic)
    for x,y,face in doors:
        entry(d,x,y,face)
    for w in p.warps:
        if w["trigger"]!="step":continue
        x,y=w["at"]
        posts=[(a,b) for a,b in adjacent((x,y))if p.inside((a,b)) and
               p.fixed[b,a] and not p.wet[b,a] and a==x and b<y]
        if posts and (x,y,"up") not in doors:lamp(d,x*16+8,y*16-5)


@each(["wellspring",325])
def source(p):
    lower=p.data["unova_zone_id"]==325
    p.data["name"]="地下水脉之穴·"+("地下水道" if lower else "水脉入口")
    theme="sea" if lower else "copper"
    remove_seams(p,(3,58) if lower else (29,5))
    if lower:
        start(p,(5,58))
        p.sail((3,58),(18,18),(10,11),(13,9),(15,4))
        p.sail((15,43),(24,45),(27,53))
    else:
        start(p,(18,4))
        p.sail((29,5),(15,4),(20,12),(23,20),(4,9),(26,23))
        if p.region=="bw":
            p.data["unova_staging"]={"u1_wellspring":{"story":[24,5],"guest1":[22,5]}}
    walk_banks(p)
    def face(pic):
        tunnel(pic,p,theme,[] if lower else [(30,5,"right")])
        d=ImageDraw.Draw(pic)
        if not lower:
            for i,j in [(4,9),(15,4),(20,12),(23,20)]:
                d.line((i*16+4,j*16+8,i*16+9,j*16+11),fill="#dfc889",width=2)
    chamber(p,theme,{(2,58):True} if lower else {(27,23):False},callback=face)
    p.art["field_framing"]={"zoom":1.22}


@each([333,334,335])
def gallery(p):
    n=p.data["unova_zone_id"]
    theme={333:"limestone",334:"copper",335:"jade"}[n]
    p.data["name"]={333:"吹寄洞穴·下层",334:"吹寄洞穴·上层",335:"引导之间"}[n]
    if n==333:remove_seams(p,(2,6))
    if n==335:
        neighbors(p,{tuple(p.npcs[0]["at"]):("老人","北边有一块刻满圆环的岩台。这里很安静，脚步声能传很远。")})
        start(p,(16,24))
        p.guests.add((7,4))
    else:start(p,(3,6) if n==333 else (5,19))
    walk_banks(p)
    stairs={333:{(13,16):True,(26,25):False},334:{(4,20):False,(17,12):True},335:{(16,27):False}}[n]
    def strata(pic):
        tunnel(pic,p,theme,[(1,6,"left")] if n==333 else [],True)
        if n==335:
            d=ImageDraw.Draw(pic)
            ring(d,7*16+8,4*16+8,18,theme)
    chamber(p,theme,stairs,callback=strata)
    p.art["field_framing"]={"zoom":1.27}


@each([352,353,354],[])
def trial(p):
    n=p.data["unova_zone_id"]
    theme={352:"slate",353:"shale",354:"iron"}[n]
    p.data["name"]="修行岩屋·"+{352:"入口",353:"地下层",354:"深层水道"}[n]
    if n==354:
        remove_seams(p,(12,26))
        start(p,(11,26))
        p.sail((12,26),(11,15),(25,16),(25,10),(41,9))
        p.sail((36,39),(25,23),(20,34))
    else:start(p,(12,23) if n==352 else (6,27))
    walk_banks(p)
    stairs={352:{(16,18):False},353:{(5,28):True,(8,18):False},354:{(13,26):True}}[n]
    def bowls(pic):
        tunnel(pic,p,theme,[])
        if n==354:
            # Two stone rings mark the dry stepping islands, one on
            # either side of the rock ridge above the upper reservoir.
            d=ImageDraw.Draw(pic)
            for i,j in [(26,10),(26,16)]:ring(d,i*16+8,j*16+8,9,theme)
    chamber(p,theme,stairs,callback=bowls)
    p.art["field_framing"]={"zoom":1.66 if n==352 else 1.2}
