"""Excursions reached from the atlas and the footbridges between regions.

The research annexes have their own old IDs and resident services. Neither
has the campaign's story actors, battles or chapter transitions.
"""
from .island import Island, ISLANDS
from .plan import Plan
from .details import crossing, stairs, mosaic, harbor
from .island_halls import medallion,portal,guide_line,ICE,IRIS,AMBER,STEEL
from .skyline import skyline,runway,JETS
from .ohana import House,tanks
from .shops import JADE,DENIM,BAMBOO,PEARL,PLUM,COIN
from .venues import Facade
from . import research_floor as station


class Excursion(Plan):
    venue=Island.venue
    object=Island.object

    def commit(self,root):
        super().commit(root)
        Island.remap_origins(self)
        # The old scatter list described a different floor. The actual
        # runtime props (including their anchor points) are in hoenn_art.
        self.data.pop("art_props",None)


def spur(mid,land,path,rim="iron"):
    def add(fn):
        def construct(data):
            p=Excursion(mid,data,land,path,rim)
            p.marks=[]
            fn(p)
            p.feature(lambda im:Island.thresholds(p,im))
            return p
        ISLANDS[mid]=construct
        return fn
    return add


@spur("alola_pass_aether_dock","sea","quay","white")
def floating(p):
    p.exit("hano")
    p.exit("aether_dock")
    p.box("quay",(0,11,5,15),(13,8,23,18),(33,11,38,15))
    p.oval("quay",(11,7,25,19))
    p.lane(3,(0,13),(38,13))
    p.lane(3,(18,9),(18,17))
    p.plaza("limestone",(14,9,22,17))
    crossing(p,4,13,13,False,"white","quay")
    crossing(p,23,13,34,False,"white","quay")
    medallion(p,18,13,2,ICE,"lift")
    p.rail("white",(14,8),(22,8))
    p.rail("white",(14,18),(22,18))
    p.prop("streetlamp",(12,11),(24,11),(4,15),(34,15))
    p.prop("bench",(15,10))
    p.prop("boat",(19,23))
    p.prop("alola/facilities/freight_green",(21,10),size=(3,2))
    p.notice(3,12,"西侧通往以太乐园的观测码头。")
    p.notice(35,14,"东侧回豪诺豪诺度假地。靠海的一侧风很大。")
    p.people((16,15,"right"))
    p.npcs[0]["lines"]=["你脚下的圆盘是浮标。走到这里，去码头和回度假地一样远。"]
    p.visitor(21,16,"送货员","sailor","刚才吊起箱子的时候，一只长翅鸥居然在上面睡觉。","up")


@spur("alola_pass_hoenn_pacifidlog","sea","teak","piling")
def south(p):
    p.exit("seafolk")
    p.exit("hoenn_pacifidlog")
    p.oval("sand",(10,4,23,17),(14,8,26,20),(0,9,5,17),(28,9,36,17))
    p.oval("meadow",(13,6,22,14),(16,9,24,18))
    p.lane(3,(0,13),(11,13),(15,11),(18,11),(22,15),(25,15),(28,13),(34,13),k="shell")
    p.square("teak",(0,12,2,14),(32,12,34,14))
    p.lane(2,(12,13),(15,16),(18,16),(20,13),k="shell")
    crossing(p,2,13,11,False,"piling","teak")
    crossing(p,27,13,32,False,"piling","teak")
    p.lane(2,(18,11),(18,7),k="shell")
    p.prop("palm",(14,9),(11,11),(16,7),(22,10),(24,12),(19,19))
    p.prop("boat",(18,4))
    p.prop("bench",(16,13))
    p.prop("crate",(20,8),(13,16))
    p.bed("rose",(21,10,23,11),(16,17,17,18))
    p.notice(2,11,"西边是海洋居民之村。村子里有一条很大很大的船。")
    p.notice(32,15,"东边是暮水镇。过了浮桥就是丰缘。")
    p.people((17,9,"right"))
    p.npcs[0]["lines"]=["那条小船是我父亲的。他还没见过浮桥的时候，就从丰缘划到了这里。"]
    p.visitor(22,17,"拾贝的小孩","youngster","嘘！有个小家伙正背着贝壳过马路。","left")


@spur("alola_pass_ultra_megalopolis","wall","slate","frost")
def bridge(p):
    # Adjacent sun and moon return portals share one west approach.
    p.exit("altar",width=1)
    p.exit("moone",width=1)
    p.exits["alola_moone"]=p.exits["alola_altar"]
    p.exit("ultra_megalopolis")
    p.box("basalt",(0,13,15,18),(12,0,18,17))
    p.oval("basalt",(9,8,23,22),(21,11,28,18))
    p.lane(4,(0,15),(16,15),(24,15))
    p.lane(3,(15,0),(15,14))
    p.plaza("quay",(11,10,21,20),(22,13,27,17))
    p.rail("frost",(1,13),(8,13))
    p.rail("frost",(1,18),(8,18))
    for x in (12,18):p.rail("iron",(x,1),(x,7))
    skyline(p,True)
    stairs(p,14,6,16,7)
    medallion(p,16,15,3,JETS,"moon")
    mosaic(p,25,15,"#8271ba",15)
    runway(p,[[(0,15),(12,15)],[(15,11),(15,8)],[(15,5),(15,1)],[(20,15),(23,15)]],[])
    p.people((21,12,"left"))
    p.object("crystals",(11,11),(21,18))
    p.object("telescope",(25,13))
    p.notice(4,14,"向西回祭坛。日轮和月轮的光在这里汇合。")
    p.notice(13,3,"向北是究极大都会的观测站。")
    p.npcs[0]["lines"]=["走下光桥可以看见观测塔。向西走就能回到你出发的祭坛。"]


def pavilion(im,u,v,home=False):
    """A glasshouse and a reading pavilion use the same family of copper ribs."""
    f=Facade(im,u,v)
    b=f.fill
    ink,frame,plaster,sun,metal=AMBER if home else ICE
    dark,glass,flare=("#385169","#58a5a8","#b9ebe0") if home else ("#205274","#59bfd4","#d2ffff")
    # Set back the two side bays. The tower is visible over both roofs.
    for side in (-1,1):
        a=side*54
        b(a-30,-73,a+30,-8,frame,ink)
        for y in (-68,-42):
            b(a-32,y,a+32,y+5,sun,ink)
            b(a-26,y+6,a+26,y+22,glass,dark)
            for i in range(-23,23,12):
                k=a+i
                b(k,y+7,k+2,y+20,dark)
                b(k+3,y+7,k+4,y+20,flare)
                b(k+5,y+7,k+11,y+10,plaster)
        f.poly([(a-33,-70),(a-23,-91),(a+22,-91),(a+33,-70)],metal,ink)
        for i in range(-18,23,9):
            f.poly([(a+i,-88),(a+i+6,-88),(a+i+8,-74),(a+i-2,-74)],glass,dark)
        b(a-33,-71,a+33,-67,plaster,ink)
        b(a-29,-16,a+29,-10,ink)
        b(a-29,-15,a+29,-13,plaster)
        for i in (-28,20):
            b(a+i,-63,a+i+8,-15,plaster,ink)
            b(a+i+1,-61,a+i+4,-16,sun)
    f.oval(-37,-109,37,-40,frame,ink)
    for i in (33,27,15):
        f.oval(-i,-106,i,-44,glass,dark)
        f.oval(-i+2,-104,i-6,-47,flare)
        f.oval(-i+5,-99,i-3,-42,glass)
    b(-34,-72,34,-4,frame,ink)
    for y in (-73,-40,-7):
        b(-36,y,36,y+6,plaster,ink)
        b(-35,y+1,35,y+2,sun)
    b(-31,-65,31,-42,dark)
    b(-27,-63,27,-47,glass)
    for a in (-29,-19,15,25):
        b(a,-67,a+5,-6,plaster,ink)
        b(a+1,-65,a+2,-8,sun)
    for w,c in [(15,ink),(13,plaster),(11,sun),(8,glass),(5,frame)]:
        f.poly([(0,-54-w),(w,-54),(0,-54+w),(-w,-54)],c)
    b(-15,-35,15,-1,ink)
    for x in (-12,1):
        b(x,-31,x+11,-2,dark,frame)
        b(x+2,-29,x+9,-12,glass)
        b(x+2,-29,x+5,-13,flare)
        b(x+1,-9,x+10,-7,plaster)
    for x in (-24,24):
        f.oval(x-4,-29,x+4,-20,sun,ink)
        f.oval(x-2,-28,x+2,-24,"#ffffff")


@spur("aether_dock","sea","pavers","white")
def pier(p):
    from .island_waters import lift_house
    p.box("quay",(0,15,7,19),(5,3,33,22),(8,22,17,28),(24,20,32,26))
    p.box("pavers",(10,10,31,17),(11,17,15,24),(27,16,29,23))
    p.box("lawn",(20,4,32,8),(20,8,24,10),(6,11,8,13))
    p.exit("alola_pass_aether_dock")
    p.lane(3,(0,17),(11,17),(14,16),(30,16))
    p.lane(3,(13,10),(13,17),(13,26))
    p.lane(2,(30,16),(30,15),(23,15),(22,16))
    p.box("pavers",(22,11,31,15))
    p.lane(3,(28,16),(28,24))
    p.lane(2,(20,16),(20,21))
    p.plaza("pavers",(15,12,23,20))
    p.venue("aether_lobby",13,11,6,7,lift_house)
    guide_line(p,[(1,17),(13,17),(13,12)],station.CYAN)
    station.wayfinding(p,(6,17,"W",station.CYAN),(13,14,"N",station.CYAN))
    station.zone(p,(22,11,31,14),"#b49a72",(239,191,94,40))
    medallion(p,19,16,2,ICE,"lift",bed="pavers")
    p.people((14,25,"left"),(24,13),(29,13),(20,16,"left"))
    p.npcs[0]["lines"]=["这里是以太乐园西侧的观测码头。沿着白色扶栏往西走就能回到豪诺豪诺。"]
    p.prop("canvas",(24,12),(29,12))
    p.prop("crate",(32,13))
    p.prop("alola/facilities/dock_crane",(10,25),(31,23),size=(3,2))
    p.prop("alola/facilities/freight_green",(16,24),size=(3,2))
    p.prop("alola/facilities/freight_red",(25,22),size=(3,2))
    p.rail("white",(8,22),(8,27))
    p.rail("white",(32,24),(32,26))
    p.rail("white",(17,25),(17,27))
    p.prop("sail",(16,32))
    p.prop("boat",(28,30))
    for a,b,y in [(6,10,14),(8,11,20),(15,18,21),(22,25,20),(31,33,19),(21,32,4)]:
        p.rail("white",(a,y),(b,y))
    p.prop("streetlamp",(6,15),(6,19),(10,13),(16,13),(22,18),(31,17))
    p.prop("palm",(23,7),(27,8),(31,7))
    p.prop("bench",(17,19),(9,18))
    p.bed("iris",(21,9,23,10),(29,7,32,8))
    p.notice(10,12,"以太会馆　接待大厅、研究层和北面的生态保护区。")
    p.notice(3,15,"浮台连廊　向西回到阿罗拉的度假地。")
    p.visitor(27,24,"搬运工","sailor","绿色箱子里是带根的草籽，红色的装着玻璃瓶，要分开上船。","right")


@spur("aether_lobby","wall","limestone")
def reception(p):
    r=House(p,(2,4,24,20),JADE,[(4,3),(20,3)],floor="limestone")
    r.exit("dock",13,20)
    portal(p,"conservation",13,4,"up",ICE)
    portal(p,"lab",3,11,"left",STEEL)
    r.mat((11,5,15,19),1)
    r.mat((4,10,11,12),1,JADE)
    medallion(p,13,12,2,ICE,"lift")
    p.people((18,9))
    r.desk(17,10,5)
    r.pc(21,9)
    r.read(19,4,"今日的预约表。星标是负责接送落水宝可梦的船只。")
    r.library(3,4,5)
    r.library(18,4,6)
    r.read(4,4,"船员手记里夹着一张已经泛黄的海图，海图上连廊的位置还画着一条航线。")
    for x in (5,18):
        r.couch(x,14,4)
        r.desk(x,16,4,0,service=False)
    r.plants((9,4),(17,4),(2,18),(24,18),(3,7),(8,7),(17,13),(22,13))
    p.npcs[0]["lines"]=["北门去保护区，西边下到研究层，码头在正南。访客可以从保护区的另一端进阅览室。"]
    p.visitor(7,15,"实习员","schoolkid","我等爸爸回来。他答应让我看第一次放归时的照片。","right")


@spur("aether_lab","wall","quay")
def laboratory(p):
    r=House(p,(2,4,20,14),DENIM,[(3,2),(6,2),(15,2),(18,2)],floor="quay")
    portal(p,"lobby",11,4,"up",STEEL,"steps")
    r.mat((10,5,12,13),1)
    p.people((6,9,"right"))
    p.npcs[0]["lines"]=["海水缸中间的管子会打出好多小气泡。要是水流太急，受伤的小家伙会累着的。"]
    for x in (3,15):
        r.block(x,4,x+4,4)
        r.paint(tanks,x,4,5)
        r.desk(x,10,5,1,service=False)
        r.paint(station.samples,x+(1 if x==3 else 2),10,int(x>10))
        r.appliance(x,7,3,"work")
        r.paint(station.samples,x,7,int(x<10))
        r.library(x,13,4)
    r.pc(18,7)
    r.plants((2,4),(20,4),(9,13),(13,13))
    r.read(5,4,"蓝鳞已经长齐了。贴纸上写着「下个小潮，回到海里」。")
    r.read(17,10,"水流对比记录。礁石下游是最安静的地方。")
    r.read(17,13,"每一张照片的背面，都写着放归的日期和天气。")
    p.visitor(16,9,"饲育员","woman","它来时只有这么点儿大，现在一口就能吃掉整颗树果。","up")


@spur("aether_conservation","lawn","limestone","white")
def reserve(p):
    p.oval("garden",(2,2,21,16),(23,3,36,18))
    p.oval("pool",(13,16,31,27))
    p.river("pool",3,(0,17),(6,18),(14,22),(19,22))
    p.oval("lawn",(19,21,32,27))
    p.oval("sand",(15,16,20,19))
    p.oval("lawn",(8,20,14,25))
    p.lane(3,(10,10),(10,14),(23,14),(28,14),(30,11))
    p.lane(2,(10,12),(5,13),(4,16),(4,22),(8,22),(10,24),k="trail")
    p.lane(2,(17,15),(17,18),k="shell")
    p.square("limestone",(9,11,11,15),(12,13,29,15),(29,12,31,15))
    p.lane(2,(31,15),(35,15),(35,23),(23,23),(23,16),k="teak")
    p.square("teak",(22,22,24,23),(34,15,35,23))
    p.bed("iris",(26,21,28,21),(32,22,33,22))
    crossing(p,4,15,20,True,"white","plank")
    crossing(p,23,15,22,True,"white","teak")
    p.venue("lobby",30,11,5,7,pavilion)
    p.venue("aether_mansion",10,10,5,7,lambda im,x,y:pavilion(im,x,y,True))
    p.people((14,16,"right"))
    p.npcs[0]["lines"]=["玻璃房背风，花粉不容易吹走。保护区的长草里总有小家伙钻进钻出。"]
    p.prop("palm",(3,4),(2,8),(16,5),(19,3),(22,5),(36,4),(16,9))
    p.prop("palm",(2,12),(34,20),(23,11),(7,25),(37,11))
    p.prop("bench",(19,11),(31,16),(8,24),(27,25))
    p.prop("palm",(20,24),(33,26))
    p.bed("rose",(16,10,17,12),(19,11,22,12),(29,16,31,18))
    p.bed("iris",(9,16,12,17),(2,9,3,10),(35,8,36,10))
    p.field("shade",(16,5,23,11),(7,21,15,25),(33,8,38,14))
    p.rail("white",(12,16),(13,16))
    p.rail("white",(24,16),(28,16))
    p.prop("lilies",(17,22),(28,19),(8,18))
    p.notice(7,11,"理事长宅邸　向访客开放的阅览室在一楼。")
    p.notice(33,12,"东侧玻璃房通往以太会馆。出会馆南门即可到达观测码头。")
    p.visitor(32,20,"观察员","lass","我在数今天飞来花园的萌虻。只要不走动，它们就会慢慢靠过来。","left")


@spur("aether_mansion","wall","teak")
def reading(p):
    r=House(p,(2,4,24,16),BAMBOO,[(4,2),(8,2),(16,2),(20,2)],floor="teak")
    r.exit("conservation",13,16)
    r.mat((11,6,15,14),2,PEARL)
    r.mat((3,7,8,11),1,JADE)
    for x in (3,17):
        r.library(x,4,7)
        if x==3:
            r.couch(4,8,4)
            r.desk(4,10,4,0,service=False)
            r.paint(station.album,5,10)
        else:
            r.gems(18,8,5,2)
            r.library(18,11,3)
            r.plants((17,8),(23,8))
        r.library(x,14,5)
        r.plants((x+5,10),(x+6,15))
    r.plants((2,4),(24,4),(10,4),(16,4))
    r.gems(12,5,3,1)
    p.people((10,12,"left"))
    p.npcs[0]["lines"]=["靠窗放的是花园初建时的相册。那时还没有水池，只有一座小小的玻璃房。"]
    r.read(13,5,"玻璃柜里压着一朵永远不会枯萎的花。花瓣边缘能看到细密的针脚。")
    r.read(5,4,"相册的最后一页，两个孩子在门廊上排排坐，脚还够不到地面。")
    r.read(19,14,"访客簿。有一页贴满了用书签折成的小船。")


def receivers(im,u,v,generator=False):
    f=Facade(im,u,v)
    b=f.fill
    ink,wall,rim,spark,tint=IRIS if generator else ICE
    # Twin towers flank the ticket hall. Angle the observation dishes
    # outwards, preserving a deep lintel above the one-cell aperture.
    for sign in (-1,1):
        k=sign*46
        f.poly([(k-22,-12),(k-22,-66),(k,-95),(k+21,-66),(k+21,-12)],wall,ink)
        b(k-18,-62,k+15,-18,ink)
        for j in range(5):
            w=11+j%2
            b(k-w,-24-8*j,k+w,-21-8*j,tint)
            b(k-w+2,-24-8*j,k-w+9,-23-8*j,rim)
        for j in (-20,15):
            b(k+j,-63,k+j+4,-14,rim,ink)
            b(k+j+1,-56,k+j+2,-19,spark)
        if generator:
            b(k-5,-107,k+5,-80,tint,ink)
            for i in range(4):
                h=-85-i*8
                f.oval(k-13,h-3,k+13,h+3,wall,ink)
                b(k-7,h-1,k+7,h,spark)
        else:
            f.oval(k-20,-86,k+20,-65,tint,ink)
            f.oval(k-18,-85,k+18,-70,rim,ink)
            b(k-5,-99,k+5,-79,wall,ink)
            f.poly([(k-21*sign,-110),(k+21*sign,-91),(k+5*sign,-85),(k-13*sign,-89)],rim,ink)
            f.poly([(k-19*sign,-107),(k+17*sign,-91),(k-5*sign,-94)],spark)
            b(k-1,-112,k+1,-98,rim)
            f.oval(k-3,-114,k+3,-108,spark,ink)
    f.poly([(-35,-79),(0,-108),(35,-79),(35,-5),(-35,-5)],wall,ink)
    f.poly([(-31,-78),(0,-101),(31,-78),(31,-49),(-31,-49)],ink)
    for a in (-24,-19,-14,13,18,23):b(a,-76,a+2,-54,rim)
    for radius,c in [(19,tint),(16,rim),(12,ink),(9,spark),(5,rim)]:
        f.poly([(0,-69-radius),(radius,-69),(0,-69+radius),(-radius,-69)],c)
    b(-38,-49,38,-41,ink)
    b(-37,-48,37,-45,rim)
    b(-35,-48,35,-47,spark)
    b(-20,-41,20,-1,ink)
    for k in (-16,1):
        b(k,-38,k+14,-4,tint)
        b(k+2,-33,k+13,-10,wall)
        b(k+3,-32,k+4,-19,rim)
    for i in (-28,23):
        b(i,-40,i+5,-8,rim,ink)
        b(i+2,-35,i+3,-15,spark)
    b(-17,-4,17,-1,rim)
    b(-12,-3,12,-2,spark)


def lamp(p,name,x,y,line):
    p.notice(x,y,line)
    p.objects[-1]["relay"]=name


def conduit(p,paths):
    runway(p,paths,[])
    p.data["hoenn_art"]["city_grid"]["switch"]="atlas_relay_online"


@spur("ultra_megalopolis","wall","slate","frost")
def observation(p):
    p.box("basalt",(7,10,27,19),(27,5,38,19),(35,5,42,9),(17,8,21,25))
    p.oval("basalt",(3,7,17,21),(12,5,26,22),(23,9,38,22),(12,20,26,28))
    p.exit("alola_pass_ultra_megalopolis")
    p.lane(3,(42,7),(37,7),(37,17),(33,17),(27,17),(23,13),(19,13),(7,13))
    p.lane(3,(19,7),(19,25))
    p.lane(3,(7,13),(7,17),(12,17),(19,24),(27,17))
    p.plaza("quay",(15,9,23,17),(14,21,24,26),(5,12,12,18))
    skyline(p)
    p.venue("ultra_tower",31,15,4,8,receivers)
    medallion(p,19,13,3,JETS)
    medallion(p,19,24,2,IRIS,"rock")
    stairs(p,18,18,20,20)
    p.people((15,23,"right"),(9,12),(9,16),(22,14,"left"))
    p.npcs[0]["lines"]=["观测塔的光停在了半路。你在外面遇到过会闪的接收器吗？"]
    p.prop("streetlamp",(5,13),(5,17),(16,10),(22,10),(27,16),(35,16),(38,6))
    p.prop("bench",(21,8),(24,17))
    p.object("telescope",(17,26),(21,26))
    p.object("crystals",(12,11),(13,18),(25,14))
    p.rail("frost",(14,25),(14,23))
    p.rail("frost",(24,25),(24,23))
    p.rail("iron",(39,9),(41,9))
    p.notice(39,6,"向东过光桥回到阿罗拉。")
    lamp(p,"guide",29,16,"沿着观测塔的电路去找三个接收器，随后到塔上的发电厂试着送电。")
    conduit(p,[[(41,7),(38,7),(38,17),(33,17)],[(28,17),(27,17),(23,13)],
                [(15,13),(12,13),(10,15)],[(19,17),(19,18)],[(19,21),(19,22)]])


@spur("ultra_tower","wall","slate","iron")
def change(p):
    p.box("basalt",(11,2,27,17),(0,11,36,15),(7,12,11,26),(26,12,30,26))
    p.oval("basalt",(2,8,16,20),(22,7,36,20),(12,10,26,22))
    p.exit("megalopolis")
    p.exit("desert",(9,26))
    p.exit("forest",(28,26))
    p.lane(3,(0,13),(32,13))
    p.lane(3,(9,13),(9,26))
    p.lane(3,(28,13),(28,26))
    p.lane(3,(19,9),(19,19))
    p.lane(2,(9,16),(14,16),(17,19),(21,19),(24,16),(28,16))
    p.plaza("quay",(5,10,13,17),(24,10,32,17),(14,10,24,20))
    skyline(p,True)
    p.venue("ultra_plant",19,10,4,8,lambda im,x,y:receivers(im,x,y,True))
    stairs(p,8,18,10,20)
    stairs(p,27,18,29,20)
    medallion(p,9,13,2,AMBER)
    medallion(p,28,13,2,IRIS,"moon")
    medallion(p,19,17,2,JETS,"gear")
    for x in (7,11,26,30):p.rail("iron",(x,19),(x,25))
    p.people((16,15,"right"))
    p.npcs[0]["lines"]=["左边下去是沙漠，从沙漠向西可以下到峡谷。右边是森林。"]
    p.object("crystals",(6,11),(31,11))
    p.object("reactor",(13,10),(25,10))
    p.prop("streetlamp",(7,16),(11,16),(26,16),(30,16),(16,11),(22,11))
    p.notice(3,12,"向西回到观测站和光桥。")
    p.notice(11,22,"沙漠和峡谷　黄色电路")
    p.notice(26,22,"森林　紫色电路")
    lamp(p,"guide",21,11,"发电厂　检查三个接收器，再从调度台启动电路。")
    conduit(p,[[(1,13),(6,13)],[(12,13),(25,13)],[(9,16),(9,17)],[(28,16),(28,17)],
                [(9,21),(9,25)],[(28,21),(28,25)],[(19,11),(19,14)]])


@spur("ultra_plant","wall","quay","frost")
def powerhouse(p):
    from .wormholes import coil
    r=House(p,(2,4,28,15),PLUM,floor="slate")
    r.exit("tower",15,15)
    coil(p,(7,7),(23,7))
    for x in (3,19):
        p.rail("frost",(x,8),(x+8,8))
        r.appliance(x,12,3,"work")
        r.appliance(x+5,12,3,"work")
    r.mat((13,5,17,14),3,DENIM)
    r.desk(13,6,5,1,service=False)
    p.people((18,10,"left"))
    p.npcs[0]["lines"]=["调度台会按接收器发光的次数排队。先送电给最慢的那台，只闪一次的就是它。"]
    r.read(15,6,"三路接收器接入调度台。",relay="board")
    r.read(4,12,"左边的电路埋在沙子下面，一直伸到峡谷的最底层。")
    r.read(25,12,"树根缠上了右侧的回路。叶子也会跟着一块儿发光。")
    conduit(p,[[(7,9),(7,10),(13,10)],[(23,9),(23,10),(17,10)],[(15,7),(15,13)]])


def receiver(p,x,y,label,n,theme):
    """The lamp count is readable in still frames as well as in the pulse train."""
    from PIL import Image,ImageDraw
    from .ravines import effect
    dark,wall,rim,light,fill=theme
    states=[]
    for lit in (0,1):
        key=f"res://assets/street_layers/nature/receiver_{n}_{lit}.png"
        im=Image.new("RGBA",(32,45))
        d=ImageDraw.Draw(im)
        d.ellipse((1,36,30,44),fill=(21,28,41,95))
        d.ellipse((4,32,27,42),wall,dark)
        d.ellipse((4,31,27,39),rim,dark)
        d.rectangle((9,17,22,35),wall,dark)
        d.rectangle((11,18,13,34),rim)
        d.rounded_rectangle((4,19,27,29),radius=2,fill=fill,outline=dark)
        for i in range(n):
            a=14+6*i-3*(n-1)
            d.rectangle((a,22,a+3,26),light,dark)
        d.ellipse((5,11,26,20),rim,dark)
        d.ellipse((8,3,23,17),light if lit else fill,dark,2)
        d.ellipse((11,6,19,13),"#ffffff" if lit else wall)
        if lit:
            d.ellipse((1,0,30,22),fill=(255,243,155,52))
            for a in (0,24):d.line((a,10,a+7,10),"#ffffed",2)
        p.sheets[key]=im
        states.append(key)
    effect(p,[states[int(i<6*n and i%6<3)] for i in range(26)],x,y,[16,43],0)
    p.hard.add((x,y))
    p.cover.update((x,q) for q in range(y-1,y+1))
    lamp(p,label,x,y,label+"接收器")
    p.objects[-1].update(reading=True,pulses=n)


@spur("ultra_desert","chalk","dunes","fence")
def sands(p):
    from .wormholes import fluted
    from .sandsea import mesa,corridor,sands as ripples
    p.oval("sand",(3,3,30,24),(12,12,33,28))
    corridor(p,(0,15),(8,15),(13,12),(19,12),(22,9),(22,5),(17,5),(17,0),span=6,width=3)
    corridor(p,(7,15),(7,20),(13,22),(16,22),(16,14),(16,12),span=6)
    corridor(p,(16,22),(22,22),(25,25),(29,22),(29,16),(24,12),(19,12),span=6)
    p.exit("tower")
    p.exit("crater")
    p.plaza("dunes",(13,11,20,17),(22,21,30,26))
    mesa(p,(9,7),4,3)
    mesa(p,(27,6),3,3)
    mesa(p,(24,18),3,2)
    mesa(p,(13,18),1,1)
    stairs(p,4,14,6,16,across=True)
    fluted(p,(12,11,40),(8,12,69),(27,15,54),(21,21,58),(31,22,71),
           (18,19,53),(4,23,41),(19,7,61))
    p.prop("fossil",(11,21),(20,10),(28,25))
    p.prop("cairn",(20,4),(15,8),(20,15),(24,24))
    p.prop("rock",(9,20),(21,26),(31,18),(6,12))
    for l,r in ((1,4),(8,10)):p.rail("piling",(l,17),(r,17))
    p.people((14,15,"right"))
    p.npcs[0].update(gfx="ruin_maniac",lines=["别盯着沙里的影子。往东南走，绕过石柱，就能看见接收器。"])
    p.notice(15,3,"北面的阶梯回观测塔。往西下坡是峡谷。")
    receiver(p,26,22,"沙漠",3,AMBER)
    ripples(p)


@spur("ultra_crater","crag","ash","fence")
def basin(p):
    from .firewalk import fumaroles
    p.oval("cave",(1,2,28,26),(10,9,30,28))
    p.oval("marl",(5,5,24,15),(4,13,14,23),(16,16,24,25))
    p.oval("crag",(9,10,20,19),(21,16,25,20),(4,4,11,9))
    p.oval("basalt",(11,12,18,16))
    p.box("crag",(12,24,14,26))
    p.river("cave",5,(21,15),(30,15))
    p.exit("desert")
    p.lane(3,(30,15),(23,15),(22,11),(18,7),(13,7),(7,12),(7,19),(10,22),(17,22),(19,18),(19,15),(23,15))
    p.lane(2,(17,22),(20,25),(24,25),(26,22),(26,16))
    p.lane(2,(7,17),(4,14),(4,11),(8,11))
    p.plaza("slate",(4,14,9,19),(16,13,22,17))
    stairs(p,20,10,22,12)
    stairs(p,12,21,14,23,across=True)
    fumaroles(p,(14,14),(9,8),(23,19),(23,6),(5,23))
    p.rail("iron",(9,15),(9,19))
    p.rail("iron",(14,9),(18,9))
    p.prop("ore",(8,15),(24,21),(16,19),(10,6),(22,23))
    p.prop("crystal",(10,18),(12,14),(22,9),(20,27))
    p.prop("boulder",(4,18),(11,24),(17,6),(27,13))
    p.people((17,19,"right"))
    p.npcs[0].update(gfx="hiker",lines=["向西绕半圈就到接收器了。听，岩缝里还有热气冒出来。"])
    p.notice(27,16,"东面的山口回到沙漠。")
    receiver(p,6,16,"峡谷",1,ICE)


@spur("ultra_forest","shadow","trail","hedge")
def treetops(p):
    from .wormholes import canopy,cleave
    p.oval("fern",(2,3,21,19),(15,1,33,20))
    p.oval("meadow",(6,5,17,15),(21,10,31,20))
    p.river("water",3,(3,0),(7,5),(13,8),(21,9),(25,8),(34,2))
    p.oval("water",(8,5,14,11),(21,6,27,10))
    p.exit("tower")
    p.lane(3,(17,0),(17,12),(17,15),(20,18),(26,18),(29,15),(29,10),(24,5),(17,5))
    p.lane(2,(17,15),(13,15),(9,18),(5,15),(5,11),(7,10))
    p.lane(2,(10,17),(10,13),(15,13),(17,12))
    p.plaza("teak",(23,13,28,18))
    crossing(p,17,6,12,True,"piling","teak")
    p.prop("lilies",(12,8),(23,7))
    p.grove("tree",(1,2,3,8),(2,16,5,21),(11,1,14,4),(20,1,28,3),
            (30,6,33,11),(32,12,34,18),(12,18,16,21),(22,12,23,14),(18,20,24,22),(3,7,4,9),(26,19,32,21),(5,19,11,22))
    canopy(p,(7,15),(12,13),(20,15),(23,13),(31,16),(17,20),(27,21),(26,5),(12,5))
    cleave(p,(11,16,1),(26,12,1),(24,20,-1),(15,5,-1))
    p.bed("iris",(5,17,7,18),(13,11,14,13),(27,13,29,15),(20,4,23,5))
    p.prop("bench",(15,17))
    p.prop("berry",(8,20),(31,12),(21,13))
    p.people((21,16,"left"))
    p.npcs[0].update(gfx="ranger",lines=["竹子长得很快。还好接收器的灯移到了木台上，不然从桥上都看不到了。"])
    p.notice(16,3,"北面是观测塔。过桥以后往右走，就能看到接收器。")
    receiver(p,25,15,"森林",2,IRIS)
