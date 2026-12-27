"""Sinnoh household furniture. A bench and its traffic footprint are one
entry. Floor rugs, windows and painted signs never obstruct movement.
The last column is width, followed by depth for multi-tile items.
"""
from functools import lru_cache
from dataclasses import dataclass,field
from .habitation import (INK,WOOD,PALE,GOLD,DARK,trim_room,casement,leaf,bed,sofa,table,
                         console,cabinet,carpet,clock,doormat,wood,backdrop)
from .interiors import indoor,aisle,hall,light,book,open_book,layout
from .centers import monitor
from .clinics import bank,shelf
from .plan import cells
from .tiles import speckle


BERRY=("#ffebbc","#813e48","#cb504d","#ffab75","plank")
INDIGO=("#feefc6","#364767","#4979a1","#87c5df","plank")
PINE=("#fff1c9","#345455","#458877","#9dcc83","plank")
GRAPE=("#ffebc5","#624767","#95688d","#ebb0bf","plank")
SPICE=("#f9ebbf","#74483e","#c67a3d","#ffd572","teak")
ICE=("#dbecdd","#3b5569","#577599","#8cccda","quay")
CREAM=("#ffefcd","#695050","#b95f52","#e9a577","promenade")


def basin(d,x,y,w):
    u=x*16+1;v=y*16;r=u+w*16-3
    wood(d,u,v,r,v+13)
    d.rectangle((u,v-3,r,v+6),fill="#bbced1",outline="#3c536a")
    d.line((u+2,v-2,r-1,v-2),fill="#fbfee3")
    for n in range(w):
        a=u+3+n*15
        d.rectangle((a,v-1,a+9,v+4),fill="#5989a4",outline=INK)
        d.line((a+6,v-6,a+3,v-6,a+3,v),fill=INK,width=3)
        d.line((a+6,v-6,a+3,v-6,a+3,v),fill="#f6fbe2")
        d.line((a+5,v+3,a+7,v+3),fill="#a7dce6")
        d.line((a+1,v+8,a+4,v+8),fill=WOOD,width=2)


def fridge(d,x,y):
    a=x*16;t=y*16
    d.rounded_rectangle((a,t-14,a+15,t+15),2,fill="#79879a",outline=INK)
    d.rectangle((a+1,t-12,a+13,t+12),fill="#d6e4d9",outline="#7093a4")
    d.line((a+3,t-10,a+11,t-10),fill="#fbf9e2",width=2)
    d.line((a,t-2,a+14,t-2),fill="#485a70",width=2)
    d.line((a+3,t+1,a+3,t+6),fill="#5f8193",width=2)
    d.rectangle((a+6,t-8,a+10,t-5),fill="#fbde97",outline=WOOD)
    d.point((a+8,t-9),fill="#e76553")


def screen(d,x,y,w):
    u=x*16;v=y*16;z=(x+w)*16-1
    wood(d,u,v,z,v+13)
    d.rounded_rectangle((u,v-14,z,v+6),3,fill="#65728a",outline=INK)
    d.rectangle((u+3,v-11,z-4,v+2),fill="#2e4459",outline=INK)
    d.line((u+5,v-10,z-6,v-10),fill="#5f8ba2")
    d.line((u+5,v-3,u+11,v-9),fill="#7faebe",width=2)
    d.line((u+10,v-4,u+13,v-7),fill="#628ea8")
    d.line((u+3,v+4,u+7,v+4),fill="#99b0b7")
    d.point((z-4,v+4),fill="#7aff9b")
    for a in (u+4,z-7):d.line((a,v+9,a+3,v+9),fill=WOOD,width=2)


def joystick(d,x,y):
    u=x*16;v=y*16
    wood(d,u,v,u+15,v+13)
    d.rectangle((u+2,v-8,u+8,v+4),fill="#d8dcd7",outline=INK)
    d.line((u+5,v-6,u+5,v),fill="#538ab5")
    d.arc((u+6,v-7,u+13,v+3),175,360,fill=INK)
    d.rectangle((u+10,v-1,u+13,v+5),fill="#fff7da",outline=INK)
    d.point((u+11,v+1),fill="#e55452")


def case(d,x,y,w,theme):
    a=x*16;t=y*16;b=(x+w)*16-1
    d.rectangle((a+1,t-14,b-1,t+15),fill="#986250",outline=INK)
    d.rectangle((a+2,t-12,b-2,t+11),fill="#c6855e",outline=WOOD)
    for i in range(x*16+3,b-5,8):
        d.rectangle((i,t-10,min(i+6,b-3),t+8),fill="#dfa975",outline="#ae704a")
        d.line((i+1,t-8,i+1,t+6),fill=PALE)
        d.point((i+4,t+1),fill=INK)
    d.rectangle((a,t-15,b,t-12),fill=theme[3],outline=INK)


def plant_box(d,x,y,w,kind):
    for i in range(w):leaf(d,x+i,y,kind if i%2 else 0)
    a=x*16+1;b=(x+w)*16-2;v=y*16
    d.rectangle((a,v+7,b,v+14),fill="#a25d43",outline=INK)
    d.line((a,v+8,b,v+8),fill="#ffcd8e",width=2)
    for i in range(a+3,b-2,5):d.line((i,v+10,i,v+12),fill=WOOD)


def quilt(d,x,y,theme):
    bed(d,x,y,theme)
    a=x*16;v=y*16
    # Two rows of embroidered squares and a folded sheet at the foot.
    for i in range(3):
        for j in range(2):
            u=a+9+i*7;t=v+14+j*6
            d.polygon([(u-2,t),(u,t-2),(u+2,t),(u,t+2)],outline=theme[3])
    d.line((a+5,v+24,a+26,v+24),fill=PALE)
    d.line((a+5,v+25,a+26,v+25),fill=theme[3])


def side_stair(d,x,y,right,theme,extent=1):
    # The entire painted run and its wall are solid, except the first
    # landing. Arrows follow the D-pad direction, not the altitude change.
    u=x*16+8;v=y*16
    sign=1 if right else -1
    length=16*extent
    a=u+sign*8
    t=v-12
    l,r=sorted((a,a+sign*(length-1)))
    d.rectangle((l,t-2,r,v+15),fill="#473b4b",outline=INK)
    for j in range(length//4):
        lo,hi=sorted((a+sign*j*4,a+sign*(j*4+3)))
        b=v-int((j+1)*12/(length//4))
        d.rectangle((lo,b,hi,v+14),fill="#905f4c",outline="#60404a")
        d.rectangle((lo,b,hi,b+11),fill="#c6885b",outline="#854f3f")
        d.line((lo,b,hi,b),fill=PALE)
    for z in (1,13):
        line=(a,v+z,a+sign*(length-1),t+z)
        d.line(line,fill=INK,width=4)
        d.line(line,fill="#d88241",width=2)
        d.line(line,fill=GOLD)
    d.rectangle((u-8,v,u+7,v+15),fill=theme[2],outline=theme[1])
    for i in (-4,1):
        d.line((u+i*sign,v+4,u+(i+3)*sign,v+8,u+i*sign,v+12),fill=PALE,width=2)


def pins(d,x,y,w=1):
    u=x*16+1;v=y*16;r=u+w*16-3
    d.rectangle((u,v,r,v+13),fill="#c58f5f",outline=INK)
    d.rectangle((u+2,v+2,r-2,v+11),fill=PALE,outline=WOOD)
    d.line((u+4,v+5,r-4,v+5),fill="#97665a")
    d.line((u+4,v+8,r-6,v+8),fill="#97665a")
    d.point((u+6,v+3),fill="#ff473e")


def display(d,x,y,w,theme,subject):
    a=x*16;t=y*16;end=(x+w)*16-1
    d.rectangle((a,t-9,end,t+12),fill=theme[1],outline=INK)
    for u in range(a+1,end,16):
        d.rectangle((u,t-8,min(end-1,u+13),t+10),fill="#89bcc4",outline="#475d77")
        d.line((u+2,t-6,u+10,t-6),fill="#c7e1d5")
        if subject=="sample":
            d.ellipse((u+3,t-2,u+10,t+6),fill="#607953",outline=INK)
            d.line((u+4,t+3,u+7,t-1,u+8,t+4),fill="#cdd67e",width=2)
        else:
            for j in (3,8):
                d.rectangle((u+j,t-1,u+j+3,t+6),fill="#ecdeac" if j==3 else "#77dfb6",outline=INK)
                d.line((u+j+1,t-4,u+j+2,t-4),fill="#b54043",width=2)
        d.line((u+2,t-2,u+5,t-5),fill="#efffe9")
    d.rectangle((a,t+8,end,t+15),fill=theme[2],outline=INK)
    d.line((a+2,t+9,end-2,t+9),fill=theme[3])
    d.line((a+4,t+11,a+9,t+11),fill=PALE,width=2)


def furniture(d,entry,theme,seed):
    x,y,tag,w,h=(*entry,*([1]*(5-len(entry))))
    last=x+w-1;bottom=y+h-1
    if tag=="bed":
        if (w,h)!=(2,2):raise ValueError(entry)
        quilt(d,x,y,theme)
    elif tag=="plant":leaf(d,x,y)
    elif tag=="bloom":leaf(d,x,y,2)
    elif tag=="box":plant_box(d,x,y,w,1)
    elif tag=="case":case(d,x,y,w,theme)
    elif tag=="sink":basin(d,x,y,w)
    elif tag=="fridge":fridge(d,x,y)
    elif tag=="tv":screen(d,x,y,w)
    elif tag=="pad":joystick(d,x,y)
    elif tag=="pc":monitor(d,x,y)
    elif tag=="sofa":sofa(d,x,y,w,theme)
    elif tag=="bench":sofa(d,x,y,w,PINE if theme!=PINE else INDIGO)
    elif tag=="chair":sofa(d,x,y,1,theme)
    elif tag=="books":cabinet(d,x,y,w,seed)
    elif tag in ("sample","vials"):display(d,x,y,w,theme,tag)
    elif tag=="wares":shelf(d,x,y,w,seed)
    elif tag in ("tea","paper","pen","map","study","lamp"):
        table(d,x,y,last,bottom,{"tea":0,"paper":1,"pen":2,"map":3,"study":1,"lamp":1}[tag])
        if tag=="study":
            if h>1:book(d,x*16+5,bottom*16,theme[2])
            if w>1:light(d,last*16+9,y*16+5)
        if tag=="lamp":light(d,x*16+9,y*16+3,theme[2])
    elif tag in ("tank","work","gallery","stove","chart","chest"):console(d,x,y,w,tag)
    elif tag in ("basalt","stone","crystals","berry","herbs","blooms","shards","honey","rolls","seals","catch"):
        stock(d,x,y,w,tag)
    elif tag=="partition":
        partition(d,x,y,w,h,theme)
    elif tag=="tray":
        wood(d,x*16+1,y*16+1,(x+w)*16-2,y*16+14)
    elif tag in ("hearth","instrument","loom","post","press","dummy"):trade_tool(d,x,y,w,tag,theme)
    elif tag=="stairs":return
    else:raise ValueError(("unknown furniture",entry))


@dataclass
class Room:
    box:tuple
    theme:tuple
    fittings:list
    rugs:list=field(default_factory=list)
    windows:tuple=()
    timepiece:tuple=()
    move:dict=field(default_factory=dict)
    runs:list=field(default_factory=list)
    spawn:tuple=()
    extra:list=field(default_factory=list)
    stands:list=field(default_factory=list)
    desks:list=field(default_factory=list)
    stairs:list=field(default_factory=list)
    exits:list=field(default_factory=list)
    fixtures:list=field(default_factory=list)
    panel:object=None
    after:object=None
    label:str=""
    frame:tuple=()

    def footprints(self):
        boxes=[]
        items=set()
        for entry in self.fittings:
            x,y,tag,w,h=(*entry,*([1]*(5-len(entry))))
            box=(x,y,x+w-1,y+h-1)
            points=cells(*box)
            if overlap:=points&items:raise ValueError((self.label,entry,overlap))
            items.update(points);boxes.append(box)
        for x,y,right,extent in self.stairs:
            dx=1 if right else -1
            for i in range(1,extent+1):
                point=x+i*dx,y
                if point in items:raise ValueError((self.label,point,"stair"))
                items.add(point);boxes.append(point)
        return boxes

    def survey(self,key,doc):
        self.label=key
        layout(doc,[self.box,*self.extra],self.footprints()+self.stands,self.desks,
               spawn=self.spawn,move=self.move)

    def prepare(self,p):
        l,t,r,b=self.box
        indoor(p,box=self.frame or (max(0,l*16-12),max(0,t*16-34),min(p.w*16,r*16+28),min(p.h*16,b*16+28)))
        p.objects[:]=[o for o in p.objects if not o.get("interior_note")]
        for x,y,text in self.fixtures:
            caption="饰物" if isinstance(text,str) else text[0]
            line=text if isinstance(text,str) else text[1]
            if any(o["at"]==[x,y] for o in p.objects):continue
            if not p.fixed[y,x]:raise ValueError((p.id,x,y,"floating sign"))
            p.objects.append({"at":[x,y],"kind":"sign","text":line,"name":caption,"interior_note":True})
        berth={
            "sinnoh_route_205_house":"Shelter_Bed",
            "sinnoh_route_227_house":"Shelter_Bed",
            "sinnoh_canalave_city_sailor_eldritch_house":"CanalaveHouse_Berth",
        }.get(p.id)
        if berth:
            for x,y,tag,*size in self.fittings:
                if tag=="bed":
                    from .plan import adjacent
                    for pos in sorted(cells(x,y,x+1,y+1)):
                        if not any(p.dry[b,a] for a,b in adjacent(pos)):continue
                        p.objects.append({"at":list(pos),"kind":"sign","source_script":berth,"interior_note":True})
        if self.runs:aisle(p,*self.runs)
        else:house_calls(p)
        p.depth.append(lambda pic:self.draw(pic,p))

    def draw(self,pic,p):
        d=trim_room(pic,*self.box,self.theme,windows=self.windows)
        if self.timepiece:clock(d,*self.timepiece)
        for rect in self.rugs:
            carpet(d,rect[:4],rect[5] if len(rect)>5 else self.theme,rect[4] if len(rect)>4 else 0)
        if self.panel:self.panel(d,p)
        for n in p.npcs:
            if n.get("platinum_gfx")=="OBJ_EVENT_GFX_BOOK":
                x,y=n["at"]
                wood(d,16*x+1,16*y+2,16*x+14,16*y+14)
        for x,y,n in self.exits:doormat(d,x,y,n,self.theme)
        for x,y,right,extent in self.stairs:side_stair(d,x,y,right,self.theme,extent)
        for entry in sorted(self.fittings,key=lambda f:f[1]):furniture(d,entry,self.theme,p.salt+entry[0]*23+entry[1])
        if self.after:self.after(d,p)


def residences(rooms):
    @hall(" ".join(rooms),survey=lambda key,doc:rooms[key[7:]].survey(key,doc))
    def furnish_room(p):
        rooms[p.id[7:]].prepare(p)


def whiteboard(d,l,t,w,theme):
    a=l*16+1;v=t*16-28;b=(l+w)*16-2
    d.rectangle((a,v,b,v+19),fill="#84614e",outline=INK)
    d.rectangle((a+2,v+2,b-2,v+16),fill="#4b7170",outline=INK)
    for j in (4,7,10,13):d.line((a+5,v+j,b-(5+j%5),v+j),fill="#81aea4")
    d.line((a+4,v+4,a+11,v+4),fill="#eccb82")
    d.line((b-6,v+9,b-12,v+5,b-14,v+9,b-9,v+13,b-6,v+9),fill=PALE)
    d.line((a+6,v+17,a+11,v+17),fill=PALE)


def study(d,p):
    pins(d,7,3)
    a,v=96,39
    d.rectangle((a-12,v+2,a+12,v+8),fill="#784e48",outline=INK)
    d.line((a-10,v+3,a+9,v+3),fill=GOLD)
    for x,k in ((a-7,"#66919c"),(a-1,"#ba5853"),(a+5,"#edbb76")):
        d.rectangle((x,v-4,x+3,v+2),fill=k,outline=INK)
        d.line((x+1,v-1,x+2,v-1),fill=PALE)


def lab_wall(d,p):
    whiteboard(d,7,2,3,ICE)
    d.rectangle((224,112,343,266),fill=DARK)
    d.line((224,112,224,263),fill=INK)
    d.rectangle((224,112,232,264),fill=ICE[1],outline=INK)
    d.line((226,115,226,261),fill=ICE[3],width=3)
    d.rectangle((224,112,328,119),fill=ICE[1],outline=INK)
    d.line((226,114,326,114),fill=ICE[3],width=2)
    for left,right,a in [(1,4,3),(10,13,11)]:
        bank(d,left,right,9,ICE,screens=(1,4) if left==1 else (10,13))
        bank(d,left,right,8,ICE)
        u=a*16+7;v=142
        d.ellipse((u-13,v-7,u+13,v+10),fill="#46646b",outline=INK)
        d.ellipse((u-11,v-20,u+11,v+6),fill="#88e3d7",outline=INK)
        d.ellipse((u-8,v-17,u+8,v+2),fill="#4b939f",outline="#4b687c")
        d.line((u-6,v-14,u-2,v-14),fill="#bcf9cd",width=2)
        d.line((u-7,v-11,u-7,v-4),fill="#bcf9cd",width=2)
        for x,y in [(-4,-5),(3,-8),(4,-11),(1,-4)]:
            d.ellipse((u+x-1,v+y-1,u+x+1,v+y+1),outline=GOLD)
        d.ellipse((u-11,v-23,u+11,v-15),fill="#bed3ca",outline=INK)
        d.ellipse((u-7,v-21,u+7,v-18),fill="#437899",outline=INK)
        d.line((u-5,v+6,u+6,v+6),fill=PALE,width=2)
        d.line((u-3,v+6,u+3,v+6),fill="#d7554b")
    # Eastern coffee corner has the same walking surface. A timber
    # partition marks the kitchenette without cutting the circulation.
    for x in (14,19):
        d.rectangle((x*16,111,x*16+15,118),fill=ICE[1],outline=INK)
        d.line((x*16+1,112,x*16+14,112),fill=GOLD,width=2)


HOMES={
    "twinleaf_town_player_house_2f":Room((1,4,10,10),INDIGO,[
        (1,4,"pc"),(2,4,"paper"),(3,4,"tv",2),(5,4,"pad"),(6,4,"lamp"),
        (1,7,"bed",2,2),(1,10,"box",2),
        (7,10,"sofa",2),(9,8,"study",2),(10,10,"bloom")],
        [(3,5,6,8,1)],((1,2),(9,2)),(57,45),
        move={"RIVAL":(7,5)},stairs=[(8,4,True,2)],panel=study,
        runs=[[(4,6),(4,5),(1,5),(3,6),(4,7),(5,6),(7,4),(8,4)],
              [(8,5),(10,6),(8,8),(6,9),(3,10),(3,8)]]),
    "twinleaf_town_player_house_1f":Room((1,3,11,10),BERRY,[
        (1,3,"sink",2),(3,3,"stove",2),(5,3,"fridge"),(1,5,"tea",3),
        (6,5,"tv",2),(8,3,"books"),(11,3,"bloom"),
        (1,8,"plant"),(3,8,"tea",2),(2,8,"chair"),(5,8,"chair"),
        (1,10,"box",2),(8,10,"sofa",3),(11,10,"bloom"),(11,6,"case")],
        [(6,6,9,9,2),(2,7,5,9,1,SPICE)],((1,3),(6,2)),(175,31),
        move={"RIVAL_MOM":(8,8)},stairs=[(10,3,False,1)],exits=[(6,10,1)],
        runs=[[(10,3),(10,5),(8,6),(6,6),(5,6),(1,6),(2,6),(4,4),(1,4)],
              [(6,10),(6,9),(6,8),(7,7),(8,7),(10,7),(10,9)]]),
    "twinleaf_town_rival_house_2f":Room((1,4,10,10),PINE,[
        (1,4,"plant"),(6,4,"pad"),(7,4,"tv",2),(9,4,"pc"),(10,4,"books"),
        (1,6,"bed",2,2),(1,9,"study",2),(10,8,"box"),(9,10,"case",2),
        (5,10,"bench",2)],[(3,6,7,9,3)],((2,3),(7,2)),(96,45),
        stairs=[(3,4,False,1)],runs=[[(3,4),(3,5),(8,5),(9,5),(6,7),(8,9),(3,9)]]),
    "twinleaf_town_rival_house_1f":Room((1,3,11,10),PINE,[
        (1,3,"plant"),(5,3,"books"),(6,3,"tv",2),(8,3,"fridge"),(9,3,"sink"),(10,3,"stove",2),
        (9,5,"tea",3),(2,8,"sofa",3),(8,8,"tea",2,2),(10,8,"chair"),(7,8,"chair"),
        (1,10,"box",2),(10,10,"box",2)],[(2,5,6,8,2),(7,7,10,9,1,SPICE)],((2,2),(6,2),(9,2)),(80,30),
        stairs=[(2,3,True,2)],exits=[(6,10,1)],
        runs=[[(6,10),(6,6),(5,6),(5,4),(2,4),(2,3)],[(6,7),(6,9),(7,6),(11,7),(10,9)]]),
    "sandgem_town_counterpart_house_2f":Room((1,3,10,9),GRAPE,[
        (1,3,"plant"),(2,3,"pc"),(3,3,"study",2),(8,3,"books",2),(10,3,"bloom"),
        (1,6,"case"),(1,8,"bed",2,2),(5,9,"sofa",2),(9,7,"study",2),(9,9,"box",2)],
        [(3,5,8,8,1)],((2,3),(8,2)),(96,31),
        stairs=[(6,3,True,1)],runs=[[(6,3),(5,4),(2,4),(3,6),(3,8),(8,7),(10,5)]]),
    "sandgem_town_counterpart_house_1f":Room((1,3,11,10),GRAPE,[
        (1,3,"sink"),(2,3,"stove"),(3,3,"fridge"),(5,3,"tv",2),
        (1,5,"tea",3),(10,3,"books",2),(11,5,"plant"),
        (3,7,"tea",2,2),(2,7,"chair"),(8,9,"sofa",3),(11,9,"bloom"),(1,10,"box",2)],
        [(2,6,5,9,1,SPICE),(7,6,10,9,3)],((1,2),(5,2),(9,2)),(65,31),
        stairs=[(9,3,False,1)],exits=[(6,10,1)],
        runs=[[(6,10),(4,9),(6,7),(3,6),(5,5),(8,5),(9,3)],[(7,6),(11,6),(8,8),(7,10)]]),
    "sandgem_town_pokemon_research_lab":Room((1,2,20,15),ICE,[
        (1,2,"case",2),(3,2,"books",4),(7,2,"sample",3),(10,2,"paper"),(11,2,"pc"),
        (12,2,"vials",2),(14,2,"chart",2),(16,2,"case"),(17,2,"sink",2),(19,2,"stove"),(20,2,"fridge"),
        (1,5,"vials",3),(4,5,"study",2),(10,5,"pen",2),(12,5,"tank",2),
        (16,4,"tea",2,2),(15,5,"chair"),(18,5,"chair"),(20,5,"bloom"),
        (2,11,"paper",3),(10,11,"study",3),(1,12,"plant"),(12,13,"plant"),
        (1,15,"books",2),(3,15,"bench",2),(10,15,"bench",2),(12,15,"plant")],
        [(6,4,8,6,1),(6,12,8,15,0),(15,4,18,6,2,SPICE)],((3,3),(11,2),(17,3)),
        stands=[(14,7,20,15),(1,8,4,9),(10,8,13,9)],exits=[(7,15,1)],after=lab_wall,
        runs=[[(7,15),(6,14),(7,10),(7,6),(6,5),(6,3),(3,3),(11,3),(20,3)],
              [(19,4),(18,6),(9,6),(9,11),(9,12),(5,12),(4,12)]]),
}
residences(HOMES)



def house_calls(p):
    """Start at the actual threshold. Walk up to every permanent
    occupant, shelf and service position with the full household present.
    Use public-side checks in the runtime for temporary cast changes.
    """
    from .plan import adjacent
    from .native import coords
    grids=coords(p.dry)
    people={tuple(n["at"])for n in p.npcs}
    pads={tuple(w["at"])for w in p.warps if w.get("trigger","step") not in ("left","right","up","down","door")}
    grid=grids-people-pads
    origin=next((tuple(w["at"])for w in p.warps if w["trigger"]=="down" and tuple(w["at"]) in grid),p.spawn)
    def front(pt):
        x,y=pt
        for dx,dy in [(0,1),(-1,0),(1,0),(0,-1)]:
            a,b=x+dx,y+dy
            if (a,b) in grid:yield a,b
            elif (a+dx,b+dy) in grid and "counter" in p.data["physics"] and p.data["physics"]["counter"][b][a]:
                yield a+dx,b+dy
    if origin not in grid:raise ValueError((p.id,origin,"occupied lobby"))
    q=[origin];seen={origin}
    for u in q:
        for v in adjacent(u):
            if v in grid and v not in seen:seen.add(v);q.append(v)
    tour=[origin]
    # Reachable corner of each active window and door, including the
    # other stair of a two-floor flat. Order the visit around the room.
    import math
    x0=sum(x for x,y in seen)/len(seen);y0=sum(y for x,y in seen)/len(seen)
    targets=set()
    for n in p.objects+p.npcs:
        at=tuple(n["at"])
        if not p.inside(at):continue
        options=[t for t in front(at) if t in seen]
        if not options:
            raise ValueError((p.id,at,n.get("local_id",n.get("source_script")),"no approach"))
        targets.add(options[0])
    for w in p.warps:
        a=tuple(w["at"])
        if w.get("trigger","")=="door":a=(a[0],a[1]+1)
        if a in grid and w.get("trigger","") in ("left","right","down","up","door"):
            if a not in seen:raise ValueError((p.id,a,"no path to door"))
            targets.add(a)
    # Visit the farthest reachable point on either side of the room too.
    for sign in (1,-1):
        targets.add(max(seen,key=lambda v:(sign*v[0]-v[1],-v[1],v[0])))
    tour.extend(sorted(targets-{origin},key=lambda v:(math.atan2(v[1]-y0,v[0]-x0),v)))
    if len(tour)>1:tour.append(origin)
    aisle(p,tour)


def stock(d,x,y,w,kind):
    colours={
        "berry":("#c64856","#e98549","#5277a0","#c4637b"),
        "herbs":("#7fba54","#488264","#8aba65","#668942"),
        "blooms":("#d94c63","#f89292","#ffdf70","#bc8bcd"),
        "crystals":("#6993b1","#5fa28f","#9372a5","#9aadc1"),
        "shards":("#df5747","#66a7cb","#e7bc53","#62aa73"),
        "basalt":("#646278","#949094","#676077","#8a8691"),
        "stone":("#b9805b","#e5ac62","#a47969","#c39b70"),
        "seals":("#47a69a","#d16773","#efb53e","#4c8abc"),
        "honey":("#e09033","#e29538","#d77d2b","#e8a951"),
        "rolls":("#e6be84","#e7dcaa","#f2cd8d","#e6dbca"),
        "catch":("#59bab1","#278699","#7dade2","#488bb9")}
    a=16*x;t=16*y;z=a+w*16-1
    wood(d,a,t,z,t+14)
    for u in range(a,z,16):
        d.rectangle((u+1,t,u+14,t+8),fill="#795247",outline="#51393f")
        for dx in (4,10):
            i=(u-a)//8+dx//5
            body=colours[kind][i%4]
            v=t+6-i%2
            if kind in ("herbs","blooms","berry"):
                d.line((u+dx,v,u+dx,v-9),fill="#2e684b",width=2)
                d.line((u+dx-3,v-6,u+dx-1,v-4,u+dx+2,v-7),fill="#82ac54",width=2)
                if kind!="herbs":
                    d.ellipse((u+dx-3,v-11,u+dx+2,v-6),fill=body,outline="#794941")
                    d.point((u+dx,v-9),fill=PALE)
                else:d.ellipse((u+dx-2,v-11,u+dx+1,v-5),fill=body,outline="#305538")
            elif kind in ("rolls","honey"):
                d.rounded_rectangle((u+dx-2,v-8,u+dx+3,v),2,fill=body,outline="#553f4a")
                d.line((u+dx-1,v-3,u+dx+2,v-3),fill=PALE,width=2)
                d.line((u+dx-1,v-8,u+dx+2,v-8),fill="#d0694e",width=2)
            elif kind=="catch":
                d.ellipse((u+dx-2,v-6,u+dx+2,v),fill=body,outline=INK)
                d.line((u+dx-2,v-8,u+dx+2,v-8),fill="#679b95",width=2)
                d.point((u+dx,v-1),fill=PALE)
            else:
                d.polygon([(u+dx-3,v-3),(u+dx,v-9+(i%3)*2),(u+dx+3,v-6),
                           (u+dx+2,v),(u+dx-2,v)],fill=body,outline=INK)
                d.line((u+dx-1,v-4,u+dx+1,v-6),fill=PALE)
        d.line((u+2,t+10,u+13,t+10),fill=GOLD)


def trade_tool(d,x,y,w,kind,theme):
    a=x*16;t=y*16;z=a+w*16-1;u=(a+z)//2
    if kind=="hearth":
        d.rectangle((u-5,t-19,u+6,t+1),fill="#a26d57",outline=INK)
        for h in (t-15,t-10,t-5):d.line((u-4,h,u+5,h),fill="#583e43")
        d.rectangle((a+1,t-5,z-1,t+15),fill="#9b6555",outline=INK)
        d.rectangle((a,t-8,z,t-4),fill="#cd915d",outline=INK)
        d.line((a+1,t-7,z-1,t-7),fill=PALE)
        d.rounded_rectangle((u-9,t-2,u+9,t+12),4,fill="#4f3543",outline=WOOD)
        for i in (-5,0,5):
            d.polygon([(u+i,t+8),(u+i-3,t+6),(u+i,t+(2 if i else -1)),(u+i+3,t+7)],fill="#f27631")
            d.line((u+i,t+8,u+i,t+5),fill="#ffdd53",width=2)
        d.line((u-6,t+9,u+6,t+9),fill="#bc7848",width=2)
    elif kind=="instrument":
        d.ellipse((u-7,t+9,u+7,t+15),fill=WOOD,outline=INK)
        d.line((u+1,t+12,u+1,t-6,u+4,t-12),fill=INK,width=4)
        d.line((u+2,t-1,u+4,t-11),fill=GOLD)
        d.ellipse((u-5,t-2,u+4,t+6),fill="#b04d42",outline=INK)
        d.ellipse((u-6,t+3,u+5,t+12),fill="#e58d43",outline=INK)
        d.rectangle((u-4,t+2,u+3,t+6),fill="#d06c35")
        d.ellipse((u-2,t+2,u+1,t+5),fill=INK)
        d.line((u-2,t+8,u+2,t+8),fill=PALE)
        d.line((u+4,t-12,u+6,t-12),fill=GOLD,width=2)
    elif kind=="dummy":
        d.ellipse((u-7,t+8,u+7,t+14),fill="#987164",outline=INK)
        d.line((u,t+12,u,t-8),fill=WOOD,width=3)
        d.rounded_rectangle((u-6,t-12,u+6,t+5),4,fill=theme[2],outline=INK)
        d.rectangle((u-5,t-5,u+5,t),fill=theme[3],outline=theme[1])
        d.line((u-4,t-9,u-4,t-7),fill=PALE)
    elif kind=="press":
        wood(d,a,t,z,t+13)
        d.rectangle((a+3,t-8,z-3,t+5),fill="#536273",outline=INK)
        d.rectangle((a+7,t-12,z-6,t-2),fill=PALE,outline=INK)
        for dy in (-10,-8,-6):d.line((a+10,t+dy,z-9,t+dy),fill="#85715e")
        for b in range(a+5,z-4,4):
            d.line((b,t,b+1,t),fill="#a2bbc2")
            d.line((b-1,t+3,b,t+3),fill="#a2bbc2")
    else:console(d,x,y,w,"gallery")


def partition(d,x,y,w,h,theme):
    a=x*16;v=y*16-7;r=(x+w)*16-1;b=(y+h)*16-2
    d.rectangle((a+1,v+3,r,b+1),fill=theme[1],outline=INK)
    for k in range(h):
        t=v+k*16
        d.rectangle((a+1,t,r-1,t+16),fill=theme[0],outline=theme[1])
        for u in range(a+2,r-2,5):
            d.line((u,t+2,u,t+15),fill=theme[3])
        d.line((a+1,t+1,r-1,t+1),fill=PALE)
    d.rectangle((a,v,r,v+5),fill=theme[2],outline=INK)
    d.line((a+1,v+1,r-1,v+1),fill=theme[3])
    d.rectangle((a,b-6,r,b),fill=theme[2],outline=INK)
    d.line((a+1,b-5,r-1,b-5),fill=GOLD)
    for u in (a+1,r-2):d.line((u,v+5,u,b-6),fill=WOOD,width=2)
