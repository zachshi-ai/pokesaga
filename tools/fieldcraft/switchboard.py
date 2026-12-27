"""Jubilife workshops and communicating floors.
Each kiosk is approachable from the two indicated sides. Colour and
the number of bars on both ends of a pad indicate its destination.
"""
from .domestic import (Room,residences,INDIGO,BERRY,SPICE,ICE,PINE,GRAPE,CREAM,
                       INK,PALE,GOLD,leaf,clock,light,book,open_book,wood,pins,
                       stock,display,monitor,bed,case,whiteboard)
from .flats import doors
from .emporium import retail_counters,CORAL,HARBOR,VIOLET,COPPER
from .gatehouses import bore
from .clinics import bank

from .interiors import box_pc,hall
from .domestic import screen

CO="poketch_co_"
GTS="global_terminal_"
STATIONS={}
STEEL=("#e3eeee","#354a66","#50739f","#93c2dc","quay")
INKS=(CORAL,HARBOR,VIOLET)
PADS=[[(16,4,2),(20,4,3)],[(16,5,1),(16,15,3)],[(13,4,1),(13,14,2)]]
BANKS=[[(18,9,1),(18,14,2)],[(6,7,3),(6,13,4)],[(5,10,0)]]
SIGNS=[[(18,2)],[(15,3),(15,13)],[(12,2),(12,12)]]


def jump_pad(d,x,y,number):
    tint=INKS[number-1]
    a=x*16;v=y*16
    d.rounded_rectangle((a-5,v-6,a+20,v+18),4,fill=tint[2],outline=INK)
    d.rectangle((a-1,v-4,a+16,v+15),fill=tint[3],outline=tint[1])
    d.line((a+2,v+9,a+7,v+4,a+13,v+9),fill=PALE,width=2)
    for offset in range(number):
        u=a+7-(number-1)*2+offset*4
        d.line((u,v+12,u+1,v+12),fill=tint[1],width=2)
    for u in (a-5,a+17):
        d.line((u+1,v+1,u+1,v+12),fill=PALE,width=2)


def kiosk(d,x,y,kind):
    a=x*16;v=y*16
    hue=[STEEL,BERRY,PINE,INDIGO,VIOLET][kind]
    d.rounded_rectangle((a,v-6,a+63,v+31),4,fill=hue[1],outline=INK)
    d.rectangle((a+2,v-3,a+61,v+25),fill=hue[2],outline=hue[3])
    d.rectangle((a+17,v-8,a+46,v+23),fill="#647793",outline=INK)
    d.rectangle((a+19,v-6,a+44,v+17),fill="#25405c",outline=INK)
    for i in range(3):
        u=a+22+7*i
        bar=[[10,17,8],[3,8,17],[16,12,8],[11,8,10],[4,14,6]][kind][i]
        d.rectangle((u,v+14-bar,u+4,v+14),fill=hue[3])
        d.line((u,v+14-bar,u+4,v+14-bar),fill=PALE)
    for side in (-1,1):
        base=a+(0 if side<0 else 49)
        for t in (v,v+16):
            d.rounded_rectangle((base,t-3,base+14,t+9),2,fill="#bed0d7",outline=INK)
            d.rectangle((base+2,t-1,base+12,t+5),fill="#41868e",outline="#315273")
            d.line((base+4,t+1,base+8,t+1),fill=PALE)
            d.line((base+2,t+7,base+7,t+7),fill=hue[1])
            d.point((base+10,t+7),fill="#bbfb8d")
    d.line((a+8,v+28,a+54,v+28),fill=hue[3])
    d.line((a+24,v+20,a+37,v+20),fill=GOLD,width=2)


def globe(d,x,y):
    a=x*16+16;t=y*16+1
    wood(d,a-16,t+3,a+15,t+13)
    d.rectangle((a-10,t+2,a+10,t+8),fill=GOLD,outline=INK)
    d.ellipse((a-15,t-24,a+14,t+4),fill="#5186ad",outline=INK)
    d.ellipse((a-9,t-24,a+7,t+4),outline="#85d2dd")
    d.line((a-13,t-10,a+13,t-10),fill="#85d2dd")
    for seq in [[(-10,-17),(-5,-20),(2,-19),(-2,-15),(-3,-9),(-8,-9)],
                [(4,-14),(10,-11),(7,-6),(8,-3),(3,-3),(1,-9)],[(-8,-6),(-5,-7),(-2,1),(-6,-1)]]:
        d.polygon([(a+u,t+v) for u,v in seq],fill="#9abd6a",outline="#38666a")
    d.line((a-8,t-16,a-5,t-19),fill=PALE,width=2)
    d.arc((a-17,t-28,a+16,t+7),-65,120,fill=GOLD,width=2)


def hub(f,box,props,mats,windows,moved=None):
    theme=(STEEL,HARBOR,VIOLET)[f-1]
    pads=PADS[f-1];banks=BANKS[f-1];signs=SIGNS[f-1]
    def decorate(d,p):
        for x,y,n in pads:jump_pad(d,x,y,n)
        for x,y,n in banks:kiosk(d,x,y,n)
        for x,y in signs:pins(d,x,y)
        if f==1:
            bank(d,5,9,4,STEEL,screens=(5,9))
            globe(d,9,10)
    obstacles=[*signs,*[(x,y,x+3,y+1)for x,y,_ in banks]]
    if f==1:obstacles.append((9,10,10,10))
    STATIONS[GTS+str(f)+"f"]=Room(box,theme,props,mats,windows,move=moved or {},
        desks=[(5,4,9,4)] if f==1 else [],stands=obstacles,
        exits=[(13,18,1)] if f==1 else [],after=decorate)


hub(1,(2,2,26,18),[
    (2,2,"plant"),(3,2,"case",2),(5,2,"tv",4),(9,2,"lamp"),(11,3,"pc"),(14,2,"box",2),
    (21,2,"box",2),(23,2,"gallery",3),(26,2,"plant"),
    (2,6,"box",2),(7,7,"chart",2),(9,7,"books",2),(15,7,"box",2),(23,6,"bench",3),
    (2,10,"books",2),(4,10,"pc"),(6,10,"plant"),(12,10,"box",2),
    (24,10,"tv",2),(26,10,"bloom"),(8,13,"bench",3),(15,13,"lamp"),
    (2,15,"map",2),(4,15,"pc"),(6,15,"box"),(7,15,"pc"),(8,15,"partition",1,2),
    (2,18,"sofa",3),(5,18,"lamp"),(8,18,"box",2),(16,18,"box",2),(23,16,"sofa",3),(26,16,"bloom")],
    [(5,5,9,6,0),(8,9,11,11,1,HARBOR),(12,13,14,18,0),(17,8,22,11,1,BERRY),(17,13,22,16,1,PINE),
     (15,3,17,5,0,HARBOR),(19,3,21,5,0,VIOLET)],((2,3),(6,3),(11,2),(16,2),(20,2),(24,2)))
hub(2,(3,2,21,18),[
    (3,2,"plant"),(4,2,"chart",2),(6,2,"tv",3),(9,2,"case"),(11,3,"pc"),(12,2,"books",2),
    (17,2,"tank",3),(20,2,"bloom"),(21,2,"lamp"),
    (3,6,"box",2),(12,6,"plant"),(20,6,"bench",2),
    (14,9,"partition",1,3),(15,9,"tv",3),(18,9,"bloom"),(3,11,"bench",2),
    (10,11,"box",2),(16,11,"study",2),(18,11,"chair"),(21,14,"case"),
    (3,18,"box",3),(7,18,"sofa",3),(13,18,"box",2),(18,17,"bench",3),(21,17,"bloom")],
    [(5,6,10,9,1,INDIGO),(5,12,10,15,1,VIOLET),(15,4,17,6,0,CORAL),(15,14,17,16,0,VIOLET)],
    ((4,2),(7,3),(12,2),(18,2)),{"HIKER":(4,8),"EXPERT_F":(11,14)})
hub(3,(2,2,19,17),[
    (2,2,"plant"),(3,2,"tv",3),(6,2,"lamp"),(8,3,"pc"),(9,2,"books",2),
    (15,2,"case"),(16,2,"tv",3),(19,2,"plant"),(2,6,"bench",3),(8,7,"box",2),
    (13,7,"box",2),(15,7,"tv",3),(18,7,"pc"),(19,7,"lamp"),
    (14,11,"tea",2),(17,11,"study",2),(19,11,"bloom"),
    (2,14,"plant"),(3,14,"tv",3),(6,14,"pc"),(3,17,"sofa",3),
    (9,17,"box",2),(17,16,"sofa",3),(16,16,"lamp")],
    [(12,3,14,5,0,CORAL),(12,13,14,15,0,HARBOR),(4,9,9,12,1,INDIGO),(14,8,18,11,3,ICE)],
    ((2,2),(5,2),(10,2),(15,3)),{"CAMPER":(3,11),"POKEFAN_M":(3,10)})


def watch(d,x,y,theme):
    a=x*16+15;t=y*16
    d.rectangle((a-8,t-16,a+8,t+12),fill=theme[1],outline=INK)
    d.rounded_rectangle((a-13,t-12,a+13,t+9),5,fill=theme[2],outline=INK)
    d.rectangle((a-10,t-9,a+8,t+6),fill="#afc991",outline=theme[1])
    d.line((a-8,t-5,a-4,t-5,a-4,t+2,a-8,t+2,a-8,t-5),fill=INK)
    d.line((a+1,t-5,a+5,t-5,a+5,t+2),fill=INK)
    d.point((a-1,t-4),fill=INK)
    d.point((a-1,t+1),fill=INK)
    d.line((a+10,t-6,a+10,t-2),fill=GOLD,width=2)
    d.line((a+10,t+1,a+10,t+4),fill=PALE,width=2)


def reception(d,p):
    bank(d,14,17,4,HARBOR,screens=(14,17))
    watch(d,10,4,BERRY)


def watch_floors(d,p):
    if p.id.endswith("2f"):
        # Prototype straps and a face under test at the service bench.
        watch(d,9,7,HARBOR)
        for x,tint in zip((179,188,197),(CORAL,STEEL,HARBOR)):
            d.rectangle((x,112,x+4,120),fill=tint[2],outline=INK)
            d.rectangle((x-1,114,x+5,118),fill=tint[3],outline=INK)
        d.line((164,40,189,40),fill=STEEL[1],width=3)
        for x,h in ((167,0),(172,2),(177,6),(182,3),(187,8)):
            d.line((x,48-h,x,50),fill="#8dd8bd",width=2)
    else:
        # The four interactive terminals share a green fitting.
        for obj in p.objects:
            if not obj.get("source_script","").startswith("PoketchCo3F_PC"):continue
            x,y=obj["at"];u=x*16;t=y*16
            d.rectangle((u+2,t+9,u+13,t+14),fill=HARBOR[2],outline=INK)
            d.line((u+4,t+11,u+6,t+13,u+11,t+10),fill="#bdf0ba")
        watch(d,17,7,CORAL)
        for x in (119,130,141):
            d.line((x,42,x+2,40,x+4,46,x+6,43,x+8,42),fill="#8dd8bd",width=2)


STATIONS[CO+"1f"]=Room((1,3,19,12),HARBOR,[
    (1,3,"plant"),(2,3,"tv",3),(10,4,"tray",2),(13,5,"plant"),(19,3,"plant"),
    (1,7,"pc"),(2,7,"study",2),(5,7,"case"),(9,8,"wares",2),(11,8,"pc"),(12,8,"pen"),
    (16,8,"work",2),(18,8,"pc"),(19,8,"lamp"),(1,11,"bloom"),(6,11,"sofa",3),
    (9,11,"lamp"),(12,11,"box",2),(19,11,"bloom")],[(9,3,12,6,1,CORAL),(14,5,17,6,0),
    (2,9,4,12,0),(15,9,17,12,0)],((1,2),(5,2),(10,2),(15,2)),(138,29),
    desks=[(14,4,17,4)],stairs=[(6,3,True,2)],exits=[(3,12,1),(16,12,1)],after=reception)
STATIONS[CO+"2f"]=Room((1,3,19,12),STEEL,[
    (1,3,"case",2),(3,3,"books",2),(10,3,"tv",2),(16,3,"work",2),(18,3,"pc"),(19,3,"lamp"),
    (1,6,"bloom"),(2,6,"tv",2),(4,6,"pad"),(6,6,"partition",1,4),(8,7,"pc"),
    (9,7,"tray",2),(11,7,"tray",2),(13,7,"plant"),
    (15,6,"paper",2),(17,6,"pc"),(18,6,"vials",2),(16,7,"chair"),
    (8,10,"chart",2),(10,10,"pc"),(11,10,"work",2),(13,10,"chair"),
    (16,10,"tea",2),(15,10,"chair"),(18,10,"chair"),(19,12,"bloom"),(1,12,"sofa",2),
    (5,12,"plant"),(8,12,"box",2)],[(1,7,5,11,3,HARBOR),(15,9,18,11,1,COPPER)],
    ((1,2),(6,2),(12,2),(18,2)),(151,27),stairs=[(6,3,True,2),(15,3,False,2)],after=watch_floors)
STATIONS[CO+"3f"]=Room((1,3,19,12),ICE,[
    (1,3,"case"),(1,4,"pc"),(2,3,"books",2),(4,3,"case"),(5,3,"study",2),(7,3,"tv",3),(10,3,"pc"),
    (11,3,"box"),(17,3,"tank",2),(19,3,"plant"),(2,7,"work",2),(4,7,"vials",2),(6,7,"lamp"),
    (9,7,"box",2),(13,7,"study",2),(15,7,"pc"),(17,7,"tray",2),
    (1,11,"pc"),(2,11,"study",2),(4,11,"chair"),(6,11,"plant"),
    (8,11,"lamp"),(9,11,"pc"),(10,11,"pen",2),(13,11,"plant"),(15,11,"pc"),
    (16,11,"paper",2),(19,12,"box")],
    [(5,4,10,6,1,STEEL),(13,5,16,7,3,HARBOR)],((1,2),(5,2),(9,3),(15,2)),(197,30),
    stairs=[(15,3,False,2)],after=watch_floors)


def assign(key,doc):
    name=key[7:]
    if name.startswith(GTS):box_pc(doc,8 if name.endswith("3f") else 11,3)
    STATIONS[name].survey(key,doc)


@hall(" ".join(STATIONS),survey=assign)
def room(p):
    STATIONS[p.id[7:]].prepare(p)
