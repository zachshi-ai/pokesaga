"""Hotel Grand Lake. A through-lobby between the beach and the upper
terrace. Leave the serving lanes open with any five pairs of diners.
"""
from .domestic import (Room,residences,INDIGO,BERRY,SPICE,ICE,PINE,GRAPE,CREAM,
                       INK,PALE,GOLD,leaf,clock,light,book,open_book,wood,pins,
                       stock,display,monitor,bed,case,whiteboard)
from .flats import doors
from .emporium import retail_counters,CORAL,HARBOR,VIOLET,COPPER
from .gatehouses import bore
from .clinics import bank

HOLIDAY={}
HOTEL="grand_lake_route_213_"
LAKE="grand_lake_valor_lakefront_"
HONEY=("#ffedbb","#854550","#b25047","#f29267","teak")


def lamps(d,x,y,tone):
    a=x*16+8;t=y*16-22
    d.line((a,t-6,a,t),fill=INK,width=2)
    d.polygon([(a-2,t),(a+2,t),(a+6,t+7),(a-6,t+7)],fill=tone[3],outline=INK)
    d.line((a-3,t+6,a+3,t+6),fill=PALE,width=2)
    d.point((a,t+8),fill="#fff5ad")


def supper(d,x,y,theme):
    a=x*16;v=y*16
    # The marks on the floor are low cushions, not solid chair backs.
    for u in (a-14,a+18):
        d.rounded_rectangle((u,v+4,u+11,v+14),2,fill=theme[2],outline=theme[1])
        d.line((u+2,v+5,u+9,v+5),fill=theme[3])
        d.line((u+2,v+13,u+9,v+13),fill=theme[1])
    d.ellipse((a-2,v-3,a+17,v+11),fill=theme[1],outline=INK)
    d.ellipse((a-2,v-5,a+17,v+9),fill=theme[3],outline=INK)
    d.ellipse((a,v-4,a+15,v+6),fill=theme[0])
    for u in (a+2,a+9):
        d.ellipse((u,v,u+4,v+4),fill="#fff9e1",outline="#997363")
        d.line((u+1,v+1,u+3,v+1),fill=theme[2])
    d.rectangle((a+6,v-6,a+9,v-1),fill="#508d8b",outline=INK)
    d.line((a+6,v-6,a+9,v-6),fill=GOLD)


# x is the midpoint between the two imported guests. No seat is
# shared and all pairs face their own setting, including empty tables.
PAIRS=[(4,3),(9,3),(14,3),(6,6),(12,6),(2,8),(16,8),(5,11),(13,11)]


def dinner(d,p):
    for i,(x,y) in enumerate(PAIRS):
        supper(d,x,y,HONEY if i%2==0 else PINE)
    for x in (2,6,12,16):lamps(d,x,2,HONEY)


HOLIDAY["restaurant"]=Room((1,2,18,12),HONEY,[
    (1,2,"plant"),(6,2,"lamp"),(12,2,"lamp"),(17,2,"sink",2),
    (1,5,"wares",2),(17,5,"case",2),(8,8,"box"),(10,8,"box"),
    (1,11,"lamp"),(1,12,"box",2),(7,12,"plant"),(15,12,"box",2),(18,11,"bloom")],
    [*((x-1,y-1,x+1,y+1,0,HONEY if i%2==0 else PINE) for i,(x,y) in enumerate(PAIRS)),
     (8,9,10,12,3)],((3,3),(8,3),(13,3)),(119,15),
    stands=PAIRS,exits=[(9,12,1)],after=dinner)


def front_desk(d,p):
    bore(d,8,2,1,HARBOR)
    bank(d,2,5,6,HARBOR,screens=(2,5))
    pins(d,13,2)
    for x in (6,10):lamps(d,x,2,HARBOR)


HOLIDAY[HOTEL+"lobby"]=Room((1,2,15,11),HARBOR,[
    (1,2,"lamp"),(2,2,"case",4),(6,2,"plant"),(10,2,"plant"),(11,2,"tank",2),(15,2,"bloom"),
    (1,4,"pc"),(1,5,"paper"),(2,5,"pen"),(4,4,"books",2),
    (1,6,"plant"),(6,6,"bloom"),(11,6,"box",3),(14,6,"map",2),
    (1,10,"tank",2),(3,10,"sofa",3),(6,10,"lamp"),(11,9,"tea",2),(13,9,"chair"),(15,9,"plant"),
    (11,11,"sofa",3),(14,11,"box",2)],[(7,2,9,11,0),(2,7,5,8,2,COPPER),(10,8,14,11,1,INDIGO)],
    ((2,3),(11,2)),(122,14),desks=[(2,6,5,6)],exits=[(8,11,1)],after=front_desk,
    fixtures=[(14,6,("湖畔导览","北门通湖畔和七星餐厅，南门通海滩。要往野原市走，从海滩向西。"))])


def dairy(d,p):
    bank(d,7,10,5,SPICE,screens=(10,))
    supper(d,2,4,SPICE)
    for x in (1,5,9):lamps(d,x,2,SPICE)
    for u in (115,122,129,136):
        d.rectangle((u,74,u+4,82),fill=PALE,outline=INK)
        d.rectangle((u+1,72,u+3,73),fill="#a24446",outline=INK)
        d.line((u+1,79,u+3,79),fill="#53839d")


HOLIDAY["cafe"]=Room((1,2,10,8),SPICE,[
    (1,2,"lamp"),(2,2,"case",2),(4,2,"bloom"),(5,2,"sink",2),(7,2,"wares",2),(9,2,"fridge"),(10,2,"fridge"),
    (2,6,"tea"),(1,6,"chair"),(1,8,"box",2),(8,7,"tea"),(9,7,"chair"),(10,7,"plant")],
    [(1,3,3,5,1),(7,6,9,8,2,PINE)],((2,2),(6,2)),(71,15),
    exits=[(5,8,1)],stands=[(2,4)],desks=[(7,5,10,5)],after=dairy)


def bungalow(wing,name,hue,items,rugs,windows,move=None):
    HOLIDAY[wing+name+"_house"]=Room((1,3,11,8),hue,items,rugs,windows,(101,29),exits=[(6,8,1)],move=move)


bungalow(HOTEL,"east",INDIGO,[
    (1,3,"bed",2,2),(3,3,"lamp"),(5,3,"tv",2),(9,3,"sink"),(10,3,"fridge"),(11,3,"plant"),
    (7,5,"tea"),(6,5,"chair"),(10,6,"tank",2),(1,8,"box",2),(8,8,"sofa",3)],
    [(5,4,8,6,3),(1,5,3,6,1,SPICE)],((1,2),(7,2)))
bungalow(HOTEL,"northeast",GRAPE,[
    (1,3,"bed",2,2),(3,3,"lamp"),(6,3,"tv",2),(9,3,"bed",2,2),(11,3,"bloom"),
    (5,5,"tea"),(4,5,"chair"),(1,7,"case"),(1,8,"box",3),(8,8,"sofa",2),(10,8,"lamp"),(11,6,"fridge")],
    [(4,4,7,6,1)],((2,2),(8,2)))
bungalow(HOTEL,"northwest",SPICE,[
    (1,3,"bloom"),(3,3,"case",2),(6,3,"instrument",2),(8,3,"lamp"),(10,3,"bed",2,2),
    (1,5,"tea",2),(3,5,"chair"),(6,5,"paper"),(1,8,"sofa",3),(9,8,"box",3)],
    [(4,4,8,6,3,GRAPE)],((1,2),(7,3)))
bungalow(LAKE,"east",PINE,[
    (1,3,"bed",2,2),(3,3,"lamp"),(6,3,"case"),(7,3,"gallery",2),(10,3,"sink",2),
    (1,7,"plant"),(2,7,"sofa",2),(8,5,"tea",2),(10,5,"chair"),(10,8,"box",2)],
    [(4,4,6,6,2),(7,4,10,6,1,SPICE)],((1,3),(8,2)))
bungalow(LAKE,"west",BERRY,[
    (1,3,"bed",2,2),(3,3,"lamp"),(6,3,"pc"),(7,3,"paper",2),(9,3,"books",2),(11,3,"plant"),
    (1,8,"books",2),(3,8,"bloom"),(8,6,"tv",2),(10,6,"pad"),(8,8,"bench",3)],
    [(3,4,6,6,3,INDIGO)],((1,2),(7,2)))
residences(HOLIDAY)
