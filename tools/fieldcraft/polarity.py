"""The two approach stairs, the suspended east gallery and the lower mines."""
import math
import numpy as np
from PIL import ImageDraw
from scipy import ndimage

from .ascent import mouth
from .districts import district,notice,local,rail
from .east_unova import neighbors
from .foothills import uplands
from .habitation import each
from .karst import chamber,snug,BEDROCK
from .native import coords
from .pastures import patch
from .promenades import stairs
from .relic import start,trails,marker
from .tiles import surface,speckle

BEDROCK.update({
    "cobalt": ("#161933","#262445","#323259","#3e4878","#516fa1","#69bcdb","#7f8eb8","#627094","#6edfed"),
    "azurite":("#181933","#22203b","#363258","#454574","#606799","#68a2c1","#8480a6","#64678c","#8af1ef"),
    "indigo": ("#141833","#1e2342","#312852","#3d4377","#525c8a","#648aad","#737aa6","#64678a","#8fe6fc"),
})
INK="#283258"
GOLD="#eed780"


def crystal(d,x,y,h=26):
    """A prism and two short outgrowths rooted in a single rock."""
    u=x*16+8;v=y*16+13
    d.ellipse((u-11,v-7,u+11,v+3),fill=INK)
    def point(a,b):return u+round(a*h/28),v+round(b*h/28)
    for a,b,w,l,z in [(0,-2,7,27,2),(-5,-1,4,12,-5),(6,0,4,16,5)]:
        bottom=point(a,b)
        top=point(a+z,b-l)
        left=point(a+z-w,b-l+6)
        right=point(a+z+w,b-l+6)
        lower=point(a-w+1,b-1)
        outer=point(a+w-2,b-1)
        mid=point(a+z,b-l+9)
        d.polygon([bottom,outer,right,top,left,lower],fill="#2d65aa",outline=INK)
        d.polygon([left,mid,bottom,lower],fill="#4598e1")
        d.polygon([left,top,right,mid],fill="#6be2eb",outline="#4076b8")
        d.polygon([left,top,mid],fill="#a9fcfb")
        d.line([mid,bottom],fill="#7edffc")
        d.line([left,lower],fill="#72cedd")
        d.line([left,top],fill="#e8fffa",width=2 if h>22 else 1)
        d.line([point(a+z-1,b-l+9),point(a,b-l+12)],fill="white")
        d.line([bottom,outer],fill=INK)
        d.line([right,outer],fill="#23477e")


def prisms(p,design):
    # The projected models and walkable cells do not coincide. Snap each
    # cluster to the nearest solid shelf with overhead clearance. No
    # overlap with actors, stairs, plaques or projected one-way banks.
    ledge=np.array(p.data["physics"].get("ledge",np.zeros_like(p.fixed)),bool)
    pool=set()
    for x,y in coords(p.fixed&ndimage.binary_dilation(p.dry,iterations=2)):
        if y<1 or not p.fixed[y-1,x] or ledge[y,x]:continue
        if any((a,b) in p.reserved|p.ports for a in range(x-1,x+2) for b in range(y-1,y+2)):continue
        pool.add((x,y))
    placed=[]
    for i,(sx,sy) in enumerate(design):
        if not pool:break
        x,y=min(pool,key=lambda q:((q[0]-sx)**2+(q[1]-sy)**2,q))
        if math.hypot(sx-x,sy-y)>3.6:continue
        h=27 if i%3==0 else 19 if i%3==1 else 23
        placed.append([x,y,h])
        pool={q for q in pool if math.hypot(x-q[0],y-q[1])>=3}
    def gems(pic):
        d=ImageDraw.Draw(pic)
        for x,y,h in placed:crystal(d,x,y,h)
    p.depth.append(gems)
    p.art["charge_shards"]=placed


@district("bw b2","chargestone")
def west(p):
    p.data["name"]="电气石洞穴·南麓"
    start(p,(11,23))
    rock=patch(p,(7,14,16,22),(13,23,14,24),(3,20,6,22),(17,20,19,22),(13,28,14,29))
    clear=np.zeros_like(p.dry)
    uplands(p,p.dry.copy(),clear,clear,clear,rock)
    p.land[p.dry]="lawn"
    p.lane(3,(7,31),(7,26),(11,26),(11,20))
    p.lane(3,(17,31),(17,26),(11,26))
    p.square("trail",(11,19,11,19))
    stairs(p,6,8,30,31)
    stairs(p,16,18,30,31)
    notice(p,9,24,"两条石阶都通往六号道路。进洞后穿过吊桥，从东面的矿梯下去。看到蓝白色的晶簇，就离梯口不远了。")
    p.depth.append(lambda pic:mouth(pic,11,19,hue="#bdc0c4"))
    prisms(p,[(8,19),(14,20),(18,22),(13,29),(4,24)])
    if p.region=="bw":
        # Keep a return possible from a legacy save inside the cave.
        p.art["silk_screen"]=[11,19]
        p.data.setdefault("unova_staging",{})["u1_web"]={"story":[10,21]}
        next(w for w in p.warps if w["at"]==[11,19])["to"].update(
            unova_requires=["u1_web"],unova_denied="洞口缠着带电的蛛丝。先到帆巴市见白露，再到洞前找菊老大。")
    else:
        local(p,16,24,"矿工","越靠近晶簇，头发越容易竖起来。过了吊桥记得在东边找楼梯。",64)
    p.linking([(7,31),(7,26),(11,23),(11,20),(17,26),(17,31)])


def gallery(pic,p):
    """A two-person suspension bridge over the chasm, held by four
    anchor posts. Keep both ends and both walkable lanes level."""
    d=ImageDraw.Draw(pic)
    left,right=39*16,58*16
    top=41*16
    assert p.dry[41:43,39:58].all() and not p.dry[40,39:58].any()
    d.rectangle((left,top-14,right-1,top+53),fill="#171831")
    for i in range(left,right,8):
        j=abs(i-left-(right-left)//2)
        k=round(4*(j/152)**2)
        t=top+2-k
        d.rectangle((i,t,i+7,t+31),fill="#986057",outline="#372942")
        d.rectangle((i+1,t+1,i+5,t+29),fill="#bf8b62")
        d.line((i+1,t+1,i+1,t+29),fill="#eed290")
        d.line((i+4,t+8,i+4,t+23-j%6),fill="#aa7a5b")
        for y in [t+2,t+28]:d.point((i+3,y),fill=INK)
    for y in [top-3,top+31]:
        for x in range(left,right+1):
            z=(x-left-152)/152
            v=y-round(z*z*19)
            d.line((x,v,x,v+3),fill="#33263a")
            d.point((x,v+1),fill=GOLD)
            if x%16==0:
                d.line((x,v+3,x,y+6),fill="#473243",width=2)
                d.line((x,v+3,x,y+3),fill="#dda76b")
        for x in [left,right]:
            d.rectangle((x-5,y-27,x+5,y+5),fill="#775055",outline=INK)
            d.line((x-3,y-24,x-3,y+2),fill="#cc966c",width=2)
            d.rectangle((x-6,y-30,x+6,y-19),fill=GOLD,outline=INK,width=2)
            d.line((x-3,y-28,x+2,y-28),fill="#ffffcf")


@each([195])
def overhead(p):
    p.data["field_evolution"]="magnet"
    p.data["name"]="电气石洞穴·吊桥层"
    start(p,(7,59))
    p.art["field_framing"]={"zoom":1.75}
    if p.region=="bw":
        # The two visitors share one old X/Z. Separate them at the
        # first landing. N waits across the cave, before the city exit.
        p.data.setdefault("unova_staging",{})["u1_cave_n"]={
            "story":[73,9],"guest1":[8,45],"guest2":[10,45],
            "lines":{"guest1":"吊桥在东面。沿着左边的支道爬上去，再从北边绕过来。",
                     "guest2":"刚才有个戴帽子的男生往吹寄市出口去了。他好像在等你。"}}
        next(w for w in p.warps if w["at"]==[75,5])["to"].update(
            unova_requires=["u1_cave_n"],unova_denied="N 在出口南边的蓝晶石旁等你。")
    trails(p,[(7,59),(8,51),(16,45),(17,39),(21,29),(18,22),(20,15),(28,11),(37,26),
              (37,41),(57,41),(59,40),(67,47),(67,50),(61,43),(59,24),(56,5),(72,8),(75,6)],
              [(21,42),(21,39),(25,54)])
    chamber(p,"cobalt",{(66,50):False,(22,42):False,(55,5):False,(75,5):True})
    p.depth.append(lambda pic:gallery(pic,p))
    marker(p,9,54,"北面上坡，往东到吊桥。下来时从西侧跳下台阶就能回到洞口。")
    marker(p,68,46,"东矿梯通往地下。过了地下长廊，北边的矿梯通往吹寄市出口。")
    marker(p,73,7,"北出口 · 吹寄市。向西是北矿梯。")
    prisms(p,[(16,45),(13,52),(9,40),(11,22),(28,10),(45,13),(37,36),(60,5),
              (54,20),(58,26),(63,43),(54,50),(67,50),(70,9),(76,9),(43,21),(58,14)])


@each([196])
def under(p):
    p.data["field_evolution"]="magnet"
    p.data["name"]="电气石洞穴·地下长廊"
    start(p,(60,50))
    trails(p,[(60,50),(59,49),(56,43),(41,53),(31,44),(24,42),(42,37),
              (36,21),(44,8),(42,8),(52,5)])
    chamber(p,"azurite",{(23,42):True,(61,50):True,(53,5):True,(41,8):False})
    marker(p,59,48,"东矿梯 · 沿坑道向北。岔路西边是补给点，最深处的蓝色梯口通往晶簇底层。")
    marker(p,43,6,"左边还可以下到矿井底层。右边上楼就是吹寄市一侧的出口。")
    neighbors(p,{(40,52):("采矿兄弟","西梯上方有一段落差，能从那边跳回入口。"),
                 (41,52):("采矿兄弟","从这儿往北走，路再怎么拐也别忘了朝北。见到两架梯子就往右。")})
    prisms(p,[(51,6),(55,13),(36,21),(28,44),(44,53),(55,50),(43,16),(43,4),
              (39,14),(47,37),(44,43),(48,17),(52,28),(53,17)])


@each([197])
def foot(p):
    p.data["field_evolution"]="magnet"
    p.data["name"]="电气石洞穴·晶簇底层"
    start(p,(8,7))
    trails(p,[(8,7),(7,21),(8,35),(10,34),(16,48),(20,34),(25,30),(24,5)])
    chamber(p,"indigo",{(9,7):True})
    marker(p,8,5,"沿晶簇向南，两条路在尽头相接。这里的磁场会让三合一磁怪和朝北鼻在洞内升级时进化。")
    prisms(p,[(16,41),(11,36),(16,47),(5,30),(17,30),(7,8),(22,44),(27,8),
              (21,5),(14,22),(9,15),(8,28)])
