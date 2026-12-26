"""Island shopfronts, weathered landing stages and rock entrances.

Marks on the eaves describe the service behind the door. Use the
same colour families indoors and out, with deeper awnings at sea.
"""
from math import cos,sin,tau
from PIL import Image,ImageDraw
from .boroughs import (EDGE,GOLD,IVORY,WHITE,PEACOCK,VIOLET,NIGHT,SCARLET,
                       FACINGS,ROOFS,hip,gable,glass,wall,sidepost,trough,
                       lintel,dome,blind,balustrade,annex)
from .market_street import clock,iron_arch
from .landmarks import course,eave,trellis,pennant,COPPER
from .shops import cut_gem

LAGOON=("#294963","#276079","#289698","#5bc1b8","#a0e5d0")
SAND=("#734554","#a76640","#d58f49","#efb259","#ffe69a")
HIBISCUS=("#753454","#ab435a","#d75363","#f78075","#ffc18e")
LEAF=("#385955","#38735f","#62a26a","#93c76d","#d7e882")


def coin(d,x,y,icon,paint):
    for r,k in ((11,NIGHT),(10,paint[1]),(9,IVORY),(8,paint[0])):
        d.ellipse((x-r,y-r,x+r,y+r),fill=k)
    if icon=="bell":
        d.pieslice((x-5,y-4,x+5,y+6),180,360,fill=GOLD)
        d.line((x-6,y+2,x+6,y+2),fill=WHITE,width=2)
        d.ellipse((x-1,y+3,x+1,y+5),fill=GOLD)
        d.line((x,y-6,x,y-5),fill=IVORY,width=2)
        d.point((x-2,y-2),fill=WHITE)
    if icon=="gem":
        cut_gem(d,x,y,"#eda1d8")
    if icon=="info":
        d.ellipse((x-1,y-6,x+2,y-3),fill=IVORY)
        for a,b,c,e in [(-2,0,1,0),(0,0,0,4),(-2,5,2,5)]:
            d.line((x+a,y+b,x+c,y+e),fill=IVORY,width=2)
    if icon=="ship":
        d.polygon(((x-6,y+1),(x+6,y+1),(x+3,y+5),(x-3,y+5)),fill=WHITE)
        d.polygon(((x+1,y-6),(x+5,y-1),(x+1,y-1)),fill=GOLD)
        d.polygon(((x-1,y-4),(x-1,y-1),(x-4,y-1)),fill=IVORY)
    if icon=="berry":
        d.ellipse((x-5,y-2,x+3,y+5),fill=HIBISCUS[3],outline=WHITE)
        d.ellipse((x-1,y-6,x+6,y-2),fill=LEAF[3])
        d.line((x-1,y-2,x+2,y-4),fill=LEAF[4])
        d.point((x-3,y+1),fill=IVORY)
    if icon=="cart":
        d.line((x-6,y-4,x-4,y-4,x-2,y+2,x+4,y+2,x+6,y-2,x-3,y-2),fill=WHITE,width=2)
        for i in (-2,4):d.ellipse((x+i-1,y+4,x+i+1,y+6),fill=GOLD)
    if icon=="fish":
        d.ellipse((x-6,y-3,x+3,y+3),fill="#9bebdd")
        d.polygon(((x+2,y),(x+6,y-4),(x+6,y+4)),fill=GOLD)
        d.point((x-4,y-1),fill=EDGE)
    if icon=="dish":
        d.pieslice((x-6,y-6,x+6,y+5),0,180,fill=GOLD)
        for xx in (x-2,x+2):d.line((xx,y-2,xx-1,y-4,xx,y-6),fill=IVORY)


def thatch(d,l,t,r,b):
    # Separate rows of grass, gathered more tightly beside the ridge.
    h=b-t
    n=min(20,(r-l)//4,h//2)
    for j in range(h):
        x=round(n*(h-j)/h)
        d.line((l+x,t+j,r-x,t+j),fill=EDGE)
        d.line((l+x+1,t+j,r-x-1,t+j),fill=SAND[2 if j%8<6 else 1])
        for u in range(l+x+3,r-x-2,3):
            if (u*11+j//8)%9>=j%8:
                d.point((u,t+j),fill=SAND[3+int(j%8==0)])
    for u in range(l+1,r-2,4):
        y=b+(u%3)
        d.rectangle((u,b-2,u+2,y),fill=SAND[2],outline=SAND[1])
    d.line((l,b-3,r,b-3),fill=EDGE)
    d.line((l+n,t,r-n,t),fill=SAND[0],width=4)
    d.line((l+n,t-1,r-n,t-1),fill=SAND[4])


def porthole(d,x,y,r,shade):
    for n,c in [(r,EDGE),(r-1,IVORY),(r-2,shade[0]),(r-3,"#6eb9d2")]:
        d.ellipse((x-n,y-n,x+n,y+n),fill=c)
    d.line((x-r+4,y+1,x+1,y-r+4),fill="#c3f6f2",width=2)


def porch(d,l,r,base,paint):
    top=base-33
    course(d,l,r,top,paint)
    for u in (l+3,r-3):sidepost(d,u,top+3,base-2,paint)
    for u in (l+11,r-21):
        glass(d,u,top+9,11,13,bars=6)
        trough(d,u-1,top+23,13,"#ef7560")


def lodge(mid):
    roof,color,sign={
        "alola_2":(LEAF,"milk","bell"),"alola_8":(LAGOON,"shell","bell"),
        "alola_13":(COPPER,"limestone","bell"),"alola_malie":(ROOFS["blue"],"ice","ship"),
        "alola_heahea":(HIBISCUS,"milk","info")}[mid]
    if sign=="info":return bureau()
    if sign=="ship":return marina()
    p=Image.new("RGBA",(80,93))
    d=ImageDraw.Draw(p)
    wall(d,(3,24,76,91),FACINGS[color],wood=True)
    if mid=="alola_13":thatch(d,0,5,79,33)
    else:hip(p,0,6,79,29,roof,metal=mid=="alola_8")
    for u in (8,30,52):
        glass(d,u,36,19,13,bars=6)
        balustrade(d,u,51,18)
    porch(d,0,79,92,roof)
    lintel(d,40,92,roof,glassdoor=sign!="bell")
    for u in (9,55):
        blind(d,u,u+15,63,roof)
    if mid=="alola_8":
        for u in (16,62):porthole(d,u,19,7,LAGOON)
        d.line((30,13,49,13),fill=IVORY,width=2)
        d.line((30,21,49,21),fill=IVORY,width=2)
    elif mid!="alola_13":
        gable(p,40,29,14,roof,height=15)
        glass(d,36,22,8,7)
    course(d,22,57,58,roof)
    coin(d,40,54,sign,roof)
    return p


def marina():
    p=Image.new("RGBA",(80,99))
    d=ImageDraw.Draw(p)
    roof=ROOFS["blue"]
    wall(d,(3,55,76,96),FACINGS["ice"],wood=True)
    wall(d,(13,23,66,55),FACINGS["limestone"])
    for u in (16,54):
        glass(d,u,30,10,16,bars=5)
    eave(d,40,21,35,12,roof)
    clock(d,40,37,10)
    for u in (10,67):pennant(d,u,12,HIBISCUS)
    hip(p,1,49,78,62,roof,metal=True)
    porch(d,0,79,98,roof)
    lintel(d,40,98,roof)
    for u in (14,65):porthole(d,u,78,8,roof)
    coin(d,40,60,"ship",roof)
    return p


def bureau():
    p=Image.new("RGBA",(80,90))
    d=ImageDraw.Draw(p)
    wall(d,(4,46,75,87),FACINGS["milk"])
    for u in (6,54):
        glass(d,u,62,19,17,bars=5)
        trough(d,u,79,19)
        blind(d,u-2,u+20,55,HIBISCUS)
    hip(p,0,32,79,52,HIBISCUS)
    wall(d,(27,24,52,87),FACINGS["shell"])
    dome(d,40,25,18,LAGOON)
    for x in (26,53):sidepost(d,x,31,86,LAGOON)
    glass(d,31,32,18,10,bars=6)
    course(d,23,56,54,LAGOON)
    lintel(d,40,89,LAGOON)
    coin(d,40,47,"info",LAGOON)
    return p


def film(x=24):
    p=Image.new("RGBA",(64,79))
    d=ImageDraw.Draw(p)
    wall(d,(2,27,61,77),FACINGS["limestone"])
    roof=ROOFS["blue"]
    hip(p,0,6,63,33,roof,metal=True)
    glass(d,38,50,19,19,bars=6)
    for u in (41,48):
        d.rectangle((u,52,u+6,60),fill=IVORY,outline=EDGE)
        d.rectangle((u+1,54,u+5,57),fill=LEAF[3] if u==41 else GOLD)
    for u in (4,59):sidepost(d,u,43,77,roof)
    course(d,0,63,38,roof)
    for u in range(4,60,6):d.rectangle((u,39,u+2,41),fill=IVORY)
    lintel(d,x,78,roof)
    d.rounded_rectangle((x-15,27,x+14,46),4,fill=IVORY,outline=EDGE)
    d.rectangle((x-11,24,x-5,27),fill=GOLD,outline=EDGE)
    d.rectangle((x-13,31,x+12,42),fill=HIBISCUS[2],outline=EDGE)
    porthole(d,x,37,8,PEACOCK)
    d.ellipse((x-3,34,x+3,40),fill=NIGHT)
    d.point((x-1,35),fill=WHITE)
    return p


def jewellery():
    p=Image.new("RGBA",(80,79))
    d=ImageDraw.Draw(p)
    wall(d,(3,27,76,77),FACINGS["lavender"],stone=True)
    hip(p,0,3,79,31,VIOLET)
    for x in (3,25,54,76):sidepost(d,x,35,76,VIOLET)
    for x in (7,57):
        glass(d,x,45,16,20,bars=17)
        cut_gem(d,x+8,56,("#f47ebc" if x==7 else GOLD))
        d.line((x+2,48,x+6,46),fill=WHITE)
        d.line((x+2,63,x+12,47),fill="#ddfbff")
        blind(d,x-1,x+17,36,VIOLET)
        trough(d,x,69,16,"#9d8ae4")
    lintel(d,40,78,VIOLET)
    gable(p,40,38,16,VIOLET,height=22)
    coin(d,40,37,"gem",VIOLET)
    return p


def rest(mid):
    seaside=mid=="alola_seafolk"
    h=87 if seaside else 100
    p=Image.new("RGBA",(112,h))
    d=ImageDraw.Draw(p)
    paint=LAGOON if seaside else COPPER
    wall(d,(4,h-60,107,h-2),FACINGS["milk"],wood=True)
    if seaside:
        thatch(d,1,8,110,h-42)
        for x in (18,93):porthole(d,x,h-51,7,paint)
    else:
        hip(p,1,11,110,45,paint)
        for x in (12,84):
            trellis(d,x,51,15,10)
        for x in (25,87):d.line((x,3,x,17),fill=EDGE,width=4)
        d.rectangle((28,6,83,53),fill=paint[1],outline=EDGE)
        d.rectangle((31,9,80,51),fill="#ebac6c",outline=IVORY)
        for i in range(34,80,7):d.line((i,10,i,48),fill="#db9455")
        for y in (14,20,26):
            for u in (38,62):d.line((u,y,u+12,y),fill=paint[0],width=3)
        coin(d,56,22,"dish",paint)
    course(d,2,109,h-37,paint)
    for u in (6,39,72,105):sidepost(d,u,h-39,h-2,paint)
    for u in (11,77):
        glass(d,u,h-26,24,14,lit=True,bars=6)
        if not seaside:blind(d,u-3,u+27,h-34,HIBISCUS)
        else:
            for x in range(u-1,u+22,5):
                d.arc((x,h-34,x+6,h-25),0,180,fill=paint[2],width=2)
            balustrade(d,u,h-8,24)
    lintel(d,56,h-1,paint,glassdoor=False)
    gable(p,56,h-32,21,paint,height=16)
    if seaside:coin(d,56,h-38,"fish",paint)
    else:trough(d,44,h-38,24)
    return p


def cottage(artist):
    paint=HIBISCUS if artist else LEAF
    p=Image.new("RGBA",(80,82))
    d=ImageDraw.Draw(p)
    wall(d,(3,37,76,79),FACINGS["milk" if artist else "jade"],wood=True)
    thatch(d,0,6,79,45)
    for u in (5,25,54,74):sidepost(d,u,44,80,paint)
    for u in (10,59):
        if artist:
            porthole(d,u+5,58,8,LAGOON)
        else:
            glass(d,u,50,11,14,bars=6)
            trough(d,u,69,12)
    course(d,2,77,76,paint)
    lintel(d,40,81,paint,glassdoor=False)
    gable(p,40,46,18,paint,height=19)
    if artist:
        for u in (12,60):
            for i,color in enumerate(("#aa5784","#e9905c","#8cc9c6")):
                d.rectangle((u+i*3,70-i,u+i*3+2,75),fill=color,outline=EDGE)
        d.ellipse((30,34,50,51),fill="#f8c980",outline=EDGE)
        for x,y,color in [(35,42,"#4793c8"),(40,38,"#db596e"),(46,42,"#719542")]:
            d.ellipse((x-2,y-2,x+2,y+2),fill=color)
        d.line((40,48,53,33),fill=EDGE,width=3)
        d.line((39,48,52,33),fill=WHITE)
    else:
        # The entrance opens directly onto an outside trail.
        d.rounded_rectangle((31,53,48,92),radius=8,fill=NIGHT,outline=GOLD)
        for i,c in enumerate(("#7d6e59","#a09368","#c1b378","#e0c282")):
            d.line((34-i,78+i,45+i,78+i),fill=c)
        coin(d,40,42,"berry",paint)
    return p


def department():
    w,h=112,124
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    wall(d,(4,24,107,122),FACINGS["shell"])
    hip(p,0,6,111,31,LAGOON,metal=True)
    dome(d,56,25,21,PEACOCK)
    for v in (42,61):
        for x in (10,35,60,85):glass(d,x,v,16,13,bars=6)
    for u in (7,31,55,80,104):sidepost(d,u,36,90,LAGOON)
    d.rectangle((35,26,76,60),fill=HIBISCUS[1],outline=EDGE)
    d.rectangle((37,28,74,58),outline=IVORY)
    for u in (40,70):
        for v in (31,40,49):
            d.ellipse((u,v,u+2,v+2),fill=GOLD)
    coin(d,56,43,"cart",HIBISCUS)
    for x in (10,71):
        glass(d,x,93,31,22,bars=8)
        for j in range(4):
            u=x+3+j*7
            d.rectangle((u,107,u+4,112),fill=(GOLD,HIBISCUS[3],LEAF[3],WHITE)[j],outline=EDGE)
        trough(d,x+3,117,24)
    lintel(d,56,123,HIBISCUS)
    for u in (4,44,67,107):sidepost(d,u,82,122,HIBISCUS)
    course(d,0,111,78,HIBISCUS)
    for l,r in ((3,43),(68,108)):blind(d,l,r,83,HIBISCUS)
    d.rectangle((44,81,67,94),fill=LAGOON[1],outline=EDGE)
    d.line((46,90,55,85,65,90),fill=WHITE,width=2)
    return p


def institute(lift=False):
    w,h=(80,64) if lift else (112,84)
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    x=w//2
    paint=("#355979","#5385a7","#70bccd","#c0dfd9",WHITE)
    wall(d,(3,31,w-4,h-2),FACINGS["ice"])
    d.rounded_rectangle((1,14,w-2,h-30),8,fill="#eaf0da",outline=EDGE)
    for u in (6,w-31):
        glass(d,u,h-25,23,16,bars=8)
    if lift:
        d.rounded_rectangle((8,7,w-9,29),7,fill=paint[1],outline=EDGE)
        glass(d,12,11,w-24,14,bars=8)
    else:
        for u in (7,39,71):
            d.pieslice((u,4,u+32,34),180,360,fill="#90ced5",outline=paint[0])
            d.arc((u+3,7,u+28,34),190,275,fill=WHITE,width=2)
        d.rounded_rectangle((0,18,w-1,42),7,fill=paint[1],outline=paint[0])
        glass(d,6,22,w-12,16,bars=8)
        for u in (10,78):trough(d,u,h-10,23)
    course(d,1,w-2,h-35,paint)
    lintel(d,x,h-1,paint)
    porthole(d,x,h-35,12,paint)
    d.line((x-5,h-32,x,h-39,x+5,h-32),fill=WHITE,width=2)
    d.line((x,h-39,x,h-29),fill=WHITE,width=2)
    if lift:
        for u in (3,w-4):sidepost(d,u,30,h-1,paint)
    else:
        y=h-35
        d.ellipse((x-8,y-8,x+8,y+8),fill=IVORY)
        d.polygon(((x-7,y-2),(x-4,y-5),(x,y-3),(x+4,y-5),(x+7,y-2),(x,y+6)),fill=HIBISCUS[2])
    return p


def rock_gate(mid):
    tunnel=mid in ("alola_9","alola_heahea")
    ruins=mid=="alola_poni_breaker_coast"
    sand=mid=="alola_big_wave_beach"
    roof=ROOFS["slate"] if ruins else SAND if sand else COPPER
    h=54 if ruins else 44 if tunnel else 40
    p=Image.new("RGBA",(48,h))
    d=ImageDraw.Draw(p)
    for x,b,r in ((10,h-4,10),(36,h-4,10),(24,23,16),(5,h-2,5),(42,h-2,5)):
        d.polygon(((x-r,b),(x-r+2,b-r),(x-3,b-2*r+9),(x+r,b-r),(x+r,b)),
                  fill=roof[1],outline=EDGE)
        d.line((x-r+2,b-4,x-4,b-r,x+4,b-r),fill=roof[3],width=3)
    d.rounded_rectangle((9,h-30,38,h+12),radius=13,fill=roof[0],outline=EDGE)
    d.rounded_rectangle((14,h-26,33,h+12),radius=9,fill=NIGHT,outline=roof[2])
    if tunnel or ruins:
        for x in (9,38):
            sidepost(d,x,h-28,h-1,roof)
            if tunnel:
                d.rectangle((x-3,h-19,x+3,h-10),fill=GOLD,outline=EDGE)
                d.line((x-1,h-18,x-1,h-13),fill=WHITE,width=2)
        course(d,3,44,h-31,roof)
        if tunnel:
            for u in range(9,42,5):d.line((u,h-27,u+2,h-30),fill=GOLD)
            for v in (h-6,h-2):d.line((14,v,34,v),fill="#8a7153",width=2)
            for u in (19,29):d.line((u,h-10,u,h),fill="#bbc3b4")
        if ruins:
            d.polygon(((6,23),(24,3),(42,23)),fill=roof[2],outline=roof[0])
            d.polygon(((15,17),(24,7),(33,17),(24,26)),fill="#373560",outline=GOLD)
            d.ellipse((22,12,26,20),fill="#cc92e9")
    else:
        # Frame the walkable centre with projecting, broken layers of stone.
        # Cool shade recedes three steps above the outdoor door mat.
        tones=("#71464a","#a15f4f","#c78b66","#dfa579","#ffd99c") if not sand else SAND
        d.polygon([(0,38),(0,20),(6,12),(12,6),(21,3),(30,5),(39,8),(46,18),(47,35),(45,39)],
                  fill=tones[1],outline=tones[0])
        d.polygon([(7,39),(9,22),(13,12),(22,9),(31,10),(39,19),(41,39)],"#573c42",tones[0])
        d.polygon([(11,39),(13,25),(18,16),(24,15),(31,18),(36,28),(38,39)],"#302a3b")
        d.polygon([(14,39),(16,27),(20,21),(26,19),(32,25),(34,39)],"#1e1f31")
        for j in range(3):
            y=33+j*3
            d.line((16-j,y,31+j,y),["#4b3841","#69494b","#986452"][j],2)
            d.line((17-j,y,31+j,y),["#67454a","#95635a","#d59968"][j])
        for s in (-1,1):
            for n,(x,y,w,h) in enumerate([(17,28,10,9),(18,21,9,8),(14,13,10,9),(7,9,10,6),(19,34,8,5)]):
                u=23+x*s+(s==1)
                top=y-h//2+(s==1 and n%2)
                pts=[(u-w//2,y+h//2),(u-w//2+1,top+3),(u-1,top),(u+w//2-1,top+1),
                     (u+w//2,y+2),(u+2,y+h//2+1)]
                d.polygon(pts,tones[2],tones[0])
                d.line(pts[1:4],tones[3])
                d.line((u-1,top+1,u+2,top+1),tones[4])
                d.line((u+2,y,u+1,y+3),tones[1])
        for j,x in enumerate((3,8,13,17,22,26,31,35,41,45)):
            y=14-min(x,47-x)//2+x%3
            if sand:
                d.line((x,y,x,y+x%6+2),fill=IVORY,width=2)
            else:
                d.ellipse((x-4,y-3,x+4,y+4),fill=LEAF[1],outline=LEAF[0])
                d.ellipse((x-3,y-3,x+2,y+1),fill=LEAF[2])
                d.line((x-2,y-2,x,y-1,x+1,y-2),fill=LEAF[4])
                if j in (0,2,7,9):
                    d.line((x,y+1,x,y+6+x%7),fill=LEAF[1])
                    d.ellipse((x,y+4,x+2,y+7),fill=LEAF[3])
    return p



def tide_song():
    """Hotel with twin verandas, scallop canopy and a wave in the pediment."""
    p=Image.new("RGBA",(176,163))
    d=ImageDraw.Draw(p)
    wall(d,(10,42,165,150),FACINGS["milk"],stone=True)
    hip(p,7,15,168,47,LAGOON,metal=True)
    # The centre stands proud of two lower, flowering balconies.
    for l in (0,120):
        r=l+55
        wall(d,(l+3,65,r-3,156),FACINGS["shell"],stone=True)
        hip(p,l,41,r,70,HIBISCUS)
        gable(p,l+27,69,14,HIBISCUS,height=14)
        porthole(d,l+27,64,6,HIBISCUS)
        for y in (77,105,133):
            for u in (l+10,l+33):
                glass(d,u,y,13,15,bars=6,lit=y==133)
                if y==133:
                    trough(d,u-1,y+15,15,"#df6570")
                else:
                    balustrade(d,u-3,y+14,18)
            if y<133:course(d,l+2,r-2,y+19,LAGOON)
        for u in (l+5,r-5):sidepost(d,u,70,155,LAGOON)
    wall(d,(54,38,121,160),FACINGS["milk"])
    for u in (56,118):
        sidepost(d,u,40,157,LAGOON)
    for y in (52,80):
        for u in (63,81,99):
            glass(d,u,y,13,16,bars=6)
            balustrade(d,u-1,y+14,16)
        course(d,52,123,y+18,LAGOON)
    dome(d,88,40,33,LAGOON)
    course(d,48,127,41,LAGOON)
    for k in (0,1,2):
        x,y=75+12*k,28+(k%2)*3
        d.arc((x,y-3,x+12,y+5),180,360,fill=IVORY,width=2)
        d.arc((x-6,y-3,x+6,y+5),0,180,fill=IVORY,width=2)
    d.line((87,1,87,10),fill=EDGE,width=2)
    d.ellipse((85,2,90,7),fill=GOLD,outline=EDGE)
    for u in (59,104):
        glass(d,u,110,13,37,bars=6,lit=True)
        trough(d,u-2,150,17)
    hip(p,45,108,130,129,LAGOON,metal=True)
    for u in (51,124):sidepost(d,u,129,161,LAGOON)
    for u in (71,104):
        d.rectangle((u-2,134,u+2,143),fill=GOLD,outline=EDGE)
        d.line((u-1,135,u-1,141),fill=WHITE)
    lintel(d,88,162,LAGOON,span=11)
    for u in range(5):
        t=tau*(u-2)/15
        x,y=88+round(sin(t)*12),125-round(cos(t)*16)
        d.ellipse((x-5,y-5,x+5,y+5),fill=HIBISCUS[3],outline=EDGE)
        d.polygon([(x-4,y+2),(x+4,y),(90,126),(85,126)],fill=HIBISCUS[3])
        d.line((x,y-2,88,125),fill=GOLD,width=2)
    d.ellipse((84,120,92,128),fill=WHITE,outline=EDGE)
    return p


def facade(mid,name,anchor):
    if name=="tourism_bureau":return lodge(mid)
    if name=="home_blue":return film(anchor)
    if name=="gem_front":return jewellery()
    if name=="village_cottage":return cottage(mid=="alola_seafolk")
    if name in ("malasada_shop","hala_lodge"):
        return institute() if mid=="alola_15" else rest(mid)
    if name=="shopping_arcade":return department()
    if name=="dock_office":return institute(True)
    if name=="ruin":return rock_gate(mid)
    if name=="academy":return tide_song()
    return None
