"""The smaller Lumiose shopfronts. Window seats, queue space and
unobstructed service points, fitted to the footprints on their streets."""
from PIL import ImageDraw
from .kalos import quarter,pin,threshold,resident
from .plan import cells
from .pavillon import room,doors,furniture,note,rug,INK,GOLD,PALE
from .maisons import till,counter,hobby
from .richissime import U,D,L,R
from .districts import support
from .passages import guide,tripod,backdrop,desk
from .atelier import rack,glass
from .photographie import proof
from .brasserie import table


def cafe(p,title,shape,tone,windows,entry=(7,13),floor=None,**people):
    p.data["name"]=title
    pin(p,spawn=entry,**people)
    room(p,*shape,windows=windows,tone=tone,floor=floor)


def bar(p,x,y,tip,gfx="clerk",person="咖啡师",job=""):
    till(p,x-1,y,x+1)
    counter(p,(x-1,y,x+1,y))
    if job:guide(p,x,y-1,job,gfx,person,tip)
    else:resident(p,x,y-1,gfx,person,tip)
    p.linking([(x,y+1)])


def brew(p,x,y):
    support(p,cells(x-1,y,x+1,y))
    p.depth.append(lambda pic:hobby(ImageDraw.Draw(pic),x,y,"brew"))


def paw(p,x,y,color,pad):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+8
        for r,tint in ((26,INK),(25,pad),(23,PALE),(22,pad)):
            d.ellipse((u-r,v-r,u+r,v+r),fill=tint)
        d.ellipse((u-10,v-2,u+10,v+12),fill=color)
        for a,b in [(-14,-4),(-6,-12),(6,-12),(14,-4)]:
            d.ellipse((u+a-3,v+b-4,u+a+3,v+b+4),fill=color)
    p.depth.append(draw)


@quarter("zone_119",kind="inside")
def woof(p):
    cafe(p,"汪汪咖啡馆",[(3,5,13,11),(5,12,8,14),(11,12,13,12)],3,
        [(4,5,2),(11,5,2)],entry=(6,12))
    rug(p,(5,12,8,13),(10,8,12,11),pattern=1)
    paw(p,7,10,"#fef1d1","#be7266")
    bar(p,5,8,"从门口往西，过桥去修剪沙龙。设计好了造型，欢迎带着它回来。")
    brew(p,8,5)
    furniture(p,("green",3,5),("green",13,5),("shelf",3,11,2),("sofa",10,8,3),
        ("tea",11,10,2),("seat",13,10),("display",11,12,3))
    resident(p,10,10,"woman","饲主","右边那只小碗盛着清水。散步回来的伙伴总会先跑到这里。",R)
    dish(p,9,12)
    note(p,12,12,"各种修剪造型的照片下方写着日期。几天之后，毛就长回来了。")
    p.linking([(6,13),(7,10),(10,9),(12,11)])


@quarter("victory_cafe",kind="inside")
def duel(p):
    cafe(p,"胜利咖啡馆",[(3,6,14,12),(6,4,11,5),(6,13,9,15)],2,
        [(4,6,2),(12,6,2)],floor="promenade")
    rug(p,(6,11,9,13),(10,8,13,11),pattern=2)
    furniture(p,("tv",7,4,4),("green",3,6),("green",14,6),("green",3,12),
        ("display",11,12,3),("sofa",11,7,2),("seat",10,10),("seat",13,10),
        ("tea",11,10,2),("shelf",4,12,2))
    bar(p,5,9,"往北走就是对战检验中心。单打测验先选三只，连打五轮以后，再回来聊聊成绩。")
    resident(p,12,8,"blackbelt","观赛者","我在复盘上一场双打。要是我先用了守住，对面那一招就要落空了。",L)
    note(p,9,4,"大屏幕定格在对战最后一回合。画面里，一只小小的伙伴只剩一点体力。")
    note(p,12,12,"铜制、银制和金制的杯子，摆放的顺序像领奖台一样。")
    p.linking([(7,14),(8,10),(9,5),(11,11)])


@quarter("zone_121",kind="inside")
def motion(p):
    cafe(p,"开拍咖啡馆",[(3,5,10,12),(11,7,14,11),(6,13,9,15),(7,4,10,4)],5,[])
    rug(p,(5,6,9,9),(6,12,9,13),pattern=1)
    backdrop(p,7,5,"#e7c58e")
    tripod(p,5,8)
    tripod(p,10,7,True)
    bar(p,12,10,"一杯的时间刚好能拍一个镜头。真正的摄影棚在南侧大道，研究所东边。")
    furniture(p,("green",3,5),("green",14,7),("green",10,12),("sofa",3,10,2),
        ("tea",4,12,2),("shelf",11,7,2))
    resident(p,7,7,"beauty","演员","我在等场记打板。这里的小舞台，连坐在角落里的观众都能看清。")
    note(p,5,8,"取景框里只有一把椅子，旁边压着一份新的分镜稿。")
    p.linking([(7,14),(7,8),(5,9),(12,11)])


@quarter("zone_129",kind="inside")
def ultimo(p):
    cafe(p,"究极咖啡馆",[(4,4,13,12),(6,13,8,15),(3,7,3,11),(14,7,14,11)],0,
        [(5,4,2),(11,4,2)])
    rug(p,(6,10,8,13),(4,8,5,11),(11,8,13,11),pattern=1)
    brew(p,8,4)
    bar(p,8,8,"最晚的一杯，配最后一班列车。走到车站大道，往北就能找到车站大门。")
    furniture(p,("green",4,4),("green",13,4),("green",13,12),("green",4,12),
        ("sofa",4,7,2),("sofa",11,7,3),("shelf",10,12,2),("tea",4,10,2),("tea",12,10,2))
    resident(p,11,10,"man","列车员","火车到站之前，我会把最后一口咖啡留给窗外的晚霞。",R)
    resident(p,3,10,"old_man","旅客","听说办公楼顶楼的女孩珍藏着一枚很特别的鳞片。",R)
    note(p,11,12,"去奇楠市的车票就是这里说的ＴＭＶ自由票。")
    p.linking([(7,14),(6,10),(11,9),(10,11)])


@quarter("zone_130",kind="inside")
def rouleau(p):
    cafe(p,"滑轮咖啡馆",[(3,5,14,12),(5,4,11,5),(6,13,9,15)],1,
        [(5,4,3),(9,4,2)],floor="promenade",side1=(8,9))
    rug(p,(6,12,9,14),(11,9,13,11),pattern=1)
    bar(p,12,8,"要请教空中旋转？看见圆环中间那位滑轮手了吗？")
    def whorl(pic):
        d=ImageDraw.Draw(pic)
        u=8*16+8;v=9*16+8
        for r,c in ((36,"#26657b"),(34,"#5ababc"),(31,"#fff1cb"),(29,"#458e9d"),(18,"#fcf9ed"),(16,"#326484")):
            d.ellipse((u-r,v-r,u+r,v+r),fill=c)
        for j in (-1,1):
            y=v+23*j
            d.line((u-12,y,u+12,y),fill=GOLD,width=2)
            d.polygon([(u+12*j,y-4),(u+17*j,y),(u+12*j,y+4)],fill=PALE)
    p.depth.append(whorl)
    furniture(p,("shelf",6,5,3),("display",3,8,2),("green",3,5),("green",14,5),
        ("green",14,12),("sofa",3,12,3),("tea",12,11,2),("seat",11,11))
    resident(p,5,10,"youngster","学员","我用鞋跟绕着圆心转了一圈。学会后能去风絮镇附近的荒废酒店练习。",R)
    note(p,4,8,"这里寄放着一排护膝。")
    p.linking([(7,14),(8,10),(6,9),(8,6),(10,9),(12,9)])


def dish(p,x,y):
    support(p,{(x,y)})
    def draw(pic):
        u=x*16+8;v=y*16+10
        d=ImageDraw.Draw(pic)
        d.ellipse((u-8,v-3,u+7,v+4),fill="#d66055",outline=INK)
        d.ellipse((u-7,v-6,u+6,v+1),fill=PALE,outline=INK)
        d.ellipse((u-5,v-4,u+4,v),fill="#6ec5da")
        d.line((u-4,v-3,u-1,v-3),fill=PALE)
    p.depth.append(draw)


@quarter("zone_131",kind="inside")
def kizuna(p):
    cafe(p,"羁绊咖啡馆",[(3,5,12,12),(11,6,14,10),(6,13,9,15)],4,[(4,5,2),(9,5,2)])
    rug(p,(6,11,8,13),(9,8,13,10),pattern=1)
    brew(p,7,5)
    bar(p,5,9,"对面有间开到很晚的咖啡馆。想度过一个安静的下午，就在这边坐坐吧。")
    furniture(p,("green",3,5),("green",3,12),("green",14,6),("green",12,12),
        ("shelf",10,12,2),("sofa",9,7,3),("seat",13,9),("tea",10,9,2),
        ("display",4,12,2),("seat",9,9))
    resident(p,12,8,"old_woman","常客","这张桌子有两个杯垫。一张是我的，另一张留给老朋友。",L)
    note(p,10,9,"杯垫的两半拼在一起，刚好是一幅密阿雷的地图。")
    p.linking([(7,14),(7,10),(10,10),(11,8)])


@quarter("zone_132",kind="inside")
def gallant(p):
    cafe(p,"绅士咖啡馆",[(4,4,12,12),(3,7,3,11),(13,7,14,11),(6,13,9,15)],1,
          [(5,4,2),(10,4,2)],floor="teak")
    bar(p,10,8,"一杯咖啡，一份报纸。今天的头条刚从出版社送来。")
    rug(p,(6,10,9,14),(4,7,6,10),pattern=1)
    furniture(p,("green",4,4),("green",12,4),("green",12,12),("green",4,12),
        ("shelf",7,4,3),("sofa",4,7,3),("tea",5,9,2),("gallery",12,7,3),
        ("display",10,12,2),("seat",13,10),("tea",11,10,2))
    resident(p,4,9,"gentleman","读报人","我年轻时也想过登上棱镜塔，向馆主发起挑战。",R)
    note(p,6,9,"报纸的角落有一栏寻物启事。失主最后一次见到它是在大酒店的走廊里。")
    p.linking([(7,14),(10,9),(6,10),(12,8)])


@quarter("zone_133",kind="inside")
def affection(p):
    cafe(p,"友爱咖啡馆",[(4,5,13,12),(3,8,3,10),(5,13,10,13),(6,14,9,15)],5,
          [(5,5,2),(11,5,2)])
    rug(p,(6,11,9,13),(4,8,6,10),pattern=1)
    bar(p,11,9,"隔壁的沙龙专门照顾多丽米亚。这里的客人也会带别的伙伴来玩。")
    paw(p,8,8,"#426251","#a8cf7f")
    furniture(p,("green",4,5),("green",13,5),("green",4,12),("green",13,12),
        ("shelf",7,5,3),("sofa",4,8,2),("tea",4,10),("display",11,12,2))
    from .craft_tables import brushes
    p.depth.append(brushes)
    dish(p,5,10)
    resident(p,6,10,"schoolkid","照料员","原来它只肯坐在我的脚边。过了一阵子，才慢慢走到爪印上。",U)
    note(p,5,10,"水面还在轻轻晃动。")
    note(p,11,12,"柜子里有一排给不同身高的伙伴预备的刷子。")
    p.linking([(7,14),(6,11),(8,8),(11,10)])


threshold("herboriste_shop","lumiose_plazas_south",8,16,D)


@quarter("herboriste_shop",kind="inside")
def classe(p):
    cafe(p,"时尚咖啡馆",[(3,6,15,12),(6,5,14,6),(5,13,11,14),(7,15,9,16)],3,
        [(6,5,2),(12,5,2)],entry=(8,14))
    rug(p,(7,9,9,14),(11,8,14,11),pattern=1)
    bar(p,5,9,"每逢新衣上架，店员都会选出最喜欢的一件，摆在这里给老客人看。")
    rack(p,9,6,"#77bbc0")
    glass(p,(13,7))
    furniture(p,("green",3,6),("green",15,6),("green",3,12),("green",15,12),
        ("shelf",4,12,3),("sofa",11,11,3),("tea",12,9,2),("seat",14,9))
    resident(p,11,9,"beauty","设计师","我喜欢把袖口的颜色配成裙子上的那一小条蓝色。",R)
    note(p,9,6,"时装沙龙的名片上印着棱镜塔，还有一行小字　「在密阿雷多走走，培养时尚感。」")
    p.linking([(8,15),(8,10),(9,7),(12,8),(14,10)])


@quarter("zone_142",kind="inside")
def nostalgic(p):
    cafe(p,"旧日咖啡馆",[(3,5,13,11),(5,12,11,13),(6,14,9,15),(8,4,11,5)],5,
         [(4,5,2),(12,5,2)],floor="teak")
    rug(p,(6,11,9,14),(4,7,7,10),pattern=1)
    bar(p,11,9,"这张老照片是在街对面洗出来的。想看更新的照片，可以去北边的快门咖啡馆。")
    proof(p,8,5,7,"店主还年轻的时候，车站附近的树比屋顶矮。")
    furniture(p,("green",3,5),("green",13,5),("green",3,11),("green",11,13),
        ("tea",5,9,2),("sofa",4,7,3),("seat",7,9),("shelf",10,11,3),("seat",5,12))
    resident(p,4,9,"old_man","老顾客","你仔细看，树下那个小不点儿就是我。",U)
    note(p,6,9,"桌上有一册已经卷边的相簿，里面仔仔细细地记录着这条街的变化。")
    p.linking([(7,14),(7,10),(8,6),(11,10)])


@quarter("zone_143",kind="inside")
def patterns(p):
    cafe(p,"南侧广场・织物工坊",[(3,5,13,12),(6,13,8,15),(14,6,14,10)],3,
         [(4,5,2),(11,5,2)],floor="plank")
    rug(p,(6,9,8,13),(10,8,12,11),pattern=1)
    support(p,cells(6,5,8,5))
    p.depth.append(lambda pic:hobby(ImageDraw.Draw(pic),7,5,"loom"))
    furniture(p,("green",3,5),("green",13,5),("green",3,12),("green",13,12),
        ("shelf",3,9,2),("desk",10,9,3),("seat",13,9),("sofa",9,12,2))
    rack(p,5,7,"#7697da")
    resident(p,11,8,"woman","织工","北侧的橱窗里有一条蓝色的连衣裙。领口那圈花边是我亲手织的。")
    counter(p,(10,9,12,9))
    note(p,7,5,"经线一根根拉紧了，梭子上还剩一点靛青色的线。")
    p.linking([(7,14),(11,10),(7,6),(4,10)])


@quarter("zone_149",kind="inside")
def courtyard(p):
    p.data["name"]="北侧大道・摄影事务所"
    pin(p,spawn=(11,15))
    room(p,(5,6,18,12),(8,13,15,14),(10,15,12,17),(7,4,12,5),
        windows=[(14,6,2)],tone=2,floor="promenade")
    rug(p,(10,12,12,15),(7,6,11,10),pattern=1)
    backdrop(p,9,5,"#e8d186")
    for x in (6,12):tripod(p,x,8,True)
    tripod(p,9,10)
    desk(p,15,10,3)
    furniture(p,("green",5,6),("green",5,12),("green",18,6),("shelf",16,6,2),
        ("green",18,12),("display",7,12,2),("sofa",13,14,3))
    resident(p,15,9,"woman","摄影助理","这边的摄影棚小一些，专门给旅行者拍证件照。")
    resident(p,9,7,"hiker","旅客","这么大个背包，一定不能背着拍照吗？")
    resident(p,9,11,"man","摄影师","背包放到旁边就好，留着登山帽。",U)
    note(p,7,12,"一架小型照相机，旁边摆着一张贺卡。")
    p.linking([(11,16),(15,11),(13,8),(8,11),(7,11)])


@quarter("zone_150",kind="inside")
def verdure(p):
    cafe(p,"北侧广场・花房",[(3,5,14,12),(6,13,9,15),(6,4,11,4)],4,
        [(4,5,2),(7,4,4),(12,5,2)],floor="promenade")
    rug(p,(6,12,9,13),(7,7,9,9),pattern=2)
    desk(p,11,10,3)
    for x,y in [(3,5),(6,5),(9,5),(14,5),(3,8),(5,8),(12,7),(13,7),(4,10),(14,12),(5,12)]:
        furniture(p,("green",x,y))
    furniture(p,("desk",7,6,3),("shelf",3,12,2),("seat",13,10),("display",3,7,2))
    resident(p,11,9,"woman","园丁","中央广场周围的花坛，每天都是从这里运过去的新花。")
    resident(p,6,10,"lass","见习生","我拿到了在广场照顾花坛的第一份工作。桥两头的那两盆，就是我昨天换的。",L)
    note(p,8,6,"随手画的草图上，一个大花环围住了塔。")
    p.linking([(7,14),(8,7),(11,11),(5,10)])


@quarter("zone_151",kind="inside")
def triste(p):
    cafe(p,"寂寞咖啡馆",[(4,5,13,12),(3,6,3,10),(6,13,9,15),(8,4,11,5)],0,
        [(4,5,2),(12,5,2)],floor="teak")
    rug(p,(6,10,9,13),(10,7,12,10),pattern=1)
    bar(p,5,9,"我们给城里的时尚常客准备了一些能恢复体力的点心。再多逛几家店，回来找我吧。",
        "woman","女招待","triste")
    brew(p,8,5)
    furniture(p,("green",3,6),("shelf",10,5,2),("green",13,5),("green",4,12),
        ("green",13,12),("seat",12,8),("tea",11,10,2),("sofa",5,12,2),
        ("seat",10,10),("display",10,12,3))
    resident(p,9,7,"old_woman","客人","听雨滴敲窗框的声音，心情就会平静下来。",U)
    note(p,11,10,"一只白色小杯，底下压着一张没写完的信纸。")
    p.linking([(7,14),(5,10),(7,7),(11,9)])
