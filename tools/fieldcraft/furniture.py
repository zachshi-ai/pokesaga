"""Freestanding objects contact the pavement at their base.

A roof or a frond may shade a path. Only its supports bar passage.
For seats the usable side is part of the plan, before planting the hedge.
"""
from PIL import Image,ImageDraw
from .tiles import WET,STONE,speckle

PREFIX="res://assets/street_layers/furnishings/"
SLENDER={"palm","snow_fir","beach_umbrella","braziers","berry","sunflower","bulb","cactus","broken_sign"}
OPEN={"pergola","gate","festival_gate","stone_arch","timbers"}


def stem(key):
    return key.split("/")[-1].split(".")[0]


def supports(key,x,l,r):
    name=stem(key)
    if name in SLENDER:return (x,)
    if name in OPEN:return (l,r)
    return range(l,r+1)


def risk(p,x,y):
    if not p.is_lane((x,y)):return 0
    hot=0
    # Prefer a back against a flower bed over a chair in the street.
    for u,v in ((1,0),(0,1)):
        if p.is_lane((x-u,y-v)) and p.is_lane((x+u,y+v)):hot+=1
    return (3,8,28)[hot]


CANE=("#633e41","#985640","#c77b46","#f0a852","#ffe092")
SEAL=("#363447","#44425a","#68748a","#92a2b2","#c0d5d5")
REED=("#574049","#7b4d3e","#af7243","#d59857","#f4d586")
DARK=("#303547","#415062","#587577","#84a19a","#bcceb2")
BIRCH=("#514453","#836765","#ab8975","#ddaf82","#ffe5b2")
IRON="#35364a"
LIGHT="#fff3cb"


def seat_image(direction,material):
    wood,metal={"cane":(CANE,DARK),"oak":(REED,SEAL),"birch":(BIRCH,DARK)}[material]
    vertical=direction in ("east","west")
    canvas=Image.new("RGBA",(16,32) if vertical else (32,18))
    d=ImageDraw.Draw(canvas)
    if not vertical:
        d.ellipse((1,12,31,17),fill=(37,42,59,68))
        for x in (3,26):
            d.rectangle((x,1,x+2,16),fill=metal[2],outline=metal[0])
            d.line((x-1,16,x+3,16),fill=metal[0])
            d.line((x,14,x+1,14),fill=metal[3])
        for j in range(2):
            v=9+2*j
            d.polygon([(3-j,v-1),(28+j,v-1),(30,v+2),(1,v+2)],fill=wood[2],outline=wood[0])
            d.line((3-j,v,28+j,v),fill=wood[4])
        if direction=="north":
            d.rectangle((2,6,29,8),fill=wood[2],outline=wood[0])
        d.line((1,13,30,13),fill=wood[0])
        y=0 if direction=="south" else 4
        for i in range(2):
            v=y+4*i
            d.rectangle((1,v,30,v+4),fill=wood[2],outline=wood[0])
            d.line((2,v+1,29,v+1),fill=wood[4])
            d.line((9+i*5,v+3,15+i*5,v+3),fill=wood[1])
            for x in (4,27):d.point((x,v+2),fill=metal[0])
        for u in (0,27):
            d.rectangle((u,8,u+4,12),fill=metal[2],outline=metal[0])
            d.line((u+1,9,u+3,9),fill=metal[4])
            d.line((u+1,10,u+1,13),fill=metal[0])
            if direction=="north":d.line((u+3,4,u+3,14),fill=metal[0],width=2)
    else:
        right=direction=="east"
        def rect(l,t,r,b,col,line=None):
            d.rectangle((l,t,r,b) if right else (15-r,t,15-l,b),fill=col,outline=line)
        rect(2,3,14,31,(37,42,59,68))
        for v in (3,27):
            rect(3,v-1,13,v+3,metal[1],metal[0])
        rect(3,2,13,27,wood[1],wood[0])
        for u in (5,8,11):
            rect(u,3,u+1,26,wood[3])
            rect(u,3,u,25,wood[4])
        rect(1,0,5,27,wood[2],wood[0])
        rect(2,1,2,25,wood[4])
        for v in (2,24):
            rect(1,v,13,v+3,metal[2],metal[0])
            rect(3,v+1,12,v+1,metal[4])
            rect(12,v+2,13,v+5,metal[0])
    return canvas


def place_seat(p,pos):
    """Seat two people, leaving the front edge free and facing a walk."""
    u,v=pos
    choices=[]
    obstacles=p.hard | p.fences.keys() | p.landings | p.seat_access
    fixed=obstacles | p.reserved | p.habitat.keys()
    # A checks underfoot pickups before the bench. Include edition-specific
    # Alola items, which are instantiated after the base map is loaded.
    prompts=p.interactions | getattr(p,"fixed_items",set())
    wall=STONE.keys()|WET
    for y in range(max(1,v-3),min(p.h-1,v+4)):
        for x in range(max(1,u-3),min(p.w-1,u+4)):
            for i,(side,dx,dy) in enumerate((("south",0,1),("north",0,-1),("east",1,0),("west",-1,0))):
                # Anchor the southern/eastern tile on its own cell.
                seats=((x,y),(x-abs(dy),y-abs(dx)))
                face=tuple((a+dx,b+dy) for a,b in seats)
                if any(pt in fixed or pt in p.cover or p.shell(pt) or p.terrain(pt) in wall for pt in seats):continue
                if any(pt in obstacles or pt in p.cover or pt in p.cast or pt in prompts or pt in p.warpcells
                       or p.shell(pt) or p.terrain(pt) in wall for pt in face):continue
                delta=(x-abs(dy)/2-u)**2+(y-abs(dx)/2-v)**2
                if delta>12:continue
                score=(delta*2 + sum(risk(p,*pt) for pt in seats)
                       + 4*sum(not p.is_lane(pt) for pt in face)
                       + 3*sum(pt in p.accents or pt in p.cover for pt in seats)
                       + 4*(p.terrain(seats[0])!=p.terrain(seats[1])))
                choices.append((score,i,x,y,side,seats,face))
    if not choices:
        p.problems.append(("seat without approach",pos))
        return
    _,_,x,y,side,seats,face=min(choices)
    material="cane" if p.id.startswith("alola_") else "birch" if p.id.startswith("crown_") else "oak"
    path=PREFIX+material+"/bench_"+side+".png"
    im=seat_image(side,material)
    p.sheets[path]=im
    p.props.append([path,x,y,[24 if im.width==32 else 8,im.height]])
    p.hard.update(seats)
    p.cover.update(seats)
    p.seat_access.update(face)
    p.reserved.update(face)
    p.seats.append((side,seats,face))
