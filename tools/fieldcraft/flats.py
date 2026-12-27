"""Two-sided apartment landings, four family floors and the public lifts.
Windows give light to worktops. No tables in entry or stair paths.
"""
from .domestic import (Room,residences,INDIGO,BERRY,GRAPE,PINE,SPICE,ICE,CREAM,
                       INK,DARK,PALE,GOLD,case,light,open_book)
from .clinics import trim_room,carpet,doormat,leaf,clock
from .interiors import hall,aisle,indoor,layout
from .tiles import speckle
from PIL import ImageDraw

SUITES={}
CITY="jubilife_city_"
COAL="oreburgh_city_"
GROVE="eterna_city_condominiums_"


def flat(key,theme,kitchen,sitting,quiet,extras=(),*,rug=1,second=2,fixtures=()):
    floor=key[-2]
    top=floor==("3" if key.startswith(GROVE) else "2")
    foot=floor=="1"
    stairs=[]
    if not foot:stairs.append((8,3,True,2))
    if not top:stairs.append((15,3,False,2))
    parts=[*kitchen,*sitting,*quiet,*extras]
    if foot:
        parts.extend([(3,12,"box",2),(11,3,"books",2)])
    elif top:
        parts.extend([(13,3,"books",2),(11,3,"bloom")])
    else:parts.extend([(11,3,"box",2)])
    # Set the carpet to the use of the room. The kitchen, music bench
    # and equipment counters stay on bare boards. Preserve a clear view
    # of the landing when the player comes upstairs.
    secondary=INDIGO if theme in (PINE,SPICE,CREAM) else PINE
    areas={
        GROVE+"1f":((4,6,8,9),(12,7,16,10)),
        GROVE+"2f":((4,7,8,10),None),
        GROVE+"3f":(None,(13,6,17,10)),
        CITY+"condominiums_1f":((4,5,10,10),(14,8,16,10)),
        CITY+"condominiums_2f":((6,5,8,8),(12,7,15,10)),
        CITY+"south_house_1f":((4,6,9,10),None),
        CITY+"south_house_2f":((7,8,9,10),(12,6,16,10)),
        CITY+"southwest_house_1f":(None,(13,6,17,11)),
        CITY+"southwest_house_2f":((4,7,8,11),(13,8,16,10)),
        COAL+"east_house_1f":((4,6,7,9),None),
        COAL+"east_house_2f":((4,6,8,10),(14,6,16,8)),
        COAL+"north_house_1f":((4,5,8,9),None),
        COAL+"north_house_2f":((4,5,8,8),(12,8,15,11)),
        COAL+"northwest_house_1f":(None,(12,6,17,10)),
        COAL+"northwest_house_2f":((4,6,8,8),(10,7,15,9)),
    }
    living,reading=areas[key]
    mats=[]
    if living:mats.append((*living,rug))
    if reading:mats.append((*reading,second,secondary))
    if foot:mats.append((10,10,12,12,0))
    family=key==CITY+"condominiums_1f"
    windows=((4,2),(9,2),(16,2)) if family else ((4,3),(10,2),(15,3))
    SUITES[key]=Room((3,3,18,12),theme,parts,mats,
        windows,(196 if family else 149 if foot else 199,27),
        stairs=stairs,exits=[(11,12,1)] if foot else [],fixtures=fixtures)


# Eterna has a third floor. Both staircases are present in the middle.
flat(GROVE+"1f",PINE,
     [(3,3,"sink",2),(5,3,"stove"),(6,3,"herbs"),(7,3,"fridge"),(3,5,"tea",2),(7,5,"case",2)],
     [(5,7,"pen",2),(3,9,"sofa",2),(6,11,"bench",3),(10,9,"partition",1,2)],
     [(16,3,"tv",2),(18,3,"plant"),(13,6,"map",2),(17,6,"books",2),(13,10,"sofa",3),(17,12,"box",2)],
     [(9,5,"plant"),(12,5,"partition",3),(12,12,"bloom")])
flat(GROVE+"2f",PINE,
     [(3,3,"books",2),(5,3,"rolls",2),(7,3,"case"),(3,6,"gallery",2)],
     [(5,8,"tea",2),(7,10,"sofa",2),(3,12,"box",2),(9,6,"partition",1,3),(10,11,"plant")],
     [(16,3,"sink"),(17,3,"stove"),(18,3,"fridge"),(13,5,"tv",2),(15,5,"pad"),
      (14,8,"study",2),(17,8,"chair"),(13,11,"bench",2),(18,12,"bloom")],rug=3)
flat(GROVE+"3f",PINE,
     [(3,3,"case",2),(5,3,"tv",2),(7,3,"pad"),(3,5,"berry",3)],
     [(6,7,"paper",2),(9,6,"plant"),(7,10,"box",2),(3,12,"sofa",3)],
     [(15,3,"gallery",2),(17,3,"chest",2),(13,5,"study",2),(15,5,"crystals"),
      (12,8,"partition",1,2),(14,8,"pen",2),(17,8,"plant"),(15,11,"sofa",3)],
     [(9,12,"case"),(10,12,"books",2)],rug=2,second=3)

flat(CITY+"condominiums_1f",GRAPE,
     [(3,3,"fridge"),(4,3,"sink",2),(6,3,"stove"),(7,3,"bloom"),(3,5,"tea",3)],
     [(3,7,"books"),(5,8,"tea",2),(7,8,"chair"),(5,10,"bench",3),(9,9,"plant")],
     [(16,3,"tv",2),(18,3,"case"),(14,6,"box",2),(12,7,"partition",1,3),
      (17,9,"plant"),(14,10,"sofa",3),(17,12,"books",2)],
     [(8,3,"herbs"),(15,12,"bloom")],rug=3)
flat(CITY+"condominiums_2f",GRAPE,
     [(3,3,"tv",2),(5,3,"pad"),(7,3,"books"),(3,7,"box")],
     [(5,7,"study",2),(4,9,"chair"),(6,10,"sofa",2),(3,12,"bloom"),(8,12,"case",2)],
     [(15,3,"work",2),(17,3,"vials"),(18,3,"pc"),(12,5,"partition",3),(14,7,"pen",2),
      (16,8,"plant"),(13,10,"bench",3),(17,11,"bed",2,2)],rug=2,second=0)
flat(CITY+"south_house_1f",BERRY,
     [(3,3,"books",2),(6,3,"tv",2),(8,3,"pad"),(4,5,"seals",2)],
     [(5,7,"study",2),(3,9,"bloom"),(6,10,"sofa",2),(9,11,"plant")],
     [(16,3,"stove"),(17,3,"sink"),(18,3,"fridge"),(13,5,"herbs",3),(18,6,"case"),
      (14,8,"tea",2,2),(13,8,"chair"),(16,8,"chair"),(14,12,"box",3)],
     [(9,4,"partition",1,2),(12,10,"plant")],rug=0)
flat(CITY+"south_house_2f",BERRY,
     [(3,3,"case"),(4,3,"books",2),(6,3,"pc"),(7,3,"paper")],
     [(4,6,"bed",2,2),(7,6,"study",2),(6,10,"sofa",3),(3,12,"box",2),(10,9,"partition",1,3)],
     [(16,3,"tv",2),(18,3,"plant"),(12,6,"box",2),(14,7,"map",2),(17,10,"bed",2,2),
      (13,11,"bench",2),(15,12,"chest")],second=1)
flat(CITY+"southwest_house_1f",INDIGO,
     [(3,3,"sink",2),(5,3,"stove"),(6,3,"fridge"),(7,3,"case"),(3,5,"tea",2)],
     [(4,7,"sofa",2),(7,8,"pen",2),(5,10,"bench",3),(9,10,"bloom")],
     [(16,3,"chart",2),(18,3,"pc"),(12,5,"partition",2),(15,6,"study",2),
      (18,7,"books"),(14,9,"plant"),(15,11,"sofa",3),(13,12,"box",2)],rug=3)
flat(CITY+"southwest_house_2f",INDIGO,
     [(3,3,"case"),(4,3,"work",2),(6,3,"pc"),(7,3,"rolls")],
     [(3,6,"plant"),(5,6,"pen",3),(6,8,"tea",2),(4,11,"sofa",3),(9,11,"box",2)],
     [(15,3,"chart",2),(17,3,"tank",2),(14,6,"study",2),(12,8,"paper"),(17,9,"books"),
      (14,10,"bench",2),(17,12,"box",2)],rug=1,second=3)
flat(COAL+"east_house_1f",SPICE,
     [(3,3,"sink"),(4,3,"stove"),(5,3,"fridge"),(7,3,"hearth",2),(3,5,"stone",3)],
     [(5,7,"tea",2,2),(4,7,"chair"),(7,7,"chair"),(4,10,"sofa",3),(9,6,"plant")],
     [(16,3,"case"),(17,3,"books",2),(12,5,"partition",3),(16,6,"map",2),(18,8,"dummy"),
      (13,9,"pen",2),(12,12,"bench",2),(16,12,"box",2)],rug=2)
flat(COAL+"east_house_2f",SPICE,
     [(3,3,"gallery",2),(5,3,"books",2),(7,3,"lamp")],
     [(3,6,"basalt",2),(6,7,"study",2),(5,10,"bench",3),(3,12,"plant"),(10,7,"partition",1,3)],
     [(15,3,"vials"),(16,3,"pc"),(17,3,"press",2),(12,5,"sample",2),(15,7,"pen",2),
      (18,8,"case"),(13,10,"stone",2),(16,12,"bench",2),(12,12,"plant")])
flat(COAL+"north_house_1f",INDIGO,
     [(3,3,"books",2),(5,3,"tv",2),(8,3,"case"),(9,3,"pc")],
     [(3,6,"plant"),(5,6,"study",2),(8,7,"chair"),(4,9,"sofa",3),(6,11,"box",2)],
     [(16,3,"sink"),(17,3,"stove"),(18,3,"fridge"),(14,5,"herbs",3),
      (13,7,"tea",2),(17,7,"plant"),(14,10,"bench",3),(17,12,"case")],
     [(9,9,"partition",1,2)],rug=1)
flat(COAL+"north_house_2f",INDIGO,
     [(3,3,"instrument"),(4,3,"instrument"),(5,3,"tv",2),(7,3,"chest")],
     [(3,6,"plant"),(4,8,"sofa",3),(8,8,"paper"),(6,11,"box",2),(3,12,"case")],
     [(15,3,"crystals",2),(17,3,"stone",2),(12,6,"books",2),(16,6,"study",2),
      (14,8,"pen",2),(17,10,"plant"),(12,11,"bench",3),(18,12,"chest")],
     [(10,5,"partition",1,3)],rug=3,second=1)
flat(COAL+"northwest_house_1f",SPICE,
     [(3,3,"sink"),(4,3,"stove"),(5,3,"fridge"),(7,3,"stone",2),(3,5,"chest")],
     [(5,7,"tea",2),(3,9,"plant"),(5,10,"sofa",2),(9,9,"plant")],
     [(16,3,"hearth",2),(12,5,"partition",3),(16,6,"dummy"),(17,6,"dummy"),
      (12,8,"bench",2),(15,9,"map",2),(17,12,"box",2)],second=3)
flat(COAL+"northwest_house_2f",SPICE,
     [(3,3,"tv",2),(5,3,"pad"),(7,3,"books")],
     [(6,6,"tea",2),(3,8,"bed",2,2),(5,9,"lamp"),(6,11,"sofa",2),(3,12,"case")],
     [(15,3,"gallery",2),(17,3,"tank",2),(12,5,"plant"),(15,6,"study",2),(18,8,"case"),
      (13,9,"bench",3),(16,11,"box",2)],[(10,11,"berry",2)],second=1)

def doors(d,x,y,theme):
    u=x*16;v=y*16
    d.rectangle((u-7,v-12,u+22,v+15),fill=theme[1],outline=INK)
    d.rectangle((u-4,v-9,u+19,v+15),fill="#394054",outline=theme[3])
    for a in (u-2,u+8):
        d.rectangle((a,v-5,a+9,v+13),fill="#9cabb2",outline=INK)
        d.line((a+1,v-3,a+1,v+12),fill="#f5e8c6")
        d.line((a+4,v+7,a+7,v+4),fill="#bacfcb",width=2)
        d.line((a+1,v+13,a+8,v+13),fill="#627490")
    d.rectangle((u+4,v-11,u+11,v-6),fill="#6caa85",outline=INK)
    d.line((u+6,v-8,u+8,v-10,u+10,v-8),fill=PALE)
    d.rectangle((u+19,v+1,u+24,v+10),fill=theme[3],outline=INK)
    for j in (3,7):d.line((u+21,v+j,u+22,v+j),fill=INK,width=2)
    d.rectangle((u,v+15,u+15,v+17),fill=theme[1])
    for a in (u+2,u+9):d.line((a,v+16,a+4,v+16),fill=GOLD)


def hearthome(d,p):
    doors(d,18,2,SUITES[p.id[7:]].theme)
    # The play corner is on the west side of the family floor.
    if p.id.endswith("northeast_house_1f"):
        for x,y,col in [(55,145,"#7cbabb"),(91,147,"#f2bc4d"),(75,103,"#bb7650")]:
            d.rectangle((x,y,x+5,y+5),fill=col,outline=INK)
            d.line((x+1,y+1,x+4,y+1),fill=PALE)
        # Stacking rings and a toy train stay on the play mat.
        for i,hue in enumerate(("#639592","#eaac48","#c75258")):
            d.rounded_rectangle((86+i*2,117-i*4,102-i*2,121-i*4),2,fill=hue,outline=INK)
            d.line((90+i*2,118-i*4,93+i*2,118-i*4),fill=PALE)
        d.line((74,168,103,168),fill=INK,width=2)
        for k,hue in enumerate(("#4b93af","#d09843","#b8504a")):
            a=74+k*11
            d.rectangle((a,164,a+8,169),fill=hue,outline=INK)
            for x in (a+2,a+6):d.ellipse((x-1,169,x+1,171),fill=INK)
        d.rectangle((96,159,101,164),outline=INK,fill="#fcd890")
        d.line((102,164,102,161),fill=INK,width=2)


NE="hearthome_city_northeast_house_"
SE="hearthome_city_southeast_house_"
SUITES[NE+"1f"]=Room((1,3,20,12),BERRY,[
    (1,3,"bloom"),(2,3,"books",2),(4,3,"seals"),(6,3,"tv",2),(8,3,"pad"),
    (10,3,"partition",1,4),(11,3,"sink",2),(13,3,"stove"),(14,3,"fridge"),(15,3,"berry"),
    (20,3,"plant"),(1,5,"study",2),(5,5,"pen",2),(8,6,"box",2),(1,8,"books"),
    (8,9,"partition",1,2),(2,12,"sofa",3),(5,12,"bench",2),(7,12,"plant"),
    (13,5,"tea",2),(12,6,"chair"),(15,6,"chair"),(17,7,"partition",3),(20,7,"bloom"),
    (13,9,"pen",2),(18,9,"map",2),(16,11,"sofa",3),(20,12,"box"),(12,12,"bench",2)],
    [(2,6,7,11,1,SPICE),(12,8,15,11,3,GRAPE),(9,10,11,12,0)],
    ((4,2),(7,2),(11,2),(15,2)),(157,27),move={"SCHOOL_KID_M":(6,4)},exits=[(10,12,1)],after=hearthome)
SUITES[NE+"2f"]=Room((1,3,20,12),PINE,[
    (1,3,"case"),(2,3,"gallery",2),(5,3,"books",3),(9,3,"herbs"),(10,3,"sink"),
    (11,3,"stove",2),(13,3,"fridge"),(15,3,"chest"),(20,3,"bloom"),
    (1,5,"plant"),(4,5,"tea",2),(8,5,"tv",2),(10,5,"chest"),(13,5,"tea",2),
    (1,8,"sofa",3),(5,7,"partition",1,2),(6,9,"plant"),
    (9,8,"tea",2,2),(8,11,"sofa",4),(14,8,"partition",1,4),(15,8,"books",2),
    (17,7,"bed",2,2),(19,8,"lamp"),(16,10,"chair"),(18,11,"study",2),
    (1,12,"box",3),(5,11,"bench",2),(13,12,"bloom"),(20,12,"case")],
    [(2,5,5,8,0),(7,7,12,11,1,BERRY),(16,9,19,11,2,INDIGO)],
    ((2,3),(6,2),(10,3),(14,2)),(138,30),after=hearthome)
SUITES[SE+"1f"]=Room((1,3,20,12),GRAPE,[
    (1,3,"case",2),(3,3,"seals",2),(5,3,"press",2),(7,3,"rolls"),(9,3,"plant"),
    (11,3,"tv",2),(13,3,"pad"),(14,3,"books",2),(20,3,"plant"),
    (2,5,"paper",2),(6,6,"study",2),(8,6,"bloom"),(1,8,"box",2),
    (7,9,"partition",1,3),(3,9,"tea",3),(2,11,"chair"),(5,11,"sofa",2),
    (11,5,"box",3),(16,6,"partition",1,2),(18,5,"blooms",3),(18,8,"berry",2),
    (13,9,"map",2),(15,11,"sofa",3),(20,10,"bloom"),(19,12,"box",2),(12,12,"plant")],
    [(3,7,6,11,3),(11,7,15,10,1,INDIGO),(9,10,11,12,0)],
    ((1,3),(6,2),(11,2),(14,2)),(152,30),exits=[(10,12,1)],after=hearthome)
SUITES[SE+"2f"]=Room((1,3,20,12),GRAPE,[
    (1,3,"bloom"),(2,3,"case",2),(4,3,"books",2),(6,3,"partition",1,3),
    (7,3,"seals",2),(9,3,"tv",2),(11,3,"pad"),(13,3,"rolls"),(15,3,"gallery",2),
    (20,3,"plant"),(2,5,"bed",2,2),(4,5,"lamp"),(1,8,"box",2),(4,8,"sofa",2),
    (6,8,"partition",1,2),(8,6,"study",2),(12,6,"paper"),(14,6,"bloom"),
    (16,6,"berry",2),(18,6,"tea",2),(16,8,"partition",4),
    (8,10,"plant"),(9,10,"sofa",4),(13,10,"plant"),(15,10,"chest"),
    (17,11,"sink"),(18,11,"stove"),(19,11,"fridge"),(20,11,"herbs"),(1,12,"books",2),(4,12,"bench",2)],
    [(7,5,13,10,3),(2,7,5,9,0,PINE),(16,5,19,7,1,SPICE)],
    ((2,3),(8,2),(11,2),(15,2)),(111,30),after=hearthome)
residences(SUITES)


LIFTS={
    NE+"elevator":(BERRY,["亲子活动室","长者起居室"]),
    SE+"elevator":(GRAPE,["会客厅","起居室"]),
    "jubilife_tv_elevator":(INDIGO,["接待大厅","摄影棚与画廊","排行榜","办公层"]),
    "resort_area_ribbon_syndicate_elevator":(GRAPE,["奖章柜台","护理室"]),
    "veilstone_store_elevator":(CREAM,["旅行用品","训练用品","招式学习器","装饰用品","休息区","食品与树果"]),
    "vista_lighthouse_elevator":(ICE,["滨海市","观景台"]),
}


def cab(key,doc):
    layout(doc,[(1,3,5,6)],[(1,5),(5,3)],spawn=(3,5))
    _,titles=LIFTS[key[7:]]
    assert len(titles)==len(doc["lift_stops"])
    for i,stop in enumerate(doc["lift_stops"]):
        number=stop["map"].split("_")[-1].upper()
        if number in ("SUNYSHORE","LIGHTHOUSE"):stop["lift_label"]=titles[i]
        else:stop["lift_label"]=number+"　"+titles[i]
    doc["panel_address"]=[1,5]


@hall(" ".join(LIFTS),survey=cab)
def cabin(p):
    theme,stops=LIFTS[p.id[7:]]
    indoor(p,box=(0,9,112,126))
    aisle(p,[(3,5),(2,5),(2,4),(4,4),(4,6),(3,6)])
    def paint(pic):
        d=trim_room(pic,1,3,5,6,theme,floor="quay")
        d.rectangle((17,20,94,42),fill=theme[3],outline=INK)
        d.rectangle((29,21,82,39),fill=theme[1],outline=INK)
        a=56-4*len(stops)
        for i in range(len(stops)):
            u=a+i*8
            d.rectangle((u,27,u+5,33),fill=GOLD,outline=INK)
            d.line((u+1,28,u+3,28),fill=PALE)
        for x in (16,91):
            d.rectangle((x,47,x+4,111),fill="#afaba0",outline=INK)
            d.line((x+2,48,x+2,109),fill=PALE)
        d.rectangle((15,69,31,95),fill="#626a82",outline=INK)
        d.rectangle((17,71,29,80),fill="#2c414e",outline=INK)
        d.line((20,77,23,74,26,77),fill="#92ebac",width=2)
        for u in (18,24):
            for v in (82,88):d.rectangle((u,v,u+4,v+4),fill=PALE if v==82 else GOLD,outline=INK)
        carpet(d,(2,4,4,6),theme,1)
        leaf(d,5,3,1)
        doormat(d,3,6,1,theme)
    p.depth.append(paint)


def tower(key,doc):
    # South-facing lift has a central shaft. Preserve the actor's turn
    # around the east side of the shaft and the exit at the foot.
    layout(doc,[(1,3,11,11)],
           [(1,3,3,3),(6,3),(10,3,11,3),(4,6,8,9),(1,6),(11,6),(1,11,3,11),(9,11,11,11)],
           spawn=(6,10))


@hall("lighthouse",survey=tower)
def lookout(p):
    indoor(p,box=(0,9,208,205))
    aisle(p,[(6,10),(3,10),(2,6),(5,4),(6,5),(9,4),(9,10),(6,10)],
            [(6,10),(11,10),(10,5),(7,4)])
    def paint(pic):
        d=trim_room(pic,1,3,11,11,ICE)
        # Long glass panels look onto the sea. A pair of eyepieces
        # at (6,3) is the sole working telescope.
        d.rectangle((16,19,191,42),fill="#91c8dc",outline=INK)
        d.line((18,28,190,28),fill="#ffeac7",width=2)
        d.rectangle((17,30,190,41),fill="#5498b4")
        for i in range(28):
            x=18+speckle(i,0)%166;y=31+speckle(i,2)%9
            d.line((x,y,x+3,y),fill="#abd9dd")
        for a in range(17,192,22):
            d.rectangle((a,17,a+3,43),fill=ICE[3],outline=INK)
            d.line((a+5,26,a+11,20),fill="#ddf2ec",width=2)
        for x in (1,11):leaf(d,x,6,1)
        from .habitation import sofa,console
        sofa(d,1,11,3,INDIGO);sofa(d,9,11,3,INDIGO)
        console(d,1,3,3,"chart");console(d,10,3,2,"work")
        d.ellipse((97,56,111,63),fill="#687890",outline=INK)
        d.line((104,58,104,43),fill=INK,width=5)
        d.line((104,58,104,43),fill="#c1c7bf",width=2)
        for u in (96,104):
            d.rounded_rectangle((u,40,u+7,53),2,fill="#707c8a",outline=INK)
            d.ellipse((u,47,u+7,54),fill="#4f93a6",outline=INK,width=2)
            d.line((u+2,50,u+4,49),fill=PALE)
        d.rectangle((64,90,143,159),fill=ICE[1],outline=INK)
        d.rectangle((67,92,140,136),fill="#7b979f",outline=INK)
        for x in range(72,140,10):d.line((x,94,x,135),fill="#afc0bc",width=2)
        d.rectangle((63,127,144,136),fill="#635666",outline=INK)
        d.line((65,129,142,129),fill=GOLD,width=2)
        for u in (74,122):
            d.rectangle((u,139,u+10,150),fill="#4d637b",outline=INK)
            d.line((u+2,141,u+7,141),fill=PALE,width=2)
            d.line((u+2,144,u+7,144),fill=ICE[3])
        doors(d,6,9,INDIGO)
        carpet(d,(5,10,7,11),INDIGO,0)
    p.depth.append(paint)
