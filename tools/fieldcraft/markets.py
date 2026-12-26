"""Merchandise, stall fronts and the public walk. Districts, not random signs."""
from .furniture import stem
from .tiles import STONE, WET

# Identify a stand by its mouth, not its position in the draw stack.
# Text is on the little price card. No freestanding signs in the queue.
STANDS={
    "hauoli":{
        (54,26):("shells","有一格空着的小木盒。上面贴着张纸，写着「这里收购特别的金珠」。"),
        (65,27):("fruit","价签上印着三棵小树。右手边的阿姨正忙着给树果称重。"),
    },
    "heahea":{
        (52,25):("herbs","货签写着「欧哈纳牧场，送往可霓可市香料摊」。"),
        (27,31):("shells","这一盘是沙滩上捡的贝壳。最大的那枚里，能听到船的汽笛声。"),
        (33,31):("juice","冷饮箱空了。纸条上写着「搬货去啦，买树果请往东边的码头走」。"),
        (50,31):("fruit","右手边扎着红绳的那筐要上船，其他的都可以挑。"),
        (60,10):("loom","几条湿漉漉的花手巾晾在架子上。标签上绣着「听涛酒店」。"),
    },
    "konikoni":{
        (17,27):("herbs","元气粉、万能粉和元气根，都是苦的药。柜台西端的香料商负责称量。"),
        (32,34):("shells","柜里有两颗颜色很像的石头。展签上画着西边宝石店的尖屋顶。"),
        (23,39):("buns","翻开的食谱上有一圈油渍。最后一行写着「离火后，趁热裹糖」。"),
        (30,27):("loom","两件一样的围裙叠在一起。一条绣着摊主的名字，另一条只有两个小黑点。"),
        (41,43):("tea","茶杯底下压着一张合照，背面盖着北边摄影俱乐部的印章。"),
    },
    "royal":{
        (19,27):("juice","散场后想去西南出口，可以沿西边的小路走，不用挤中间的桥。"),
        (24,51):("fruit","摊上放着四只篮子。红的、蓝的、绿的……黄篮子里的全卖光了。"),
        (56,35):("buns","马拉萨达刚出锅时最香。纸袋上印着一个小小的拳击手套。"),
        (68,56):("loom","架上挂着应援手巾，四种颜色各占一角，正好围成一座擂台。"),
        (13,38):("herbs","摊主给这盆薄荷搭了个遮阳棚。叶子摸起来凉凉的。"),
        (21,55):("juice","箱子里的冰还没化。送货单上写着「皇家巨蛋西侧，池塘边的冷饮摊」。"),
        (56,25):("shells","一串贝壳风铃在响。小牌上画着通往东边喷泉的箭头。"),
        (74,40):("fruit","果篮下面压着超市的收据。背面画着从这里往南绕到正门的路。"),
    },
    "malie":{
        (7,19):("tea","壶边的竹签上刻着「西行去十号道路，东行过红桥看庭园」。"),
        (43,15):("buns","茶香里夹着一股甜味。马拉萨达的纸袋上印着月亮。"),
    },
    "heahea_beach":{(16,8):("tea","茶壶压着一张防水地图。去大浪海滩往西，去乌拉乌拉海滩往南。")},
    "malie_garden":{
        (54,55):("tea","摊上摆着两杯同样的茶。一杯还冒着热气，另一杯里飘着花瓣。"),
        (78,39):("tea","沿着东岸木栈道慢慢走，就能在水里看到红门的倒影。"),
        (38,30):("tea","竹帘上写着「请把杯子留在茶摊，别带到桥上去」。"),
    },
}

STOCK={
    "卖水果的阿姨":[("橙橙果",80,"oran"),("桃桃果",80,"pecha"),("樱子果",80,"cheri")],
    "香料商":[("元气粉",500),("万能粉",450),("元气根",800)],
    "冷饮摊主":[("美味之水",200),("劲爽汽水",300),("柠檬汁",350)],
}


def outfit(p):
    p.stands=STANDS.get(p.id.removeprefix("alola_"),{})
    if not p.stands:return
    if p.id=="alola_royal":p.sheets["res://assets/street_layers/furnishings/stock.png"]=small_goods()
    actual={(x,y) for key,x,y,_ in p.props if stem(key) in ("market_canopy","stall","tea")}
    if actual!=set(p.stands):raise ValueError((p.id,"wrong stall",actual^set(p.stands)))
    for (x,y),(style,note) in p.stands.items():
        # The east tea house is beside the railing of the wooden walkway.
        at=[x-1 if p.id=="alola_malie_garden" and x==78 else x,y]
        p.objects.append(dict(kind="sign",at=at,reading=True,market=style,text=note))
    for n in p.npcs:
        if n["name"] in STOCK:
            rows=[]
            for name,price,*berry in STOCK[n["name"]]:
                item=dict(name=name,price=price,category="berry" if berry else "heal")
                if berry:item["berry"]=berry[0]
                rows.append(item)
            n.update(shop=True,counter_goods=rows,stallholder=True)


def inspect(p):
    if not p.stands:return
    open_walk=p.flood(p.cast|p.warpcells,roads=True)
    for x,y in p.stands:
        front={(u,y+1) for u in range(x-2,x+3)}
        if len(front & open_walk)<2:p.problems.append(("stall front cut off",x,y))
        for u in range(x-2,x+3):
            for v in (y-1,y):
                if p.terrain((u,v)) in WET | STONE.keys() or (u,v) in p.fences:
                    p.problems.append(("unstable counter",u,v))
    for o in p.objects:
        if "market" not in o:continue
        x,y=o["at"]
        if (x,y+1) not in open_walk:p.problems.append(("display unreachable",x,y))
    for n in p.npcs:
        if not n.get("stallholder"):continue
        x,y=n["at"]
        if not any(v+1==y and abs(u-x)<=2 for u,v in p.stands):
            p.problems.append(("vendor without stall",n["name"]))
        if (x,y+1) not in open_walk:p.problems.append(("no space to order",n["name"]))



def small_goods():
    """Six icon slots for the inventory and the same goods at a counter."""
    from PIL import Image
    from .street_details import board,SEA,BRASS,BERRY,SPRING,FLINT,STRIPE,IRON,REED,LIGHT,CANE
    strip=Image.new("RGBA",(144,24))
    for i,c in enumerate((SEA,BERRY,BRASS,SPRING,SEA,CANE)):
        im,d=board(24,24)
        d.ellipse((3,19,21,22),fill=(36,46,59,64))
        if i<3:
            # Faceted water, a rounded pop bottle, citrus juice.
            if i==0:
                d.rounded_rectangle((6,6,17,21),radius=2,fill=c[3],outline=IRON)
                d.rectangle((8,4,15,6),fill=c[3],outline=c[0])
                d.line((7,17,7,19,14,19),fill=c[2])
                d.line((10,5,10,8),fill=c[4],width=2)
            else:
                d.polygon([(9,2),(14,2),(14,6),(18,10),(18,19),(16,21),(7,21),
                           (5,19),(5,10),(9,6)],fill=c[1],outline=IRON)
                d.polygon([(10,4),(13,4),(13,6),(17,11),(15,19),(7,19),(6,11),(10,6)],fill=c[3])
                d.line((8,10,11,6),fill=LIGHT,width=2)
            d.rectangle((8,1,15,4),fill=c[2],outline=IRON)
            d.line((10,2,13,2),fill=LIGHT)
            d.rectangle((6,10,17,17),fill=LIGHT,outline=c[0])
            d.line((7,16,16,16),fill=c[4])
            if i==0:
                d.polygon([(12,11),(14,14),(13,15),(10,15),(9,14)],fill=SEA[2])
            elif i==1:
                for x,y in ((8,12),(12,13),(14,11)):
                    d.rectangle((x,y,x+1,y+1),fill=BERRY[2])
            else:
                d.ellipse((9,11,14,15),fill=BRASS[3],outline=BRASS[2])
                d.line((13,11,15,10),fill=SPRING[2],width=2)
            d.line((8,17,8,18),fill=c[4])
        elif i==5:
            for a in [(11,9,5,15,2,16),(10,10,10,17,7,21),(13,10,18,14,17,19,19,20)]:
                for w,col in ((5,IRON),(3,REED[2]),(1,CANE[4])):d.line(a,fill=col,width=w)
            d.ellipse((7,7,16,15),fill=CANE[2],outline=REED[0])
            d.line((9,12,12,10),fill=CANE[4],width=2)
            for u,v in [(4,3),(13,1),(19,4)]:
                d.polygon([(11,9),(u-2,v+3),(u,v),(u+3,v+1),(13,9)],fill=SPRING[3],outline=SPRING[0])
                d.line((12,8,u,v+2),fill=SPRING[2],width=2)
        else:
            d.polygon([(8,6),(6,2),(10,3),(12,1),(15,3),(18,2),(15,7),(20,13),
                       (20,18),(17,21),(6,21),(3,18),(3,13)],fill=c[1],outline=IRON)
            d.polygon([(8,8),(14,8),(18,15),(15,19),(6,19),(4,14)],fill=c[2])
            d.line((5,15,9,9),fill=c[3],width=2)
            d.line((8,6,15,6),fill=CANE[3],width=2)
            d.line((14,7,18,4),fill=CANE[4])
            if i==4:
                d.line((12,11,12,17),fill=LIGHT,width=3)
                d.line((9,14,15,14),fill=LIGHT,width=3)
            else:
                d.polygon([(9,16),(10,12),(15,11),(14,15)],fill=LIGHT)
                d.line((8,17,13,13),fill=c[4])
        strip.alpha_composite(im,(i*24,0))
    return strip
