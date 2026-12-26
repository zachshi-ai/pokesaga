"""The estate has a long service passage and three separate bedrooms.
The display gallery at the far end is reached through the office."""
from .domestic import (Room,residences,INDIGO,BERRY,SPICE,ICE,PINE,GRAPE,CREAM,
                       INK,PALE,GOLD,leaf,clock,light,book,open_book,wood,pins,
                       stock,display,monitor,bed,case,whiteboard)
from .flats import doors
from .emporium import retail_counters,CORAL,HARBOR,VIOLET,COPPER
from .gatehouses import bore
from .clinics import bank

from .interiors import hall,indoor,aisle,layout
from .habitation import trim_room,DARK
from .domestic import furniture
from PIL import Image,ImageDraw

HALL="pokemon_mansion"
SUITES=HALL+"_maids_room"
BURGUNDY=("#ffedc7","#604056","#9d4355","#df886c","teak")
CHINTZ=("#f6e4b7","#664660","#987097","#ecb1bb","plank")
WINGS={}


def passage(d,p):
    # The hall behind the front entrance is wider than the service
    # wing. Return doors in the narrow part sit in the recessed wall.
    for l,r in ((1,25),(41,56)):
        u=l*16;z=(r+1)*16-1
        d.rectangle((u-4,0,z+4,79),fill=DARK)
        d.rectangle((u-4,49,z+4,79),fill=INK)
        d.rectangle((u,51,z,77),fill=BURGUNDY[0])
        for a in range(u+3,z,8):d.line((a,52,a,74),fill="#d3a776")
        for v,c in ((54,"#fffae7"),(73,"#b58451"),(76,BURGUNDY[1])):
            d.line((u,v,z,v),fill=c,width=3)
        d.rectangle((u-8,160,z+8,283),fill=DARK)
        d.line((u,160,z,160),fill=BURGUNDY[1],width=4)
        d.line((u,159,z,159),fill=GOLD)
    for x in (26,41):
        for y1,y2 in ((0,78),(160,272)):
            u=x*16-1
            d.line((u,y1,u,y2),fill=INK,width=6)
            d.line((u,y1,u,y2),fill=BURGUNDY[3],width=2)
    bore(d,33,2,1,BURGUNDY)
    for x in (5,13,21,48):bore(d,x,5,1,BURGUNDY)
    for x in (2,8,17,24,43,53):
        a=x*16;v=54
        d.rectangle((a,v,a+21,v+16),fill=GOLD,outline=INK)
        d.rectangle((a+2,v+2,a+19,v+14),fill="#88a9be",outline=BURGUNDY[1])
        d.polygon([(a+3,v+13),(a+7,v+6),(a+10,v+9),(a+15,v+5),(a+18,v+13)],fill="#497476")
        d.ellipse((a+4,v+3,a+7,v+6),fill=PALE)


def candelabra(d,u,v):
    d.rectangle((u-5,v+11,u+5,v+15),fill=GOLD,outline=INK)
    d.line((u,v-9,u,v+11),fill=INK,width=4)
    d.line((u,v-9,u,v+11),fill=GOLD,width=2)
    d.line((u-6,v-3,u-6,v+1,u+6,v+1,u+6,v-3),fill=INK,width=3)
    d.line((u-6,v-3,u-6,v+1,u+6,v+1,u+6,v-3),fill=GOLD)
    for x,t in ((u-6,v-4),(u+6,v-4),(u,v-9)):
        d.line((x,t-5,x,t),fill=PALE,width=3)
        d.ellipse((x-1,t-8,x+1,t-5),fill="#e99132")
        d.point((x,t-7),fill=PALE)


def hall_lights(d,p):
    for x in (29,37):
        for y in (4,9,14):candelabra(d,16*x+8,16*y)


WINGS[HALL]=Room((1,2,56,16),BURGUNDY,[
    *((x,5,"box",2) for x in (2,8,16,24,42,51,55)),
    (1,9,"lamp"),(2,9,"sofa",2),(8,9,"gallery",2),(11,9,"bloom"),(16,9,"gallery",2),
    (23,9,"sofa",2),(25,9,"bloom"),(28,2,"gallery",3),(35,2,"gallery",3),
    (26,5,"plant"),(30,5,"bloom"),(36,5,"bloom"),(40,5,"plant"),(26,9,"case",2),
    (39,9,"case",2),(42,9,"sofa",2),(44,9,"lamp"),(50,9,"study",3),(55,9,"box",2),
    (26,13,"tv",2),(28,13,"lamp"),(38,13,"lamp"),(39,13,"books",2),
    (26,16,"sofa",3),(30,16,"bloom"),(36,16,"bloom"),(38,16,"sofa",3)],
    [(32,2,34,16,0),(28,6,31,8,1),(35,6,38,8,1),(30,10,36,14,3,COPPER),
     *((x-1,5,x+1,7,2)for x in (5,13,21,48)),(45,6,47,8,1,SPICE)],
    ((28,2),(31,1),(35,1),(37,2)),stands=[
        (1,2,25,4),(41,2,56,4),(1,10,25,16),(41,10,56,16),
        *((x,y)for x in (29,37)for y in (4,9,14))],
    exits=[(33,16,1)],panel=passage,after=hall_lights,
    fixtures=[(24,5,("西廊","西侧三扇门是女仆的休息室。")),
              (42,5,("东廊","往右去办公室，花园的门在中央大厅北边。"))])


def sculpture(d,p):
    u=16*16+8;t=48
    d.rectangle((u-9,t+3,u+9,t+13),fill="#99755a",outline=INK)
    d.rectangle((u-11,t-2,u+11,t+3),fill=GOLD,outline=INK)
    d.rectangle((u-3,t+6,u+4,t+9),fill=PALE)
    d.ellipse((u-8,t-12,u+7,t-1),fill="#b98943",outline=INK)
    for sign in (1,-1):
        d.polygon([(u,t-6),(u+sign*12,t-18),(u+sign*7,t-6)],fill=GOLD,outline="#8e6643")
    d.ellipse((u-5,t-20,u+5,t-10),fill=GOLD,outline="#76523d")
    d.line((u-3,t-18,u+1,t-19),fill=PALE,width=2)
    open_book(d,u,95)


WINGS[HALL+"_office"]=Room((9,3,23,10),SPICE,[
    (9,3,"case"),(10,3,"books",3),(13,3,"lamp"),(14,3,"bloom"),(19,4,"bloom"),
    (19,3,"books",2),(22,3,"lamp"),(23,3,"plant"),(9,6,"pc"),(10,6,"study",2),
    (14,6,"pen",2),(16,6,"tray"),(17,6,"lamp"),(18,6,"paper"),(21,6,"gallery",3),
    (9,9,"plant"),(10,9,"tea",2),(12,9,"chair"),(14,10,"bloom"),(19,10,"lamp"),
    (20,10,"sofa",3),(23,10,"bloom")],
    [(14,4,18,5,2),(14,7,18,10,1,BURGUNDY),(20,7,22,9,3,PINE)],
    ((10,2),(13,2),(18,2),(21,2)),(236,29),stands=[(16,3)],exits=[(16,10,1)],after=sculpture)


def quarters(x,i):
    return Room((x+1,3,x+7,9),(PINE,CHINTZ,INDIGO)[i],[
        (x+1,3,"books",2),(x+3,3,"lamp"),(x+6,4,"bed",2,2),(x+1,6,"tea",2),(x+7,7,"bloom"),
        (x+1,9,"sofa",2) if i!=1 else (x+1,9,"box",2),
        (x+6,9,"plant") if i!=2 else (x+6,9,"lamp")],
        [(x+3,6,x+5,8,1)],((x+2,2),(x+6,2)),(x*16+77,28),exits=[(x+4,9,1)])


BUNKS=[quarters(x,i)for i,x in enumerate((0,8,16))]


def doors_plan(key,doc):
    layout(doc,[r.box for r in BUNKS],[pt for r in BUNKS for pt in r.footprints()])


@hall(SUITES,survey=doors_plan)
def barracks(p):
    indoor(p,box=(5,10,397,173),disjoint=True)
    aisle(p,[(4,9),(4,4),(5,4),(5,7),(2,8)],[(12,9),(12,6),(13,4),(11,4),(9,5),(10,8)],
          [(20,9),(19,7),(21,4),(21,8),(23,8)])
    def render(pic):
        pic.paste(DARK,(0,0,pic.width,pic.height))
        for i,r in enumerate(BUNKS):
            layer=Image.new("RGBA",pic.size)
            r.draw(layer,p)
            left=128*i+8
            pic.paste(layer.crop((left,12,left+128,169)),(left,12))
    p.depth.append(render)


def instrument_bay(d,x,y,i):
    a=x*16;t=y*16
    d.rectangle((a-2,t+5,a+17,t+14),fill="#81949b",outline=INK)
    d.line((a,t+12,a+15,t+12),fill=PALE,width=2)
    color=[BERRY,SPICE,ICE,INDIGO,PINE][i]
    if i==0:
        d.rounded_rectangle((a-2,t-7,a+17,t+8),2,fill=color[2],outline=INK)
        d.rectangle((a,t-4,a+10,t+5),fill=ICE[1],outline=INK)
        d.line((a+1,t-2,a+8,t-2),fill="#92c3d1")
        d.rectangle((a+12,t-4,a+15,t+1),fill=PALE)
        d.point((a+13,t+5),fill=GOLD)
    elif i==1:
        d.line((a+7,t-6,a+7,t+7),fill=INK,width=4)
        d.rectangle((a+3,t+5,a+12,t+9),fill=color[3],outline=INK)
        d.ellipse((a-2,t-16,a+16,t+2),fill="#b9d3c3",outline=INK)
        for u,v in ((0,-5),(-4,2),(4,2)):
            d.ellipse((a+4+u,t-9+v,a+10+u,t-4+v),fill=color[3],outline=color[1])
        d.ellipse((a+5,t-9,a+9,t-5),fill=PALE,outline=INK)
    elif i==2:
        d.rounded_rectangle((a,t-17,a+15,t+9),2,fill=color[3],outline=INK)
        d.rectangle((a+1,t-15,a+11,t+6),fill=color[0])
        d.line((a,t-7,a+15,t-7),fill=INK,width=2)
        d.line((a+3,t-3,a+3,t+2),fill=ICE[2],width=2)
    elif i==3:
        d.rectangle((a,t-10,a+15,t+9),fill="#a3c0d2",outline=INK)
        d.rectangle((a+2,t-8,a+13,t-6),fill=PALE)
        d.ellipse((a+2,t-5,a+13,t+7),fill="#477aa5",outline=INK)
        d.line((a+4,t+1,a+8,t-2),fill="#93d4df",width=2)
        d.point((a+12,t-7),fill="#d34737")
    else:
        d.line((a+4,t+4,a-2,t-11,a+6,t-11),fill=INK,width=3)
        d.rectangle((a,t+1,a+17,t+6),fill=color[2],outline=INK)
        d.rectangle((a+3,t-4,a+12,t+3),fill=color[3],outline=INK)
        for u in (a+1,a+10):
            d.ellipse((u,t+4,u+6,t+10),fill=INK)
            d.rectangle((u+2,t+6,u+4,t+8),fill=PALE)


def workshop(d,p):
    for i,x in enumerate(range(4,13,2)):instrument_bay(d,x,6,i)
    whiteboard(d,6,3,5,ICE)


WINGS["rotoms_room"]=Room((2,3,14,11),ICE,[
    (2,3,"plant"),(3,3,"books",2),(5,3,"pc"),(6,3,"work",3),(9,3,"case",2),(11,3,"study",2),
    (13,3,"pc"),(14,3,"lamp"),(2,6,"case"),(14,6,"work"),(2,9,"box",2),
    (10,9,"pen"),(12,9,"lamp"),(3,11,"books",2),(13,11,"box",2)],
    [(3,5,12,7,0),(6,9,8,11,1,HARBOR)],(),(80,30),
    stands=[(x,6)for x in range(4,13,2)],move={"PROF_ROWAN":(9,10)},exits=[(7,11,1)],after=workshop)


def assign(key,doc):
    name=key[7:]
    if name==HALL:
        # These two script templates have no live scene or dialogue.
        # They share the resident attendant's source tile. Keep the
        # definitions offstage until the challenge explicitly spawns them.
        def template(n):return n["local_id"].startswith("LOCALID_FIVE_MAID_KNOCKOUT_")
        for n in doc["npcs"]:
            if template(n):doc.setdefault("maid_templates",{})[n["local_id"]]=n
        doc["npcs"]=[n for n in doc["npcs"] if not template(n)]
    if name=="rotoms_room":
        # The source has both a movable actor and an empty slot at each
        # coordinate. Give the actual casing one A target. Its state lives
        # on the player's party, so the machine remains selectable.
        fixtures={tuple(n["at"]):n for n in doc["npcs"] if n["platinum_gfx"].startswith("OBJ_EVENT_GFX_ROTOM_")}
        for o in doc["objects"]:
            if o["source_script"]=="RotomsRoom_ApplianceSpot":
                source=fixtures[tuple(o["at"])]
                o.update(slot_script=o["source_script"],fixture_actor=source,source_script=source["source_script"])
        doc["npcs"]=[n for n in doc["npcs"] if tuple(n["at"]) not in fixtures]
    WINGS[name].survey(key,doc)


@hall(" ".join(WINGS),survey=assign)
def arrange(p):
    WINGS[p.id[7:]].prepare(p)
