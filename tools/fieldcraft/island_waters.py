"""One pier for each destination. Beaches, the reserve and the resort islands."""
from PIL import ImageDraw
from .island import island, landmark
from .details import crossing, flowerbox, harbor, mosaic, stairs, farm_shed, vegetable_rows
from .island_halls import medallion, AMBER, ICE, JADE
from .plan import FACES, VECTORS, cells
from .venues import Facade


def ferry(p,dest,x,y,face,distance,kind="teak"):
    dx,dy=VECTORS[FACES.index(face)]
    p.jetty(dest,x,y,face,kind)
    a,b=x-dx*distance,y-dy*distance
    p.lane(3,(a,b),(x,y),k=kind)
    for i in [-2,2]:
        u,v=x+dy*i,y-dx*i
        end=(a+dy*i+dx,b-dx*i+dy)
        p.river(kind,1,(u,v),end)
        p.rail("piling",(u,v),end)


def pelago(p):
    p.oval("sand",(2,2,28,20))
    p.oval("lawn",(3,3,27,18))
    p.lane(3,(15,19),(15,11))
    p.plaza(p.path,(12,10,17,13))
    ferry(p,"pelago_abeens",15,21,"down",5)
    harbor(p,(22,21))
    p.object("sea_lantern",(12,18))
    p.prop("crate",(18,18))
    p.rail("piling",(12,18),(10,18))


@island("pelago_abeens",base="sea",path="shell",size=(43,34),spawn=(15,13))
def abeens(p):
    p.oval("sand",(3,3,39,29))
    p.oval("lawn",(4,5,37,26))
    p.oval("meadow",(12,5,25,13),(26,19,35,25))
    p.oval("water",(24,6,29,10))
    p.river("water",2,(28,9),(31,12),(35,13),(38,13))
    p.lane(3,(11,12),(15,12),(21,16),(26,16),(32,18))
    p.lane(3,(21,16),(21,29))
    p.lane(3,(11,8),(11,20),(15,21),(21,21),(31,21))
    p.lane(3,(31,10),(31,21))
    p.lane(3,(6,9),(11,9))
    p.lane(3,(31,9),(35,9))
    p.lane(3,(6,21),(11,21))
    p.lane(3,(31,21),(36,21))
    ferry(p,"pelago_aplenny",2,9,"left",6)
    ferry(p,"pelago_aphun",2,21,"left",6)
    ferry(p,"pelago_evelup",40,9,"right",6)
    ferry(p,"pelago_avue",40,21,"right",6)
    ferry(p,"heahea",21,31,"down",6)
    crossing(p,31,10,15,True)
    p.verge("lawn",(12,14,13,15),(18,12,20,13),(25,17,26,18))
    p.bed("mix",(12,14,13,15),(18,12,20,13),(25,17,26,18))
    bean_tree(p,15,8)
    p.prop("berry",(10,6),(21,7),(25,20),(17,24))
    p.bed("mix",(14,9,17,9),(21,8,22,9))
    p.palms((6,13),(8,17),(16,17),(14,25),(24,25),(32,25),(34,17),(34,7))
    p.object("trough",(19,10))
    p.object("barrel",(8,23),(17,27))
    p.object("sea_lantern",(24,27),(8,11),(34,23))
    p.prop("lilies",(27,9),(25,7),solid=False)
    p.rail("fence",(17,18),(13,18))
    p.rail("fence",(10,24),(13,24))
    p.rail("fence",(25,18),(28,18))
    p.bed("rose",(18,14,19,16),(12,6,12,8),(26,19,28,19))
    p.bed("mix",(9,14,9,17),(26,23,30,24),(16,22,18,22))
    mosaic(p,21,21,"#c67f44")
    p.notice(19,25,"向左坐船种果、探宝，向右训练、泡温泉。回慷待市请走南码头。")
    p.visitor(22,12,"拾豆人","youngster","进岛先看这棵大树。树下的牌子可以安排摇豆和招待来访的伙伴。","left")
    p.roster((16,11))


@island("pelago_aplenny",base="sea",path="trail")
def aplenny(p):
    pelago(p)
    p.oval("sand",(15,1,29,14))
    p.oval("lawn",(15,2,28,15))
    p.oval("sea",(0,15,5,22))
    p.oval("water",(5,6,8,9))
    p.river("water",1,(7,9),(7,13),(5,16),(4,16))
    p.lane(2,(8,11),(14,11),(21,11),(21,16))
    p.lane(2,(11,6),(11,15),(15,15))
    p.box("lawn",(9,9,10,9))
    p.prop("pump",(10,9))
    farm_shed(p,15,8)
    vegetable_rows(p,(18,6,21,7),(18,9,24,9),(22,12,24,14),(17,14,19,15),(6,12,7,14))
    p.prop("berry",(7,6),(11,5),(24,8),(12,14),(23,17))
    p.prop("crate",(17,9),(19,12),(22,16))
    p.rail("white",(18,5),(21,5))
    p.rail("fence",(7,17),(10,17))
    p.palms((4,12),(26,12),(18,5))
    p.bed("mix",(10,16,13,16),(24,10,25,10))
    p.roster((17,12))


@island("pelago_aphun",base="sea",path="dirt")
def aphun(p):
    pelago(p)
    p.shape("sand",(2,13),(1,7),(6,2),(17,3),(24,1),(28,6),(25,15),(19,17))
    p.shape("chalk",(2,9),(5,3),(12,2),(15,6),(22,2),(26,4),(29,10),(25,13),(17,12),(8,13))
    p.oval("chalk",(6,2,24,9))
    p.oval("limestone",(6,7,24,16))
    p.shape("chalk",(5,9),(10,6),(10,14),(6,16))
    p.oval("bluff",(20,7,26,13))
    p.lane(3,(14,11),(15,8))
    p.lane(2,(8,15),(14,13),(20,14),(23,12))
    p.prop("ruin",(15,7),size=(3,2))
    p.prop("minecart",(18,11))
    p.prop("ore",(10,11),(21,10),(8,15),(23,15))
    p.prop("fossil",(19,8),size=(3,1))
    p.prop("cairn",(7,10),(23,11))
    p.palms((5,12),(25,11))
    p.rail("fence",(18,16),(21,16))
    p.rail("fence",(10,9),(12,9))
    p.bed("mix",(9,16,11,16))
    p.roster((13,13))


@island("pelago_evelup",base="sea",path="trail")
def evelup(p):
    pelago(p)
    p.box("sand",(4,4,26,17))
    p.box("lawn",(4,5,26,16))
    p.oval("court",(5,6,26,16))
    p.lane(1,(8,8),(8,14),(23,14),(23,8),(8,8))
    p.lane(2,(15,11),(15,8))
    p.lane(1,(8,12),(23,12))
    p.lane(1,(15,7),(15,11))
    p.prop("bench",(10,6),(20,6),(8,16),(22,16))
    p.object("gongs",(15,7))
    p.rail("white",(6,9),(6,13))
    p.rail("white",(25,9),(25,13))
    p.rail("fence",(10,16),(12,16))
    p.rail("fence",(18,16),(20,16))
    p.palms((6,8),(9,5),(22,6),(25,9))
    p.prop("log",(11,10),(20,10),size=(3,1))
    def sprint(im):
        d=ImageDraw.Draw(im)
        for line,col in ((0,"#805348"),(2,"#fff1cc")):
            d.rounded_rectangle((116+line,116+line,395-line,234-line),28,outline=col,width=2)
        for h in (132,224):
            for u in (158,203,282,330):
                v=4 if h<200 else -4
                d.line((u-v,h-4,u+v,h,u-v,h+4),fill="#ba7346",width=3)
        for x in (120,388):
            for k in range(6):
                a=166+4*k
                for j in (0,1):
                    d.rectangle((x+j*4,a,x+j*4+3,a+3),fill="#764d49" if (k+j)%2 else "#fff2c6")
    p.feature(sprint)
    mosaic(p,15,12,"#b67550")
    p.bed("rose",(13,5,17,5))
    p.roster((17,11))


@island("pelago_avue",base="sea",path="teak")
def avue(p):
    pelago(p)
    p.oval("sand",(1,7,15,19),(20,4,29,17))
    p.oval("lawn",(2,8,15,18),(20,5,28,15))
    p.oval("chalk",(6,3,24,10))
    p.oval("limestone",(6,5,25,15))
    p.oval("water",(7,7,12,12),(17,6,24,11))
    p.lane(2,(15,12),(15,8))
    p.lane(2,(9,13),(21,13),(23,12))
    p.object("pergola",(14,8))
    p.object("barrel",(18,13))
    p.prop("rock",(8,7),(11,11),(20,6),(23,10),(17,8),(6,12))
    p.palms((7,15),(10,6),(24,14))
    p.prop("bamboo",(22,6),(5,10))
    p.prop("bench",(11,16),(20,16))
    p.bed("mix",(18,15,19,15),(6,13,7,14))
    p.rail("fence",(9,6),(11,6))
    p.rail("fence",(18,5),(22,5))
    p.roster((13,13))

def bean_tree(p,x,y):
    """One broad, low fruiting tree with the service sign immediately below."""
    from .tiles import speckle
    area=cells(x-2,y-4,x+2,y)
    p.cover.update(area)
    p.hard.update(area)
    def paint(im):
        f=Facade(im,16*x+8,16*y+16)
        ink="#385441"
        f.oval(-29,-6,28,3,"#5d935d")
        f.oval(-21,-10,20,1,"#446556")
        f.poly([(-20,-2),(-10,-13),(-10,-31),(-26,-42),(-22,-47),(0,-36),(20,-51),(23,-42),(8,-28),(10,-13),(20,-1),(8,-3),(2,0),(-9,-3)],"#83553e","#493936")
        f.poly([(-15,-3),(-7,-11),(-7,-27),(1,-24),(-1,-5),(-5,-10)],"#bd8551")
        f.fill(4,-19,6,-10,"#634436")
        for i,(u,v,r) in enumerate([(-20,-36,17),(0,-34,16),(20,-36,17),(-24,-50,14),(23,-51,15),(-6,-55,19),(11,-58,19),(0,-46,17)]):
            f.oval(u-r,v-r,u+r,v+r,"#427b46",ink)
            f.oval(u-r+1,v-r+1,u+r-1,v+r-7,"#75ad43")
            f.oval(u-r+3,v-r+2,u+r-5,v-1,"#9dcc52")
            for j in range(18):
                value=speckle(i,j,47)
                a,b=u+value%23-11,v+value//41%23-11
                if (a-u)**2+(b-v)**2>(r-4)**2:continue
                c="#daec84" if b<v-3 else "#438544" if b>v+3 else "#81bb4c"
                f.q.line((f.u+a-2,f.v+b-1,f.u+a,f.v+b+1,f.u+a+2,f.v+b-1),fill=c,width=2)
        for u,v,k in [(-25,-32,"#ec6e58"),(-10,-47,"#ffbf44"),(2,-29,"#bc8dd0"),(19,-50,"#ee6b5b"),(27,-34,"#ffbe57"),(3,-61,"#6cdada")]:
            f.fill(u,v-6,u+1,v-2,ink)
            f.oval(u-3,v-2,u+2,v+5,k,"#684842")
            f.fill(u-2,v,u-1,v+1,"#fff4c4")
    p.feature(paint)

@island("aether_conservation",base="water",path="quay")
def reserve(p):
    from .research_floor import wakes
    # A white barrier-free loop links a tropical grove and two wetland pens.
    p.oval("lawn",(4,3,30,23),(3,25,32,47),(5,51,30,68))
    p.oval("meadow",(8,4,28,17),(18,30,32,41),(5,57,19,65))
    p.oval("water",(8,10,16,17),(15,44,22,47),(16,56,24,63))
    p.lane(3,(5,36),(26,36),(26,58),(26,63),(10,63),(10,36))
    p.lane(3,(10,36),(10,21),(25,21),(25,36))
    p.lane(3,(18,21),(18,10),(25,10),(25,21))
    p.lane(2,(18,37),(18,53),(11,53))
    p.square("frost",(3,34,8,38),(14,32,22,40),(15,17,23,22))
    p.box("frost",(3,31,7,34),(11,21,15,25),(20,21,24,26),(20,60,24,62))
    p.house("aether_entrance",5,34,"alola/facilities/dock_office")
    for x in [10,25]:
        crossing(p,x,21,30,True,"white","quay")
    for x in [10,18,26]:
        crossing(p,x,43,53,True,"white","quay")
    p.grove("tree",(8,4,16,9),(26,10,30,17),(4,27,8,33),(27,25,31,33),(28,37,31,43),(9,53,15,60))
    p.palms((6,13),(21,7),(28,18),(20,29),(14,30),(7,41),(12,43),(30,57),(8,60))
    p.prop("bamboo",(20,14),(22,15),(13,34),(22,43),(14,58),(23,65))
    p.prop("bench",(14,19),(28,35),(23,55),(13,61))
    p.prop("lilies",(12,13),(15,16),(5,23),(29,22),(20,46),(5,49),(22,49),(17,58),(28,50),(32,64),solid=False)
    roots=[(4,20),(30,23),(20,59),(5,55),(31,46)]
    p.prop("mangrove",*roots,solid=False)
    wakes(p,*roots)
    p.object("capsule",(13,24),(22,25),(14,42),(29,39),(14,56),(22,61))
    p.rail("white",(7,18),(14,18))
    p.rail("white",(8,39),(8,43))
    p.rail("white",(15,55),(21,55))
    p.rail("fence",(21,12),(23,12))
    p.rail("fence",(22,24),(22,28))
    p.bed("rose",(14,12,15,13),(17,28,21,29),(28,31,29,33),(13,57,14,59))
    p.bed("mix",(6,14,7,16),(13,28,16,29),(29,36,31,38),(5,40,7,41),(12,54,14,55),(17,65,21,66))
    flowerbox(p,15,32,7,"#ffe855")
    medallion(p,18,36,3,JADE,bed="frost")
    p.notice(13,38,"保护区　北侧林间步道，南侧湿地鸟舍。回大堂请往西走。")
    p.visitor(23,21,"温室管理员","scientist","这边的树梢快碰到采光窗了。林冠下的水洼一天都不会晒干。","up")
    p.visitor(14,63,"护理员","woman","我们等小家伙自己走出浅水再做检查。你在栏杆这边等就好。","up")
    p.roster((18,34),guests=[(16,35),(20,35),(20,37),(16,37),(18,38)])


def freight(p,x,y,width,rows):
    for i in range(rows):
        for j in range(width):
            name="freight_green" if (i+j)%3 else "freight_red"
            p.prop("alola/facilities/"+name,(x+4*j,y+3*i),size=(3,2))


def berth(p,dest,x,y,face,tone):
    # A separate landing and distinct painted line lead to each passenger boat.
    from .island_halls import guide_line
    ferry(p,dest,x,y,face,9,"quay")
    dx,dy=VECTORS[FACES.index(face)]
    a,b=x-dx*11,y-dy*11
    p.square("pavers",(a-2,b-2,a+2,b+2))
    guide_line(p,[(a,b),(x-2*dx,y-2*dy)],tone)
    p.prop("alola/facilities/passenger_ferry",(x+4*dx,y+4*dy),size=(5,2))
    p.prop("streetlamp",(a+dy*2,b-dx*2))


@island("aether_docks",base="sea",path="pavers",size=(196,122))
def docks(p):
    # Winged passenger pier and a raised north freight lift. The original
    # service bays and trainer positions stay accessible off the public route.
    from .island_halls import guide_line
    p.oval("quay",(75,22,121,58))
    p.box("slate",(83,30,113,48),(85,29,111,49),(88,27,108,37))
    p.box("quay",(94,43,102,78))
    p.oval("quay",(52,60,144,101))
    p.box("quay",(56,68,140,92),(62,88,134,98))
    p.oval("sea",(81,88,91,110),(105,88,115,110))
    p.box("sea",(66,63,76,67),(120,63,130,67))
    p.box("quay",(54,67,63,76),(135,67,142,77),(76,88,82,96),(114,88,120,96),(87,87,93,92))
    p.box("slate",(74,71,85,84),(111,71,122,84))
    p.lane(5,(58,78),(138,78))
    p.lane(5,(98,35),(98,89))
    p.lane(3,(71,78),(71,91),(76,91),(76,78))
    p.lane(3,(125,78),(125,91),(120,91),(120,78))
    p.lane(3,(76,70),(120,70))
    p.lane(2,(74,85),(122,85))
    p.square("frost",(91,34,105,41))
    p.square("pavers",(55,76,141,80),(69,81,73,96),(123,81,127,96))
    p.square("frost",(93,74,103,82))
    p.venue("aether_entrance",98,35,6,6,lift_house)
    berth(p,"hano",47,78,"left","#fff3a4")
    berth(p,"malie_marina",71,104,"down","#fbc498")
    berth(p,"malie",149,78,"right","#9aeeff")
    berth(p,"seafolk",125,104,"down","#fba9c8")
    p.square("frost",(69,89,73,95),(123,89,127,95))
    # Centre-line breaks at the visible compass, not in a blank plaza.
    guide_line(p,[(98,37),(98,73)],"#b0fff4")
    guide_line(p,[(58,78),(93,78)],"#fff3a4")
    guide_line(p,[(103,78),(138,78)],"#9aeeff")
    guide_line(p,[(71,78),(71,93)],"#fbc498")
    guide_line(p,[(125,78),(125,93)],"#fba9c8")
    from .research_floor import wayfinding, zone, CYAN, GOLD, BLUE, ROSE
    wayfinding(p,*((98,y,"N",CYAN) for y in (43,57,69)),
               *((x,78,"W",GOLD) for x in (60,76,88)),
               *((x,78,"E",BLUE) for x in (108,120,136)),
               *((71,y,"S","#fbc498") for y in (84,91)),
               *((125,y,"S",ROSE) for y in (84,91)))
    for bank in [(83,39,91,46),(104,39,112,46),(60,81,67,87),(129,81,136,87)]:
        zone(p,bank,"#aa865a",(231,191,94,43))
    medallion(p,98,78,4,ICE,bed="frost")
    p.prop("alola/facilities/dock_office",(68,74),(128,74),(98,94),size=(5,3))
    p.prop("alola/facilities/dock_crane",(56,72),(139,71),(80,95),(116,94),(81,43),(115,42),size=(4,2))
    p.prop("alola/facilities/freight_shed",(87,37),(109,37),(87,65),(107,65),(60,88),(136,88),size=(4,3))
    for x,y,w,n in [(87,43,2,2),(106,43,2,2),(94,27,3,1),(89,51,1,2),(106,52,1,1),
                    (60,72,2,2),(132,72,2,2),(64,83,2,2),(128,83,2,1),(77,73,2,1),(114,73,2,1),
                    (116,88,1,1),(79,88,1,1),(89,89,1,1),(106,89,1,1)]:
        freight(p,x,y,w,n)
    p.prop("crate",(86,39),(111,39),(83,44),(89,48),(108,49),(84,64),(112,66),(75,88),
           (115,87),(60,91),(64,94),(130,94),(59,75),(82,92),(113,90))
    p.object("cargo",(82,38),(112,48),(91,68),(105,68),(66,95),(130,96),(136,91),(82,82),(114,82))
    p.object("coil",(94,42),(102,42),(95,89),(101,89))
    p.object("capsule",(94,63),(102,63),(89,73),(107,73),(89,84),(107,84))
    for v in [46,54,62]:
        p.prop("streetlamp",(95,v),(101,v))
    for a,b,c,d in [(94,48,94,61),(102,48,102,61),(83,68,88,68),(108,68,113,68),
                   (84,87,90,87),(106,87,112,87),(93,91,93,99),(103,91,103,99),(58,81,58,88),(138,81,138,88)]:
        p.rail("white",(a,b),(c,d))
    for a,b,w in [(90,40,4),(103,40,4),(86,75,6),(105,75,6),(86,82,6),(105,82,6),
                  (78,67,5),(114,67,5),(94,97,9)]:
        flowerbox(p,a,b,w,"#89e7e8")
    p.prop("bench",(78,75),(118,75),(89,80),(107,80),(92,36),(104,36),(69,92),(127,92))
    p.notice(95,76,"往北沿浅绿色线到大堂电梯。西侧黄线通往豪诺，东侧蓝线通往马利埃。")
    p.notice(101,81,"向东有海村和马利埃两个泊位。粉色线通往海村，浅蓝色线通往马利埃。")
    p.notice(73,80,"向南到马利埃码头，向西到豪诺度假地。")
    p.notice(127,80,"向南到海村，向东到马利埃静市。")
    p.visitor(102,72,"货运员","man","北边是升降梯。货物装好以后，空箱都会从两侧绕到升降梯口。","left")
    p.visitor(69,77,"乘船处职员","clerk","去豪诺度假地的旅客请到西边，跟着黄色线走就好。","down")
    p.visitor(123,81,"出港水手","sailor","去海村的船在南面。顺着粉色线走，不要跑到东边那一艘上去了。","down")
    p.visitor(96,39,"引导员","woman","乘电梯可以去大堂。一路往南回船坞，到了圆形标志再选泊位。","right")
    p.stations({228:(97,62,"right"),229:(99,54,"left")})
    p.roster((98,76),guests=[(100,77),(96,77),(96,79),(100,79),(101,78)])


def lift_house(im,u,v,phase=0):
    f=Facade(im,u,v)
    b=f.fill
    ink,steel,light,lamp,rim=ICE
    f.oval(-102,-96,101,-30,ink)
    f.oval(-98,-93,97,-30,steel)
    f.oval(-94,-90,93,-37,light)
    for z in [-51,0,51]:
        f.oval(z-16,-82,z+16,-55,steel,ink)
        f.oval(z-12,-80,z+12,-59,lamp,ink)
        f.oval(z-8,-78,z+8,-65,"#7de4e1")
    b(-103,-58,102,-1,steel,ink)
    b(-102,-54,101,-49,lamp)
    b(-100,-46,99,-44,light)
    b(-102,-6,101,-3,ink)
    for x in (-96,-74,-52,33,55,77):
        b(x,-40,x+18,-18,"#66accc",ink)
        b(x+2,-38,x+16,-29,light)
        b(x+1,-39,x+17,-36,lamp)
        b(x-2,-17,x+20,-14,light,ink)
    b(-28,-52,27,-2,light,ink)
    b(-21,-40,20,-1,steel,ink)
    b(-17,-36,16,-1,ink)
    b(-16,-35,-2,-2,rim)
    b(1,-35,15,-2,rim)
    b(-14,-32,-5,-30,light)
    b(3,-32,13,-30,light)
    f.poly([(-6,-44),(0,-50),(6,-44)],"#46aea5")

    # Reinforced glass, an illuminated floor indicator, and two mooring
    # galleries. The lift on the reserve side uses the same blue surround.
    from .island_porches import LAGOON,porthole
    from .boroughs import glass,sidepost,dome
    d=ImageDraw.Draw(im)
    dome(d,u,v-58,52,LAGOON)
    for x in (-52,52):
        f.oval(x-21,-85,x+21,-44,steel,ink)
        porthole(d,u+x,v-70,14,LAGOON)
        b(x-22,-57,x+22,-54,light,ink)
    for x in (-100,-30,30,98):
        sidepost(d,u+x,v-50,v-3,LAGOON)
    for x in (-95,-73,-51,33,55,77):
        glass(d,u+x,v-40,18,22,bars=6)
    for x in (-10,8):
        glass(d,u+x-6,v-32,14,28,bars=7)
    b(-2,-22,1,-13,ink)
    b(-12,-97,12,-60,steel,ink)
    for i in range(3):
        z=-67-i*11
        f.poly([(-7,z+4),(0,z-2),(7,z+4),(7,z-1),(0,z-7),(-7,z-1)],
               "#fcf298" if phase//2==i else "#5ecbb9",ink)
    for x in (-83,-37,38,84):
        b(x,-52,x+4,-50,lamp)
    b(-20,-3,19,-1,"#96c3c6",ink)
