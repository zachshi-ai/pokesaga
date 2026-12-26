"""The seven districts of Lumiose. Streets on an outer ring, two
pedestrian plazas and the central promenade around the tower."""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage
from .kalos import (quarter,layout,patch,strip,oval,poly,route,marker,pin,place,signs,rail,
                    threshold,BROAD,extra_lanes,resident,woods,front,avenue,seat,outdoor_fixtures,patio)
from .districts import fixture,support,building
from .details import mosaic,stairs
from .plan import VECTORS,FACES
from .tiles import speckle

S="lumiose"
SW="lumiose_south_west"
N="lumiose_north"
E="lumiose_north_east"
PN="lumiose_plazas_north"
PS="lumiose_plazas_south"
C="lumiose_central"
DISTRICTS={
    S:"南侧大道",SW:"西南大道",N:"北侧大道",E:"车站大道",
    PN:"北侧广场",PS:"南侧广场",C:"中央广场",
}
# South to west to north to east to south form one continuous circuit.
CROSSINGS=[
    (S,48,142,"left",SW,85,208,"right"),
    (SW,30,60,"up",N,27,142,"down"),
    (N,174,56,"right",E,33,37,"left"),
    (E,88,181,"down",S,163,95,"up"),
    (S,109,108,"up",PS,139,83,"down"),
    (SW,63,139,"right",PS,55,44,"left"),
    (N,61,89,"down",PN,117,52,"up"),
    (E,65,83,"left",PN,200,98,"right"),
    (E,67,139,"left",PS,213,42,"right"),
    (PN,67,106,"left",PS,78,9,"up"),
    (PN,132,143,"down",C,60,21,"up"),
    (PS,145,7,"up",C,60,104,"down"),
]
for src,x,y,f,dst,a,b,g in CROSSINGS:
    threshold(src,dst,x,y,f)
    threshold(dst,src,a,b,g)
    BROAD.update([(src,dst),(dst,src)])

LOTS={
    S:[("zone_70",144,123,"$border"),("center_lumiose",109,142,"@clinic"),
       ("sycamore_lab_lobby",130,115,"$research"),("zone_86",123,148,"$argent"),
       ("cafe_soleil",102,128,"$rose_cafe"),("zone_107",159,132,"$graphite"),
       ("zone_141",77,140,"$brasserie"),("lumiose_galettes",89,128,"$court0")],
    SW:[("zone_71",38,135,"$border"),("zone_91",17,163,"$azur"),
        ("zone_124",30,77,"$satin"),("zone_125",43,170,"$mint"),
        ("zone_142",8,120,"$creme"),("zone_144",30,100,"$olivier")],
    N:[("zone_72",140,52,"$border"),("zone_73",18,111,"$border"),
       ("center_lumiose_north",89,37,"@clinic"),("lumiose_museum",77,79,"$arts"),
       ("zone_114",37,77,"$azur"),("zone_149",121,30,"$argent"),
       ("zone_151",39,130,"$creme"),("zone_153",66,44,"$court1"),("zone_154",118,56,"$court2")],
    E:[("zone_74",102,110,"$border"),("lumiose_station",85,143,"@station_modern"),
       ("battle_institute",83,60,"$obelisk"),("zone_111",97,153,"$mint_office"),
       ("victory_cafe",78,101,"$mint"),("zone_121",96,83,"$satin"),
       ("zone_129",88,162,"$argent"),("hotel",97,63,"$concierge"),("zone_155",101,128,"$court3")],
    PN:[("lumiose_center_magenta",183,102,"@clinic"),("lysandre_cafe",89,121,"$secret"),
        ("zone_118",134,70,"$azur"),("zone_122",162,126,"$berry"),("zone_126",76,96,"$terrine"),
        ("zone_127",174,85,"$atelier"),("zone_131",108,122,"$cocoa"),
        ("zone_132",104,75,"$creme"),("zone_140",179,115,"$oyster"),
        ("sushi_high_roller",79,112,"$nori"),("zone_147",152,75,"$rue"),
        ("zone_148",152,119,"$capture"),("zone_150",82,86,"$azur")],
    PS:[("zone_89",186,31,"$shades"),("zone_117",101,50,"$tail"),("zone_119",141,21,"$satin"),
        ("herboriste",163,52,"$clover"),("stone_emporium",89,26,"$jasper"),("zone_130",178,16,"$mint"),
        ("zone_133",129,58,"$cider"),("herboriste_shop",115,14,"$studio"),("zone_143",183,45,"$argent")],
    C:[("tower",60,61,"$prism")],
}
for district,lots in LOTS.items():
    for target,l,t,_style in lots:threshold(district,target,l,t)


def edge(p,src):
    """Use side piers to distinguish side streets from front doors."""
    for a,x,y,f,b,i,j,g in CROSSINGS:
        if src==b:a,x,y,f,b=b,i,j,g,a
        if src!=a:continue
        dx,dy=VECTORS[FACES.index(f)]
        marker(p,x,y,f,b)
        for origin,_,_ in extra_lanes(src,b):marker(p,*origin,f,b)
        # The three exit lanes on an east-west street include the
        # tiles on either side of y. Keep both lanterns clear of them.
        for side in (-1,1):
            fixture(p,"streetlamp",x+dy*side*2,y+dx*side*3)
        v=-1 if dx else 1
        signs(p,(x+dy*3*v-dx*3,y+dx*3*v-dy*3,"密阿雷市　"+DISTRICTS[src]+"\n"+dict(
            up="向北",down="向南",left="向西",right="向东")[f]+"通往"+DISTRICTS[b]+"。"))


def taxi(p,x,y):
    fixture(p,building("taxi"),x+2,y,width=3)
    resident(p,x,y,"clerk","出租车司机","需要坐车吗？")
    p.npcs[-1]["kalos_cab"]=True
    assert p.dry[y+1,x] and (x,y+1) not in p.reserved
    p.data["kalos_cab"]=[x,y+1]
    p.reserved.add((x,y+1))
    p.arrivals=p.arrivals|{(x,y+1)}
    def stand(pic):
        d=ImageDraw.Draw(pic)
        u=x*16;v=(y+1)*16
        d.line((u+16,v,u+63,v),fill="#735947",width=2)
        for i in range(8):
            d.line((u+16+i*6,v+1,u+21+i*6,v+1),fill="#ffdc72" if i%2==0 else "#483751",width=2)
    p.feature(stand)


def paving(p,points,width=4,color="promenade",walk="pavers"):
    """Continuous sidewalks wrap the bend even on the diagonal."""
    center=strip(p,width,*points)
    rim=ndimage.binary_dilation(center,iterations=2)
    p.road[rim&(p.road=="")]=walk
    p.road[center]=color
    p.avenue_surface=p.road.copy()


def district(p,box=(),*,water=None,rim="grove",setbacks=True,extend=2,area=None):
    src=p.id[6:]
    # Dirt and brick walks start at the edge of the boulevard.
    turn=np.isin(p.road,("trail","brick"))&(p.avenue_surface!="")
    p.road[turn]=p.avenue_surface[turn]
    p.data["name"]="密阿雷市・"+DISTRICTS[src] if src!=C else DISTRICTS[src]
    park=patch(p,*box)
    if area is not None:park|=area
    if setbacks:
        for target,x,y,style in LOTS[src]:
            width=6 if style in ["$research","$oyster","$arts","$concierge","@station_modern"] else 4
            park|=patch(p,(x-width,y-6,x+width,y+3))
            p.square("promenade",(x-1,y+1,x+1,y+2))
    ground=park|ndimage.binary_dilation(p.road!="",iterations=extend)
    for a,x,y,f,b,i,j,g in CROSSINGS:
        if src==b:a,x,y,f,b=b,i,j,g,a
        if src!=a:continue
        dx,dy=VECTORS[FACES.index(f)]
        for step in range(-2,9):
            for side in range(-6,7):
                k=x+dx*step+dy*side
                n=y+dy*step+dx*side
                if not p.inside((k,n)):continue
                ground[n,k]=step<0 or (step==0 and abs(side)<=2)
                if step<=0 and abs(side)<=2:p.road[n,k]="promenade"
    wet=patch(p) if water is None else water
    layout(p,ground&~wet,water=wet,forest=~ground&~wet if rim=="grove" else None,bank="bank",liquid="canal")
    if src!=C:skyline(p,~ground&~wet)
    for target,x,y,style in LOTS[src]:
        front(p,target,style,mat="rose" if style in ["@clinic","$rose_cafe","$secret","$shades"] else "slate",
              depth=9 if src==C else None)
    edge(p,src)


def square(p,x,y,r=6,stone="quay"):
    from .rosettes import court
    court(p,(x-r,y-r,x+r,y+r),stone,band=11 if r<7 else 14,
          center=0 if p.id=="kalos_"+C and y==67 else max(47,round(r*8.5)))


def basin(p,x,y):
    fixture(p,"fountain",x,y+1,depth=2)
    mosaic(p,x,y,radius=33)


@quarter(C,path="promenade")
def prism(p):
    pin(p,spawn=(60,65),meet=[(59,64),(62,63),(63,64),(57,66),(56,65),(64,66)],
        stage={"k_parade":[(59,64),(61,64),(56,65),(57,66),(63,66),(64,65)]})
    # Buildings remain at the back of an island as a backdrop to the two
    # meetings. Streets go around, never behind the opaque tower sprite.
    paving(p,[(60,21),(60,31)])
    paving(p,[(60,72),(60,104)])
    belt=[(60,31),(72,31),(83,42),(83,61),(70,74),(50,74),(37,61),(37,42),(48,31),(60,31)]
    paving(p,belt)
    p.square("promenade",(53,60,67,76))
    square(p,60,67,10)
    p.plaza("promenade",(54,61,66,73))
    p.square("promenade",(57,60,63,65))
    mosaic(p,60,67,"#b3946b",47)
    square(p,60,91,8)
    paving(p,[(53,92),(48,92),(42,86),(42,78),(47,73),(53,73)],3)
    paving(p,[(67,92),(72,92),(78,86),(78,78),(73,73),(67,73)],3)
    square(p,37,52,8)
    square(p,83,52,8)
    route(p,3,(37,52),(45,52))
    route(p,3,(75,52),(83,52))
    p.plaza("promenade",(56,27,64,35))
    p.square("quay",(52,60,68,62))
    # A closed reflecting pool. The tower itself sits on land, including
    # the full width of both visible feet and the steps out front.
    moat=poly(p,(50,37),(70,37),(77,44),(77,59),(70,66),(50,66),(43,59),(43,44))
    moat&=~patch(p,(54,53,66,61),(52,60,68,66),(43,48,48,56),(72,48,77,56))
    beds=patch(p,(32,40,42,63),(78,40,88,63),(42,29,78,34),
        (44,62,76,77),(40,75,80,92),(53,87,67,97),(39,46,47,57),(73,46,81,57),(54,39,66,57))
    district(p,area=beds,water=moat,setbacks=False)
    p.decorative=moat
    p.box("quay",(54,53,66,61))
    fountain_garden(p)
    p.art["prism_tower"]=["res://assets/street_layers/architecture/k_prism.png",
                         "res://assets/street_layers/architecture/k_prism_lit.png"]
    basin(p,34,52)
    basin(p,86,52)
    basin(p,60,91)
    taxi(p,68,93)
    for x in (46,76):
        patio(p,x,82)
        patio(p,x,86)
    rail(p,"iron",(50,36,70,36),(43,48,46,48),(43,56,46,56),(74,48,77,48),
        (74,56,77,56),(51,67,51,68),(69,67,69,68))
    rail(p,"hedge",(45,72,49,72),(71,72,75,72),(48,78,54,78),(66,78,72,78),
         (49,82,49,85),(71,82,71,85),(50,88,54,88),(66,88,70,88))
    rail(p,"white",(32,58,35,58),(85,58,88,58),(42,76,44,76),(76,76,78,76))
    outdoor_fixtures(p,trees=[(41,42),(34,41),(80,42),(87,41),(34,62),(87,62),(48,69),(74,69),
        (47,79),(74,79),(54,84),(68,84),(52,90),(70,90),(43,90),(78,90),(57,97),(65,97),
        (51,28),(70,28),(53,34),(68,34),(44,37),(78,37),(35,46),(87,46),(45,55),(76,55),(39,64),(82,64),(51,76),(70,76)],seats=[(47,51),(75,51),(55,75),(65,75),(51,86),(69,86),
        (50,32),(70,32),(37,58),(83,58)],lamps=[(57,28),(63,28),(45,37),(75,37),(40,47),(80,47),
         (40,57),(80,57),(53,62),(67,62),(53,72),(67,72),(56,80),(64,80),(54,93),(66,93),(57,99),(63,99)],
         urns=[(55,62),(65,62),(55,72),(65,72),(48,83),(72,83),(55,90),(65,90)])
    seat(p,55,75,"一阵风把喷水池的水雾吹到了这里。仰起头，能看见塔尖的灯。")
    seat(p,47,51,"栏杆旁的水中，映着棱镜塔弧形的拱门。")
    p.bed("iris",(50,79,54,81),(66,79,70,81),(51,84,53,85),(67,84,69,85),(45,49,46,50),(74,49,75,50))
    p.bed("rose",(50,87,54,87),(66,87,70,87),(44,77,47,78),(73,77,76,78),
          (56,96,57,97),(63,96,64,97),(46,68,50,70),(70,68,74,70))
    p.bed("mix",(34,43,35,46),(85,43,87,46),(80,59,81,62),(39,59,40,62),(50,33,52,35),(68,33,70,35))
    signs(p,(54,65,"棱镜塔　密阿雷道馆\n向北上台阶，进门后搭乘电梯。"),(63,81,"中央广场　向南是南侧广场。\n要去北侧广场，从塔旁的环道绕过去。"),
          (57,31,"沿左右两边都能绕到塔前。喷泉旁的观景台是看塔的好地方。"))
    resident(p,73,84,"woman","咖啡店老板","从我们家的桌边也能看见塔顶。再往东是车站大道。","right")
    resident(p,45,52,"picnicker","拍照的女孩","从塔底拍照，总是只照到门口。过来这里，整座塔都能装进镜头里！","right")
    p.npcs[-1]["kalos_observatory"]=True
    resident(p,33,55,"gentleman","晨跑的老人","我每天清早沿着水池绕两圈，第三圈一定会被面包的香味引走。","up")
    p.linking([(60,103),(60,95),(54,91),(60,83),(60,73),(60,65),(60,62),(65,67),(82,56),(83,44),(63,31),(60,22)])
    p.linking([(60,31),(37,44),(38,59),(52,74),(43,83),(56,92),(62,84),(77,84),(69,94)])


def theatres(p,rows):
    """Pairs of planters beside the doors, not along the whole pavement."""
    for x,y,dx in rows:place(p,"planter_compact",(x-dx,y),(x+dx,y))


def border(p,x,y,label):
    signs(p,(x-4,y+1,label+"关口"))
    place(p,"streetlamp",(x+4,y+1))
    theatres(p,[(x,y+1,2)])


@quarter(S,path="promenade")
def south(p):
    # Route 4 arrives by the notice at the laboratory junction. The
    # street by the cafe leads to the healing counter and Route 5.
    pin(p,spawn=(110,146),side8=(152,113))
    paving(p,[(48,142),(59,142),(66,149),(90,149),(101,146),(114,146),
              (118,142),(118,136),(128,126),(150,126),(155,121),(155,114),(163,106),(163,95)])
    paving(p,[(109,108),(109,126),(114,131),(119,131),(127,123),(141,123)],3)
    route(p,3,(109,119),(130,119),(130,116))
    route(p,3,(102,129),(102,132),(115,132),(119,136))
    route(p,3,(104,132),(98,132),(96,134),(96,144),(98,146),(102,146))
    route(p,3,(77,141),(77,149))
    route(p,3,(77,144),(92,144),(96,140))
    route(p,3,(123,149),(123,151),(115,151),(110,146))
    route(p,3,(123,151),(132,151),(138,145),(138,132),(144,126))
    route(p,3,(138,139),(153,139),(159,133),(166,133),(166,110),(162,106))
    route(p,2,(126,132),(126,136),(136,136),(138,134))
    route(p,2,(61,144),(61,154),(92,154),(95,157),(108,157),(116,149),k="trail")
    route(p,2,(90,142),(90,130),(89,129),(92,129),(96,126),(98,126),k="promenade")
    route(p,2,(90,140),(87,137),(87,134),(90,131),(94,131),(98,131),k="brick")
    route(p,2,(72,144),(69,141),(62,141),k="promenade")
    route(p,2,(155,115),(149,115),(146,112),(146,106),(153,106),(158,111),k="trail")
    square(p,109,132,6)
    p.square("promenade",(88,129,96,131),(89,132,91,140))
    square(p,90,146,5)
    square(p,138,139,6)
    p.square("promenade",(112,118,134,120),(139,124,149,127),(104,143,114,147),
             (72,141,81,144),(97,129,104,132),(156,133,163,135),(119,149,127,151))
    # Docks line only the river below the cafe, the other side of the
    # boulevard has planted courtyards and a raised observation garden.
    water=poly(p,(62,158),(90,158),(96,162),(112,162),(120,156),(128,156),
                (140,153),(143,154),(146,157),(140,160),(122,161),(114,166),(94,166),(88,163),(62,163))
    district(p,[(53,139,68,146),(62,138,98,156),(82,130,102,143),(95,123,114,135),
        (104,115,140,131),(110,138,142,152),(121,126,143,140),(143,119,167,140),
        (144,104,160,116),(96,145,114,159),(111,113,121,120)],water=water)
    from .backstreets import awning
    awning(p,116,117,False)
    theatres(p,[(144,124,2)])
    place(p,"streetlamp",(148,124))
    theatres(p,[(130,116,4),(109,143,2),(77,141,3),(159,133,3),(123,149,2)])
    taxi(p,113,144)
    basin(p,138,139)
    patio(p,102,131)
    patio(p,98,129)
    patio(p,116,121)
    patio(p,83,143)
    patio(p,79,153)
    patio(p,88,153)
    rail(p,"iron",(63,157,89,157),(95,160,112,160),(119,155,129,155))
    rail(p,"white",(69,138,72,138),(81,138,83,138),(84,132,87,132),(133,118,136,118),
         (126,133,129,133),(132,133,135,133),(145,110,145,113))
    rail(p,"hedge",(103,134,106,134),(109,135,113,135),(85,139,87,139),(85,140,85,142),
        (144,134,153,134),(148,106,152,106),(132,144,134,144),(131,145,131,148),(62,137,67,137))
    outdoor_fixtures(p,trees=[(53,139),(59,139),(61,148),(68,141),(72,136),(83,136),
           (93,133),(84,151),(90,156),(72,156),(63,155),(67,155),(95,150),(101,155),(108,155),
           (103,140),(115,139),(101,135),(93,130),(113,127),(122,123),(139,118),(134,131),
           (124,141),(133,147),(129,153),(144,143),(149,130),(154,133),(165,130),
           (163,118),(152,111),(147,115),(168,106),(160,101),(166,101)],
        seats=[(65,152),(75,156),(86,156),(106,159),(90,141),(116,125),
               (132,138),(144,141),(161,137),(161,120),(150,114)],
        lamps=[(56,145),(65,144),(71,146),(82,146),(95,143),(95,153),(103,143),
               (115,147),(120,149),(130,149),(136,143),(140,143),(136,135),(140,135),
               (123,117),(137,117),(146,138),(156,135),(163,135),(158,105),(168,105),
               (112,112),(106,119),(105,129),(113,131),(113,118),(119,118)])
    seat(p,75,156,"河水顺着石壁流过去，带着一片落下的花瓣。")
    seat(p,132,138,"从东边走来一群学生，每个人手里都拿着研究所发的本子。")
    seat(p,116,125,"点心才刚出炉，热乎乎的香味一直飘到长椅边。")
    p.bed("iris",(56,139,60,139),(64,149,66,150),(73,145,75,145),(83,137,85,138),(84,140,84,142),
          (97,154,100,155),(110,149,112,151),(124,138,129,140),(131,134,134,135),
          (148,131,151,133),(159,116,162,117),(160,102,160,104),(92,137,94,139))
    p.bed("rose",(55,146,60,146),(82,141,85,142),(68,155,73,156),(88,154,89,156),
        (98,158,103,159),(102,136,104,137),(99,141,100,143),(113,124,117,126),(135,120,138,121),
        (146,135,152,136),(142,114,144,118),(150,107,152,110),(161,124,164,126),(124,153,128,154))
    p.bed("mix",(124,117,126,118),(134,116,136,117),(109,133,112,134),
         (135,146,137,148),(151,141,154,142),(80,145,83,145),(153,106,154,107))
    signs(p,(139,125,"密阿雷市　４号道路关口\n往西北是布拉塔诺博士的研究所。沿主路往西可到宝可梦中心。"),
        (124,116,"布拉塔诺宝可梦研究所\n入口在正中间，有烧瓶标志的楼。"),
        (105,120,"向北是南侧广场。向南到日轮咖啡馆和宝可梦中心。"),
        (99,132,"日轮咖啡馆　阳光最好的座位就在靠窗的那一排。"),
        (88,143,"南侧胡同　从这里沿砖路向北，在拱门里左转。沿砖路向东可以绕到日轮咖啡馆。"),
        (103,144,"宝可梦中心在这条街的北侧。\n往西走到底，经过西南大道就能找到５号道路。"),
        (72,142,"一星餐厅　门前的空位请留给等候叫号的客人。"),
        (151,124,"向东北通往车站大道。\n向西经过研究所，向南过喷泉可到河边。"))
    resident(p,136,124,"scientist","研究员","布拉塔诺博士在研究所三楼等人呢。沿北边的花坛往左走就到了。","right")
    resident(p,128,117,"schoolkid","见习生","我把作业落在研究所里了。唔……今天是研究宝可梦的进化。","up")
    resident(p,105,131,"beauty","客人","刚刚经过的那个人是卡露妮吗？连进咖啡馆的时候都像在拍电影。","left")
    resident(p,116,118,"clerk","点心店店员","我这里是露天茶座。密阿雷格雷派饼在北侧大道卖，在宝可梦中心西南边的露天小摊。","left")
    resident(p,110,144,"woman","旅行者","如果在密阿雷迷了路，找黄色的车子。司机能带你去你走过的街区。","right")
    resident(p,79,144,"gentleman","候位的客人","刚才那位训练家，居然在第一道菜凉掉之前就结束了对战。","right")
    resident(p,80,155,"fisherman","码头工人","沿着栏杆走，还能找到露天的桌子。点杯咖啡就能坐一下午。","down")
    resident(p,143,138,"schoolkid","放学的小孩","喷泉左边那条小路通到宝可梦中心。要不要抄近道？","left")
    p.linking([(144,124),(137,126),(130,116),(116,119),(89,129),(109,109),(109,129),(102,129),
               (96,136),(109,143),(110,146),(77,141),(49,142)])
    p.linking([(58,142),(66,154),(94,154),(101,157),(111,152),(123,149),(139,145),
               (144,139),(159,133),(166,119),(163,96)])


def skyline(p,rim):
    """Rear walls of perimeter blocks. Fit entire roofs behind the
    playable contour. A partial wall would suggest a false entrance."""
    from .mansard import FACINGS,balustrade,window,hip,ROOFS,chimney
    from functools import lru_cache
    from PIL import Image
    @lru_cache(None)
    def block(width,rows,face):
        w=width*16
        h=rows*16
        shade=["limestone","ice","milk","lavender","shell","ink"][face]
        hues=["slate","teal","aqua","slate","rust","blue"][face]
        main,low,base,deep,edge=FACINGS[shade]
        pic=Image.new("RGBA",(w,h))
        d=ImageDraw.Draw(pic)
        d.rectangle((1,31,w-2,h-1),fill=main,outline=deep)
        d.rectangle((w-7,32,w-3,h-2),fill=base)
        d.rectangle((3,32,6,h-3),fill=low)
        eave=h-6-(rows-3)*18
        for i in range(rows-3):
            y=h-4-i*18
            d.line((1,y,w-2,y),fill=deep,width=3)
            d.line((1,y-1,w-2,y-1),fill=edge)
            for j in range(width-1):
                a=round(14+j*(w-28)/(width-2))
                window(pic,a-4,y-14,9,10,flowers=i==0 and (j+face)%3==0)
                if i==1 and j%2==0:balustrade(d,a-7,y-1,14)
        hip(pic,0,5,w-1,eave,ROOFS[hues],metal=face!=4)
        chimney(pic,w-14 if face%2 else 11,1)
        for a in range(17,w-9,27):
            d.rectangle((a-5,eave-14,a+4,eave-6),fill="#59718c",outline=deep)
            d.line((a-4,eave-13,a+3,eave-13),fill="#96bbca",width=2)
            d.line((a-5,eave-15,a+5,eave-15),fill=edge)
        return pic

    # Fit the larger faces first, leaving a buffer of clipped foliage on
    # irregular bends. Far beyond the camera nothing needs to be drawn.
    view=ndimage.distance_transform_cdt(rim,metric="chessboard")
    available=rim.copy()
    chosen=[]
    for span,depth in [(7,7),(5,6),(4,5)]:
        trim=ndimage.minimum_filter(available,size=(depth,span),mode="constant",cval=0)
        candidates=sorted(zip(*np.nonzero(trim&(view<=8))),
                          key=lambda q:(view[q],speckle(int(q[1]),int(q[0]),p.salt)))
        for y,x in candidates:
            x=int(x);y=int(y)
            a,b=x-span//2,y-depth//2
            if not available[b:b+depth,a:a+span].all():continue
            if not view[b:b+depth,a:a+span].min()<=4:continue
            if speckle(a,b,p.salt+4)%9<2:continue
            available[max(0,b-1):b+depth+1,max(0,a-1):a+span+1]=False
            chosen.append((a,b,span,depth,speckle(b,a,p.salt)%6))
    def build(pic):
        for x,y,span,depth,face in chosen:
            model=block(span,depth,face)
            pic.paste(model,(x*16,y*16),model)
    p.feature(build)


@quarter(SW,path="promenade")
def southwest(p):
    pin(p,spawn=(32,140))
    # Fork to the waterside office at the first square. The quieter
    # west bank connects both sides of the long park by the city gate.
    paving(p,[(85,208),(74,208),(55,189),(40,189),(32,181),(32,152),
              (27,147),(27,125),(19,117),(19,92),(23,88),(23,73),(30,66),(30,60)])
    paving(p,[(27,139),(63,139)])
    route(p,3,(32,173),(43,173),(48,178),(48,189))
    route(p,3,(17,164),(17,169),(21,173),(32,173))
    route(p,3,(17,164),(17,155),(23,149),(29,149))
    route(p,3,(8,121),(8,124),(24,124),(26,126))
    route(p,3,(38,136),(38,139))
    route(p,2,(12,124),(12,143),(19,150),(24,150),k="trail")
    route(p,3,(19,104),(28,104),(30,102),(30,101))
    route(p,3,(23,80),(30,80),(30,78))
    route(p,2,(31,80),(35,83),(35,91),(31,95),(31,100),k="trail")
    route(p,2,(68,203),(68,193),(62,187),(56,187),k="trail")
    route(p,2,(57,140),(57,152),(55,154),(43,154),(42,153),(34,153),k="trail")
    route(p,2,(37,141),(37,153))
    square(p,22,88,6)
    square(p,28,138,6)
    square(p,32,172,7)
    square(p,68,202,5)
    p.square("promenade",(16,164,20,166),(34,136,42,138),(41,171,47,174),(6,122,13,124),
             (26,101,32,104),(24,78,34,80))
    pond=oval(p,(40,144,54,151),(42,147,52,152))
    water=poly(p,(10,130),(10,147),(11,151),(11,157),(8,157),(5,151),(5,132))
    water|=poly(p,(22,157),(24,153),(26,153),(27,159),(27,167),(24,170),(22,168),(22,158))
    water|=pond
    district(p,[(12,96,32,114),(24,73,36,97),(9,119,30,133),(15,134,34,150),
              (30,133,60,156),(16,150,35,178),(31,169,50,188),(46,181,61,194),
              (59,186,69,203),(69,204,81,211),(24,67,29,74)],water=water)
    p.decorative=water
    border(p,38,135,"５号道路")
    taxi(p,45,137)
    basin(p,22,88)
    basin(p,32,172)
    mosaic(p,28,138,"#4d8b98",40)
    mosaic(p,68,202,"#9c5b59",36)
    patio(p,43,175)
    patio(p,39,175)
    patio(p,21,175)
    theatres(p,[(43,171,2),(30,101,2),(8,121,2),(30,78,2),(17,164,3)])
    rail(p,"iron",(21,160,21,164),(28,154,28,164),
          (9,129,10,129),(11,130,11,140),(43,143,50,143),(55,146,55,150))
    rail(p,"white",(16,73,18,73),(31,85,31,90),(7,127,12,127),(12,155,12,158),
        (34,159,39,159),(41,159,45,159),(49,180,49,184),(54,183,58,183),
        (66,208,70,208),(71,209,71,211))
    rail(p,"hedge",(15,91,15,96),(23,97,26,97),(29,108,31,108),(20,127,23,127),
        (32,146,35,146),(48,135,56,135),(49,156,56,156),(25,179,29,179),(38,179,44,179),
        (61,191,65,191),(64,197,65,197))
    outdoor_fixtures(p,trees=[(26,68),(36,69),(35,74),(35,79),(28,85),(17,82),(13,99),
        (14,107),(25,111),(28,114),(15,118),(12,118),(7,126),(22,131),(17,138),
        (16,144),(21,143),(33,134),(35,149),(42,142),(52,142),(56,136),(45,153),
        (41,157),(25,152),(35,160),(39,165),(15,168),(19,172),(27,177),(38,178),
        (45,182),(50,185),(55,186),(63,193),(70,197),(79,204),(76,213),(64,204)],
        seats=[(31,84),(29,106),(20,135),(48,142),(50,153),(37,156),(22,177),(41,181),(60,189),(68,206)],
        lamps=[(26,65),(34,65),(26,78),(34,78),(18,84),(27,91),(17,101),(24,103),(14,123),
            (15,132),(22,140),(31,141),(51,137),(54,154),(33,154),(21,166),(15,166),
            (27,169),(37,169),(27,175),(36,175),(39,171),(47,171),(40,187),(52,187),
            (62,199),(73,201),(77,211),(81,206)])
    seat(p,48,142,"池水里的浮叶打着旋，西南大道喧闹的脚步声在这里轻了许多。")
    seat(p,22,177,"有个滑轮手数着步子来回练习，经过喷泉时刚好停下。")
    p.bed("rose",(32,71,34,74),(27,86,29,89),(16,96,17,100),(22,107,25,109),
        (13,116,15,117),(15,128,18,130),(32,147,35,148),(53,144,54,146),(48,155,56,155),
        (36,158,38,158),(37,180,44,180),(42,185,49,186),(62,194,65,196),(75,211,80,212))
    p.bed("mix",(13,110,15,112),(10,125,13,126),(18,133,20,134),(33,132,34,134),
        (50,134,55,134),(53,151,55,153),(24,150,26,151),(40,161,43,164),(34,180,37,183),
        (51,184,54,185),(57,183,60,187),(69,195,72,196),(72,202,74,205))
    p.bed("iris",(24,77,26,77),(31,91,34,92),(27,110,30,112),(14,141,15,144),
        (37,143,40,145),(33,156,36,158),(18,166,21,168),(17,174,18,177),(39,176,42,177),
        (52,191,55,193),(61,196,63,197),(65,206,66,208))
    signs(p,(72,206,"西南大道　绕过西北边的喷泉就是办公楼和咖啡馆。\n沿主路向北，可到５号道路关口。"),
          (36,172,"西　南侧大道办公楼\n东　内向咖啡馆\n北　５号道路关口"),
          (22,138,"向东过圆形路口，钟楼下面就是５号道路关口。\n再往东是南侧广场。"),
          (25,120,"沿路向北通往北侧大道。\n去研究所，请向南经过办公楼再转向东。"),
          (14,165,"南侧大道办公楼　欢迎入内参观。"))
    resident(p,76,205,"man","赶路的青年","走到下个大喷泉接着往北。不认识路的话，等看到钟楼就对了。","left")
    resident(p,35,174,"camper","滑轮手","我还没学会平行滑行。听说喷泉左边那栋办公楼里，有位很厉害的前辈。","left")
    resident(p,45,174,"woman","咖啡店的客人","门上写着内向咖啡馆。一个人来这里坐坐，也很自在。","up")
    resident(p,42,144,"fisherman","养鱼人","这里只能观赏，想钓鱼的话得去城外。","down")
    resident(p,33,137,"ranger","指路员","５号道路关口就在旁边。要去古木镇，进门后往西走。","right")
    resident(p,26,90,"youngster","玩水的男孩","水面上映出来的钟楼怎么是倒着的呢？","left")
    p.linking([(84,208),(68,202),(47,189),(43,171),(32,168),(17,164),(29,149),(38,136),
               (62,139),(27,139),(8,121),(19,104),(30,101),(23,80),(30,78),(30,61)])


@quarter(N,path="promenade")
def north(p):
    # The sector curves east past the museum. Keep a second, slower
    # waterfront walk with its own entries to the first two galleries.
    pin(p,spawn=(91,42),side2=(80,49),side1=(55,70))
    paving(p,[(27,142),(27,91),(33,85),(39,85),(44,80),(44,74),(55,63),
              (77,41),(99,41),(112,45),(131,45),(142,56),(174,56)])
    paving(p,[(27,116),(18,116),(18,112)],3)
    paving(p,[(60,58),(61,74),(61,89)],3)
    route(p,3,(60,82),(78,82),(82,78),(82,69),(77,64),(61,64))
    route(p,2,(61,74),(69,74),(69,65),(73,65),(76,68),(82,68),k="brick")
    route(p,3,(77,80),(77,82))
    route(p,3,(82,72),(89,65),(89,41))
    route(p,3,(44,79),(37,79),(37,78))
    route(p,3,(27,130),(32,135),(39,135),(39,131))
    route(p,2,(27,122),(34,122),(38,118),(38,104),(35,101),(27,101),k="trail")
    route(p,3,(66,45),(66,48),(73,48),(78,43))
    route(p,3,(89,38),(89,42))
    route(p,3,(98,42),(110,54),(118,59),(140,59),(140,53))
    route(p,3,(118,59),(118,57))
    route(p,2,(118,45),(118,38),(121,35),(121,31))
    route(p,2,(121,32),(128,32),(134,38),(134,46))
    route(p,2,(73,48),(73,52),(80,59),(88,59),(97,59),(102,54),(109,54),k="trail")
    route(p,2,(146,56),(146,62),(152,68),(164,68),(167,65),(167,56),k="trail")
    square(p,27,108,6)
    square(p,61,65,7)
    square(p,88,44,6)
    square(p,127,45,6)
    square(p,157,56,6)
    p.square("promenade",(13,112,23,117),(33,78,42,81),(71,80,80,84),
        (84,38,94,41),(111,57,122,60),(123,57,142,59),(118,31,125,33))
    water=poly(p,(39,100),(46,95),(56,95),(56,99),(47,99),(44,102),(44,120),(47,123),(47,126),
                   (42,126),(39,123))|oval(p,(93,44,102,56),(150,60,164,65))
    district(p,[(18,113,37,124),(25,125,43,137),(25,97,39,113),(24,83,35,98),(33,74,46,86),
                 (45,67,63,76),(56,53,79,83),(69,41,95,69),(95,40,110,58),(117,30,135,54),
                 (126,48,139,59),(148,56,167,67),(151,50,164,58)],water=water)
    p.decorative=water
    border(p,140,52,"１３号道路")
    border(p,18,111,"１４号道路")
    taxi(p,68,82)
    basin(p,27,108)
    basin(p,61,65)
    basin(p,157,56)
    mosaic(p,88,44,radius=36)
    mosaic(p,127,45,radius=40)
    stairs(p,75,81,79,82)
    theatres(p,[(77,80,4),(37,78,3),(89,38,2),(39,131,2),(121,31,2)])
    from .backstreets import awning
    awning(p,80,48,True)
    p.square("promenade",(78,49,82,50))
    patio(p,70,50)
    patio(p,78,54)
    patio(p,83,54)
    rail(p,"iron",(38,100,38,108),(38,110,38,117),(38,122,38,125),(92,47,92,52),
        (103,48,103,53),(152,59,154,59),(160,59,162,59),(151,66,163,66))
    rail(p,"hedge",(31,104,34,104),(33,113,36,113),(33,127,36,127),(33,133,36,133),
         (48,70,50,70),(48,71,48,74),(57,72,57,74),(65,72,65,77),(70,66,75,66),
         (75,68,75,72),(84,51,85,51),(95,59,97,59),(124,35,128,35),(129,35,129,39),
         (111,49,113,49),(123,53,128,53))
    rail(p,"white",(30,87,37,87),(46,78,49,78),(67,77,69,77),(67,84,74,84),(80,84,83,84),
         (73,50,76,50),(83,46,84,46),(131,57,133,57),(145,52,150,52))
    outdoor_fixtures(p,trees=[(22,133),(33,131),(32,121),(16,120),(36,125),(32,114),(24,102),
        (35,98),(28,90),(41,88),(39,83),(51,76),(44,70),(55,68),(57,75),(67,74),(69,65),
        (83,79),(80,68),(85,57),(77,58),(68,57),(74,51),(80,40),(87,49),(106,43),
        (115,49),(114,41),(124,33),(132,38),(137,41),(122,55),(128,55),(146,54),
        (150,61),(166,62),(160,51),(153,51),(155,69)],
        seats=[(34,110),(33,124),(51,73),(71,70),(68,79),(87,55),(96,58),
               (124,50),(135,61),(157,67),(158,52)],lamps=[(23,135),(30,136),(24,112),(30,112),
            (22,97),(30,95),(33,79),(41,79),(56,61),(66,61),(56,69),(66,69),(66,81),(71,81),(83,81),
            (86,65),(92,65),(63,46),(72,46),(85,39),(93,39),(106,50),(122,41),(132,41),(122,49),
            (132,49),(114,58),(123,58),(152,54),(162,54),(167,59)])
    seat(p,71,70,"美术馆前的树影在地砖上移动。有位画家正等着它落在花圃上。")
    seat(p,34,110,"沿着浅水渠走过来，耳边终于听不到大道上车子的声音了。")
    p.bed("iris",(34,128,37,129),(31,105,35,107),(34,114,37,116),(34,91,35,96),
        (48,75,54,76),(67,76,69,76),(71,67,73,69),(83,74,84,77),(81,51,83,52),(78,60,83,62),
        (87,37,92,38),(111,50,115,51),(125,36,128,38),(125,54,127,56),(146,51,150,51),(159,66,161,67))
    p.bed("rose",(34,119,36,122),(32,101,36,103),(36,82,39,83),(49,71,55,72),(63,68,65,70),
        (75,85,79,85),(70,77,72,78),(78,52,79,53),(68,53,73,55),(85,60,87,63),(116,46,119,48),
        (124,51,128,52),(119,34,122,34),(144,59,146,61),(166,65,168,68))
    signs(p,(24,130,"北侧大道　到１４号道路请往北，看到钟楼后向左拐。\n往南是西南大道。"),
        (32,100,"北　美术馆、宝可梦中心、１３号道路\n南　１４号道路、西南大道"),
        (54,64,"向东直走到喷泉，沿南边的小路去北侧广场。\n从广场往南可到棱镜塔。"),
        (64,74,"北侧胡同　穿过小花园能到美术馆后面。往北穿过露天茶座，可以看见青顶拱门。"),
        (68,45,"派饼小巷　沿拱门走进去。格雷派饼摊在东南边的露天茶座。"),
        (120,57,"关口小巷　东边是１３号道路关口。再往东是车站大道。"),
        (70,80,"密阿雷美术馆　入口就在台阶上方。"),
        (93,42,"往南经过运河边，可到美术馆。\n转进北侧广场，就能绕到棱镜塔。"),
        (136,56,"密阿雷市北侧大道\n过了西边的宝可梦中心，向南去美术馆、中央广场。向东可到车站。"))
    resident(p,142,55,"scientist","电力工人","去棱镜塔？沿路向西，在宝可梦中心往南拐，过了美术馆再往南就到了。","left")
    resident(p,67,51,"woman","姐妹俩的妈妈","她们总是先去美术馆，然后才来这里分一块点心。","right")
    resident(p,79,83,"gentleman","画家","今天的展厅里挂了好几幅熟悉的风景，走过的路都认得出来。","left")
    resident(p,58,73,"camper","滑轮手","我绕喷泉滑行的时候，曾经看见有人在台阶那边练习后空翻。","up")
    resident(p,30,120,"ranger","巡逻员","１４号道路通往香薰市。沼泽里不好走，别在泥地上加速。","left")
    resident(p,156,59,"fisherman","看守人","这边的池子里养着观赏鱼，钓竿还是先收起来吧。","down")
    p.linking([(27,141),(18,112),(27,115),(35,114),(27,96),(37,78),(49,74),(61,71),
         (61,88),(77,80),(82,73),(89,38),(119,45),(140,53),(157,59),(173,56)])
    p.linking([(38,131),(27,125),(27,95),(47,70),(66,45),(80,57),(88,44),(121,31),(118,57),(136,59)])


def service_tracks(p,x,y,right):
    """Two platform cuts behind the concourse. No walkable cells above
    the rails. Short canopies cover the non-playable ends of the siding."""
    from .details import railtrack
    support(p,{(i,j) for i in range(x,right+1) for j in range(y-2,y+4)})
    p.box("slate",(x,y-2,right,y+3))
    p.road[y-2:y+4,x:right+1]=""
    railtrack(p,x,y,right)
    railtrack(p,x,y+2,right)
    def rolling_stock(pic):
        d=ImageDraw.Draw(pic)
        ink="#363d55"
        u=x*16+14;v=y*16+9
        while u+76<(right+1)*16:
            d.rectangle((u,v-10,u+83,v-5),fill=ink)
            for off in (9,17,56,64):
                d.ellipse((u+off-4,v-4,u+off+4,v+4),fill="#485161",outline=ink)
                d.line((u+off-1,v-1,u+off+1,v-1),fill="#c3c3c4",width=2)
            d.rounded_rectangle((u,v-31,u+75,v-2),radius=4,fill="#eee8cc",outline=ink)
            d.rectangle((u+1,v-26,u+74,v-18),fill="#768894",outline=ink)
            d.line((u+1,v-28,u+74,v-28),fill="#bdaf9b")
            d.line((u+1,v-6,u+74,v-6),fill="#d26140",width=3)
            d.line((u+1,v-8,u+74,v-8),fill="#edac4b")
            for a in (5,61,15,25,35,45):
                d.rectangle((u+a,v-24,u+a+7,v-16),fill="#66afca",outline=ink)
                d.line((u+a+1,v-21,u+a+4,v-23),fill="#c7ffff",width=2)
            for a in (5,61):
                d.rectangle((u+a-1,v-15,u+a+8,v-3),fill="#b8babe",outline=ink)
                d.line((u+a+3,v-13,u+a+3,v-5),fill="#f7eee1")
            u+=82
        for a in (x*16,(right+1)*16-9):
            d.rectangle((a,v-40,a+8,v+38),fill="#7a776d",outline=ink)
            for j in range(v-39,v+38,6):d.line((a+2,j,a+6,j),fill="#d7d5ab")
    p.feature(rolling_stock)


@quarter(E,path="promenade")
def stations(p):
    pin(p,spawn=(86,147))
    # Railway Street curves around the whole station block. Pedestrians
    # arriving from the plaza get a direct walk to the ticket gates.
    paving(p,[(33,37),(47,37),(60,50),(71,50),(76,55),(76,61),(84,69),(86,69),
              (89,72),(89,115),(83,121),(77,127),(77,151),(82,156),(82,166),(88,172),(88,181)])
    paving(p,[(65,83),(76,83),(82,89),(90,89)],3)
    paving(p,[(67,139),(77,139),(77,147),(93,147),(99,141)],3)
    route(p,3,(83,61),(83,65),(80,68),(78,74),(71,81))
    route(p,3,(83,66),(97,66),(97,64))
    route(p,3,(98,66),(100,68),(100,76),(96,80),(96,84),(96,89),(89,89))
    route(p,2,(88,73),(96,73),(99,70),k="trail")
    route(p,3,(78,102),(78,105),(89,105),(102,113),(102,111))
    route(p,3,(89,114),(102,114),(102,111))
    route(p,2,(76,105),(71,110),(71,119),(75,123),(84,123))
    route(p,3,(101,129),(101,131),(87,131),(77,141))
    route(p,3,(85,144),(85,147))
    route(p,3,(97,154),(97,157),(82,157))
    route(p,2,(88,163),(88,166),(83,166))
    route(p,2,(96,146),(103,146),(107,150),(107,159),(101,165),(89,165),k="trail")
    route(p,2,(60,48),(60,43),(65,38),(76,38),(81,43),(81,49),(77,53),(74,53),k="trail")
    p.square("promenade",(78,145,94,148),(81,144,89,146),(80,64,102,67),(90,69,100,71),(92,84,99,87),
        (75,102,82,106),(97,111,106,114),(95,129,106,132),(85,163,92,165))
    square(p,50,40,5)
    square(p,73,82,6)
    square(p,89,106,6)
    square(p,82,126,5)
    square(p,84,152,5)
    lake=oval(p,(62,39,79,47),(62,42,68,45),(94,91,105,106),(75,110,84,121))
    lake&=~patch(p,(94,103,101,107))
    district(p,[(44,36,56,45),(57,37,82,54),(77,55,100,74),(73,74,98,89),
             (74,90,93,109),(68,106,101,124),(83,117,106,133),
             (68,132,90,147),(85,144,107,166),(81,157,91,171),(103,132,108,138),(89,135,125,142)],water=lake)
    p.decorative=lake
    service_tracks(p,89,138,125)
    rail(p,"iron",(89,142,125,142),(89,135,125,135),(73,110,73,117),
         (93,94,93,102),(61,40,61,44),(66,48,75,48))
    border(p,102,110,"１６号道路")
    taxi(p,91,144)
    basin(p,73,82)
    basin(p,89,106)
    basin(p,50,40)
    mosaic(p,82,126,radius=34)
    mosaic(p,84,152,radius=38)
    stairs(p,95,65,99,65)
    theatres(p,[(97,64,4),(83,61,3),(96,84,2),(78,102,2),(85,144,3),(88,163,2),(97,154,3)])
    patio(p,78,106)
    patio(p,99,68)
    patio(p,95,68)
    rail(p,"hedge",(55,40,58,40),(58,41,58,44),(69,77,72,77),(73,72,75,72),
         (93,76,95,76),(98,76,99,76),(74,93,81,93),(79,94,79,96),(91,123,94,123),
         (93,126,93,128),(89,149,92,149),(102,153,106,153),(94,162,99,162))
    rail(p,"white",(80,39,80,42),(87,54,90,54),(94,78,97,78),(81,109,84,109),
        (85,115,85,118),(69,122,72,122),(72,134,74,134),(74,144,74,148),(84,158,85,158),(92,170,96,170))
    outdoor_fixtures(p,trees=[(40,42),(45,33),(54,36),(58,46),(64,48),(77,49),(72,54),
        (79,56),(89,57),(103,61),(87,62),(83,70),(75,75),(95,74),(101,79),(74,87),
        (83,92),(77,94),(84,98),(99,88),(72,107),(81,108),(84,110),(95,106),(88,120),
        (99,122),(86,133),(80,139),(71,135),(72,144),(98,146),(104,149),(100,159),
        (106,157),(92,159),(83,168),(90,170),(91,177)],
        seats=[(58,38),(71,37),(91,67),(82,76),(80,91),(88,121),(82,135),
               (83,149),(91,151),(104,155),(93,164)],
        lamps=[(42,34),(42,40),(62,52),(75,50),(79,64),(87,64),(91,65),(102,65),
           (68,84),(77,84),(86,95),(92,95),(74,103),(82,103),
           (87,110),(91,110),(79,123),(86,127),(96,130),(105,130),
           (81,145),(89,145),(95,145),(81,155),(87,155),(93,155),(101,155),(85,175),(91,175)])
    seat(p,83,149,"列车在站台停稳，乘客们推着一模一样的行李箱下车了。")
    seat(p,82,76,"从这里看酒店的大钟很方便。才坐了片刻，分针就又走了一格。")
    p.bed("rose",(45,34,48,35),(51,35,54,37),(61,46,65,48),(66,50,71,51),
        (81,63,86,64),(88,59,90,63),(101,64,103,66),(96,74,99,75),(80,74,83,75),
        (71,73,73,75),(77,91,83,92),(81,97,83,99),(95,104,99,105),(87,118,93,120),
        (90,125,92,128),(98,132,104,133),(81,134,86,135),(70,141,72,143),
        (102,157,105,159),(91,166,96,168),(84,168,85,170))
    p.bed("mix",(41,32,44,33),(58,51,62,53),(76,47,79,49),(84,58,88,59),
        (77,78,79,80),(82,94,83,97),(95,87,99,88),(72,116,74,119),(76,121,79,122),
        (99,116,103,118),(95,123,97,126),(86,149,88,150),(103,150,105,152),
        (92,163,97,164),(90,171,91,174))
    signs(p,(77,54,"车站大道　南行可到密阿雷车站。\n东边有对战检验中心、密阿雷大酒店。"),
       (90,64,"密阿雷大酒店　需要住宿或打工，请找一楼经理。"),
       (86,83,"向西经过喷泉，通往北侧广场。\n向南经过１６号道路关口，通往车站。"),
       (75,105,"胜利咖啡馆　今日照常营业。"),
       (93,115,"向南绕过铁路站台可到密阿雷车站。\n沿东侧的路走，钟楼下是１６号道路关口。"),
       (73,140,"东南　密阿雷车站，西　南侧广场"),
       (80,144,"密阿雷车站　往奇楠市的列车请进站后凭车票乘坐。"),
       (84,166,"沿大道向南可到４号道路、布拉塔诺博士的研究所。"))
    resident(p,84,63,"blackbelt","挑战者","对战检验中心的考官就在里面。我想知道，和上个月比有没有进步。","up")
    resident(p,98,65,"gentleman","酒店门童","前台在大厅里面。往东几步还有户外座位，等人的时候可以坐一会儿。","down")
    resident(p,78,78,"picnicker","散步的女孩","左手边是北侧广场，想找那家果汁馆就往那边去。","left")
    resident(p,103,112,"ranger","巡道员","１６号道路关口就在后面。出了城，下雨天走草地可要留心。","left")
    resident(p,87,145,"clerk","站务员","要去奇楠市？先把车票拿好，别落在外面的长椅上。","left")
    resident(p,91,157,"woman","接站的人","我妹妹从南侧大道过来。我们说好在车站门口的黄色车子旁见面。","up")
    p.linking([(34,37),(66,38),(83,61),(97,64),(96,84),(66,83),(78,102),(102,111),
            (101,129),(68,139),(85,144),(97,154),(88,163),(88,180)])


def canal(p,l,t,r,b,bridges):
    """Reserve towpaths and solid, level decks. The caller adds the
    two railings to each bridge after the water grid has been resolved."""
    water=patch(p,(l,t,r,b))
    for v in bridges:
        water&=~patch(p,(l,v-3,r,v+3))
        p.square("teak",(l,v-3,r,v+3))
    return water


def parapets(p,l,t,r,b,bridges):
    starts=[t]+[v+4 for v in bridges]
    ends=[v-4 for v in bridges]+[b]
    for y,z in zip(starts,ends):
        if z>y:rail(p,"iron",(l-1,y,l-1,z),(r+1,y,r+1,z))
    for v in bridges:
        rail(p,"iron",(l-1,v-3,r+1,v-3),(l-1,v+3,r+1,v+3))
        place(p,"streetlamp",(l-2,v-3),(r+2,v-3),(l-2,v+3),(r+2,v+3))


@quarter(PN,path="promenade")
def magenta(p):
    pin(p,spawn=(183,105))
    # The canals are narrow interruptions in long, parallel promenades,
    # not walls. Four aligned bridges keep each row of shops connected.
    paving(p,[(67,106),(85,106),(95,96),(121,96),(132,107),(157,107),
              (168,96),(181,96),(187,98),(200,98)])
    paving(p,[(117,52),(117,83),(114,86),(114,96),(117,99),(117,110),
              (123,116),(132,116),(132,143)],3)
    route(p,3,(85,106),(90,111),(90,115),(84,119),(84,124),(110,124),(121,113))
    route(p,3,(79,113),(79,116),(91,116),(97,122))
    route(p,3,(76,97),(76,101),(90,101))
    route(p,3,(82,87),(82,90),(88,96),(95,96))
    route(p,3,(76,101),(86,91),(93,91),(104,80),(104,76),(117,76))
    route(p,3,(93,110),(108,110),(114,104),(114,96))
    route(p,3,(105,111),(105,117),(111,123))
    route(p,3,(117,75),(134,75),(134,71))
    route(p,3,(134,75),(152,75),(152,76),(155,79),(166,79),(172,85),(172,96))
    route(p,3,(134,76),(134,91),(148,105))
    route(p,3,(134,91),(158,91),(166,99))
    route(p,3,(152,76),(152,92),(158,98),(158,107))
    route(p,3,(175,86),(175,88),(181,88),(188,95),(188,103),(183,103))
    route(p,3,(183,103),(183,108),(180,111),(166,111),(161,106))
    route(p,3,(179,116),(179,120),(171,120),(162,129),(145,129),(139,123),(132,123))
    route(p,3,(179,120),(186,120),(190,116),(190,101))
    route(p,3,(133,116),(141,116),(146,111),(146,107))
    route(p,3,(152,120),(152,122),(142,122),(135,115))
    route(p,2,(162,129),(162,115),(159,112),(158,108))
    route(p,2,(123,67),(130,60),(140,60),(146,66),(146,75),k="trail")
    route(p,2,(125,86),(121,90),(121,106),(123,108),(135,108))
    p.square("promenade",(79,87,85,90),(74,97,79,99),(102,76,107,78),(74,113,84,116),
           (87,122,92,125),(105,123,111,125),(131,73,137,76),(150,76,155,79),
           (169,86,180,88),(178,103,185,106),(173,116,185,120),(151,120,154,123),(159,127,165,129))
    square(p,97,96,8,"rose")
    square(p,117,75,7)
    square(p,134,91,6)
    square(p,159,107,7,"rose")
    square(p,185,96,7,"rose")
    square(p,132,125,7)
    water=canal(p,139,68,144,102,[75,91])
    water|=canal(p,99,89,102,119,[96,110])
    water|=oval(p,(125,60,139,65),(96,82,100,85),(155,81,167,88))
    district(p,[(74,90,96,117),(91,80,109,96),(102,75,122,103),(80,108,117,126),(110,97,131,116),
         (115,62,136,83),(125,58,144,66),(123,70,157,106),(145,79,177,97),(157,92,189,112),
         (135,105,169,129),(163,111,190,122),(123,115,143,131)],water=water)
    p.decorative=water
    parapets(p,139,68,144,102,[75,91])
    parapets(p,99,89,102,119,[96,110])
    taxi(p,174,105)
    basin(p,94,96)
    basin(p,117,75)
    basin(p,159,107)
    basin(p,185,94)
    # Two usable rows between the fountain and the roof of the clinic.
    p.data["street_refuges"]=[[x,y,x,93 if y==94 else 96] for y in (94,95) for x in range(184,187)]
    mosaic(p,132,125,"#a76780",41)
    mosaic(p,134,91,radius=40)
    for x,y in [(93,124),(107,113),(111,113),(110,80),(152,126),(176,118),(183,118),(165,117)]:patio(p,x,y)
    theatres(p,[(183,103,2),(89,122,2),(76,97,3),(108,123,2),(79,113,3),
                (174,86,3),(179,116,4),(162,127,2),(152,120,2),(152,76,2)])
    rail(p,"white",(84,93,87,93),(87,104,89,104),(92,108,97,108),(93,117,96,117),
         (105,100,109,100),(118,118,123,118),(121,63,124,63),(119,81,124,81),(127,74,128,74),
         (149,84,149,87),(159,80,166,80),(166,89,170,89),(171,92,171,95),(188,105,188,108),
         (147,113,153,113),(157,121,159,121),(173,122,184,122))
    rail(p,"hedge",(91,112,96,112),(108,89,108,92),(109,89,111,89),
        (121,99,124,99),(124,100,124,103),(125,110,130,110),
        (122,69,128,69),(129,70,129,72),(129,80,129,84),(126,84,128,84),
        (150,94,150,99),(154,96,154,100),(167,103,170,103),(168,109,177,109),
        (171,115,173,115),(149,116,149,118),(144,124,148,124),(139,127,141,127))
    outdoor_fixtures(p,trees=[(89,87),(84,98),(83,104),(72,99),(73,110),
        (89,115),(96,118),(95,127),(103,121),(105,108),(111,114),(109,103),(112,85),(115,69),
        (123,61),(127,59),(126,68),(131,72),(122,82),(130,86),(130,97),(137,98),(135,110),
        (127,112),(124,121),(129,134),(135,134),(140,121),(144,111),(149,99),(153,103),
        (152,85),(157,78),(170,81),(168,86),(175,95),(170,100),(183,88),(191,92),
        (187,110),(185,115),(167,114),(158,117),(147,118),(145,126),(167,125)],
        seats=[(89,94),(96,101),(94,114),(108,85),(122,94),(125,80),(123,66),(134,103),(126,113),
               (126,129),(150,110),(148,95),(151,81),(164,90),(178,94),(185,109),(167,122)],
        lamps=[(72,104),(80,98),(81,87),(87,103),(96,122),(105,124),(114,119),
            (107,77),(112,72),(122,72),(112,78),(122,78),(114,60),(120,60),
            (118,104),(132,87),(136,87),(132,95),(136,95),(128,122),(136,122),(129,130),(135,130),
            (148,77),(156,77),(169,86),(179,86),(172,99),(180,103),(186,103),(174,119),(184,119),
            (155,103),(163,103),(155,111),(163,111),(157,128),(168,128)])
    seat(p,89,94,"咖啡馆红色的遮阳棚倒映在水面。")
    seat(p,125,80,"有人把一杯果汁放在长椅边，纸杯上画了一枚树果。")
    seat(p,178,94,"广场安静下来，隔着喷泉也能听见侦探事务所的电话。")
    p.bed("iris",(73,101,77,102),(83,94,87,95),(88,109,91,112),(92,115,96,116),
        (106,86,107,93),(110,100,111,106),(120,115,123,117),(124,80,129,83),
        (129,85,134,86),(130,98,134,102),(152,82,154,85),(156,89,163,90),(173,88,178,89),
        (167,110,173,111),(169,114,171,115),(141,117,144,120),(147,125,149,126))
    p.bed("rose",(87,91,90,93),(88,100,93,102),(96,104,97,107),(93,123,96,125),
        (106,101,109,103),(114,81,117,84),(124,68,127,70),(121,91,125,93),(128,99,130,102),
        (136,110,138,114),(133,129,136,132),(143,111,146,112),(148,96,149,99),(153,97,155,100),
        (168,104,171,107),(174,91,178,94),(189,105,191,109),(164,121,168,123),(151,113,154,115))
    signs(p,(73,108,"北侧广场西口　往南经过高级寿司店，红色招牌那家是弗拉达利咖啡馆。"),
        (88,123,"弗拉达利咖啡馆　请从红色招牌下进门。"),
        (118,68,"沿运河南下，过了第二座桥向东转，就到中央广场的入口。"),
        (128,120,"南　中央广场、棱镜塔\n西　高级寿司店、弗拉达利咖啡馆"),
        (154,108,"向东是洋红广场和宝可梦中心。南面红顶是精灵球专卖店，东南边有果汁馆。"),
        (170,88,"帅哥侦探事务所　从这栋楼上去。"),
        (180,99,"洋红广场　正南是宝可梦中心。\n西北角有侦探事务所，向东是车站大道。"),
        (161,129,"果汁馆　欢迎带伙伴来尝尝树果的滋味。"))
    resident(p,178,88,"man","街坊","戴帽子的那位侦探经常从这扇门跑出来，连风衣都没扣好。","left")
    resident(p,184,105,"nurse","休息中的护士","这座中心就在洋红广场。能和伙伴一起散步的地方可真不少。","left")
    resident(p,171,116,"gentleman","美食家","一星餐厅在南侧大道。这边有二星和三星，最贵的那家寿司店要先订位。","right")
    resident(p,167,127,"schoolkid","小顾客","杯子里的树果汁是我自己调的。这个颜色好像喷泉边的小花。","left")
    resident(p,108,116,"woman","咖啡师","沿着河边走，过桥后往南，就能看见红色的咖啡馆了。","left")
    resident(p,118,86,"ranger","巡逻员","往北能到美术馆，往南是塔。这里有两座小桥，走哪边都能过河。","up")
    p.linking([(68,106),(76,97),(82,87),(104,76),(117,53),(134,71),(152,76),(174,86),(199,98)])
    p.linking([(183,103),(179,116),(162,127),(152,120),(132,142),(132,116),(108,123),
               (89,122),(79,113),(68,106)])
    p.linking([(132,125),(117,110),(90,110),(99,96),(138,91),(159,99),(183,103)])


@quarter(PS,path="promenade")
def boutiques(p):
    # Two specialist shops and an open roller court on the west, then
    # a line of planted quays, the herbalist and the fashion district.
    pin(p,spawn=(140,63),side1=(109,61))
    paving(p,[(55,44),(75,44),(86,33),(108,33),(124,49),(145,49),
              (163,31),(177,31),(188,42),(213,42)])
    paving(p,[(139,83),(139,53),(145,47),(145,7)])
    route(p,3,(78,9),(78,25),(82,29),(90,29),(91,33))
    route(p,3,(89,27),(89,33))
    route(p,3,(101,33),(101,44),(92,53),(76,53),(72,49),(72,44))
    route(p,3,(101,44),(110,53),(110,60),(101,60),(101,51))
    route(p,3,(101,52),(89,64),(79,64),(73,58),(73,52))
    route(p,3,(110,60),(117,60),(124,53),(124,49))
    route(p,3,(110,33),(110,20),(115,15),(115,18),(124,18),(130,24),(145,24))
    route(p,3,(141,22),(141,25))
    route(p,3,(145,37),(132,37),(132,49),(129,52),(129,59))
    route(p,3,(129,59),(139,61),(150,61),(158,53),(168,53),(179,42),(187,42))
    route(p,3,(171,34),(171,44),(175,46),(185,46),(193,54),(197,54),(206,45))
    route(p,3,(163,53),(163,56),(173,66),(183,66),(190,59),(190,53))
    route(p,3,(178,17),(178,20),(166,20),(160,26),(160,34))
    route(p,3,(178,20),(192,20),(197,25),(197,42))
    route(p,3,(186,32),(186,35),(197,35))
    route(p,2,(120,18),(120,29),(131,40),k="trail")
    route(p,2,(97,32),(97,18),(104,11),(113,11),k="trail")
    route(p,2,(64,44),(64,58),(70,64),(79,64),k="trail")
    route(p,2,(142,72),(157,72),(173,66),k="trail")
    square(p,78,45,7,"rose")
    square(p,101,33,7,"sandstone")
    square(p,139,61,7,"quay")
    square(p,145,25,6)
    square(p,171,33,7,"rose")
    square(p,190,54,6)
    p.square("promenade",(84,27,91,29),(97,51,103,53),(111,15,120,18),
        (137,22,142,25),(125,59,135,62),(160,53,168,56),(174,17,181,19),
        (179,46,185,48),(182,32,192,36),(96,57,113,63))
    p.plaza("pavers",(99,55,115,65))
    mosaic(p,107,60,"#7283ac",33)
    water=canal(p,151,21,155,56,[38])
    water|=canal(p,85,40,89,60,[53])
    water|=oval(p,(65,48,71,57),(126,24,136,34),(159,55,168,63),(165,59,173,63),(114,63,132,70))
    water&=~patch(p,(129,24,136,26),(158,50,169,57))
    district(p,[(59,40,78,49),(62,48,80,63),(72,23,94,38),(73,13,83,23),
        (94,21,112,50),(81,42,113,64),(103,15,129,34),(117,35,147,60),
        (126,24,148,40),(135,18,159,36),(150,39,177,55),
        (127,55,169,74),(153,18,180,37),(171,23,201,48),(171,44,194,67),
        (120,62,136,74),(182,52,201,58)],water=water)
    p.decorative=water
    parapets(p,151,21,155,56,[38])
    parapets(p,85,40,89,60,[53])
    taxi(p,143,58)
    basin(p,78,45)
    basin(p,101,33)
    basin(p,145,25)
    basin(p,171,33)
    basin(p,190,54)
    mosaic(p,139,61,"#88618a",45)
    patio(p,171,22)
    patio(p,176,22)
    patio(p,184,21)
    patio(p,172,56)
    theatres(p,[(89,27,2),(115,15,2),(101,51,2),(163,53,2),(178,17,2),(186,32,3),(183,46,2),(141,22,2)])
    rail(p,"white",(92,21,95,21),(96,23,96,27),(98,54,98,58),(96,62,98,62),
        (113,62,115,62),(119,24,119,27),(122,21,125,21),(142,13,142,16),(148,13,148,17),
        (160,57,164,57),(181,59,184,59),(190,30,194,30),(207,46,210,46))
    rail(p,"hedge",(67,38,73,38),(81,17,82,17),(91,38,96,38),(93,41,93,45),
         (103,20,106,20),(103,21,103,25),(123,42,126,42),(124,45,126,45),
         (133,67,135,67),(136,68,136,73),(147,67,147,69),(148,67,153,67),
         (163,26,167,26),(163,23,163,25),(168,39,168,43),(172,40,177,40),
         (176,51,176,56),(177,51,182,51),(193,23,193,26),(192,45,197,45))
    outdoor_fixtures(p,trees=[(62,41),(70,42),(67,60),(73,58),(83,60),(94,57),
         (82,22),(76,15),(85,24),(97,19),(99,26),(92,44),(108,43),(114,46),
         (107,17),(116,24),(123,27),(120,43),(126,53),(136,53),(138,30),
         (147,20),(149,30),(142,42),(142,70),(136,77),(145,75),
         (158,26),(170,15),(183,17),(183,23),(194,27),(199,33),(204,39),
         (176,36),(166,37),(163,44),(158,48),(182,55),(177,59),(182,64),
         (197,51),(199,56),(167,68),(157,64),(123,61)],
        lamps=[(62,46),(74,41),(82,49),(82,27),(92,28),(99,15),(111,16),(119,16),
           (97,28),(105,28),(97,38),(105,38),(97,52),(105,52),(99,60),(115,60),
           (122,50),(134,52),(135,56),(143,56),(135,66),(143,66),(142,75),
           (141,29),(149,29),(174,18),(182,18),(167,29),(175,29),(167,37),(175,37),
           (181,34),(191,34),(180,47),(186,47),(193,51),(194,58),(203,40)],
        seats=[(68,46),(76,61),(93,24),(105,24),(96,42),(103,64),(111,64),
            (128,38),(137,35),(134,64),(142,64),(166,24),(178,37),(171,50),(182,54),(193,32),(199,49)])
    seat(p,103,64,"轮滑鞋的声音从左到右掠过。空场里有人在练习起步。")
    seat(p,178,37,"玻璃橱窗里换上了新衣服。这一季流行的是鲜艳的红色。")
    p.bed("rose",(69,39,73,40),(80,18,82,20),(91,22,94,24),(96,39,99,40),
        (99,64,109,65),(83,56,84,60),(104,21,106,24),(119,39,124,41),
        (131,41,135,44),(133,53,136,55),(141,68,144,73),(148,68,154,70),(166,23,169,25),
        (178,25,180,29),(170,38,174,39),(178,52,182,53),(179,57,183,58),(191,24,192,27))
    p.bed("iris",(62,51,63,56),(76,56,83,59),(92,40,96,43),(100,18,102,22),
        (109,40,112,44),(116,21,118,24),(124,43,127,44),(123,60,125,62),
        (137,31,139,36),(147,44,149,47),(159,38,162,43),(168,62,172,63),
        (171,52,175,53),(179,39,182,41),(194,28,195,30),(200,39,204,41),(193,59,197,60))
    signs(p,(74,45,"南侧广场　北边有石头馆，东南边是轮滑场。\n要去５号道路，往西出广场。"),
        (92,29,"石头馆　出售进化石。"),
        (103,54,"修剪沙龙　带多丽米亚一起来！\n往南一点有轮滑练习场。"),
        (135,61,"往北可到中央广场的棱镜塔。\n西侧有石头馆，东侧是草药店、时装沙龙。"),
        (147,42,"北　棱镜塔。过了桥再往东北去，路边有一家滑轮咖啡馆。"),
        (160,54,"草药店　草药有些苦，挑选前先问问店员。"),
        (181,32,"时装沙龙　进店之后别错过二楼。"),
        (194,42,"向东是车站大道。向北穿过商业街可到咖啡馆。"))
    resident(p,110,63,"camper","轮滑初学者","听见了吗？轮子在砖缝上咔哒响了两声。刚才做的是冲刺。","up")
    resident(p,102,52,"beauty","带狗的客人","上一次修剪的造型已经长回来了，该给多丽米亚换个样子了。","up")
    resident(p,89,31,"hiker","石头收藏家","从西边进城，看到第一块蓝色的宝石招牌就到了。","up")
    resident(p,165,55,"woman","帮工","味道越苦，越得多陪陪它。伙伴也会因为喝了苦药而闹别扭呢。","left")
    resident(p,185,34,"beauty","模特","一楼和二楼的款式不一样，记得都去看看。","right")
    resident(p,175,20,"camper","轮滑少年","我在这儿等朋友。咖啡馆里的轮滑手会教人转圈哦。","up")
    p.linking([(56,44),(78,10),(89,27),(115,15),(141,22),(145,8),(145,36),(178,17),(186,32),(212,42)])
    p.linking([(139,82),(129,59),(101,51),(108,60),(91,53),(72,53),(78,39),(100,38),
               (138,50),(163,53),(183,46),(195,54),(212,42)])


def fountain_garden(p):
    """The tower rises on a buttressed, planted pier. Jets face into
    the reflecting pool so that the centre and the side views read alike."""
    from .tiles import sprite,surface
    def spray(pic):
        d=ImageDraw.Draw(pic)
        edge,deep,shade,cap="#454e71","#545f80","#8f9fb8","#f1e9ca"
        # Carved granite and inset strips of topiary behind the lower
        # ironwork. The whole plinth lies inside the building footprint.
        for x in (54,64):
            u=x*16
            d.rectangle((u,53*16,u+47,59*16),fill=shade,outline=edge,width=2)
            d.rectangle((u+2,53*16+2,u+45,59*16),fill=cap,outline=deep)
            d.rectangle((u+5,53*16+5,u+42,59*16),fill="#608372",outline=edge)
            for a in (u+5,u+21):
                for y in range(54,59,2):
                    patch=sprite("tree")
                    pic.paste(patch,(a-1 if a==u+5 else a-12,(y+1)*16-patch.height),patch)
            for y in (53,56,59):
                for dx in (0,37):
                    a=u+dx-2;v=y*16
                    d.rectangle((a,v-6,a+13,v+10),fill=shade,outline=edge)
                    d.rectangle((a,v-7,a+13,v+2),fill=cap,outline=edge)
                    d.rectangle((a+3,v-5,a+10,v),fill="#dfa960",outline=deep)
        # Carved bases with a blue shadow and a mist of fine pixels.
        for tx,ty,scale in [(51,49,20),(69,49,20),(51,58,15),(69,58,15),
                            (55,45,11),(65,45,11),(49,42,9),(71,42,9)]:
            x=tx*16+8;y=ty*16+4
            for radius in (scale+4,scale+10):
                d.arc((x-radius,y-radius//3,x+radius,y+radius//3),5,166,fill="#9fe8ee")
                d.arc((x-radius,y-radius//3,x+radius,y+radius//3),188,338,fill="#98d6e5")
            for dy,c in ((3,"#387893"),(1,"#374b67"),(0,"#f8dc94"),(-2,"#5798af")):
                d.ellipse((x-8,y-4+dy,x+8,y+4+dy),fill=c)
            for s in (-1,1):
                for i in range(scale+1):
                    v=i/scale
                    h=int(4*scale*v*(1-v))
                    u=x+s*i
                    d.line((u,y-h-3,u,y-h),fill="#6acdf0",width=1)
                    d.point((u,y-h-3),fill="#e4ffff")
                    if i%3==0:d.point((u+s*2,y-h-6),fill="#92e9ff")
                d.ellipse((x+s*scale-3,y-2,x+s*scale+3,y+1),fill="#ecffff")
            d.line((x,y-3,x,y-scale-9),fill="#76d7fb",width=3)
            d.line((x-1,y-8,x-1,y-scale-11),fill="#e6ffff")
            for i,j in ((-3,-3),(3,-4),(1,-5),(0,-8)):
                d.rectangle((x+i,y-scale-8+j,x+i+1,y-scale-6+j),fill="#cbfaff")
    p.feature(spray)
