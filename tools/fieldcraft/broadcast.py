"""The north passage links the public studios. Below it, arrange the
camera, presenter and seating facing each other. Provide a clear approach
to every picture, console and host even on busy interview days.
"""
from .domestic import (Room,residences,INDIGO,BERRY,SPICE,ICE,PINE,GRAPE,CREAM,
                       INK,PALE,GOLD,leaf,clock,light,book,open_book,wood,pins,
                       stock,display,monitor,bed,case,whiteboard)
from .flats import doors
from .emporium import retail_counters,CORAL,HARBOR,VIOLET,COPPER
from .gatehouses import bore
from .clinics import bank

TV="jubilife_tv_"
CLUB="resort_area_ribbon_syndicate_"
ROOMS={}


def camera(d,x,y,side):
    a=x*16+8;t=y*16+2
    for dx in (-6,0,6):
        d.line((a,t,a+dx,t+12),fill=INK,width=3)
        d.line((a,t,a+dx,t+11),fill="#a9b9bd")
    d.rounded_rectangle((a-6,t-12,a+6,t+2),2,fill="#43526a",outline=INK)
    d.line((a-3,t-10,a+3,t-10),fill="#8b95a8")
    d.rectangle((a-3,t-5,a+3,t-1),fill="#80cacc",outline=INK)
    u=a+side*7
    d.polygon([(u,t-9),(u+4*side,t-12),(u+4*side,t-2),(u,t-5)],fill="#6e798f",outline=INK)
    d.line((u+3*side,t-10,u+3*side,t-4),fill="#b4d9e6")
    d.rectangle((a-1,t-15,a+2,t-12),fill="#ff7155",outline=INK)


def lights(d,x,y,w,theme):
    a=x*16;t=y*16;r=a+w*16-1
    d.rectangle((a,t-14,r,t+14),fill=theme[1],outline=INK)
    for i in range(a+2,r-1,8):
        d.line((i,t-13,i,t+10),fill=theme[2],width=6)
        d.line((i+1,t-12,i+1,t+8),fill=theme[3])
        d.line((i,t+11,i+3,t+11),fill=theme[3])
    d.rectangle((a-1,t-15,r+1,t-12),fill="#756779",outline=INK)
    for i in range(a+8,r-4,16):
        d.polygon([(i-2,t-13),(i+3,t-13),(i+6,t-6),(i-5,t-6)],fill="#495269",outline=INK)
        d.line((i-3,t-6,i+4,t-6),fill=GOLD,width=2)
        d.line((i-1,t-5,i+2,t-5),fill=PALE)


def studio(f,theme,items,mats,desks=(),blocked=(),cameras=(),curtain=(),notes=(),move=None):
    y=3 if f==1 else 2
    stairs=[]
    if f>1:stairs.append((7,y+1,True,2))
    if f<4:stairs.append((14,y+1,False,2))
    portals={2:[3],3:[2,5]}.get(f,[])
    def set_up(d,p):
        doors(d,18,y,theme)
        for x in portals:bore(d,x,y,1,theme)
        retail_counters(d,desks,theme)
        for x,v,s in cameras:camera(d,x,v,s)
        if curtain:lights(d,*curtain,theme)
    stands=[(17,y,19,y),*blocked,*[(x,v) for x,v,_ in cameras]]
    if curtain:stands.append((curtain[0],curtain[1],sum(curtain[::2])-1,curtain[1]))
    ROOMS[TV+str(f)+"f"]=Room((1,y,21,18 if f==1 else 16),theme,[
        (21,y,"plant"),(6,y,"lamp"),*items],mats,((10,2),(14,2)),(123,16*y-17),
        desks=desks,stairs=stairs,stands=stands,after=set_up,move=move,
        exits=[(9,18,1)] if f==1 else [],fixtures=notes)


studio(1,HARBOR,[
    (1,3,"plant"),(2,3,"tv",3),(5,3,"plant"),(7,3,"books",3),
    (7,6,"wares",2),(9,6,"case",2),(12,6,"paper",2),(14,6,"pc"),(6,8,"plant"),(16,8,"plant"),
    (1,9,"chart",2),(1,12,"box",2),(4,12,"books",2),
    (18,7,"box",3),(18,10,"sofa",3),(21,10,"bloom"),
    (16,13,"tea",2,2),(15,14,"chair"),(18,14,"chair"),(16,16,"bench",3),
    (3,15,"sofa",3),(2,15,"lamp"),(2,18,"box",4),(12,18,"box",2),(20,16,"tank",2)],
    [(7,9,11,18,0),(14,12,19,16,1,COPPER),(2,13,6,15,2,INDIGO)],
    [(7,8,15,8)],notes=[(1,9,("导览","一楼抽奖，二楼拍照，三楼看记录。上楼的扶梯和电梯都在大厅右上方。"))])

studio(2,VIOLET,[
    (1,2,"lamp"),(11,2,"books",3),(16,2,"bloom"),(1,7,"case",2),(3,7,"paper",2),(5,7,"pc"),
    (10,7,"tv",2),(12,7,"study",2),(14,7,"pc"),(15,7,"plant"),
    (18,6,"bench",3),(21,6,"bloom"),(2,11,"case",2),(2,13,"sofa",2),
    (7,16,"box",2),(13,16,"box",2),(17,13,"tv",3),(17,16,"sofa",3),
    (1,16,"box",3)],[(7,11,15,15,1),(16,14,20,16,3,HARBOR),(2,3,4,5,0,HARBOR)],
    cameras=[(6,14,1),(16,14,-1)],curtain=(8,10,7),
    notes=[(12,7,("拍摄单","先从左上方进画廊。前排留给华丽大赛的优胜者，后排可以挂上你选的伙伴照。"))])

studio(3,ICE,[
    (1,2,"plant"),(11,2,"books",3),(16,2,"bloom"),
    (2,7,"tv",3),(5,7,"pc"),(6,7,"pc"),(8,7,"box",2),(13,7,"pen",2),(15,7,"pc"),(17,7,"paper",2),
    (1,11,"box",2),(3,11,"bench",3),(3,14,"tea",2),(5,14,"chair"),(2,14,"chair"),
    (9,14,"chair"),(10,14,"study",3),(13,14,"chair"),
    (17,11,"tv",3),(20,11,"bloom"),(17,14,"sofa",3),(21,16,"box"),(1,16,"plant")],
    [(1,3,3,5,0,INDIGO),(4,3,6,5,0,PINE),(8,12,14,16,2),(16,12,20,15,1,BERRY)],
    [(16,7,16,7)],notes=[(2,7,("记录室","左边是这段旅程的累积记录，右边是现在队伍的资料。"))],
    move={"BEAUTY_1":(4,4)})

studio(4,HARBOR,[
    (1,2,"case",2),(3,2,"books",2),(11,2,"pc"),(12,2,"study",2),(14,2,"tv",2),
    (2,6,"pc"),(3,6,"study",3),(6,6,"pc"),(2,7,"chair"),(5,7,"chair"),
    (12,6,"lamp"),(16,6,"plant"),(19,6,"case",2),(21,6,"books"),
    (2,10,"tv",2),(2,13,"sofa",3),(1,13,"plant"),
    (9,11,"map",4,2),(8,11,"chair"),(13,11,"chair"),(10,10,"chair"),(11,13,"chair"),
    (16,10,"box",2),(18,10,"pc"),(19,10,"paper",2),(19,11,"chair"),
    (16,14,"tea",2),(19,14,"bench",2),(21,14,"bloom"),(1,16,"box",2),(14,16,"box",2)],
    [(7,9,14,14,1,INDIGO),(1,11,5,13,3),(12,7,16,8,0,COPPER)],[(13,6,15,6)])


def portrait(d,x,y,i):
    u=x*16;v=y*16
    tint=[GRAPE,BERRY,PINE,INDIGO,SPICE,HARBOR][i%6]
    d.rectangle((u-3,v-8,u+18,v+11),fill=GOLD if i>=6 else "#bb8969",outline=INK)
    d.rectangle((u,v-6,u+15,v+8),fill=tint[3],outline=tint[1])
    d.polygon([(u+1,v+6),(u+7,v-1),(u+10,v+3),(u+14,v),(u+14,v+7)],fill=tint[1])
    d.ellipse((u+3,v-4,u+6,v-1),fill=PALE)
    if i>=6:d.polygon([(u+12,v+10),(u+12,v+15),(u+14,v+13),(u+17,v+15),(u+17,v+10)],fill=tint[2],outline=INK)
    d.line((u+4,v+10,u+11,v+10),fill=PALE)


def exhibition(d,p):
    for i,pt in enumerate([(5,4),*[(x,2) for x in range(9,19,2)],*[(x,8) for x in range(10,20,2)]]):
        portrait(d,*pt,i)


ROOMS[TV+"2f_gallery"]=Room((1,2,20,13),SPICE,[
    (1,2,"plant"),(2,2,"case",3),(6,2,"lamp"),(8,2,"plant"),(18,2,"plant"),(20,2,"lamp"),
    (4,4,"tray",3),(9,8,"tray",11),(8,8,"bloom"),(20,8,"bloom"),
    (10,6,"bench",3),(14,6,"bench",3),(1,8,"books",2),(4,8,"pc"),(5,8,"study",2),
    (1,13,"bloom"),(5,13,"bloom"),(10,12,"sofa",3),(16,12,"sofa",3),(20,13,"box")],
    [(2,9,4,13,0),(8,3,18,5,1),(9,9,19,11,2,BERRY)],((2,3),(6,2)),
    stands=[(9,2,17,2)],exits=[(3,13,1)],after=exhibition)


def results(d,p):
    for i,(a,b) in enumerate(((3,3),(8,5),(13,3))):
        monitor(d,a,b)
        u=a*16;v=b*16
        for j in (-1,1):
            d.line((u+j*16+4,v+3,u+j*16+10,v+3),fill=GOLD,width=3)
            d.line((u+j*16+7,v,u+j*16+7,v+6),fill=PALE,width=2)


for level,hue in (("global",INDIGO),("group",PINE)):
    ROOMS[TV+"3f_"+level+"_ranking_room"]=Room((1,3,15,10),hue,[
        (1,3,"plant"),(2,3,"tray",3),(6,3,"tv",5),(12,3,"tray",3),(15,3,"plant"),
        (7,5,"tray",3),(1,8,"bench",3),(12,8,"sofa",3),(1,10,"box",2),(14,10,"box",2)],
        [(2,4,4,6,1),(7,6,9,10,0),(12,4,14,6,1)],((3,2),(12,2)),(86,31),
        exits=[(8,10,1)],move={"WORKER":(10,6)},after=results)


def salon(d,p):
    up=p.id.endswith("2f")
    doors(d,5,2,VIOLET)
    if up:
        for x,v in ((10,5),(18,5),(10,10),(18,10)):
            # Linen bolster at the foot of each treatment couch.
            a=x*16;t=v*16
            d.rounded_rectangle((a+5,t+17,a+25,t+24),2,fill="#f7ecd4",outline="#996074")
            d.line((a+7,t+18,a+23,t+18),fill=PALE)
            d.line((a+8,t+22,a+22,t+22),fill="#d197ab")
    else:
        bank(d,12,18,5,VIOLET,screens=(12,18))
        for i,c in enumerate((BERRY,INDIGO,SPICE)):
            a=207+i*40;t=28
            for j in (-1,1):
                d.polygon([(a,t+10),(a+5*j,t+9),(a+8*j,t+22),(a+4*j,t+19),(a+j,t+23)],fill=c[2],outline=INK)
            d.ellipse((a-7,t-1,a+7,t+13),fill=c[3],outline=INK)
            d.ellipse((a-4,t+2,a+4,t+10),fill=GOLD,outline=c[1])
            d.line((a-1,t+4,a+2,t+4),fill=PALE)


ROOMS[CLUB+"1f"]=Room((3,2,27,15),VIOLET,[
    (3,2,"plant"),(7,2,"plant"),(8,2,"tank",3),(12,2,"gallery",7),
    (20,2,"case",2),(22,2,"books",3),(25,2,"lamp"),(27,2,"plant"),
    (11,5,"bloom"),(19,5,"bloom"),(22,4,"tea",2),(24,4,"chair"),
    (3,6,"gallery",3),(6,6,"box",2),(8,6,"gallery",2),
    (4,11,"chair"),(5,10,"tea",2,2),(7,11,"chair"),(9,13,"sofa",3),(12,13,"lamp"),
    (22,8,"box",4),(27,8,"plant"),(22,11,"tea",2,2),(21,11,"chair"),(24,11,"chair"),
    (22,14,"sofa",3),(25,14,"lamp"),(3,15,"box",4),(13,15,"plant"),(17,15,"plant"),(26,15,"box",2)],
    [(13,6,17,9,1),(14,10,16,15,0),(4,9,8,12,2,SPICE),(20,10,25,14,1,SPICE)],
    ((8,2),(21,3),(25,2)),(184,17),move={"BEAUTY":(17,13)},stands=[(4,2,6,2)],desks=[(12,5,18,5)],
    exits=[(15,15,1)],after=salon)
ROOMS[CLUB+"2f"]=Room((3,2,25,14),GRAPE,[
    (3,2,"plant"),(7,2,"bloom"),(8,2,"case",3),(11,2,"sink",2),(13,2,"vials",3),
    (16,2,"sink",2),(18,2,"case",3),(21,2,"bloom"),(22,2,"tank",3),(25,2,"plant"),
    (3,6,"sofa",3),(6,6,"lamp"),(3,9,"tea",2),(5,9,"chair"),(3,13,"box",3),
    (8,5,"partition",1,3),(8,10,"partition",1,3),(20,5,"partition",1,3),(20,10,"partition",1,3),
    (10,5,"bed",2,2),(18,5,"bed",2,2),(10,10,"bed",2,2),(18,10,"bed",2,2),
    (10,8,"vials",2),(18,8,"vials",2),(10,13,"case",2),(18,13,"case",2),
    (22,7,"box",3),(23,10,"herbs",3),(23,13,"bench",3)],
    [(4,3,6,5,0),(13,4,15,12,2),(9,4,12,7,1,PINE),(17,4,20,7,1,PINE),
     (9,9,12,12,1,PINE),(17,9,20,12,1,PINE)],((8,3),(13,3),(18,3),(22,2)),
    move={"RECEPTIONIST_2":(12,11)},stands=[(4,2,6,2)],after=salon)
residences(ROOMS)
