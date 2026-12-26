"""Distinct silhouettes on the same entrances used by the league missions."""
from PIL import Image,ImageDraw
from .market_street import (NIGHT,GOLD,IVORY,EDGE,WHITE,PEACOCK,SCARLET,VIOLET,ROOFS,
                            FACINGS,wall,glass,sidepost,powder,iron_arch,dome,trough)

KIT={
    "pitch":ROOFS["moss"], "harbour":PEACOCK, "forge":SCARLET,
    "fighting":ROOFS["rust"], "ghost":VIOLET, "rock":ROOFS["rye"],
    "ice":ROOFS["aqua"], "final":ROOFS["blue"],
}


def emblem(d,x,y,kind):
    coat=KIT[kind]
    for k,c in [(14,NIGHT),(13,coat[1]),(11,GOLD),(10,coat[0]),(8,coat[2])]:
        d.ellipse((x-k,y-k,x+k,y+k),fill=c)
    def stroke(points,c=IVORY,w=1):
        d.line([(x+a,y+b) for a,b in points],fill=c,width=w)
    if kind=="pitch":
        d.polygon([(x-3,y+4),(x-5,y-2),(x,y-5),(x+6,y-6),(x+4,y+1),(x+1,y+4)],fill="#cede81",outline=IVORY)
        stroke([(-6,6),(3,-3)],coat[0],2)
    elif kind=="harbour":
        d.ellipse((x-4,y-2,x+4,y+6),fill="#a0f2de",outline=WHITE)
        d.polygon([(x-4,y),(x,y-7),(x+4,y)],fill="#a0f2de")
        stroke([(-3,0),(0,-6),(4,0)])
        stroke([(-2,2),(0,4),(2,3)],coat[1])
    elif kind=="forge":
        d.polygon([(x-3,y+5),(x-5,y-3),(x-2,y),(x+1,y-7),(x+5,y),(x+3,y+5)],
                  fill=GOLD,outline=WHITE)
        stroke([(-1,4),(0,1),(2,3),(1,5)],coat[1],2)
    elif kind=="fighting":
        d.rounded_rectangle((x-5,y-4,x+4,y+3),radius=2,fill=IVORY,outline=WHITE)
        stroke([(-3,5),(3,5)],GOLD,2)
        for dx in (-3,0,3):stroke([(dx,-4),(dx,-1)],coat[1])
        stroke([(4,-1),(1,0),(0,2)],coat[1])
    elif kind=="ghost":
        d.ellipse((x-5,y-6,x+5,y+4),fill="#edceea")
        stroke([(-4,1),(-5,5),(-1,3),(1,6),(3,3),(5,4),(4,0)],WHITE,2)
        for dx in (-2,2):stroke([(dx,-3),(dx,-1)],NIGHT,2)
    elif kind=="ice":
        for a,b in [(0,6),(5,3),(5,-3)]:
            stroke([(-a,-b),(a,b)],WHITE,2)
            for k in (-1,1):
                d.ellipse((x+k*a-1,y+k*b-1,x+k*a+1,y+k*b+1),fill="#b6f8ff")
    elif kind=="rock":
        d.polygon([(x-6,y+3),(x-4,y-3),(x+2,y-5),(x+6,y+2),(x+4,y+5),(x-4,y+5)],
                  fill=coat[4],outline=IVORY)
        stroke([(-4,-2),(1,0),(4,4)],coat[1])
        stroke([(1,0),(2,-4)],coat[1])
    else:
        d.polygon([(x-6,y-4),(x+6,y-4),(x+3,y+1),(x,y+3),(x-3,y+1)],fill=GOLD,outline=WHITE)
        stroke([(0,1),(0,5)],GOLD,2)
        stroke([(-3,5),(3,5)],IVORY,2)


def canopy(d,kind,foot):
    paint=KIT[kind]
    ink,lo,mid,hi,tip=paint
    y=foot-38
    d.ellipse((1,y-39,110,y+9),fill=ink,outline=NIGHT)
    d.ellipse((2,y-38,109,y+5),fill=mid,outline=hi)
    d.arc((5,y-36,106,y+3),191,349,fill=tip,width=3)
    d.ellipse((22,y-31,89,y-7),fill=lo,outline=ink)
    d.ellipse((25,y-30,86,y-11),fill=NIGHT,outline=tip)
    d.arc((28,y-26,83,y-6),200,340,fill=hi,width=2)
    for u in (9,15,96,102):
        d.line((u,y-8,u,y-26),fill=ink,width=3)
        d.line((u-1,y-12,u-1,y-24),fill=tip)
    for u in (18,93):
        d.line((u,y-20,u,y-39),fill=EDGE,width=3)
        d.line((u-1,y-20,u-1,y-39),fill=IVORY)
        d.polygon([(u,y-39),(u+10,y-36),(u,y-32)],fill=hi,outline=ink)
    for i,c in enumerate([ink,tip,hi,mid,mid,lo,ink,NIGHT]):
        d.line((1,y+i,110,y+i),fill=c)
    for x in range(6,108,8):
        d.line((x,y+4,x+3,y+4),fill=GOLD)
    if kind in ("forge","final"):
        # Arched steel truss over a set of floodlights.
        for j,c in enumerate([ink,IVORY,hi,ink]):
            d.line((1,y+j,13,y-14+j,35,y-26+j,76,y-26+j,98,y-14+j,110,y+j),fill=c)
        for i in range(7):
            x=14+12*i
            m=min(i,6-i)
            a=y-12-min(12,m*7)
            d.line((x,a,x+6,a+7,x+12,a),fill=IVORY,width=2)
        for u in (5,95):
            d.rectangle((u,y-35,u+11,y-26),fill=EDGE,outline=NIGHT)
            for dx in (2,5,8):
                for dy in (2,5):
                    d.rectangle((u+dx,y-35+dy,u+dx+1,y-34+dy),fill=WHITE)
    if kind in ("rock","ice"):
        powder(d,6,34,y-3)
        powder(d,78,106,y-3)
        powder(d,29,81,y-35)


def stadium(kind):
    paint=KIT[kind]
    ink,lo,mid,hi,tip=paint
    snow=kind in ("rock","ice")
    grand=kind in ("final","forge")
    rock=kind in ("fighting","ghost")
    h=96 if grand else 84
    w,x=112,56
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    wall(d,(4,h-46,107,h-2),FACINGS["copper" if rock else "ice" if snow else "limestone"])
    if rock:
        # A ring sunk into the sandstone with two cut-stone pylons.
        d.polygon([(2,43),(11,22),(29,14),(84,14),(100,23),(109,43)],fill="#d69361",outline=ink)
        for j,c in enumerate(["#754f4c","#e8b87c","#c58b5b","#a46c52"]):
            d.line((3,41+j,11,22+j,29,14+j,84,14+j,100,23+j,109,41+j),fill=c)
        for i in range(6):
            u=16+i*14
            d.line((u,39,u+6,22,u+12,39),fill=ink,width=3)
            d.line((u,37,u+6,20,u+12,37),fill=GOLD)
        for u in (1,88):
            wall(d,(u,6,u+22,h-2),FACINGS["milk"],stone=True)
            d.rectangle((u-1,5,u+23,11),fill=mid,outline=ink)
            d.line((u,6,u+22,6),fill=tip)
            d.polygon([(u+5,12),(u+17,12),(u+17,43),(u+11,48),(u+5,43)],fill=mid,outline=ink)
            d.line((u+7,28,u+11,20,u+15,28,u+11,36,u+7,28),fill=IVORY,width=2)
    else:
        canopy(d,kind,h)
    for u in (7,81):
        iron_arch(d,u,h-29,u+23,h-7,paint,snow or grand)
        if kind=="pitch":trough(d,u,h-7,23,"#ec9063")
        if kind=="harbour":
            for j in range(3):
                a=u+j*8
                d.line((a,h-9,a+3,h-14,a+6,h-9,a+8,h-9),fill="#90f1ef",width=2)
    for u in (4,33,79,107):
        sidepost(d,u,h-33,h-4,paint)
    # The public passage is straight and wider than one sprite.
    d.rounded_rectangle((34,h-49,78,h-5),radius=12,fill=ink,outline=NIGHT)
    d.rounded_rectangle((36,h-47,76,h-6),radius=11,fill=hi,outline=tip)
    d.rectangle((38,h-38,74,h-2),fill=lo)
    for u in (41,71):
        d.rectangle((u-2,h-29,u+2,h-5),fill=ink,outline=tip)
        d.line((u,h-26,u,h-14),fill=GOLD)
    d.rectangle((46,h-25,65,h-2),fill=NIGHT,outline=EDGE)
    d.line((47,h-23,64,h-23),fill=GOLD,width=2)
    for u in (47,60):
        glass(d,u,h-20,5,15,bars=6)
        d.line((u,h-9,u+4,h-9),fill=hi)
    for i,c in enumerate([NIGHT,tip,mid,ink,IVORY,"#989093",EDGE]):
        d.line((43,h-7+i,68,h-7+i),fill=c)
    emblem(d,x,h-40,kind)
    if kind=="pitch":
        for u in (12,90):
            d.ellipse((u,h-59,u+10,h-52),fill=paint[3],outline=IVORY)
            d.line((u,h-58,u+8,h-53),fill=paint[0])
    return p
