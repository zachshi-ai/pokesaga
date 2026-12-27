"""One recognisable service line, one local waiting area for each stop."""
from .island import island
from .ohana import House
from .shops import JADE,PEARL,COIN,PLUM,DENIM,RUBY,BAMBOO
from .habitation import PALE,INK,GOLD,clock
from .domestic import stock
from .centers import reception,monitor
from .clinics import shelf


# A visitor by the display explains the setting visible outside this branch.
LOBBIES={
    "2": (JADE,"herbs","采药人","woman","我带了几束薄荷来。走过牧场的泥地，鞋底的草籽可得先刷掉。"),
    "5": (BAMBOO,"rolls","野餐客","schoolkid","我给两张长椅都留了位置，牧场的伙伴一会儿就到。"),
    "8": (DENIM,"catch","潜水员","sailor","我把今天拍的珊瑚礁寄给了家里。水下的颜色要到浅滩才看得清。"),
    "10": (JADE,"blooms","园丁","man","站牌边的花是我种的。等车的人总爱弯下腰来闻一闻。"),
    "16": (PLUM,"herbs","巡护员","ranger","调查湿地要换两双靴子，沾着草籽的那双留在回来时穿。"),
    "hauoli": (PEARL,"rolls","送货员","clerk","这篮点心从商业街送来，糖粉还没化。"),
    "heahea": (DENIM,"seals","邮差","man","船刚靠岸。我把旅客的明信片按岛分好，下趟再带走。"),
    "hokulani": (PLUM,"shards","观星客","lass","看星星之前我会先把眼睛闭一会儿。这样连暗一点的星也能找到了。"),
    "konikoni": (RUBY,"crystals","学徒","lass","这排石片是切磨的边角料，透着窗光看，里面像有一片海。"),
    "lanakila": (DENIM,"basalt","登山客","expert_m","我在这儿把手套烘干。上山前别忘了把队伍的状态也检查一遍。"),
    "malie": (BAMBOO,"rolls","图书管理员","woman","有些书在岛上走得比我还远。出借卡上盖满了各地的章。"),
    "paniola": (COIN,"honey","牧场工","man","早上挤完奶，我还要来送一趟蜂蜜。让它顺着杯壁流下来才好喝。"),
    "royal": (RUBY,"seals","观众","schoolkid","我的票根有四种颜色！上次坐在擂台的另一面，连呐喊声都不一样。"),
    "seafolk": (JADE,"catch","船匠","sailor","船舱里的柜子都得闩好。到了岸上，我还是会伸手去摸那把闩。"),
    "tapu": (COIN,"stone","记录员","scientist","每块石头的背面都写着年月。路上捡的那些，也有自己的来历。"),
}


def drinks(d,x,y,w):
    a=x*16
    v=y*16
    for i in range(w):
        u=a+i*16+7
        d.ellipse((u-4,v-6,u+6,v+2),fill="#714840",outline=INK)
        d.ellipse((u+1,v-6,u+6,v-1),fill="#daeade",outline=INK)
        d.rounded_rectangle((u-5,v-7,u+3,v+1),2,fill=PALE,outline=INK)
        d.ellipse((u-4,v-7,u+2,v-4),fill="#8e5332",outline=GOLD)


def cooler(p,r,x,y):
    r.desk(x-1,y+1,3,kind=0)
    r.paint(drinks,x-1,y+1,1)
    r.paint(drinks,x+1,y+1,1)
    p.visitor(x,y,"饮品师","woman","远道而来，先喝一杯吧。")
    p.npcs[-1].update(shop=True,stallholder=True,counter_goods=[
        dict(name=nm,price=price,category="heal") for nm,price in
        (("美味之水",200),("劲爽汽水",300),("柠檬汁",350))])
    p.points((x,y+2))


def stationery(d,theme):
    # Register sizes are pixels, the four coloured tabs line up with the service bays.
    for x,colour in ((5,COIN),(10,RUBY),(15,theme),(19,DENIM)):
        c=x*16+8
        d.rounded_rectangle((c-13,72,c+13,79),2,outline=INK,fill=colour[2])
        d.line((c-10,74,c+10,74),fill=colour[3])
        for off in (-6,0,6):
            d.rectangle((c+off-1,76,c+off+1,77),fill=PALE)


def service_inlay(d,positions=None):
    # A cup, a heart and a shopping bag on the service rugs. An arriving
    # player sees these before the faces behind the counters scroll in.
    for x,y,theme,shape in positions or [(5,11,COIN,"cup"),(10,11,RUBY,"heart"),(19,11,DENIM,"bag")]:
        u=x*16+8;v=y*16
        shade,light=theme[1],theme[3]
        if shape=="cup":
            d.ellipse((u+3,v-4,u+9,v+2),outline=light,width=2)
            d.rounded_rectangle((u-7,v-4,u+4,v+3),2,fill=light)
            d.line((u-5,v-2,u+2,v-2),fill=shade)
            d.line((u-8,v+5,u+7,v+5),fill=light)
        elif shape=="book":
            for s in (-1,1):
                d.polygon([(u+s,v-5),(u+7*s,v-7),(u+7*s,v+4),(u+s,v+6)],fill=PALE)
                for h in (-2,1):d.line((u+2*s,v+h,u+5*s,v+h-1),theme[2])
        elif shape=="heart":
            d.polygon([(u-7,v-3),(u-5,v-6),(u-2,v-6),(u,v-4),
                       (u+2,v-6),(u+5,v-6),(u+7,v-3),(u+7,v-1),(u,v+6),
                       (u-7,v-1)],fill=light)
            d.line((u-5,v-3,u-3,v-4),fill=PALE)
        else:
            d.ellipse((u-3,v-7,u+3,v+1),outline=light,width=2)
            d.rectangle((u-6,v-2,u+6,v+5),fill=light)
            d.line((u-4,v+3,u+3,v+3),fill=theme[2])


def lounge(r,town,goods):
    from .ohana import tanks
    from .research_floor import album
    p=r.p
    seaside=town in {"8","seafolk","heahea"}
    library=town in {"malie","hokulani","tapu"}
    upland=town in {"konikoni","lanakila","royal"}
    garden=town in {"10","2","16"}
    if library:
        r.library(4,14,4)
        r.desk(4,16,3,kind=1,service=False)
        r.paint(album,5,16)
        r.couch(4,18,3)
    else:
        r.couch(4,14,4)
        if garden:
            r.block(4,16,6,16)
            r.paint(stock,4,16,3,goods)
        elif seaside:
            r.desk(4,16,3,kind=3,service=False)
        elif upland:
            r.gems(4,16,3,2 if town=="royal" else 4)
        else:
            r.desk(4,16,3,kind=0,service=False)
            r.paint(drinks,4,16,1)
    r.plants((3,14),(8,14),kind=p.salt%3)
    if seaside:
        r.block(18,13,21,13)
        r.paint(tanks,18,13,4)
    elif garden:
        r.appliance(18,13,4,"gallery")
    elif upland:
        r.block(18,13,21,13)
        r.paint(stock,18,13,4,goods)
    else:
        r.block(19,13,21,13)
        r.paint(stock,19,13,3,goods)
    r.plants((22,13),kind=p.salt%3)
    if upland or library:
        r.mat((16,15,21,19),1)
        r.couch(17,18,4)
        r.plants((16,18),(21,18),kind=1)
    elif garden:
        r.couch(17,18,3)
        r.plants((16,18),(20,18),(21,18),kind=2)
    else:
        r.couch(17,18,4)
        r.plants((16,18),(21,18),kind=0)


def clinic(p):
    town=p.id.removeprefix("alola_center_")
    theme,goods,name,gfx,line=LOBBIES[town]
    key="center_"+town
    p.data["alola_image"]=key
    p.data["hoenn_art"]["scene"][0]="res://assets/alola/maps/"+key+".png"
    r=House(p,(2,5,23,20),theme,[(3,3),(14,2),(18,4)],floor="pavers")
    r.exit("lanakila_119" if town=="lanakila" else town,12,20)
    r.mat((11,14,13,19),1)
    r.mat((8,10,12,11),0,RUBY)
    r.mat((17,10,21,11),0,DENIM)
    r.mat((3,10,6,11),0,COIN)
    r.paint(service_inlay)
    r.mat((3,13,8,18),3 if goods in ("blooms","rolls","herbs","honey") else 1)
    r.paint(clock,208,62)
    r.paint(stationery,theme)
    r.block(8,6,12,7)
    r.block(9,9,11,9,counter=True)
    r.paint(reception,10,8)
    r.block(15,8,15,8)
    r.paint(monitor,15,8)
    for x in (17,20):
        r.block(x,6,x+1,6)
        r.paint(shelf,x,6,2,p.salt+x)
    r.desk(17,9,5,kind=1)
    r.block(3,6,6,6)
    r.paint(stock,3,6,4,"berry")
    cooler(p,r,5,8)
    r.plants((2,5),(7,6),(14,5),(16,5),(23,5),(2,19),(9,19),(15,19),(23,19),kind=2)
    lounge(r,town,goods)
    p.visitor(20,15,name,gfx,line,"up")
    p.points((10,10),(19,10),(15,9))
    p.roster((12,14))
    p.positions.update(nurse=(10,8),mart=(19,8),pc=(15,8),side7=(5,12),side8=(17,14))


for stop in LOBBIES:
    # Direct arrivals can see all three counters. The outside door keeps
    # its own mat at (12,19); walking in still begins at the threshold.
    island("center_"+stop,spawn=(13,11))(clinic)
