"""Working buildings and hillside monuments.

Each town has a readable silhouette at the standard camera distance.
A gate stays centred on its own travel cell, including the asymmetric
casting shed. Moving parts use the field prop clock.
"""
from math import sin,cos,tau
from PIL import Image,ImageDraw
from .boroughs import (PREFIX,EDGE,IVORY,GOLD,NIGHT,WHITE,ROOFS,FACINGS,
                       VIOLET,PEACOCK,SCARLET,wall,glass,powder,lintel,
                       sidepost,gable,hip,dome,blind,trough,balustrade)
from .market_street import clock,iron_arch

BRICK=("#e59a72","#ca765f","#a35b55","#86465a","#ffc58f")
STEEL=("#4a4158","#674659","#8a5a65","#ae7766","#f3b174")
COPPER=ROOFS["rust"]
SLATE=ROOFS["slate"]


def course(d,l,r,y,paint):
    for j,c in enumerate((EDGE,paint[4],paint[2],paint[1],EDGE)):
        d.line((l,y+j,r,y+j),fill=c)
    for u in range(l+4,r-1,12):
        d.point((u,y+2),fill=EDGE)


def pennant(d,x,y,paint):
    d.line((x,y,x,y+18),fill=NIGHT,width=2)
    d.line((x,y+2,x,y+16),fill=IVORY)
    d.polygon(((x+1,y+1),(x+13,y+4),(x+1,y+8)),fill=paint[2],outline=paint[0])
    d.line((x+2,y+3,x+7,y+4),fill=GOLD)
    d.rectangle((x-1,y-1,x+2,y+2),fill=GOLD,outline=EDGE)


def spire(d,x,y,r,palette):
    d.polygon(((x-r,y),(x,y-r*2),(x+r,y)),fill=palette[1],outline=EDGE)
    d.polygon(((x-r+1,y-1),(x,y-r*2+2),(x+4,y-1)),fill=palette[3])
    for k in range(3,2*r-2,4):
        s=r-(k+1)//2
        d.line((x-s,y-k,x+s,y-k),fill=palette[1])
        d.line((x-s,y-k-1,x,y-k-1),fill=palette[4])
    d.line((x,y-r*2+1,x-r+1,y),fill=palette[-1])
    course(d,x-r,x+r,y,palette)


def arrow_loop(d,x,y):
    d.rounded_rectangle((x-3,y-1,x+3,y+12),radius=3,fill=EDGE,outline="#a16160")
    d.line((x-1,y+3,x-1,y+10),fill="#76b9d1",width=2)
    d.line((x-2,y+5,x+2,y+5),fill=GOLD)
    d.line((x-4,y+12,x+4,y+12),fill=IVORY)


def gatehouse():
    p=Image.new("RGBA",(112,119))
    d=ImageDraw.Draw(p)
    roof=ROOFS["slate"]
    for u in (30,81):
        wall(d,(u-11,43,u+11,94),BRICK,stone=True)
        spire(d,u,43,13,roof)
        arrow_loop(d,u,51)
    wall(d,(39,44,72,93),BRICK,stone=True)
    pennant(d,55,2,SCARLET)
    spire(d,55,46,16,roof)
    clock(d,55,60,8)
    wall(d,(4,76,107,117),BRICK,stone=True)
    for l in range(7,106,10):
        d.rectangle((l,69,l+6,79),fill=BRICK[0],outline=EDGE)
        d.line((l+1,70,l+5,70),fill=IVORY)
    course(d,2,109,76,COPPER)
    for x in (15,96):
        wall(d,(x-12,62,x+12,116),BRICK,stone=True)
        for i in (-13,-6,2,9):
            d.rectangle((x+i,55,x+i+5,64),fill=BRICK[0],outline=EDGE)
            d.line((x+i+1,56,x+i+4,56),fill=IVORY)
        course(d,x-14,x+14,62,STEEL)
        for v in (74,92):arrow_loop(d,x,v)
        course(d,x-14,x+14,109,STEEL)
    for x in (35,76):
        d.polygon(((x-4,82),(x+4,82),(x+4,97),(x,102),(x-4,97)),fill="#ae3645",outline="#6f3b42")
        d.line((x,83,x,96),fill=GOLD,width=3)
        d.line((x-3,89,x+3,89),fill=IVORY)
    # The wicket in the portcullis, with a single bright sill below.
    for r,c in ((16,EDGE),(15,BRICK[2]),(12,IVORY),(11,EDGE)):
        d.rounded_rectangle((56-r,95-r,55+r,131),radius=r-1,fill=c)
    d.rectangle((48,96,63,116),fill=STEEL[1])
    for x in range(48,64,4):d.line((x,93,x,116),fill=NIGHT)
    for y in (97,109):
        d.line((46,y,65,y),fill=EDGE,width=3)
        for x in range(48,65,5):d.point((x,y),fill=IVORY)
    d.ellipse((57,101,61,105),outline=GOLD,width=2)
    course(d,44,67,114,COPPER)
    d.polygon(((48,67),(63,67),(61,75),(55,80),(50,75)),fill=SCARLET[1],outline=EDGE)
    d.line((51,70,55,74,60,70),fill=GOLD,width=2)
    return p


def casting(phase=0):
    p=Image.new("RGBA",(96,86))
    d=ImageDraw.Draw(p)
    for u,base in ((10,14),(23,21)):
        for i in range(5):
            n=(i*3+phase*.25)%14
            x=u+int(n*.8)
            y=base-1-int(n)
            r=1+int(n*.25)
            d.ellipse((x-r+1,y-r,x+r+2,y+r),fill=(151,144,160,round(190-n*12)))
            d.ellipse((x-r,y-r,x+r,y+r-1),fill=(250,235,215,round(233-n*15)))
        wall(d,(u-4,base,u+4,60),BRICK,stone=True)
        course(d,u-5,u+5,base,STEEL)
        d.line((u-4,base+9,u+4,base+9),fill=IVORY,width=2)
    wall(d,(3,45,93,84),BRICK,stone=True)
    for u in (28,50,72):
        d.polygon(((u-6,46),(u+18,28),(u+18,46)),fill=STEEL[2],outline=EDGE)
        glass(d,u+8,37,9,9,bars=3)
        d.line((u-8,45,u+18,26),fill=NIGHT,width=6)
        d.line((u-8,43,u+18,24),fill=SLATE[3],width=2)
        d.line((u-8,44,u+18,25),fill=WHITE)
    course(d,1,94,46,STEEL)
    for u in (6,26,53,90):sidepost(d,u,51,83,STEEL)
    for x in (8,57):glass(d,x,56,15,17,lit=True,bars=5)
    for y in (32,43,54):
        for u in (31,37,43):
            d.polygon(((u+2,y),(u+5,y+5),(u+2,y+10),(u-1,y+5)),fill=PEACOCK[1],outline=GOLD)
        d.line((28,y,51,y),fill=COPPER[3])
    lintel(d,40,85,COPPER,glassdoor=False)
    iron_arch(d,28,50,52,60,COPPER,True)
    # The twelve-tooth flywheel makes one twelfth of a turn per cycle.
    x,y=74,66
    d.ellipse((x-16,y-16,x+17,y+17),fill=NIGHT,outline="#905150")
    for i in range(12):
        a=tau*(i+phase/12)/12
        u=x+round(15*cos(a));v=y+round(15*sin(a))
        d.rectangle((u-2,v-2,u+2,v+2),fill=GOLD,outline=EDGE)
        if i%2==0:d.line((x,y,u,v),fill="#dd875b",width=3)
    for r,c in ((14,EDGE),(13,GOLD),(12,COPPER[3]),(11,COPPER[2])):
        d.ellipse((x-r,y-r,x+r,y+r),outline=c)
    d.ellipse((x-5,y-5,x+5,y+5),fill=STEEL[2],outline=EDGE)
    d.ellipse((x-3,y-3,x+3,y+3),fill=GOLD,outline=EDGE)
    return p


def light(phase=0):
    p=Image.new("RGBA",(48,111))
    d=ImageDraw.Draw(p)
    for y in range(39,108):
        r=11+(y-39)//10
        red=(y-33)//13%2==1
        ramp=SCARLET if red else ("#6e7286","#97a9bd","#cad1d3","#f0e9d2",WHITE)
        for shrink,k in ((0,0),(1,1),(5,2),(9,3),(14,4)):
            left=24-r+min(shrink,2)+max(shrink-9,0)
            d.line((left,y,23+r-shrink,y),fill=ramp[k])
    course(d,3,44,105,SLATE)
    for x in (19,29):arrow_loop(d,x,51)
    lintel(d,24,110,SLATE,glassdoor=False)
    wall(d,(10,20,37,41),FACINGS["limestone"])
    glass(d,11,23,26,15)
    v=23+round(10*sin(tau*phase/16))
    if phase<=4 or phase>=12:
        for r,c in [(7,"#f19641"),(5,"#f3cb5d"),(3,"#fffcd9")]:
            d.ellipse((max(12,v-r),30-r,min(35,v+r),30+r),fill=c)
    for x in (11,18,29,36):d.line((x,20,x,41),fill=EDGE,width=2)
    balustrade(d,5,33,38)
    course(d,2,45,41,SLATE)
    dome(d,24,19,15,SCARLET)
    d.line((24,1,24,8),fill=EDGE,width=2)
    d.ellipse((22,1,26,5),fill=GOLD,outline=NIGHT)
    return p


def lantern_market():
    p=Image.new("RGBA",(80,88))
    d=ImageDraw.Draw(p)
    wall(d,(4,31,75,86),FACINGS["shell"],wood=True)
    hip(p,2,8,77,36,ROOFS["teal"],metal=True)
    for x in (12,60):
        glass(d,x-5,42,17,10,bars=5)
        blind(d,x-6,x+12,55,PEACOCK)
        d.rectangle((x-5,65,x+11,78),fill=NIGHT,outline=EDGE)
        for j in range(3):
            u=x-4+5*j
            d.ellipse((u,66+j,u+4,75+j),fill=("#62acc8","#fabf86","#e97965")[j],outline="#2f6081")
            d.point((u+2,68+j),fill=WHITE)
        course(d,x-6,x+11,77,STEEL)
    for x in (5,26,53,74):sidepost(d,x,38,85,PEACOCK)
    lintel(d,40,87,PEACOCK,glassdoor=False)
    gable(p,40,47,20,ROOFS["teal"],height=19)
    d.ellipse((26,34,54,53),fill=PEACOCK[0],outline=WHITE)
    d.ellipse((32,40,46,47),fill="#b7e5db",outline=IVORY)
    d.polygon(((43,44),(49,40),(49,48)),fill=GOLD)
    d.point((35,43),fill=NIGHT)
    for u in (27,53):
        d.line((u,50,u,69),fill=NIGHT)
        d.ellipse((u-4,53,u+4,65),fill=SCARLET[2],outline=EDGE)
        for y in (56,61):d.line((u-3,y,u+3,y),fill=IVORY)
    return p


def stalls():
    p=Image.new("RGBA",(80,86))
    d=ImageDraw.Draw(p)
    for u in (6,73):
        sidepost(d,u,10,84,COPPER)
        d.polygon(((u-3,13),(u+3,13),(u+3,36),(u,33),(u-3,36)),fill="#bd5250",outline="#744248")
        d.line((u-2,17,u+2,17),fill=WHITE)
        d.line((u,21,u,28),fill=GOLD)
        d.ellipse((u-3,4,u+3,10),fill=GOLD,outline=EDGE)
    wall(d,(10,43,69,84),FACINGS["copper"],stone=True)
    d.rounded_rectangle((22,15,57,97),radius=17,fill=PEACOCK[0],outline=EDGE)
    for x in (10,69):
        d.line((x,43,39,16),fill=EDGE,width=5)
        d.line((x,42,39,15),fill=GOLD,width=2)
    d.rounded_rectangle((26,19,53,93),radius=12,fill="#efbb63",outline=GOLD)
    d.rounded_rectangle((29,26,50,93),radius=11,fill="#643e4d",outline=EDGE)
    for u in (25,54):sidepost(d,u,38,84,COPPER)
    for x in (4,54):
        d.rectangle((x,52,x+21,84),fill=EDGE)
        for i in (0,5,10):
            d.rectangle((x+3,59+i,x+18,65+i),fill=("#bd5648","#578c97","#ca8541")[i//5],outline=NIGHT)
            d.line((x+5,60+i,x+5,63+i),fill=IVORY)
        course(d,x,x+21,77,COPPER)
        for k in range(5):
            u=x+k*4
            d.polygon(((u+3,40),(u+7,40),(u+4,56),(u,56)),fill=GOLD if k%2 else SCARLET[2])
            d.ellipse((u,54,u+4,58),fill=IVORY if k%2 else SCARLET[1],outline=EDGE)
    for y in (32,43,54):
        for u in (31,37,43):
            d.polygon(((u+2,y),(u+5,y+5),(u+2,y+10),(u-1,y+5)),fill=PEACOCK[1],outline=GOLD)
        d.line((28,y,51,y),fill=COPPER[3])
    lintel(d,40,85,COPPER,glassdoor=False)
    d.ellipse((30,7,49,27),fill=PEACOCK[0],outline=GOLD)
    for dx,dy in ((0,1),(1,0)):
        d.line((40-6*dx,17-6*dy,40+6*dx,17+6*dy),fill=IVORY,width=2)
    d.polygon(((40,11),(44,17),(40,23),(36,17)),fill="#eb7852",outline=GOLD)
    return p


def lantern_hall():
    p=Image.new("RGBA",(80,90))
    d=ImageDraw.Draw(p)
    for x in (16,64):
        wall(d,(x-13,49,x+12,85),FACINGS["lavender"],wood=True)
        dome(d,x,47,14,VIOLET)
        d.ellipse((x-8,56,x+8,72),fill=VIOLET[1],outline=NIGHT)
        d.ellipse((x-6,58,x+6,70),fill="#f8e892",outline=IVORY)
        d.line((x,58,x,70),fill=VIOLET[1])
        d.line((x-6,64,x+6,64),fill=VIOLET[1])
        trough(d,x-8,77,16,"#cdaaff")
    wall(d,(22,38,57,88),FACINGS["lavender"])
    for x in (23,56):sidepost(d,x,48,87,VIOLET)
    lintel(d,40,89,VIOLET,glassdoor=False)
    dome(d,40,43,24,VIOLET)
    for a in (-1,0,1):
        x,y=40+a*13,36-8*(1-abs(a))
        d.ellipse((x-4,y-4,x+4,y+4),fill="#ecb7cd",outline=VIOLET[0])
        d.arc((x-3,y-3,x+3,y+3),150,280,fill="#fff3cb",width=2)
    d.line((40,6,40,21),fill=EDGE,width=2)
    d.ellipse((34,1,46,13),fill=GOLD,outline=EDGE)
    d.ellipse((37,1,47,10),fill=VIOLET[2],outline=VIOLET[1])
    for i in range(5):
        a=tau*i/5-tau/4
        u=40+round(7*cos(a));v=50+round(7*sin(a))
        d.ellipse((u-5,v-5,u+5,v+5),fill="#eb9aba",outline=VIOLET[1])
        d.arc((u-4,v-4,u+4,v+4),200,300,fill=WHITE)
    d.ellipse((35,45,45,55),fill=GOLD,outline=VIOLET[0])
    d.ellipse((37,47,41,50),fill=IVORY)
    return p


def stage(phase=0):
    p=Image.new("RGBA",(80,80))
    d=ImageDraw.Draw(p)
    wall(d,(2,27,77,77),FACINGS["ink"],stone=True)
    neon=("#8ddfec","#fda1cf","#ffde68")
    for j,x in enumerate((3,28,53)):
        d.polygon(((x,27),(x+22,7),(x+22,27)),fill=VIOLET[0],outline=EDGE)
        d.line((x,26,x+22,6),fill=NIGHT,width=5)
        d.line((x,26,x+22,6),fill=neon[(j+phase//4)%3])
        d.line((x+19,14,x+19,23),fill=VIOLET[2],width=3)
    for x in (4,56):
        d.rectangle((x,36,x+19,75),fill="#514862",outline=NIGHT)
        d.line((x+1,37,x+17,37),fill=VIOLET[3])
        for y in (46,65):
            r=7-(phase//2)%2
            for s,c in ((8,NIGHT),(r,VIOLET[1]),(r-2,NIGHT),(2,VIOLET[3])):
                d.ellipse((x+10-s,y-s,x+10+s,y+s),fill=c)
        for i in range(4):
            d.line((x+i*5+1,32,x+i*5+3,32),fill=neon[(i+phase//4)%3])
    lintel(d,40,79,VIOLET)
    for x in (26,53):
        d.line((x,48,x,76),fill=NIGHT,width=3)
        d.line((x,49,x,73),fill=neon[0])
    d.rounded_rectangle((20,23,59,49),radius=7,fill=NIGHT,outline=VIOLET[3])
    for i,x in enumerate(range(24,57,3)):
        n=(i*5+phase//3)%7
        d.line((x,45,x,45-n-1),fill=VIOLET[1],width=2)
    d.line((23,33,31,33,34,28,38,41,44,25,49,37,52,33,56,33),fill=neon[1],width=2)
    return p


# Match the seven floor inlays in the three chamber plans.
SEALS={
    "iron":((0,-2),(-1,-1),(1,-1),(0,0),(-1,1),(1,1),(0,2)),
    "rock":((-1,-2),(0,-2),(1,-2),(0,-1),(0,0),(0,1),(0,2)),
    "ice":((-1,-2),(1,-2),(-2,0),(0,0),(2,0),(-1,2),(1,2)),
}


def chamber(kind):
    h={"ice":72,"iron":63,"rock":57}[kind]
    p=Image.new("RGBA",(48,h))
    d=ImageDraw.Draw(p)
    body,paint,shine={
        "iron":("ink",SLATE,"#ffbe6b"),
        "rock":("copper",COPPER,"#ffe38a"),
        "ice":("ice",PEACOCK,"#87ffff")}[kind]
    wall(d,(3,h-43,44,h-1),FACINGS[body],stone=True)
    if kind=="iron":
        for u in (1,11,31,41):
            d.rectangle((u,8,u+5,h-29),fill=paint[2],outline=EDGE)
            d.line((u+1,10,u+1,h-30),fill=IVORY)
        course(d,0,47,13,SLATE)
        powder(d,1,46,11)
    if kind=="ice":
        for x,q in ((9,14),(39,14),(16,9),(32,9),(24,0)):
            d.polygon(((x,2+q),(x-7,20+q),(x,37+q),(x+7,20+q)),fill=paint[3],outline=paint[0])
            d.line((x,5+q,x,29+q),fill=IVORY)
            d.line((x-3,16+q,x-1,11+q),fill=WHITE,width=2)
        powder(d,2,45,30)
    if kind=="rock":
        d.polygon(((2,17),(7,4),(38,4),(46,20)),fill=paint[2],outline=EDGE)
        for x in (9,22,35):
            d.line((x,5,x+2,16),fill=paint[1],width=2)
        powder(d,8,37,4)
    d.rounded_rectangle((13,h-24,34,h+4),radius=7,fill=NIGHT,outline=paint[0])
    for x in (6,41):
        sidepost(d,x,h-27,h-1,paint)
        d.line((x,h-20,x,h-11),fill=shine,width=2)
    for y in (h-30,h-27):course(d,1,46,y,paint)
    d.ellipse((11,h-47,36,h-22),fill=paint[0],outline=paint[-1])
    for u,v in SEALS[kind]:
        x=23+4*u;y=h-35+4*v
        d.ellipse((x-1,y-1,x+1,y+1),fill=shine)
    d.line((12,h-2,35,h-2),fill=paint[-1],width=2)
    return p


def eave(d,x,b,r,h,paint):
    ink,lo,mid,hi,tip=paint
    for j in range(h):
        u=round((r-11)*j/h)+11
        y=b-h+j
        d.line((x-u,y,x+u-1,y),fill=ink)
        d.line((x-u+2,y,x+u-3,y),fill=hi if j<3 else mid if j<h-3 else lo)
        for i in range(x-u+3,x+u-2,5):d.point((i,y),fill=lo)
        if j%4==1:d.line((x-u+3,y,x+u-4,y),fill=hi)
    course(d,x-r,x+r-1,b,paint)
    for sign in (1,-1):
        v=x+(r-2)*sign
        d.line((v,b-5,v,b+1),fill=EDGE,width=3)
        d.line((v,b-4,v,b),fill=GOLD)
        d.line((v,b+2,v-sign*4,b+2),fill=GOLD)


def trellis(d,x,y,width,height):
    d.rectangle((x,y,x+width,y+height),fill="#efe2be",outline=EDGE)
    for u in range(x+3,x+width,4):d.line((u,y+1,u,y+height-1),fill="#8b5c47")
    for v in range(y+5,y+height,5):d.line((x+1,v,x+width-1,v),fill="#bd8a61")
    d.line((x,y+height+1,x+width,y+height+1),fill=GOLD)


def tower(water):
    h=125 if water else 138
    p=Image.new("RGBA",(80,h))
    d=ImageDraw.Draw(p)
    paint=ROOFS["blue"] if water else STEEL
    timbers=ROOFS["teal"] if water else COPPER
    height=(h-38-23)//4
    d.line((40,1,40,26),fill=NIGHT,width=3)
    for y in (6,11,16):d.ellipse((37,y-2,43,y+2),fill=GOLD,outline=EDGE)
    for j in range(4):
        y=h-36-height*(4-j)
        r=18+j*4
        wall(d,(40-r,y,39+r,y+height+2),FACINGS["shell"] if water else BRICK)
        trellis(d,28,y+5,23,height-11)
        for u in (40-r+3,36+r):sidepost(d,u,y+3,y+height+2,timbers)
        eave(d,40,y,r+7,6 if j else 10,paint)
    wall(d,(7,h-33,72,h-1),FACINGS["milk"],wood=True)
    for x in (9,25,54,70):sidepost(d,x,h-33,h-1,timbers)
    for x in (12,57):trellis(d,x,h-24,10,13)
    lintel(d,40,h-1,timbers,glassdoor=False)
    eave(d,40,h-35,39,7,paint)
    y=h-35
    d.ellipse((31,y-9,49,y+9),fill=paint[0],outline=GOLD)
    if water:
        for v in (-3,1):
            d.line((34,y+v,38,y+v+2,42,y+v-1,46,y+v+1),fill="#a3ecff",width=2)
    else:
        d.ellipse((35,y-5,45,y+5),fill=GOLD)
        d.ellipse((38,y-6,46,y+3),fill=paint[0])
    return p


def school():
    p=Image.new("RGBA",(112,91))
    d=ImageDraw.Draw(p)
    wall(d,(4,40,107,89),FACINGS["milk"],wood=True)
    hip(p,1,16,110,40,STEEL)
    wall(d,(29,20,82,52),FACINGS["shell"])
    eave(d,56,21,33,17,SLATE)
    for x in (35,59):trellis(d,x,27,17,13)
    for x in (10,80):
        trellis(d,x,54,21,22)
        course(d,x-2,x+23,76,COPPER)
    for x in (6,34,77,105):sidepost(d,x,42,88,COPPER)
    for x in (40,71):
        d.rectangle((x-4,48,x+4,80),fill="#cc7b34",outline=EDGE)
        d.line((x-2,52,x-2,77),fill=GOLD,width=2)
        d.line((x-3,72,x+3,72),fill=IVORY)
    lintel(d,56,90,STEEL,glassdoor=False)
    eave(d,56,47,27,12,SLATE)
    d.ellipse((46,40,65,59),fill="#a25132",outline=EDGE)
    d.ellipse((48,42,63,57),fill=GOLD,outline=IVORY)
    d.polygon(((50,51),(54,44),(56,51),(59,45),(62,52),(56,55)),fill=STEEL[1])
    return p


def expedition():
    p=Image.new("RGBA",(112,85))
    d=ImageDraw.Draw(p)
    for x,y,r in ((27,72,26),(81,65,29),(48,39,34),(65,35,30),(19,67,18),(90,66,20)):
        d.polygon(((x-r,80),(x-r+5,y-12),(x-4,y-r),(x+r-5,y-14),(x+r,81)),
                  fill=SLATE[2],outline=EDGE)
        d.line((x-r+4,y-8,x-5,y-r+2,x+r-8,y-15),fill=SLATE[3],width=3)
        d.polygon(((x,y-r),(x+r-7,y-14),(x+r-2,80),(x+8,69)),fill=SLATE[1])
        if y<50:
            d.line((x-r//2,y-r+12,x-6,y-r,x+r//2,y-r+10),fill="#c4daec",width=8)
            d.line((x-r//2,y-r+9,x-6,y-r-3,x+r//2,y-r+7),fill="#fffcfb",width=5)
    for x in (11,84):
        for i in range(3):
            u=x+i*7
            y=43+(i%2)*10
            d.polygon(((u-4,73),(u-6,y+8),(u,y),(u+4,y+12),(u+2,73)),fill=VIOLET[2],outline=VIOLET[0])
            d.line((u-3,66,u-3,y+9,u,y+4),fill=VIOLET[4],width=2)
    d.rounded_rectangle((33,44,78,102),radius=16,fill=NIGHT)
    for x in (30,81):
        sidepost(d,x,42,82,SLATE)
        for y in (55,73):
            d.line((x-3,y,x+3,y-3),fill=GOLD,width=3)
        d.rectangle((x-4,49,x+4,62),fill="#f9e07f",outline=EDGE)
        d.line((x-1,51,x-1,60),fill=WHITE,width=3)
    course(d,23,88,38,SLATE)
    course(d,27,84,43,STEEL)
    powder(d,25,87,37)
    d.polygon(((43,44),(56,32),(69,44),(56,55)),fill=NIGHT,outline=GOLD)
    d.polygon(((49,44),(56,38),(63,44),(56,50)),fill="#df5b9e",outline="#f7bcc5")
    for x,sign in ((35,1),(76,-1)):
        d.line((x,60,x+9*sign,76),fill=SLATE[2],width=4)
        d.line((x,60,x+9*sign,76),fill=IVORY)
        d.rectangle((x-6,73,x+6,81),fill=SLATE[1],outline=EDGE)
        d.line((x-4,75,x+4,75),fill=GOLD)
    d.line((41,82,70,82),fill="#aa9ea1",width=4)
    d.line((31,81,80,81),fill="#e9c9b6")
    return p


SITES={"castle":gatehouse,"works":casting,"lighthouse":light,"fishmarket":lantern_market,
       "bazaar":stalls,"fairy":lantern_hall,"club":stage,"max_lair":expedition,
       "master_dojo":school,"tower_dark":lambda:tower(False),"tower_water":lambda:tower(True)}
PERIOD={"works":12,"lighthouse":16,"club":12}


def motion(p,name,key):
    """Always restart from frame zero, even when recompiling a built street."""
    if name not in PERIOD:return
    series=[key]
    for n in range(1,PERIOD[name]):
        uri=PREFIX+f"clock/{name}_{n}.png"
        p.sheets[uri]=SITES[name](n)
        series.append(uri)
    p.data["hoenn_art"].setdefault("prop_cycles",{})[key]=series
