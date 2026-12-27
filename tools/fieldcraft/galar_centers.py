"""Galar branches retain the two original service queues.
The east bay is a different waiting area in each town.
"""
from .galar_rooms import Room,interior
from .shops import JADE,PEARL,DENIM,RUBY,PLUM,BAMBOO,COIN
from .habitation import clock
from .centers import reception
from .island_care import drinks,service_inlay
from .ohana import tanks

# Town, floor plan, local stock, waiting visitor and the visitor's directions.
BRANCHES={
 "wedgehurst_lab": (JADE,"reading","herbs","研究助手","scientist","在这里能整理盒子里的伙伴。要去研究所的话，出门往左走。"),
 "motostoke_west": (RUBY,"tea","rolls","检票员","man","西边这间离车站近，早班车的乘客刚到。还没吃饭就来我这边坐坐。"),
 "motostoke_south": (COIN,"exhibit","basalt","修理工","expert_m","齿轮磨损的声音最先变化。我那只齿轮儿一听，就知道哪个轴该上油了。"),
 "turffield_main": (BAMBOO,"green","blooms","牧羊人","lass","毛辫羊滚起来的时候，要站在它身侧，别挡在正前面。"),
 "hulbury_main": (DENIM,"tank","catch","船员","sailor","灯塔的灯照不到鱼缸。它们却总是选在灯亮的时候一起转身。"),
 "hammerlocke_west": (PLUM,"reading","stone","城墙测绘员","scientist","西门离城墙最近。要见研究能源的人，沿着城里的主路去中央。"),
 "hammerlocke_central": (RUBY,"exhibit","crystals","记录员","woman","这里有三间中心。你在哪里休息过，回到的就是哪一间。"),
 "hammerlocke_east": (JADE,"green","berry","调查员","ranger","要去东边的道路，先看看包里还有多少解毒药。"),
 "stow_main": (COIN,"reading","shards","遗迹爱好者","ruin_maniac","我喜欢在这里整理拓片。对着窗户，就连石头上最浅的线条也看得清。"),
 "circhester_main": (DENIM,"tea","honey","旅店服务员","woman","从雪地里回来，先给自己倒杯热茶，再去温泉。"),
 "ballonlea_main": (PLUM,"green","herbs","园艺师","lass","这里的灯晚上要关两盏，让蘑菇自己发光。"),
 "spikemuth_main": (PEARL,"exhibit","seals","乐迷","youngster","刚才试音，我的伙伴也跟着唱。我正想问问招式老师，它还能学哪首。"),
 "wyndon_south": (BAMBOO,"tank","seals","候车的学生","schoolkid","竞技场前也有一家中心。这儿离车站近，我和同学约好了在这里碰头。"),
 "wyndon_stadium": (RUBY,"tea","berry","助威队员","man","比赛开始以前，教练总要我们检查一次招式的使用次数。"),
}


def clinic(p):
    key=p.id[6:].replace("_center_","_")
    theme,bay,goods,name,gfx,line=BRANCHES[key]
    right,bottom=p.w-2,p.h-2
    c=right-3
    p.data["hoenn_art"]["field_framing"]={"zoom":1.6}
    r=Room(p,(1,2,right,bottom),theme,[(1,3),(11,2),(c+1,2)],floor="pavers")
    r.entry(6,bottom)
    r.mat((6,4,8,5),0,RUBY)
    r.mat((5,bottom-3,8,bottom-1),2)
    r.plants((1,8),(4,8))
    r.mat((1,6,3,7),0,DENIM)
    r.mat((c-1,5,c+1,6),0,theme)
    r.paint(service_inlay,[(2,7,DENIM,"bag"),(7,5,RUBY,"heart"),(c,6,theme,"book")])
    r.block(6,3,8,3,counter=True)
    r.paint(reception,7,2)
    r.sundries(1,2,3)
    r.desk(1,5,3,1)
    r.plants((4,2),(10,2),(1,bottom),(4,bottom),(9,bottom),kind=1)
    r.pc(11,3)
    r.library(c-2,2,4)
    r.desk(c-2,4,4,kind=0)
    r.paint(clock,14*16,13)
    p.people((7,2),(2,4))
    p.visitor(c,3,"招式老师","expert_m","来整理一下招式吧！")
    p.npcs[-1].update(galar_move_advisor=True)
    p.points((7,4),(2,6),(11,4),(c,5))
    r.wares(1,bottom-2,3,goods)
    blurb={
        "reading":"这本书记录了宝可梦成长时会领悟的招式。在右侧的柜台可以免费回忆。",
        "tea":"杯底垫着一张纸条，上面写着「先休息，再出发」。",
        "green":"花盆边的木签上标着栽种日期。每一行字都是不同的人写的。",
        "tank":"玻璃上贴着一张投喂表。今天的格子里画了一个勾。",
        "exhibit":"这些纪念品都是走完道馆挑战的训练家留下的。"
    }[bay]
    if bay=="reading":
        r.mat((11,8,right-1,bottom-1),2)
        r.library(11,8,4)
        r.library(11,bottom,4)
        r.couch(right-2,9,3)
        p.visitor(13,10,name,gfx,line,"up")
        r.read(12,8,blurb)
    elif bay=="tea":
        r.mat((11,8,right,bottom-1),0)
        r.couch(11,8,4)
        r.desk(12,10,3,0,service=False)
        r.paint(drinks,12,10,3)
        p.visitor(15,10,name,gfx,line,"left")
        r.read(12,10,blurb)
        r.plants((right,8),(right,bottom))
    elif bay=="green":
        r.mat((11,8,right-1,bottom-1),3)
        r.couch(c,10,4)
        r.wares(11,8,3,"blooms")
        r.plants((10,8),(11,11),(right,7),(right,bottom),kind=2)
        p.visitor(c-1,10,name,gfx,line,"up")
        r.read(11,8,blurb)
    elif bay=="tank":
        r.block(11,8,c,8)
        r.paint(tanks,11,8,c-10)
        r.couch(12,bottom-1,4)
        r.plants((10,8),(right,8),(right,bottom))
        r.read(13,8,blurb)
        p.visitor(12,10,name,gfx,line,"up")
    else:
        r.gems(11,8,3,1)
        r.gems(right-2,8,3,2)
        r.mat((11,9,right,bottom-1),3)
        r.couch(c-2,bottom,4)
        p.visitor(right-1,10,name,gfx,line,"up")
        r.read(right-2,8,blurb)


for suffix,(_,bay,*_) in BRANCHES.items():
    town,ward=suffix.rsplit("_",1)
    w,h={"green":(20,14),"reading":(21,14),"tea":(20,14),"tank":(20,14),"exhibit":(21,13)}[bay]
    interior("galar_"+town+"_center_"+ward,w,h,"pavers")(clinic)
