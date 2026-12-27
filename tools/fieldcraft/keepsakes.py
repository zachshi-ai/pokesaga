"""Small local exhibits. Each sketch is attached to the shelf, desk
or stove mentioned by its existing field interaction. Tall objects
use an explicit footprint in the room plan."""
from .habitation import INK, PALE, GOLD, WOOD
from .hearthpieces import papers, hearth
from .workbench import lamp,mugs,pot,river,blueprint,tackle,samples,easel
from .concourse import train,panel,line_map,WEST,ORANGE

WINE="#91474f"
SKY="#6dbadb"
FIR="#458266"
CHALK="#f3f4de"
SLATE="#314058"
LIME="#c7df83"


def slates(d,x,y,w,lesson):
    d.rectangle((x,y,x+w-1,y+13),fill="#395c56",outline=INK)
    d.line((x+1,y+13,x+w-2,y+13),fill=GOLD)
    if lesson:
        for j,c in enumerate((LIME,ORANGE,SKY)):
            u=x+7+12*j
            d.ellipse((u-3,y+3,u+3,y+9),fill=c,outline=CHALK)
            if j<2:d.line((u+5,y+4,u+7,y+6,u+5,y+8),fill=CHALK)
    else:
        d.polygon([(x+1,y+12),(x+13,y+3),(x+22,y+12)],fill="#608771")
        d.line((x+w-5,y+3,x+w-22,y+10),fill=PALE,width=2)
        d.line((x+w-20,y+6,x+w-20,y+12),fill=GOLD)
    d.line((x+w-10,y+12,x+w-5,y+12),fill=CHALK)


def night(d,x,y,w):
    d.rectangle((x,y,x+w-1,y+12),fill=SLATE)
    for a in range(5,w-4,7):
        b=a*a%7+1
        d.point((x+a,y+b),fill=CHALK)
        d.rectangle((x+a-2,y+9+a%2,x+a+1,y+12),fill="#786583")
        d.point((x+a-1,y+10+a%2),fill=GOLD)
    d.line((x+w-5,y+1,x+w-17,y+5),fill=PALE)
    d.point((x+w-16,y+6),fill=GOLD)


def album(d,x,y):
    d.ellipse((x-7,y-7,x+7,y+7),fill=SLATE,outline=INK)
    d.arc((x-5,y-5,x+5,y+5),112,204,fill="#8c829a",width=2)
    d.ellipse((x-2,y-2,x+2,y+2),fill=ORANGE)
    d.point((x,y),fill=PALE)


def umbrella(d,x,b):
    for j,c in enumerate((SKY,ORANGE,"#ad7daa")):
        a=x+j*6
        d.arc((a-1,b-23,a+3,b-15),180,360,fill=INK,width=2)
        d.line((a-1,b-19,a-1,b-7),fill=INK,width=2)
        d.polygon([(a-3,b-17),(a+2,b-17),(a,b-4)],fill=c,outline=INK)
    d.rectangle((x-5,b-8,x+15,b),fill=WOOD,outline=INK)
    d.line((x-4,b-6,x+14,b-6),fill=GOLD)


def cup(d,u,v):
    d.ellipse((u+4,v-6,u+10,v),fill=PALE,outline=WOOD)
    d.rectangle((u-5,v-7,u+5,v+1),fill="#dc6b4c",outline=INK)
    d.ellipse((u-5,v-9,u+5,v-4),fill="#78473f",outline=PALE)
    d.line((u-1,v-10,u+2,v-13,u,v-15),fill=PALE)


def tickets(d,x,y,w):
    d.rectangle((x,y,x+w,y+13),fill="#784e43",outline=INK)
    for j in (2,8):
        for i in range(3,w-6,9):
            a=x+i;b=y+j
            d.rectangle((a,b,a+6,b+3),fill=PALE if (i+j)%4 else "#f6a0b2")
            d.line((a+1,b+1,a+3,b+1),fill=WINE)
            d.point((a+5,b+2),fill=FIR)


def railway(d,n):
    if n==419:
        train(d,83,20,42,WINE)
        papers(d,144,84,ORANGE,True)
    elif n==420:
        d.rectangle((67,20,108,34),fill="#5b5046",outline=INK)
        for x,r in ((75,5),(87,4),(102,5)):
            d.ellipse((x-r,27-r,x+r,27+r),fill=WOOD,outline=GOLD,width=2)
            d.line((x-r,27,x+r,27),fill=GOLD)
            d.line((x,27-r,x,27+r),fill=GOLD)
            d.point((x,27),fill=INK)
        blueprint(d,160,98)
    else:
        tickets(d,35,20,41)
        train(d,34,90,28,WINE)
        # A circular ticket seal pinned to the display frame.
        d.line((72,24,80,24,80,34),fill=WOOD,width=2)
        d.ellipse((72,27,88,43),fill="#bb476f",outline=INK)
        for y in (30,35):d.rectangle((78,y,82,y+4),outline=CHALK)


def routes(d,n,late):
    if n==343:
        for x,c,dc in [(68,WEST,1),(94,WINE,-1)]:
            d.rectangle((x,20,x+13,34),fill=CHALK,outline=INK)
            d.rectangle((x+2,22,x+5,27),fill=c)
            for v in (24,27,30):d.line((x+7,v,x+10,v),fill=WOOD)
            u=x+7+dc*13;y=27-dc*3
            d.line((u-5,y,u+5,y),fill=c,width=2)
            d.polygon([(u+dc*5,y-3),(u+dc*8,y),(u+dc*5,y+3)],fill=c)
    elif n==344:
        d.rectangle((116,21,139,33),fill=SLATE)
        for a in (122,127,133):d.ellipse((a-4,23,a+4,28),fill="#90afc7")
        d.line((127,26,124,30,130,29,126,33),fill=GOLD,width=2)
        umbrella(d,88,42)
        cup(d,46,116)
    elif n==371:
        river(d,116,20,39)
        d.rectangle((32,32,63,46),fill=WOOD,outline=INK)
        d.line((34,40,61,40),fill=GOLD,width=2)
        tackle(d,46,38)
        blueprint(d,63,98)
    elif n==373:
        river(d,20,20,39)
        d.rectangle((131,68,156,82),fill=SLATE,outline=INK)
        for j,c in [(0,SKY),(4,PALE)]:
            d.line([(132+k,72+j+abs(k%10-5)-2) for k in range(24)],fill=c)
    elif n==388:
        d.rectangle((51,20,92,34),fill="#5898b5")
        d.polygon([(51,20),(91,20),(80,24),(61,26),(59,33),(51,33)],fill="#89ad63")
        d.line((90,30,78,31,63,29,71,25,81,24),fill=PALE)
        lamp(d,105,101);cup(d,116,101)
    elif n==415:
        for i in range(4):
            x=41+9*i
            d.polygon([(x-4,31),(x-2,27),(x+2,26+i%3),(x+3,31)],fill="#e7a465",outline=WOOD)
            d.line((x-3,33,x+2,33),fill=CHALK)
        if late:
            papers(d,31,57,broad=True)
            d.ellipse((25,52,33,60),outline=SLATE,width=2)
            d.line((33,59,40,66),fill=WOOD,width=3)
        else:pot(d,48,101,WINE,14,wide=True)
    elif n==416:
        d.rectangle((35,20,76,34),fill="#3676a9",outline=INK)
        for i,c in enumerate((SKY,LIME,GOLD,"#f097a5")):
            d.line([(36+j,25+i*2+abs(j%14-7)//2-2)for j in range(39)],fill=c)
        for u,v in [(48,22),(60,29),(69,23)]:
            d.ellipse((u-2,v-1,u+3,v+1),fill="#6fa56b",outline=PALE)
    elif n==417:
        papers(d,40,39,ORANGE,True)
        d.line((44,36,47,37,45,40),fill=INK)
        lamp(d,53,41)
    elif n==476:
        slates(d,131,20,42,False)
        d.polygon([(165,32),(163,26),(166,22),(170,24),(169,30)],fill=ORANGE,outline=WOOD)
        d.line((165,33,167,25),fill=GOLD)
        cup(d,48,101)
    elif n==477:
        slates(d,67,20,42,False)
        d.ellipse((95,21,103,28),outline=WINE,width=2)
        for a in (74,86):
            d.polygon([(a,28),(a+6,28),(a+6,34),(a+10,36),(a+10,39),(a,39)],
                      fill="#bb7354",outline=INK)
            d.line((a+3,30,a+5,30),fill=GOLD)
            d.line((a+3,32,a+5,32),fill=GOLD)
        lamp(d,104,42)


def set_dress(n,parts):
    if n==399:return parts+[("exhibit",2,6,2)]
    if n==400:return parts+[("sofa",3,8,3),("exhibit",12,5,2)]
    if n==401:return parts+[("exhibit",10,7,4)]
    if n==402:return parts+[("exhibit",3,5,1)]
    if n in (411,449):return parts+[("exhibit",2,2,2)]
    if n==468:return parts+[("exhibit",2,7,3)]
    if n==451:return parts+[("exhibit",10,5,1)]
    return parts


def furnish(pic,d,n,late):
    if n in (411,449,451,402):
        from .galar_inns import guitar,baggage
        if n in (411,449):baggage(d,2,2,2)
        else:guitar(d,3 if n==402 else 10,5)
    if n==399:
        easel(d,48,109)
        papers(d,143,68,FIR,True)
    elif n==400:
        samples(d,70,27,10)
        easel(d,208,92);papers(d,79,83,FIR,True)
    elif n==401:
        from .pavillon import pianola
        pianola(pic,10,7)
        album(d,70,27)
        papers(d,63,83,WINE,True)
    elif n==402:
        d.rectangle((35,20,76,34),fill=CHALK,outline=INK)
        for j in (22,25,28,31):
            for i in (38,58):d.line((i,j,i+14,j),fill="#998072")
        d.line((55,21,55,33),fill=WOOD)
        album(d,184,85)
    elif n==403:
        d.rectangle((176,17,191,46),fill="#bbd3d4",outline=INK)
        d.line((176,28,191,28),fill=SLATE)
        d.line((189,34,189,40),fill=SLATE)
        papers(d,183,24,ORANGE)
        line_map(d,51,20,26)
        mugs(d,176,66)
    elif n==404:
        line_map(d,67,20,42)
        papers(d,157,81,FIR,True)
    elif n==405:
        hearth(d,1)
        for i in range(5):
            x=88+4*i;y=81+i%2*3
            d.ellipse((x-3,y-3,x+2,y+2),fill="#9b5734",outline=WOOD)
            d.point((x-1,y-1),fill=GOLD)
        night(d,116,21,40)
    elif n==408:
        night(d,99,20,41);lamp(d,102,100);papers(d,117,98)
    elif n==409:
        slates(d,115,20,42,False);papers(d,126,82,SKY,True)
    elif n==410:
        night(d,84,21,40);mugs(d,80,98)
    elif n==411:
        line_map(d,83,20,42,True);cup(d,114,100)
    elif n==393:
        if late:samples(d,119,27,10)
        else:papers(d,136,27,ORANGE,True)
        papers(d,61,81,"#d76795",True)
        for x in (126,145):d.line((x,37,x+4,42),fill=WOOD,width=2)
    elif n==394:
        panel(d,99,20,26)
        papers(d,126,82,ORANGE,True);mugs(d,134,83)
    elif n==395:
        papers(d,151,75,SKY,True)
        for i,c in enumerate([ORANGE,SKY,FIR]):
            x=141+8*i
            d.line((x,84,x+4,84),fill=c,width=3)
    elif n==429:
        for j in range(3):
            x=20+j*14
            d.rectangle((x,4,x+11,18),fill="#b57982",outline=CHALK)
            d.ellipse((x+2,8-j,x+8,14-j),fill=GOLD)
            d.polygon([(x,17),(x+7,11),(x+11,17)],fill=SLATE)
        papers(d,174,11,SKY)
    elif n==430:
        d.rectangle((63,20,75,25),fill=SLATE,outline=INK)
        d.rectangle((58,23,81,36),fill="#9cabb5",outline=INK)
        d.ellipse((65,23,76,35),fill=SLATE,outline=INK)
        d.ellipse((67,25,74,33),fill="#3c6f87",outline=SKY)
        d.point((69,27),fill=CHALK)
        papers(d,127,130,SKY,True)
    elif n==431:
        cup(d,39,86);mugs(d,60,84)
        d.ellipse((30,9,50,19),fill=WINE,outline=INK)
        d.ellipse((30,7,50,12),fill=PALE,outline=INK)
        d.line((40,6,40,3),fill=WOOD,width=3)
    elif n==432:
        papers(d,89,35,FIR,True)
        mugs(d,129,132)
    elif n==433:
        night(d,164,5,24)
        d.ellipse((74,95,85,104),fill="#965fae",outline=INK)
        for x in (76,82):d.line((x,97,x+1,93),fill=WINE,width=2)
    elif n==434:
        papers(d,84,26,SKY,True)
        for x in (81,84,87):d.line((x,24,x,25),fill=INK)
        d.ellipse((82,26,86,28),fill=INK)
        panel(d,36,133,23)
        lamp(d,118,132)
    elif n==436:
        slates(d,66,1,58,True)
        line_map(d,35,244,58)
        for i,c in enumerate((WINE,GOLD,WEST)):
            d.ellipse((186+i*10,5,191+i*10,10),fill=c,outline=WOOD)
        for j,x in enumerate((4,11)):
            for i,y in enumerate((8,11,14)):
                papers(d,16*x+10+i*3,16*y+5,(ORANGE,WEST,SKY)[(i+j)%3])
    elif n==440:slates(d,35,20,42,True)
    elif n==441:papers(d,126,67,FIR,True)
    elif n==442:
        for x,c in ((85,WINE),(74,GOLD),(168,WINE),(185,SKY)):
            v=110 if x>150 else 98
            d.line((x,v,x-2,v-9),fill=FIR,width=2)
            d.ellipse((x-5,v-13,x+1,v-7),fill=c,outline=WOOD)
            d.point((x-2,v-10),fill=PALE)
    elif n==449:
        tickets(d,67,20,41)
        cup(d,128,101)
    elif n==450:
        for j,c in enumerate((SKY,WINE,FIR)):
            x=68+9*j
            d.rectangle((x,95,x+7,103),fill=c,outline=INK)
            d.line((x+3,97,x+4,100),fill=CHALK)
        d.polygon([(131,96),(155,96),(150,103),(136,103)],fill="#de5b43",outline=INK)
        d.polygon([(136,95),(141,88),(146,95)],fill=PALE,outline=WOOD)
    elif n==451:
        album(d,112,83);panel(d,35,20,42,True)
    elif n==452:
        night(d,36,21,40);mugs(d,63,82)
    elif n in (459,466):
        from .shops import cut_gem
        x,y,gem=(96,48,"#5d9df4") if n==459 else (32,32,GOLD)
        d.rectangle((x+3,y-12,x+44,y+3),fill=SLATE,outline="#96816c")
        for a in (x+10,x+23,x+36):
            cut_gem(d,a,y-4,gem)
        d.line((x+15,y+8,x+29,y+6),fill=WOOD,width=3)
        d.line((x+14,y+5,x+16,y+10),fill=PALE,width=3)
    elif n==467:
        d.rectangle((99,20,140,35),fill="#a86a45",outline=WOOD)
        for a,tint in [(102,SKY),(128,WINE)]:
            d.rectangle((a,22,a+9,33),fill=tint,outline=PALE)
            d.ellipse((a+3,23,a+6,27),fill=PALE)
            d.rectangle((a+2,28,a+7,30),fill=CHALK)
        for u,y,s in ((125,25,1),(114,30,-1)):
            d.line((114,y,125,y),fill=PALE)
            d.line((u-s*3,y-2,u,y,u-s*3,y+2),fill=PALE)
    elif n==468:
        d.rectangle((33,110,78,126),fill="#75aeb2",outline=INK)
        d.rectangle((34,122,77,125),fill=WOOD)
        d.line((34,110,77,110),fill=CHALK)
        for i,c in enumerate((GOLD,"#de8f8b",CHALK,SKY,"#d39db9")):
            x=39+i*8;y=114+int(i%2)
            d.polygon([(x-4,y+1),(x-2,y-2),(x+2,y-2),(x+4,y+1),(x+1,y+6),(x-1,y+6)],fill=c,outline=INK)
            d.line((x,y,x,y+4),fill=PALE)
        d.ellipse((112,26,120,33),fill="#f2c48c",outline=WOOD)
        d.arc((114,27,118,31),0,270,fill=WOOD)
        d.ellipse((115,22,117,24),outline=CHALK)
        d.point((119,21),fill=PALE)
    elif n==469:
        d.rectangle((35,20,76,34),fill="#4486a9",outline=INK)
        for a,v in [(41,24),(46,29),(55,23),(62,30),(70,25)]:
            d.ellipse((a-2,v-1,a+2,v+1),fill=FIR,outline=GOLD)
        d.line((38,32,43,27,50,27,56,31,65,25,73,31),fill=CHALK)
        papers(d,127,83,SKY,True)
    elif n==470:
        d.line((133,31,140,26,153,26,164,30,167,28),fill=WOOD,width=3)
        d.line((133,31,140,26,153,26,164,30,167,28),fill=GOLD)
        for u in (140,146,152,158):d.line((u,27,u,33),fill=WOOD)
    elif n==608:
        slates(d,51,36,42,False)
        for x,c in ((58,SKY),(80,WINE)):d.ellipse((x,41,x+3,44),fill=c,outline=CHALK)
        papers(d,127,83,FIR,True)


def lesson_floor(d):
    for x,y,c in [(104,93,SKY),(83,119,FIR),(125,119,ORANGE)]:
        d.ellipse((x-7,y-7,x+7,y+7),fill=c,outline=WOOD,width=2)
        d.line((x-3,y,x,y+3,x+4,y-3),fill=PALE,width=2)
    for a,b,c,e in [(94,96,85,107),(96,122,112,122),(123,107,114,96)]:
        d.line((a,b,c,e),fill=PALE,width=2)
        d.ellipse((c-2,e-2,c+2,e+2),fill=GOLD)


def indoor_sea(d,n,theme):
    u,v=112,96
    if n==416:
        for k in range(3):
            y=v-11+10*k
            for x in (u-24,u-8,u+8):
                d.line((x,y,x+4,y-3,x+12,y+2,x+15,y),fill=theme[3],width=2)
    else:
        for s in (-1,1):
            x=u+s*23
            d.polygon([(x-8,v),(x,v-9),(x+8,v),(x,v+9)],outline=GOLD,width=2)
            d.ellipse((x-3,v-3,x+3,v+3),fill=theme[1],outline=PALE)
        d.line((u-12,v,u+12,v),fill=theme[3],width=2)
