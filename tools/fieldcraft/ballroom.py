"""Hall and rehearsal stage. Place the registration lines opposite the
three counters and route the visitors around both ends of each bank."""
from .domestic import (Room,residences,INDIGO,BERRY,SPICE,ICE,PINE,GRAPE,CREAM,
                       INK,PALE,GOLD,leaf,clock,light,book,open_book,wood,pins,
                       stock,display,monitor,bed,case,whiteboard)
from .flats import doors
from .emporium import retail_counters,CORAL,HARBOR,VIOLET,COPPER
from .gatehouses import bore
from .clinics import bank

from .broadcast import lights,portrait
from .interiors import hall,box_pc
from .habitation import doormat,carpet
from .manor import BURGUNDY,CHINTZ,candelabra
from .lakeside import lamps

EVENTS={}


def rosette(d,u,v,hue):
    for j in (-1,1):
        d.polygon([(u,v),(u+5*j,v),(u+8*j,v+15),(u+4*j,v+12),(u+j,v+15)],fill=hue[2],outline=INK)
    for i,j in ((0,-4),(-4,-2),(4,-2),(3,3),(-3,3)):
        d.ellipse((u+i-4,v+j-4,u+i+4,v+j+4),fill=hue[3],outline=hue[1])
    d.ellipse((u-4,v-4,u+4,v+4),fill=GOLD,outline=INK)
    d.line((u-1,v-2,u+1,v-2),fill=PALE)


def lobby(d,p):
    for x,h in ((5,HARBOR),(16,BERRY),(27,INDIGO)):
        bank(d,x-2,x+2,5,h,screens=(x-2,x+2))
        rosette(d,x*16+8,15,h)
    bore(d,23,2,1,GRAPE)
    for i in range(5):portrait(d,i*2+2,11,i+6)
    for x in (2,8,13,19,25,30):lamps(d,x,2,GRAPE)


EVENTS["contest_hall_lobby"]=Room((1,2,30,13),VIOLET,[
    (1,2,"plant"),(3,2,"case",2),(6,2,"books",2),(9,2,"tv",2),(12,3,"pc"),
    (14,2,"bloom"),(18,2,"bloom"),(20,2,"tank",2),(25,2,"case"),(28,2,"books",2),(30,2,"plant"),
    (2,5,"bloom"),(8,5,"bloom"),(9,5,"pc"),(10,5,"study",2),(13,5,"plant"),(19,5,"plant"),
    (24,5,"bloom"),(30,5,"bloom"),(1,8,"box",2),(4,8,"bench",3),(9,8,"box",3),
    (1,11,"tray",11),(12,11,"bloom"),(20,8,"box",2),(24,8,"box",2),
    (20,11,"tea",2),(22,11,"chair"),(27,11,"tv",2),(29,11,"lamp"),
    (14,13,"box"),(21,13,"bench",3),(26,13,"sofa",3),(30,13,"plant")],
    [(3,6,7,7,1,HARBOR),(14,6,18,7,1,BERRY),(25,6,29,7,1,INDIGO),
     (15,8,17,13,0,BERRY),(21,3,23,6,0),(2,12,10,12,0,SPICE)],
    ((3,2),(6,2),(10,2),(14,2),(17,2),(20,2),(25,2),(28,2)),(211,14),
    desks=[(3,5,7,5),(14,5,18,5),(25,5,29,5)],exits=[(16,13,1)],
    move={"CONTEST_LOBBY_RICH_BOY":(18,8)},after=lobby)


def stage(d,p):
    lights(d,23,4,13,BURGUNDY)
    for x,h in ((25,PINE),(27,ICE),(29,SPICE),(31,BERRY),(33,GRAPE)):rosette(d,x*16+8,61,h)
    for x in (22,36):
        for v in (5,9):candelabra(d,16*x+8,v*16)
    for l,r in ((22,27),(31,36)):
        a=l*16;b=r*16+15
        d.rectangle((a,160,b,175),fill=BURGUNDY[1],outline=INK)
        for z in range(a+2,b-5,8):
            d.line((z,164,z+4,164),fill=BURGUNDY[3],width=2)
            d.arc((z-1,162,z+6,170),0,180,fill=GOLD)
        d.line((a,160,b,160),fill=PALE)
    for v in (161,165,169,173):
        d.line((448,v,495,v),fill=SPICE[1],width=4)
        d.line((448,v-1,495,v-1),fill=GOLD)
    for x in (280,664):
        for j in range(2):
            d.line((x+j*4,32,x+j*4,48),fill=INK,width=2)
        d.ellipse((x-2,46,x+8,55),fill=GOLD,outline=INK)


EVENTS["contest_hall_stage_no_contest"]=Room((16,3,42,14),BURGUNDY,[
    (16,3,"plant"),(17,3,"case",2),(19,3,"seals",2),(21,3,"lamp"),
    (37,3,"lamp"),(38,3,"tv",2),(40,3,"pc"),(41,3,"work",2),
    (17,6,"study",2),(19,6,"pc"),(39,7,"study",2),(41,7,"pc"),
    (16,9,"box",2),(19,9,"box",2),(38,9,"box",2),(41,9,"plant"),
    *((x,y,"bench",4)for x in (17,23,32,38)for y in (11,13)),
    (28,3,"books",3)],[(23,5,35,9,3),(28,11,30,14,0),(16,7,20,8,1,PINE),(38,5,42,6,1,INDIGO)],
    ((17,3),(39,3)),exits=[(29,14,1)],stands=[(23,4,35,4),(22,10,27,10),(31,10,36,10),
        *((x,y)for x in (22,36)for y in (5,9))],after=stage)


def cabinet(d,x,y,face,hue):
    a=x*16;v=y*16
    d.rectangle((a,v,a+15,v+15),fill=hue[1],outline=INK)
    u=a+(0 if face=="left" else 4)
    d.rectangle((u,v+1,u+11,v+9),fill="#93b6bb",outline=INK)
    d.rectangle((u+2,v+3,u+9,v+7),fill="#434b68")
    for i in range(3):d.line((u+3+i*2,v+4,u+3+i*2,v+6),fill=(GOLD,BERRY[3],PALE)[i])
    d.line((u,v+12,u+11,v+12),fill=hue[3],width=3)
    d.point((u+3,v+12),BERRY[2])
    d.point((u+8,v+12),INK)
    d.line((a+(1 if face=="left" else 14),v+3,a+(1 if face=="left" else 14),v+7),fill=PALE)


def games(d,p):
    bank(d,1,4,5,BERRY,screens=(1,4))
    pins(d,10,2)
    for x in (7,12):
        for row in range(6,10):
            for u in (x,x+1):cabinet(d,u,row,"left" if u==x else "right",BERRY if x==7 else INDIGO)
        lights(d,x,5,2,BERRY if x==7 else INDIGO)


EVENTS["game_corner"]=Room((1,2,16,11),INDIGO,[
    (1,2,"case",2),(3,2,"wares",2),(6,2,"tv",3),(12,2,"tv",2),(14,2,"chest"),(16,2,"lamp"),
    (5,5,"plant"),(15,5,"box",2),(1,8,"bench",2),(1,11,"box",2),(7,11,"box",2),
    (12,11,"bench",3),(16,11,"plant")],
    [(1,6,4,6,0,BERRY),(4,9,5,11,0,BERRY),(6,5,9,9,0,BERRY),(11,5,14,9,0,ICE)],
    ((1,3),(6,2),(12,3)),(148,13),stands=[(7,5,8,9),(12,5,13,9)],
    move={"LOOKER":(10,8)},desks=[(1,5,4,5)],exits=[(5,11,1)],after=games)
EVENTS["veilstone_city_prize_exchange"]=Room((1,3,10,8),GRAPE,[
    (1,3,"plant"),(2,3,"rolls"),(6,3,"tv",2),(8,3,"case"),(9,3,"lamp"),(10,3,"plant"),
    (1,5,"bloom"),(7,5,"bloom"),(9,5,"rolls",2),(1,8,"lamp"),(8,8,"sofa",3)],
    [(3,6,5,8,0)],((1,2),(5,2),(8,2)),(62,29),desks=[(2,5,6,5)],exits=[(4,8,1)],
    after=lambda d,p:bank(d,2,6,5,GRAPE,screens=(2,6)))


def arrange(key,m):
    name=key[7:]
    if name=="contest_hall_lobby":box_pc(m,12,3)
    EVENTS[name].survey(key,m)


@hall(" ".join(EVENTS),survey=arrange)
def display(p):
    EVENTS[p.id[7:]].prepare(p)
