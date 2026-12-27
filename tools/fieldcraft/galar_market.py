"""Galar street stalls, working restaurants and daily battle cafés."""
from .country_rooms import house,screen,tea,warm,rigging,brass,springs,relics,easel,bay
from .galar_rooms import interior
from .galar_style import checkout
from .island_halls import portal,AMBER
from .habitation import wood,INK,WOOD,GOLD,PALE,clock
from .shops import RUBY,DENIM,COIN,PLUM,BAMBOO,JADE,PEARL


def counter(r,name,x,y,goods):
    p=r.p
    p.people((x,y-1))
    p.npcs[0].update(name=name,counter_title=p.data["name"].split("・")[-1],shelf=goods.split())
    assert p.npcs[0]["shop"] and len(p.npcs[0]["shelf"])==6
    checkout(r,x,y)


def tag(d,x,y):
    # A row of small price tags marks a shelf that can be used without
    # having to go back to the cashier.
    u=x*16;v=y*16
    d.rectangle((u+2,v+8,u+12,v+13),PALE,INK)
    d.line((u+4,v+10,u+6,v+10),"#cf423c")
    d.line((u+8,v+10,u+10,v+10),WOOD)
    d.point((u+4,v+11),GOLD)


def labels(r,x,y,n=3):
    for a in range(x,x+n):
        r.read(a,y,"价签",galar_shelf=True)
        r.paint(tag,a,y)
    r.p.points((x+n//2,y+1))


@interior("galar_motostoke_shutter_room",18,14)
def turner(p):
    r=house(p,"齿轮五金行",8,RUBY,[(6,2),(11,2)],"quay")
    counter(r,"五金匠",5,6,"金属膜 雷之石 火之石 讲究头带 强制锻炼器 先制之爪")
    r.block(1,3,3,3)
    r.paint(brass,2,3)
    r.sundries(4,3,4)
    r.appliance(10,3,3,"work")
    r.library(13,3,3)
    r.mat((3,7,7,8),2,COIN)
    r.wares(2,10,4,"shards")
    labels(r,2,10,4)
    r.desk(12,7,4,1,service=False)
    r.paint(springs,13,7)
    r.read(13,7,"曲柄和齿轮之间还留着一丝余量，受热膨胀也不会咬死。图纸上画的是街对面工场的大飞轮。")
    r.wares(13,10,3,"basalt")
    r.plants((1,7),(10,6),(11,10),(16,11),kind=1)
    p.visitor(12,8,"工场采购员","man","我来取一副齿轮。修好升降机，要先用空车上下跑一趟。","up")


def marquee(d,x,y,w,theme,lights=False):
    a=x*16;v=y*16;z=a+w*16
    d.rectangle((a,v-19,z-1,v+7),INK)
    for u in range(a,z,8):
        c=PALE if (u-a)//8%2 else theme[2]
        d.polygon(((u,v-19),(u+7,v-19),(u+7,v-8),(u,v-8)),c)
        d.rounded_rectangle((u,v-11,u+7,v-5),2,c,INK)
        d.line((u,v-10,u+7,v-10),c)
        if lights:d.ellipse((u+2,v-4,u+5,v),GOLD,WOOD)
    d.line((a,v-20,z-1,v-20),INK,2)
    d.line((a,v-18,z-1,v-18),theme[3])


def food_cart(r,x,y,w,stock):
    r.block(x,y,x+w-1,y)
    r.paint(marquee,x,y,w,r.theme,True)
    r.wares(x,y+1,w,stock)


@interior("galar_spikemuth_shutter_room",19,13)
def night(p):
    r=house(p,"夜市树果摊",6,PLUM,[(7,2),(10,3)],"brick")
    counter(r,"摊主",10,6,"文柚果 木子果 橙橙果 沙鳞果 枝荔果 龙火果")
    food_cart(r,2,3,4,"berry")
    food_cart(r,14,3,3,"herbs")
    r.wares(8,3,4,"honey")
    r.mat((8,7,13,8),2,PEARL)
    r.wares(2,8,3,"berry")
    labels(r,2,8)
    r.couch(14,8,3)
    tea(r,14,10)
    r.plants((1,10),(7,4),(13,4),(11,10))
    p.visitor(5,6,"进货的爷爷","old_man","关门前我还得给乐队送一篮橙橙果。等他们演完，树果正好熟透。","left")


def turntable(d,x,y,w):
    a=x*16;v=y*16
    wood(d,a,v+1,a+w*16-1,v+14)
    for i in range(w//2):
        u=a+16+32*i;b=v+4
        d.rectangle((u-15,b-9,u+14,b+7),"#748693",INK)
        d.ellipse((u-12,b-8,u+6,b+6),"#222438",INK)
        d.arc((u-9,b-6,u+3,b+4),107,219,"#797492")
        d.ellipse((u-6,b-3,u,b+1),("#ef7e46","#64c4b5")[i%2],INK)
        d.line((u+10,b-6,u+10,b,u+4,b+3),PALE,2)
        d.point((u+12,b+4),GOLD)


def sleeves(r,x,y,w,photo=False):
    def draw(d):
        v=y*16;u=x*16
        wood(d,u,v+1,u+w*16-1,v+14)
        for i in range(w):
            a=u+i*16
            c=("#dd6062","#52a989","#e9ab56","#798dcc","#e89d79","#c36599")[i%6]
            d.rectangle((a,v-12,a+15,v+4),PALE,INK)
            d.rectangle((a+2,v-10,a+13,v+1),c)
            if photo:
                d.ellipse((a+8,v-9,a+11,v-6),GOLD)
                d.polygon(((a+2,v+1),(a+5,v-6),(a+8,v-3),(a+10,v-5),(a+13,v+1)),INK)
            else:
                d.ellipse((a+3,v-9,a+12,v),INK)
                d.rectangle((a+7,v-6,a+8,v-3),GOLD)
            d.line((a+2,v+6,a+13,v+6),GOLD)
    r.block(x,y,x+w-1,y)
    r.paint(draw)


@interior("galar_spikemuth_shutter2_room",18,14)
def photo(p):
    r=house(p,"暗房照相馆",9,PEARL,[(2,2),(13,2)],"basalt")
    counter(r,"冲印师",11,6,"讲究眼镜 黑色眼镜 现形镜 洁净之符 升级数据 存储碟（一般）")
    r.appliance(8,3,4,"work")
    sleeves(r,12,3,4,True)
    r.read(13,3,"照片拍的是车站天桥，上一卷胶片里却只有三束车灯。")
    screen(r,2,4,4)
    r.mat((2,6,6,10),1,RUBY)
    easel(r,4,7,"painting","相纸浸在浅红的药水中，远处的雪山先显了出来。")
    r.gems(12,9,4,3)
    labels(r,12,9,4)
    r.couch(3,11,3)
    r.plants((7,4),(16,6),(1,9),(16,11))
    p.visitor(6,8,"摄影爱好者","lass","我一直以为尖钉镇只有暗巷，没想到出了东边的隧道，海面亮得刺眼。","left")


@interior("galar_spikemuth_shutter3_room",19,14)
def records(p):
    r=house(p,"黑胶小铺",7,JADE,[(5,2),(10,2)],"teak")
    counter(r,"唱片店主",5,6,"存储碟（电） 存储碟（恶） 存储碟（钢） 闪电卡带 火焰卡带 冰冻卡带")
    sleeves(r,2,3,6)
    r.appliance(10,3,3,"tv")
    sleeves(r,13,3,4)
    r.mat((10,5,16,9),3,PLUM)
    r.block(11,6,14,6)
    r.paint(turntable,11,6,4)
    r.read(12,6,"两台老唱机共用一只木音箱。封套上留着一排训练家签名。")
    r.couch(12,9,3)
    sleeves(r,2,9,4)
    labels(r,2,9,4)
    r.plants((2,6),(10,10),(16,9),(6,11))
    p.visitor(15,6,"音响师","rocker","听歌用的唱片和给宝可梦用的存储碟要分开放。已经有客人把它们拿反过一次了。","left")


def pottery(d,x,y,w):
    a=x*16;v=y*16
    wood(d,a,v+1,a+w*16-1,v+14)
    for i in range(w):
        u=a+i*16+8
        c=("#ba7052","#a4c5c1","#af7a95","#ead5a0")[i%4]
        t=v-12+i%3*2
        d.ellipse((u-6,t+4,u+6,v+7),c,INK)
        d.rectangle((u-4,t,u+4,t+6),c,INK)
        d.ellipse((u-5,t-1,u+5,t+2),INK,WOOD)
        d.line((u-4,t+8,u+4,t+8),GOLD,2)
        d.line((u-3,t+4,u-3,t+6),PALE)


@interior("galar_stow_bazaar_room",23,16)
def bazaar(p):
    r=house(p,"古物市场",10,COIN,[(6,2),(14,2)],"limestone")
    counter(r,"古物商",10,6,"破裂的茶壶 王者之证 龙之鳞片 日之石 月之石 安抚之铃")
    r.mat((8,7,13,10),3,BAMBOO)
    food_cart(r,2,3,4,"stone")
    food_cart(r,17,3,4,"crystals")
    r.gems(9,3,4,2)
    r.library(1,9,2)
    r.block(3,9,6,9)
    r.paint(pottery,3,9,4)
    labels(r,3,9,4)
    r.desk(16,8,4,1,service=False)
    r.paint(relics,16,8)
    r.read(17,8,"残缺的石片拼在一起，勉强认得出一条绕过山坡的大路。")
    easel(r,19,12,"ruin","拓片右下角印着一个小小的茶壶。")
    r.couch(4,12,3)
    r.plants((8,4),(13,4),(1,12),(15,12),kind=2)
    p.visitor(16,9,"化石收藏家","ruin_maniac","石头上的螺纹未必都是化石，有时也会是古人的花纹。","up")
    p.visitor(4,5,"淘货的婆婆","old_woman","小心茶壶上的裂纹。拿给来悲茶以前，先看看壶底有没有印记。","up")


def icebox(d,x,y,w):
    # A bed of ice and pairs of harbourside fish with the tails facing out.
    a=16*x;v=16*y
    wood(d,a,v+2,a+16*w-1,v+14)
    for i in range(w):
        u=a+i*16
        d.rectangle((u,v-5,u+15,v+8),"#53869c",INK)
        d.rectangle((u+1,v-4,u+14,v+6),"#a9e4df")
        for j in range(8):
            b=u+1+(j*5)%13;t=v-4+(j*7)%10
            d.rectangle((b,t,b+1,t+1),PALE)
        c=("#4c8aaa","#d66952","#8c74a7")[i%3]
        d.polygon(((u+9,v),(u+13,v-2),(u+13,v+4)),c,INK)
        d.ellipse((u+2,v-2,u+10,v+4),c,INK)
        d.line((u+4,v+2,u+8,v+2),PALE)
        d.point((u+4,v),INK)


@interior("galar_hulbury_fishmarket_room",24,16)
def fishmarket(p):
    r=house(p,"鱼市",9,DENIM,[(7,3),(13,3)],"quay")
    counter(r,"鱼市掌柜",11,7,"海潮薰香 水之石 冰之石 潮湿岩石 水滴石板 伽勒豆蔻手环")
    portal(p,"seafood",19,4,"up",AMBER,"steps")
    r.mat((17,5,21,6),1,JADE)
    r.mat((9,8,14,9),2)
    r.appliance(1,3,5,"tank")
    r.read(3,3,"水箱里长满了海草，几只小蟹躲在岩石下面。")
    r.block(8,3,14,3)
    r.paint(marquee,8,3,7,JADE,False)
    r.sundries(8,4,7)
    for x,y,w in [(3,7,4),(2,11,4),(16,10,5)]:
        r.block(x,y,x+w-1,y)
        r.paint(icebox,x,y,w)
    labels(r,16,10,5)
    r.read(4,7,"刚卸下来的鱼摆在碎冰上。筐沿印着防波亭的蓝色店标。")
    r.read(3,11,"今天最后一船货已经到港，下一船要等明早。")
    rigging(r,18,13,4)
    r.plants((7,4),(15,4),(16,6),(22,6),(1,8),(7,12),kind=1)
    p.visitor(20,7,"接待员","clerk","防波亭在楼上，顺着这条蓝绿色的毯子走就到了。","left")
    p.visitor(6,8,"摊贩","fisherman","清早得来挑货，等到渔船收网，冰柜里就只剩碎冰喽。","left")
    p.visitor(14,12,"搬运工","sailor","绳圈都晾在东墙下，木箱搬空才能回码头。","right")


def meal(d,x,y,sea,chairs):
    a=x*16;v=y*16
    wood(d,a,v-1,a+47,v+14)
    d.rectangle((a+1,v,a+46,v+8),"#9ecdd4" if sea else "#d78062")
    for u in [a+10,a+36]:
        d.ellipse((u-8,v-3,u+8,v+7),PALE,INK)
        if sea:
            d.polygon(((u+3,v+2),(u+6,v),(u+6,v+4)),"#6498ac",INK)
            d.ellipse((u-6,v-1,u+3,v+4),"#498e9b",INK)
            d.line((u-4,v+2,u,v+3),"#e8b560")
            d.point((u-4,v+1),INK)
        else:
            d.ellipse((u-6,v-1,u+4,v+5),"#a64637",WOOD)
            for z in (-3,0,3):d.line((u+z-1,v+3,u+z,v),"#56292c")
        d.rectangle((u+3,v-2,u+5,v),"#779f51")
        d.point((u+3,v+1),GOLD)
    d.rectangle((a+21,v-5,a+25,v+4),"#468e6b",INK)
    d.rectangle((a+22,v-8,a+24,v-4),INK)
    d.line((a+22,v,a+24,v),PALE)
    if chairs:
        for u in [a-8,a+55]:
            d.rectangle((u-6,v-4,u+6,v+13),WOOD,INK)
            d.rectangle((u-5,v+2,u+5,v+9),"#467995" if sea else "#b64c51",INK)
            d.line((u-4,v-1,u+4,v-1),GOLD)


def booth(r,x,y,sea):
    r.mat((x-1,y-1,x+3,y+1),1,JADE if sea else COIN)
    r.block(x-1,y,x+3,y)
    r.paint(meal,x,y,sea,True)


def reservation(r,sea):
    # The two parties stand on the north and west/east edges. Leave the
    # space immediately south free for a real conversation across dinner.
    r.mat((7,5,13,9),3)
    r.block(9,7,11,7,counter=True)
    r.paint(meal,9,7,sea,False)
    r.p.points((10,8),(9,6),(11,6),(8,8))
    if sea:r.p.points((12,8))


@interior("galar_seafood",23,16)
def seafood(p):
    r=house(p,None,11,DENIM,[(2,2),(18,2)],"plank")
    bay(r,6,"tide")
    reservation(r,True)
    booth(r,2,7,True)
    booth(r,16,11,True)
    r.appliance(1,3,4,"tank")
    r.appliance(16,3,5,"stove")
    r.desk(16,6,4,0,service=False)
    r.wares(20,6,2,"herbs")
    r.read(17,6,"今日菜单有烤鱼、酸甜树果沙拉和海藻汤。鱼市的送货单还压在菜单底下。")
    r.couch(3,11,4)
    r.plants((1,4),(6,4),(14,4),(21,3),(1,12),(7,11),(14,12),(21,12),kind=1)
    p.visitor(17,5,"厨师","man","新鲜鱼肉烤到表皮微焦，挤几滴树果汁就可以了。")
    p.visitor(6,10,"值班领班","woman","要看渔船的话，请到靠窗的位子。正中间的长桌留给今天的客人。","right")


def embroidered(d,cx):
    # A small woven diptych with a different emblem on each panel.
    u=cx*16+8;v=16
    d.line((u-41,v+1,u+41,v+1),INK,4)
    d.line((u-42,v,u+42,v),GOLD)
    for side in [-1,1]:
        a=u+side*18
        base="#9d4136" if side<0 else "#3a597a"
        d.rectangle((a-17,v+2,a+17,v+32),base,INK)
        d.rectangle((a-15,v+4,a+15,v+30),outline=GOLD)
        for i in range(-16,17,3):d.line((a+i,v+32,a+i,v+34),GOLD)
        if side<0:
            d.polygon(((a,v+6),(a+3,v+11),(a+2,v+21),(a-2,v+21),(a-3,v+11)),PALE,INK)
            d.line((a-6,v+21,a+6,v+21),GOLD,3)
            d.line((a,v+21,a,v+27),GOLD,2)
        else:
            d.polygon(((a-9,v+8),(a+9,v+8),(a+8,v+20),(a,v+28),(a-8,v+20)),GOLD,INK)
            d.polygon(((a-6,v+11),(a+6,v+11),(a+5,v+19),(a,v+24),(a-5,v+19)),base)
            d.line((a,v+11,a,v+23),GOLD,2)
        for dx in (-12,12):
            for dy in [8,17,26]:d.line((a+dx-1,v+dy,a+dx,v+dy-2,a+dx+1,v+dy),GOLD)


def rope(d,x,y,w):
    a=x*16;v=y*16+10
    z=a+16*w-1
    d.line((a+3,v,z-3,v),WOOD)
    gap=(z-a-6)//2
    for i in range(2):
        b=a+i*gap+3
        d.arc((b,v-14,b+gap,v-4),0,180,INK,3)
        d.arc((b,v-14,b+gap,v-5),0,180,"#d24347",1)
    for u in [a+3,a+3+gap,z-3]:
        d.rectangle((u-3,v-1,u+3,v+2),INK)
        d.rectangle((u-1,v-9,u+1,v),WOOD)
        d.line((u-1,v-9,u-1,v-1),GOLD)
        d.ellipse((u-2,v-12,u+2,v-8),GOLD,INK)
        d.point((u-1,v-11),PALE)


@interior("galar_circhester_grill",23,16)
def grill(p):
    r=house(p,None,11,RUBY,[(2,3),(17,3)],"teak")
    r.paint(embroidered,10)
    r.block(8,3,12,3)
    r.paint(rope,8,3,5)
    for x in range(8,13):
        r.read(x,3,"挂毯一边绣着剑，另一边绣着盾。金线磨损了，两个图案依然紧紧靠在一起。")
    reservation(r,False)
    warm(r,3)
    r.appliance(16,3,5,"stove")
    r.desk(15,6,5,1,service=False)
    r.wares(20,6,2,"berry")
    r.read(16,6,"厚厚的铁板还在冒热气。煎好的牛排要等一小会儿再切，肉汁才留得住。")
    booth(r,2,7,False)
    booth(r,3,11,False)
    booth(r,17,10,False)
    r.plants((1,3),(6,4),(14,4),(21,3),(8,12),(15,12),kind=2)
    p.visitor(16,5,"烤肉师傅","hiker","雪天赶路累了？壁炉在西边，烤烤火再出发。")
    p.visitor(5,9,"老顾客","old_woman","我小时候坐在这里，总觉得那把剑快从挂毯里掉出来了。","up")
    p.points((10,4),(3,4))


def blackboard(d,x,y):
    u=x*16+8;v=y*16+12
    for dx in [-10,10]:
        d.line((u+dx,v,u+dx*2//3,v-20),INK,4)
        d.line((u+dx,v-1,u+dx*2//3,v-20),GOLD,2)
    wood(d,u-12,v-27,u+12,v-4)
    d.rectangle((u-10,v-25,u+10,v-6),"#235554",INK)
    for dx in [-5,5]:
        d.ellipse((u+dx-3,v-22,u+dx+3,v-16),outline=PALE)
        d.line((u+dx-2,v-19,u+dx+2,v-19),GOLD)
    d.line((u-6,v-13,u+6,v-13),PALE)
    d.line((u-4,v-10,u+4,v-10),GOLD)


def roaster(d,x,y):
    u=x*16;v=y*16+9
    wood(d,u,v-8,u+47,v+5)
    d.rounded_rectangle((u+1,v-28,u+46,v+1),3,"#728190",INK)
    d.rectangle((u+4,v-25,u+43,v-17),"#9b4547",INK)
    for dx in [9,16,23]:d.ellipse((u+dx-1,v-23,u+dx+2,v-19),GOLD,INK)
    d.line((u+29,v-21,u+39,v-21),PALE,2)
    d.rectangle((u+3,v-15,u+44,v-2),INK)
    for dx in (13,33):
        a=u+dx
        d.line((a,v-14,a,v-9),GOLD,3)
        d.line((a,v-8,a,v-3),"#bb774e")
        d.ellipse((a+2,v-7,a+7,v-2),PALE)
        d.rectangle((a-4,v-7,a+4,v-1),PALE,WOOD)
        d.line((a-3,v-5,a+3,v-5),"#cd6356")


def bistro(p,door,theme,windows,board,floor):
    r=house(p,None,door,theme,windows,floor)
    p.people((8,3))
    checkout(r,8,4)
    r.mat((6,5,10,6),1)
    r.wares(11,4,1 if p.w==23 else 2,"rolls")
    r.block(3,3,5,3)
    r.paint(roaster,3,3)
    r.read(4,3,"两杯浓缩咖啡，左边那杯加了文柚果汁。")
    r.plants((1,3),(13,4) if p.w<23 else (21,6),kind=1)
    x,y=board
    r.block(x-1,y,x+1,y)
    r.paint(blackboard,x,y)
    r.read(x,y,"对战预告",galar_barista=p.id.split("_")[1])
    p.points((8,5),(x,y+1))
    return r


@interior("galar_motostoke_cafe_room",19,14)
def cocoa(p):
    r=bistro(p,8,RUBY,[(1,2),(7,3),(12,2)],(12,8),"plank")
    r.mat((2,6,5,10),2,COIN)
    r.couch(2,7,3)
    tea(r,2,9)
    r.wares(14,4,3,"honey")
    r.wares(14,8,3,"berry")
    r.plants((6,11),(11,11),(17,10))
    r.paint(clock,16*16,30)
    r.mat((12,10,16,12),1,COIN)
    tea(r,13,11)
    r.couch(12,11,1)
    r.couch(16,11,1)
    p.visitor(5,9,"跑腿的少年","youngster","下班的汽笛一响，这些位子就坐满了。赶在那之前来一场对战吧。","left")


def pastries(d):
    # Different orders for the illustrator and the dresser.
    u=230;v=162
    d.ellipse((u-6,v-1,u+6,v+6),fill=PALE,outline=WOOD)
    d.polygon(((u-5,v+1),(u+4,v-4),(u+4,v+3),(u-5,v+3)),fill="#d87955",outline=INK)
    d.line((u-3,v+1,u+3,v-2),fill=PALE,width=2)
    d.ellipse((u,v-6,u+3,v-3),fill="#c9584d",outline=INK)
    u=294
    d.rectangle((u-4,v-6,u+5,v+4),fill=PALE,outline=WOOD)
    d.line((u-3,v-4,u+2,v-4),INK)
    d.ellipse((u-2,v-2,u+1,v+1),fill="#748998")
    d.line((u,v+1,u+2,v+3),INK)
    d.line((u+4,v+4,u+6,v-3),fill=WOOD,width=2)


@interior("galar_hammerlocke_cafe_room",21,15)
def library(p):
    r=bistro(p,6,BAMBOO,[(7,2),(12,2)],(4,6),"teak")
    r.library(15,3,5)
    r.read(17,3,"旧菜单夹在童话书里，当年的点心也装饰着糖花。")
    r.mat((11,7,18,11),0,JADE)
    r.couch(12,8,3)
    r.couch(16,8,3)
    tea(r,12,10)
    tea(r,16,10)
    r.paint(pastries)
    r.read(14,10,"一块刚切下的奶油蛋糕，旁边还有一点树果酱。")
    r.read(18,10,"小本子上画了一支咖啡勺，勺子背面映出一张笑脸。")
    r.wares(2,10,3,"rolls")
    r.library(2,8,3)
    r.plants((10,10),(19,11),(1,6),(8,8),kind=2)
    p.visitor(16,4,"画插图的客人","beauty","今天带的是速写本，想把对战结束那一刻店长的表情画下来。","up")
    p.visitor(15,9,"服装师","woman","左边那杯茶是我点的，我的搭档只吃点心。","left")


@interior("galar_wyndon_cafe_room",23,16)
def panorama(p):
    r=bistro(p,10,JADE,[(1,2),(6,4)],(7,9),"limestone")
    bay(r,13,"skyline")
    r.mat((14,6,20,10),2,DENIM)
    tea(r,15,7,5)
    r.couch(15,9,3)
    r.wares(3,6,3,"honey")
    r.couch(2,9,3)
    tea(r,2,11)
    r.plants((1,7),(6,12),(9,9),(13,10),(18,12),(20,10),kind=2)
    tea(r,14,12)
    p.visitor(17,5,"赶火车的客人","gentleman","从这里往窗外望，就能看见下一趟车进站。","up")
    p.visitor(18,9,"球迷","camper","进会场之前我都来这里练练手。三家店长各接一场，今天就差这里了。","up")
