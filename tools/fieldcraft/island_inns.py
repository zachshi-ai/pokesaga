"""Roadside inns, a waterfront hotel and local businesses.
Movable characters use a free floor spot beside the furniture that motivates them.
"""
from .island import island
from .ohana import House,cartons,tanks,donuts,seaside
from .shops import PEARL,BAMBOO,DENIM,JADE,COIN,PLUM,RUBY
from .habitation import INK,WOOD,PALE,GOLD,clock
from .clinics import shelf
from .domestic import stock
from .island_care import drinks


def keys(d,x,y,stop):
    # Road number on the wooden key rack.
    a,b=16*x+8,16*y+5
    d.rectangle((a-13,b-9,a+13,b+8),fill="#755048",outline=INK)
    d.rectangle((a-11,b-7,a+11,b+6),fill="#f2daa2",outline=WOOD)
    for i,glyph in enumerate(stop):
        u=a-(5 if len(stop)>1 else 1)+i*8
        digit={"1":("010","110","010","010","111"),"2":("111","001","111","100","111"),
               "3":("111","001","111","001","111"),"8":("111","101","111","101","111")}[glyph]
        for j,row in enumerate(digit):
            for k,v in enumerate(row):
                if v=="1":d.rectangle((u+2*k-1,b+2*j-5,u+2*k,b+2*j-4),fill="#7a363f")
    for i in (-8,1,9):
        d.ellipse((a+i-2,b+8,a+i+1,b+11),fill=GOLD,outline=INK)
        d.line((a+i-1,b+11,a+i-1,b+15,a+i+1,b+15),fill=WOOD,width=2)


def rest_desk(p,r,x,y,phrase,person="旅馆老板"):
    r.desk(x-2,y+1,5,kind=1)
    if p.id.startswith("alola_motel_"):r.paint(keys,x+2 if x<10 else x-1,1,p.id.split("_")[-1])
    p.visitor(x,y,person,"clerk",phrase)
    p.npcs[-1].update(heal=True,lodging=True)
    p.points((x,y+2))


def wallcase(r,x,y,w,goods):
    r.block(x,y,x+w-1,y)
    r.paint(stock,x,y,w,goods)


def cargo(r,x,y,w):
    r.block(x,y,x+w-1,y)
    r.paint(cartons,x,y,w)


def partition(d,x,y,w,theme):
    a=x*16
    b=y*16
    for i in range(w):
        u=a+16*i
        d.rectangle((u+1,b,u+14,b+13),fill=theme[2],outline=INK)
        for j in (3,7,11):
            d.line((u+j,b+2,u+j,b+11),fill=theme[3],width=2)
        d.line((u,b+4,u+15,b+4),fill=GOLD)
        for dx in (0,15):
            d.line((u+dx,b-1,u+dx,b+14),fill=WOOD)
            d.point((u+dx,b-1),GOLD)


def privacy(r,x,y,w):
    r.block(x,y,x+w-1,y)
    r.paint(partition,x,y,w,r.theme)


def inn(p,theme,floor,stop):
    r=House(p,(1,3,21,15),theme,[(3,2),(10,3),(18,2)],floor=floor)
    r.exit(stop,11,15)
    r.paint(clock,138,30)
    r.mat((10,10,12,14),1)
    r.plants((1,3),(21,3),(1,14),(21,14),(9,14),(13,14),kind=2)
    return r


@island("motel_2")
def shrubs(p):
    r=inn(p,JADE,"plank","2")
    r.mat((13,8,19,12),2,PEARL)
    r.cot(2,5)
    r.cot(2,10)
    privacy(r,1,8,5)
    r.appliance(4,5,1,'drawers')
    r.appliance(4,10,1,'drawers')
    r.appliance(2,3,5,"drawers")
    r.appliance(10,3,3,"tv")
    r.library(15,3,5)
    r.plants((7,5),(7,10),(20,9),kind=0)
    rest_desk(p,r,17,5,"路上淋了雨吗？床单已经晒干了。")
    r.couch(14,9,4)
    r.desk(15,11,2,kind=0,service=False)
    r.paint(drinks,15,11,2)
    r.read(16,11,"茶杯旁摊着一张二号道路的地图。有人在路边的树丛画了好几个小圈。")
    wallcase(r,3,14,4,"blooms")
    p.roster((12,8),side=[(14,11),(17,11),(7,8)])


@island("motel_8")
def coral(p):
    r=inn(p,DENIM,"teak","8")
    r.mat((3,8,9,12),3)
    r.cot(18,5)
    r.cot(18,10)
    privacy(r,17,8,5)
    r.appliance(17,5,1,'drawers')
    r.appliance(17,10,1,'drawers')
    r.appliance(16,3,5,"drawers")
    r.block(2,3,6,3)
    r.paint(tanks,2,3,5)
    r.appliance(10,3,3,"gallery")
    r.plants((8,3),(15,5),(15,10),(2,12),kind=2)
    rest_desk(p,r,5,5,"海风吹得人直犯困。给你留了窗边的铺位。")
    r.desk(5,10,3,kind=3,service=False)
    r.couch(5,8,3)
    r.read(6,10,"桌上的笔记翻到写着「目击地点」的一页。页脚压着一枚小小的贝壳。")
    cargo(r,17,14,3)
    p.roster((12,7),side=[(8,10),(4,10),(9,8),(6,12),(8,12),(13,5)])


@island("motel_13")
def sand(p):
    r=inn(p,COIN,"limestone","13")
    r.mat((2,9,8,13),1,BAMBOO)
    r.mat((14,8,19,12),2,JADE)
    r.cot(3,5)
    r.appliance(5,5,1,'drawers')
    privacy(r,3,8,4)
    r.library(2,3,5)
    r.appliance(10,3,3,"tv")
    r.appliance(15,3,5,"drawers")
    rest_desk(p,r,17,5,"先把鞋里的沙倒出来吧。小睡一会儿再出发。")
    r.desk(15,10,3,kind=3,service=False)
    r.couch(4,12,3)
    wallcase(r,4,9,3,"stone")
    r.read(5,9,"摆在窗边的砂岩一块比一块薄，最薄的那块已经能透光了。")
    r.plants((2,8),(7,5),(20,9),kind=1)
    cargo(r,16,14,3)
    p.roster((12,8),side=[(14,10),(16,9),(18,10)])
    p.positions.update(side7=(6,11),side8=(7,11))


@island("tide_song")
def hotel(p):
    r=House(p,(1,3,21,15),PLUM,[(3,3),(10,2),(16,4)],floor="promenade")
    r.exit("heahea",11,15)
    r.mat((10,6,12,14),1,RUBY)
    r.mat((2,8,8,13),2,PLUM)
    r.mat((14,9,20,13),0,PEARL)
    r.paint(clock,216,31)
    r.block(2,3,7,4)
    r.paint(seaside,2,2,6)
    r.library(14,3,6)
    r.appliance(10,3,3,"gallery")
    rest_desk(p,r,17,5,"海景房刚打扫好。从露台能听见潮声。","客房部")
    for x in (4,16):
        r.couch(x,9,3)
        r.desk(x,12,3,kind=0,service=False)
        r.paint(drinks,x,12,1)
        r.read(x+1,12,"今晚的舞会从一支慢曲开始。舞池在大厅西边，留意地毯的边线。" if x==4 else
               "桌上有一张泛黄的合照。两位年轻人手挽着手，背后就是听涛酒店。")
    r.plants((1,3),(8,4),(21,3),(1,9),(20,9),(2,14),(9,14),(13,14),(20,14),kind=2)
    p.roster((12,8),side=[(5,6),(7,6),(19,11),(3,6)])
    p.points((17,13),(5,13))
    p.positions.update(side7=(8,10),side8=(15,11),side9=(17,11))


def dine(r,x,y):
    r.mat((x-1,y-1,x+3,y+3),0)
    r.couch(x,y,3)
    r.desk(x,y+2,3,kind=0,service=False)
    r.paint(drinks,x,y+2,1)
    r.paint(donuts,x+1,y+2,1)


def server(p,r,x,y,coast=False):
    r.desk(x-2,y+1,5,kind=1)
    if p.id.startswith("alola_motel_"):r.paint(keys,x+2 if x<10 else x-1,1,p.id.split("_")[-1])
    r.paint(donuts,x-2,y+1,2)
    r.paint(drinks,x+1,y+1,2)
    p.visitor(x,y,"水上餐厅店员" if coast else "牧场餐厅店员","woman","喝点什么？")
    menu=[("美味之水",200),("劲爽汽水",300),("柠檬汁",350) if coast else ("哞哞鲜奶",500)]
    p.npcs[-1].update(shop=True,stallholder=True,counter_goods=[
        dict(name=nm,price=price,category="heal") for nm,price in menu])
    p.points((x,y+2))


@island("paniola_salon")
def pantry(p):
    r=inn(p,BAMBOO,"teak","paniola")
    r.appliance(16,3,4,"stove")
    r.appliance(10,3,3,"gallery")
    wallcase(r,2,3,5,"honey")
    p.object("barrel",(3,6))
    p.people((6,6,"left"))
    server(p,r,16,5)
    for x in (4,16):dine(r,x,10)
    r.plants((2,8),(8,10),(14,10),(20,8),kind=1)
    r.read(4,3,"蜂蜜罐上的纸条写着，滴一小勺在刚温好的鲜奶里。")
    p.visitor(14,4,"厨师","man","赶牛的人天还没亮就上路，第一炉面包得跟他们一起出发。","right")
    p.roster((12,8))


@island("seafolk_restaurant")
def galley(p):
    r=inn(p,DENIM,"plank","seafolk")
    r.appliance(2,3,5,"stove")
    r.appliance(10,3,3,"chart")
    r.block(15,3,20,3)
    r.paint(tanks,15,3,6)
    server(p,r,5,5,True)
    dine(r,5,10)
    dine(r,16,5)
    dine(r,16,11)
    r.plants((2,11),(8,6),(14,4),(20,6),(14,13),kind=0)
    r.read(17,3,"水槽旁的牌子写着「浅海观察日记」。今天的记录是小鱼第一次离开了石缝。")
    p.visitor(8,5,"船长","sailor","我在海上待得太久，连吃饭都爱听船底的水声。","left")
    p.roster((12,8),side=[(15,7),(15,12)])


@island("thrifty_mart")
def store(p):
    # Maintain separate checkout lines for everyday shopping and the quest.
    r=House(p,(1,3,26,15),JADE,[(3,3),(12,4),(21,3)],floor="promenade")
    r.exit("royal",14,15)
    r.mat((13,7,15,14),1)
    r.mat((18,8,24,11),0,COIN)
    for x in (2,8,14,20):
        r.block(x,3,x+4,3)
        r.paint(shelf,x,3,5,p.salt+x)
    for y,foods in [(7,("berry","honey")),(11,("herbs","rolls"))]:
        for x,goods in zip((3,8),foods):
            wallcase(r,x,y,4,goods)
    for x,text in [(4,"蓝筐放当天的果子，红筐留给熬果酱的师傅。"),
                   (9,"瓶盖上的小花是欧哈纳牧场的标记。")]:r.read(x,7,text)
    for x in (17,22):r.desk(x,7,4,kind=1)
    r.plants((1,6),(12,7),(1,12),(12,11),(26,6),(16,7),(16,14),(25,14))
    cargo(r,2,14,4)
    cargo(r,22,13,3)
    p.visitor(18,6,"收银员","clerk","需要补充旅行用品吗？")
    p.npcs[-1].update(shop=True,alola_shop=True)
    p.visitor(6,13,"理货员","man","这几箱饮料要赶在散场前摆好。","left")
    p.points((18,8),(23,8),(4,8),(9,8))
    p.roster((12,9),side=[(23,6),(22,10)])


@island("aether_house")
def shelter(p):
    r=House(p,(1,3,21,12),PEARL,[(2,3),(9,4),(16,4)],floor="plank")
    r.exit("15",11,12)
    r.mat((8,5,14,9),2)
    r.mat((10,10,12,11),0)
    r.mat((15,6,20,10),3,JADE)
    r.library(15,3,6)
    r.appliance(9,3,4,"gallery")
    r.appliance(2,3,4,"drawers")
    for x in (2,5):r.cot(x,5)
    r.couch(16,7,4)
    r.desk(17,9,2,kind=3,service=False)
    r.plants((1,3),(7,3),(14,3),(21,3),(1,11),(21,11),kind=2)
    wallcase(r,4,10,3,"rolls")
    r.read(5,10,"孩子们给每本绘本都折了一张不同颜色的书签。")
    r.read(18,9,"画纸上是一间屋子，窗户里挤着好几张笑脸。")
    p.points((18,10),(5,11))
    p.roster((11,6),guests=[(9,7),(13,7)],side=[(3,9)])
    p.stage(a_house="story down",a_kidnapped="story down",a_lillie_taken="story down,guest1 right,guest2 left",a_purple="story down")


def paints(d,x,y,w):
    # Brush jars and a snaking row of wet colour tests.
    for i,c in enumerate(["#ea6a67","#f3ae4a","#f9e06f","#8ec365","#45b9b0","#6d9adc","#ba87df"]):
        u=x*16+5+(w*16-11)*i//6
        v=y*16+6+i%2*2
        d.rectangle((u-2,v-13,u-1,v-3),INK)
        d.rectangle((u-3,v-16,u,v-13),c,INK)
        d.rounded_rectangle((u-4,v-7,u+3,v+1),2,c,INK)
        d.line((u-3,v-5,u+2,v-5),fill=PALE)
        d.ellipse((u-2,v+3,u+1,v+5),fill=c)


@island("mina_house")
def atelier(p):
    r=House(p,(1,3,21,12),PLUM,[(2,4),(9,3),(16,4)],floor="teak")
    r.exit("seafolk",11,12)
    r.mat((8,5,13,9),0,JADE)
    def pigments(d):
        a=176;b=120
        d.ellipse((a-22,b-17,a+22,b+17),fill="#efd895",outline=WOOD)
        d.ellipse((a+3,b-4,a+23,b+7),fill=JADE[1])
        for ox,oy,c in [(-4,-10,"#d75e55"),(5,-11,"#ec964d"),(-14,-4,"#a5457f"),
                        (7,11,"#f4ce5c"),(-4,10,"#47b07d"),(-13,6,"#528ad6")]:
            d.ellipse((a+ox-3,b+oy-3,a+ox+3,b+oy+3),fill=c,outline=WOOD)
            d.point((a+ox,b+oy-1),fill=PALE)
        d.line((a-6,b+6,a+19,b-17),fill=WOOD,width=4)
        d.line((a-6,b+5,a+17,b-17),fill="#d19452",width=2)
        d.polygon([(a+15,b-17),(a+26,b-23),(a+20,b-13)],fill="#ab504c",outline=INK)
    r.paint(pigments)
    r.mat((10,10,12,11),1)
    r.mat((2,5,6,8),0,PEARL)
    r.cot(18,5)
    r.library(15,3,2)
    r.appliance(17,3,4,"drawers")
    r.appliance(9,3,4,"gallery")
    r.appliance(3,3,3,"chart")
    r.desk(3,10,5,kind=0,service=False)
    r.paint(paints,3,10,5)
    p.object("easel",(4,7))
    r.plants((1,3),(7,3),(21,3),(1,11),(21,11),kind=1)
    r.couch(16,10,4)
    r.read(5,10,"七只颜料罐排成一列。画到最后一笔时，橙色里混进了一点紫。")
    r.read(10,3,"画里的海和窗外一模一样，只有那一片云变成了花瓣的形状。")
    p.roster((7,6),guests=[(10,6),(12,6)])
    p.stage(a_pink="story right",a_rainbow="guest1 down",a_fairy="guest2 left")


def trace(d,x,y):
    a=x*16+3
    b=y*16+4
    d.rounded_rectangle((a,b-18,a+43,b+5),2,fill="#788fa4",outline=INK)
    d.rectangle((a+3,b-16,a+40,b),fill="#24516a",outline=INK)
    for h,k in [(-4,"#81dcc6"),(-9,"#f4cb92")]:
        d.line([(a+i,b+h+j) for i,j in [(4,0),(8,0),(12,-4),(15,2),(20,-2),
                                       (23,1),(28,0),(30,-5),(35,1),(39,0)]],fill=k)
    for i in (6,10,14):
        d.rectangle((a+i,b+2,a+i+1,b+3),fill="#b5edee")


def observatory(p,lab):
    theme=DENIM if lab else JADE
    r=House(p,(1,3,21,15),theme,[(3,3),(17,3)],floor="quay")
    r.exit("heahea" if lab else "16",11,15)
    r.mat((8,3,14,9),3)
    from .island_halls import guide_line
    guide_line(p,[(4,7),(6,7),(8,5),(11,5),(14,5),(16,7),(18,7)],"#b6e4fc" if lab else "#ecf8a8")
    r.mat((10,12,12,14),1)
    r.appliance(2,3,5,"work")
    r.appliance(16,3,4,"chart")
    r.pc(20,3)
    r.library(2,13,5)
    r.couch(16,13,4)
    r.plants((1,3),(21,3),(1,14),(21,14),(9,14),(13,14),kind=0)
    r.desk(15,10,5,kind=2,service=False)
    r.desk(3,10,4,kind=1,service=False)
    from .research_floor import samples
    r.paint(samples,4,10,1 if lab else 0)
    if lab:r.paint(trace,16,10)
    else:r.paint(samples,16,10,0)
    p.object("capsule",(4,7),(18,7),depth=2)
    p.object("vortex" if lab else "reactor",(11,5),depth=2)
    r.read(17,10,"屏幕上的两条波形原本错开了半拍。裂缝出现的那一秒，它们重合了。" if lab else
           "记录员把今天的细胞数和收集地点抄在了同一栏里。复原机器在正中的圆台上。")
    r.read(4,10,"舱体密闭时，两边的指示灯会一起亮起来。" if lab else
           "操作手册贴着两枚标签，分别写着「合成」和「分离」。")
    p.points((17,11),(4,11),(20,4))
    return r


@island("dimensional_lab")
def burnet(p):
    observatory(p,True)
    p.visitor(6,6,"观测员","scientist","最近的波形图放在东边工作台，我们还在核对当时的时刻。","left")
    p.roster((11,7),guests=[(9,8),(13,7)])
    p.stage(a_burnet="story down,guest1 right,guest2 left")


@island("zygarde_lab")
def combine(p):
    observatory(p,False)
    p.roster((7,8),side=[(11,6),(13,8)])
    p.points((11,7))
