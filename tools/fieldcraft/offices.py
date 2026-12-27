"""Castelia and Driftveil. Each shaft has one pair of matching pads.
An intermediate floor has independent up and down doors. Do not project
any trainer, item, sign or visitor on the one-tile receiving apron.
"""
from .family import dress,host
from .habitation import each,INK,GOLD,PALE,WOOD
from .districts import guests


def doors(p):
    shaft={}
    for w in p.warps:
        if w.get("source_warp")!="elevator":continue
        here=tuple(w["at"])
        dest=w["to"]
        x,y=dest.get("arrival_from",dest["at"])
        dest.update(at=[x,y+1],facing="down",arrival_from=[x,y])
        w["settled"]=True
        shaft[here]=dest["map"]
    # Publish the same list on the very first compilation, even if
    # the source maps still place travellers inside the elevator.
    p.arrivals=(p.arrivals-set(shaft))|{(x,y+1)for x,y in shaft}
    p.data["clear_entries"]=sorted(set(map(tuple,p.data.get("clear_entries",[])))|{(x,y+1)for x,y in shaft})
    return shaft


def lintel(d,x,y,rising):
    u,v=x*16,y*16
    key="#7de2ba" if rising else "#edac6f"
    d.rectangle((u,v-29,u+15,v+12),fill="#486276",outline=INK)
    d.rectangle((u+1,v-28,u+14,v-19),fill=INK,outline="#9da7b1")
    for k in range(3):
        j=v-26+k*2 if rising else v-22-k*2
        d.line((u+7-k*2,j,u+8+k*2,j),fill=key,width=2)
    d.rectangle((u+1,v-18,u+14,v+3),fill="#202332")
    for a in [u+1,u+12]:
        d.rectangle((a,v-17,a+2,v+1),fill="#9bacb9")
        d.line((a+1,v-17,a+1,v+1),fill="#e8eac9")
    d.rectangle((u,v+2,u+15,v+15),fill="#687a8d",outline=INK)
    for a in [4,8,12]:d.line((u+1,v+a,u+14,v+a),fill="#b5c8ce")
    for h in [6,11]:
        a=v+h
        delta=-3 if rising else 3
        line=[(u+4,a),(u+7,a+delta),(u+8,a+delta),(u+11,a)]
        d.line(line,fill=INK,width=4)
        d.line(line,fill=key,width=2)
    for a in (u,u+14):d.line((a,v+2,a,v+14),fill="#f2db93",width=2)


def level(mid):
    if mid.endswith("plasma"):return 48
    return int(mid.rsplit("_",1)[-1])


def lamps(p):
    shaft=doors(p)
    n=int(p.data["unova_zone_id"])
    def lit(pic,d,theme):
        if 44<=n<=61 or n==494:
            from .calling_cards import floor,plaque
            floor(pic,d,theme,n,p.region=="b2")
            if shaft:
                level_no=3 if n in (46,494) else 1 if n in FRONTS else 2
                plaque(d,min(shaft)[0]*16-14,level_no)
        for (x,y),dest in sorted(shaft.items()):
            lintel(d,x,y,level(dest)>n)
    return lit


# The entrances on each street are paired with a different landmark
# on the corresponding floor. Names give the same bearing on both visits.
FRONTS={
 44:("对战公司",2,"前台旁的绿灯通往办公区。上楼后还有一部绿灯电梯，可以继续去顶层。",
    ["欢迎来到对战公司。绿灯是上行，橙灯是下行。","你会在楼上遇到不少想对战的人。","进门后先看楼层指示灯。","我刚从楼上下来，好险！"]),
 47:("海风公寓",1,"楼上的共用起居室面向港湾。北面的电梯直达。",
    ["住户把多余的椅子都搬到楼上去了。"]),
 49:("东街会客厅",3,"窗畔的沙发留给访客。想去上层，从北边的绿灯门进入。",
    ["搭电梯上楼就能到会客层。","我来这里等一位老朋友。","我家孩子喜欢这扇能看见港口的窗。"]),
 54:("访客中心",4,"向上是休息层。访客请照顾好自己的伙伴，进门时不要堵在电梯口。",
    ["走了一天，终于有个地方可以坐坐。","楼上的座位比较安静。","要去海边，顺着街道往南走。","我在等从港口下船的朋友。"]),
 56:("道馆街·西楼",3,"站在大厅往窗外看，能看见街对面的飞云道馆。",
    ["这里是道馆街。电梯旁留有上层导览。","想查奖牌资料的话，上楼就是。","这栋楼的旧照片还挂在楼上。"]),
 58:("名片交换所",2,"公告板上的名片按来访的地区排列，右边一整栏都贴满了。",
    ["我想认识从海那边来的训练家。","我只收印着当地花纹的名片。","新登记的朋友，坐下喝杯茶吧。","我的笔快用完了。","从这里出去还可以继续向北走。"]),
 60:("对战沙龙",0,"上层的圆桌旁经常有训练家交流。请从北面的绿灯门上楼。",
    ["看对战的时候也想上场试试！","楼上那场对战结束了吗？","我正准备给伙伴们做点心。"]),
}
FLOORS=[44,45,46,47,49,50,54,55,56,57,58,59,60,61]


@each(FLOORS+["castelia_plasma"],FLOORS+[48,494])
def castelia(p):
    n=int(p.data["unova_zone_id"])
    late=p.region=="b2"
    shaft=lamps(p)
    if n==61 and not late:
        for r in p.data["unova_cast"]+p.npcs:
            if r["at"]==[6,3]:r["at"]=[8,4]
    if n==57 and late:
        for r in p.data["unova_cast"]:
            if r["model"]==360:r["at"]=[12,5]
    if n in FRONTS:
        title,hue,blurb,people=FRONTS[n]
        if n==56:
            if late:
                title="奖牌事务所"
                blurb="往上到奖牌事务所，再搭右侧电梯可以去顶楼。登记台不在道馆里。"
            else:
                title="道馆街·空楼"
                # The residents and the fighter group never occupy the same address.
                guests(p,"u1_port","u1_munna_back",[
                    (8,9,92,"right","艾莉丝","我在这边陪着白露。亚堤就在左边。"),
                    (5,5,98,"down","等离子队队员","你们竟然找到这里来了。"),
                    (9,5,99,"down","等离子队队员","不许再往前走！")])
        pieces,mat={
            44:([("work",9,2,3),("leaf",13,2),("books",1,2,2),("tea",10,8,2),("sofa",1,7,3),("leaf",5,11),("leaf",9,11,2)],(5,4,8,9)),
            47:([("chart",1,2,3),("tank",10,2,3),("tea",10,6,2),("sofa",9,8,3),("books",1,9,2),("leaf",12,11)],[(8,5,12,9),(2,4,5,7)]),
            49:([("gallery",9,2,3),("leaf",1,2),("books",1,8,2),("sofa",2,10,2),("sofa",9,10,3),("tea",11,9,2),("leaf",5,11,1)],[(8,7,12,10),(1,8,4,10)]),
            54:([("chart",1,2,3),("tank",9,2,3),("leaf",13,2),("sofa",2,5,3),("tea",3,7,2),("leaf",12,9,2),("drawers",9,8,3)],(1,4,5,8)),
            56:([("work",1,2,3),("gallery",11,2,3),("books",1,6,3),("sofa",11,7,3),("leaf",2,11),("leaf",11,11,2)],(4,4,10,10)),
            58:([("work",10,2,3),("books",1,2,2),("tea",9,6,2),("sofa",1,9,2),("leaf",8,10),("leaf",13,10,1)],(8,4,12,8)),
            60:([("tv",10,2,3),("work",1,2,2),("tea",7,6,3),("sofa",10,9,3),("leaf",2,9,1),("leaf",4,11)],(6,5,10,9)),
        }[n]
        dress(p,"飞云市·"+title+" 大厅",(1,2,13,11),hue,mat,pieces,blurb,service=host(people,"访客"),details=shaft,windows=[])
        if n==56 and not late:
            p.data["unova_staging"]={"u1_munna_back":{"story":[6,9],"guest1":[7,5],"guest2":[9,9]}}
        return
    title,hue,blurb,people,pieces,mat={
        45:("对战公司·业务层",2,"北面左边的电梯去顶层，右边的返回大堂。训练家们会在桌旁等你。",
            ["今天的访客身手不错。","办公桌间的通路要留给来挑战的训练家。","等同事回来，我也要打一场。"],
            [("work",9,2,3),("books",1,2,2),("tea",2,6,3),("drawers",9,7,3),
             ("work",3,10,2),("tea",9,11,2),("leaf",1,13)],[(5,4,8,8),(5,10,8,13)]),
        46:("对战公司·顶层",2,"对战记录簿摊在桌上，最后一栏是当天最精彩的一场。",
            ["想找下楼的电梯？看北边的橙灯。","站在顶层，连桥都显得小了。"],
            [("books",1,2,3),("gallery",8,2,3),("tea",7,6,3),("work",11,10,3),
             ("sofa",2,8,3),("leaf",1,14),("leaf",13,14,1)],(5,5,10,8)),
        48:("海风公寓·起居室",1,"访客登记簿里夹着一张从港口带回来的老明信片。",
            ["从这里可以看到海上的船。","晚上一到，远处全是星星点点的灯。","搬来的时候，我还带了一盆小花。",
             "楼下的客厅也能看见海。","我在等今天的报纸。","我喜欢来这里听大家讲不同的地方。","窗边那张椅子可以坐。"],
            [("books",2,2,3),("tank",8,2,3),("tea",9,6,3),("sofa",9,8,3),("tea",2,9,2),
             ("leaf",1,14),("leaf",13,14,1)],[(8,5,12,9),(1,8,5,11)]),
        50:("东街·会客层",3,"壁画里，一条栈桥在黄昏时从港口伸向海面。",
            ["每张画的光线都不一样。","这扇窗下正好是迎客的长街。","最热闹的时候，所有椅子都坐满了。"],
            [("gallery",1,2,3),("chart",8,2,3),("books",13,6),("sofa",2,9,3),("tea",3,7,2),("bed",12,13),("drawers",12,10,1),
             ("sofa",9,8,3),("leaf",1,14)],[(1,6,5,10),(8,6,11,9)]),
        55:("访客中心·休息层",4,"抱枕的背面绣着访客的名字。有人留下了一片绿色的羽毛。",
            ["白天在市中心走得太久了，坐下歇一会吧。"],
            [("sofa",1,6,3),("tank",1,2,3),("tv",10,2,3),("tea",4,8,2),("bed",1,12),
             ("bed",12,12),("leaf",9,10,2),("sofa",9,6,3)],[(3,6,7,10),(8,5,12,8)]),
        57:("奖牌事务所" if late else "道馆街·空楼上层",3,
            "奖牌陈列在装有玻璃门的橱柜里。往上的电梯在右侧，左侧可以回到大堂。" if late else
            "资料已经封存，架子上还能看到原先摆放东西的痕迹。",
            ["奖牌在收纳盒里也能查看。","我在整理登记表。","只要出门走走，就会有新的发现。","这里的玻璃柜可真难擦。"],
            [("gallery",1,2,3),("tv",11,2,3),("books",1,6,3),("tea",6,7,3),("books",11,11,3),
             ("sofa",3,12,3),("leaf",1,14,1)],(4,5,10,10)),
        59:("名片交换所·访客室",2,"名片盒里的隔板已经不够用了。角落的几张写着很远的地名。",
            ["今天收到了手写的名片。","我去过好几个地区，最喜欢的还是这里。"],
            [("work",9,2,3),("books",1,2,3),("tea",4,7,3),("sofa",10,10,3),("leaf",1,14),
             ("books",6,13,2)],(3,5,8,9)),
        61:("对战沙龙·交流层",0,"战术笔记摊开在大屏幕旁。每一队都得给对手留出进出场的路。",
            ["有空可以来看看我的队伍。","气氛热烈的时候，从楼下都能听见掌声。","这场对战让我学到不少。",
             "搭电梯下去就是沙龙大厅。","要和不同地区的伙伴一起练习。","我想试一试新的组合。",
             "坐在这儿也能看到全场。","要是彼此站得太近，旁边的伙伴就没地方施展了。"],
            [("tv",2,2,3),("chart",9,2,3),("tea",5,8,3),("sofa",10,7,3),("leaf",1,13),("leaf",13,14,2)],
             [(4,6,8,9),(8,10,12,13)]),
        494:("奖牌事务所·资料室",3,"资料页上画着一枚又一枚奖牌的轮廓。右下角有小小的编号。",
            ["我们把每一枚奖牌的来历都记下来。","奖牌是旅行的回忆。","我在找这份表格的上一版。"],
            [("books",1,2,3),("books",10,2,4),("work",2,6,3),("work",10,6,3),("tea",6,10,3),("leaf",1,14),("leaf",13,14,1)],(5,8,10,12))
    }[n]
    dress(p,"飞云市·"+title,(1,2,13,14),hue,mat,pieces,blurb,service=host(people,"来访者"),details=shaft,windows=[])



@each([],[100,101,102,103,543,544,545,546,547,548,549,550])
def harbour(p):
    n=int(p.data["unova_zone_id"])
    shaft=lamps(p)
    upper=n>=543
    idx=(n-543)//2 if upper else n-100
    last=upper and not n%2
    title,hue,blurb=[
        ("红砖馆",0,"红色碎片可以交给大厅里的招式教学者。"),
        ("港景楼",2,"顶层的观景窗朝着帆巴吊桥。"),
        ("矿工之友",1,"中层书架上收录了许多有关矿石的资料。"),
        ("商旅会馆",5,"商人们在楼上歇脚，讨论明天的集市。")][idx]
    level_name="顶层" if last else "中层" if upper else "大厅"
    # Distinguish the two elevator calls on intermediate floors. At the
    # top the only cabin always faces down.
    note=blurb+("电梯下去是中层。" if last else "左侧上行，右侧下行。" if upper else "搭乘左侧绿灯电梯上楼。")
    if not upper:
        pieces=[("register",6,4,3),("books",11,2,3),("leaf",4,2),("leaf",1,12,1),("leaf",13,12,2),
                ("sofa",9,10,3),("tea",9,8,2)]
        carpet=[(9,7,12,11),(6,5,8,7)]
        visitors=[("前台",note),("商旅","前台替人保管行李。我要到这里住上几天。"),
            ("常客","以前港边还没这么多高楼。"),("客人","从这里去集市很近。")]
    else:
        visitors=host({
            543:["这家旅馆的墙砖，和我收集的碎片颜色真像。"],
            544:[],545:["我一进屋就去拉开窗帘。","站在这里能看到整座桥。"],546:["出海时，我会回头看看顶楼的灯。"],
            547:["这块石头是在矿山深处捡到的。","矿工们最清楚哪条路好走。","这幅剖面图每年都得更新。"],
            548:["以前，我也在矿里干过活。","我喜欢看石头里的结晶。"],
            549:["要把货送过吊桥，先打听一下开桥的时间。","下午去市场转转，摊位上的货总在变。"],550:[]
        }[n],"房客")
        pieces,carpet={
            543:([("work",10,2,3),("books",4,2,3),("sofa",8,10,3),("tea",7,8,2),("bed",1,5),("leaf",12,11,1)],(6,6,11,11)),
            544:([("gallery",10,2,3),("books",4,2,3),("bed",1,10),("bed",12,10),("tea",6,7,2),("leaf",13,5)],(4,5,9,9)),
            545:([("chart",7,2,3),("tea",6,7,3),("sofa",6,9,3),("tank",1,6,3),("leaf",11,11,2),("leaf",1,11)],(5,6,9,10)),
            546:([("chart",10,2,3),("tv",4,2,3),("sofa",8,7,3),("tea",8,5,2),("bed",1,10),("bed",12,10)],(7,4,11,8)),
            547:([("books",10,2,3),("books",4,2,4),("work",4,6,3),("tea",9,7,3),("sofa",5,11,3),("leaf",13,11)],(8,6,12,9)),
            548:([("gallery",5,2,4),("work",10,2,3),("tea",5,7,2),("sofa",9,9,3),("bed",1,10),("leaf",12,6)],(4,6,8,9)),
            549:([("work",6,2,3),("books",11,2,2),("tea",9,6,3),("sofa",2,10,3),("leaf",1,4,1),("leaf",12,11)],(8,5,12,8)),
            550:([("chart",9,2,3),("bed",1,9),("bed",12,9),("tea",6,7,3),("tv",5,2,2),("leaf",1,12,2),("leaf",13,12,2)],(5,5,9,9)),
        }[n]
    def window(pic,d,theme):
        shaft(pic,d,theme)
        # A navy port pennant and a badge in the colour of this hotel.
        x=9 if not upper else 3
        d.polygon([(x*16+2,5),(x*16+14,5),(x*16+14,25),(x*16+8,20),(x*16+2,25)],
                  fill=theme[2],outline=INK)
        d.rectangle((x*16+6,9,x*16+10,13),outline=GOLD)
        from .hearthpieces import harbor
        if not upper:harbor(pic,d,idx,theme)
    if not upper:
        # The actor banks do not put reception first in the port and
        # miners' hotels. Bind the role to the desk in all four lobbies.
        desk=[a for a in p.npcs if a.get("unova_gfx")==76]
        assert len(desk)==1,p.id
        guests_in_hall=[a for a in p.npcs if a not in desk]
        for person,(label,line) in zip(desk+guests_in_hall,visitors):
            person.update(name=label,lines=[line])
        desk[0].update(facing="down",at=[7,3])
        for actor in p.data["unova_cast"]:
            if actor.get("model")==76:actor["at"]=[7,3]
        visitors=[]
    dress(p,"帆巴市·"+title+level_name,(1,2,13,12),hue,carpet,pieces,note,service=visitors,
          windows=[10] if not upper else [],details=window,spawn=None if upper else (7,12))
    if not upper:
        counter=p.fixed.copy()
        counter[:,:]=False
        counter[4,7]=True
        p.data["physics"].update(counter=counter.astype(int).tolist(),authored_counters=True)


@each([42,43,53])
def culture(p):
    n=int(p.data["unova_zone_id"])
    if n==42:
        def gallery(pic,d,theme):
            from .galleria import print_art
            from PIL import Image
            pic.paste(print_art(0,p.region=="b2").resize((42,15),Image.Resampling.NEAREST),(115,20))
            for x,y,i in [(4,7,0),(9,4,1),(8,9,2)]:
                a,v=16*x+15,16*y+1
                d.rectangle((a-8,v-1,a+8,v+7),fill="#a7b7c5",outline=INK)
                d.ellipse((a-6,v-12,a+6,v+3),fill=("#db955c","#679796","#b66270")[i],outline=INK)
                d.arc((a-3,v-10,a+3,v),140,300,fill=PALE,width=2)
                if i!=1:
                    d.rectangle((a-3,v-15,a+3,v-9),fill=("#e69660","#679796","#c4727e")[i],outline=INK)
                    d.ellipse((a-5,v-16,a+5,v-12),fill=WOOD,outline=GOLD)
                d.line((a-4,v-2,a,v-5,a+4,v-2),fill=GOLD)
                d.rectangle((a-4,v+7,a+4,v+10),fill=PALE,outline=WOOD)
        dress(p,"飞云市·艺廊",(1,2,12,11),3,[(2,6,5,9),(7,4,10,7),(7,8,10,10)],
            [("gallery",2,2,2),("chart",7,2,3),("drawers",4,7,2),("drawers",9,4,2),
             ("drawers",8,9,2),("leaf",1,11,2),("leaf",12,11)],
            "今日展览以港口为题，陶器表面的釉色取自早、中、晚三个时刻的海水。",
            service=host(["我在给下一场展览挑选作品。","阳光一变，陶器上的蓝色就完全不同。",
                "釉色要经过火烧才会显出来。","快看，花瓶上有桥的倒影。","我在等夜景那幅画。"],"参观者"),details=gallery)
    elif n==43:
        from .galleria import workshop
        workshop(p)
    else:
        def counter(pic,d,theme):
            for u in (2,5,8):
                a=u*16+4
                d.ellipse((a+1,31,a+10,37),fill=WOOD)
                d.rounded_rectangle((a+1,26,a+9,34),2,fill=PALE,outline=INK)
                d.line((a+3,29,a+7,29),fill="#924f40",width=2)
                d.line((a+5,24,a+4,22,a+6,20),fill="#f1ddaf")
            # Floor stand to the right of the instructor.
            d.ellipse((110,65,126,77),fill="#a85432",outline=INK)
            d.ellipse((115,60,127,71),fill="#db8f4a",outline=INK)
            d.line((119,69,129,48),fill=WOOD,width=4)
            d.line((119,69,129,48),fill=PALE)
            d.ellipse((116,66,120,70),fill=INK)
        dress(p,"飞云市·小巷咖啡馆",(1,1,9,9),5,(3,4,7,6),
              [("drawers",2,2,7),("tea",2,6,2),("tea",7,7,2),("leaf",9,9,1),("leaf",1,9),("drawers",7,4,1)],
              service=host(["从后门送进来的咖啡豆刚刚烘好。","小舞台正中是吉他手的位置。","我来这儿，只为等他转身拨弦的那一刻。","杯子都快空了，再坐一会儿吧。"],"常客"),
              subjects=[((7,4),"琴架上挂着一张字条，想让美洛耶塔学会古老之歌，请找台上的吉他手。")],
              spawn=(5,8),details=counter)
