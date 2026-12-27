"""An expandable villa. All twenty deliveries keep their existing save IDs.
Footprints include the base, never the silhouette of hanging lamps or art.
"""
import json
from pathlib import Path
from PIL import Image,ImageDraw
from .interiors import hall,indoor,layout,open_book,light
from .habitation import (
    trim_room,carpet,leaf,clock,console,wood,cabinet,table,sofa,doormat,
    PALE,INK,GOLD,WOOD,
)
from .domestic import PINE,BERRY,SPICE,INDIGO,quilt
from .plan import cells,adjacent
from .tiles import speckle

JOINERY="#79423e";ROSE="#bd6151";SKIN="#f6ba75";SEAT="#527492";LIT="#adc6c9"
VARNISH="#472d39";DUST="#8b746a"
CATALOGUE=Path(__file__).resolve().parents[2]/"content/sinnoh_villa.json"
TILE="res://assets/street_layers/"
PLACEMENTS={
    "table":[(11,5,13,8)],"small_sofa":[(13,10,15,10)],"big_sofa":[(15,5,15,8)],
    "guest_set":[(4,9,7,10)],"bed":[(18,7,19,8)],"night_table":[(17,7,17,7)],
    "houseplant":[(x,y,x,y)for x in (1,20)for y in (3,11)],
    "pc_desk":[(1,7,2,8)],"piano":[(1,4,2,6)],"tv":[(11,3,12,3)],
    "audio_system":[(13,3,15,3)],"bookshelf":[(16,3,17,3)],"rack":[(18,3,19,3)],
    "pokemon_bust":[(2,3,2,3)],"pokemon_bust_silver":[(6,3,6,3)],
    "wall_clock":[()],"masterpiece":[()],"tea_set":[()],"chandelier":[()],"music_box":[()]
}


def survey(_,doc):
    if PLACEMENTS.keys()!=json.loads(CATALOGUE.read_text()).keys():raise ValueError("villa catalogue")
    layout(doc,[(1,3,20,11)],[(11,7,13,7),(12,8)],desks=("LOCALID_BOOK",))
    free=cells(1,3,20,11)
    for placements in PLACEMENTS.values():
        for box in placements:
            if not box:continue
            if cells(*box)-free:raise ValueError(("overlapping furniture",box))
            free-=cells(*box)
    visitors={n["local_id"].removeprefix("LOCALID_"):tuple(n["at"])for n in doc["npcs"]
              if n["local_id"]not in ("LOCALID_BOOK","LOCALID_DELIVERY_GUY","LOCALID_SCHOOL_KID_M")}
    for group in [[k]for k in visitors]+[["FLINT","VOLKNER"],["MAYLENE","CANDICE"]]:
        occupied={visitors[k]for k in group}
        if occupied-free:raise ValueError(("stands inside furniture",group))
        walk=[(11,11)];seen=set(walk)
        for p in walk:
            for nxt in adjacent(p):
                if nxt in free-occupied-seen:
                    seen.add(nxt);walk.append(nxt)
        if not {(10,6),(10,7),(14,7),(12,9),(11,10)}<=seen:raise ValueError(("blocked order form",group))
        for pt in occupied:
            if not seen&set(adjacent(pt)):raise ValueError(("stranded guest",group))
        if free-occupied-seen:raise ValueError(("isolated tiles",group,free-occupied-seen))


def speaker(d,u,v):
    d.rectangle((u-6,v-16,u+6,v+7),fill="#443545",outline=INK)
    d.line((u-5,v-15,u+5,v-15),fill=DUST)
    for y,r in ((v-10,3),(v,5)):
        d.ellipse((u-r,y-r,u+r,y+r),fill="#747286",outline=INK)
        d.ellipse((u-1,y-1,u+1,y+1),fill=INK)


def music(d):
    for u in (214,248):speaker(d,u,54)
    d.rectangle((221,39,241,61),fill=VARNISH,outline=INK)
    d.rectangle((223,41,239,47),fill="#28557c",outline=INK)
    for j in range(4):
        a=225+j*4
        d.line((a,46,a,42+j%3),fill="#7fcdbd",width=2)
    for i in (225,237):d.ellipse((i-2,52,i+2,56),fill=LIT,outline=INK)
    d.line((229,54,233,54),fill=GOLD)


def lamp(d):
    u=133;v=36
    d.line((u,13,u,30),fill=INK,width=3)
    d.line((u,13,u,30),fill=GOLD)
    d.ellipse((u-16,v-5,u+16,v+6),outline=JOINERY,width=3)
    d.ellipse((u-15,v-5,u+15,v+5),outline=GOLD)
    for a,b in ((u-14,v+1),(u+14,v+1),(u-7,v+5),(u+7,v+5),(u,v+8)):
        d.line((u,v-7,a,b),fill=JOINERY,width=2)
        d.ellipse((a-3,b-5,a+3,b+1),fill=GOLD,outline=JOINERY)
        d.ellipse((a-2,b-5,a+2,b-2),fill=PALE)
        d.point((a,b-4),fill="white")
        d.polygon(((a-1,b+2),(a+1,b+2),(a,b+6)),fill="#fff7ba")
    d.rectangle((u-2,v-10,u+2,v-5),fill=GOLD,outline=JOINERY)


def piano(d):
    d.rounded_rectangle((17,60,46,101),5,fill=VARNISH,outline=INK)
    d.polygon(((18,69),(27,57),(43,57),(45,72),(45,78),(18,77)),fill="#674654",outline=INK)
    d.line((20,72,28,62,40,62),fill=DUST)
    d.rectangle((17,77,46,79),fill=GOLD,outline=WOOD)
    d.rectangle((19,80,44,89),fill=PALE,outline=INK)
    for i,x in enumerate(range(21,45,3)):
        d.line((x,81,x,88),fill=DUST)
        if i not in (2,6):d.line((x,81,x,85),fill=INK,width=2)
    d.line((20,91,43,91),fill=DUST)
    open_book(d,32,70)
    d.rounded_rectangle((22,95,41,110),3,fill=VARNISH,outline=INK)
    d.rounded_rectangle((23,95,40,105),2,fill=ROSE,outline=INK)
    d.line((25,96,37,96),fill=SKIN)


def desk(d):
    wood(d,16,118,47,141)
    d.rounded_rectangle((19,108,43,126),2,fill="#bcc1bc",outline=INK)
    d.rectangle((21,110,41,122),fill="#437595",outline=INK)
    d.line((23,112,36,112),fill="#97e2dc")
    for i in range(3):
        d.rectangle((24+i*5,115,26+i*5,118),fill=("#faedaf","#fd9162","#96df97")[i])
    d.point((39,124),fill="#6db671")
    d.rectangle((19,127,36,133),fill=PALE,outline=INK)
    for v in (129,131):
        for a in range(22,35,3):d.line((a,v,a+1,v),fill=SEAT)
    d.ellipse((39,128,43,133),fill=LIT,outline=INK)


def display(d,key):
    u=(40 if key=="pokemon_bust"else 104)
    colour="#c88749" if u==40 else "#8f9fb0"
    shiny=SKIN if u==40 else "#dfefec"
    d.rectangle((u-7,51,u+7,63),fill=VARNISH,outline=INK)
    d.line((u-6,52,u+6,52),fill=GOLD)
    d.rectangle((u-3,56,u+3,59),fill=GOLD,outline=WOOD)
    for i in (-1,1):
        d.polygon([(u+i*3,39),(u+i*7,33),(u+i*7,46)],fill=colour,outline=INK)
    d.ellipse((u-6,37,u+6,50),fill=colour,outline=INK)
    d.arc((u-5,38,u+4,48),178,280,fill=shiny,width=2)
    for a in (u-3,u+3):d.line((a,43,a,45),fill=INK)
    d.line((u-1,46,u+1,46),fill=shiny)

def suite(d,key,box):
    if key=="table":
        wood(d,178,80,221,140)
        d.rounded_rectangle((181,82,218,132),5,fill=SKIN,outline=PALE)
        d.rectangle((193,83,206,132),fill="#548f80",outline=JOINERY)
        for i in (89,126):d.polygon(((195,i),(199,i-3),(204,i),(199,i+3)),fill=PALE)
        for a in (186,212):
            for b in (94,118):
                d.ellipse((a-4,b-4,a+4,b+4),fill=PALE,outline=WOOD)
                d.ellipse((a-2,b-2,a+2,b+2),fill="#d6ccb2")
    elif key=="book":open_book(d,200,104)
    elif key=="big_sofa":
        d.rounded_rectangle((240,76,255,143),4,fill=SEAT,outline=INK)
        for v in range(80,143,16):
            d.rounded_rectangle((241,v,251,v+14),3,fill="#6fa3ac",outline=INK)
            d.line((243,v+2,250,v+2),fill=LIT)
            d.point((246,v+8),fill=SEAT)
        d.line((253,80,253,141),fill=LIT)
        for b in (79,139):d.rounded_rectangle((241,b-2,254,b+2),1,fill=LIT,outline=INK)
    elif key=="small_sofa":sofa(d,13,10,3,INDIGO)
    elif key=="guest_set":
        for x in (64,112):
            d.rounded_rectangle((x+1,141,x+14,174),4,fill=PINE[1],outline=INK)
            for v in (145,159):
                d.rounded_rectangle((x+3,v,x+12,v+12),2,fill=PINE[2],outline=INK)
                d.line((x+4,v+1,x+11,v+1),fill=PINE[3])
        wood(d,80,144,111,173)
        d.ellipse((81,141,110,168),fill=PALE,outline=WOOD)
        d.arc((85,145,106,164),0,351,fill="#e8b978")
    elif key=="tea_set":
        d.ellipse((87,150,102,161),fill=ROSE,outline=JOINERY)
        d.ellipse((90,149,98,157),fill=PALE,outline=JOINERY)
        d.line((89,152,86,149),fill=WOOD,width=2)
        for u in (88,103):d.ellipse((u-2,157,u+2,161),fill="#e6ca91",outline=JOINERY)
        d.ellipse((93,147,96,150),fill="#8bb5c5",outline=JOINERY)
    elif key=="bed":quilt(d,18,7,BERRY)
    elif key=="night_table":
        wood(d,273,109,286,124)
        light(d,280,108)
    elif key=="tv":console(d,11,3,2,"tv")
    elif key=="audio_system":music(d)
    elif key=="bookshelf":cabinet(d,16,3,2,75)
    elif key=="rack":
        wood(d,288,43,319,61)
        d.rectangle((289,39,318,51),fill="#a5d1d6",outline=INK)
        d.line((292,48,298,42),fill=PALE,width=2)
        d.rectangle((289,33,318,39),fill=SKIN,outline=WOOD)
    elif key=="music_box":
        d.rectangle((297,24,310,35),fill="#934649",outline=INK)
        d.line((298,29,309,29),fill=GOLD,width=2)
        d.ellipse((302,28,305,31),fill=PALE,outline=WOOD)
    elif key=="houseplant":leaf(d,box[0],box[1],1)
    elif key=="pc_desk":desk(d)
    elif key=="piano":piano(d)
    elif key.startswith("pokemon_bust"):display(d,key)
    elif key=="masterpiece":
        d.rectangle((60,21,86,41),fill=GOLD,outline=INK)
        d.rectangle((62,23,84,39),fill="#79b9cf",outline=JOINERY)
        d.ellipse((75,24,81,30),fill=PALE)
        d.polygon(((63,34),(69,27),(76,34),(83,30),(83,38),(63,38)),fill=PINE[2])
        d.line((63,36,83,34),fill=PINE[3],width=2)
    elif key=="wall_clock":clock(d,164,29)
    elif key=="chandelier":lamp(d)
    else:raise KeyError(key)


def delivery(p,pic):
    art={};p.room_layers={}
    for key,plans in {**PLACEMENTS,"book":[()]}.items():
        destination="sinnoh_villa-"+key+".png";art[key]=[]
        for bounds in plans:
            part=Image.new("RGBA",pic.size)
            suite(ImageDraw.Draw(part),key,bounds)
            area=part.getbbox()
            patch=part.crop(area)
            if destination in p.room_layers and patch.tobytes()!=p.room_layers[destination].tobytes():
                raise ValueError(("not an instance",key))
            p.room_layers[destination]=patch
            depth=bounds[3]if bounds else {"book":9,"tea_set":11,"music_box":4}.get(key,1)
            art[key].append({"at":list(area[:2]),"bounds":list(bounds),"depth":depth,"res":TILE+destination})
    p.data["villa_plan"]=art


@hall("villa",survey=survey)
def lodge(p):
    indoor(p,box=(0,6,352,207))
    p.linking([(11,11),(10,7),(10,6),(4,4),(3,7),(5,8),(10,7),(10,9),(12,9),(14,7),(14,9),(17,9),(11,11)])
    def render(pic):
        d=trim_room(pic,1,3,20,11,SPICE,windows=((7,2),(12,2)))
        # The west room is still empty before its first delivery. A
        # joined inlaid floor outlines the music and reception area.
        for a,b,c in ((56,63,"#a5754f"),(57,64,"#e7c288"),(60,67,"#c38e5e")):
            d.rectangle((a,b,205-a,246-b),outline=c)
        for x in (63,141):
            for y in (70,176):
                d.polygon([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],outline="#996947",fill="#f9d68b")
                d.point((x,y),fill="#976040")
        # Drapes frame the supplied windows. No lamp, plant or furniture
        # item is placed before it is actually bought.
        for x in (112,192):
            d.line((x-6,15,x+36,15),fill="#6f443e",width=2)
            for a,sign in ((x-4,1),(x+34,-1)):
                d.polygon([(a,16),(a+sign*7,16),(a+sign*4,31),(a+sign*7,39),(a,40)],
                          fill="#498d86",outline="#464550")
                d.line((a+sign*2,18,a+sign*2,28),fill="#82bd9c")
                d.line((a,32,a+sign*5,32),fill="#ffcc77")
        carpet(d,(4,5,7,10),PINE,1)
        carpet(d,(10,5,15,9),INDIGO,1)
        carpet(d,(17,6,19,9),BERRY,2)
        # The paper order form is always available, on a sample stand
        # until the table arrives. It has the same three usable sides.
        wood(d,178,109,221,125)
        d.rectangle((193,120,206,134),fill=JOINERY,outline=INK)
        open_book(d,200,112)
        doormat(d,11,11,1,PINE)
        delivery(p,pic)
    p.depth.append(render)
