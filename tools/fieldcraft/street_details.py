"""Pixel models for the shared town and route renderer.

One catalogue per island/region. Signs and lamps change at a district
boundary. Awning colour, fruit and freight change by stall or wharf.
Pass each duration to the existing field clock, without per-tile nodes.
"""
from functools import lru_cache
from math import cos,sin,tau
from PIL import Image,ImageDraw
from .furniture import IRON,LIGHT,BIRCH,REED,DARK,SEAL,CANE,PREFIX,stem
from .tiles import speckle
from .boroughs import GOLD,IVORY,WHITE,PEACOCK,SCARLET,VIOLET,ROOFS,hip,trough,glass
from .landmarks import course,pennant,eave,COPPER

CATALOGUE={}
SEA=("#254758","#23647b","#328999","#66bfb4","#c0f4ce")
BERRY=("#6b3447","#a33752","#d45366","#f88772","#ffbc89")
FLINT=("#454456","#62627a","#898b98","#a9b4b5","#e3e2cc")
SPRING=("#304e52","#337260","#559949","#92c454","#d4e56d")
BRASS=("#604647","#956044","#cd8f42","#efb957","#fff0a1")
SHADOW=(37,40,55,72)
SHADE=(37,40,55,117)


def catalog(*names,frames=1):
    def install(fn):
        for name in names:
            if name in CATALOGUE:raise ValueError(name)
            CATALOGUE[name]=fn,frames
        return fn
    return install


def board(w,h):
    im=Image.new("RGBA",(w,h))
    return im,ImageDraw.Draw(im)


def plinth(d,x,y,r,stone=FLINT):
    d.ellipse((x-r,y-5,x+r,y),fill=stone[1],outline=IRON)
    d.ellipse((x-r,y-6,x+r,y-2),fill=stone[3],outline=stone[0])
    d.line((x-r+2,y-4,x,y-4),fill=stone[4])
    for u in (x-r+2,x+2):d.point((u,y-2),fill=stone[2])


def post(d,x,t,b,paint):
    d.rectangle((x-2,t,x+2,b),fill=paint[1],outline=paint[0])
    d.line((x-1,t+1,x-1,b-1),fill=paint[3])
    d.line((x,t+1,x,b-1),fill=paint[2])
    for v in (t,b-4):
        d.rectangle((x-3,v,x+3,v+3),fill=paint[2],outline=IRON)
        d.line((x-2,v+1,x+1,v+1),fill=paint[4])


@catalog("sign")
def guide(name,style,f):
    im,d=board(16,16)
    pine=style=="frost"
    wood=REED if style=="country" else BIRCH if pine else DARK
    frame={"port":SEA,"city":ROOFS["blue"],"country":REED,"frost":SEAL,"atoll":BERRY}[style]
    for x in (3,12):d.rectangle((x-1,8,x+1,14),fill=wood[3],outline=wood[0])
    d.rounded_rectangle((0,1,15,11),radius=2,fill=frame[1],outline=frame[0])
    d.line((2,2,13,2),fill=frame[3])
    d.rectangle((2,4,13,9),fill="#f9e3ae" if style=="country" else IVORY)
    d.line((4,5,11,5),fill=frame[1])
    d.line((4,7,9,7),fill=frame[2])
    d.point((11,7),fill=frame[1])
    for u in (1,14):d.point((u,6),fill=GOLD)
    if pine:
        d.line((1,2,4,1,12,1,13,2),fill="#edfbf7",width=2)
        d.line((3,3,3,5),fill="#a4cde5")
    return im


@catalog("streetlamp","sea_lantern")
def pillar(name,style,f):
    shore=name=="sea_lantern"
    h=48 if shore else 32
    im,d=board(16,h)
    paint={"atoll":REED,"city":SEAL,"frost":FLINT,"country":DARK,"port":SEA}[style]
    x=7
    d.ellipse((3,h-6,15,h-1),fill=SHADOW)
    plinth(d,x,h-2,5,paint)
    post(d,x,11,h-4,paint)
    if shore:
        d.line((5,27,9,27),fill=GOLD,width=2)
        d.rectangle((3,17,11,20),fill=paint[2],outline=IRON)
        d.line((6,20,8,20),fill=BRASS[2])
    if style in ("atoll","country") or shore:
        b=17 if shore else 14
        d.rounded_rectangle((2,6,12,b),radius=2,fill=BRASS[2],outline=IRON)
        d.rectangle((4,7,10,b-2),fill="#ffda83")
        d.rectangle((5,8,7,b-3),fill=LIGHT)
        d.line((9,7,9,b-1),fill=paint[1])
        d.line((1,b,13,b),fill=IRON,width=2)
        d.line((3,b+1,11,b+1),fill=paint[2])
        d.polygon([(0,7),(6,2),(8,2),(14,7)],fill=paint[1],outline=IRON)
        d.line((3,6,7,3,11,6),fill=paint[3])
    else:
        d.ellipse((1,4,13,15),fill=BRASS[2],outline=IRON)
        d.ellipse((2,4,11,13),fill="#f8d183")
        d.ellipse((3,7,7,11),fill=LIGHT)
        for u in (3,10):d.line((u,6,u,12),fill=paint[0])
        d.ellipse((1,2,13,9),fill=paint[1],outline=paint[0])
        d.arc((2,3,12,10),180,310,fill=paint[3],width=2)
        d.line((1,8,13,8),fill=paint[2])
        if style=="frost":
            d.arc((1,2,12,10),180,339,fill="#eafbfd",width=2)
            d.line((3,5,3,8),fill="#9ed6e4")
        d.line((4,15,10,15),fill=IRON,width=2)
    d.rectangle((6,0,8,3),fill=GOLD,outline=IRON)
    return im


@catalog("buoy",frames=8)
def buoy(name,style,f):
    im,d=board(18,26)
    x=8;y=16+round(1.4*sin(tau*f/8))
    paint=BERRY if style=="red" else BRASS
    d.ellipse((1,y-3,16,y+5),fill=(26,69,130,112))
    d.line((8,y-15,8,y-5),fill=IRON,width=2)
    d.rectangle((7,y-16,10,y-13),fill=WHITE if f<3 else paint[3],outline=paint[0])
    d.polygon([(2,y),(5,y-10),(11,y-10),(14,y)],fill=paint[2],outline=paint[0])
    d.rectangle((5,y-7,11,y-5),fill=IVORY)
    d.line((5,y-2,6,y-9),fill=paint[4])
    d.rectangle((1,y-1,15,y+1),fill=paint[3],outline=paint[0])
    d.arc((0,y-3,17,y+4),10+f*8,157+f*7,fill="#c5fffb",width=1)
    d.point((4+f%4,y+5),fill="#7fcfea")
    return im


def box(d,l,t,r,b,wood=REED,tag=True):
    d.rectangle((l,t,r,b),fill=wood[1],outline=wood[0])
    d.rectangle((l+2,t+2,r-2,b-2),fill=wood[2],outline=wood[0])
    for u in range(l+4,r-2,4):d.line((u,t+3,u,b-3),fill=wood[1])
    for a,c in ((l+2,r-2),(r-2,l+2)):
        d.line((a,t+2,c,b-2),fill=wood[0],width=3)
        d.line((a,t+2,c,b-2),fill=wood[3],width=2)
    d.line((l+1,b-2,l+1,t+1,r-1,t+1),fill=wood[4])
    d.line((r-1,t+2,r-1,b-1,l+1,b-1),fill=wood[3])
    for u in (l+1,r-1):
        for v in (t+1,b-1):d.point((u,v),fill=wood[0])
    if tag:
        d.rectangle((r-7,t+2,r-3,t+6),fill=IVORY,outline=wood[1])
        d.point((r-5,t+4),fill=wood[0])


@catalog("crate","cargo")
def crates(name,style,f):
    stacked=name=="cargo"
    im,d=board(44,36) if stacked else board(20,22)
    if stacked:
        d.ellipse((0,24,43,35),fill=SHADOW)
        box(d,3,15,22,33,CANE)
        box(d,22,15,40,33,REED,False)
        box(d,14,0,33,16,BIRCH)
    else:
        d.ellipse((0,16,19,21),fill=SHADOW)
        box(d,1,3,18,19,CANE if style=="pale" else REED,style!="rough")
        d.line((2,4,3,1,15,1,17,3),fill=REED[0])
        d.line((3,2,15,2),fill=REED[3])
    return im


def cask(d,x,b,size=9):
    r=size
    t=b-2*r
    d.rounded_rectangle((x-r,t,x+r,b),radius=4,fill=REED[1],outline=IRON)
    d.rounded_rectangle((x-r+1,t+2,x+r-3,b-2),radius=2,fill=REED[2])
    for u in range(x-r+4,x+r-2,4):
        d.line((u,t+3,u,b-1),fill=REED[1])
        d.line((u-1,t+3,u-1,b-2),fill=REED[3])
    for v in (b-4,t+4):
        d.rectangle((x-r,v,x+r,v+3),fill=SEAL[1],outline=IRON)
        d.line((x-r+2,v+1,x+r-3,v+1),fill=SEAL[3])
        d.point((x-3,v+1),fill=LIGHT)
    d.ellipse((x-r+1,t-1,x+r-1,t+4),fill=CANE[3],outline=IRON)
    d.ellipse((x-r+3,t+1,x+r-3,t+3),fill=REED[1])
    d.line((x-3,t+1,x+2,t+1),fill=REED[4])


@catalog("barrel")
def casks(name,style,f):
    im,d=board(42,28)
    d.ellipse((0,14,41,27),fill=SHADOW)
    cask(d,29,22,10)
    cask(d,11,26,10)
    return im


FABRICS={"sky":ROOFS["blue"],"pink":BERRY,"jade":SEA,"gold":BRASS,"violet":VIOLET}
STRIPE=("#776452","#b0956b","#e6cca4","#f6e1b8","#fff6d6")


@catalog("beach_umbrella")
def parasol(name,style,f):
    im,d=board(56,50)
    paint=FABRICS[style]
    d.ellipse((6,41,53,49),fill=SHADOW)
    d.rectangle((26,12,29,46),fill=REED[2],outline=REED[0])
    d.line((27,18,27,43),fill=LIGHT)
    plinth(d,28,49,5,BIRCH)
    # Panels bow out below a small brass hub.
    edge=[(1,19),(8,21),(17,23),(28,24),(39,23),(48,21),(54,19)]
    d.ellipse((1,14,54,24),fill=paint[0],outline=IRON)
    for i in range(6):
        a,b=edge[i]
        x,y=edge[i+1]
        mid=(a+x)//2
        colour=paint if i in (0,2,3,5) else STRIPE
        chain=[(28,2),((28+a)//2,7),(a,b),(mid-1,b+3),(mid+2,b+3),(x,y),((28+x)//2,7)]
        d.polygon(chain,fill=colour[2],outline=paint[0])
        d.polygon([(28,3),((28+a)//2+1,8),(a+1,b-1),(x-2,y-1),((28+x)//2,8)],
                  fill=colour[3] if i<3 else colour[2])
        d.line((a+1,b,mid,b+1,x-1,y),fill=colour[4])
        if i<4:d.line((28,3,(28+a)//2,7,a+2,b-2),fill=colour[4])
    d.line((28,2,28,24),fill=paint[0])
    d.ellipse((26,0,30,4),fill=BRASS[3],outline=IRON)
    return im


def fruit(d,x,y,p,leaf=True):
    d.ellipse((x-2,y-2,x+3,y+3),fill=p[1],outline=p[0])
    d.ellipse((x-1,y-2,x+2,y+1),fill=p[3])
    d.line((x-1,y-1,x,y-2),fill=p[4])
    if leaf:
        d.line((x+1,y-2,x+1,y-4),fill=SPRING[1])
        d.line((x+1,y-3,x+3,y-4),fill=SPRING[2],width=2)


def produce(d,x,y,c):
    d.rectangle((x-6,y-3,x+6,y+2),fill=CANE[2],outline=REED[0])
    fruit(d,x,y-5,c)
    fruit(d,x-3,y-2,c,False)
    fruit(d,x+3,y-2,c,False)
    d.rectangle((x-7,y-1,x+7,y+3),fill=CANE[3],outline=REED[0])
    d.line((x-5,y,x+5,y),fill=CANE[4])
    d.line((x-3,y+2,x+3,y+2),fill=REED[1])


FABRICS.update(buns=BERRY,fruit=BRASS,juice=ROOFS["blue"],loom=VIOLET,shells=SEA,tea=BERRY,herbs=SPRING)


def wares(d,w,style):
    for u,c in zip((w//2-17,w//2,w//2+17),(BERRY,BRASS,SEA)):
        if style=="herbs":
            for i in range(-2,3):
                d.line((u+i*3,24+abs(i),u+i,32),fill=SPRING[2],width=2)
                d.ellipse((u+i*3-1,23+abs(i),u+i*3+1,26+abs(i)),fill=SPRING[3],outline=SPRING[1])
                d.point((u+i*3,24+abs(i)),fill=SPRING[4])
            d.polygon([(u-6,28),(u+6,28),(u+3,35),(u-4,35)],fill=c[2],outline=IRON)
            d.line((u-5,29,u+5,29),fill=c[4])
            d.rectangle((u-1,31,u+1,33),fill=LIGHT)
        elif style=="juice":
            for i in (-4,3):
                x=u+i
                d.rectangle((x-1,23,x+1,26),fill=IVORY,outline=IRON)
                d.rounded_rectangle((x-3,25,x+3,35),radius=2,fill=c[2],outline=IRON)
                d.line((x-1,27,x-1,33),fill=c[4])
                d.rectangle((x-2,29,x+2,31),fill=IVORY)
                d.point((x,30),fill=c[0])
                d.line((x-1,23,x+1,23),fill=c[3])
        elif style=="buns":
            d.ellipse((u-8,30,u+8,35),fill=LIGHT,outline=BRASS[1])
            for x,y in ((u,27),(u-4,30),(u+4,30)):
                d.ellipse((x-4,y-3,x+4,y+3),fill=BRASS[2],outline=BRASS[0])
                d.ellipse((x-3,y-2,x+3,y+1),fill=BRASS[3])
                for i in range(-1,2):d.point((x+2*i,y-1+i%2),fill=LIGHT)
        elif style=="loom":
            for j,p in enumerate((c,STRIPE,c)):
                x=u-6+j%2
                y=36-j*4
                d.rounded_rectangle((x,y-5,x+13,y-1),radius=1,fill=p[2],outline=IRON)
                d.line((x+1,y-4,x+10,y-4),fill=p[4])
                for i in (2,9):d.line((x+i,y-4,x+i,y-2),fill=p[1])
        elif style=="shells":
            d.ellipse((u-7,30,u+7,35),fill=SEA[1],outline=IRON)
            d.polygon([(u-6,28),(u-4,25),(u,24),(u+5,25),(u+6,28),(u+2,33),(u-3,33)],
                      fill=c[3],outline=c[0])
            for i in range(-1,2):d.line((u,32,u+i*4,26),fill=LIGHT)
            d.point((u,30),fill=GOLD)
        else:produce(d,u,32,c if c!=SEA else SPRING)


@catalog("market_canopy","stall","tea")
def market(name,style,f):
    w,h=(80,48) if name=="market_canopy" else (70,49)
    im,d=board(w,h)
    paint=FABRICS[style]
    d.ellipse((1,h-10,w-2,h-1),fill=SHADE)
    d.rectangle((5,11,w-6,h-9),fill=REED[1],outline=IRON)
    d.rectangle((8,15,w-9,h-11),fill=REED[0])
    for u in (4,w-5):post(d,u,15,h-2,REED)
    for i in range(8):
        p=paint if i%2==0 else STRIPE
        l=w*i//8;r=w*(i+1)//8-1
        a=6+(w-12)*i//8;b=6+(w-12)*(i+1)//8-1
        d.polygon([(a,2),(b,2),(r,16),(r-1,20),(l+2,20),(l,16)],fill=p[2],outline=p[0])
        d.polygon([(a+1,4),(b,4),(r-2,14),(l+1,14)],fill=p[3])
        d.line((a+1,5,l+1,12),fill=p[4])
        d.line((l+1,16,r-1,16),fill=p[4])
        d.line((l+3,19,r-2,19),fill=p[1])
    course(d,5,w-6,0,paint)
    d.rectangle((7,36,w-8,46),fill=REED[2],outline=IRON)
    d.line((9,44,w-10,44),fill=REED[1],width=2)
    for u in range(9,w-11,6):
        d.line((u,39,u,44),fill=REED[1])
        d.line((u+1,38,u+1,44),fill=REED[3])
    d.rectangle((4,34,w-5,38),fill=CANE[3],outline=REED[0])
    d.line((5,35,w-6,35),fill=LIGHT)
    if style=="tea" or (name=="tea" and style!="buns"):
        for x in (12,w-13):
            d.line((x,20,x,25),fill=GOLD)
            d.ellipse((x-4,21,x+4,31),fill=SCARLET[2],outline=SCARLET[0])
            d.line((x-1,22,x-1,28),fill=GOLD,width=2)
            d.line((x-1,31,x+1,31),fill=GOLD)
        d.arc((26,24,36,33),0,360,fill=IVORY,width=2)
        d.polygon([(37,29),(45,26),(43,30),(38,33)],fill=IVORY)
        d.ellipse((30,25,40,35),fill="#e7c69d",outline=IRON)
        d.ellipse((31,26,38,31),fill=IVORY)
        d.rectangle((32,24,38,26),fill=SEA[3],outline=SEA[0])
        for u in (20,47):
            d.rectangle((u,31,u+5,35),fill=SEA[3],outline=SEA[0])
            d.line((u+1,32,u+4,32),fill=IVORY)
    else:
        wares(d,w,style)
        for u in (11,w-12):d.line((u,20,u,24),fill=GOLD)
    d.rectangle((w//2-6,38,w//2+6,45),fill=IVORY,outline=REED[0])
    d.line((w//2-3,40,w//2+3,40),fill=paint[1])
    d.line((w//2-3,42,w//2+1,42),fill=paint[2])
    return im


def pansy(d,x,y,paint):
    for dx,dy in ((-2,0),(2,0),(0,-2),(0,2)):
        u=x+dx;v=y+dy
        d.rectangle((u-1,v-1,u+1,v+1),fill=paint[1])
        d.line((u-1,v-1,u,v),fill=paint[3],width=2)
    d.rectangle((x-1,y-1,x+1,y+1),fill="#ffcf62",outline=BRASS[1])
    d.point((x,y),fill=LIGHT)


def vine(d,x,y,n,paint):
    for j in range(n):
        u=x+(j%2)*3-1;v=y+j*3
        d.ellipse((u-3,v-3,u+3,v+3),fill=SPRING[1],outline=SPRING[0])
        d.ellipse((u-2,v-2,u+1,v),fill=SPRING[3])
        if j%3==1:pansy(d,u,v+1,paint)


@catalog("pergola","gate","festival_gate","stone_arch","timbers")
def shelter(name,style,f):
    if style=="sealed":
        from .heritage import seal
        return seal()
    stone=name=="stone_arch"
    mine=name=="timbers"
    little=name=="pergola"
    w,h=(48,32) if mine else (72,49) if little or stone else (72,60)
    im,d=board(w,h)
    mid=w//2
    wood=FLINT if stone else REED if little or mine else SCARLET
    for x in (mid-16*(1 if mine else 2),mid+16*(1 if mine else 2)-1):
        if stone:continue
        if not mine:
            d.rectangle((x-4,13,x+4,h-5),fill=wood[1],outline=wood[0])
            d.line((x-3,19,x-3,h-6),fill=wood[3])
        post(d,x,9,h-2,wood)
        plinth(d,x,h-1,4,FLINT)
        if not mine:
            d.rectangle((x-3,h-18,x+3,h-14),fill=wood[1],outline=wood[0])
            d.line((x-2,h-17,x+2,h-17),fill=GOLD)
        if name in ("gate","festival_gate"):
            d.rectangle((x-4,21,x+4,24),fill=REED[1],outline=REED[0])
            d.line((x-3,22,x+3,22),fill=GOLD)
    if stone:
        for x in (4,67):
            for j in range(3):
                v=25+7*j
                d.rectangle((x-4,v,x+4,v+6),fill=FLINT[2],outline=FLINT[0])
                d.line((x-2,v+1,x+3,v+1),fill=FLINT[4])
            plinth(d,x,h-1,4)
        for j in range(11):
            a=tau*(.5+j/22)
            b=a+tau/22
            def at(t,w,h):
                return (mid+round(w*cos(t)),29+round(h*sin(t)))
            q=[at(a,36,26),at(b,36,26),at(b,26,18),at(a,26,18)]
            d.polygon(q,fill=FLINT[3-j%2],outline=FLINT[0])
            d.line((q[0][0],q[0][1]-1,q[1][0],q[1][1]-1),fill=FLINT[4])
            d.line((q[2][0],q[2][1]-1,q[3][0],q[3][1]-1),fill=FLINT[1])
        d.polygon([(29,1),(43,1),(40,13),(32,13)],fill=BRASS[3],outline=FLINT[0])
        d.polygon([(32,4),(40,4),(36,10)],fill=SEA[2],outline=SEA[0])
        if style=="green":
            vine(d,11,10,5,BRASS)
            vine(d,63,13,3,SCARLET)
    elif mine:
        d.rectangle((1,1,w-2,9),fill=REED[2],outline=REED[0])
        for u in (4,w-16):
            d.rectangle((u,3,u+11,7),fill=SEAL[2],outline=SEAL[0])
            for x in (u+2,u+9):d.point((x,5),fill=LIGHT)
        for u in range(2,45,7):d.line((u,2,u+2,2),fill=CANE[3])
        for u,a in ((8,16),(39,31)):
            d.line((u,17,a,9),fill=REED[0],width=5)
            d.line((u,17,a,9),fill=REED[3],width=3)
    elif little:
        for u in range(5,68,7):
            d.line((u,13,u+7,25),fill=REED[0],width=3)
            d.line((u,13,u+7,25),fill=REED[3])
        course(d,1,70,20,REED)
        hip(im,0,1,w-1,15,DARK)
        hue=VIOLET if style=="lilac" else BERRY
        for u in range(6,w-4,6):vine(d,u,14,1+(u//6)%3,hue)
        for u in (5,66):vine(d,u,19,7,hue)
    else:
        course(d,0,71,24 if name=="gate" else 21,SCARLET)
        eave(d,mid,15,36,13,COPPER if name=="gate" else DARK)
        d.rectangle((29,14,43,27),fill=GOLD,outline=IRON)
        d.rectangle((31,16,41,25),fill=REED[0])
        d.polygon([(32,21),(36,17),(40,21),(36,24)],fill=GOLD)
        if name=="festival_gate":
            for x in (12,59):
                d.line((x,20,x,28),fill=REED[0])
                d.ellipse((x-5,26,x+5,38),fill=BERRY[2],outline=IRON)
                d.line((x-2,28,x-2,35),fill=BERRY[4],width=2)
                for v in (26,38):d.line((x-2,v,x+2,v),fill=GOLD)
    return im


@catalog("braziers",frames=6)
def signal(name,style,f):
    from .springs import flame
    im,d=board(26,50)
    post(d,13,20,46,BRASS)
    plinth(d,13,49,8,FLINT)
    for j in (-1,1):
        d.line((13+j*3,36,13+j*9,26,13+j*9,21),fill=IRON,width=3)
        d.line((13+j*3,36,13+j*9,26,13+j*9,21),fill=BRASS[3])
    im.alpha_composite(flame(f),(4,0))
    course(d,1,24,18,BRASS)
    d.polygon([(5,22),(20,22),(16,29),(9,29)],fill=BRASS[2],outline=BRASS[0])
    d.polygon([(9,22),(13,22),(13,27)],fill=GOLD)
    return im


@catalog("fountain",frames=8)
def jet(name,style,f):
    from .fontaines import art
    return art(style,f)


@catalog("lilies",frames=8)
def pads(name,style,f):
    im,d=board(46,22)
    for i,(x,y,r) in enumerate(((9,9,8),(26,15,8),(37,6,7))):
        drift=round(sin(tau*(f+3*i)/8))
        x+=drift
        d.arc((x-r-1,y-4,x+r+1,y+6),34,154,fill="#91dada")
        d.ellipse((x-r,y-3,x+r,y+5),fill=(49,102,137,167))
        d.pieslice((x-r,y-4,x+r,y+3),i*113+31,i*113+356,fill="#519757",outline="#356570")
        d.arc((x-r+1,y-3,x+r-1,y+1),163,310,fill="#a0cd71")
        d.line((x-4,y,x+1,y-1),fill="#81b358")
        if i==1 or (style=="rose" and i==0):
            for u in (-3,0,3):
                d.ellipse((x+u-2,y-5+(u!=0),x+u+2,y),fill="#f49b9e",outline="#895470")
                d.line((x+u-1,y-3,x+u+1,y-4),fill=LIGHT)
            d.line((x-1,y-1,x+1,y-1),fill=GOLD)
    return im


PORTS={"galar_hulbury","galar_9","alola_9","alola_konikoni","alola_seafolk",
       "alola_heahea","alola_hauoli_marina","alola_aether_conservation","alola_aether_docks"}
CITIES={"galar_hammerlocke","galar_wyndon","galar_motostoke","galar_spikemuth","alola_po"}
FROST={"galar_10","galar_circhester","galar_8_snow","galar_9_tunnel"}


def parish(p):
    if p.id.startswith("crown_") or p.id in FROST or p.base in ("snow","snowfield"):return "frost"
    if p.id in PORTS:return "port"
    if p.id in CITIES:return "city"
    return "atoll" if p.id.startswith(("alola_","armor_")) else "country"


def variation(p,name,x,y):
    v=speckle(x,y,p.salt)
    if name in ("market_canopy","stall","tea") and (x,y) in getattr(p,"stands",{}):return p.stands[x,y][0]
    if name in ("sign","streetlamp","sea_lantern"):return parish(p)
    if name=="gianttree":return "honey" if p.id=="armor_honey_island" else "oak"
    if name=="jelly":return "orchid" if v%2 else "cyan"
    if name=="coral":return "peach" if v%3 else "lilac"
    if name=="capsule" and "lab" in p.id:return "violet"
    if name=="canoe":return ("sea","gold","sun")[(x//2+v)%3] if p.id!="crown_lake" else "sun"
    if name=="planter":return "rose" if (x+y)%3 else "iris"
    if name in ("pipes","minecart"):return "slate" if v%3==0 else "copper"
    if name=="barrier":return "salt" if p.id.endswith("_17") else "works"
    if name=="trough":return "stone" if "beach" in p.id else "plain"
    if name=="buoy":return "red" if (p.salt&1) else "gold"
    if name=="lilies":return "rose" if v%4==1 else "white"
    if name=="fountain":
        if p.id=="alola_heahea":return "rose" if x==47 else "shell"
        if p.id=="alola_royal":return "sun" if x==16 else "iris" if y==26 else "rose"
        return "lily"
    if name=="crate":return ("rough","tag","pale")[v%3]
    if name=="gate" and p.id=="crown_ruins":return "sealed"
    if name=="stone_arch":return "green" if p.base in ("meadow","lawn") else "sand"
    if name=="pergola":return "lilac" if p.salt%3==1 else "coral"
    if name=="beach_umbrella":return ("sky","gold","pink","jade")[(x//3+y//7+p.salt)%4]
    if name=="stall":return ("gold","pink","jade")[v%3]
    if name=="market_canopy":return ("sky","violet","jade")[v%3]
    if name=="tea":return "pink"
    from .waymarks import climate
    palette=climate(p,name,x,y,v)
    if palette:return palette
    from .minerals import vein
    from .wayside_plants import season
    return vein(p,name,x,y,v) or season(p,name,x,y,v)


@lru_cache(None)
def sheet(name,style,phase=0):
    return CATALOGUE[name][0](name,style,phase)


def dress(p):
    if p.indoor:return
    from . import wayside_plants, minerals, waymarks, quayside, heritage
    heritage.offering(p)
    art=p.data["hoenn_art"]
    cycles={k:v for k,v in art.get("prop_cycles",{}).items() if not k.startswith(PREFIX)}
    for row in p.props:
        key,x,y,offset=row
        name=stem(key)
        if name not in CATALOGUE or key.startswith(PREFIX):continue
        if "/architecture/" in key:continue
        if name in ("ruin","lighthouse","dock_office") and any(l<=x<=r and y==b for l,t,r,b,_ in p.buildings):
            continue
        style=variation(p,name,x,y)
        series=[]
        for t in range(CATALOGUE[name][1]):
            filename=PREFIX+style+"/"+name+("_"+str(t) if t else "")+".png"
            p.sheets[filename]=sheet(name,style,t)
            series.append(filename)
        if len(series)>1:cycles[series[0]]=series
        im=p.sheets[series[0]]
        row[0]=series[0]
        # A grove grows from the western pair of cells. A crane rests
        # on the eastern four. Use the same feet as the collision solver
        # even when a new canopy is wider than the old sprite.
        feet=p.bearings.get((key,x,y),(x,))
        shift=8*(feet[0]+feet[-1]-2*x)
        row[3]=[im.width//2-shift,im.height]
        if (key,x,y) in p.bearings:
            # The centre line is calculated from the visible base, not
            # from foliage, smoke or the transparent shadow margin.
            solid=im.getchannel("A").crop((0,max(0,im.height-11),im.width,im.height))
            bounds=solid.point(lambda a:255 if a>160 else 0).getbbox()
            if not bounds:
                p.problems.append(("missing support",name,x,y))
                continue
            left=16*x+8-row[3][0]+bounds[0]
            right=16*x+8-row[3][0]+bounds[2]-1
            if left>=feet[0]*16+16 or right<feet[-1]*16:
                p.problems.append(("bare footprint",name,x,y,feet,(left//16,right//16)))
    if cycles:art["prop_cycles"]=cycles
    else:art.pop("prop_cycles",None)
