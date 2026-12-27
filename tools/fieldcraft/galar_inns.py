"""Galar hotel entrances, paired galleries and numbered guest rooms."""
from .galar_rooms import interior
from .country_rooms import house,warm,tea,bay
from .island_halls import portal,AMBER,ICE,WINE
from .shops import COIN,PLUM,JADE,PEARL,BAMBOO,DENIM,RUBY
from .habitation import INK,PALE,GOLD,WOOD,clock,wood,register
from .postwick_rooms import trophy_shelf,chart
from .island_inns import rest_desk
from .railway import number


def baggage(d,x,y,n):
    a=x*16;v=y*16+12
    for i in range(n):
        u=a+i*16
        c=("#ce6b48","#6685b0","#64ac87","#ca5782")[i%4]
        t=v-13+i%3
        d.rectangle((u+5,t-4,u+11,t+1),WOOD,INK)
        d.rounded_rectangle((u+1,t,u+14,v),2,c,INK)
        for dx in (4,11):d.line((u+dx,t+1,u+dx,v-1),GOLD)
        d.rectangle((u+6,t+4,u+8,t+6),PALE)
        d.line((u+2,v-2,u+13,v-2),WOOD)
        for dx in (3,10):d.rectangle((u+dx,v,u+dx+2,v+1),INK)


def cases(r,x,y,n):
    r.block(x,y,x+n-1,y)
    r.paint(baggage,x,y,n)


def hero(d,x,y):
    # A bronze helmet on the hero's memorial. The crest, arm and shield
    # stay within the three-cell plinth even when viewed from the side.
    a=x*16+8;v=y*16+15
    iron="#454758";patina="#43746f";brass="#ce9953";rim="#ffe08a"
    for i in [0,1,2]:
        z=22-i*2;b=v-i*4
        d.rectangle((a-z,b-6,a+z,b),iron if i!=1 else "#8d675a",INK)
        d.line((a-z+1,b-5,a+z-1,b-5),brass)
    d.rectangle((a-8,v-11,a+8,v-4),rim,WOOD)
    for i in range(3):d.line((a-5,v-9+i*2,a+5-i*2,v-9+i*2),WOOD)
    d.polygon(((a-14,v-16),(a-11,v-43),(a+11,v-43),(a+16,v-16)),patina,INK)
    for s in (-1,1):
        d.rectangle((a+s*5-3,v-29,a+s*5+3,v-16),brass,INK)
        d.line((a+s*5-1,v-27,a+s*5-1,v-19),rim,2)
    for j in [2,0]:
        d.polygon(((a-10,v-41+j),(a+9,v-41+j),(a+7,v-28+j),(a,v-24+j),(a-9,v-29+j)),iron if j else brass,INK)
    d.line((a-7,v-37,a,v-33,a+6,v-37),rim,2)
    d.ellipse((a-14,v-42,a-5,v-33),brass,INK)
    d.line((a-13,v-36,a-15,v-29),INK,7)
    d.line((a-13,v-36,a-15,v-29),brass,4)
    d.polygon(((a-8,v-46),(a-6,v-54),(a,v-58),(a+6,v-54),(a+8,v-46),
               (a+5,v-40),(a,v-38),(a-6,v-40)),brass,INK)
    d.line((a-7,v-47,a+7,v-47),rim,2)
    d.rectangle((a-5,v-46,a+5,v-43),iron)
    d.line((a,v-51,a,v-40),GOLD,2)
    d.arc((a-3,v-64,a+13,v-49),171,320,patina,4)
    d.polygon(((a-15,v-58),(a-12,v-51),(a-14,v-33),(a-16,v-33),(a-18,v-51)),PALE,INK)
    d.line((a-20,v-33,a-10,v-33),rim,3)
    d.rectangle((a-16,v-32,a-14,v-26),brass,INK)
    d.polygon(((a+4,v-38),(a+12,v-40),(a+21,v-38),(a+20,v-25),(a+12,v-18),(a+5,v-25)),brass,INK)
    d.polygon(((a+7,v-35),(a+17,v-35),(a+17,v-27),(a+12,v-22),(a+7,v-27)),patina,INK)
    d.line((a+12,v-34,a+12,v-24),rim,2)


def keys(d,x,y,w):
    u=x*16;v=y*16+8
    wood(d,u,v-26,u+w*16-1,v+5)
    for j in (0,1):
        for i in range(w*2):
            a=u+i*8+4;b=v-20+j*11
            d.rectangle((a-2,b-2,a+3,b+1),WOOD)
            if (j*7+i)%3:
                d.ellipse((a-2,b,a+2,b+4),GOLD,INK)
                d.line((a,b+3,a,b+6,a+2,b+6),PALE)


def rack(r,x,w):
    r.block(x,3,x+w-1,3)
    r.paint(keys,x,3,w)


@interior("galar_motostoke_inn",24,18)
def bud(p):
    r=house(p,None,11,JADE,[(1,2),(9,2),(20,2)],"teak")
    r.mat((2,4,8,8),2,COIN)
    r.block(4,3,6,4)
    r.paint(hero,5,4)
    for x in range(4,7):
        r.read(x,4,"传说中的英雄曾以剑与盾平息闇夜。铭牌的角落还有两处浅浅的爪印。")
    r.mat((10,6,18,10),3,JADE)
    rack(r,13,5)
    rest_desk(p,r,15,4,"欢迎入住含羞苞旅店。挑战者可以在这里休息。","旅店前台")
    cases(r,19,5,3)
    r.plants((2,4),(8,4),(11,5),(18,5),(20,10),kind=1)
    r.mat((2,10,8,14),1,BAMBOO)
    r.couch(3,11,4)
    tea(r,3,13,4)
    r.couch(17,12,4)
    r.wares(17,14,4,"blooms")
    r.plants((1,11),(8,12),(15,14),(22,13))
    p.visitor(16,11,"捧花的女孩","lass","给挑战者的捧花摆在右边。选你喜欢的颜色吧。","right")
    p.visitor(7,13,"雕刻学徒","youngster","照着雕像临摹的时候，我发现底座比上面的像宽了不少。","left")
    p.points((5,5),(6,7),(12,8),(15,8),(16,7),(14,8),(16,9),(18,8))


def reception(r,x,y,hello):
    p=r.p
    # Retain the map's existing rest provider and healing point.
    p.people((x,y))
    p.npcs[0].update(lodging=True,lines=[hello])
    rack(r,x-2,5)
    r.block(x-2,y+1,x+2,y+1,counter=True)
    r.paint(register,x-2,y+1,5,"till",r.theme)
    r.mat((x-2,y+2,x+2,y+3),1)
    p.points((x,y+2))


@interior("galar_wyndon_hotel_room",23,16)
def rose_hotel(p):
    r=house(p,None,10,PLUM,[(13,2),(20,2)],"limestone")
    bay(r,2,"skyline")
    reception(r,16,5,"这里是伦度罗瑟酒店，远道而来的客人可以先歇歇脚。")
    from .moorland import threads
    r.mat((3,5,10,8),0)
    r.paint(threads,112,112,"key")
    r.couch(4,9,4)
    r.couch(3,12,3)
    tea(r,4,10)
    r.plants((1,3),(11,3),(12,8),(20,8),(8,12),(20,12),kind=2)
    cases(r,16,11,3)
    r.paint(clock,19*16,29)
    r.wares(12,3,2,"blooms")
    p.visitor(15,11,"行李员","clerk","从车站过来的行李都贴着背号。你先去左边看看朋友到了没。","right")
    p.points((6,6),(7,6),(5,6),(9,7),(4,7))


def guest_list(d,x,y,theme):
    a=x*16+8;v=y*16+12
    for dx in (-15,15):
        d.rectangle((a+dx-2,v-22,a+dx+2,v),WOOD,INK)
        d.line((a+dx-1,v-22,a+dx-1,v),GOLD)
    d.rectangle((a-20,v-29,a+20,v-5),theme[1],INK)
    d.rectangle((a-18,v-27,a+18,v-7),PALE,WOOD)
    for j in range(4):
        d.line((a-10,v-24+j*5,a+10-(j*7)%8,v-24+j*5),theme[1])
        d.rectangle((a-15,v-25+j*5,a-13,v-23+j*5),theme[2])


def directory(r,x,y,east):
    r.block(x-1,y,x+1,y)
    r.paint(guest_list,x,y,r.theme)
    lines=("东馆二楼　客房从左到右\n1 观景室　2 侦探的客房\n3 登山客　4 音乐家" if east else
           "西馆二楼　客房从左到右\n1 游戏总监　2 森本\n3 读书室　4 摄影师的客房")
    for a in range(x-1,x+2):r.read(a,y,lines)
    r.p.points((x,y+1))


@interior("galar_circhester_hotel_room",24,16)
def west(p):
    r=house(p,"爱奥尼亚酒店西馆",11,PEARL,[(7,2),(13,2)],"teak")
    portal(p,"ionia_west",4,4,"up",WINE,"steps")
    portal(p,"circhester_grill",19,4,"up",AMBER)
    r.mat((3,5,5,6),2)
    r.mat((18,5,20,6),2,RUBY)
    reception(r,11,5,"欢迎来到爱奥尼亚酒店西馆。左边上楼，右边是牛排之家。")
    directory(r,7,9,False)
    r.plants((2,4),(6,4),(17,4),(21,4),(13,10),(1,11),(22,11),kind=2)
    r.wares(14,10,4,"herbs")
    for x in range(14,18):r.read(x,10,"牛排之家在拱门里。要和索妮亚碰面，记得先取得战竞镇的徽章。")
    r.couch(4,11,4)
    cases(r,16,12,3)
    p.visitor(16,7,"餐厅服务员","clerk","从正门出去是雪地。去牛排之家不用出门，沿橙色地毯向里走就到了。","right")
    p.visitor(19,12,"滑雪客","camper","下山第一件事，先去英雄之浴。","left")


@interior("galar_circhester_hotel1_room",23,16)
def east(p):
    r=house(p,"爱奥尼亚酒店东馆",9,DENIM,[(7,2),(13,2)],"plank")
    portal(p,"ionia_east",4,4,"up",ICE,"steps")
    r.mat((3,5,5,6),2)
    reception(r,11,5,"欢迎来到爱奥尼亚酒店东馆。左边楼梯通往客房。")
    warm(r,18)
    directory(r,7,9,True)
    r.plants((2,4),(6,4),(16,4),(20,4),(1,12),(13,11),kind=1)
    r.mat((15,6,20,11),3,COIN)
    r.couch(16,7,4)
    tea(r,16,9)
    cases(r,3,11,3)
    p.visitor(6,11,"行李员","clerk","东馆的客房沿着蓝地毯排成一排。想去牛排之家，要先出门去西馆。","left")
    p.visitor(18,5,"暖手的旅人","old_man","我只听说侦探住进了二号房，怎么这么快就有案子了？","up")


def numbered(d,x,i,theme):
    u=16*x+8;v=64
    base=theme[1]
    d.rectangle((u-17,v-39,u+16,v-1),base,INK)
    d.rectangle((u-14,v-37,u+13,v-1),theme[3],INK)
    d.rectangle((u-10,v-34,u+9,v-1),"#944f41",INK)
    d.line((u-8,v-32,u-8,v-5),"#d58856")
    d.rectangle((u-8,v-30,u+7,v-11),base,INK)
    number(d,u,v-20,i,GOLD)
    d.ellipse((u+4,v-12,u+7,v-9),GOLD,INK)
    d.rectangle((u-11,v-3,u+10,v+1),GOLD,INK)
    d.rectangle((u-10,v+1,u+9,v+4),theme[2],INK)
    for dx in (-14,13):d.line((u+dx,v-27,u+dx,v-8),GOLD)


def descent(d,x,y,theme):
    a=x*16+8;v=y*16+1
    d.rectangle((a-20,v,a+19,v+21),theme[1],INK)
    for j in range(5):
        b=v+4*j+1
        d.rectangle((a-15,b,a+14,b+3),theme[2],INK)
        d.line((a-14,b+1,a+13,b+1),theme[3])
    for dx in (-18,16):d.line((a+dx,v+1,a+dx,v+20),GOLD,2)
    d.line((a-5,v+5,a,v+9,a+5,v+5),INK,3)
    d.line((a-4,v+5,a,v+8,a+4,v+5),PALE,1)


def gallery(p,east):
    theme=DENIM if east else PEARL
    r=house(p,None,12,theme,[(5,2),(18,2)],"plank" if east else "teak")
    r.mat((2,5,22,6),1)
    r.paint(descent,12,9,theme)
    for i,x in enumerate([3,8,16,21],1):
        dst=p.id+"_guest_"+str(i)
        w=p.warp(dst)
        w.update(at=[x,3],trigger="door")
        p.exits[dst]=((x,4),"down")
        p.doorsteps.add((x,4))
        r.block(x-1,3,x+1,3)
        r.paint(numbered,x,i,theme)
    r.paint(clock,12*16+8,27)
    r.plants((1,3),(23,3),(10,8),(14,8),kind=1 if east else 2)
    directory(r,12,3,east)
    r.couch(3,8,3)
    r.couch(19,8,3)
    if east:
        cases(r,7,8,2)
        r.wares(15,8,3,"blooms")
        p.visitor(18,7,"客房服务","woman","四号房的音乐家说，要是半夜听见哭声，那是在练习假哭。","right")
    else:
        r.library(6,8,3)
        cases(r,16,8,2)
        p.visitor(9,7,"游戏迷","youngster","我做梦都想和森本对战！他就在二号房。","up")
    p.points((12,5))


@interior("galar_ionia_east",25,11)
def east_gallery(p):
    gallery(p,True)


@interior("galar_ionia_west",25,11)
def west_gallery(p):
    gallery(p,False)


def baths(r,x):
    from PIL import Image,ImageDraw
    from .country_rooms import paned
    from .ravines import effect
    frames=[]
    for j in range(16):
        im=Image.new("RGBA",(144,38),"#b1d6e9")
        d=ImageDraw.Draw(im)
        for u in (20,66,100,127):
            h=u%11
            d.polygon(((u-32,19),(u,h),(u+33,19)),"#7492ac")
            d.polygon(((u-19,h+6),(u,h),(u+15,h+6),(u+6,h+5),(u,h+8),(u-4,h+5)),PALE)
        d.rectangle((0,15,143,34),"#f3f5fa")
        for u in (8,16,37,95,118,132,140):
            v=14+u%6
            d.rectangle((u-1,v,u+1,v+5),WOOD)
            for h in (0,-4):
                d.polygon(((u-6,v+h+1),(u,v+h-8),(u+6,v+h+1)),"#41696a")
                d.polygon(((u-4,v+h-3),(u,v+h-9),(u+4,v+h-3)),PALE)
        d.ellipse((22,17,126,32),"#64788a","#445567",2)
        d.ellipse((26,19,122,28),"#57b2bd","#9fdedb")
        for u in range(30,124,9):
            v=28+(u%4)
            d.ellipse((u-6,v-3,u+6,v+3),"#8ea5b2","#465e70")
            d.line((u-4,v-2,u+4,v-2),PALE)
        for i in range(8):
            u=32+i*11
            d.line((u,22+i%3,u+3,22+i%3),"#d9ffef")
            t=(j+i*5)%16
            a=u+(0,1,2,1,0,-1,-2,-1)[t//2]
            d.ellipse((a-2-t//6,22-t,a+2+t//6,24-t),("#eaffff","#eaffff","#d5edf3","#c0deeb")[t//4])
        for i in range(53):
            u=(17*i+2*j)%144;v=(i*i+7*i+2*j)%32
            d.point((u,v),PALE)
        paned(d,0,0,144)
        name=f"res://assets/street_layers/rooms/spa_view{j}.png"
        r.p.sheets[name]=im
        frames.append(name)
    effect(r.p,frames,x+4,3,[72,48],0)
    r.block(x,3,x+8,3)
    for a in range(x,x+9):
        r.read(a,3,"从窗里就能望见英雄之浴，雪花还没碰到水面就融化了。")


@interior("galar_ionia_east_guest_1",19,14)
def overlook(p):
    r=house(p,None,7,DENIM,[])
    baths(r,2)
    r.cot(14,4)
    r.cot(16,4)
    r.mat((2,5,9,9),1,JADE)
    r.couch(3,6,3)
    tea(r,3,8)
    r.library(11,3,2)
    r.wares(13,9,3,"honey")
    cases(r,14,11,2)
    r.plants((1,8),(11,5),(16,8))
    p.people((8,5,"up"))
    p.npcs[0]["lines"]=["这里看得最清楚，早上还有人在温泉边堆雪人。"]
    p.points((6,4))


def latch(d,x,y):
    u=x*16;v=y*16
    d.rectangle((u-32,v-2,u+31,v+8),WOOD,INK)
    d.rectangle((u-31,v-1,u+30,v+5),"#dda865")
    d.line((u-30,v,u+29,v),PALE)
    d.rectangle((u-4,v-12,u+3,v-5),INK)
    d.rectangle((u-6,v-10,u+5,v-8),GOLD)
    d.rectangle((u-2,v-9,u,v-5),GOLD)


def tray(d,x,y):
    a=x*16;v=y*16+1
    wood(d,a,v,a+47,v+13)
    d.ellipse((a+6,v-2,a+39,v+9),PALE,INK)
    d.ellipse((a+10,v,a+35,v+7),"#ebc499",WOOD)
    for u,b in [(18,3),(34,3),(28,7),(40,5)]:
        d.ellipse((a+u-1,v+b-1,a+u+1,v+b+1),"#cc354e")
    d.line((a+20,v+2,a+22,v+4,a+25,v+2),"#407d5d",2)


@interior("galar_ionia_east_guest_2",21,15)
def crumbs(p):
    r=house(p,None,9,JADE,[(4,2),(8,4),(14,2)])
    # Keep all five witnesses clear of the route to the evidence.
    r.mat((5,5,13,10),2,PEARL)
    r.block(8,7,10,7)
    r.paint(tray,8,7)
    for x in range(8,11):
        r.read(x,7,"空果盘",ionia_trace="tray")
    r.cot(2,4)
    r.cot(4,4)
    r.block(8,3,11,3)
    r.paint(latch,10,3)
    r.read(10,3,"窗闩",ionia_trace="window")
    r.library(16,3,3)
    r.couch(15,7,4)
    r.desk(15,10,3,0,service=False)
    r.plants((1,8),(6,3),(13,3),(19,9))
    cases(r,2,10,2)
    r.read(3,5,"床沿",ionia_trace="bed")
    p.people((11,8,"left"),(4,8,"right"),(6,6,"right"),(12,5,"down"),(14,7,"left"))
    p.npcs[-1]["gfx"]="youngster"
    p.points((3,6),(10,4),(9,8),(4,9),(11,9),(14,8))


@interior("galar_ionia_east_guest_3",17,14)
def peak(p):
    r=house(p,None,6,DENIM,[(2,2),(8,3)])
    warm(r,13)
    chart(r,7,3)
    r.cot(2,4)
    cases(r,4,5,2)
    r.wares(2,9,4,"basalt")
    r.read(4,9,"一排石头旁边记着不同的高度。最上方那块岩石沾着白雪。")
    r.mat((9,6,14,10),1,BAMBOO)
    r.couch(10,7,3)
    tea(r,10,9)
    r.plants((1,7),(15,11))
    p.people((8,7,"left"))


def guitar(d,x,y):
    u=x*16+8;v=y*16+12
    d.line((u-8,v,u,v-15,u+8,v),INK,4)
    for off,w in ((0,9),(-10,6)):
        a=u-off//3;b=v-10+off
        d.ellipse((a-w,b-w,a+w,b+w),"#cc8242",INK)
        d.arc((a-w+2,b-w+2,a+w-2,b+w-2),105,225,GOLD,2)
    d.ellipse((u-2,v-17,u+4,v-11),INK,GOLD)
    d.line((u+3,v-19,u+7,v-35),INK,5)
    d.line((u,v-6,u+7,v-35),PALE)
    d.rectangle((u+5,v-39,u+10,v-32),WOOD,INK)
    for dx in (4,11):
        for dz in (34,37):d.point((u+dx,v-dz),GOLD)


@interior("galar_ionia_east_guest_4",18,13)
def bard(p):
    r=house(p,None,9,PLUM,[(1,2),(12,3)])
    r.cot(13,4)
    r.library(5,3,4)
    r.mat((2,5,7,9),3)
    r.block(3,6,5,6)
    r.paint(guitar,4,6)
    r.read(4,6,"木吉他的背带上夹着纸巾。音乐家说，挤出眼泪也需要反复练习。")
    r.appliance(1,3,3,"work")
    r.couch(3,9,4)
    cases(r,13,9,2)
    r.wares(10,4,2,"blooms")
    r.plants((2,9),(16,4))
    p.people((7,7,"left"))
    p.npcs[0].update(gfx="rocker",field_role="BARD")


def handhelds(d,x,y,n):
    a=x*16;v=y*16
    wood(d,a,v+1,a+n*16-1,v+13)
    for i in range(n):
        u=a+i*16+8
        c=("#95bdd5","#be6449","#84b387","#c383bd")[i%4]
        d.rounded_rectangle((u-7,v-5,u+7,v+6),2,c,INK)
        d.rectangle((u-3,v-4,u+3,v+3),INK)
        d.rectangle((u-2,v-3,u+2,v+2),PALE)
        d.line((u-1,v+1,u+2,v-1),"#6b8a5f")
        d.point((u-5,v),INK)
        d.point((u+5,v+1),INK)


@interior("galar_ionia_west_guest_1",19,14)
def director(p):
    r=house(p,None,8,PEARL,[(3,3),(11,2)],"teak")
    r.cot(14,4)
    r.appliance(3,3,5,"work")
    r.library(8,3,3)
    r.mat((2,5,9,9),2,RUBY)
    r.block(3,7,6,7)
    r.paint(handhelds,3,7,4)
    r.read(5,7,"四张屏幕停在不同季节，四台小机器却在同一页图鉴上。")
    trophy_shelf(r,13,9,3)
    r.read(14,9,"图鉴完成纪念奖杯。已经遇见和已经捕获的记录分开统计。")
    r.plants((1,4),(10,6),(16,10))
    cases(r,4,11,2)
    p.people((7,7,"left"))


@interior("galar_ionia_west_guest_2",20,15)
def morimoto(p):
    r=house(p,None,8,BAMBOO,[(1,2),(7,3),(14,3)],"teak")
    r.mat((5,5,13,10),3,RUBY)
    r.cot(2,4)
    r.appliance(7,3,4,"tv")
    r.library(14,3,4)
    r.read(8,3,"屏幕上正在回放一场双打。两只宝可梦互相配合，避开了队友的招式。")
    r.desk(15,7,3,3,service=False)
    r.read(16,7,"纸上写着培育屋的地址，旁边画了个椭圆。")
    r.wares(2,9,2,"seals")
    cases(r,2,12,3)
    r.couch(15,11,3)
    r.plants((5,3),(12,3),(14,11))
    p.people((9,6,"down"))
    p.npcs[0].update(gfx="man",field_role="MAN_4")
    p.points((9,7))


@interior("galar_ionia_west_guest_3",18,14)
def reading(p):
    r=house(p,None,9,COIN,[(5,2),(9,2)],"plank")
    warm(r,3)
    r.library(6,3,5)
    r.cot(13,4)
    r.mat((2,6,7,10),1,BAMBOO)
    r.couch(3,7,4)
    r.desk(3,9,4,1,service=False)
    r.read(4,9,"战竞镇的旧照片里，温泉还没有砌上石板。广场旁原来有这么多树。")
    cases(r,12,11,3)
    r.library(13,8,3)
    r.plants((1,8),(15,5),(10,8))
    p.people((8,5,"up"))
    p.npcs[0].update(name="读者",gfx="old_woman",
                     lines=["这本游记写到，英雄之浴在最冷的冬天也不会结冰。"])


@interior("galar_ionia_west_guest_4",18,14)
def photographer(p):
    from .galar_market import sleeves
    r=house(p,None,6,PLUM,[(2,2)])
    baths(r,7)
    r.cot(2,4)
    r.couch(3,10,3)
    cases(r,2,7,3)
    r.mat((8,6,15,9),2,DENIM)
    sleeves(r,9,8,5,True)
    r.read(11,8,"照片里雪花一片片落下，只有温泉上方腾起的白雾虚化了。")
    r.library(4,3,2)
    r.plants((1,9),(6,5),(15,11))
    p.people((10,5,"up"))
    p.npcs[0].update(name="摄影师",gfx="man",field_role="CAMERAMAN",
                     lines=["早晨拍水汽要赶快，西馆一会儿就会挡住晨光。"])
