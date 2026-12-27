"""Workshops, homes and roadside shelters in Sinnoh.
Keep mailboxes and doors outside. Indoors lay out the furniture around
the inhabitants, their work, and the visitors who need to speak to them.
"""
from .domestic import (Room,residences,INDIGO,PINE,SPICE,GRAPE,BERRY,ICE,CREAM,INK,
                       GOLD,PALE,clock,light,pins,book,open_book,wood,bank,leaf)
from .habitation import register

ROOMS={}


def home(key,theme,items,rug,*,wall=((2,2),(6,2)),time=None,door=4,move=None,
         boards=(),extra=None,desks=(),fixtures=(),box=(1,3,9,8),spawn=None):
    def finish(d,p):
        for x,y,w in boards:pins(d,x,y,w)
        for l,t,r,b in desks:register(d,l,t,r-l+1,"register",theme)
        if extra:extra(d,p)
    if key in ROOMS:raise KeyError(key)
    ROOMS[key]=Room(box,theme,items,[rug] if rug else [],wall,time,move or {},
                    spawn=spawn or (),exits=[(door,8,1)],desks=list(desks),fixtures=list(fixtures),after=finish)


def berth(d,p):
    # A pond yacht under the window. The child can be addressed from
    # the aisle as well as from the foot of the bed.
    x=42;y=48
    d.polygon([(x-9,y+2),(x+10,y+2),(x+6,y+7),(x-5,y+7)],fill="#b05842",outline=INK)
    d.line((x-7,y+3,x+7,y+3),fill=GOLD)
    d.line((x,y-12,x,y+1),fill=INK,width=2)
    d.polygon([(x+1,y-11),(x+8,y),(x+1,y)],fill=PALE,outline="#735560")
    d.polygon([(x-2,y-8),(x-8,y),(x-2,y)],fill="#9ed4da",outline=INK)
    d.line((x+1,y-12,x+5,y-11),fill="#c04840",width=2)
    # Life ring on the bulkhead.
    d.ellipse((53,22,66,35),fill="#dc5b49",outline=INK)
    for a,b in [(55,25),(64,25),(55,32),(64,32)]:
        d.rectangle((a-1,b-1,a+1,b+1),fill=PALE)
    d.ellipse((57,26,62,31),fill="#e0b073",outline=INK)


def mill(d,p):
    # The sample shelf, pit helmet and coal bin mark the mine household.
    for x in (20,36):
        d.polygon([(x-1,93),(x+6,86),(x+11,91),(x+7,93),(x+1,95)],fill="#a1a5b2",outline=INK)
    for x in (71,85):
        d.ellipse((x-5,43,x+6,53),fill="#eb9b34",outline=INK)
        d.rectangle((x-6,50,x+7,53),fill="#e5a242",outline=INK)
        d.line((x-3,46,x-1,44,x+2,44),fill=PALE)
        d.ellipse((x+1,46,x+5,50),fill="#ffe389",outline=INK)


def village(d,p):
    # Small wares between the till and the price list.
    for x,hue in ((37,"#cf5343"),(48,"#58a9a4"),(59,"#71689d")):
        d.rounded_rectangle((x-4,80,x+4,88),3,fill=PALE,outline=INK)
        d.pieslice((x-4,80,x+4,88),180,360,fill=hue,outline=INK)
        d.line((x-4,84,x+4,84),fill=INK)
        d.point((x,84),fill=PALE)


def petals(d,p):
    # A wreath of pressed flowers embroidered into the oval carpet.
    for x,y in [(71,107),(89,109),(74,76),(85,80),(95,98),(61,93)]:
        d.line((x-4,y,x+1,y+2,x+4,y-2),fill="#62936e",width=2)
        d.line((x-2,y-1,x+2,y-1),fill="#ffdcf1",width=2)
        d.line((x,y-3,x,y+1),fill="#ffc2d0",width=2)
        d.point((x,y-1),fill=GOLD)


# Canalave. The hotel retains the wake-up cell immediately next to the
# berth. The sick child's bed is adjacent to his speaking position.
home("canalave_city_harbor_inn",INDIGO,[
    (1,3,"case",2),(3,3,"lamp"),(5,3,"books",2),(8,3,"bed",2,2),(9,5,"lamp"),
    (1,6,"chest",2),(2,8,"sofa",2),(6,7,"study",2),(9,8,"plant")],
    (3,4,6,6,1),wall=((3,2),(7,2)),time=(24,30),spawn=(3,7))
home("canalave_city_sailor_eldritch_house",INDIGO,[
    (1,3,"tray",3),(5,3,"books"),(6,3,"herbs"),(7,3,"sink"),(8,3,"stove",2),
    (6,5,"bed",2,2),(8,6,"lamp"),(1,6,"tea",2),(1,8,"sofa",2),(8,8,"plant")],
    (4,4,7,7,1),wall=((1,2),(6,2)),time=(77,29),move={"SAILOR_ELDRITCH":(4,5)},extra=berth,
    fixtures=[(2,3,("小帆船","船底刻着一行歪歪扭扭的小字。等我长大，也要跟爸爸一起出海！"))])
home("canalave_city_east_house",SPICE,[
    (1,3,"books",3),(4,3,"press",2),(6,3,"pc"),(9,3,"plant"),
    (1,5,"study",2),(6,5,"paper",2),(9,6,"case"),(1,8,"chair"),(6,8,"bench",3)],
    (2,4,5,7,2),wall=((4,2),(7,2)),fixtures=[(4,3,"一张写满招式的纸，最下面有一行被仔细地划掉了。")])
home("canalave_city_southeast_house",CREAM,[
    (1,3,"bloom"),(2,3,"sofa",2),(5,3,"gallery",2),(8,3,"case",2),
    (2,5,"tea",2),(6,6,"map",2),(1,8,"box",2),(9,8,"books")],
    (5,5,8,7,3,INDIGO),wall=((2,3),(7,2)))
home("canalave_city_west_house",INDIGO,[
    (1,3,"case"),(3,3,"chart",3),(6,3,"pc"),(8,3,"press",2),
    (1,6,"study",2),(6,7,"sofa",3),(9,7,"bloom"),(2,8,"plant")],
    (2,4,6,6,1),wall=((1,2),(6,2)),fixtures=[(8,3,"今天的版面留了一半给运河。标题还没想好。")])

# Celestic. The elder's home keeps its hanging scroll and the physical
# book. Its table is below the book's feet, not another overlapping NPC.
def scroll(d,p):
    a=128;t=41
    d.rectangle((a,t,a+15,t+21),fill="#f6e6ae",outline=INK)
    for v in (t,t+20):
        d.line((a-2,v,a+17,v),fill=INK,width=3)
        d.line((a-1,v,a+16,v),fill=GOLD)
    d.polygon([(a+2,t+15),(a+6,t+7),(a+9,t+11),(a+11,t+9),(a+14,t+15)],fill="#657a72")
    d.ellipse((a+9,t+4,a+11,t+6),fill="#c26050")


home("celestic_town_north_house",SPICE,[
    (1,4,"books",2),(4,4,"rolls",2),(6,4,"books"),(9,4,"paper",2),
    (1,6,"lamp"),(7,6,"study",2),(1,8,"sofa",2),(9,8,"bloom")],
    (3,5,6,7,1,BERRY),box=(1,4,10,8),door=5,wall=((2,2),(5,2)),extra=scroll)
home("celestic_town_northeast_house",PINE,[
    (1,3,"chest",2),(3,3,"gallery",2),(7,3,"books",2),(9,3,"plant"),
    (2,6,"tea",2),(6,5,"rolls",2),(2,8,"bench"),(7,8,"sofa",2)],
    (4,5,7,7,3),time=(89,30))
home("celestic_town_northwest_house",SPICE,[
    (1,3,"wares",3),(4,3,"herbs",2),(7,3,"rolls",2),(9,3,"bloom"),
    (8,5,"wares",2),(1,8,"plant"),(6,8,"sofa",2)],
    (2,6,4,7,1),wall=((3,2),(7,2)),desks=[(1,5,4,5)],extra=village)
home("celestic_town_southwest_house",BERRY,[
    (1,3,"plant"),(2,3,"tv",2),(5,3,"case",2),(8,3,"dummy"),(9,3,"dummy"),
    (1,6,"tea",2),(7,5,"pen",2),(1,8,"bench",2),(8,8,"box",2)],
    (3,4,6,7,3),wall=((1,2),(4,2),(7,2)))

# Eterna workshops, the herb drawers and the Underground supply bench.
home("eterna_city_east_house",PINE,[
    (1,3,"herbs",2),(3,3,"stove"),(4,3,"sink"),(5,3,"fridge"),(7,3,"tv",2),
    (5,5,"tea",2,2),(1,7,"sofa",2),(8,8,"box",2)],
    (4,4,7,7,1,SPICE),time=(101,31))
home("eterna_city_herb_shop",PINE,[
    (1,3,"herbs",2),(3,3,"rolls",2),(5,3,"herbs"),(7,3,"wares",2),(9,3,"plant"),
    (8,6,"herbs",2),(1,8,"box",2),(6,8,"sofa",2),(9,8,"bloom")],
    (2,6,4,7,1),desks=[(1,5,4,5)],wall=((2,3),(6,3)))
home("eterna_city_south_house",PINE,[
    (1,3,"books",3),(4,3,"pc"),(5,3,"press",2),(8,3,"sample",2),
    (2,5,"study",2),(7,6,"pen",2),(1,8,"bloom"),(6,8,"sofa",3)],
    (3,4,6,6,2),wall=((3,2),(7,2)),time=(96,31))
home("eterna_city_underground_man_house",SPICE,[
    (1,3,"stone",2),(3,3,"crystals"),(6,3,"chart",2),(8,3,"shards",2),
    (1,5,"pc"),(4,5,"map",2),(8,5,"chest",2),(1,8,"bench",2),(6,8,"basalt")],
    (3,4,6,6,1),wall=((2,2),(7,2)),boards=[(5,2,1)])


# The northern docks, Floaroma's small gardens and the coastal atelier.
home("fight_area_middle_house",BERRY,[
    (1,3,"case"),(2,3,"pen",2),(4,3,"tv",2),(7,3,"books",2),(9,3,"dummy"),
    (1,6,"study",2),(7,5,"map",2),(1,8,"plant"),(6,8,"sofa",3)],
    (3,4,6,7,3),time=(100,30))
home("fight_area_south_house",SPICE,[
    (1,3,"case"),(2,3,"stove",2),(4,3,"sink"),(5,3,"fridge"),(7,3,"wares",2),(9,3,"bloom"),
    (3,5,"tea",2),(7,7,"stone",2),(1,8,"sofa",2),(9,8,"plant")],
    (2,4,5,6,1,BERRY),wall=((1,2),(6,2)),time=(65,31))
home("floaroma_meadow_house",PINE,[
    (1,3,"blooms",2),(3,3,"herbs"),(6,3,"honey",2),(8,3,"blooms",2),
    (1,5,"chest"),(4,5,"honey",2),(8,6,"sofa",2),(1,8,"box",2),(9,8,"bloom")],
    (3,4,6,6,1,SPICE),wall=((2,2),(6,3)),fixtures=[(5,5,"罐口封得严严实实。瓶身写着“别一次全倒在树上”。")])
home("floaroma_town_middle_house",GRAPE,[
    (1,3,"bloom"),(4,3,"gallery",2),(7,3,"books"),(8,3,"blooms",2),
    (1,5,"bed",2,2),(6,5,"tea",2),(9,8,"bloom"),(6,8,"sofa",3),(1,8,"box",2)],
    (3,4,7,7,3),wall=((2,2),(6,2)),move={"TWIN":(3,5),"CLEFAIRY":(4,5)},extra=petals)
home("floaroma_town_southeast_house",PINE,[
    (1,3,"sink",2),(3,3,"stove"),(4,3,"herbs",2),(7,3,"tv",2),(9,3,"plant"),
    (2,5,"tea",2,2),(5,6,"bloom"),(1,8,"box",2),(7,8,"bench",2)],
    (1,4,4,7,1,BERRY),wall=((1,3),(5,2)),time=(135,30))


def footprints(d,p):
    for i in range(4):
        a=87+(-3 if i%2 else 4);b=60+6*i
        d.ellipse((a-2,b,a+2,b+3),fill=PALE)
        for x in (-3,0,3):d.point((a+x,b-2+abs(x)//2),fill=PALE)


home("footstep_house",INDIGO,[
    (1,3,"books",2),(3,3,"rolls"),(6,3,"pen",2),(8,3,"chart",2),
    (1,5,"study",2),(7,6,"paper",2),(1,8,"plant"),(6,8,"sofa",3)],
    (4,3,6,7,0),wall=((1,2),(4,2),(7,2)),extra=footprints,fixtures=[(7,6,"白纸上排着一串小脚印。靠近门的印子最深。")])
home("hearthome_city_northwest_house",GRAPE,[
    (1,3,"books"),(2,3,"press",2),(4,3,"pc"),(5,3,"work",2),(7,3,"pc"),(9,3,"bloom"),
    (1,5,"tea",2),(7,5,"study",2),(1,8,"sofa",3),(8,8,"box",2)],
    (3,4,6,7,2),door=5,time=(134,31),fixtures=[(4,3,"桌面上开着一张设计图。每一个小方格都画着不同的伙伴。")])
home("iron_island_house",SPICE,[
    (1,3,"basalt",2),(3,3,"chest",2),(5,3,"chart",2),(8,3,"hearth",2),
    (1,5,"bed",2,2),(7,6,"map",2),(1,8,"stone"),(6,8,"sofa",2)],
    (3,4,6,6,1,INDIGO),wall=((2,2),(5,2)),time=(113,30))
home("oreburgh_city_middle_house",SPICE,[
    (1,3,"case"),(2,3,"crystals",2),(4,3,"tray",2),(7,3,"hearth",2),
    (1,6,"basalt",2),(6,5,"study",2),(9,7,"books"),(1,8,"sofa",2),(7,8,"plant")],
    (3,4,6,7,1,INDIGO),wall=((2,2),(5,2)),extra=mill,move={"HIKER":(2,5)},
    fixtures=[(5,3,("安全帽","帽沿沾了煤灰，头灯还亮着。"))])
home("oreburgh_city_south_house",INDIGO,[
    (1,3,"books",2),(3,3,"map",2),(6,3,"stone",2),(8,3,"basalt",2),
    (2,5,"pen",2),(8,6,"bed",2,2),(1,8,"bench",2),(6,8,"case")],
    (3,4,6,6,2),time=(89,30),wall=((1,3),(6,2)))
home("oreburgh_city_west_house",BERRY,[
    (1,3,"sink"),(2,3,"stove"),(3,3,"fridge"),(5,3,"tv",2),(7,3,"pad"),(9,3,"books"),
    (1,5,"sofa",2),(3,6,"tea",2),(1,8,"plant"),(6,8,"box",3)],
    (5,4,8,7,3),wall=((2,2),(5,2)),time=(132,30))

# Pastoria. Tank, scales and rain gear give the wetland houses their
# character without switching the floor under their dining tables.
home("pastoria_city_east_house",PINE,[
    (1,3,"tank",2),(3,3,"books",2),(6,3,"crystals"),(7,3,"rolls",2),(9,3,"plant"),
    (1,5,"sofa",2),(1,4,"plant"),(7,5,"study",2),(1,8,"box",2),(6,8,"bench",2),(9,8,"bloom")],
    (4,5,7,7,1,INDIGO),time=(87,30),fixtures=[(6,3,"光滑的鳞片在窗边泛着虹色的光。")])
home("pastoria_city_middle_house",PINE,[
    (1,3,"herbs"),(2,3,"gallery",2),(4,3,"tank",2),(8,3,"case",2),
    (2,5,"tea",2),(8,6,"plant"),(1,8,"box",2),(6,8,"sofa",3)],
    (3,4,6,7,0),wall=((2,2),(7,2)),time=(95,30))
home("pastoria_city_north_house",ICE,[
    (1,3,"tank",2),(3,3,"vials",2),(5,3,"pc"),(6,3,"press",2),(9,3,"plant"),
    (1,6,"sample",2),(7,6,"pen",2),(1,8,"bench",2),(9,8,"books")],
    (3,4,6,7,2,PINE),wall=((2,2),(7,2)))
home("pastoria_city_northeast_house",INDIGO,[
    (1,3,"bloom"),(4,3,"tv",2),(6,3,"pad"),(8,3,"dummy"),(9,3,"dummy"),
    (1,5,"books"),(2,6,"tea",2),(6,8,"bench",3),(1,8,"plant")],
    (4,4,8,7,3),wall=((2,2),(5,2)),time=(116,31))
home("pastoria_city_southwest_house",GRAPE,[
    (1,3,"sink"),(2,3,"stove"),(3,3,"herbs",2),(5,3,"berry",2),(8,3,"gallery",2),
    (1,5,"tea",2),(6,5,"berry",2),(9,6,"sofa"),(1,8,"sofa",3),(8,8,"box",2)],
    (4,4,7,7,1),wall=((1,3),(6,3)))
home("resort_area_house",CREAM,[
    (1,3,"bloom"),(2,3,"gallery",2),(4,3,"crystals",3),(7,3,"seals",2),(9,3,"books"),
    (1,6,"study",2),(6,6,"tea",2),(9,8,"plant"),(2,8,"bench",2),(6,8,"sofa")],
    (4,5,7,7,2,PINE),wall=((1,2),(5,3)))



# Road shelters and live workshops. The left side of the bed on Route
# 216 receives input on both native triggers. The display on Route 228
# has four separately readable categories.
home("route_205_house",PINE,[
    (1,3,"stove"),(2,3,"sink"),(3,3,"paper"),(5,3,"tv",2),(8,3,"bed",2,2),
    (2,6,"tea",2),(9,6,"lamp"),(1,8,"box",2),(6,8,"sofa",3)],
    (4,4,7,7,2),time=(62,31),fixtures=[(3,3,"旅人留下的留言簿上，满是对屋主的感谢。")])
home("route_208_house",PINE,[
    (1,3,"bloom"),(2,3,"herbs",2),(4,3,"sink"),(6,3,"rolls"),(7,3,"berry",3),
    (1,5,"books",2),(6,6,"berry",2),(1,8,"box",2),(8,8,"bloom")],
    (3,4,5,7,1,SPICE),wall=((1,2),(5,2)),time=(127,29))
home("route_210_grandma_wilma_house",SPICE,[
    (1,3,"books",2),(3,3,"rolls"),(5,3,"stone"),(6,3,"crystals"),(8,3,"hearth",2),
    (1,6,"tea",2),(7,6,"dummy"),(9,6,"dummy"),(1,8,"plant"),(6,8,"bench",2)],
    (3,4,6,7,3,BERRY),wall=((3,2),(6,2)))
home("route_212_house",INDIGO,[
    (1,4,"paper"),(1,3,"books",2),(5,3,"shards",2),(7,3,"work",2),(9,3,"plant"),
    (1,6,"sofa",2),(7,5,"crystals",2),(6,8,"bench",2),(8,8,"box",2)],
    (3,5,6,7,1),wall=((1,2),(7,2)),boards=[(4,2,1)])
home("route_216_house",SPICE,[
    (1,3,"hearth",2),(3,3,"case"),(5,3,"sink"),(6,3,"stove"),(8,3,"chest",2),
    (1,6,"sofa",2),(4,6,"tea",2),(8,6,"bed",2,2),(9,5,"lamp"),(2,8,"plant")],
    (3,4,6,6,1,BERRY),wall=((4,2),(7,2)))
home("route_217_northeast_house",INDIGO,[
    (1,3,"case"),(2,3,"rolls"),(4,3,"gallery",2),(7,3,"books",2),(9,3,"lamp"),
    (1,5,"bed",2,2),(6,6,"tea",2),(8,8,"bench",2)],
    (3,4,6,7,2),wall=((3,2),(7,2)),fixtures=[(9,3,"灯芯已经冰凉，灯罩上却一点灰也没有。")])
home("route_217_west_house",SPICE,[
    (1,3,"hearth",2),(3,3,"lamp"),(5,3,"crystals",2),(8,3,"case",2),
    (1,6,"map",2),(7,6,"bed",2,2),(9,6,"chest"),(2,8,"sofa",2)],
    (3,4,6,6,1,BERRY),wall=((4,2),(7,2)),time=(115,30))
home("route_221_house",INDIGO,[
    (1,3,"books",2),(5,3,"pc"),(6,3,"press",2),(9,3,"plant"),(1,6,"study",2),
    (6,5,"pen",2),(9,6,"case"),(1,8,"bloom"),(6,8,"sofa",3)],
    (3,4,6,7,3),wall=((2,2),(7,2)),boards=[(4,2,1)])
home("route_222_east_house",INDIGO,[
    (1,3,"tank",3),(4,3,"catch",2),(6,3,"chart",2),(9,3,"case"),
    (1,6,"catch",2),(6,6,"pen",3),(1,8,"bench",2),(9,8,"plant")],
    (3,4,6,6,1),time=(135,31),fixtures=[(7,6,"刻度尺比桌面还长，旁边摆着一张铁炮鱼的拓印。")])
home("route_222_west_house",SPICE,[
    (1,3,"books",2),(3,3,"seals"),(5,3,"tv",2),(7,3,"pad"),(9,3,"plant"),
    (1,6,"tea",2),(1,7,"tea"),(6,6,"berry",2),(1,8,"bench",2),(8,8,"sofa",2)],
    (3,4,6,7,3),wall=((2,2),(6,2)))
home("route_225_house",ICE,[
    (1,3,"tank",2),(3,3,"sink",2),(5,3,"fridge"),(7,3,"bed",2,2),(9,3,"lamp"),
    (1,5,"tea",2),(7,6,"pen",2),(1,8,"box",2),(6,8,"sofa",2)],
    (3,5,6,7,1),time=(101,30))
home("route_226_house",PINE,[
    (1,3,"books",2),(5,3,"chart",2),(7,3,"pc"),(8,3,"tank",2),
    (1,6,"study",2),(6,5,"map",2),(1,8,"plant"),(6,8,"sofa",3)],
    (3,4,7,6,1,INDIGO),wall=((1,2),(7,2)),boards=[(4,2,1)])
home("route_227_house",SPICE,[
    (1,3,"stove",2),(3,3,"sink"),(6,3,"basalt"),(8,3,"hearth",2),
    (2,6,"tea",2),(7,6,"bed",2,2),(9,6,"lamp"),(1,8,"bench",2),(4,3,"plant")],
    (4,4,6,7,1,BERRY),wall=((2,2),(5,2)))
home("route_228_north_house",BERRY,[
    (1,3,"books",2),(5,3,"rolls",2),(8,3,"dummy"),(9,3,"dummy"),
    (1,6,"study",2),(7,6,"stone",2),(1,8,"plant"),(6,8,"sofa",3)],
    (3,4,6,7,3),wall=((1,2),(6,2)),boards=[(4,2,1)])
home("route_228_south_house",SPICE,[
    (1,3,"lamp"),(3,3,"study",2),(5,3,"books",2),(7,3,"rolls"),(8,3,"bloom"),
    (7,5,"books",2),(1,7,"books",2),(9,7,"books"),(5,8,"bench",2)],
    (3,4,6,7,2,INDIGO),wall=((2,2),(6,2)),time=(134,31))



# Sandgem and Snowpoint. Warm rest space next to the counter, fairly
# priced teaching boards and the two opposite seats at the trade table.
home("sandgem_town_house",INDIGO,[
    (1,3,"tank",2),(3,3,"herbs"),(4,3,"sink"),(6,3,"rolls"),(7,3,"gallery",2),(9,3,"bloom"),
    (2,5,"tea",2),(7,6,"box",2),(1,8,"bench",2),(6,8,"sofa",2)],
    (4,4,6,7,1),wall=((1,2),(4,2),(7,2)))
home("snowpoint_city_east_house",SPICE,[
    (1,3,"books",2),(5,3,"shards",2),(8,3,"hearth",2),
    (1,6,"sofa",2),(7,5,"study",2),(8,7,"case"),(1,8,"plant")],
    (3,4,6,7,3,INDIGO),wall=((1,2),(6,2)),boards=[(4,2,1)])
home("snowpoint_city_west_house",INDIGO,[
    (1,3,"hearth",2),(3,3,"lamp"),(5,3,"tv",2),(7,3,"pad"),(9,3,"books"),
    (2,5,"tea",2),(6,5,"pen",2),(1,8,"bench",2),(7,8,"sofa",2)],
    (4,4,7,7,1,BERRY),wall=((3,2),(7,2)))

# Solaceon's press faces the PC. The print, edit and reading areas are
# separate and leave both sides of the desk accessible.
home("solaceon_town_east_house",GRAPE,[
    (1,3,"case"),(2,3,"seals",2),(5,3,"seals"),(6,3,"rolls"),(8,3,"plant"),
    (2,6,"paper",2),(7,5,"study",2),(1,8,"bloom"),(6,8,"sofa",3)],
    (3,4,6,7,1),time=(65,30))
home("solaceon_town_north_house",PINE,[
    (1,3,"bloom"),(2,3,"sink"),(3,3,"stove"),(4,3,"berry"),(6,3,"books",2),(8,3,"case",2),
    (2,5,"tea",2,2),(7,5,"herbs",2),(1,8,"bench",2),(6,8,"box",2)],
    (1,4,4,7,1,SPICE),wall=((1,2),(4,2),(7,2)))
home("solaceon_town_northeast_house",SPICE,[
    (1,3,"case",2),(4,3,"chest"),(5,3,"gallery",2),(7,3,"herbs",2),(9,3,"plant"),
    (1,5,"tea",2),(5,6,"berry",2),(1,8,"box",2),(7,8,"sofa",3)],
    (3,4,6,7,3,PINE),time=(94,30))
home("solaceon_town_pokemon_news_press",INDIGO,[
    (1,3,"pc"),(2,3,"press",2),(6,3,"rolls"),(7,3,"chart",2),(9,3,"books"),
    (4,4,"paper"),(7,6,"study",2),(1,7,"books",2),(6,8,"bench",3)],
    (3,5,6,7,1),wall=((1,2),(4,2)),time=(122,30),
    fixtures=[(4,4,"明天的头条还空着。编辑在旁边画了一个大大的问号。")])

# Sunyshore. The lookout's narrow deck is for observing the sea. In the
# fan's house the children watch the stage from two flanks.
home("sunyshore_city_east_house",ICE,[
    (1,3,"sample",2),(3,3,"vials"),(4,3,"pc"),(5,3,"press",2),(8,3,"chart",2),
    (1,6,"study",2),(7,5,"paper",2),(1,8,"plant"),(6,8,"bench",3)],
    (3,4,6,7,3),wall=((1,2),(6,2)),time=(71,31))
home("sunyshore_city_northeast_house",GRAPE,[
    (1,3,"books",2),(3,3,"seals",2),(6,3,"gallery",2),(9,3,"bloom"),
    (2,6,"study",2),(7,5,"tea",2),(1,8,"box",2),(6,8,"sofa",3)],
    (4,4,7,7,1),time=(88,30),wall=((2,2),(6,3)),
    fixtures=[(2,6,"盒盖上绣着七种颜色的丝带。")])
home("sunyshore_city_northwest_house",PINE,[
    (1,3,"chart",2),(3,3,"sink"),(4,3,"stove"),(6,3,"tv",2),(8,3,"case",2),
    (1,6,"tea",2),(7,6,"sofa",3),(1,8,"box",2),(9,8,"bloom")],
    (4,4,7,7,1,INDIGO),time=(90,31))
home("sunyshore_city_west_house",BERRY,[
    (1,3,"books"),(2,3,"tv",2),(7,3,"gallery",2),(9,3,"plant"),
    (1,5,"seals"),(1,8,"bench",2),(5,8,"sofa",2)],
    (3,4,7,7,3),wall=((1,2),(4,3),(8,2)))

home("survival_area_north_house",BERRY,[
    (1,3,"books",2),(1,4,"paper"),(5,3,"shards",2),(7,3,"stone",2),(9,3,"plant"),
    (2,6,"study",2),(7,6,"rolls",2),(1,8,"box",2),(6,8,"bench",2)],
    (4,4,7,6,2),wall=((1,2),(7,2)),boards=[(4,2,1)])
home("survival_area_south_house",SPICE,[
    (1,3,"dummy"),(2,3,"dummy"),(4,3,"gallery",2),(7,3,"case"),(8,3,"hearth",2),
    (6,5,"pen",2),(1,7,"bench",2),(9,7,"stone"),(6,8,"sofa",2)],
    (2,4,5,7,3,BERRY),wall=((2,2),(5,2)))

# Two starting-village neighbours. Keep the musician's speaker and
# instrument by one window, the other family by the table.
home("twinleaf_town_northeast_house",INDIGO,[
    (1,3,"books",2),(3,3,"tv",2),(5,3,"pad"),(7,3,"case"),(8,3,"instrument"),(9,3,"instrument"),
    (1,6,"tea",2),(3,7,"chair"),(6,6,"paper"),(1,8,"plant"),(7,8,"sofa",3)],
    (3,4,7,7,1),wall=((2,2),(5,2)),time=(132,30),
    fixtures=[(8,3,"琴弦旁边别着一枚红色拨片。")])
home("twinleaf_town_southwest_house",BERRY,[
    (1,3,"sink"),(2,3,"stove"),(3,3,"fridge"),(4,3,"books"),(6,3,"tv",2),(8,3,"pad"),
    (2,5,"tea",2),(7,7,"sofa",2),(1,8,"box",2),(9,8,"plant")],
    (5,4,8,7,2),wall=((1,2),(4,2),(7,2)))

home("veilstone_city_northeast_house",GRAPE,[
    (1,3,"plant"),(2,3,"books",3),(5,3,"tv",2),(8,3,"case",2),
    (2,5,"tea",2),(7,6,"sofa",2),(1,8,"box",2),(9,8,"bloom")],
    (4,4,7,7,1),wall=((2,2),(6,2)),time=(137,30))
home("veilstone_city_northwest_house",CREAM,[
    (1,3,"seals",2),(6,3,"vials"),(7,3,"work",2),(9,3,"plant"),
    (1,6,"berry",2),(5,5,"tea",2),(8,6,"bench",2),(1,8,"box",2),(6,8,"sofa",2)],
    (3,4,6,7,2,GRAPE),wall=((3,2),(6,2)))
home("veilstone_city_southeast_house",SPICE,[
    (1,3,"case"),(2,3,"dummy"),(3,3,"dummy"),(4,3,"gallery",2),(7,3,"seals",2),(9,3,"bloom"),
    (1,6,"chest",2),(7,5,"paper",2),(1,8,"bench",2),(7,8,"sofa",2)],
    (3,4,6,7,3,BERRY),wall=((1,2),(5,2),(8,2)))
home("veilstone_city_southwest_house",PINE,[
    (1,3,"herbs",2),(4,3,"tv",2),(6,3,"pad"),(7,3,"case",2),
    (1,5,"bed",2,2),(6,5,"tea",2),(1,8,"bloom"),(6,8,"bench",3)],
    (3,4,6,7,1),wall=((2,2),(5,2)),time=(139,30))


residences(ROOMS)
