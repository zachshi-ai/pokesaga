"""Lumiose. Places where the cast changes during the day or campaign."""
from PIL import Image,ImageDraw
from .plan import cells
from .kalos import quarter,pin,threshold,patch,resident,outlets
from .pavillon import doors,furniture,rug,note,install,room,INK,PALE,GOLD
from .maisons import till,counter
from .richissime import luggage
from .districts import support
from .coronation import medallion
from .escarpment import tell

U,D,L,R="up","down","left","right"

doors("sycamore_lab_lobby",("lumiose",13,16,D),("sycamore_lab_2f",24,7,R))
doors("sycamore_lab_2f",("sycamore_lab_lobby",4,7,L),("sycamore_lab",24,7,R))
threshold("sycamore_lab","sycamore_lab_2f",4,7,L)


@quarter("sycamore_lab_lobby",kind="inside")
def foyer(p):
    p.data["name"]="布拉塔诺研究所・1F"
    pin(p,spawn=(13,14),meet=[(14,10),(16,10)])
    room(p,(6,6,21,13),(5,7,8,11),(20,5,24,8),(12,14,14,16),
         (9,4,18,5),tone=2,windows=[(6,6,2),(12,4,3),(16,4,2),(21,5,2)])
    rug(p,(11,9,17,13),pattern=2)
    rug(p,(19,7,23,8),pattern=1)
    furniture(p,("shelf",9,4,3),("green",18,4),("green",5,7),("green",6,13),
        ("green",21,13),("sofa",18,10,3),("tea",19,12,2),("gallery",7,12,3),
        ("chart",13,5,3),("green",20,5))
    till(p,7,8,11)
    counter(p,(7,8,11,8))
    resident(p,9,7,"clerk","接待员","找博士吗？从右边上楼，经过二楼的图鉴资料室，再上一级就到了。")
    note(p,8,12,"城镇之间的绿带格外长。上面别着五个人的旅行计划。")
    note(p,14,5,"记录板　图鉴调查从朝香镇开始，沿小路向北，到达密阿雷市。")
    p.linking([(13,15),(9,9),(15,11),(23,7)])


@quarter("sycamore_lab_2f",kind="inside")
def library(p):
    p.data["name"]="布拉塔诺研究所・资料室"
    pin(p,spawn=(14,8),side1=(16,10))
    room(p,(4,6,24,8),(6,5,22,12),(8,4,13,5),(15,4,21,5),
        (12,13,18,14),tone=2,windows=[(9,4,2),(16,4,2)])
    rug(p,(5,7,23,8),pattern=1)
    furniture(p,("chart",11,4,3),("green",6,5),("shelf",7,5,3),("shelf",18,4,4),
        ("shelf",6,10,3),("shelf",10,10,3),("green",6,12),("green",22,12),
        ("desk",17,10,3),("work",14,14,3),("green",18,14),("green",12,14))
    install(p,("samples",21,6))
    resident(p,10,6,"scientist","记录员","我把记录分成了中央、海岸、山岳三册。标本和野外记录都要按区域比对。")
    note(p,7,10,"调查日志　摇曳的草丛里，可能有伙伴躲着。离开好几步，再看看别的草丛。")
    note(p,18,10,"桌上是一台旧雷达。外壳上有四个空位，正好可以安放四节电池。")
    note(p,21,6,"短草和长草的样本，分别用小玻璃管装好。")
    p.linking([(5,7),(7,9),(16,11),(20,7),(23,7)])


@quarter("sycamore_lab",kind="inside")
def professor(p):
    p.data["name"]="布拉塔诺研究所・博士的实验室"
    pin(p,spawn=(8,8),meet=[(15,8),(13,10),(17,10)],side4=(16,7))
    room(p,(4,6,24,9),(7,4,23,12),(10,10,20,14),(12,3,19,6),
         tone=2,windows=[(10,4,2),(14,3,3)])
    rug(p,(11,7,19,12),tone=1,pattern=2)
    rug(p,(5,7,10,8),pattern=1)
    furniture(p,("shelf",7,4,3),("shelf",20,4,3),("green",7,12),("green",23,12),
        ("green",12,3),("green",19,3),("desk",8,10,2),("work",20,10,3),
        ("gallery",12,14,3),("sofa",17,14,3))
    install(p,("samples",10,6),("workbench",15,5),("samples",21,6))
    resident(p,21,9,"scientist","助手","博士会站在仪器前讲解共鸣现象，站近一点也没关系。",L)
    note(p,10,6,"三只小瓶分别贴着草、火、水的标签。")
    note(p,15,5,"记录纸上，两列原本各自起伏的曲线忽然合在了一起。")
    note(p,13,14,"研究所合影　正中间的博士被伙伴们围得只露出了一双眼睛。")
    p.linking([(5,7),(10,7),(15,9),(15,6),(21,7),(16,13)])


@quarter("cafe_soleil",kind="inside")
def soleil(p):
    p.data["name"]="日轮咖啡馆"
    pin(p,spawn=(7,13),meet=[(10,8),(12,8),(8,10)],side1=(10,9))
    room(p,(3,5,14,12),(7,4,13,4),(6,13,9,15),tone=0,
         windows=[(3,5,2),(10,4,3)])
    rug(p,(8,7,13,11),pattern=2)
    furniture(p,("shelf",6,5,3),("green",3,5),("green",14,5),
          ("green",3,12),("green",14,12),("sofa",10,6,3),("tea",11,9),("seat",12,9),
          ("seat",5,10),("seat",7,10),("tea",6,10))
    till(p,4,7,7)
    counter(p,(4,7,7,7))
    resident(p,5,6,"clerk","店主","窗边的位子最先照到日光。客人常挑这个时候来读剧本。")
    note(p,11,9,"杯沿上留着一道浅浅的唇印。杯底垫了一张写着台词的纸片。")
    note(p,6,10,"壶里还有一点热可可，盘子里只剩下酥饼屑。")
    p.linking([(7,14),(5,8),(10,10),(11,8)])


doors("zone_127",("lumiose_plazas_north",7,15,D),("looker_bureau",14,6,R))
threshold("looker_bureau","zone_127",3,6,L)


@quarter("zone_127",kind="inside")
def vestibule(p):
    p.data["name"]="帅哥侦探事务所・楼梯间"
    pin(p,spawn=(7,12))
    room(p,(4,6,14,8),(4,5,10,12),(6,13,8,15),(10,10,12,12),tone=1,windows=[(4,5,2),(8,5,2)])
    rug(p,(6,8,8,12),(9,6,13,7),pattern=1)
    furniture(p,("chart",6,5,2),("green",4,12),("green",11,12),("shelf",10,10,3),
         ("seat",4,9),("tea",4,10))
    note(p,6,5,"事务所的招牌画了一只放大镜。沿右手楼梯上楼，敲两下门就好。")
    note(p,11,10,"居民寄来的线索塞满了信箱。好几封信都提到了北侧的胡同。")
    resident(p,5,9,"woman","街坊","楼上的侦探先生接到委托，总要先把街上的人挨个问一遍。",R)
    p.linking([(7,14),(6,6),(13,6)])


@quarter("looker_bureau",kind="inside")
def detective(p):
    p.data["name"]="帅哥侦探事务所"
    pin(p,spawn=(5,7),side1=(10,8))
    room(p,(3,5,13,7),(6,4,14,13),(4,10,7,13),tone=1,windows=[(7,4,2),(12,4,2)])
    rug(p,(8,7,12,11),pattern=2)
    furniture(p,("shelf",5,5,2),("chart",9,4,3),("shelf",13,4,2),("green",14,13),
       ("green",4,10),("desk",11,8,2),("work",7,8,2),("sofa",5,11,3),("tea",6,13,2))
    luggage(p,10,13)
    note(p,10,4,"密阿雷市平面图　五座小广场画成一圈，细红线从放射状街道通向中央的塔。")
    note(p,8,8,"通讯器旁边的纸条写着「外出时别忘了带钥匙」。")
    note(p,11,8,"摊开的委托记录本，每页都留出了一格用来画委托人的肖像。")
    p.linking([(4,6),(10,5),(10,9),(6,12)])



threshold("lumiose_museum","lumiose_north",32,27,D)
outlets("lumiose_museum","zone_105",((10,17,L),(10,17,L)),((54,17,R),(54,17,R)))
outlets("zone_105","zone_106",((14,9,L),(14,9,L)),((50,9,R),(50,9,R)))


def landscape(subject):
    """Hand-pixelled 64x32 miniatures. Paint is restricted to the canvas."""
    palette=[
        ("#f19373","#ffe490","#a46d91","#5d506d","#563657"),
        ("#8cbdd6","#f1ecb7","#459490","#27687e","#464b69"),
        ("#f2cd96","#fff4cc","#9d9b56","#6b824f","#344c59"),
        ("#57618c","#ffcf7c","#a36892","#6c4969","#353158"),
        ("#72cbd3","#fff0c2","#5980ac","#475588","#35385e"),
        ("#a8cdf3","#fff2d5","#89acc8","#617b99","#45416a"),
        ("#fac779","#fff1b2","#d99569","#92536f","#4f3843"),
        ("#9ab7ae","#ffdb94","#86a283","#517264","#36484a"),
        ("#6c80bb","#def3db","#9b8ed1","#695794","#403464"),
    ]
    sky,glow,far,near,dark=palette[subject]
    canvas=Image.new("RGB",(64,32),sky)
    d=ImageDraw.Draw(canvas)
    h=18 if subject not in (1,5,8) else 13
    sx=(42,49,16,37,20,17,23,41,12)[subject]
    d.ellipse((sx-5,3,sx+5,13),fill=glow)
    for x,y in ((6,8),(41,5),(49,9),(31,12),(51,7)):
        d.line((x,y,x+5+((x+subject)%6),y),fill=glow)
    d.rectangle((0,h,63,32),fill=near)
    if subject in (0,3,6):
        for i in range(13):
            x=i*5;y=11+(i*(i+7)+subject)%7
            d.rectangle((x,y,x+5,21),fill=far)
            d.line((x,y,x+4,y),fill=near)
            d.point((x+1,y+2),fill=glow)
        if subject==0:
            for x in [29,30,31]:
                d.line([(x-10,25),(x-3,15),(x,4),(x+3,15),(x+10,25)],fill=dark)
            d.line((30,1,30,14),fill=dark,width=2)
            for w,y in ((7,18),(5,12),(2,6)):
                d.rectangle((30-w,y-1,30+w,y),fill=dark)
                d.point((30-w+1,y-1),fill=glow)
        if subject==3:
            for a,b in ((11,14),(19,8),(25,13),(44,10)):
                d.rectangle((a,b,a+4,h+8),fill=dark)
                d.polygon(((a-1,b),(a+2,b-7),(a+5,b)),fill=dark)
                d.line((a+2,b+1,a+2,b+3),fill=glow)
        if subject==6:
            for x,y in ((6,17),(31,13),(44,19)):
                d.rectangle((x,y,x+8,24),fill=dark)
                for i,j in ((-8,-5),(5,-8),(8,5),(-5,8)):
                    d.line((x+4,y,x+4+i,y+j),fill=glow,width=2)
                d.point((x+4,y),fill=dark)
        for x,y in ((0,19),(11,23),(21,25),(45,21),(60,17)):
            d.rectangle((x,y,x+12,31),fill=dark)
            for k in (2,5,7,9):d.line((x+k,y+2,x+k,y+3),fill=glow)
    elif subject in (1,5,8):
        d.polygon([(0,0),(13,h-3),(21,h-7),(34,h+1),(49,h-3),(64,h-12),(64,h+2),(0,h+2)],fill=far)
        for j in range(48):
            x=(j*11+7)%61;y=h+3+j*7%15
            d.line((x,y,x+j%7,y),fill=[glow,sky,far][j%3])
        if subject==1:
            d.polygon([(21,20),(40,20),(35,24),(25,24)],fill=dark)
            d.polygon([(30,4),(20,18),(30,18)],fill=glow)
            d.polygon([(32,7),(32,18),(40,18)],fill=sky,outline=glow)
            d.line((31,3,31,19),fill=dark)
        if subject==5:
            for x in (33,40,47,54):
                d.polygon([(x,6+(x%4)),(x-6,22),(x+6,22)],fill=dark)
                d.polygon([(x,6+(x%4)),(x-4,14),(x+3,14)],fill=glow)
        if subject==8:
            d.polygon([(37,0),(27,14),(37,25),(47,13)],fill="#efa3be",outline=dark)
            d.polygon([(37,0),(33,14),(37,24),(40,14)],fill=glow)
            d.line((28,14,46,14),fill=sky)
        d.polygon([(0,20),(19,27),(43,30),(64,23),(64,32),(0,32)],fill=dark)
    else:
        d.polygon([(0,h-6),(16,h),(29,h-4),(41,h),(53,h-3),(64,h-10),(64,h),(0,h+4)],fill=far)
        d.polygon([(24,h),(36,h+3),(21,32),(38,32),(41,h+4),(27,h)],fill=glow)
        for x,y in ((5,9),(14,15),(4,17),(54,12),(47,15),(63,18)):
            d.line((x,y,x,y+11),fill=dark,width=2)
            d.ellipse((x-7,y-5,x+6,y+6),fill=dark)
            d.ellipse((x-6,y-6,x+5,y+2),fill=far)
        for i in range(80):
            d.point(((i*13)%63,21+((i*i+3*i)%11)),fill=[sky,dark,glow][i%3])
    return canvas


CATALOG=[
   ("日落后七分钟","从南边的大道望向棱镜塔，第一间屋子刚刚亮起了灯。"),
   ("离港","风灌满了帆，岸线和纤绳一起退出画面。"),
   ("两旁的树","画家把一条小路从浓密的树冠下一直留到了画框外。"),
   ("入夜","烟花升空前的一瞬，宫殿的窗子一扇接一扇亮了。"),
   ("春汛","翻看草稿，能看见山路原先绕到了河的对岸。"),
   ("雪水","明明用的全是冷色，雪松下面的光却透出暖意。"),
   ("麦穗的方向","风车的叶片和小麦朝着同一个方向倾斜。"),
   ("最后一班车","车站藏在林子后面，乘客走散后，路边只剩下野花。"),
   ("八点的倒影","日晷在湖中投下一条几乎笔直的光。"),
]


def canvas(p,x,y,n):
    support(p,cells(x-2,y,x+2,y))
    title,hint=CATALOG[n]
    note(p,x,y,"《"+title+"》　"+hint)
    p.objects[-1]["gallery_id"]=n
    if n==0:p.art["gallery_canvas"]=[x,y]
    def hang(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16
        for margin,color in ((6,INK),(5,"#c4894e"),(4,"#f3c275"),(3,"#f4d998"),(2,"#a66d48"),(1,INK)):
            d.rectangle((u-32-margin,v-26-margin,u+31+margin,v+5+margin),fill=color)
        pic.paste(landscape(n),(u-32,v-26))
        d.rectangle((u-8,v+8,u+8,v+13),fill=GOLD,outline=INK)
        d.line((u-4,v+10,u+4,v+10),fill="#99624b")
    p.depth.append(hang)


@quarter("lumiose_museum",kind="inside")
def museum(p):
    p.data["name"]="密阿雷美术馆・1F 城与港"
    pin(p,spawn=(32,24),side1=(36,11),side5=(29,22),side6=(44,19),side8=(16,14))
    room(p,(30,24,34,27),(24,16,40,24),(21,12,43,18),(25,8,39,12),
         (10,16,21,18),(43,16,54,18),(13,11,23,20),(41,11,51,20),
         tone=0,windows=[(25,8,3),(37,8,3)],floor="promenade",zoom=1.84)
    rug(p,(30,19,34,24),(11,16,22,18),(42,16,53,18),pattern=1,tone=0)
    rug(p,(26,10,38,13),tone=5,pattern=2)
    medallion(p,32,16,44)
    for x,y,n in [(32,8,0),(18,11,1),(46,11,2)]:canvas(p,x,y,n)
    for x in (13,41):
        furniture(p,("green",x,11),("green",x+10,11),("green",x,20),
            ("green",x+10,20),("sofa",x+4,19,3),("pier",x+1,14),("pier",x+9,14))
    furniture(p,("green",25,8),("green",39,8),("pier",25,15),("pier",39,15),
       ("sofa",27,13,3),("sofa",35,13,3),("shelf",24,22,3),("green",24,24),
       ("green",40,24),("pier",29,24),("pier",35,24),("desk",36,22,4))
    counter(p,(36,22,39,22))
    resident(p,38,21,"clerk","服务台","沿地毯往前就是《日落后七分钟》。从东西两侧的楼梯都能上楼，绕一圈还会回到这里。")
    resident(p,47,13,"schoolkid","写生的学生","近看每片叶子的颜色都不一样。",U)
    resident(p,18,18,"sailor","水手","海风从画框里吹出来，还带着一股盐味。",U)
    note(p,25,22,"首层展出港口、城市和小道。二层是宫殿与山水，三层收藏着三幅与时间有关的作品。")
    tell(p,["西梯 · 2F","东梯 · 2F","北侧大道"])
    p.linking([(32,26),(30,22),(32,10),(37,23),(16,15),(18,12),(11,17),(44,18),(46,12),(53,17)])


@quarter("zone_105",kind="inside")
def palace(p):
    p.data["name"]="密阿雷美术馆・2F 远山"
    pin(p,spawn=(32,18))
    room(p,(10,16,54,18),(13,12,22,20),(42,12,51,20),(14,8,22,11),(42,8,50,11),
       (23,12,41,18),(24,19,40,22),(28,9,36,14),tone=3,windows=[(16,8,3),(45,8,3)],zoom=1.86)
    rug(p,(11,16,25,18),(39,16,53,18),(15,9,21,10),(43,9,49,10),pattern=1)
    rug(p,(28,13,36,20),pattern=2,tone=1)
    canvas(p,32,9,3)
    canvas(p,25,12,4)
    canvas(p,39,12,5)
    for x in (16,44):
        furniture(p,("green",x+6,12),("green",x-2,12),("salon",x+1,13,3),
            ("sofa",x+1,19,3),("green",x-2,20),("green",x+6,20))
    furniture(p,("green",28,9),("green",36,9),("pier",28,15),("pier",36,15),
         ("sofa",30,20,5),("green",25,22),("green",39,22))
    resident(p,30,12,"beauty","观众","王宫的尖顶好像要刺破云层。退后一点再看，就能看见黄昏的颜色。",U)
    resident(p,45,15,"gentleman","收藏家","中间的这一幅是后来才入藏的。三幅画放在一起，时辰就连起来了。",L)
    note(p,18,13,"玻璃罩下放着一封信。画家请家人把油画颜料寄往香薰市。")
    note(p,46,13,"木框的背面留有蜡封和一枚雪花形的收藏印。")
    tell(p,["西梯 · 1F","东梯 · 1F","西梯 · 3F","东梯 · 3F"])
    p.linking([(11,17),(15,9),(25,13),(32,10),(39,13),(49,9),(53,17)])


@quarter("zone_106",kind="inside")
def time(p):
    p.data["name"]="密阿雷美术馆・3F 时刻"
    pin(p,spawn=(32,13))
    room(p,(14,8,50,10),(16,6,24,13),(40,6,48,13),(24,9,40,16),(28,5,36,10),
         tone=1,floor="teak",windows=[(28,5,2),(35,5,2)],zoom=1.89)
    for x,y,n in [(20,6,6),(44,6,7),(32,5,8)]:canvas(p,x,y,n)
    rug(p,(15,9,26,10),(38,9,49,10),tone=2,pattern=1)
    medallion(p,32,11,48)
    for x in (16,40):
        furniture(p,("green",x,6),("green",x+8,6),("green",x,13),
          ("green",x+8,13),("sofa",x+3,12,3))
    furniture(p,("pier",28,12),("pier",36,12),("green",25,16),
             ("green",39,16),("sofa",30,15,5))
    resident(p,34,8,"woman","看画的客人","前两幅分别是早晨和下午。湖面亮起来，第三幅才到了夜里。",U)
    note(p,32,15,"小铜牌　献给第一位把风景带进城里的人。")
    tell(p,["西梯 · 2F","东梯 · 2F"])
    p.linking([(15,9),(20,7),(32,6),(44,7),(49,9)])
