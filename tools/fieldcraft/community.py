"""Facilities along the walking trip. Customer lanes, service windows
and public floor space are planned around the scripted interactions."""
from .domestic import (Room,residences,INDIGO,BERRY,SPICE,ICE,PINE,GRAPE,CREAM,
                       INK,PALE,GOLD,leaf,clock,light,book,open_book,wood,pins,
                       stock,display,monitor,bed,case,whiteboard)
from .flats import doors
from .emporium import retail_counters,CORAL,HARBOR,VIOLET,COPPER
from .gatehouses import bore
from .clinics import bank

from .interiors import hall,box_pc
from .mall import bicycle
from .lakeside import lamps
from .gatehouses import rail_counter

COMMON={}
MARSH="pastoria_city_observatory_gate_"


def classroom(d,p):
    whiteboard(d,4,2,4,INDIGO)
    # The eastern part of the classroom is a short practice court.
    a=211;v=109
    d.line((161,v,255,v),fill=PALE,width=2)
    d.ellipse((a-11,v-11,a+11,v+11),fill=INDIGO[2],outline=PALE,width=2)
    d.ellipse((a-4,v-4,a+4,v+4),fill=PALE)
    d.line((a-19,v-23,a+19,v-23),fill=INDIGO[3],width=2)
    d.line((a-19,v+23,a+19,v+23),fill=INDIGO[3],width=2)


COMMON["trainers_school"]=Room((1,2,16,11),SPICE,[
    (1,2,"plant"),(2,2,"books",2),(8,2,"map",2),(10,2,"pc"),(11,2,"books",3),(14,2,"chart",2),(16,2,"plant"),
    (2,5,"paper",2),(4,5,"pen",2),(2,7,"paper",2),(4,7,"study",2),
    (1,9,"plant"),(3,8,"paper",2),(5,9,"pen"),(1,11,"books",3),(4,11,"lamp"),
    (9,5,"box"),(9,6,"partition",1,3),(9,9,"box"),(11,11,"bench",3),(14,11,"box",3)],
    [(10,4,15,9,0,INDIGO),(6,9,8,11,0)],((1,2),(11,3)),(151,13),
    stands=[(4,2,7,2)],move={"RIVAL":(7,3)},exits=[(7,11,1)],after=classroom)


def cycles(d,p):
    bank(d,2,5,6,INDIGO,screens=(2,))
    for i,(x,y) in enumerate(((2,3),(4,3),(6,3),(10,6),(13,6),(10,9),(13,9))):
        a=x*16;t=y*16
        d.rectangle((a,t+6,a+31,t+13),fill=INDIGO[1],outline=INK)
        d.line((a+2,t+8,a+30,t+8),fill=INDIGO[3],width=2)
        bicycle(d,a+16,t+4,[BERRY,SPICE,PINE,INDIGO][i%4][2])
    whiteboard(d,10,3,4,INDIGO)


COMMON["cycle_shop"]=Room((1,3,15,11),ICE,[
    (1,3,"case"),(9,3,"pc"),(10,3,"study",2),(12,3,"pen",2),(14,3,"rolls",2),
    (1,6,"plant"),(6,6,"lamp"),(1,8,"wares",3),(4,8,"chest"),(10,11,"box",2),(13,11,"bench",3)],
    [(2,7,5,7,0,CORAL),(6,8,8,11,0,INDIGO)],((2,2),(6,2)),(133,28),exits=[(7,11,1)],
    stands=[(2,3,7,3),(10,6,11,6),(13,6,14,6),(10,9,11,9),(13,9,14,9)],desks=[(2,6,5,6)],after=cycles)


def greenery(d,p):
    bank(d,11,14,5,PINE,screens=(11,))
    for x in [2,6,10,14]:
        lamps(d,x,3,PINE)
    for x,y in ((2,5),(5,5),(2,9),(5,9),(10,7),(12,9),(14,3)):
        leaf(d,x,y,1 if x%2 else 2)


COMMON["flower_shop"]=Room((1,3,16,11),PINE,[
    (1,3,"herbs",2),(3,3,"berry",2),(5,3,"sink",2),(7,3,"case"),
    (9,3,"blooms",2),(11,3,"honey"),(12,3,"wares",2),(14,3,"tray"),(15,3,"plant"),(16,3,"bloom"),
    (1,5,"blooms",2),(3,5,"herbs",2),(5,5,"blooms",2),(10,5,"bloom"),(16,5,"plant"),
    (1,7,"plant"),(1,9,"herbs",2),(3,9,"berry",2),(5,9,"blooms",2),
    (10,7,"box",2),(12,9,"berry",2),(14,9,"paper",2),(16,9,"bloom"),
    (1,11,"box",2),(5,11,"box",2),(10,11,"box",2),(14,11,"bench",3)],
    [(7,8,9,11,0),(12,6,15,7,2,SPICE)],((1,3),(5,2),(9,2),(13,3)),(130,30),
    exits=[(8,11,1)],desks=[(11,5,14,5)],move={"BEAUTY":(13,4)},after=greenery)


def shopping(d,p):
    bank(d,1,3,6,VIOLET,screens=(3,))
    for start,theme in ((1,GRAPE),(6,ICE)):
        for i in range(5):
            a=16*(start+i)
            d.rectangle((a,34,a+15,48),fill=theme[2],outline=INK)
            for u in (a,a+8):
                tint=theme[0] if u==a else theme[3]
                d.rectangle((u+1,35,u+6,49),fill=tint)
                d.ellipse((u,45,u+7,52),fill=tint,outline=theme[1])


COMMON["sunyshore_market"]=Room((1,3,10,12),HARBOR,[
    (1,3,"seals",3),(4,3,"case"),(7,3,"sink"),(8,3,"catch",3),(8,5,"catch",2),(10,5,"wares"),
    (1,8,"bloom"),(3,9,"seals"),(7,8,"box",2),(10,9,"chest"),(1,12,"box",2),(7,12,"bench",3),(10,12,"plant")],
    [(1,7,3,7,0,GRAPE),(4,10,6,12,0),(7,9,9,10,1,COPPER)],(),(88,30),
    exits=[(5,12,1)],desks=[(1,6,3,6)],after=shopping)


def chapel(d,p):
    # North-facing dais under three stained glass lancets. A central
    # aisle and side aisles serve the congregation without zig-zagging.
    for x in (5,8,11):
        a=x*16+8;t=96
        d.polygon([(a-11,t+6),(a-8,t),(a,t-6),(a+8,t),(a+11,t+6),(a+11,t+27),(a-11,t+27)],
                  fill="#525279",outline=INK)
        for i in range(3):
            v=t+i*8+3
            for u in (a-6,a,a+6):
                d.polygon([(u,v-4),(u+3,v),(u,v+4),(u-3,v)],
                          fill=(GOLD,"#81c7ce","#d57779")[(u//2+i+(1 if u==a else 2))%3])
        d.line((a-9,t+25,a+9,t+25),fill=PALE,width=2)
    for x in (3,13):
        for y in (10,14,17):
            a=x*16+7;v=y*16+8
            d.rectangle((a-3,v-16,a+3,v+6),fill="#ac7f43",outline=INK)
            d.rectangle((a-5,v+2,a+5,v+6),fill=GOLD,outline=INK)
            light(d,a,v-14,SPICE[2])


COMMON["foreign_building"]=Room((1,8,16,20),SPICE,[
    (1,8,"plant"),(2,8,"books",2),(6,8,"bloom"),(10,8,"bloom"),(14,8,"books",2),(16,8,"plant"),
    (6,10,"box"),(10,10,"box"),(1,12,"plant"),(16,12,"plant"),(1,17,"bloom"),(16,17,"bloom"),
    *((x,y,"bench",3) for y in (13,16,19) for x in (4,10)),
    (3,20,"box",2),(12,20,"box",2)],[(7,9,9,20,0,BERRY)],(),
    stands=[(x,y) for x in (3,13) for y in (10,14,17)],after=chapel,
    exits=[(8,20,1)],frame=(4,83,284,348))


def hearth(d,p):
    for x,y in ((2,4),(6,4),(10,4)):
        lamps(d,x,y,BERRY)
    for x,y in ((5,12),(9,8)):
        a=x*16;v=y*16
        d.ellipse((a+1,v+2,a+13,v+12),fill="#fff5d7",outline=INK)
        d.ellipse((a+3,v+3,a+11,v+9),fill="#6b92b6",outline=INDIGO[1])
        d.line((a+5,v+5,a+8,v+5),fill="#d0f9ff")


COMMON["hearthome_city_pokemon_fan_club"]=Room((1,3,11,17),BERRY,[
    (1,3,"plant"),(2,3,"seals",2),(4,3,"books"),(5,3,"tv",3),(8,3,"lamp"),(9,3,"tank",2),(11,3,"bloom"),
    (1,6,"tea",2),(3,6,"chair"),(5,8,"tea",2),(7,8,"chair"),(9,8,"tray"),(11,8,"plant"),
    (1,10,"box",2),(4,10,"box"),(8,10,"box",2),(11,10,"bloom"),
    (2,13,"bench",2),(5,12,"tray"),(9,12,"case",2),
    (1,15,"lamp"),(2,15,"sofa",3),(8,15,"tea",2),(10,15,"chair"),(1,17,"box",2),(10,17,"box",2)],
    [(4,5,8,9,3),(2,11,7,13,1,PINE),(5,14,7,17,0)],((2,2),(5,3),(9,2)),
    exits=[(6,17,1)],after=hearth)


def kitchen(d,p):
    for x,y,hue in ((11,5,BERRY),(5,8,SPICE),(12,10,GRAPE)):
        a=x*16+15;v=y*16
        wood(d,a-15,v,a+15,v+14)
        d.rounded_rectangle((a-12,v+2,a+12,v+9),2,fill=INK)
        d.rectangle((a-7,v+7,a-1,v+8),fill="#ef7e51")
        d.point((a+5,v+8),GOLD)
        d.rounded_rectangle((a-10,v-7,a+10,v+5),3,fill="#83a1ad",outline=INK)
        d.ellipse((a-10,v-9,a+10,v),fill=PALE,outline=INK)
        d.ellipse((a-8,v-8,a+8,v-2),fill=hue[2],outline=hue[1])
        d.line((a-5,v-5,a+2,v-5),fill=hue[3])
        d.line((a+3,v-3,a+11,v-15),fill=INK,width=3)
        d.line((a+4,v-4,a+11,v-15),fill=GOLD)


COMMON["poffin_house"]=Room((1,3,15,13),SPICE,[
    (1,3,"fridge"),(2,3,"sink",2),(4,3,"stove",2),(6,3,"berry",2),(9,3,"wares",2),
    (11,3,"herbs",2),(13,3,"sink",2),(15,3,"fridge"),
    (1,6,"berry",2),(4,6,"honey",2),(6,6,"paper"),(11,5,"tray",2),(14,6,"case",2),
    (5,8,"tray",2),(10,8,"tea"),(13,8,"berry",3),(1,10,"plant"),
    (3,11,"tea",2),(6,11,"lamp"),(12,10,"tray",2),(15,11,"plant"),
    (1,13,"bench",3),(5,13,"box",2),(12,13,"sofa",3)],
    [(7,9,9,13,0,PINE),(3,9,6,11,2,BERRY),(10,4,13,6,1)],((1,2),(5,2),(10,2),(13,2)),(133,30),
    exits=[(8,13,1)],after=kitchen)


def nursery(d,p):
    bank(d,6,12,5,PINE,screens=(6,12))
    pins(d,11,7)
    # A soft oval mattress and a nesting dish.
    for x in (2,14):
        a=x*16;v=134
        d.ellipse((a,v,a+29,v+19),fill=SPICE[3],outline=INK)
        d.ellipse((a+4,v+2,a+25,v+13),fill=PALE,outline=SPICE[2])
        d.line((a+9,v+6,a+17,v+8,a+22,v+6),fill=SPICE[3])


COMMON["pokemon_day_care"]=Room((1,2,16,11),PINE,[
    (1,2,"bloom"),(2,2,"case",2),(4,3,"pc"),(6,2,"books",3),(9,2,"lamp"),(10,2,"vials",2),
    (12,2,"sink",2),(14,2,"fridge"),(15,2,"berry",2),(1,5,"box",2),(5,5,"bloom"),(13,5,"plant"),
    (11,7,"tray"),(12,7,"herbs"),(14,5,"tea",2),(16,5,"chair"),
    (1,11,"sofa",3),(5,11,"box",2),(12,11,"bench",3),(15,11,"box",2)],
    [(7,6,11,6,0),(8,8,10,11,0),(2,7,5,10,1,SPICE),(13,7,16,10,1,GRAPE)],
    ((1,3),(7,3),(11,2),(14,2)),(86,14),exits=[(9,11,1)],desks=[(6,5,12,5)],
    stands=[(2,8,3,9),(14,8,15,9)],after=nursery)


def gate(d,p):
    bore(d,5,2,1,PINE)
    rail_counter(d,3,5,8,PINE)
    whiteboard(d,7,2,3,PINE)


COMMON[MARSH+"1f"]=Room((1,2,12,11),PINE,[
    (1,2,"plant"),(2,2,"case",2),(7,2,"study",3),(10,2,"pc"),(11,2,"bloom"),(12,2,"lamp"),
    (1,4,"wares",2),(7,5,"box",2),(10,5,"map",3),(1,11,"bench",2),(3,11,"plant"),
    (8,11,"box",2),(10,11,"sofa",3)],[(4,3,6,11,0),(9,6,11,7,2,INDIGO)],
    ((2,2),(10,2)),stairs=[(10,8,False,2)],desks=[(3,5,3,8)],exits=[(5,11,1)],after=gate)


def binoculars(d,x,y,tone):
    a=x*16+8;t=y*16
    d.line((a,t,a,t+12),fill=INK,width=5)
    d.line((a,t,a,t+11),fill=tone[3],width=2)
    d.ellipse((a-7,t+9,a+6,t+14),fill=tone[2],outline=INK)
    d.line((a-5,t-2,a+5,t-2),fill=INK,width=6)
    for u in (a-4,a+4):
        d.rectangle((u-3,t-9,u+3,t+3),fill=tone[2],outline=INK)
        d.line((u-2,t-8,u+2,t-8),fill=PALE,width=2)
        d.ellipse((u-3,t-1,u+3,t+4),fill="#426086",outline=INK)
        d.line((u-1,t,u+1,t),fill=tone[3],width=2)


def lookout(d,p):
    for x in (2,6,10):binoculars(d,x,3,ICE)


COMMON[MARSH+"2f"]=Room((1,3,12,11),ICE,[
    (1,3,"plant"),(4,3,"bloom"),(8,3,"bloom"),(12,3,"plant"),
    (2,7,"bench",2),(4,7,"plant"),(10,7,"box",2),(1,11,"case"),(2,11,"map",2),
    (8,11,"bench",3),(11,11,"plant")],[(1,4,3,5,1),(5,4,7,5,1),(9,4,11,5,1)],
    ((1,3),(5,3),(9,3)),stairs=[(7,8,True,2)],stands=[(x,3)for x in (2,6,10)],after=lookout)


def park_gate(d,p):
    # Narrow guard rail and a single entry control, below the observation deck.
    u=7*16;t=7*16
    d.rectangle((u,t,u+15,t+15),fill="#477778",outline=INK)
    for z in (4,9):d.line((u+3,t+z+3,u+8,t+z,u+12,t+z+3),fill=PALE,width=2)
    for l,r in ((1,6),(8,9),(11,15)):
        d.line((l*16,115,r*16+15,115),fill=INK,width=7)
        d.line((l*16,114,r*16+15,114),fill="#80b6ba",width=4)
        for a in range(l*16+2,r*16+16,16):
            d.rectangle((a,111,a+4,118),fill="#bddef2",outline=INK)
    for x in (4,11):whiteboard(d,x,3,2,PINE)


COMMON["pal_park_lobby"]=Room((1,3,15,19),HARBOR,[
    (1,3,"plant"),(6,3,"lamp"),(10,3,"bloom"),(15,3,"plant"),
    (1,6,"bench",3),(11,6,"bench",3),(4,8,"pc"),(1,8,"tank",3),(5,8,"case"),
    (8,8,"box",2),(13,8,"books",3),(1,12,"plant"),(3,12,"paper"),(4,12,"pc"),
    (5,11,"partition",1,2),(9,11,"partition",1,2),(11,11,"map",3),(14,11,"plant"),
    (2,15,"study",2),(4,15,"box"),(10,15,"tv",3),(13,15,"case"),(15,15,"bloom"),
    (1,19,"sofa",3),(4,19,"lamp"),(10,19,"box",2),(13,19,"bench",3)],
    [(6,8,8,10,0),(6,12,8,19,0),(10,16,14,18,1,SPICE)],
    ((1,3),(7,3),(13,2)),(101,30),stands=[(1,7,6,7),(8,7,9,7),(11,7,15,7)],exits=[(7,19,1)],after=park_gate)


def geology(d,p):
    bank(d,3,8,4,SPICE,screens=(3,8))
    whiteboard(d,10,2,6,SPICE)
    # A cast skeleton rests on a two-sided plinth.
    a=52;t=144
    d.rounded_rectangle((a-3,t+4,a+69,t+23),3,fill="#92614e",outline=INK)
    d.rectangle((a-1,t+4,a+67,t+17),fill="#b79062",outline=INK)
    for u in (a+18,a+44):
        d.line((u,t-5,u,t+14),fill=INK,width=3)
        d.line((u,t-5,u,t+14),fill="#7e8176")
    for w,c in ((5,"#684e48"),(3,"#ffedcb")):
        for x in range(a+21,a+48,6):
            d.line((x,t-10,x-3,t-1,x+1,t+5),fill=c,width=w-1)
        d.line((a+1,t+7,a+9,t+4,a+20,t-11,a+47,t-11,a+55,t-23),fill=c,width=w)
        for x in (a+19,a+41):
            d.line((x,t-6,x+6,t,x+4,t+10,x+9,t+11),fill=c,width=w)
    d.polygon([(a+52,t-21),(a+52,t-26),(a+56,t-28),(a+68,t-23),(a+67,t-17),(a+59,t-17)],fill=PALE,outline="#624844")
    d.ellipse((a+55,t-25,a+59,t-21),fill=INK)
    for x in range(a+61,a+67,2):d.point((x,t-19),fill=SPICE[1])
    for left,top,w,tag in [(14,9,2,"basalt"),(14,12,2,"crystals"),(18,6,3,"gold"),(18,9,3,"stone"),(18,12,3,"shards")]:
        u=left*16;v=top*16;z=u+w*16-1
        d.rounded_rectangle((u,v,z,v+29),2,fill="#9ec3bd",outline=INK)
        if tag=="gold":
            for x in range(left,left+w):light(d,x*16+8,v+13,SPICE[3])
        else:stock(d,left,top+1,w,tag)
        d.line((u+3,v+8,u+9,v+2),fill=PALE)
        d.line((u+7,v+10,u+11,v+6),fill=PALE)
        d.line((u+2,v+21,z-3,v+21),fill="#5c8c98",width=2)
        d.rectangle((u+6,v+23,u+15,v+26),fill=PALE,outline=SPICE[1])


COMMON["mining_museum"]=Room((1,2,21,16),COPPER,[
    (1,3,"pc"),(9,3,"plant"),(1,2,"books",2),(9,2,"case",2),(11,2,"case",5),(16,2,"lamp"),(17,2,"books",4),(21,2,"plant"),(10,3,"basalt",2),(12,3,"stone",2),(14,3,"crystals",2),
    (18,3,"case",2),(20,3,"books",2),(1,6,"case"),(3,6,"box",2),(7,6,"plant"),
    (11,6,"partition",1,6),(13,6,"chest",2),(15,6,"lamp"),
    (1,11,"plant"),(2,12,"map",2),(9,11,"basalt"),(10,13,"plant"),
    (13,16,"bench",2),(15,16,"box"),(18,16,"bench",2),(20,16,"bloom")],
    [(3,5,8,5,0),(4,11,6,13,0),(12,7,16,14,1,ICE),(17,5,21,14,2,ICE)],((2,3),(6,2),(17,3)),(135,14),
    desks=[(3,4,8,4)],stands=[(1,14,11,16),(3,9,7,10),(14,9,15,10),(14,12,15,13),
                             (18,6,20,7),(18,9,20,10),(18,12,20,13)],
    exits=[(5,13,1)],after=geology)
# The entrance follows the short west wing. Its outer wall must be as
# visible as the collision edge, even from the lower display aisle.
def lower_wall(d,p):
    geology(d,p)
    # The museum is L shaped. Cut the two outside rails as well, or
    # they surround a dark rectangle just below the actual exit.
    d.rectangle((0,224,191,290),fill="#1a1d2e")
    d.line((16,224,192,224,192,271),fill=INK,width=4)
    d.line((16,224,192,224,192,271),fill=COPPER[2],width=2)
    d.line((16,223,193,223,193,270),fill=COPPER[3])


COMMON["mining_museum"].after=lower_wall
PC={"pokemon_day_care":(4,3),"pal_park_lobby":(4,8)}


def survey(key,doc):
    name=key[7:]
    if name in PC:box_pc(doc,*PC[name])
    COMMON[name].survey(key,doc)


@hall(" ".join(COMMON),survey=survey)
def furnish(p):
    COMMON[p.id[7:]].prepare(p)
