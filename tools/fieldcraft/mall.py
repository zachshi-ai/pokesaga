"""The western gateway of Opelucid. A retail promenade and a separate
hiking trail meet at the one opening in the southern guard rail."""
import numpy as np
from PIL import Image,ImageDraw
from .districts import district,local,notice,shop,fixture,retire,rail,support,row
from .native import coords
from .habitation import (each,init,trim_room,PALETTES,carpet,exhibit,clock,wood,
                         furnish,footprints,doormat,INK,DARK,PALE,GLASS,GOLD)
from .urban import block
from .bungalows import FOLDER
from .tiles import sprite,speckle,surface
from .plan import cells
from .quays import medallion
from .riverways import checkpoint,mark,treeline
from .promenades import opaque
from .east_unova import neighbors

BERRY="#bb5d48"
DARKRED="#7a4346"
SILVER="#cbdbd9"
BLUE="#45638d"
TEAL="#468488"


def logo(d,u,v,small=False):
    d.ellipse((u-11,v-11,u+11,v+11),fill=DARKRED,outline=INK)
    d.ellipse((u-10,v-10,u+10,v+10),fill=BERRY,outline=GOLD)
    d.ellipse((u-5,v-7,u+4,v+1),fill=PALE)
    d.ellipse((u-2,v-5,u+1,v-1),fill=DARKRED)
    d.line((u+3,v-3,u+3,v+2,u-2,v+7,u-4,v+7),fill=PALE,width=3)


def create():
    pic=block(156,108,"cream",shop=True,vents=True)
    d=ImageDraw.Draw(pic)
    d.rectangle((7,33,148,42),fill=DARKRED,outline=INK)
    d.line((8,34,147,34),fill=GOLD)
    for i in (11,14,25,28,39,42,112,115,126,129,140,143):
        d.line((i,36,i-2,40),fill=PALE,width=2)
    for x in (15,48,90,123):
        d.rectangle((x,20,x+17,30),fill="#8299a5",outline=BLUE)
        d.line((x+1,21,x+16,21),fill=SILVER)
        for v in (23,26):d.line((x+3,v,x+14,v),fill="#567889",width=2)
    for i in (7,98):
        for x in range(i,i+51,7):
            d.rectangle((x,70,x+6,81),fill=PALE if (x-i)//7%2 else BERRY,outline=DARKRED)
            d.line((x+1,71,x+4,71),fill=GOLD)
    logo(d,78,38)
    pic.save(FOLDER/"town_gallery.png")


def bicycle(d,u,v,ink):
    for x in (u-8,u+8):
        d.ellipse((x-5,v-5,x+5,v+5),fill=INK)
        d.ellipse((x-3,v-3,x+3,v+3),fill=SILVER)
    d.line((u+8,v,u+4,v-9,u-3,v-9,u-8,v,u,v,u+5,v-9),fill=ink,width=2)
    d.line((u-1,v-1,u-4,v-10),fill=ink,width=2)
    d.line((u+4,v-10,u+6,v-14,u+9,v-14),fill=INK,width=2)
    d.line((u-7,v-11,u-2,v-11),fill=INK,width=2)


def road_markings(pic):
    d=ImageDraw.Draw(pic)
    # A centre stripe interrupted at the forecourt and trail turns.
    for i in range(20,54,2):
        if 34<=i<=40 or 48<=i<=52:continue
        d.line((i*16,248,i*16+17,248),fill="#dce6cb",width=2)
    for x in (566,791):
        for y in (228,236,244,252,260):d.line((x,y,x+31,y),fill="#f3e7c4",width=3)
    for l,r in [(21,48),(52,55)]:
        for y in (13,17):
            v=y*16+8
            if l==21 and y==13:sections=[(22,25),(28,32),(43,45),(47,48)]
            else:sections=[(l,r)]
            for a,b in sections:
                d.line((a*16,v,b*16+15,v),fill="#c3a882",width=2)
                d.line((a*16,v+2,b*16+15,v+2),fill=PALE)
    for x in (43,45,47,49):
        u=x*16
        d.line((u,132,u,149),fill=PALE,width=2)
        d.line((u,132,u+26,132),fill=PALE,width=2)
        bicycle(d,u+15,140,[BERRY,TEAL,BLUE,DARKRED][(x-43)//2])


def grotto(p,x,y,open_mouth=True):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+12
        for j in range(2):
            for i in range(5,-1,-1):
                a=u-54+i*18
                b=v-17*j
                d.polygon([(a,b),(a-4,b-9),(a+4,b-22),(a+18,b-22),(a+23,b-8),(a+19,b)],fill="#9d7055",outline="#624942")
                d.polygon([(a,b-9),(a+5,b-20),(a+14,b-20),(a+6,b-15),(a+3,b-6)],fill="#dfaa68")
                d.line((a+15,b-18,a+18,b-9,a+16,b-3),fill="#80564c",width=3)
        for j in range(2):
            z=v-41+j*4
            d.line((u-51,z,u+52,z),fill="#699050" if j else "#3b6645",width=5)
            for i in range(-50,51,6):
                d.line((u+i,z-3,u+i+2,z,u+i+4,z-3),fill="#9ec26a",width=2)
        if open_mouth:
            d.polygon([(u-14,v),(u-14,v-16),(u-8,v-24),(u+7,v-24),(u+14,v-16),(u+14,v)],fill=DARK,outline="#573e42",width=2)
            d.rectangle((u-11,v-2,u+11,v+3),fill="#c79967")
        else:
            for i in (-7,4,-14):
                d.ellipse((u+i-4,v-8,u+i+5,v+2),fill="#c88851",outline="#724941")
                d.line((u+i-2,v-6,u+i+1,v-6),fill=PALE)
    p.depth.append(paint)
    if open_mouth:medallion(p,x,y,"up")


@district("bw b2","9","lawn","promenade")
def boulevard(p):
    late=p.region=="b2"
    retire(p,"3ae96b5c","c75518af")
    # The slivers on the west edge are outside the two cliff walls.
    # They have no shore and belonged to a separate river scene.
    ph=p.data["physics"]
    if p.wet.any():
        assert coords(p.wet)=={(18,22)}|cells(15,23,15,31)
        p.fixed|=p.wet
        p.wet[:,:]=False
        ph["collision"]=p.fixed.astype(int).tolist()
        ph["water"]=p.wet.astype(int).tolist()
        ph["phenomena"]=[s.replace("4","0") for s in ph["phenomena"]]
    dark=np.array(ph["dark_grass"],bool)
    p.habitat={q:("shade" if dark[q[1],q[0]] else "green") for q in coords(p.encounters)}
    p.underlay[:,:]=True
    p.substrate=lambda _,pic:opaque(pic)
    forest=p.fixed.copy()
    mark(forest,False,(14,12,57,18),(15,9,22,20),(24,7,52,12),
        (32,4,42,7),(22,23,29,25),(43,6,51,11))
    mark(forest,True,(13,17,15,18),(16,9,22,9),(22,23,22,25),
        (24,7,31,7),(43,6,52,7),(52,18,57,18))
    mark(forest,False,(52,18,55,18))
    p.land[6:8,32:43]="promenade"
    p.land[8:10,43:51]="quay"
    p.land[12:14,15:20]="promenade"
    p.land[12:14,52:57]="promenade"
    treeline(p,forest)
    p.rural=True
    p.art["camera_bounds"]=[7*16,0,64*16,32*16]
    p.square("slate",(15,14,57,16))
    p.square("promenade",(16,13,56,13),(16,17,56,17),(16,10,19,20),
        (34,8,41,13),(26,12,27,13),(46,11,46,13),(49,17,51,18),(51,11,51,13))
    p.square("slate",(15,14,20,16))
    p.square("slate",(54,14,57,16))
    p.lane(2,(37,7),(37,13))
    p.lane(2,(26,13),(26,10),(34,10))
    p.lane(2,(41,10),(51,10))
    p.lane(2,(50,18),(50,23),(46,23),(46,21),(39,21),(39,19),(31,19),(22,19),(22,21),k="trail")
    p.lane(2,(31,19),(31,24),(32,25),(32,28),(37,28),k="trail")
    p.lane(2,(50,21),(52,21),(52,25),k="trail")
    p.lane(2,(32,25),(30,26),(26,27),(26,25),k="trail")
    p.lane(2,(24,27),(28,27),k="trail")
    p.lane(2,(37,21),(37,25),(40,25),k="trail")
    p.square("lawn",(36,25,41,25),(43,21,47,21))
    p.verge("lawn",(18,12,19,12),(17,11,18,11))
    p.land[12,17:20]="lawn"
    p.bed("iris",(17,11,18,11))
    p.land[10:12,43:52]="quay"
    shop(p,"gallery",37,7,mat="rose")
    if p.data["unova_anchors"]["side1"]==[33,18]:
        p.data["unova_anchors"]["side1"]=[32,17]
        p.reserved.discard((33,18))
        p.reserved.add((32,17))
        p.guests.discard((33,18))
        p.guests.add((32,17))
    # A single kiosk wall at each end, with the arrow on the trigger.
    p.depth.append(road_markings)
    checkpoint(p,15,15,"left",1)
    checkpoint(p,57,14,"right",2)
    grotto(p,26,25,not late)
    for l,r in [(21,48),(52,55),(28,32),(43,45),(47,50),(23,25)]:
        y=18 if (l,r) in [(21,48),(52,55)] else 12
        rail(p,"fence",(l,y,r,y))
    for x in (18,33,42,54):fixture(p,"lantern",x,12)
    fixture(p,"bench",18,19)
    notice(p,20,12,"向西经过圆筒桥去雪花市，向东是双龙市。")
    fixture(p,"tree_compact",56,12)
    fixture(p,"tree_compact",52,12)
    row(p,"planter",(30,8),(40,8))
    p.bed("rose",(24,8,26,9),(29,9,31,9),(32,8,33,9),(42,8,42,9))
    p.bed("iris",(20,19,20,20),(21,10,22,10),(53,12,55,12))
    fixture(p,"tree_compact",23,11)
    notice(p,35,10,"九号购物中心　沿斑马线向北。买药和精灵球走左侧，招式学习器在右侧。")
    notice(p,48,17,"九号道路　沿南侧草坡一直向西。"+("岩壁前的小径已经封闭。" if late else "经过两棵树之间的缺口，能到修行岩屋。"))
    local(p,44,11,"骑车人","把车停在这里，回来的时候就能避开大路上的人流。",32,"up")
    support(p,cells(43,8,50,8))
    p.linking([(16,15),(21,15),(26,11),(33,11),(37,8),(41,11),(46,11),(51,12),(56,14),(50,18)])
    p.linking([(50,18),(50,22),(46,22),(39,21),(39,19),(31,19),(24,19),(22,21),
               (31,20),(31,23),(32,26),(37,28),(32,26),(28,26),(26,27)])

# Four sales islands, with two staffed tills at the north end. Customers
# approach from the aisles. A drawn counter is a real conversation tile.
SALES=[(6,2,10,"tonic"),(8,9,10,"ball"),(20,9,22,"disc"),(6,13,8,"aid")]
CLOTH={"tonic":TEAL,"ball":BERRY,"disc":"#8773ae","aid":"#4d89ae","welcome":DARKRED}
WALK=[(14,27),(15,24),(15,22),(12,22),(11,17),(7,14),(10,14),(11,11),
      (9,10),(7,6),(7,3),(9,3),(15,4),(21,5),(21,10),(23,12),(18,13),(15,16),(19,22),(16,27)]


def ware(d,u,v,key,seed):
    colors=(TEAL,BERRY,BLUE,"#aa785c","#844263")
    dye=colors[seed%5]
    if key=="disc":
        d.ellipse((u-4,v-4,u+4,v+4),fill="#b0cada",outline=INK)
        d.arc((u-3,v-3,u+3,v+3),160,260,fill=PALE)
        d.ellipse((u-2,v-2,u+2,v+2),fill=dye,outline=INK)
    elif key=="ball":
        d.ellipse((u-4,v-4,u+4,v+4),fill=PALE,outline=INK)
        d.pieslice((u-4,v-4,u+4,v+4),180,360,fill=dye,outline=INK)
        d.rectangle((u-1,v-1,u+1,v+1),fill=PALE,outline=INK)
        d.point((u-2,v-2),fill=PALE)
    elif key=="tonic":
        d.rectangle((u-3,v-3,u+3,v+4),fill=dye,outline=INK)
        d.rectangle((u-2,v-6,u+2,v-4),fill=GOLD,outline=INK)
        d.line((u-2,v-2,u-2,v+1),fill=GLASS)
        d.line((u-2,v,u+2,v),fill=PALE,width=2)
    elif key=="aid":
        d.rounded_rectangle((u-5,v-3,u+4,v+4),1,fill=PALE,outline=INK)
        d.line((u-1,v-2,u-1,v+2),fill=BERRY,width=2)
        d.line((u-3,v,u+1,v),fill=BERRY,width=2)


def case(d,l,y,r,key):
    a,b=l*16,(r+1)*16-1
    v=y*16
    d.rectangle((a,v-4,b,v+15),fill=INK)
    d.rectangle((a+1,v-2,b-1,v+9),fill=SILVER,outline=BLUE)
    d.rectangle((a+2,v+9,b-2,v+14),fill=CLOTH[key])
    d.line((a+1,v-3,b-1,v-3),fill=PALE)
    d.line((a+2,v+10,b-2,v+10),fill=GOLD)
    for j,x in enumerate(range(a+6,b-9,11)):
        ware(d,x,v+3,key,j+y)
    for j in range(a+8,b-5,16):d.point((j,v+12),fill=PALE)
    d.rectangle((b-11,v-8,b-2,v+5),fill=INK)
    d.rectangle((b-10,v-7,b-3,v-2),fill=GLASS,outline=SILVER)
    d.line((b-8,v+1,b-4,v+1),fill=PALE)


def flight(d,l,r,t,b):
    x=l*16;y=t*16;u=(r+1)*16-1;v=(b+1)*16-1
    d.rectangle((x,y,u,v),fill=BLUE,outline=INK)
    for j in range(y+1,v-3,5):
        d.rectangle((x+1,j,u-1,j+2),fill=SILVER)
        d.line((x+1,j,u-1,j),fill="#f1f0dc")
        d.line((x+1,j+3,u-1,j+3),fill="#9199aa")
    for i in (x,u-4):
        d.rectangle((i,y-3,i+4,v),fill=BLUE,outline=INK)
        d.line((i+1,y,i+1,v-3),fill=PALE)


def podium(d,x,y):
    u=x*16;v=y*16
    d.rectangle((u,v-8,u+15,v+14),fill=TEAL,outline=INK)
    d.rectangle((u+2,v-6,u+13,v+8),fill=SILVER,outline=BLUE)
    d.line((u+5,v-2,u+10,v-2),fill=BERRY,width=2)
    d.line((u+4,v+3,u+11,v+3),fill=INK)


@each([350])
def gallery(p):
    p.data["name"]="九号购物中心"
    p.data["merchant_facing"]="down"
    props=[("books",14,1,3),("leaf",5,1),("leaf",12,1,1),("leaf",19,1,1),("leaf",25,1,3),
        ("tea",22,5,3),("leaf",25,5,2),("chart",14,6,3),("leaf",18,8,3),("books",5,8,2),
        ("leaf",25,8,2),("leaf",5,17),("leaf",25,17,3),("sofa",6,20,3),("leaf",5,22),
        ("sofa",22,20,3),("leaf",25,22,3),("leaf",11,22),("books",6,26,3),
        ("leaf",12,26,3),("chart",22,26,3),("leaf",18,26,3)]
    counters=set().union(*(cells(l,y,r,y) for l,y,r,key in SALES),cells(14,21,16,21))
    wall=(cells(5,13,5,13)|cells(9,13,9,15)|cells(12,13,13,15)|cells(17,13,17,15)
          |cells(20,13,22,15)|cells(24,13,25,15)|cells(23,14,23,15))
    wall|=cells(13,21,13,22)|cells(17,21,17,22)
    wall|=footprints(props)|counters
    wall|={(10,24),(20,24)}
    floor=cells(5,1,25,27)|cells(14,28,16,28)
    init(p,(15,26),(4,-1,27,30),floor,wall=wall)
    p.data["physics"]["counter"]=[[int((x,y) in counters) for x in range(p.w)]for y in range(p.h)]
    for x in (10,20):
        exhibit(p,x,24,"一层左侧是药品柜，沿内侧扶梯上二层，西边是精灵球，东边是招式学习器。北墙的两个柜台分别销售营养品和战斗道具。")
    exhibit(p,15,6,"二层　往西选购精灵球，往东选购招式学习器。配送间在右侧的橙色门后。")
    neighbors(p,{(15,20):("服务台","门口的导览牌上写着各个柜台的位置。站在柜台正前方就能选东西。"),
        (19,10):("顾客","哪一招的威力更大呢？和招式的属性比起来，伙伴擅长什么也很重要。"),
        (8,6):("小朋友","等天黑了去洞里探险，我要挑一种适合在暗处用的球。"),
        (17,25):("行人","买了太多东西，车筐都快放不下了。"),
        (5,12):("顾客","这里能买到解除异常状态的药。我每次出远门都来一趟。"),
        (13,2):("顾客","北面有两位店员，一位卖营养饮料，另一位卖对战道具。"),
        (13,24):("顾客","我在这里等刚才上楼买东西的朋友。"),
        (22,18):("旅人","招式学习器太贵了。再打赢几场对战吧。"),
        (12,2):("顾客","多亏了扶梯，我这两大袋东西也能轻松带下楼。"),
        (17,6):("上班族","对战道具在二楼最北边，右手边的柜台。"),
        (20,2):("顾客","我来买生日礼物。逛一圈下来，反倒给自己买了不少。"),
        (9,20):("顾客","靠窗有空位。要不要先坐会儿？")})
    p.linking(WALK)
    def paint(pic):
        theme=PALETTES[2]
        d=trim_room(pic,5,1,25,27,theme,windows=[(5,3),(11,3),(17,3),(22,3)],floor="promenade")
        for y in range(1,13):
            for x in range(5,26):pic.paste(surface("quay",speckle(x,y)%5),(x*16,y*16))
        from .concourse import panel
        # Guide aisle and the side counters all start at the landing.
        carpet(d,(12,3,18,8),theme)
        carpet(d,(14,8,16,10),theme)
        for a,c in [(8,"ball"),(20,"disc")]:
            t=list(theme);t[2]=CLOTH[c]
            carpet(d,(a-1,9,a+3,10),t)
        carpet(d,(13,17,17,20),PALETTES[0])
        carpet(d,(11,23,19,25),theme,1)
        carpet(d,(14,26,16,27),PALETTES[0])
        d.rectangle((5*16,207,26*16-1,255),fill="#b27853",outline=INK)
        for i in range(82,414,8):
            d.rectangle((i,211,i+5,249),fill="#d29c74",outline="#855544")
            d.line((i+1,214,i+1,244),fill="#efbe84")
        for i in (204,248):
            d.rectangle((81,i,414,i+5),fill=INK)
            d.line((82,i+2,413,i+2),fill=PALE,width=2)
        for a,b,t in [(10,11,13),(14,16,10),(18,19,13)]:flight(d,a,b,t,16)
        for a,b in [(5,8),(12,13),(20,25)]:
            if a==5:
                for x in range(5,9):
                    for y in (14,15):pic.paste(surface("promenade"),(x*16,y*16))
                carpet(d,(6,14,8,15),theme)
            else:wood(d,a*16,222,b*16+15,249)
        case(d,14,21,16,"welcome")
        for x in (13,17):
            d.rectangle((16*x,333,16*x+15,367),fill=DARKRED,outline=INK)
            d.line((16*x+5,335,16*x+5,363),fill=GOLD)
        for x in (10,20):podium(d,x,24)
        for x in (21,25):post=16*x+8;d.ellipse((post-4,220,post+4,229),fill=GOLD,outline=INK)
        # Staff door opens toward the upper landing. The down arrow is
        # level with the transfer tile and visible on the way back.
        d.rectangle((363,206,388,241),fill=INK,outline=DARKRED,width=2)
        d.rectangle((365,224,386,238),fill=BERRY,outline=GOLD)
        doormat(d,23,13,1,PALETTES[5])
        furnish(d,theme,props)
        panel(d,227,84,42)
        panel(d,355,404,42,True)
        for x,k in enumerate(("ball","disc","aid")):ware(d,361+x*14,82,k,5+x)
        for l,y,r,k in SALES:case(d,l,y,r,k)
        logo(d,15*16+8,18*16+9)
        logo(d,15*16+8,8*16+13)
        doormat(d,14,28,3,PALETTES[0])
    p.depth.append(paint)


@each([351])
def stockroom(p):
    p.data["name"]="九号购物中心·配送间"
    group=[("books",2,2,2),("books",8,2,3),("work",2,5,2),("leaf",11,6,1),
           ("tea",9,5,2),("chart",3,8,2),("leaf",10,8,2)]
    group.append(("exhibit",2,6,2))
    init(p,(6,7),(1,0,13,11),cells(2,2,11,8)|cells(5,9,7,9),wall=footprints(group))
    neighbors(p,{(6,2):("仓管员","每天清早，第一列货车就会带来新鲜的树果。角落里那件东西你可以带走。")})
    exhibit(p,3,8,"送货单　待装车的货物按目的地分开堆放。")
    p.linking([(5,8),(6,7),(6,3),(11,3),(11,2),(8,6),(3,7),(7,8)])
    def paint(pic):
        theme=PALETTES[4]
        d=trim_room(pic,2,2,11,8,theme,windows=[(6,2)])
        clock(d,77,14)
        carpet(d,(5,6,7,8),theme)
        furnish(d,theme,group)
        from .concourse import dispatch
        dispatch(d)
        doormat(d,5,9,3,theme)
    p.depth.append(paint)
