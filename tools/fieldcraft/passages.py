"""Avenue lobbies and their upper floors. Keep both entrances of
each stair on the same landing and post the directory along the way."""
from PIL import ImageDraw
from .kalos import quarter,pin,threshold,resident
from .pavillon import room,doors,furniture,note,rug,INK,GOLD,PALE
from .maisons import till,counter,zones
from .richissime import U,D,L,R
from .plan import cells
from .districts import support
from .coronation import field_lines


def guide(p,x,y,job,gfx,name,text,face=D):
    resident(p,x,y,gfx,name,text,face)
    p.npcs[-1]["lumiose_job"]=job


for n,x,y in [(86,18,8),(91,5,7),(144,17,8)]:
    target="zone_"+str(n+1)
    source="zone_"+str(n)
    side=L if x<10 else R
    threshold(source,target,x,y,side)
    threshold(target,source,x,y,side)

for n in (111,114):
    first,second,top=["zone_"+str(i) for i in range(n,n+3)]
    threshold(first,second,19,7,R)
    doors(second,(first,19,7,R),(top,5,7,L))
    threshold(top,second,5,7,L)


def desk(p,x,y,w=5):
    till(p,x-w//2,y,x+w//2)
    counter(p,(x-w//2,y,x+w//2,y))
    p.linking([(x,y+1)])


def lobby(p,name,x=11):
    p.data["name"]=name
    pin(p,spawn=(x,15))


def upper(p,name,x,y=8):
    p.data["name"]=name
    pin(p,spawn=(x,y))


@quarter("zone_86",kind="inside")
def technique(p):
    lobby(p,"南侧大道・战术研究室")
    room(p,(5,6,18,12),(7,13,16,15),(10,16,12,17),(9,4,14,5),
         tone=1,windows=[(6,6,2),(10,4,4)])
    rug(p,(10,11,12,15),(6,8,9,11),pattern=1)
    desk(p,11,9)
    furniture(p,("shelf",5,6,3),("green",5,12),("green",17,6),
        ("tv",10,4,4),("display",15,10,3),("tea",7,10,2),
        ("sofa",7,8,2),("sofa",14,14,3),("seat",7,14),("green",16,15))
    guide(p,11,8,"claw","lass","新星训练家","我的搭档特别慢，偶尔却能抢在对方前面出招。")
    resident(p,8,14,"youngster","训练家","二楼在柜台右手边。问问楼上的大叔，他很擅长把握扔球的机会。",L)
    note(p,16,10,"战术室　二楼展出两种球。选对回合，抛球就会更有把握。")
    p.linking([(11,16),(11,10),(16,11),(17,8)])


@quarter("zone_87",kind="inside")
def timing(p):
    upper(p,"南侧大道・精灵球研究室",16)
    room(p,(6,5,16,14),(17,7,18,12),(4,9,5,12),tone=1,windows=[(7,5,3),(13,5,2)])
    rug(p,(7,9,13,11),(15,8,17,9),tone=5)
    furniture(p,("work",6,5,3),("shelf",10,5,3),("green",16,5),
         ("display",7,8,2),("display",12,8,2),("sofa",8,13,4),("green",6,14),
         ("green",16,14),("chart",4,9,2),("desk",14,12,2))
    guide(p,10,8,"timing","man","收藏家","一边是先机球，一边是计时球。同一场对战，它们最有用的时机可不一样。")
    note(p,8,8,"先机球　第一回合试试。")
    note(p,12,8,"计时球　经过的回合越多，越容易抓到。")
    p.linking([(17,8),(10,9),(12,9),(8,9),(11,12)])


@quarter("zone_91",kind="inside")
def skaters(p):
    p.data["name"]="南侧大道办公楼・滑轮接待处"
    pin(p,spawn=(11,15),side1=(11,10))
    room(p,(5,7,18,13),(8,5,16,6),(8,14,15,15),(10,16,12,17),
         windows=[(8,5,3),(13,5,3)],tone=0,floor="promenade")
    rug(p,(10,11,13,15),pattern=1)
    desk(p,15,9,3)
    furniture(p,("green",5,13),("green",17,7),("green",18,13),("shelf",8,5,3),
        ("chart",13,5,3),("display",6,11,2),("sofa",14,13,3))
    def lanes(pic):
        d=ImageDraw.Draw(pic)
        for x in [8,9]:
            u=x*16+5
            d.rounded_rectangle((u,129,u+4,201),2,fill="#74b3a7",outline="#397883")
            for v in [139,163,187]:
                d.line((u-2,v,u+2,v-5,u+6,v),fill=PALE,width=2)
    p.depth.append(lanes)
    resident(p,15,8,"clerk","前台","想学平行滑行？入口地毯那头的滑轮手就是老师。楼上的人负责画道路图。")
    note(p,7,11,"用两条色带标出的练习道，终点离楼梯口还有一段缓冲。")
    p.linking([(11,16),(11,11),(8,12),(8,8),(6,7),(15,10)])


@quarter("zone_92",kind="inside")
def planners(p):
    upper(p,"南侧大道办公楼・制图室",7)
    room(p,(5,7,8,10),(8,5,18,13),(9,14,15,14),(12,4,16,5),
        tone=0,windows=[(9,5,2)])
    rug(p,(10,8,16,12),pattern=1)
    furniture(p,("chart",12,4,5),("green",9,5),("green",18,5),("green",18,13),
         ("green",5,10),("work",8,12,2),("shelf",17,8,2),("desk",12,10,3),
         ("seat",11,10),("seat",15,10),("shelf",11,14,4))
    resident(p,13,9,"scientist","制图员","从楼下沿着喷泉北边的小路走，出关口能去５号道路。",D)
    resident(p,9,8,"clerk","绘图助手","平行滑行，看上去像是两根笔直的铅笔一起在纸上划过。",R)
    note(p,14,10,"制图员正用圆规量环城大道的半径。尺子下压着一张试画的街区图。")
    note(p,14,4,"密阿雷道路图　大街顺着城外圈走。要去对面，走棱镜塔脚下的广场会近一些。")
    p.linking([(6,7),(12,8),(14,5),(13,11),(9,11)])


@quarter("zone_144",kind="inside")
def print_shop(p):
    lobby(p,"西南大道・相纸工房")
    room(p,(5,6,16,13),(7,14,14,15),(10,16,12,17),(17,8,17,11),
         windows=[(6,6,2),(12,6,3)],tone=4)
    rug(p,(10,12,12,15),(6,8,9,12),pattern=1)
    desk(p,12,11)
    furniture(p,("gallery",9,6,3),("shelf",13,6,3),("green",5,6),("green",5,13),
        ("work",6,9,3),("display",6,12,2),("green",16,13),("sofa",8,14,2))
    resident(p,12,10,"clerk","工房学徒","楼上洗出的照片晾干后，会送到北边长廊里的咖啡馆。")
    note(p,7,9,"快洗机上压着张便条　「把相纸背面的店名朝上，先试一小张。」")
    p.linking([(11,16),(12,12),(16,8),(7,10),(10,7)])


@quarter("zone_145",kind="inside")
def darkroom(p):
    upper(p,"西南大道・暗房",15,9)
    room(p,(7,6,15,13),(5,7,6,12),(16,8,17,11),tone=4,floor="teak")
    rug(p,(8,10,14,12),pattern=1)
    furniture(p,("work",5,7,2),("tank",7,6,3),("shelf",11,6,3),("green",15,6),
        ("desk",8,10,4),("sofa",12,13,3),("shelf",5,12,2),("display",14,10,2))
    resident(p,12,8,"man","摄影师","水洗完，光还会在水面上晃。这时候最能看清底片的边角。",L)
    note(p,8,6,"水洗盘里慢慢浮出棱镜塔剪影。")
    note(p,10,10,"一盏小红灯　再过一会儿就能开门了。")
    p.linking([(16,8),(11,9),(8,7),(10,11),(14,11)])


def backdrop(p,x,y,color):
    support(p,cells(x-3,y,x+3,y))
    def drape(pic):
        d=ImageDraw.Draw(pic)
        l=x*16-47;t=y*16-16
        d.rectangle((l,t,l+109,t+29),fill=color,outline=INK)
        for j in range(1,107,8):
            d.line((l+j,t+1,l+j,t+25),fill="#dfe3c7")
            d.line((l+j+1,t+3,l+j+1,t+27),fill=PALE)
        for flag in (0,82):
            a=l+flag
            for j in range(0,26,4):
                d.line((a+j,t,a+j,t+29-abs(j-13)//2),fill="#983c51" if j%8 else "#ca5260",width=4)
            d.line((a,t+13,a+25,t+13),fill=GOLD,width=2)
        for j in range(0,106,12):
            d.rounded_rectangle((l+j,t-2,l+j+11,t+5),radius=3,fill="#ae4954",outline=INK)
            d.line((l+j+2,t+3,l+j+9,t+3),fill=GOLD,width=2)
    p.depth.append(drape)


def tripod(p,x,y,flash=False):
    support(p,{(x,y)})
    def gear(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+14
        for e in [-6,0,6]:
            d.line((u,v-15,u+e,v),fill=INK,width=2)
            d.line((u-1,v-14,u+e-1,v-2),fill="#758091")
        if flash:
            d.ellipse((u-7,v-27,u+7,v-13),fill="#a4babe",outline=INK)
            d.ellipse((u-5,v-25,u+5,v-15),fill=PALE,outline="#f0bf55")
            d.line((u-3,v-19,u+2,v-23),fill=GOLD,width=2)
        else:
            d.rectangle((u-7,v-23,u+6,v-13),fill="#525267",outline=INK)
            d.rectangle((u-5,v-26,u+1,v-24),fill="#393648",outline=INK)
            d.ellipse((u-5,v-22,u+3,v-14),fill="#40618b",outline="#c2c6c4")
            d.point((u-3,v-20),fill="#fcf1cd")
            d.line((u+4,v-22,u+5,v-22),fill="#ff8151",width=2)
    p.depth.append(gear)


@quarter("zone_111",kind="inside")
def veil(p):
    lobby(p,"车站大道・摄影大厅")
    room(p,(4,6,17,13),(6,14,15,15),(10,16,12,17),(18,7,19,10),(6,4,13,6),
         windows=[(14,6,2)],tone=3)
    rug(p,(6,5,11,9),(10,13,12,15),pattern=1)
    backdrop(p,9,5,"#c7d7ca")
    for x in (6,12):tripod(p,x,8,True)
    tripod(p,9,10)
    furniture(p,("green",4,6),("green",4,13),("green",17,6),("shelf",14,6,2),
        ("desk",14,12,3),("sofa",6,14,3),("seat",17,12))
    resident(p,9,7,"beauty","模特","不动……我能听见倒数快门的声音。")
    resident(p,9,11,"man","摄影师","能请你绕道旁边吗？我在拍下期的杂志封面。",U)
    guide(p,15,11,"veil","scientist","研究员","我在研究芳香幕、花幕和甜幕。队里有这些特性的伙伴，能让我看看吗？")
    counter(p,(14,12,16,12))
    note(p,14,6,"楼层索引　１Ｆ 摄影棚　２Ｆ 编辑部　４Ｆ 办公室咖啡座。３Ｆ不对外开放。")
    p.linking([(11,16),(15,13),(18,7),(14,7),(8,11),(7,9)])


@quarter("zone_112",kind="inside")
def editing(p):
    upper(p,"车站大道・编辑部２Ｆ",17)
    room(p,(5,7,19,9),(7,5,17,13),(10,14,15,14),tone=3,windows=[(8,5,2),(14,5,3)])
    rug(p,(7,7,17,8),(11,11,14,13),pattern=1)
    furniture(p,("shelf",10,5,4),("green",7,5),("green",17,5),
        ("work",8,10,3),("work",14,10,3),("seat",8,11),("seat",16,11),
        ("green",7,13),("green",17,13),("sofa",11,14,4))
    note(p,9,10,"屏幕上是没排完的稿子　「对战的魅力，和领队的判断。」")
    note(p,12,5,"往左上四楼，往右下一楼。")
    resident(p,14,11,"clerk","编辑","今天要把楼下拍的照片排进去。校样送到四楼给大家看过，才会拿去印。",U)
    p.linking([(18,7),(12,6),(6,7),(9,11),(12,13)])


@quarter("zone_113",kind="inside")
def penthouse(p):
    upper(p,"车站大道・办公室咖啡座４Ｆ",7)
    room(p,(5,7,6,10),(7,5,18,13),(10,4,14,5),(8,14,16,14),
        tone=3,windows=[(11,4,3),(16,5,2),(8,5,2)])
    rug(p,(9,9,15,13),(6,7,8,9),pattern=1)
    furniture(p,("green",18,5),("green",7,5),("green",18,13),("green",7,13),
        ("tea",11,6,3),("sofa",10,9,5),("tea",11,11,3),("seat",10,11),("seat",14,11),
        ("tank",16,9,3),("shelf",8,14,3),("desk",15,14,2))
    guide(p,16,10,"scale","lass","童话女孩","光线穿过水，这枚鳞片也会跟着变色。",U)
    resident(p,9,7,"woman","职员","休息十分钟。从这扇窗往外看，能看到一辆车正要开出密阿雷站。",U)
    note(p,13,6,"一小碟茶饼，旁边铺着新一期的样刊。")
    p.linking([(6,7),(12,7),(16,11),(14,12)])


@quarter("zone_114",kind="inside")
def budo(p):
    lobby(p,"北侧大道・道场大楼")
    room(p,(6,6,17,13),(7,14,15,15),(10,16,12,17),(18,7,19,9),(8,5,13,6),
         windows=[(9,5,2),(14,6,2)],tone=2,floor="promenade")
    rug(p,(10,11,12,15),(7,8,9,12),pattern=1)
    desk(p,11,10)
    furniture(p,("chart",8,5,3),("shelf",14,6,3),("green",6,6),("green",6,13),
        ("green",17,6),("green",17,13),("tea",7,10,2),("sofa",14,12,3),("display",15,9,2))
    resident(p,11,9,"clerk","管理员","道场在三楼。经过二楼的走廊，往左接着上。那层已经空了好久。")
    resident(p,15,13,"camper","学徒","二楼没开灯，怎么有人在走动？脚步还特别轻……",L)
    note(p,15,9,"道场守则　进门收起滑轮鞋。请从练习场两边绕行。")
    p.linking([(11,16),(11,11),(15,10),(18,7)])


@quarter("zone_115",kind="inside")
def corridor(p):
    upper(p,"北侧大道・二楼走廊",17,7)
    room(p,(5,7,19,10),(7,5,9,6),(10,6,16,6),(12,11,16,12),
         tone=4,floor="teak",windows=[(7,5,2)])
    rug(p,(6,7,18,8),pattern=1,tone=4)
    furniture(p,("shelf",12,6,3),("green",7,5),("seat",8,10),("desk",13,12,3),
        ("green",19,10),("green",5,10))
    note(p,14,12,"一张没有署名的寻人启事。纸角被折了很多次。")
    note(p,13,6,"通往道场的楼梯在走廊西端。")
    p.art["empty_office"]=True
    p.linking([(18,7),(14,11),(7,6),(6,7)])


@quarter("zone_116",kind="inside")
def practice(p):
    upper(p,"北侧大道・格斗道场３Ｆ",8)
    room(p,(5,7,7,11),(8,5,18,14),(10,4,16,5),(19,7,19,12),
         windows=[(8,5,2),(17,5,2)],tone=2)
    rug(p,(10,7,16,12),pattern=1,tone=1)
    field_lines(p,13,9,"#fff3c0",35)
    furniture(p,("green",8,5),("green",18,5),("display",11,4,5),
       ("pier",9,6),("pier",17,6),("shelf",8,14,3),("shelf",16,14,3),
       ("sofa",12,14,3),("green",5,11),("green",19,12))
    guide(p,8,12,"belt","lass","道场学徒","那条腰带只在招式效果绝佳时才有用，盲目出手可不行。",R)
    guide(p,17,11,"protein","battle_girl","格斗少女","在道场里练习发力，收工以后别忘了补充营养。",L)
    resident(p,13,6,"blackbelt","师范","走进那圈白线里，先让身体站稳。")
    note(p,13,4,"练习前后，都要向对手行礼。")
    p.linking([(6,7),(9,12),(13,10),(17,12),(12,5),(13,13)])


@quarter("zone_118",kind="inside")
def press(p):
    p.data["name"]="密阿雷出版社"
    pin(p,spawn=(11,18))
    room(p,(5,6,18,16),(7,17,15,18),(10,19,12,20),(9,4,15,6),(19,10,21,14),
         tone=0,floor="promenade",windows=[(6,6,2),(16,6,2)])
    rug(p,(9,15,13,18),(7,7,16,10),(18,11,20,14),pattern=1)
    desk(p,11,14)
    furniture(p,("work",10,4,4),("green",5,6),("green",18,6),
        ("desk",8,8,3),("desk",13,8,3),("seat",8,9),("seat",15,9),
        ("shelf",5,11,3),("chart",19,10,3),("shelf",14,12,3),("sofa",15,16,3),
        ("display",5,15,3),("green",7,18),("green",15,18))
    guide(p,11,13,"news","woman","三色堇","把今天路上遇到的人写进报道里，就能带读者走遍全城。")
    resident(p,9,7,"man","校对员","每次排完版都要跟着报道走一遍。桥这边和桥那边可不能写反。")
    resident(p,17,10,"woman","记者","地图旁是今天采访的几个地方。去过的街区，可以拜托三色堇带路。",R)
    from .craft_tables import pressroom
    p.depth.append(pressroom)
    note(p,11,4,"油墨还在滚筒上。新印出来的头版提到了棱镜塔。")
    note(p,20,10,"采访地图上，出版社和ＩＤ抽奖中心用一条笔直的线连起来。往东走就到。")
    note(p,6,15,"密阿雷通讯　「车站大道有个小测验，不妨带上最熟悉的三位伙伴去试试。」")
    p.linking([(11,19),(11,15),(6,16),(20,11),(11,9),(11,5)])


@quarter("zone_147",kind="inside")
def lottery(p):
    p.data["name"]="ＩＤ抽奖中心"
    pin(p,spawn=(7,13))
    room(p,(3,5,13,12),(6,13,9,15),(5,4,10,5),(14,7,14,11),
        tone=5,floor="promenade",windows=[(4,5,1),(11,5,2)])
    rug(p,(6,10,8,13),(10,10,12,11),pattern=1)
    desk(p,7,9)
    furniture(p,("green",3,5),("green",3,12),("green",13,5),
        ("display",11,8,3),("sofa",10,12,3),("shelf",3,9,2),("tv",6,5,3))
    def marquee(pic):
        d=ImageDraw.Draw(pic)
        for x in range(5):
            u=7*16+8+(x-2)*11
            d.ellipse((u-5,59,u+5,69),fill=["#e48461","#e7c450","#59ac7e","#5faacb","#9d76c3"][x],outline=INK)
            d.line((u-2,62,u,62),fill=PALE,width=2)
        from .craft_tables import raffle
        raffle(d)
    p.depth.append(marquee)
    guide(p,7,8,"numbers","clerk","抽奖员","看一看今天的幸运号码？")
    resident(p,11,11,"gentleman","客人","换来的伙伴还记得原先的训练家编号。可以用它试试运气。",L)
    note(p,12,8,"核对训练家编号的末尾。对上一到五位，依次可得哞哞鲜奶、ＰＰ提升剂、ＰＰ极限提升剂、神奇糖果、大师球。")
    p.linking([(7,14),(7,10),(12,9),(11,10)])
