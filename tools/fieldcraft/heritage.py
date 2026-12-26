"""The gate, treetops and shrines that end the tundra paths."""
from math import sin,cos,tau
from .street_details import (board,catalog,FLINT,BRASS,IRON,SEA,REED,BERRY,SHADOW,SHADE,
                              LIGHT,STRIPE,SPRING,post,plinth,box,pansy)
from .waymarks import band,loop,glint,ICE,NIGHT,SAND,VERDIGRIS,IRONWORK
from .boroughs import wall,hip,glass,SCARLET,PEACOCK,FACINGS,ROOFS,trough,WHITE
from .tiles import speckle

TARNISH=("#303044","#434961","#617687","#90b2b6","#d3e7ca")
PURPLE=("#32223f","#4c3659","#74527b","#b787aa","#edd2bf")


def seal():
    # The cartouches on both sides carry the live seven-light patterns.
    im,d=board(80,63)
    c=TARNISH
    d.rounded_rectangle((0,48,79,62),radius=5,fill=SHADOW)
    wall(d,(4,10,75,59),FACINGS["ink"],stone=True)
    band(d,1,55,78,61,c)
    for j in range(7):
        y=50-5*j
        l=23+(j%2)*2
        band(d,l,y,79-l,y+5,FLINT)
    d.rounded_rectangle((20,10,59,59),radius=19,fill=c[2],outline=IRON)
    d.rounded_rectangle((24,14,55,65),radius=15,fill=BRASS[2],outline=BRASS[0])
    d.rounded_rectangle((26,16,53,64),radius=13,fill=FLINT[0],outline=BRASS[1])
    for u in (28,41):
        band(d,u,24,u+10,54,ICE)
        d.rectangle((u+2,27,u+7,52),fill=c[1])
        d.line((u+3,30,u+3,47),fill=c[3])
        d.line((u+3,29,u+6,26),fill=c[4])
    for j in (0,1):
        x=0 if j==0 else 55
        band(d,x,14,x+24,57,c)
        band(d,x+2,18,x+22,51,FLINT)
        d.rectangle((x+2,26,x+22,44),fill=NIGHT[1],outline=IRON)
        d.rectangle((x+4,28,x+20,42),fill=NIGHT[0])
        for u in (x+5,x+18):
            band(d,u-2,16,u+2,23,BRASS)
            band(d,u-2,47,u+2,53,BRASS)
        for y in (10,54):band(d,x,y,x+24,y+5,ICE)
    for y,l in ((8,4),(4,9),(1,16)):
        band(d,l,y,79-l,y+4,ICE)
        d.line((l+3,y+1,76-l,y+1),fill=WHITE)
    for j in range(8):
        x=12+j*8
        d.line((x,12,x+2,14,x+5,11),fill=FLINT[0])
    d.polygon([(31,5),(48,5),(44,19),(35,19)],fill=BRASS[2],outline=IRON)
    glint(d,39,11,SEA)
    loop(d,39,38,11,BRASS)
    loop(d,39,38,7,c)
    band(d,26,55,53,61,FLINT)
    for x in (1,8,65,72):
        d.ellipse((x,48,x+6,53),fill=ICE[2],outline=ICE[1])
        d.line((x,50,x+3,49,x+5,50),fill=ICE[4])
    return im


ICEPINE=("#283545","#314f55","#487268","#74a08b","#c6dfc0")
BLOSSOM=("#4e3050","#863f60","#bd526b","#f28c83","#ffcd98")
PLUM=("#4e2d4a","#7c3e5a","#a54565","#de7883","#ffb299")
FRUIT=("#5b314a","#952e46","#d34153","#ff754b","#fff181")
APPLE=("#274345","#2e6550","#459149","#87bf45","#cce861")
BARK=("#412c48","#674155","#994d52","#bf7150","#e89d64")
OAK=("#27404a","#286353","#38835c","#62ac50","#aac954")


def bough(d,x,y,r,c,salt=0):
    h=r*4//5
    d.ellipse((x-r,y-h,x+r,y+h),fill=c[1],outline=c[0])
    d.ellipse((x-r+1,y-h+1,x+r-2,y+h-3),fill=c[2])
    d.ellipse((x-r+2,y-h+1,x+r-5,y+h//2-3),fill=c[3])
    # Each shelf of the crown casts its own scalloped edge. Tiny
    # notches on its underside break the repeated circular outline.
    for i in range(r*r//4):
        v=speckle(i+salt,x,y)
        u=v%(2*r-4)-r+2
        w=(v//1009)%(2*h)-h+1
        if (u*u*h*h+w*w*r*r)>r*r*h*h:continue
        a=x+u;b=y+w
        tone=3 if w<0 else 2 if w<h//2 else 1
        if u>r*2//3:tone=max(1,tone-1)
        if v%3==1:tone=max(1,tone-1)
        if w==h or (w>0 and v%7==2):
            d.ellipse((a-3,b-2,a+3,b+1),fill=c[0])
        d.line((a-3,b-2,a,b,a+2,b-2),fill=c[tone],width=2)
        d.line((a-2,b-3,a,b-2,a+1,b-3),fill=c[tone+1])
        if w<0 and v%4==0:d.line((a-2,b-4,a,b-3),fill=c[4])


def blossom(d,x,y,c):
    for i,j in ((0,-2),(-2,0),(2,0),(-1,2),(1,2)):
        d.line((x+i-1,y+j,x+i+1,y+j),fill=c,width=2)
    d.rectangle((x-1,y-1,x+1,y+1),fill=FRUIT[3])
    d.point((x,y-1),fill=WHITE)


def root(d,x,y,s,c):
    def points(items):
        return [(x+round(i*s),y+round(j*s)) for i,j in items]
    outline=[(-48,-4),(-38,-10),(-27,-12),(-17,-19),(-12,-32),(-38,-52),
             (-34,-55),(-12,-47),(8,-53),(34,-59),(39,-54),(13,-34),
             (17,-19),(25,-12),(37,-11),(52,-3),(23,-4),(14,-8),(9,-4),(3,0),
             (0,-4),(-7,-5),(-24,-2),(-20,-7)]
    d.polygon(points(outline),fill=c[1],outline=c[0])
    for delta,ends in ((-10,[(-12,-22),(-21,-12),(-39,-7)]),(-5,[(-5,-20),(-9,-10),(-18,-5)]),
                        (2,[(1,-22),(-1,-13),(2,-5)]),(8,[(7,-27),(12,-14),(23,-6)]),
                        (13,[(14,-25),(17,-16),(28,-10),(41,-6)])):
        path=[(delta,-44)]+ends
        for n,w in ((0,7),(2,5),(3,2)):
            d.line(points(path),fill=c[n],width=max(1,round(s*w)))
    d.line(points([(-31,-49),(-9,-34),(-14,-17),(-24,-10)]),fill=c[3],width=2)
    d.line(points([(36,-55),(11,-39),(9,-26),(19,-14)]),fill=c[2],width=2)
    if s>.75:
        d.ellipse((x-9,y-31,x+1,y-20),fill=c[2],outline=c[0])
        d.ellipse((x-6,y-28,x-2,y-23),fill=c[0])
        d.arc((x-8,y-30,x+1,y-20),70,163,fill=c[3])


@catalog("gianttree")
def old_tree(name,style,f):
    im,d=board(66,70)
    honey=style=="honey"
    p=APPLE if honey else OAK
    d.ellipse((5,54,61,69),fill=SHADOW)
    d.ellipse((8,57,55,65),fill=SHADE)
    root(d,32,67,.45,REED)
    for i,(x,y,r) in enumerate(((30,39,17),(50,35,13),(14,37,12),(41,27,15),(22,25,16),
                                  (51,23,10),(34,18,15),(31,33,11),(27,11,9))):
        bough(d,x,y,r,p,i)
    if honey:
        for x,y in ((8,37),(38,31),(17,28),(28,42),(36,16),(46,37),(26,20),(52,21)):
            blossom(d,x,y,"#ffde74")
        d.line((50,41,50,51),fill=REED[0],width=2)
        d.ellipse((45,46,55,58),fill=BRASS[3],outline=REED[0])
        for i in range(48,57,3):d.line((46,i,54,i),fill=BRASS[1])
        d.ellipse((50,51,53,54),fill=REED[0])
    return im


@catalog("dyna_tree",frames=12)
def fruit_tree(name,style,f):
    im,d=board(144,135)
    d.ellipse((3,93,141,134),fill=SHADOW)
    d.ellipse((14,98,131,131),fill=SHADE)
    for i in range(17):
        x=7+i*8
        y=102+round(23*sin(i*tau/32))
        bough(d,x,y,6+i%3,APPLE,i)
    root(d,71,131,1.03,BARK)
    for i,(x,y,r) in enumerate(((73,67,32),(103,69,24),(30,66,24),(45,71,23),(123,60,17),
                                  (18,58,16),(85,60,29),(50,48,29),(113,44,19),(29,39,18),
                                  (86,37,25),(47,29,17),(74,24,24),(67,57,21),(94,72,17),(52,75,20))):
        bough(d,x,y,r,BLOSSOM if i%4 else PLUM,i)
    for x,y in ((5,102),(135,103),(20,110),(117,115),(38,119),(55,96),(94,103),(26,100),(113,102)):
        bough(d,x,y,7,APPLE,x)
        blossom(d,x+1,y-2,"#ff878b")
    for i,(x,y,r) in enumerate(((17,73,6),(93,43,7),(118,74,6),(65,21,6),(44,78,6),(77,77,5),(47,50,5))):
        # Wind turns the leaves. The heavy fruit moves only a pixel or two.
        u=x+round(sin(tau*(f+i)/12))
        d.line((x+4,y-r-4,u,y-2),fill=BARK[0],width=2)
        d.polygon([(u,y-r),(u+5,y-r-6),(u+10,y-r-6),(u+6,y-r+1)],fill=APPLE[3],outline=APPLE[0])
        d.ellipse((u-r,y-r,u+r,y+r+2),fill=FRUIT[1],outline=FRUIT[0])
        d.ellipse((u-r+1,y-r+1,u+r-1,y+r-1),fill=FRUIT[2])
        d.arc((u-r+1,y-r+1,u+r-1,y+r-1),151,295,fill=FRUIT[3],width=3)
        d.line((u-3,y-1,u-1,y-3),fill=WHITE,width=2)
        d.line((u+1,y+4,u+3,y+2),fill=FRUIT[4])
    for i in range(9):
        x=5+i*15
        t=(f+5*i)%12
        u=x+round(3*sin(t*tau/12))
        y=72+(i*7)%24+2*t
        if t not in (0,11):
            d.line((u,y,u+2,y+t%2),fill=PLUM[2],width=2)
            d.line((u+1,y-1,u+3,y-2),fill="#ffbfbd")
    return im


def rime(d,l,y,r):
    d.line((l,y+2,r,y+2),fill=ICE[2],width=2)
    d.line((l+1,y,r-1,y),fill=ICE[4],width=3)
    for x in range(l+3,r-1,7):
        h=speckle(x,y) % 5
        d.line((x,y,x,y+2+h),fill=ICE[3],width=2)
        d.line((x,y-1,x,y+h),fill=ICE[4])


@catalog("crown_shrine")
def orchard(name,style,f):
    im,d=board(144,110)
    c=TARNISH
    d.rounded_rectangle((0,70,143,109),radius=10,fill=SHADOW)
    wall(d,(4,52,139,104),FACINGS["ice"],stone=True)
    # Recessed court beneath a living tree, flanked by broken colonnades.
    for j in range(4):band(d,34+j*2,102-6*j,109-j*2,107-6*j,ICE)
    root(d,72,89,.9,REED)
    for i,(x,y,r) in enumerate(((90,43,26),(56,45,20),(39,43,23),(110,38,19),(62,27,28),(87,31,23),
                                  (42,30,17),(57,50,15),(91,45,15),(76,17,16))):
        bough(d,x,y,r,ICEPINE,i)
        d.arc((x-r+2,y-r*4//5+1,x+r-3,y+7),211,308,fill=ICE[3],width=4)
        d.arc((x-r+2,y-r*4//5,x+r-3,y+6),218,303,fill=ICE[4],width=3)
    for j in (0,1):
        a=0 if not j else 94
        wall(d,(a+3,64,a+46,98),FACINGS["ice"],stone=True)
        d.rounded_rectangle((a+13,61,a+36,97),radius=11,fill=c[1],outline=c[0])
        d.rounded_rectangle((a+16,65,a+33,96),radius=8,fill=c[0],outline=c[3])
        d.line((a+25,69,a+25,91),fill=c[2],width=2)
        for u in (a+7,a+42):
            band(d,u-5,56,u+5,96,ICE)
            d.line((u-2,58,u-2,95),fill=c[4],width=2)
            for y in (56,87,94):
                band(d,u-6,y,u+6,y+6,c)
                d.point((u,y+4),fill=BRASS[3])
        band(d,a,51,a+49,61,c)
        rime(d,a+1,52,a+48)
        d.polygon([(a,52),(a+25,34),(a+49,52)],fill=ICE[1],outline=c[0])
        d.line((a+2,49,a+25,34,a+47,49),fill=ICE[3],width=5)
        d.line((a+1,47,a+25,32,a+48,47),fill=ICE[4],width=4)
        glint(d,a+25,46,BRASS)
        glint(d,a+25,80,ICE)
        band(d,a+1,98,a+47,105,c)
        rime(d,a+3,99,a+45)
    # A shallow ceremonial table with an empty socket and paired offerings.
    d.rounded_rectangle((56,83,87,100),radius=3,fill=c[1],outline=c[0])
    band(d,60,79,83,96,c)
    band(d,55,75,88,84,ICE)
    rime(d,56,75,87)
    for u in (55,88):
        plinth(d,u,103,6,ICE)
        post(d,u,84,99,c)
        band(d,u-6,80,u+6,85,BRASS)
        d.ellipse((u-5,79,u+5,82),outline=ICE[4],fill=REED[0])
    d.ellipse((63,74,80,79),fill=c[1],outline=c[0])
    d.ellipse((66,75,78,78),fill=BRASS[2],outline=BRASS[0])
    for x in (65,72,79):glint(d,x,91,BRASS if x==72 else ICE)
    d.line((67,101,76,101),fill=BRASS[3])
    return im


@catalog("watchtower")
def lookout(name,style,f):
    im,d=board(48,66)
    c=VERDIGRIS
    d.ellipse((0,55,47,65),fill=SHADE)
    for y,l in ((18,9),(35,7),(49,5)):
        wall(d,(l,y,47-l,62),FACINGS["jade"],stone=True)
        band(d,l-2,y,49-l,y+4,c)
    for x in (11,22,33):
        d.rounded_rectangle((x-2,40,x+4,47),radius=3,fill=IRON,outline=c[1])
        d.line((x,42,x,46),fill=c[2],width=2)
    band(d,2,57,45,63,c)
    for x in (11,31):
        d.rounded_rectangle((x,20,x+6,32),radius=2,fill=c[0])
        d.line((x+1,22,x+1,30),fill=c[3])
    d.rectangle((17,20,29,30),fill=SAND[1],outline=IRON)
    glass(d,19,20,9,9,lit=True,bars=4)
    band(d,3,12,44,18,IRONWORK)
    for x in (4,15,26,37):band(d,x,6+(x%2)*3,x+6,14,c)
    for x,t,y in ((13,21,58),(35,31,61),(30,11,32),(6,15,27)):
        for v in range(t,y,2):
            u=x+(v*9//7)%6-2
            d.line((x,v,u,v+3),fill=SPRING[0],width=2)
            d.line((u-1,v,u+2,v+1),fill=SPRING[2+v%3//2],width=2)
        pansy(d,u,y,BERRY)
    return im


@catalog("coral")
def branch(name,style,f):
    im,d=board(46,34)
    c=SCARLET if style=="peach" else PURPLE
    d.ellipse((1,26,44,33),fill=SHADE)
    for u in (13,25,32):
        plinth(d,u,32,10,NIGHT)
    for i,(x,y,dx) in enumerate(((8,8,-5),(28,5,8),(21,2,-4),(38,10,5),(12,20,6))):
        base=(x//2+10,30)
        coords=(base,(x,21),(x+dx,14),(x+dx,y))
        for w,j in ((6,0),(4,2),(2,3)):
            d.line(coords,fill=c[j],width=w)
            d.line((x+dx,14,x-dx//2,9,x-dx//2,y-1),fill=c[j],width=max(1,w-1))
        d.ellipse((x+dx-2,y-2,x+dx+2,y+2),fill=c[3],outline=c[0])
        d.point((x+dx-1,y-1),fill=c[4])
    for u in (5,20,36):
        d.arc((u-3,22,u+4,29),200,327,fill=c[4],width=2)
    return im


@catalog("jelly",frames=12)
def medusa(name,style,f):
    im,d=board(44,52)
    y=18+round(2*sin(f*tau/12))
    c=("#3b285b","#68418f","#8c65bf","#ce9cea","#ffe5df") if style=="orchid" else (
        "#1f315e","#374a8b","#5a7db3","#78c8cf","#e5fedb")
    d.ellipse((2,41,41,51),fill=SHADOW)
    for u in (9,16,24,34):
        d.ellipse((u-6,40,u+6,48),fill=NIGHT[2],outline=NIGHT[0])
        d.arc((u-5,41,u+6,49),200,325,fill=c[3])
    for i in range(6):
        x=8+5*i
        coords=[(x+round(3*cos((j+i+f)*tau/12)),v) for j,v in enumerate(range(y,46-(i%3)*3,2))]
        d.line(coords,fill=c[1],width=3)
        d.line(coords,fill=c[4 if i%2 else 3])
    w=18+round(1.4*sin((f-3)*tau/12))
    d.ellipse((21-w,y-15,21+w,y+11),fill=c[1],outline=c[0])
    d.ellipse((22-w,y-14,19+w,y+8),fill=c[2])
    d.ellipse((24-w,y-13,19+w,y+3),fill=c[3])
    d.arc((26-w,y-12,18+w,y+8),189,265,fill=c[4],width=3)
    d.ellipse((21-w,y-4,21+w,y+11),fill=c[1],outline=c[0])
    d.ellipse((24-w,y-2,18+w,y+8),fill=c[2],outline=c[4])
    for i in range(4):
        x=11+i*7
        d.ellipse((x-2,y+1,x+2,y+5),fill=c[3],outline=c[1])
        d.point((x,y+2),fill=WHITE)
    return im


EVENTS={
    "crown_tree":"feathers",
    "armor_honey_island":"comb",
    "crown_ruins":"seal_lock",
    "crown_iron_temple":"bell_lock",
    "crown_rock_temple":"stone_lock",
    "crown_ice_temple":"frost_lock",
}


def offering(p):
    """Place just the part handled by the event, not another copy of the building."""
    name=EVENTS.get(p.id)
    if not name:return
    im,d=board(18,18)
    d.ellipse((0,11,17,17),fill=SHADOW)
    if name=="feathers":
        for i,(a,b,u,v,c) in enumerate([(8,14,2,4,BRASS),(9,15,11,1,ICE),(8,15,16,5,BERRY)]):
            d.line((a,b,u,v),fill=IRON,width=5)
            d.line((a,b,u,v),fill=c[2],width=3)
            d.line((a,b,u,v),fill=c[4])
            d.line((u-1,v+2,u+1,v+2),fill=c[3])
        d.point((3,1),fill=LIGHT)
        d.point((14,14),fill=LIGHT)
    elif name=="comb":
        for x,y in ((6,6),(12,7),(8,11)):
            d.polygon([(x,y-4),(x+3,y-2),(x+3,y+2),(x,y+4),(x-3,y+2),(x-3,y-2)],fill=BRASS[3],outline=BRASS[0])
            d.ellipse((x-1,y-2,x+1,y+1),fill=BRASS[1])
            d.line((x-2,y-2,x,y-3),fill=LIGHT)
        d.line((13,10,13,15),fill=BRASS[2],width=2)
        d.point((13,15),fill=LIGHT)
    else:
        c={"seal_lock":BRASS,"bell_lock":ICE,"stone_lock":SAND,"frost_lock":SEA}[name]
        band(d,1,11,16,16,TARNISH)
        band(d,3,6,14,12,c)
        if name=="seal_lock":
            loop(d,9,8,6,BRASS)
            d.ellipse((8,6,10,9),fill=LIGHT)
            d.line((9,9,9,11),fill=LIGHT)
        elif name=="frost_lock":
            for a in (0,1,2):
                x=round(cos(tau*a/6)*6)
                y=round(sin(tau*a/6)*6)
                d.line((8-x,7-y,8+x,7+y),fill=ICE[4],width=2)
            d.ellipse((7,6,10,9),fill=ICE[2])
        elif name=="bell_lock":
            d.ellipse((4,2,13,12),fill=ICE[2],outline=IRON)
            d.line((6,4,6,8),fill=LIGHT,width=2)
            d.rectangle((3,9,14,12),fill=BRASS[3],outline=IRON)
            d.line((8,12,9,13),fill=BRASS[4])
        else:
            glint(d,8,7,SAND)
    p.sheets["res://assets/emerald/field/"+name+".png"]=im
