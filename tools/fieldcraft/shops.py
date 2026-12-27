"""Island and mainland interiors, measured in field cells.

Tall furnishings live along the walls. Low display cases are solid
and only a staffed one gets an across-counter interaction.
"""
from PIL import ImageDraw
from .habitation import (trim_room,carpet,leaf,cabinet,table,wood,
                         doormat,clock,PALETTES,INK,PALE,GOLD,WOOD,GLASS)
from .island import island
from .towns import district
from .plan import cells
from .tiles import speckle
from .boroughs import WHITE

JADE=("#abe1ca","#356574","#2e8894","#9ae4ce","promenade")
PEARL=("#edbbbe","#744565","#a85075","#fdbdac","limestone")
BAMBOO=("#ecda9d","#874948","#ae5543","#f5c17d","teak")
DENIM=("#add3e2","#385775","#476996","#8dcee6","quay")
PLUM=("#dac4eb","#5c4671","#85569d","#ebaac9","pavers")
RUBY=("#ffe3cd","#984c47","#ca544e","#ffcd73","pavers")
COIN=("#f9e5b9","#845050","#b38149","#ffe089","sandstone")
STOCK=("#e5885d","#b4ce68","#df8dbd","#64c4be","#f9d661","#a697e5")


class Room:
    def __init__(self,p,box,theme,windows=(),*,floor=None):
        self.p=p
        self.theme=theme
        self.box=box
        self.fittings=set()
        self.serving=set()
        l,t,r,b=box
        p.indoor=True
        p.box("wall",(0,0,p.w-1,p.h-1))
        p.square(p.path,box)
        p.data["service_counters"]=[]
        p.feature(lambda im:trim_room(im,l,t,r,b,theme,floor=floor,windows=windows))

    def block(self,l,t,r,b,*,counter=False):
        area=cells(l,t,r,b)
        if area & self.fittings:raise ValueError((self.p.id,"furniture overlap",area & self.fittings))
        self.fittings.update(area)
        self.p.hard.update(area)
        if counter:
            self.serving.update(area)
            self.p.data["service_counters"]=sorted(self.serving)

    def paint(self,fn,*args):
        self.p.feature(lambda im:fn(ImageDraw.Draw(im),*args))

    def mat(self,area,design=0,theme=None):
        self.paint(carpet,area,theme or self.theme,design)

    def plants(self,*points,kind=0):
        for x,y in points:
            self.block(x,y,x,y)
            self.paint(leaf,x,y,kind)

    def desk(self,x,y,w,kind=1,*,service=True):
        self.block(x,y,x+w-1,y,counter=service)
        self.paint(table,x,y,x+w-1,y,kind)

    def library(self,x,y,width):
        self.block(x,y,x+width-1,y)
        self.paint(cabinet,x,y,width,self.p.salt%31)

    def exit(self,name,x,y):
        p=self.p
        w=p.warp(name)
        w["at"]=[x,y]
        site=x,y-1
        p.doorsteps.add(site)
        p.exits[w["to"]["map"]]=(site,"up")
        p.square(p.path,(x,y-1,x,y))
        self.paint(doormat,x,y,1,self.theme)

    def read(self,x,y,text,**flags):
        self.p.notice(x,y,text)
        self.p.objects[-1].update(reading=True,**flags)

    def gems(self,x,y,width,hue,*,service=False):
        self.block(x,y,x+width-1,y,counter=service)
        self.paint(case,x,y,width,hue,self.theme)


def cut_gem(d,x,y,c):
    d.polygon(((x-5,y-2),(x-3,y-5),(x+3,y-5),(x+5,y-2),(x,y+4)),fill=c,outline=INK)
    d.line((x-3,y-2,x+3,y-2),fill=PALE)
    d.line((x-2,y-4,x-2,y-2,x,y+2),fill=WHITE)
    d.point((x,y-5),fill=WHITE)


def case(d,x,y,width,hue,theme):
    a=x*16;b=y*16;c=a+width*16-1
    d.rectangle((a,b,c,b+15),fill=theme[1],outline=INK)
    d.line((a+1,b+13,c-1,b+13),fill=GOLD)
    for j in range(width):
        u=a+16*j
        d.rectangle((u,b-1,u+15,b+11),fill=GLASS,outline=INK)
        d.rectangle((u+1,b+1,u+14,b+9),fill="#386781")
        cut_gem(d,u+7,b+6,STOCK[(j+hue)%6])
        d.line((u+1,b+7,u+7,b+1),fill="#ace5ec")
        d.point((u+12,b+8),fill=GOLD)
        d.line((u+1,b,u+14,b),fill=WHITE)


def brand(d,x,y,theme,stone=False):
    c=x*16+8;b=y*16-16
    for r,col in [(14,INK),(13,GOLD),(11,theme[1]),(9,theme[2])]:
        d.ellipse((c-r,b-r,c+r,b+r),fill=col)
    if stone:
        cut_gem(d,c,b,"#6fd0f4")
    else:
        d.polygon(((c-7,b-2),(c,b-5),(c+7,b-2),(c+5,b+6),(c-5,b+6)),fill=PALE,outline=INK)
        d.arc((c-4,b-8,c+4,b+1),180,360,fill=WHITE,width=2)
        d.line((c-5,b,c+5,b),fill=theme[2],width=2)


def cluster(d,x,y,kind):
    u=x*16+8;v=y*16+14
    d.ellipse((u-17,v-9,u+17,v+2),fill="#71506a")
    for dx,up,i in [(-9,13,2),(10,17,1),(-4,27,0),(5,13,3),(-8,9,4)]:
        c=STOCK[(i+kind)%6]
        b=v-4
        a=u+dx
        d.polygon(((a-5,b),(a-6,b-up+4),(a,b-up-2),(a+5,b-up+5),(a+3,b+2)),fill=c,outline="#3e4767")
        d.line((a-4,b-up+5,a-1,b-up+1,a,b-1),fill="#ffeac9")
        d.line((a-3,b-up+4,a+4,b-up+5),fill="#ffeacc")
    d.line((u-10,v-1,u+10,v-1),fill=GOLD)
    d.rectangle((u-6,v-3,u+6,v+1),fill=PALE,outline=INK)
    d.line((u-4,v-1,u+4,v-1),fill=WOOD)


@island("konikoni_gems",base="plank",path="promenade")
def jewellery(p):
    room=Room(p,(2,3,20,15),PEARL,[(3,3),(8,2),(13,2),(18,2)],floor="promenade")
    room.paint(brand,11,3,PEARL,True)
    room.exit("konikoni",11,15)
    room.mat((10,5,12,14),1)
    room.block(10,3,12,3)
    room.paint(table,10,3,12,3,2)
    room.mat((4,4,8,7))
    room.plants((2,3),(9,3),(13,3),(20,3),(2,14),(20,14),kind=2)
    room.gems(4,6,5,0,service=True)
    room.desk(17,5,3,3,service=False)
    room.library(16,3,4)
    room.gems(4,10,4,2)
    room.gems(15,10,4,4)
    for x,y,k in ((6,3,5),(11,4,3),(14,7,4),(18,7,2),(4,13,1),(18,13,0)):
        room.block(x-1,y,x+1,y)
        room.paint(cluster,x,y,k)
    room.read(14,7,"浅紫的晶簇。用放大镜仔细看，晶面里还有一排更小的尖顶。")
    room.read(18,7,"晶洞切片。颜色从岩壁旁的深蓝，一层一层变成透明。")
    room.read(11,4,"丽姿收藏的阿卡拉岛原石。挑选进化石请到左侧柜台。")
    p.visitor(17,4,"切磨师","man","切一块石头，得先顺着纹理找出最亮的一面。","down")
    p.roster((12,8))


def sofa(d,x,y,w,theme):
    l=x*16+1
    r=(x+w)*16-2
    b=y*16+15
    d.rounded_rectangle((l,b-16,r,b),3,fill=theme[1],outline=INK)
    for i in range(w):
        u=l+i*16
        d.rounded_rectangle((u,b-15,u+13,b-9),2,fill=theme[3],outline=theme[1])
        d.rectangle((u,b-9,u+13,b-3),fill=theme[2],outline=INK)
        d.line((u+1,b-8,u+12,b-8),fill=theme[3])
    for u in (l,r-2):
        d.rectangle((u,b-13,u+2,b-1),fill=WOOD,outline=INK)
        d.line((u,b-12,u+2,b-12),fill=GOLD)


def fabric(d,x,y,w):
    l,t=x*16+1,y*16
    wood(d,l,t-1,(x+w)*16-2,t+13)
    for j in range(w):
        u=l+16*j
        color=STOCK[(x+j+y)%len(STOCK)]
        d.rounded_rectangle((u+2,t+1,u+12,t+7),2,fill=color,outline=INK)
        for dx in (5,9):
            d.ellipse((u+dx-1,t+3,u+dx+1,t+5),fill=PALE)


def stage(d):
    x,y=14*16+8,87
    # Three woven motifs beneath the performers. Keep both aisles open.
    for w,h in ((27,19),(24,16)):
        d.ellipse((x-w,y-h+6,x+w,y+h+6),outline="#e7a79b")
    for i in (-1,0,1):
        u=x+i*40
        d.polygon(((u-8,y+6),(u-2,y+3),(u,y-5),(u+2,y+3),
                   (u+8,y+6),(u+2,y+9),(u,y+17),(u-2,y+9)),fill="#ffc598",outline="#8c465f")
    for i in range(7):
        u=x+(i-3)*15
        d.polygon(((u-7,48),(u+7,48),(u,60+(i%2)*4)),fill=STOCK[(i+1)%6],outline=INK)
    for j in (-1,1):
        u=x+j*61
        d.rectangle((u-6,48,u+6,113),fill="#993c53",outline=INK)
        d.line((u-3,49,u-3,111),fill="#e78a7b",width=3)
        d.line((u-6,87,u+6,87),fill=GOLD,width=4)
        d.ellipse((u-5,81,u+5,91),fill=GOLD,outline=INK)
    for u in range(x-62,x+66,12):
        d.ellipse((u-2,y+41,u+2,y+45),fill=PALE,outline="#9f6f57")


def tailoring(d,x,y):
    for i,tone in enumerate(("#eab45f","#ea7b8c","#91d2c6")):
        u=x*16+12+i*19
        v=y*16+3
        d.ellipse((u-6,v-6,u+6,v+5),fill=tone,outline=INK)
        d.ellipse((u-4,v-5,u+4,v+2),outline=PALE)
        d.line((u-2,v-1,u+2,v-1),fill=INK)


@island("hauoli_mall",base="quay",path="promenade")
def mall(p):
    hall=Room(p,(1,3,26,15),JADE,[(2,4),(8,2),(18,2),(22,4)])
    hall.exit("hauoli",14,15)
    # A spectator on the last bench can still see both performers.
    p.data["hoenn_art"]["field_framing"]={"zoom":1.5,"views":[[x,12,8,8,57] for x in (10,14,18)]}
    hall.paint(brand,14,3,JADE)
    hall.mat((10,3,18,7),0,PEARL)
    hall.mat((13,9,15,14),3)
    hall.mat((2,4,7,7),0,PLUM)
    hall.mat((21,4,25,7),0,COIN)
    hall.paint(stage)
    for x in (10,18):hall.block(x,3,x,6)
    hall.plants((1,3),(8,3),(20,3),(26,3),(1,14),(8,14),(20,14),(26,14),kind=1)
    for x in (2,22):hall.library(x,3,4)
    hall.desk(3,6,4,2)
    hall.desk(22,6,4)
    from .research_floor import album
    hall.paint(album,23,6)
    hall.paint(tailoring,3,6)
    for v in (10,12):
        hall.block(3,v,6,v)
        hall.paint(fabric,3,v,4)
    hall.desk(22,10,4,0,service=False)
    hall.desk(22,12,4,0,service=False)
    for u in (9,17):
        for v in (10,12):
            hall.block(u,v,u+2,v)
            hall.paint(sofa,u,v,3,PEARL)
            for i in range(3):
                hall.read(u+i,v,"前方是演出舞台。表演开始前，可以在这里等主持人入场。",audience=True)
    hall.read(4,10,"这是表演用的彩色纽扣。右边那一袋是备用的。")
    hall.read(4,12,"极限特训在左后方的紫色柜台办理。成为冠军后，再带着瓶盖来找爷爷。")
    # Reading the right page leaves the clerk and event guest reachable through the left bays.
    hall.read(24,6,"临时服务台。表演从后方的红色舞台开始，右侧是休息区。")
    p.visitor(22,5,"服务台职员","clerk","表演台正对入口。喜欢近一点的座位，就坐在第一排。","down")
    p.visitor(6,11,"服装师","woman","缝亮片可得用细线，不然台上的灯一照，缝线反倒比亮片抢眼。","left")
    p.visitor(25,11,"观众","lass","我坐在这里缝纽扣，刚才还有一只毛茸茸的手来帮我。","left")
    p.roster((12,9),side=[(14,8),(12,6),(16,6),(13,7),(9,6),(20,7),(5,5)],
             trainer=[(23,5),(19,9)])


def training_mat(d,area,theme):
    l,t,r,b=area
    a=l*16;v=t*16;c=r*16+15;z=b*16+15
    d.rectangle((a,v,c,z),fill="#758950",outline=INK,width=3)
    d.rectangle((a+4,v+4,c-4,z-4),fill="#ddd990",outline=GOLD)
    for i in range(1,r-l+1,2):
        u=a+16*i-1
        d.line((u,v+6,u,z-6),fill="#abc06c")
        d.line((u+1,v+6,u+1,z-6),fill="#fff5af")
    for y in range(v+10,z-6,4):
        for x in range(a+8,c-8,4):
            d.line((x,y,x+1,y),fill="#cfc47f")
    x=(a+c)//2;y=(v+z)//2
    for radius,col in ((34,theme[1]),(30,"#fff3bd"),(24,theme[2])):
        d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=col,width=2)
    for s,col in ((1,"#497287"),(-1,theme[1])):
        u=x+7*s;v=y-5*s
        d.ellipse((u-6,v-10,u+6,v+10),col,INK)
        d.polygon([(u-4*s,v+6*s),(x-6*s,y+14*s),(x-2*s,y+14*s),
                   (x+5*s,y+18*s),(u+4*s,v+5*s)],col)
        d.line((u+1,v-5*s,u+3,v),PALE,2)
        d.point((u-1,v-7*s),PALE)
    for side in (-1,1):
        u=x+side*55
        d.line((u,y-14,u,y+14),fill=theme[1],width=3)
        d.line((u+1,y-14,u+1,y+14),fill=PALE)
    for i in (t*16+3,z-5):
        d.line((a+4,i,c-4,i),fill=theme[3],width=2)


def kettles(d,x,y,c):
    a=x*16;b=y*16
    wood(d,a,b-1,a+16*c-2,b+13)
    for i in range(c):
        u=a+i*16+8
        d.rectangle((u-5,b+1,u+5,b+8),fill="#5c4c5b",outline=INK)
        d.line((u-7,b,u+7,b),fill="#403747",width=2)
        d.ellipse((u-5,b-3,u+5,b+3),fill="#c9624e",outline=INK)
        d.line((u-2,b-1,u+2,b-1),fill=GOLD,width=2)
        if not i%2:
            d.line((u+1,b-4,u-1,b-7,u+1,b-10),fill=WHITE,width=2)


def banners(d,x,y,c):
    u=x*16+8;v=y*16-26
    d.polygon(((u-7,v),(u+7,v),(u+7,v+21),(u,v+27),(u-7,v+21)),fill=c,outline=INK)
    d.line((u-10,v,u+10,v),fill=WOOD,width=3)
    d.line((u-6,v+4,u+6,v+4),fill=GOLD)
    d.ellipse((u-3,v+8,u+3,v+15),fill=GOLD)
    d.line((u-3,v+18,u+3,v+18),fill=PALE)


def training_post(d,x,y):
    u=x*16+7;v=y*16+14
    d.ellipse((u-7,v-5,u+7,v+1),fill=WOOD,outline=INK)
    d.rectangle((u-3,v-22,u+3,v-3),fill="#ab7048",outline=INK)
    for j in (v-18,v-10):
        d.line((u-6,j,u+6,j),fill=INK,width=4)
        d.line((u-5,j,u+5,j),fill=GOLD,width=2)
    d.rectangle((u-4,v-25,u+4,v-18),fill="#c26346",outline=INK)
    d.line((u-3,v-23,u+3,v-23),fill="#ffc075")


def threshold_inlay(d):
    # Keep the aisle through the centre and distinguish practice from reception.
    for a,b in ((48,202),(261,415)):
        d.rectangle((a,183,b,189),BAMBOO[1],INK)
        for x in range(a+5,b-4,12):
            d.polygon([(x-4,186),(x,184),(x+4,186),(x,188)],GOLD)
        d.line((a,190,b,190),PALE)


@district("armor_dojo","teak","plank")
def dojo(p):
    # The centre aisle serves both the early training plot and postgame kitchen.
    p.actors.update(((11,14),(17,14)))
    r=Room(p,(3,4,25,20),BAMBOO,[(4,3),(11,2),(16,2),(22,3)])
    r.exit("fields",14,20)
    r.paint(threshold_inlay)
    r.paint(training_mat,(9,5,19,10),BAMBOO)
    r.mat((13,13,15,19),1)
    r.mat((4,12,7,14),0,COIN)
    for x in (8,10,14,18,20):
        r.paint(banners,x,4,BAMBOO[2] if x!=14 else JADE[1])
    for x in (5,23):
        for y in (6,9):
            r.block(x,y,x,y)
            r.paint(training_post,x,y)
    for x in (4,22):
        r.block(x,18,x+2,18)
        r.paint(sofa,x,18,3,BAMBOO)
    r.plants((3,4),(25,4),(3,20),(25,20),(12,19),(16,19))
    r.library(4,12,3)
    r.desk(10,15,3,2)
    r.desk(16,15,3,0)
    r.block(21,13,24,13)
    r.paint(kettles,21,13,4)
    r.desk(21,16,3,0,service=False)
    r.read(22,13,"锅里的汤咕嘟咕嘟地冒着泡。长时间熬煮，菇菇里的香味才能散出来。")
    r.read(5,12,"武馆日课。先和师傅打声招呼，训练结束后记得让伙伴休息。")
    r.read(5,9,"练习用的木桩。脚边被踩出了一圈浅浅的凹痕。")
