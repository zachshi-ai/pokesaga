"""Off the Lumiose avenues. Stores have different work surfaces,
staff and shelves, and the same visible place to stand for service."""
from PIL import ImageDraw
from .kalos import quarter,pin,threshold,patch,resident
from .plan import cells
from .pavillon import room,doors,furniture,note,rug,INK,GOLD,PALE
from .maisons import till,counter,tailor,mirror
from .districts import support
from .coronation import field_lines
from .richissime import U,D,L,R

doors("zone_89",("lumiose_plazas_south",14,16,D),("zone_90",5,8,L))
threshold("zone_90","zone_89",4,8,L)


def rack(p,x,y,shade):
    support(p,cells(x-1,y,x+1,y))
    p.depth.append(lambda pic:tailor(pic,x,y,shade))


def glass(p,*points):
    for x,y in points:
        support(p,{(x,y)})
        p.depth.append(lambda pic,x=x,y=y:mirror(ImageDraw.Draw(pic),x,y))


@quarter("zone_89",kind="inside")
def couture(p):
    p.data["name"]="时装沙龙・陈列室"
    pin(p,spawn=(14,14))
    room(p,(5,7,23,10),(7,5,22,14),(11,4,17,6),(13,15,15,16),
        windows=[(8,5,2),(13,4,3),(19,5,2)],tone=3,floor="promenade")
    rug(p,(12,10,16,14),(6,8,11,9),pattern=1)
    rug(p,(18,8,21,12),tone=2,pattern=2)
    furniture(p,("green",7,5),("green",22,5),("green",7,14),("green",22,14),
         ("shelf",12,5,5),("sofa",9,14,3),("sofa",18,14,3),("tea",19,12,2))
    rack(p,9,11,"#a5d78a")
    rack(p,19,8,"#5caed8")
    glass(p,(11,6),(17,6),(22,9))
    till(p,12,9,16)
    counter(p,(12,9,16,9))
    resident(p,14,8,"woman","接待员","高订试衣间在左边楼梯上去。多去街上逛逛，就算不买衣服也会认识不少人。")
    resident(p,21,11,"beauty","模特","参加完餐厅的对战，我就来这里看看新的配色。",L)
    note(p,9,11,"丝带和礼服按颜色排好，每个衣架上都贴着手写的小标签。")
    p.linking([(14,15),(14,10),(21,9),(11,7),(6,8)])


@quarter("zone_90",kind="inside")
def dressing(p):
    p.data["name"]="时装沙龙・试衣间"
    pin(p,spawn=(7,8),side1=(13,7))
    room(p,(4,7,11,9),(7,5,17,13),(12,4,15,4),(18,6,21,13),
         tone=3,windows=[(8,5,2),(12,4,3)],extra_wall=[(18,9,19,9),(21,9,21,9)])
    rug(p,(10,9,16,12),(5,7,9,8),tone=0,pattern=2)
    furniture(p,("shelf",12,5,3),("green",7,5),("green",21,6),("green",7,13),
         ("green",17,13),("desk",18,13,3),("sofa",12,13,3))
    rack(p,8,11,"#7ac67c")
    rack(p,18,7,"#4c9fb5")
    glass(p,(10,6),(16,6),(21,11))
    till(p,12,8,14)
    counter(p,(12,8,14,8))
    note(p,19,13,"这是用来收纳小配饰的盒子。买下的头饰会一直替客人保管。")
    resident(p,16,11,"clerk","店员助理","更衣镜在东边。需要试戴头饰，可以找柜台的店员。",U)
    p.linking([(5,8),(13,9),(17,8),(20,11)])


@quarter("battle_institute",kind="inside")
def institute(p):
    pin(p,spawn=(7,16),guest4=(7,12))
    room(p,(3,5,14,15),(5,4,12,4),(6,16,9,18),tone=2,windows=[(5,4,2),(11,4,2)])
    rug(p,(6,14,9,16),tone=0,pattern=1)
    field_lines(p,8,8,"#467893",41)
    furniture(p,("green",3,5),("green",14,5),("work",7,4,4),("pier",4,8),("pier",13,8),
         ("sofa",3,15,2),("sofa",12,15,3),("tv",12,12,3),("chart",3,12,2))
    till(p,6,13,9)
    counter(p,(6,13,9,13))
    resident(p,12,9,"scientist","评测员","考官在入口正前方。测验会连打五场，选伙伴时记得想好出场次序。",L)
    note(p,8,4,"墙上的显示器同时记录着双方面对面的动作。每场结束后，考官都要回放一次。")
    note(p,13,12,"对战模拟场　入场前请向柜台申请测验。")
    p.linking([(7,17),(7,14),(11,11),(8,7),(8,5)])


@quarter("zone_117",kind="inside")
def furfrou(p):
    p.data["name"]="多丽米亚修剪沙龙"
    pin(p,spawn=(7,13),guest4=(9,8))
    room(p,(3,5,14,12),(6,4,11,4),(5,13,11,13),(6,14,8,15),tone=3,
         windows=[(6,4,2),(10,4,2)],floor="promenade")
    rug(p,(6,10,10,13),tone=3,pattern=2)
    furniture(p,("green",3,5),("green",14,5),("shelf",8,5,2),("seat",5,7),("seat",12,7),
        ("tea",5,10),("sofa",3,12,3),("salon",12,10,2),("green",14,12))
    glass(p,(5,5),(12,5))
    till(p,8,9,10)
    counter(p,(8,9,10,9))
    resident(p,4,10,"lass","等候的客人","我的搭档一听到剪刀响，就会自己跳上镜子前的椅子。",R)
    note(p,12,10,"桌上有一把小梳子，梳齿间还缠着几根白毛。")
    p.linking([(7,14),(9,10),(5,6),(12,6)])


def case(p,x,y,goods,n=3):
    support(p,cells(x,y,x+n-1,y))
    def cabinet(pic):
        d=ImageDraw.Draw(pic)
        l=x*16;v=y*16;b=l+16*n-1
        d.rectangle((l,v-3,b,v+14),outline=INK,fill="#965d48")
        d.rectangle((l+2,v+10,b-2,v+12),fill="#cc9569")
        d.rectangle((l,v-9,b,v+8),outline=INK,fill="#5286a0")
        d.rectangle((l+2,v-7,b-2,v+6),outline="#ace3e4",fill="#80bdc7")
        for i in range(n):
            a=(x+i)*16+8
            idx=(x+y+i)%5
            tint=("#e57560","#fac35d","#926abe","#5b9076","#5083ca")[idx]
            if goods=="ball":
                d.ellipse((a-5,v-4,a+5,v+6),fill=PALE,outline=INK)
                d.pieslice((a-5,v-4,a+5,v+6),180,360,fill=tint,outline=INK)
                d.rectangle((a-1,v,a+1,v+2),fill=PALE,outline=INK)
                d.point((a-2,v-2),fill=PALE)
            elif goods=="stones":
                d.polygon([(a-5,v+1),(a-1,v-6),(a+5,v-3),(a+4,v+5),(a-1,v+6)],fill=tint,outline=INK)
                d.line((a-3,v+1,a,v-4,a+2,v-3),fill=GOLD)
                d.point((a-1,v+3),fill=PALE)
            elif goods=="herbs":
                d.ellipse((a-5,v,a+4,v+6),fill="#88594a",outline=INK)
                for s in [-1,1]:
                    d.ellipse((a+min(6*s,0),v-5,a+max(6*s,0),v+1),fill="#70ac5b",outline="#39634a")
                d.line((a,v+1,a,v-7),fill="#2d543f")
            else:
                d.rectangle((a-4,v-3,a+3,v+6),fill=PALE,outline=INK)
                d.rectangle((a-3,v,a+2,v+4),fill=tint)
                d.line((a,v-1,a+1,v-7,a+4,v-8),fill=INK)
        d.line((l+1,v-8,b-1,v-8),fill=PALE)
    p.depth.append(cabinet)


@quarter("herboriste",kind="inside")
def herbarium(p):
    p.data["name"]="药草店"
    pin(p,spawn=(7,13),side2=(7,7),side6=(12,11))
    room(p,(3,5,13,12),(5,13,11,13),(6,14,8,15),(11,4,14,8),tone=4,floor="plank",windows=[(3,5,2),(11,4,3)])
    rug(p,(6,9,8,13),pattern=1)
    furniture(p,("green",3,5),("shelf",6,5,3),("green",13,4),("green",3,12),
        ("green",13,12),("work",11,6,3))
    till(p,5,8,9)
    counter(p,(5,8,9,8))
    case(p,3,10,"herbs",2)
    case(p,10,9,"herbs",3)
    resident(p,10,11,"old_woman","顾客","这些药草很管用。可我家那孩子一闻到苦味，耳朵就耷拉下来了。",U)
    from .craft_tables import apothecary
    p.depth.append(apothecary)
    note(p,7,5,"浅色抽屉里装着甜味的根，深色的那排放着苦叶。")
    note(p,12,6,"捣药用的研钵，里面还剩一点细细的药粉。")
    p.linking([(7,14),(7,9),(12,12),(12,7)])


@quarter("stone_emporium",kind="inside")
def stones(p):
    pin(p,spawn=(7,13),side1=(11,7))
    room(p,(3,5,14,12),(5,13,10,13),(6,14,8,15),(4,4,12,4),
          tone=2,windows=[(7,4,2)],floor="quay")
    rug(p,(6,10,9,13),pattern=2)
    furniture(p,("green",3,5),("green",14,5),("shelf",4,4,3),("shelf",10,4,3),("green",14,12))
    till(p,4,8,6)
    till(p,10,8,12)
    counter(p,(4,8,6,8),(10,8,12,8))
    case(p,3,11,"stones")
    case(p,10,11,"stones")
    note(p,11,11,"圆石中浮着一条彩带。右边的收藏家会告诉你，哪些伙伴能跟它产生共鸣。")
    resident(p,5,7,"clerk","进化石店员","水之石、火之石和叶之石都在这边。")
    p.npcs[-1].update(shop=True,counter_goods=[dict(name=s+"之石",category="other",price=2100)for s in "火水叶"])
    p.linking([(7,14),(5,9),(11,9),(7,6)])


@quarter("zone_122",kind="inside")
def juice(p):
    p.data["name"]="树果果汁馆"
    pin(p,spawn=(6,12))
    room(p,(2,5,14,11),(5,12,8,14),(5,4,10,4),tone=4,windows=[(5,4,2),(9,4,2)])
    rug(p,(5,9,8,11),pattern=1)
    furniture(p,("green",2,5),("green",14,5),("green",2,11),("green",14,11),
         ("seat",4,10),("tea",3,10),("sofa",10,11,3),("tea",11,9))
    case(p,3,5,"drinks",2)
    case(p,11,5,"drinks")
    till(p,4,7,6)
    till(p,9,7,11)
    counter(p,(4,7,6,7),(9,7,11,7))
    for x,gfx,text,tag in [(5,"man","现榨柜员","ready"),(10,"woman","调配师","blend")]:
        resident(p,x,6,gfx,text,"让伙伴尝一杯果汁吧。")
        p.npcs[-1]["lumiose_trade"]=tag
    note(p,11,9,"喝完的杯子要送回柜台。左边卖现成果汁，带两颗树果到右边可以自己调一杯。")
    p.linking([(6,13),(5,8),(10,8),(12,9)])


@quarter("zone_148",kind="inside")
def balls(p):
    p.data["name"]="精灵球专卖店"
    pin(p,spawn=(7,13))
    room(p,(3,5,13,12),(6,13,9,15),(6,4,10,4),tone=0,floor="promenade",windows=[(4,5,2),(11,5,2)])
    rug(p,(6,9,9,13),pattern=1)
    furniture(p,("green",3,5),("green",13,5),("shelf",7,4,3),("green",3,12),("green",13,12))
    case(p,3,8,"ball",2)
    case(p,11,8,"ball",3)
    case(p,11,11,"ball",2)
    till(p,6,8,9)
    counter(p,(6,8,9,8))
    resident(p,7,7,"clerk","精灵球店员","要带些什么球去旅行？")
    p.npcs[-1].update(shop=True,lumiose_balls=True)
    resident(p,5,11,"lass","女学生","不同的伙伴适合不同的球。","right")
    p.npcs[-1]["lumiose_trade"]="gift"
    note(p,12,11,"第一回合试试先机球，持久战轮到计时球。黄昏后或在洞窟里，可以选黑暗球。")
    p.linking([(7,14),(6,11),(7,9),(12,9)])


@quarter("zone_125",kind="inside")
def introvert(p):
    p.data["name"]="内向咖啡馆"
    pin(p,spawn=(7,13),guest5=(12,9))
    room(p,(3,5,14,12),(6,13,9,15),tone=1,windows=[(4,5,2),(10,5,3)],
        extra_wall=[(10,8,10,10)])
    rug(p,(6,10,9,13),pattern=1)
    rug(p,(11,7,13,11),tone=3,pattern=2)
    furniture(p,("green",3,5),("shelf",6,5,3),("sofa",11,6,3),("green",14,5),
        ("green",3,12),("tea",4,10),("seat",5,10),("tea",13,9),("green",14,12))
    till(p,4,8,7)
    counter(p,(4,8,7,8))
    resident(p,5,7,"clerk","咖啡师","拐过隔板，能找到一张安静的桌子。喜欢一个人想事情的客人会坐在那儿。")
    note(p,4,10,"杯垫上写着「说不出口的心事，可以先写在这里」。")
    p.linking([(7,14),(5,9),(11,11),(12,10)])
