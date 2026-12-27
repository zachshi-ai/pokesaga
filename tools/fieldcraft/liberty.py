"""Two eras of the lighthouse. The entrance is the same on foot,
the scheduled crossing only runs during the second visit to Unova."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .native import coords
from .plan import VECTORS,cells
from .tiles import sprite,surface,speckle
from .districts import fixture,notice,rail,row,support,local
from .habitation import each,init,exhibit,trim_room,PALETTES,carpet,furnish,footprints,doormat,stair
from .relic import start
from .pastures import patch
from .east_unova import neighbors,anchor_mark
from .frontage import lamp
from .karst import snug

INK="#364056"
SEA="#4776a1"
BLUE="#4e7195"
CREAM="#fff0c6"
PLASTER="#d4dacf"
LIGHT="#fdf6d8"
SLATE="#8a9cac"
AMBER="#edb54f"
WINE="#924e45"


def boarding(p,at,landing,facing):
    w=next(t for t in p.warps if t["source_warp"]=="liberty_ferry")
    old=tuple(w["at"])
    for entry in (p.ports,p.targets,p.reserved):
        entry.discard(old);entry.add(at)
    w["at"]=list(at)
    w["to"].update(at=list(landing),facing=facing)
    assert at!=p.spawn and at not in p.guests


def lens(d,u,v):
    for k in range(4):
        dx=17-k*3
        y=v-29-k*4
        d.rounded_rectangle((u-dx,y,u+dx,y+5),radius=2,fill=BLUE,outline=INK)
        d.line((u-dx+2,y+1,u+3,y+1),fill="#81a9c2")
    d.rectangle((u-14,v-25,u+14,v-2),fill=INK)
    for x,w in [(-13,5),(-6,12),(8,5)]:
        d.rectangle((u+x,v-23,u+x+w-1,v-6),fill=AMBER)
        d.rectangle((u+x,v-20,u+x+w-1,v-12),fill="#ffdf79")
        d.line((u+x,v-16,u+x+w-1,v-16),fill=CREAM,width=4)
        d.line((u+x,v-9,u+x+w-1,v-9),fill="#c27a47",width=2)
    d.rectangle((u-2,v-48,u+2,v-40),fill=AMBER,outline=INK)
    d.ellipse((u-3,v-50,u+3,v-45),fill="#db5846",outline=INK)
    d.line((u-1,v-49,u+1,v-49),fill=LIGHT)
    for x,w,y in [(u-20,41,v-6),(u-18,37,v-1)]:
        d.rectangle((x,y,x+w-1,y+6),fill=BLUE,outline=INK)
        d.line((x+1,y+1,x+w-2,y+1),fill=PLASTER)
    for x in range(u-20,u+21,5):d.line((x,v-14,x,v-6),fill=INK,width=2)
    d.line((u-20,v-14,u+20,v-14),fill=INK,width=2)
    d.line((u-20,v-15,u+20,v-15),fill=LIGHT)


def lighthouse(pic,x,y):
    u=x*16+8;v=y*16
    d=ImageDraw.Draw(pic)
    # The light, round stairwell, lower terrace and recessed porch all
    # share an axis with the one usable entrance.
    d.rounded_rectangle((u-68,v-49,u+67,v+2),radius=9,fill="#54745d")
    d.rounded_rectangle((u-62,v-54,u+62,v-4),radius=5,fill=SLATE,outline=INK,width=2)
    d.rectangle((u-60,v-28,u+60,v-7),fill=PLASTER,outline=BLUE)
    for i in [-1,1]:
        a=u+i*46
        for j in [-5,5]:
            d.rectangle((a+j-3,v-24,a+j+3,v-12),fill=BLUE,outline=INK)
            d.line((a+j-2,v-22,a+j-2,v-16),fill="#91c8d0",width=2)
            d.line((a+j-3,v-17,a+j+3,v-17),fill=PLASTER)
    for j in range(4):
        w=64-2*j
        d.rectangle((u-w,v-34-j*6,u+w,v-28-j*6),fill=BLUE,outline=INK)
        d.line((u-w+2,v-33-j*6,u+w-2,v-33-j*6),fill="#93b6c6",width=2)
    for j in range(80):
        half=20+j//11
        b=v-84+j
        colors=([INK,SLATE,PLASTER,LIGHT,PLASTER,SLATE,BLUE,INK] if j not in range(17,31)
                else [INK,"#98484c","#da6451","#ff9778","#dd6b53","#b64e49","#934950",INK])
        stops=[-half,-half+2,-half+6,-half+12,4,half-10,half-4,half-1,half+1]
        for k,c in enumerate(colors):d.line((u+stops[k],b,u+stops[k+1]-1,b),fill=c)
    for j in [0,31,51,72]:
        w=23+j//11
        d.rectangle((u-w,v-85+j,u+w,v-80+j),fill=SLATE,outline=INK)
        d.line((u-w+1,v-84+j,u+w-1,v-84+j),fill=LIGHT)
    for dx,dy in [(0,-74),(-13,-43),(0,-43),(13,-43)]:
        d.rounded_rectangle((u+dx-3,v+dy-4,u+dx+3,v+dy+6),radius=2,fill=BLUE,outline=INK)
        d.line((u+dx-1,v+dy-1,u+dx,v+dy+3),fill="#9bdae0",width=2)
    lens(d,u,v-86)
    d.rounded_rectangle((u-15,v-31,u+15,v-1),radius=3,fill=BLUE,outline=INK)
    d.rectangle((u-11,v-26,u+11,v-1),fill=AMBER,outline=INK)
    d.rectangle((u-8,v-23,u+8,v-1),fill="#273353",outline=INK)
    d.line((u-14,v-29,u+14,v-29),fill=LIGHT)
    for j in [-20,20]:lamp(d,u+j,v-17)
    for j in range(3):
        d.line((u-11-j*2,v+j*3,u+11+j*2,v+j*3),fill=BLUE,width=3)
        d.line((u-11-j*2,v-1+j*3,u+11+j*2,v-1+j*3),fill=LIGHT)


def bulkhead(pic,p,edge):
    # A stone sea wall, not a surf entrance. Its outside edge is solid,
    # the complete loop on the inside is walkable.
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(edge)):
        u=x*16;v=y*16
        pic.paste(surface("quay",speckle(x,y,8)%8),(u,v))
        for dx,dy in VECTORS:
            if p.inside((x+dx,y+dy)) and (p.dry[y+dy,x+dx] or edge[y+dy,x+dx] or p.land[y+dy,x+dx]!="sea"):continue
            a=u+8+(7 if dx==1 else -8 if dx else 0)
            b=v+8+(7 if dy==1 else -8 if dy else 0)
            for j,c in enumerate((INK,BLUE,SLATE,PLASTER,LIGHT)):
                d.line((a-(8 if dx==0 else 0)-j*dx,b-(8 if dy==0 else 0)-j*dy,
                        a+(7 if dx==0 else 0)-j*dx,b+(7 if dy==0 else 0)-j*dy),fill=c)
        if y+1<p.h and p.land[y+1,x]=="sea":
            d.rectangle((u,v+16,u+15,v+22),fill=BLUE,outline=INK)
            d.line((u+2,v+17,u+2,v+20),fill=SLATE)
            d.line((u,v+23,u+4,v+24,u+10,v+23,u+15,v+23),fill="#96e5df")


def gangway(pic):
    d=ImageDraw.Draw(pic)
    # Gold hull and white wheelhouse match the liner moored in Castelia.
    for n,c in enumerate((INK,BLUE,"#71604a","#c78434",LIGHT,INK,AMBER)):
        j=n*2
        d.polygon([(3,121+j),(88,121+j),(106,127+j),(110,141+j),(102,152+j),(1,152+j)],
                  fill=c,outline=INK)
    d.polygon([(5,117),(70,117),(94,119),(110,137),(91,151),(5,151)],fill=AMBER,outline=INK)
    d.line((4,118,83,118,95,121,108,136,94,148,4,148),fill=CREAM,width=3)
    d.rectangle((18,113,84,143),fill=SLATE,outline=INK,width=2)
    d.rectangle((21,96,79,133),fill=PLASTER,outline=INK,width=2)
    for j in range(8):
        u=25+7*j
        d.rectangle((u,121,u+4,128),fill=INK)
        d.line((u+1,122,u+1,126),fill=BLUE)
    d.polygon([(17,115),(22,93),(73,93),(83,100),(83,114)],fill=LIGHT,outline=INK)
    d.rectangle((24,96,46,110),fill=AMBER,outline=WINE)
    d.rectangle((51,96,74,110),fill=SLATE,outline=BLUE)
    for j in range(3):
        d.line((55,99+j*4,71,99+j*4),fill=INK,width=2)
    d.rectangle((29,82,37,103),fill=INK)
    d.rectangle((30,86,36,101),fill=WINE)
    d.line((32,87,32,99),fill="#fb8670",width=2)
    for u in [11,84,95]:
        d.ellipse((u-4,134,u+5,143),fill=WINE,outline=INK)
        d.ellipse((u-1,137,u+2,140),fill=LIGHT)
    for u in [5,20,91,101]:
        d.ellipse((u,149,u+6,160),fill=INK,outline=BLUE)
        d.line((u+1,151,u+1,156),fill=SLATE)
    d.line((3,168,38,168,42,170,83,170,88,168,104,168),fill=LIGHT)
    for y in (11*16-3,14*16):
        d.line((0,y+1,8*16,y+1),fill=INK,width=3)
        d.line((0,y,8*16,y),fill="#f6be74")
        for i in (0,3,6):
            u=i*16+6
            d.rectangle((u-3,y-8,u+3,y+5),fill=WINE,outline=INK)
            d.ellipse((u-4,y-9,u+4,y-4),fill=AMBER,outline=INK)
            d.line((u-2,y-7,u+1,y-7),fill=LIGHT)


@each([235])
def island(p):
    later=p.region=="b2"
    land=patch(p,(0,11,9,13),(10,4,22,8),(8,6,24,23),(8,9,27,10),
               (5,11,30,20),(8,10,30,10),(3,17,28,23),(2,19,7,22),(7,21,27,26),
               (10,23,26,28),(11,28,25,29),(13,29,23,30))
    deck=patch(p,(0,11,8,13))
    sea_lip=ndimage.binary_dilation(land)&~land
    tower=patch(p,(12,16,20,18),(13,15,19,15),(15,12,17,14),(12,19,15,19),(17,19,20,19))
    open_ground=land&~tower
    p.dry=open_ground
    p.fixed=~p.dry
    p.hard=coords(p.fixed)
    p.data["physics"]["collision"]=p.fixed.astype(int).tolist()
    p.data["spawn"]=[4,12]
    p.spawn=(4,12)
    if later:boarding(p,(1,12),(21,12),"right")
    else:p.data["unova_script_links"]=["unova_bw_zone_36"]
    start(p,(4,12),[(16,24),(15,24),(17,24),(6,12),(19,21),(22,24)])
    if p.hard&(p.reserved|p.arrivals):raise ValueError((p.id,"under tower",p.hard&(p.reserved|p.arrivals)))
    p.base=p.path="lawn";p.land[:]="lawn"
    p.path="promenade";p.land[~land]="sea"
    p.land[sea_lip]="quay";p.land[tower]="pavers"
    p.land[deck]="teak"
    p.substrate=lambda _,pic:fill(pic,p,sea_lip)
    p.art["field_framing"]={"zoom":1.30,"views":[[16,21,10,9,79]]}
    p.lane(3,(10,12),(10,10),(25,10),(25,24),(22,26),(11,26),(10,25),(10,12))
    p.lane(3,(16,19),(16,26))
    p.lane(2,(25,14),(28,14),(28,18),(25,18))
    p.lane(2,(10,21),(4,21),(4,19),(6,19))
    p.lane(2,(10,8),(13,8),(13,6),(20,6),(20,10))
    p.square("teak",(0,11,8,13))
    p.square("promenade",(13,20,19,21),(13,25,19,26))
    p.linking([(2,12),(5,13),(10,13),(10,10),(14,6),(20,7),(25,10),(27,18),(25,24),
               (17,26),(16,20),(10,23),(4,21),(10,15)])
    support(p,{(16,11)})
    rail(p,"fence",(0,11,0,13))
    fixture(p,"fountain",17,8,width=3,depth=2)
    row(p,"tree",(11,6),(22,6),(27,11),(29,11),(6,18),(4,18),
        (8,25),(13,29),(15,29),(20,29),(22,29),width=2,depth=1)
    for x,y in [(14,21),(18,21),(23,14),(25,9)]:
        if (x,y) not in p.reserved:fixture(p,"streetlamp",x,y,width=1)
    rail(p,"hedge",(12,15,12,15),(21,15,22,15),(13,13,14,13),(18,13,19,13))
    rail(p,"fence",(6,16,8,16),(26,20,28,20),(6,23,7,23))
    notice(p,8,10,"自由庭园岛。北边绕过喷泉，南边绕过花园，两条路都到灯塔。回飞云请找白帽水手。" if not later
           else "自由庭园岛。北边有喷泉，南边有花园。西边栈桥上的船锚标记通往飞云市。")
    notice(p,20,21,"灯塔。北墙的楼梯通往地下室。")
    p.bed("rose",(13,4,19,4),(14,5,18,5),(12,12,13,14),(19,12,21,14),(13,22,14,23),(18,22,19,23))
    p.bed("iris",(21,7,23,8),(21,16,23,19),(5,14,7,15),(25,21,28,22),(12,28,23,30),(3,19,6,20))
    p.bed("mix",(7,17,8,18),(8,7,10,8),(27,15,27,17),(29,15,30,17),(12,23,13,24),(19,23,20,24))
    neighbors(p,{(6,12):("水手","西边的船锚就是登船点。踩上去就回飞云港了。" if later else "船就停在这里，回飞云港时叫我。"),
        (7,17):("游客","我喜欢站在花园看船靠岸。"),(23,29):("摄影师","从这儿往北看，刚好能让灯塔落在两排树的中间。"),
        (25,20):("园丁","白花那边是花园，红花正对着塔门。"),(29,12):("旅客","这边是背风处，听得见喷泉的水声。"),
        (20,10):("警员","沿小路往右，再往南走，就能绕到灯塔门前。")})
    p.depth.append(lambda pic:lighthouse(pic,16,19))
    if later:p.depth.append(anchor_mark(1,12))


def fill(pic,p,sea_lip):
    pic.putalpha(255)
    bulkhead(pic,p,sea_lip)
    gangway(pic)
    return pic


def tower_landing(d,x,y,top):
    u=x*16+8;v=y*16
    d.rectangle((u-12,v-4,u+12,v+17),fill=INK)
    for j in range(4):
        c=[CREAM,AMBER,"#a9825d","#71585a"][j if top else 3-j]
        d.line((u-7,v+2+j*4,u+7,v+2+j*4),fill=c,width=3)
    for a in (u-11,u+10):d.line((a,v-4,a,v+15),fill=SLATE,width=2)
    d.line((u-4,v+10,u,v+6,u+4,v+10),fill=INK,width=3)
    d.line((u-4,v+9,u,v+5,u+4,v+9),fill=LIGHT)


def helm(d,x,y):
    u=x*16+8;v=y*16+5
    d.ellipse((u-13,v-13,u+13,v+13),fill=BLUE,outline=INK)
    for a,b in [(12,0),(0,12),(9,9),(9,-9)]:
        d.line((u-a,v-b,u+a,v+b),fill=AMBER,width=2)
    d.ellipse((u-9,v-9,u+9,v+9),outline=AMBER,width=2)
    d.ellipse((u-3,v-3,u+3,v+3),fill=CREAM,outline=WINE)


@each([236])
def gallery(p):
    p.data["name"]="自由庭园岛·灯塔回廊"
    theme=PALETTES[2]
    pieces=[("leaf",5,2),("books",10,2,2),("chart",5,7,2),("books",10,7,2),
            ("work",5,12,2),("leaf",11,12),("tank",5,16,2),("gallery",10,16,2),
            ("sofa",10,20,2),("leaf",5,22),("leaf",11,22)]
    rooms=cells(5,2,11,4)|cells(5,7,11,14)|cells(5,16,11,22)|cells(8,1,8,17)|cells(7,23,9,23)
    init(p,(8,21),(3,0,14,26),rooms,wall=footprints(pieces),
         anchors=[(8,10),(6,10),(10,10),(6,21),(9,17),(10,18)])
    p.art["field_framing"]={"zoom":1.7}
    p.linking([(7,22),(9,22),(8,20),(8,14),(8,12),(8,7),(8,2)])
    exhibit(p,5,7,"海图上的白线从飞云市的自由码头起航，一直画到岛西的栈桥。")
    exhibit(p,10,16,"画里的灯室在日落时亮起。守塔人在窗边摆了一只空盘子。")
    exhibit(p,5,12,"值班日志：下班时总能看见一串小脚印，从地下室一直延伸到海图下。")
    def paint(pic):
        d=trim_room(pic,5,2,11,22,theme,windows=[(6,2),(9,1)])
        for y,h in [(5,2),(15,1)]:
            for x,r in [(5,7),(9,11)]:
                a,b,c,v=x*16,y*16,r*16+15,(y+h)*16-1
                d.rectangle((a,b,c,v),fill=INK)
                d.rectangle((a+2,b+4,c-2,v-4),fill=BLUE,outline=SLATE)
                d.line((a,b,c,b),fill=PLASTER,width=2)
                for q in range(a+6,c,10):d.line((q,b+3,q,v-5),fill=SLATE,width=2)
                for q in (a+1,c-2):d.line((q,b,q,v),fill=INK,width=3)
            for j in range(y*16,(y+h)*16,4):
                d.line((128,j,143,j),fill=INK,width=3)
                d.line((128,j+2,143,j+2),fill=CREAM)
            for u in [118,154]:lamp(d,u,(y+h)*16-2)
        carpet(d,(7,17,9,21),theme,1)
        carpet(d,(7,9,9,11),theme)
        helm(d,8,10)
        furnish(d,theme,pieces)
        tower_landing(d,8,1,True)
        doormat(d,7,23,3,theme)
    p.depth.append(paint)


@each([237])
def retreat(p):
    p.data["name"]="自由庭园岛·守灯室"
    theme=PALETTES[0]
    pieces=[("tea",1,4,2),("books",6,3,2),("leaf",1,9),("bed",6,6)]
    init(p,(4,8),(0,0,10,13),cells(1,3,7,9)|cells(3,10,5,10),wall=footprints(pieces),
         anchors=[(3,6),(2,7),(6,8),(4,3),(5,6),(2,8)])
    p.art["field_framing"]={"zoom":1.85}
    p.linking([(3,9),(4,9),(5,9),(5,5),(4,4),(2,6)])
    exhibit(p,1,4,"小盘子里剩下几粒点心屑，旁边还有一只矮凳。")
    exhibit(p,6,3,"守灯人的笔记　「岛上的灯每夜都亮着，船和小家伙都能找到回来的路。」")
    exhibit(p,6,6,"被子上还留着两个小小的凹印。")
    def paint(pic):
        d=trim_room(pic,1,3,7,9,theme,windows=[(3,3)])
        carpet(d,(3,5,5,7),theme,1)
        furnish(d,theme,pieces)
        from .workbench import lamp as desk_lamp
        desk_lamp(d,40,71)
        # Eight-point compass in the rug echoes the lower gallery.
        d.ellipse((59,91,85,117),fill=SLATE,outline=CREAM)
        for i in range(4):
            dx,dy=[(1,0),(0,1),(-1,0),(0,-1)][i]
            d.polygon([(72-4*dy,104+4*dx),(72+dx*12,104+dy*12),
                       (72+4*dy,104-4*dx)],fill=CREAM if i!=3 else "#ffad63")
        d.ellipse((69,101,75,107),fill=SLATE,outline=CREAM)
        doormat(d,3,10,3,theme)
    p.depth.append(paint)
