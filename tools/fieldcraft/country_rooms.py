"""Galar farmsteads and private houses. Build rooms around the household trade."""
from PIL import Image,ImageDraw
from .galar_rooms import Room,interior
from .shops import DENIM,JADE,PLUM,BAMBOO,PEARL,RUBY,COIN
from .habitation import INK,WOOD,PALE,GOLD,clock,wood
from .ohana import loom,cartons
from .island_care import drinks
from .postwick_rooms import specimens,chart,trophy_shelf,microscope
from .ravines import effect


def house(p,title,door,theme,windows,floor="plank",*,entrance=2):
    if title:p.data["name"]=p.data["name"].split("・",1)[0]+"・"+title
    p.data["hoenn_art"]["field_framing"]={"zoom":min(1.95,max(1.5,30/(p.w-1)))}
    r=Room(p,(1,3,p.w-2,p.h-2),theme,windows,floor=floor)
    r.entry(door,p.h-2)
    if entrance:r.mat((door-1,p.h-2-entrance,door+2,p.h-3),1)
    return r


def tea(r,x,y,w=3):
    r.desk(x,y,w,0,service=False)
    r.paint(drinks,x,y,w-1)


def textile(r,x,y):
    r.block(x,y,x+2,y+1)
    r.paint(loom,x,y)


def swatches(d,x,y,colors):
    u=x*16;v=y*16
    wood(d,u,v,u+16*len(colors)-1,v+14)
    for i,c in enumerate(colors):
        a=u+16*i
        for j in (0,4,8):
            d.rounded_rectangle((a+1,v+3-j,a+14,v+7-j),1,c,INK)
            d.line((a+4,v+4-j,a+12,v+4-j),PALE)
        d.line((a+5,v-5,a+5,v+7),GOLD,2)


def bundle(r,x,y,colors):
    r.block(x,y,x+len(colors)-1,y)
    r.paint(swatches,x,y,colors)


def fleece(d,x,y,width,dyed):
    a=x*16;v=y*16
    wood(d,a,v+1,a+16*width-1,v+13)
    for i in range(width):
        c=("#7acdce","#d9848a","#c7a3dd")[i%3] if dyed else "#fff8dc"
        u=a+i*16+8
        d.ellipse((u-7,v-8,u+6,v+6),c,INK)
        for j in range(3):
            d.arc((u-7-j*2,v-7,u+3-j*2,v+9),285,378,WOOD)
        d.line((u-5,v-4,u+5,v+2),PALE,2)


def yarn(r,x,y,n,dyed=False):
    r.block(x,y,x+n-1,y)
    r.paint(fleece,x,y,n,dyed)


def grower(p,x,y,role,name,gfx,text,facing="down"):
    p.visitor(x,y,name,gfx,text,facing)
    p.npcs[-1]["galar_wool"]=role


@interior("galar_2_lakeside_room",24,17)
def lakeside(p):
    r=house(p,"木兰博士的家",8,JADE,[(2,2),(8,3),(12,2),(17,4)],"teak",entrance=3)
    # Keep both the recommendation and Wishing Star casts in the sun room.
    r.mat((7,3,12,7),2,COIN)
    r.couch(7,8,3)
    r.library(1,3,4)
    r.library(1,7,3)
    r.appliance(5,3,2,"tank")
    r.plants((1,5),(6,7),(13,3),(12,9),(16,7),(22,7),(1,13),kind=1)
    r.desk(15,4,5,1,service=False)
    r.paint(specimens,15,4,2)
    r.paint(microscope,18,4)
    r.read(18,4,"镜台上放着一片亮晶晶的薄片。标签上写着「湖岸样本，落星当晚」。")
    r.read(3,3,"博士的旧笔记。花园里的石头会在极巨腕带靠近时微微发光。")
    r.wares(20,4,2,"crystals")
    r.library(18,8,4)
    r.mat((15,10,21,14),3,DENIM)
    r.cot(19,11)
    r.couch(15,13,3)
    r.appliance(1,10,4,"stove")
    tea(r,4,12)
    r.read(5,12,"茶壶下面压着封信。拆开的信封上还留着一小片火红的封蜡。")
    r.paint(clock,103,25)
    chart(r,13,12)


def straw(d,x,y,w,h):
    a=x*16;b=y*16;z=a+w*16-1;v=b+h*16-1
    d.rectangle((a,b,z,v),"#ca8f43","#6e4945")
    for i in range((w*h)*4):
        u=a+3+(i*13+17*i*i)%(w*16-9)
        t=b+3+(i*5+11*i*i)%(h*16-7)
        d.line((u,t,u+4,t-2 if i%2 else t+2),("#eab552","#ffe397","#b47d3f")[i%3])
    for t in (b+1,v-3):
        d.line((a,t,z,t),GOLD,2)


def hay(d,x,y,count):
    for j in range(count):
        u=16*(x+j);v=y*16
        d.rectangle((u,v-4,u+15,v+12),"#bb7f3c",INK)
        d.rectangle((u,v-7,u+15,v+3),"#efc85e",WOOD)
        for i in range(1,12,3):
            d.line((u+i,v+5,u+i+2,v+10),"#efb754")
            d.line((u+i,v-5,u+i+1,v),"#fbe593")
        for i in (3,11):d.line((u+i,v-6,u+i,v+12),WOOD,2)


def bales(r,x,y,n):
    r.block(x,y,x+n-1,y)
    r.paint(hay,x,y,n)


def paddock(r,x,y,w,h):
    # Fence with a two-cell opening on the left. Approach and speak to the
    # actual flock rather than treating the animals as background tiles.
    p=r.p
    r.paint(straw,x,y,w,h)
    for i in (y,y+h-1):
        r.block(x,i,x+w-1,i)
        r.paint(fence,x,i,w)
    for i in range(y+1,y+h-1):
        r.block(x+w-1,i,x+w-1,i)
        r.paint(fence,x+w-1,i,1)
    p.npcs.append(dict(name="毛辫羊",at=[x+w//2,y+h//2],neighbour=True,
                       gfx="youngster",field_prop="galar_wooloo_flock",galar_wool="flock",lines=["咩咩！一小团羊毛挂在木栅栏上。"]))


def fence(d,x,y,n):
    a=x*16;v=y*16
    wood(d,a,v,a+n*16-1,v+5)
    for k in range(n):
        u=a+8+16*k
        d.rectangle((u-4,v-6,u+4,v+12),WOOD,INK)
        d.rectangle((u-5,v-7,u+5,v-2),"#dea663",INK)
        d.line((u-3,v-6,u+3,v-6),PALE)
        d.line((u-2,v,u-2,v+9),"#d28c51")


@interior("galar_4_barn_room",22,15)
def grain(p):
    r=house(p,"剪毛棚",8,BAMBOO,[(1,3),(8,3),(15,2),(19,2)],"teak")
    paddock(r,13,4,7,6)
    r.paint(straw,3,5,5,3)
    bales(r,14,3,4)
    r.wares(18,11,3,"herbs")
    bales(r,1,3,4)
    bales(r,18,12,3)
    bales(r,11,3,3)
    yarn(r,2,9,4)
    r.desk(2,12,4,0,service=False)
    r.paint(cartons,2,12,4)
    r.wares(5,3,2,"herbs")
    r.read(3,9,"刚纺好的毛线蓬松又柔软。旁边贴着一张草路镇染坊的收据。")
    r.read(12,3,"草捆扎得很紧，刚好摞到窗沿。")
    grower(p,7,7,"herd","牧羊人","hiker","请帮我看看羊圈里的毛辫羊。","right")


@interior("galar_turffield_barn_room",21,16)
def dye(p):
    r=house(p,"草木染坊",6,JADE,[(1,2),(6,3),(13,3),(18,2)],"plank")
    r.wares(1,3,3,"herbs")
    r.wares(4,3,2,"berry")
    r.wares(6,3,2,"blooms")
    r.paint(straw,2,5,5,3)
    for j,c in enumerate(("#659872","#b26467","#4a91ac")):
        x=2+2*j
        r.block(x,6,x,6)
        r.paint(tub,x,6,c)
        r.read(x,6,["青叶打碎，煮成一锅草绿色。","红花染过的木勺上还带着甜香。","这口缸里泡着蓝色染液。"][j])
    r.appliance(13,3,4,"stove")
    bales(r,18,3,2)
    r.mat((10,6,17,10),2,COIN)
    yarn(r,13,7,4,True)
    r.read(15,7,"小心，毛线上的染料还没干。织机在草路镇的织布人家。")
    r.plants((1,11),(8,8),(19,9),(11,13),kind=2)
    bundle(r,14,13,["#659872","#b26467","#4a91ac"])
    grower(p,10,7,"dye","染匠","aroma_lady","有毛线就能做一件新上衣。","left")


def tub(d,x,y,c):
    u=x*16;v=y*16
    d.rounded_rectangle((u-1,v-3,u+16,v+13),4,WOOD,INK)
    for j in (4,8,12):d.line((u+j,v,u+j,v+12),"#ca8b52")
    d.ellipse((u-2,v-6,u+17,v+4),GOLD,INK)
    d.ellipse((u,v-4,u+15,v+2),c,INK)
    d.line((u+4,v-1,u+9,v-2),PALE)
    d.line((u,v+9,u+15,v+9),"#9c9a9e",2)


@interior("galar_turffield_cottage_room",19,14)
def tailor(p):
    r=house(p,"织布人家",8,PEARL,[(3,3),(10,2),(14,2)])
    r.mat((2,4,7,8),2,BAMBOO)
    textile(r,3,4)
    r.read(4,5,"织梭的木柄被磨得发亮。先去4号道路的剪毛棚拿线，再交给镇上的染匠。")
    yarn(r,7,3,3,True)
    r.cot(15,4)
    r.library(12,3,3)
    r.plants((1,3),(6,9),(12,10),(17,8),kind=2)
    tea(r,12,7)
    bundle(r,2,10,["#5f9989","#d6778f","#a781cb"])
    grower(p,6,6,"tailor","织工","woman","想看看织布机吗？","left")


@interior("galar_turffield_cottage3_room",17,14)
def flowers(p):
    r=house(p,"花农小屋",4,BAMBOO,[(2,2),(5,3),(11,3)],"teak")
    r.plants((1,3),(1,6),(8,6),(9,11),(15,9),kind=1)
    r.cot(13,4)
    r.mat((3,5,6,7),3,JADE)
    tea(r,3,6)
    r.wares(2,3,6,"blooms")
    r.wares(10,9,4,"herbs")
    r.appliance(9,3,3,"stove")
    r.read(12,9,"整齐的叶片夹在纸页里。最下面一张写着「送到染坊」。")
    p.visitor(10,7,"花农","aroma_lady","花瓣给染坊，花蜜留给自己。剩下的茎叶可以堆肥。","down")


def curtain(d,x,y,n,c):
    # Freestanding patterned screen. Solid bottom, shallow crest.
    a=x*16;b=y*16
    for i in range(n):
        u=a+i*16
        d.rectangle((u,b-8,u+15,b+11),c,INK)
        d.line((u+2,b-6,u+13,b-6),PALE)
        d.line((u+2,b+7,u+13,b+7),GOLD,2)
        d.polygon(((u+8,b-4),(u+12,b),(u+8,b+5),(u+4,b)),outline=PALE)
        d.rectangle((u,b+10,u+2,b+13),INK)
        d.rectangle((u+13,b+10,u+15,b+13),INK)


def screen(r,x,y,n):
    r.block(x,y,x+n-1,y)
    r.paint(curtain,x,y,n,r.theme[2])


@interior("galar_wedgehurst_cottage_room",17,13)
def stationery(p):
    r=house(p,"绘图师的家",6,COIN,[(3,3),(10,3)])
    r.library(1,3,4)
    r.appliance(6,3,3,"chart")
    r.mat((3,5,7,8),2,DENIM)
    r.desk(3,6,3,0,service=False)
    # Folded map on the table, distinct from the wall atlas.
    r.paint(draft,4,6)
    r.read(4,6,"还没上色的草图。2号道路沿湖绕了个弯，尽头的房子旁边有一片菜地。")
    chart(r,11,3)
    r.cot(13,4)
    screen(r,12,7,3)
    r.wares(11,10,2,"blooms")
    r.plants((1,7),(15,9),(9,4))
    p.visitor(6,6,"绘图师","woman","我的地图总是从家门画起。你也可以看看床边挂着的那一张。","left")


def draft(d,x,y):
    u=x*16;v=y*16
    d.polygon(((u-3,v-5),(u+17,v-3),(u+15,v+8),(u-5,v+6)),PALE,WOOD)
    d.line((u-1,v+3,u+5,v+2,u+10,v-2,u+15,v),"#598794",2)
    d.polygon(((u+7,v+2),(u+10,v-1),(u+13,v+4)),fill="#8d935a")
    d.rectangle((u+2,v,u+4,v+2),fill="#c25649")


@interior("galar_wedgehurst_cottage3_room",18,14)
def bread(p):
    r=house(p,"烤饼师的家",9,RUBY,[(1,3),(7,2),(13,2)],"teak")
    r.appliance(2,3,4,"stove")
    r.wares(7,3,3,"berry")
    r.wares(11,3,2,"honey")
    r.mat((2,6,7,9),3,COIN)
    tea(r,3,7,4)
    r.wares(3,11,3,"rolls")
    r.plants((1,9),(10,6),(16,8),kind=1)
    r.cot(14,4)
    r.couch(12,9,3)
    r.paint(clock,178,25)
    r.read(4,11,"纸袋里还冒着热气。站台上卖的烤饼，就是从这里送过去的。")
    p.visitor(6,5,"烤饼师","pokefan_f","捏花边是我女儿教的，她说这样拿在手里不会掉渣。","up")
    p.visitor(7,8,"小帮手","lass","我想把饼干做得跟列车一样长。","left")


def brass(d,x,y):
    from .mercantile import dial
    u=x*16+8;v=y*16
    wood(d,u-13,v-16,u+13,v+13)
    dial(d,u,v-6,12)
    d.rectangle((u-9,v+7,u+9,v+11),INK)
    d.line((u-7,v+9,u+7,v+9),GOLD)


@interior("galar_motostoke_cottage_room",19,14)
def horology(p):
    r=house(p,"钟表匠的家",7,BAMBOO,[(1,2),(9,2),(13,3)])
    r.block(4,3,6,3)
    r.paint(brass,5,3)
    r.read(5,3,"主钟每天按车站校时。",galar_clock=True)
    r.mat((2,5,7,9),2,JADE)
    r.desk(2,7,4,0,service=False)
    r.paint(springs,3,7)
    r.read(3,7,"一排游丝，小得像头发。它们和工场里比人还高的轮子，用的是同一种合金。")
    r.library(1,3,3)
    r.library(7,3,3)
    r.cot(14,4)
    screen(r,13,7,3)
    r.couch(11,10,3)
    r.appliance(10,4,2,"work")
    r.plants((1,10),(11,7),(17,10))
    p.visitor(6,7,"钟表匠","old_man","城里那些大钟，都是从我手里这些小齿轮开始的。","left")


def springs(d,x,y):
    from .mercantile import wheel
    wheel(d,x*16+5,y*16,6,.1)
    wheel(d,x*16+16,y*16+2,4,.5)
    wheel(d,x*16+25,y*16-2,5,0)


def works_plate(d,x,y,shade):
    from .mercantile import disk
    a=x*16+8;v=y*16-4
    d.rounded_rectangle((a-21,v-27,a+21,v+17),4,"#6e7b84",INK,2)
    d.line((a-17,v-24,a+16,v-24),GOLD,2)
    d.rounded_rectangle((a-19,v-21,a+19,v+14),4,shade,INK)
    disk(d,a,v-5,13,PALE)
    d.rectangle((a-15,v+9,a+15,v+13),INK)
    for dx in (-16,16):
        for dy in (-17,7):disk(d,a+dx,v+dy,2,GOLD)


def pressure_line(d):
    for i in (2,3):
        v=i*16+4
        d.rectangle((3*16,v-4,22*16,v+5),WOOD,INK)
        d.line((3*16+2,v-2,22*16-2,v-2),GOLD,width=2)
        for x in range(4,22,2):
            u=x*16
            d.rectangle((u-3,v-7,u+3,v+7),"#8894a6",INK)
            d.line((u-1,v-4,u-1,v+3),PALE)
    for x in (2,21):
        u=x*16+8
        d.rectangle((u-9,30,u+9,102),"#926653",INK)
        d.rectangle((u-7,32,u+5,101),"#be8961")
        d.line((u-4,33,u-4,100),GOLD,width=2)
        for t in [48,72,86]:
            d.rectangle((u-12,t,u+12,t+5),"#8b99a1",INK)
            d.line((u-10,t+1,u+10,t+1),PALE)


def grate(d,x,y,end):
    u=16*x;v=y*16+1;z=end*16+15
    d.rectangle((u,v,z,v+29),"#536376",INK,2)
    for j in range(u+3,z-4,6):
        d.rectangle((j,v+4,j+3,v+25),INK)
        d.line((j+2,v+5,j+2,v+24),"#94acb1")
        d.line((j,v+15,j+3,v+15),"#78969d")
    for i in (v+2,v+26):
        for j in range(u+5,z-8,12):
            d.line((j,i+1,j+4,i-1),GOLD,2)
    for j in range(u+1,z-6,32):
        d.rectangle((j,v+4,j+3,v+25),"#8499ad",INK)
        d.point((j+1,v+6),PALE)
        d.point((j+1,v+23),PALE)


def flywheel(d,x,y):
    from .mercantile import disk
    u=x*16+8;v=y*16+8
    d.rounded_rectangle((u-32,v-28,u+32,v+20),4,"#354757",INK)
    d.rectangle((u-36,v+12,u+36,v+22),"#57697c",INK)
    for dx in [-26,26]:
        d.rectangle((u+dx-6,v-21,u+dx+6,v+12),"#81969d",INK)
        d.line((u+dx-2,v-19,u+dx-2,v+8),PALE,2)
        for j in (-15,0):d.rectangle((u+dx-8,v+j,u+dx+7,v+j+3),WOOD,INK)
    for radius,c in [(23,GOLD),(21,WOOD),(19,"#354757")]:disk(d,u,v-2,radius,c)


@interior("galar_motostoke_works_room",25,18)
def engine(p):
    r=house(p,"蒸汽工场",11,RUBY,[],"quay")
    r.block(1,3,23,4)
    r.block(1,5,3,6)
    r.block(20,5,22,6)
    r.paint(pressure_line)
    r.paint(clock,12*16+8,22)
    r.block(10,9,14,11)
    r.paint(flywheel,12,10)
    r.paint(grate,4,6,18)
    panels=[]
    for i,(x,c) in enumerate(zip((6,11,16),("#93483d","#407187","#60774b"))):
        r.block(x-1,5,x+1,5)
        r.paint(works_plate,x,5,c)
        panels.append([x,5])
        for a in range(x-1,x+2):
            r.read(a,5,"分流阀。",steam_valve=i)
    r.read(12,11,"蒸汽飞轮",steam_valve=-1)
    p.data["hoenn_art"]["steam_engine"]={"meters":panels,"wheel":[12,10]}
    r.desk(2,11,4,0,service=False)
    r.paint(springs,3,11)
    r.appliance(18,10,3,"work")
    r.read(19,10,"检修记录。让三支指针同时指向绿点。可以往相邻表输送一格，管道从最右边绕回左边。")
    r.wares(2,15,4,"stone")
    r.wares(16,15,4,"shards")
    r.library(22,12,2)
    p.visitor(7,10,"钳工","kindler","飞轮冷了，三根管道的压力失衡了。正对北墙的阀门，可以逐格调节。","right")
    p.visitor(17,12,"学徒","youngster","不论怎么调，三只表的读数加起来一定是六。","up")
    p.points((12,12),(6,6),(11,6),(16,6))


def coils(d,x,y,n):
    for i in range(n):
        u=(x+i)*16;v=y*16+8
        d.ellipse((u,v-8,u+15,v+4),"#90654c",INK)
        for dy in (0,-2,-4):
            d.ellipse((u+1,v-7+dy,u+14,v+1+dy),GOLD,WOOD)
            d.ellipse((u+5,v-5+dy,u+11,v-2+dy),WOOD)
    d.line((x*16+6,v-6,x*16+1,v-18),PALE,width=2)


def rigging(r,x,y,n):
    r.desk(x,y,n,kind=0,service=False)
    r.paint(coils,x,y,n)


def paned(d,a,b,width):
    for i in range(0,width,24):
        d.rectangle((a+i,b,a+i+2,b+35),INK)
        d.line((a+i+1,b+1,a+i+1,b+33),"#9cb1b0")
        d.line((a+i+3,b+9,a+i+11,b+1),INK,width=2)
        d.line((a+i+22,b+9,a+i+15,b+1),INK,width=2)
    d.rectangle((a,b+33,a+width-1,b+37),WOOD,INK)
    d.line((a+2,b+34,a+width-3,b+34),GOLD)
    d.rectangle((a,b,a+width-1,b+3),INK)
    d.line((a+2,b+1,a+width-2,b+1),PALE)


def panorama(kind,j):
    im=Image.new("RGBA",(144,38),"#86c8dc")
    d=ImageDraw.Draw(im)
    for x in (11,74,89,131):
        a=x+(0,1,2,1,0,-1,-2,-1)[j//2]
        d.rounded_rectangle((a-5,5,a+17,8),2,"#d5edd9")
    if kind=="tide":
        d.rectangle((0,16,143,32),"#3586ab")
        for y,c in ((15,"#bdede0"),(18,"#528ea6"),(23,"#49abbb"),(27,"#53bbc6")):
            d.rectangle((0,y,143,y+2),c)
        for i in range(18):
            u=(i*18+i*i*5+2*j) % 32 + i%5*28
            v=20+i*7%12
            d.line((u,v,u+5,v),"#a7e2e2")
        for x in (29,104):
            a=x+(0,1,2,1,0,-1,-2,-1)[j//2]
            v=23-x%3+(j//5)%2
            d.polygon(((a-7,v-2),(a+7,v-2),(a+4,v+1),(a-4,v+1)),"#9e4c49",INK)
            d.polygon(((a,v-13),(a+5,v-4),(a,v-4)),PALE,WOOD)
            d.line((a,v-14,a,v-2),INK)
    else:
        for i in range(18):
            u=i*9-7
            t=9+((i*i+2*i)%11)
            d.rectangle((u,t,u+12,34),"#596d88",INK)
            d.line((u,t,u+10,t),"#f0b681")
            for k in range(t+3,30,5):
                c=PALE if (i*4+j+k)%16<8 else "#91b6c0"
                d.rectangle((u+3,k,u+5,k+1),c)
        d.rectangle((0,25,143,35),"#6a959e")
        d.line((0,30,143,30),INK,width=2)
        for n in range(5):
            x=n*40+(j*5)//2-40
            d.rounded_rectangle((x,23,x+36,29),3,"#d97765",INK)
            for z in range(4):d.rectangle((x+4+z*8,25,x+7+z*8,26),PALE)
    paned(d,0,0,144)
    return im


def bay(r,x,kind):
    p=r.p
    frames=[]
    for j in range(16):
        key=f"res://assets/street_layers/rooms/{kind}_view{j}.png"
        p.sheets[key]=panorama(kind,j)
        frames.append(key)
    effect(p,frames,x+4,3,[72,48],0)
    r.block(x,3,x+8,3)
    for i in range(9):
        r.read(x+i,3,"几只小船正在收帆，甲板上已经堆满鱼筐。" if kind=="tide" else "沿着高架桥向右看，列车一闪就钻进了楼群。")


@interior("galar_hulbury_cottage_room",17,14)
def fishing(p):
    r=house(p,"钓手之家",7,DENIM,[(1,3),(7,2),(11,4)],"plank")
    r.appliance(2,3,4,"tank")
    r.read(3,3,"几根水草随着气泡摇摆。缸里有一条特别爱追着手指游的小鱼。")
    r.wares(6,3,2,"herbs")
    r.cot(13,4)
    r.mat((2,5,6,9),3,JADE)
    r.desk(2,8,3,0,service=False)
    r.paint(coils,2,8,2)
    rigging(r,11,8,3)
    r.library(11,11,4)
    r.plants((1,3),(9,3),(15,9))
    p.visitor(4,6,"钓手","fisherman","周末我带孙女到堤岸上学打结。她已经比我编得快了。","up")


@interior("galar_hulbury_cottage3_room",19,13)
def knots(p):
    r=house(p,"缆绳作坊",5,JADE,[(1,2),(5,3),(11,3)],"teak")
    r.desk(2,4,4,0,service=False)
    r.paint(coils,2,4,3)
    r.read(3,4,"两根绳子编成一根。越往两头拉，绳结就锁得越紧。")
    r.mat((10,5,16,9),1,DENIM)
    rigging(r,12,6,4)
    r.wares(10,3,3,"seals")
    r.cot(15,3)
    r.couch(9,10,3)
    r.plants((1,3),(1,8),(8,6),(17,9),kind=1)
    p.visitor(14,7,"扎绳的姑娘","lass","灯塔的海图借我描过一次。等我再长高些，就去船上值班。","up")
    p.visitor(4,6,"水手","sailor","退潮以后，粗的那几捆得送给船长。","up")


def lens(r,x,y):
    from math import pi,cos
    p=r.p
    r.block(x-1,y,x+1,y)
    frames=[]
    for i in range(16):
        im=Image.new("RGBA",(48,48))
        d=ImageDraw.Draw(im)
        d.ellipse((2,31,45,46),"#465d78",INK)
        d.rectangle((4,13,43,39),"#6198a6",INK)
        for j in range(3):
            u=10+11*j
            d.line((u,14,u,36),"#bfe5ce",3)
        dx=round(13*cos(i*pi/8))
        d.ellipse((14+dx//2,14,33+dx//2,35),"#ffd456",WOOD)
        d.ellipse((19+dx//2,17,28+dx//2,32),"#fffee2")
        for u in (5,17,30,42):d.line((u,11,u,39),INK,2)
        for v in (12,35):
            d.rectangle((3,v,44,v+4),WOOD,INK)
            d.line((5,v+1,42,v+1),GOLD)
        d.polygon(((2,13),(6,7),(18,3),(28,3),(41,7),(45,13)),"#cd6055",INK)
        d.line((7,8,18,4,28,4),PALE)
        key=f"res://assets/street_layers/rooms/tide_lens{i}.png"
        p.sheets[key]=im
        frames.append(key)
    effect(p,frames,x,y,[24,48],0)
    r.read(x,y,"灯塔的备用透镜缓缓旋转。屋外的灯也用同一个节拍转动。")


@interior("galar_hulbury_lighthouse_room",23,16)
def watch(p):
    r=house(p,"灯塔值班室",10,DENIM,[(2,2),(17,3)],"limestone")
    bay(r,6,"tide")
    r.mat((8,6,14,10),0,COIN)
    lens(r,11,8)
    r.desk(2,7,4,0,service=False)
    r.paint(draft,3,7)
    r.read(3,7,"值班日志。沿栈桥向南能到第二矿山，往东走是防波堤尽头。")
    r.wares(1,3,4,"crystals")
    r.library(17,3,5)
    r.appliance(17,7,3,"chart")
    chart(r,18,11)
    r.couch(3,11,4)
    r.plants((1,9),(5,3),(16,4),(16,13),(21,10))
    p.visitor(6,7,"灯塔值班员","navigator","窗外是进港航道。看见帆影，就知道今天的海市又要热闹了。","left")
    p.visitor(14,9,"实习水手","sailor","先在这盏小灯上学会换镜片，才有机会上塔顶。","left")


@interior("galar_wyndon_terrace_room",21,16)
def terrace(p):
    r=house(p,"观景公寓",7,PEARL,[(2,2),(16,3)],"teak")
    bay(r,5,"skyline")
    r.mat((3,6,9,10),2,DENIM)
    tea(r,5,8,4)
    r.library(1,3,3)
    r.couch(5,10,4)
    r.cot(16,4)
    r.appliance(11,7,3,"gallery")
    screen(r,15,8,4)
    trophy_shelf(r,13,12,3)
    r.read(14,12,"折纸奖杯一字排开。每一个上面都画了一张笑脸。")
    r.plants((1,8),(11,12),(18,12),kind=2)
    p.visitor(5,5,"观赛的奶奶","old_woman","隔着好几条街都能听见看台欢呼，球迷比电视里的解说快半拍。","up")
    p.visitor(9,8,"纸艺男孩","schoolkid","下回一起折只纸飞机吧！","left")


def frame(d,x,y,kind):
    # Tripod with a study in pigment, a charcoal rubbing or a musical score.
    u=x*16+8;v=y*16+12
    for a in (-13,0,13):
        d.line((u+a,v,u,v-29),INK,4)
        d.line((u+a,v-1,u,v-28),"#ca8d54",2)
    wood(d,u-15,v-28,u+15,v-8)
    d.rectangle((u-13,v-26,u+13,v-11),PALE,INK)
    if kind=="ruin":
        d.rectangle((u-12,v-25,u+12,v-12),"#897469")
        for j in range(5):
            a=u-9+4*j
            d.line((a,v-14,a,v-18,a-2,v-16,a+1,v-21,a+2,v-17),PALE)
    if kind=="music":
        for i in range(4):d.line((u-11,v-23+3*i,u+11,v-23+3*i),WOOD)
        for i in (-7,-4,1,6,9):
            b=v-14-abs(i)%6
            d.rectangle((u+i-2,b,u+i,b+1),INK)
            d.line((u+i,b,u+i,b-4),INK)
    if kind=="painting":
        d.rectangle((u-12,v-25,u+12,v-15),"#7db5cd")
        d.polygon(((u-12,v-13),(u-4,v-22),(u,v-15),(u+6,v-19),(u+12,v-13)),"#588865")
        d.ellipse((u+3,v-23,u+6,v-20),GOLD)
    d.line((u-17,v-8,u+17,v-8),GOLD,2)


def easel(r,x,y,kind,line):
    r.block(x-1,y,x+1,y)
    r.paint(frame,x,y,kind)
    r.read(x,y,line)


@interior("galar_hammerlocke_cottage_room",20,14)
def apprentice(p):
    r=house(p,"绘师画室",7,DENIM,[(4,2),(8,2),(14,4)],"teak")
    r.mat((3,4,7,8),0,JADE)
    easel(r,5,5,"painting","窗下的写生本上，城墙拱门的倒影刚好连成一个圆。")
    r.library(1,3,3)
    r.wares(7,3,4,"seals")
    r.couch(3,9,3)
    r.cot(16,4)
    screen(r,14,7,4)
    r.wares(13,11,3,"blooms")
    r.plants((1,6),(10,8),(12,3),(18,11),kind=2)
    p.visitor(7,6,"画家","beauty","站在拱门前，看天色慢慢染上水面。这样调出来的蓝色才对。","left")


@interior("galar_hammerlocke_cottage3_room",18,14)
def bindery(p):
    r=house(p,"装帧匠的家",5,COIN,[(1,2),(5,2),(12,3)])
    r.library(1,3,5)
    r.library(8,3,4)
    r.library(14,8,3)
    r.cot(14,4)
    r.desk(2,7,4,2,service=False)
    r.paint(draft,3,7)
    r.read(3,7,"古书修补到一半。褪了色的墨线，和城堡里那块壁画的轮廓很像。")
    r.couch(9,8,3)
    r.plants((1,10),(8,6),(12,10))
    bundle(r,14,11,["#c66475","#5590bd"])
    p.visitor(4,6,"装帧匠","gentleman","别拉书脊，手指轻轻一推，旧书自己就出来了。")
    p.visitor(10,6,"读书的女孩","lass","一本画册借回了家，里面还夹着张溯传镇的车票。","left")


def relics(d,x,y):
    from math import sin,cos
    for i in range(3):
        u=x*16+8+i*16;v=y*16
        d.rounded_rectangle((u-7,v-7,u+7,v+6),3,"#a97557",INK)
        for j in range(45):
            a=j*.23;r=j*.115
            d.point((u+int(cos(a)*r),v+int(sin(a)*r)),PALE)


@interior("galar_stow_cottage_room",18,14)
def stones(p):
    r=house(p,"化石标本室",7,BAMBOO,[(1,3),(7,2),(11,3)],"limestone")
    r.mat((2,5,6,9),3,COIN)
    r.desk(3,7,3,1,service=False)
    r.paint(relics,3,7)
    r.read(4,7,"石块里有螺旋形的印痕。背面的编号和书架上的野外记录一一对应。")
    r.library(1,3,4)
    r.wares(6,3,4,"stone")
    r.desk(11,5,4,0,service=False)
    r.paint(microscope,13,5)
    r.read(13,5,"这片样本很薄。透过光能看见几层颜色各异的粉砂。")
    r.cot(14,9)
    r.couch(1,11,3)
    r.plants((11,10),(16,4),(7,8))
    p.visitor(10,6,"标本管理员","ruin_maniac","走6号道路时留意脚边，灰白的石头里偶尔夹着贝壳印。","right")


@interior("galar_stow_cottage2_room",19,14)
def pigment(p):
    r=house(p,"壁画拓印室",8,RUBY,[(2,3),(8,2),(14,2)],"plank")
    r.mat((3,4,9,8),0,COIN)
    from .moorland import threads
    r.paint(threads,104,110,"scroll")
    easel(r,4,5,"ruin","薄纸上印着石刻的线条。转个角度，才看得清叠在一起的两道花纹。")
    r.wares(10,3,4,"stone")
    r.library(1,3,3)
    r.wares(2,10,3,"shards")
    r.cot(15,4)
    r.couch(8,8,3)
    screen(r,13,7,4)
    tea(r,13,10,3)
    r.plants((1,9),(8,3),(17,11),kind=1)
    p.visitor(6,5,"拓印学徒","camper","先铺纸，再用软刷一点点按进去。用力太猛，纸就破了。","left")


def glow(r,x,y,rose=False):
    p=r.p
    r.block(x,y,x,y)
    frames=[]
    for j in range(12):
        im=Image.new("RGBA",(25,37))
        d=ImageDraw.Draw(im)
        level=min(j,12-j)
        c=("#ab5184","#cb659b","#d781ad","#df99bd","#f6b6c1","#ffcfcc","#fff2d3") if rose else (
            "#41658e","#487fa5","#5895b9","#76b8c4","#81d2da","#9fe4e8","#d0ffe2")
        d.ellipse((5,28,19,34),INK)
        d.polygon(((7,32),(9,14),(15,14),(17,32)),c[1],INK)
        d.line((11,16,10,29),c[level])
        d.ellipse((1,7,23,22),c[3],INK)
        d.pieslice((1,4,23,26),180,360,c[level],INK)
        for u,v in ((5,11),(10,8),(15,12)):
            d.ellipse((u,v,u+2,v+2),PALE)
        for i in range(3):
            u=3+i*9;v=(i*15+10-j*2)%24
            d.point((u,v),PALE)
        key=f"res://assets/street_layers/rooms/spore{int(rose)}_{j}.png"
        p.sheets[key]=im
        frames.append(key)
    effect(p,frames,x,y,[12,35],(3*x+y)%12)


@interior("galar_ballonlea_cottage_room",17,14)
def spores(p):
    r=house(p,"菌灯工坊",6,PLUM,[(5,3),(12,2)],"teak")
    r.mat((3,6,8,9),2,JADE)
    r.desk(3,7,4,2,service=False)
    r.paint(specimens,4,7,3)
    r.read(5,7,"记录表上的两种光，一种偏蓝，另一种泛着淡淡的粉色。两列数字交替升降。")
    r.cot(13,4)
    r.wares(4,3,3,"herbs")
    r.appliance(9,3,3,"work")
    glow(r,2,3)
    glow(r,8,3,True)
    glow(r,10,9)
    glow(r,15,9,True)
    r.couch(11,10,3)
    r.plants((1,9),(12,6),kind=2)
    p.visitor(7,7,"菌灯匠","scientist","等眼睛适应光线，仔细看菌盖边缘，能见到细细的亮点扬起来。","left")


def folding_stage(d):
    u=192;v=112
    d.rectangle((u+1,v-15,u+62,v+10),fill="#774366",outline=INK)
    for j in range(9):
        x=u+3+7*j
        d.line((x,v-13,x,v+7),fill="#92528b",width=4)
        d.line((x+1,v-11,x+1,v+6),fill="#d98fb2")
        d.polygon(((x-2,v-14),(x+5,v-14),(x+2,v-9)),fill="#b96a93",outline=INK)
    for x in (u+1,u+61):
        d.rectangle((x-1,v-17,x+2,v+13),fill=WOOD,outline=INK)
        d.ellipse((x-2,v-20,x+3,v-15),fill=GOLD,outline=WOOD)
    d.line((u+4,v+7,u+59,v+7),GOLD,2)
    # Gold treble-like emblem over a single central seam.
    x=u+31
    d.ellipse((x-5,v-6,x+4,v+2),outline=GOLD,width=2)
    d.line((x+1,v-10,x-1,v+5),PALE,2)
    d.ellipse((x-3,v+3,x,v+5),fill=PALE)


@interior("galar_ballonlea_cottage2_room",18,14)
def aria(p):
    r=house(p,"排练小屋",7,PLUM,[(2,2),(7,3),(13,3)],"plank")
    r.mat((2,4,9,8),1,PEARL)
    easel(r,5,5,"music","薄纸边上记着换气的位置，长长的一笔一直拖到了页脚。")
    r.couch(3,9,4)
    r.couch(12,10,3)
    r.wares(4,3,3,"blooms")
    glow(r,2,4,True)
    glow(r,9,4)
    r.cot(14,4)
    r.block(12,7,15,7)
    r.paint(folding_stage)
    r.read(13,7,"小舞台的帷幕用绳子收好了。等最后一盏菌灯变暗，大家就一起出场。")
    r.library(10,3,3)
    p.visitor(8,6,"合唱团员","lass","要是忘了下一句，我就看看灯。它暗下去的时候刚好换气。","left")
    p.visitor(11,9,"排练老师","old_woman","放松点，把肩膀放下来。","left")


@interior("galar_ballonlea_cottage3_room",18,13)
def herbs(p):
    r=house(p,"香草人家",8,JADE,[(2,2),(6,3),(11,3)],"teak")
    r.appliance(9,3,3,"stove")
    r.wares(3,3,4,"herbs")
    r.mat((2,5,7,8),3,PLUM)
    tea(r,3,6,4)
    r.wares(12,9,3,"blooms")
    r.cot(13,4)
    r.plants((1,5),(2,9),(11,6),(16,5),kind=1)
    glow(r,8,3,True)
    glow(r,16,9)
    r.read(5,6,"淡绿色的茶，杯沿还能闻到一点薄荷香。")
    p.visitor(4,7,"制茶人","aroma_lady","木桥旁的香草怕光。灯暗下来的时候采，叶子更嫩。","up")


def chimney(d,x,y):
    a=x*16+8;v=y*16
    for row in range(6):
        t=v-28+row*7
        for j in range(5):
            u=a-25+j*10
            d.rectangle((u,t,u+9,t+6),("#976055","#b5755e","#8c5352")[(row+j)%3],INK)
            d.line((u+1,t+1,u+6,t+1),"#d5946e")
    d.rounded_rectangle((a-15,v-14,a+14,v+8),6,INK)
    wood(d,a-28,v-22,a+27,v-17)
    d.rectangle((a-24,v+9,a+23,v+13),WOOD,INK)
    for u in [a-20,a+15]:
        d.rounded_rectangle((u,v-33,u+6,v-23),2,"#729599",INK)
        d.line((u+2,v-31,u+2,v-27),PALE)


def warm(r,x):
    from .bungalows import uri
    r.block(x-1,3,x+1,3)
    r.paint(chimney,x,3)
    effect(r.p,[uri(f"beacon_{j}") for j in range(6)],x,3,[9,30],0)
    r.read(x,3,"木柴发出轻微的噼啪声，积在鞋边的薄雪慢慢融化了。",
           bridge_seat=True,seat_prompt="和伙伴在壁炉旁暖一暖吗？")


@interior("galar_circhester_cottage_room",19,14)
def boots(p):
    r=house(p,"雪靴匠的家",8,RUBY,[(1,2),(8,3),(13,2)],"teak")
    warm(r,5)
    r.mat((3,5,8,8),2,COIN)
    r.couch(4,8,4)
    r.library(12,3,4)
    r.cot(14,5)
    r.plants((1,5),(9,3),(12,10),kind=2)
    r.desk(2,11,3,0,service=False)
    r.paint(springs,2,11)
    r.read(3,11,"靴底的金属扣换了新的。旧扣子攒在小盒里，等着送去工场回炉。")
    bundle(r,14,9,["#c87659","#896289","#6791b8"])
    p.visitor(5,10,"雪靴匠","hiker","走了雪路再进来，先在火边烤干鞋底。伙伴也能歇会儿。","left")


@interior("crown_freezington_mayor",21,15)
def mayor(p):
    r=house(p,None,8,BAMBOO,[(2,2),(7,3),(16,3)],"teak")
    warm(r,13)
    r.mat((3,3,10,6),1,RUBY)
    # Beside the table the carving is a removable story actor. Its
    # position becomes walkable once the carving returns to the statue.
    r.desk(6,3,2,0,service=False)
    r.paint(draft,6,3)
    r.read(6,3,"一幅褪了色的画。广场上的雕像头顶还戴着一块木雕。",expedition="carving")
    r.library(1,3,3)
    r.library(1,7,4)
    r.mat((12,7,15,9),0,COIN)
    r.couch(12,7,4)
    r.desk(13,9,2,1,service=False)
    r.cot(17,4)
    r.plants((1,11),(11,5),(17,11),kind=2)
    textile(r,3,10)
    r.read(4,11,"织带机上绷着细线。旧书里画着白色花瓣和一束鬃毛。",expedition="reins")
    r.wares(13,11,3,"blooms")
    p.points((5,4),(8,4))


@interior("crown_freezington_peony",23,16)
def peony(p):
    r=house(p,None,9,DENIM,[(6,2),(13,2),(19,2)],"plank")
    warm(r,10)
    r.mat((3,3,8,8),3,COIN)
    r.library(1,3,3)
    r.appliance(1,8,3,"chart")
    r.desk(5,6,3,0,service=False)
    r.paint(draft,6,6)
    r.read(6,6,"三张调查笔记。",expedition="reports")
    r.cot(16,4)
    r.cot(19,4)
    screen(r,16,7,5)
    r.wares(12,7,3,"stone")
    r.wares(18,10,3,"crystals")
    chart(r,14,3)
    r.mat((3,9,6,12),0,DENIM)
    r.desk(4,10,2,0,service=False)
    r.couch(3,12,4)
    r.plants((7,3),(1,11),(13,12),(21,13))
    r.mat((14,9,17,13),1)
    r.pc(15,10)
    p.points((5,4),(6,7),(15,11))
