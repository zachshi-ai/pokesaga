"""Deepen the street between the three houses and the training pen."""
from PIL import ImageDraw
from .plan import cells
from .districts import support
from .marina import board
from .tiles import speckle
from .borders import daisies

WOOD="#79443d"
RIM="#553b39"
GOLD="#f6c567"
WHITE="#ffefd3"
BROWN="#b76c44"


def bale(d,x,y):
    d.ellipse((x-10,y-4,x+11,y+2),fill="#bb884a")
    d.rounded_rectangle((x-10,y-12,x+9,y),2,fill="#db963a",outline="#82523f")
    d.rounded_rectangle((x-10,y-16,x+9,y-6),3,fill=GOLD,outline="#a46736")
    for j in range(14):
        a=x-9+speckle(j,y,x)%15
        b=y-14+(5*j%13)
        d.line((a,b,a+2,b-1),fill=WHITE if j%2 else "#b67739")
    for a in (x-6,x+4):d.line((a,y,a,y-10,a+1,y-15),fill=WOOD,width=2)


def trough(d,x,y):
    d.ellipse((x-15,y-5,x+15,y+1),fill="#a07f51")
    d.rounded_rectangle((x-14,y-11,x+14,y),2,fill="#7e8283",outline="#46445b")
    d.rectangle((x-14,y-14,x+14,y-4),fill="#efeae0",outline="#514959")
    d.rectangle((x-12,y-12,x+12,y-6),fill="#62b2ca",outline="#467588")
    d.line((x-10,y-10,x-4,y-10),fill="#c6ffff")
    d.line((x,y-8,x+4,y-8),fill="#c6ffff")
    for a in (-8,7):d.line((x+a,y-3,x+a,y-1),fill="#b7b4ab")


def pen(im):
    d=ImageDraw.Draw(im)
    for j in (16,18):
        for x in range(20*16+4,28*16-4,6):
            n=speckle(x,j,51)
            y=j*16+(n%4 if j==16 else 10+n%3)
            d.line((x-1,y+1,x,y-1,x+4,y+2),fill="#acb364",width=2)
            d.line((x-2,y-1,x+2,y-1),fill="#cddb71")
    for i in range(12):
        x=350+i*6
        y=286+((i+2)%4)*2-abs(i-5)
        d.ellipse((x,y-2,x+3,y),fill="#c49459")
        d.line((x,y+1,x+3,y+1),fill="#f9da92")
    trough(d,337,296)
    bale(d,429,271);bale(d,413,278);bale(d,429,282)
    # A twin bell over the latches marks the two faces usable from
    # the public path. Leave a full tile above the latch for the player.
    for x in (352,368):
        d.rectangle((x,242,x+15,254),fill=BROWN,outline=RIM)
        for y in (244,251):d.line((x+1,y,x+14,y),fill=GOLD)
        d.line((x+2,244,x+13,251),fill=WOOD,width=2)
        d.line((x+2,243,x+13,250),fill=WHITE)
    for u in (351,383):
        d.rectangle((u-2,239,u+2,255),fill=BROWN,outline=WOOD)
        d.rectangle((u-3,239,u+3,242),fill=WHITE,outline=WOOD)
    d.ellipse((363,241,371,249),fill=GOLD,outline=RIM)
    d.line((364,244,368,242),fill=WHITE)
    d.rectangle((362,247,372,249),fill=GOLD,outline=WOOD)
    d.rectangle((366,250,368,251),fill=RIM)


def street(im):
    d=ImageDraw.Draw(im)
    pen(im)
    # The sill continues into a single small fan of stone. Respect the
    # width of the gate between the planters, and stop short of the street.
    for u,v in [(52,176),(105,243),(178,280),(51,292),(439,178)]:
        daisies(d,u,v,2 if u%2 else 3)
    for x,y,n in [(5,11,2),(18,11,2),(25,10,5)]:
        u=x*16+8
        v=16*y+5
        for i in range(n):
            w=10+min(i,3)*2
            a=v+i*5
            d.line((u-w-1,a+4,u+w,a+4),fill="#d5b36e")
            cuts=[u-w]+([u-5,u+4] if i%2 else [u])+[u+w]
            for l,r in zip(cuts,cuts[1:]):
                d.rounded_rectangle((l,a,r-1,a+4),1,fill="#ddaf7b",outline="#b88c5b")
                d.line((l+1,a+1,r-3,a+1),fill="#ffe4af")
        for b in (-8,5):
            d.line((u+b,v+n*5+2,u+b+4,v+n*5+2),fill="#d6b270")
    for i in range(7):
        u=13*16+8
        y=56+i*17
        for a in (-24,23):
            d.line((u+a,y,u+a+(1 if a<0 else -1),y+2),fill="#b7b75c")
            d.point((u+a,y-1),fill="#fff0a2")


def fit(p):
    # The pen is entirely fenced. Do not leave a small walkable island
    # or save arrivals trapped among the straw. The old occupant is in
    # the native prop list and is reused by the moving sprite in-game.
    area=cells(20,16,27,18)
    support(p,area-p.support)
    p.data["street_refuges"]=[[x,y,max(20,min(25,x)),14] for x,y in sorted(area)]
    p.art["paddock"]=[23,17]
    for x in (22,23):
        board(p,{(x,15)},"围栏边有只黄铜铃。")
        p.objects[-1]["paddock_bell"]=True
    p.depth.append(street)
    p.linking([(18,11),(18,13),(22,14),(23,14),(25,10)])
