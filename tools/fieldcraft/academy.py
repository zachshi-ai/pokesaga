"""Service counters, converted warehouses, museum exhibits and school circulation."""
from PIL import Image,ImageDraw
from .plan import ROOT,cells
from .family import dress,host,anchors,floor_walk
from .habitation import (each,init,PALETTES,INK,WOOD,PALE,GOLD,carpet,exhibit,
                         trim_room,doormat,stair,leaf,furnish,footprints,casement)
from .native import coords


def inside(p,x,y,gfx,who,line,face="down"):
    # Add before furnishing. dress() checks for collisions and a place to
    # stand next to the host, and reserves them during route verification.
    if any(n["at"]==[x,y]for n in p.npcs):raise ValueError((p.id,"stacked",x,y))
    p.npcs.append(dict(at=[x,y],unova_gfx=gfx,name=who,facing=face,lines=[line],
                       local_id="district_%d_%d"%(x,y),street_resident=True))


def doorway(d,x,y,south=False):
    a=x*16;b=y*16
    d.rectangle((a-1,b-8,a+16,b+15),fill="#24263c",outline=INK)
    for u in (a-3,a+16):
        d.rectangle((u,b-7,u+2,b+15),fill=GOLD,outline=WOOD)
    for v in (b+4,b+10):
        s=1 if south else -1
        d.line((a+3,v-s*2,a+8,v+s*2,a+13,v-s*2),fill=PALE,width=2)
    d.line((a,b+15,a+15,b+15),fill=GOLD)


def shutter(pic,d,theme):
    a,v=11*16,3*16
    d.rectangle((a-1,v-7,a+15,v+15),fill="#202a3d",outline=INK)
    for i in range(4):
        d.line((a-2,v-8+i*2,a+15,v-8+i*2),fill=("#6686a5","#99bcce")[i%2])
    for x in (a+3,a+9):d.line((x,v+3,x+4,v+8,x,v+13),fill=PALE,width=2)


@each([21,22,23,24,25,26])
def warehouses(p):
    late=p.region=="b2"
    n=p.data["unova_zone_id"]
    from .workbench import warehouse
    def fitted(pic,d,theme):
        if n in (22,23,24):shutter(pic,d,theme)
        warehouse(pic,n)
    if n==21:
        inside(p,4,4,24,"画室主人","有人喜欢画山，有人喜欢画海。我画的全是窗外那些废旧的铁轨。")
        dress(p,"七宝市·旧仓画室",(1,3,10,9),5,(3,4,8,8),
              [("gallery",1,3,3),("work",8,3,3),("tea",5,7,2),("books",1,8,2),("leaf",10,9)],
              "长卷上，铁轨穿过仓库门前，向远处的森林延伸。",details=fitted,spawn=(6,9))
    elif n==22:
        if late:inside(p,6,7,31,"设计师","旧仓库的后门还通着楼梯。从那里下去就是博物馆门前的路。")
        dress(p,"七宝市·印染作坊",(1,2,11,9),3,(3,4,8,8),
              [("gallery",1,2,3),("work",5,5,3),("tank",1,5,2),("drawers",9,9,3),
               ("leaf",1,9),("leaf",11,5),("books",5,2,2)],
              "同一卷布浸染了三次，紫色从明到暗，有了山的轮廓。",
              service=[("学徒","右上角的卷帘门直通外楼梯，布晾干后就从那边收回来。")],details=fitted,spawn=(6,9))
    elif n==23:
        if late:inside(p,6,5,19,"陶工","转盘一响，小家伙们就围过来看。")
        dress(p,"七宝市·陶艺仓",(1,2,11,9),0,(4,4,8,8),
              [("stove",1,2,3),("drawers",6,2,3),("tea",2,6,2),("tea",8,5,2),
               ("leaf",11,9),("leaf",1,9),("books",11,6,1)],
              "窑上的计时器刚刚走完。里头的一炉杯子需要慢慢冷却。",
              service=[("陶工","大件从正门搬，小东西从东边的楼梯拿出去就行。")],details=fitted,spawn=(6,9))
    elif n==24:
        # Staff change between visits. Keep the shop on the same side
        # of the counter; the visiting tutor takes the southeast table.
        p.data["merchant_facing"]="down"
        for a in p.data["unova_cast"]:
            if a["local_id"]==(2 if late else 3):a.update(at=[4,3],facing="down")
            elif late and a["local_id"]==3:a.update(at=[3,8],facing="down")
            elif not late and a["local_id"]==1:a.update(at=[2,6],facing="right")
        # The original shopkeeper was also materialised as an ambient
        # character near the door. Use the visitor's real slot there, so
        # opening the shop does not leave a second clerk in the aisle.
        for resident in p.npcs:
            k=int(resident.get("unova_local_id",-1))
            if k==(2 if late else 3):k=3 if late else 2
            if k<0:continue
            a=next(row for row in p.data["unova_cast"] if row["local_id"]==k)
            resident.update(at=a["at"],facing=a["facing"],unova_local_id=k,
                unova_gfx=a["model"],local_id="unova_ambient_"+str(k))
            if not late and k==2:
                resident.update(name="少年",lines=["我常来这儿找画画的颜料。上次买的那块蓝碎片还没用完。"])
        dress(p,"七宝市·仓库商铺",(1,2,11,9),4,(3,4,9,8),
              [("drawers",1,2,3),("books",6,2,3),("register",3,4,3),("tea",7,6,3),
               ("leaf",11,5),("leaf",1,9)],
              "一排整齐的小抽屉，里面分门别类地收着各色碎片。",
              service=host(["楼梯和正门都开着，从哪边来都方便。","货架上从没缺过小玩意儿。"],"常客"),details=fitted,spawn=(6,9))
    elif n==25:
        dress(p,"七宝市·铁路人家",(2,2,11,9),2,(3,4,8,8),
              [("chart",3,2,3),("stove",8,2,3),("tea",4,6,2),("sofa",9,8,3),("leaf",11,4),("leaf",2,9)],
              "一张泛黄的旧车票就钉在铁路图的尽头。",
              service=host(["小时候，家里的窗户总给经过的列车震得咯吱响。","改成房子后，我们还留着一小段旧铁轨。"]),details=fitted,spawn=(6,9))
    else:
        dress(p,"七宝市·仓库咖啡馆",(1,2,11,14),5,[(6,3,10,11),(2,10,5,13)],
              [("gallery",1,2,3),("stove",5,2,2),("books",9,2,3),("register",1,7,3),
               ("tea",6,5,2),("tea",6,9,2),("tea",3,11,2),("sofa",2,13,3),
               ("leaf",11,13),("leaf",1,10),("tank",10,7,2)],
              "旧货站变成咖啡馆的那天，大家在这块招牌前拍了张合影。",
              service=host(["咖啡豆一磨开，整条街都能闻到香气。","我喜欢靠窗的座位。","小杯子是东面的陶艺仓烧的。",
                            "店里很暖，舍不得走。","杯垫印着铁路的图案。","刚出炉的点心真香。","想再来一杯。"],"客人"),details=fitted,spawn=(6,14))


@each([111,262,414],[111,605])
def destinations(p):
    n=p.data["unova_zone_id"]
    if n==262:
        dress(p,"村庄桥·钓具间",(2,2,7,4),1,None,[("tank",2,2,2),("work",5,2,3),("leaf",7,4)],
              "鱼缸旁写着水位。钓鱼的人从这里出门，再往西走到桥墩边。",zoom=2.)
    elif n==605:
        inside(p,5,8,28,"守桥人","头顶上是村庄桥。我坐在这儿，就能听清每个过桥的脚步声。")
        dress(p,"村庄桥·桥下小屋",(3,3,16,13),1,(6,6,12,11),
              [("chart",4,3,4),("tank",12,3,4),("work",4,6,3),("sofa",11,7,3),("tea",11,9,2),
               ("bed",3,11),("leaf",16,6),("books",14,12,3),("leaf",10,13)],
              "桥的剖面图上，细线从桥面两旁绕到下方的两段河岸。",details=east_exit,spawn=(15,9),zoom=1.63)
    elif n==414:
        # On the mansion's upper gallery the collector takes an offer
        # directly across the narrow front edge of his writing desk.
        inside(p,15,17,43,"管家","请沿地毯向前走，在画廊向左转。收藏家就在西边长桌后面。")
        dress(p,"涟漪镇·大宅",(2,4,30,19),3,[(14,5,22,12),(16,13,20,19),(4,7,13,9),(23,7,28,9),
                (4,12,12,17),(24,12,28,17)],
              [("gallery",13,4,4),("gallery",20,4,4),("books",2,4,3),("books",9,4,3),
               ("register",5,6,4),("leaf",4,6),("leaf",10,6),("tank",26,4,4),("drawers",25,10,5),
               ("stove",2,12,3),("tea",6,14,5),("sofa",6,17,5),("tv",25,12,3),
               ("tea",25,14,3),("sofa",25,17,3),("leaf",30,18),("leaf",2,18),
               ("books",12,11,3),("books",22,11,2),("leaf",14,16),("leaf",22,16)],
              "镜框里镶着一张潜水用的海图，深色海面下标了一座古老的宫殿。",
              subjects=[((25,10),"陶器、手镯、钱币……每件藏品都有一张写着鉴定日期的纸条。")],
              zoom=1.3)
    else:
        late=p.region=="b2"
        directions=("去山路镇，请从南门出去，在停机坪上找蓝色标记。" if late else
                    "跑道北边是道馆。先从西边绕进机场，再沿跑道边的路走。")
        dress(p,"吹寄市·候机楼",(2,14,25,23),2,[(12,16,16,23),(4,16,9,20),(18,16,23,20)],
              [("chart",6,14,4),("tv",12,14,5),("drawers",18,14,3),("leaf",2,15),("leaf",25,15),
               ("register",21,16,4),("register",3,16,3),("sofa",6,17,4),("sofa",6,20,4),
               ("sofa",18,17,4),("sofa",18,21,4),("leaf",2,22),("leaf",25,23),
               ("tank",3,22,3),("gallery",22,23,3)],
              "出行指引  ·  "+directions,service=host([directions,"风向变了，跑道上的风向袋也转了个身。",
                "安检时请把包里的东西放到盘子里。","这里能看见停机坪。","等人的时候我喜欢看飞机起降。",
                "机舱里很凉，带件外套吧。","我怕错过广播，选了离屏幕最近的座位。","飞行计划会随天气调整。"],"旅客"),
              details=departures,zoom=1.4,spawn=(14,23))


def east_exit(pic,d,theme):
    from .workbench import blueprint
    from .hearthpieces import papers
    stair(d,16,9,True)
    blueprint(d,88,98)
    papers(d,183,147,"#517b91",True)


def departures(pic,d,theme):
    from .hearthpieces import plane
    d.rounded_rectangle((213,336,251,358),4,fill="#385175",outline="#91bdca")
    plane(d,231,347,PALE,GOLD)
    a,v=12*16+2,14*16-9
    d.rectangle((a,v,a+75,v+19),fill="#223a51",outline=INK)
    for j in range(3):
        for i in range(13):
            x=a+4+i*5+(4 if i>7 else 0);y=v+3+j*5
            d.line((x,y,x+(i+j)%3,y),fill=("#a6d8c5" if i<8 else (GOLD if j!=1 else "#d5e368")),width=2)
    for x in (11,17):
        for y in (17,20,22):
            a=x*16+7;v=y*16+7
            d.line((a-4,v+2,a,v-2,a+4,v+2),fill="#6689a1",width=2)


def gallery(pic,d,theme):
    # Rehang the actual pieces in the collection. Omit their former
    # floor, towers, blank margins and front office.
    original=Image.open(ROOT/"assets/unova/landmarks/bw/unova_museum.png").convert("RGBA")
    for source,at in [((148,260,252,336),(9,16,6,4)),((49,267,94,314),(4,16,3,3)),
                      ((305,268,352,315),(19,16,3,3))]:
        x,y,w,h=at
        panel=original.crop(source).resize((16*w,16*h),Image.Resampling.NEAREST)
        a=x*16;v=y*16
        pic.alpha_composite(panel,(a,v))
        d.rectangle((a,v,a+w*16-1,v+h*16-1),outline="#644d49",width=2)
        d.line((a+2,v+2,a+w*16-3,v+2),fill="#ffdb89",width=2)
        d.line((a+2,v+3,a+2,v+h*16-2),fill="#deab76")
    # Broad north door in a single frame, not three adjoining stair icons.
    d.rectangle((174,4,225,47),fill=INK,outline=WOOD)
    d.rectangle((177,7,222,44),fill="#202639",outline=GOLD)
    for i in range(5):
        d.line((178,30+i*4,221,30+i*4),fill=("#755954","#997a60","#a98c72","#d6b684","#eee2b7")[i],width=3)
    d.line((195,23,200,18,205,23),fill=PALE,width=2)
    for u in (146,245):
        d.rounded_rectangle((u,56,u+9,126),4,fill="#8b694e",outline=WOOD)
        d.line((u+4,58,u+4,122),fill=PALE,width=2)
    d.rounded_rectangle((177,114,222,147),6,fill=theme[1],outline=INK)
    d.rounded_rectangle((180,117,219,144),4,fill="#bc895f",outline=GOLD)
    # A sliced ammonite in a small display case.
    d.arc((186,118,212,142),160,515,fill=PALE,width=3)
    d.arc((190,122,209,139),4,350,fill=PALE,width=2)
    d.arc((194,125,205,135),160,475,fill=PALE,width=2)


@each(["museum"])
def curators(p):
    late=p.region=="b2"
    if not late:
        p.data["unova_staging"]={"u1_fossil_theft":{"story":[12,21],"guest1":[9,21],"guest2":[15,21]}}
        p.art["unova_marks"]="fossil"
    for visitor in p.npcs+p.data["unova_cast"]:
        if visitor["at"]==[20,16]:visitor.update(at=[18,17],facing="right")
        # Move the second guide clear of the greeter and the fossil desk.
        if visitor["at"]==[9,25]:visitor.update(at=[7,20],facing="right")
    parts=[("chart",4,2,3),("books",17,2,4),("leaf",8,3),("leaf",16,3),
           ("gallery",4,7,3),("gallery",18,7,3),("leaf",3,9),("leaf",21,9),
           ("sofa",4,10,3),("sofa",18,10,3),("leaf",5,13),("leaf",19,13),
           ("leaf",3,21),("leaf",21,21),("books",4,23,3),("tank",19,23,3),
           ("register",4,25,4),("register",17,25,4),("leaf",3,27),("leaf",21,27)]
    for x,y,w,h in [(9,16,6,4),(4,16,3,3),(19,16,3,3),(11,7,3,2)]:
        parts.extend(("exhibit",x,y+j,w)for j in range(h))
    parts.extend(("exhibit",x,j,1)for x in (9,15)for j in range(4,8))
    dress(p,"七宝博物馆",(3,2,21,27),2,[(7,10,17,23),(10,24,14,27)],
          parts,"收藏目录  ·  从门口向前走可以参观骨架，再往里走就是藏书室。",
          subjects=[((11,19),"展品一  ·  从荒漠中运回的巨大骨架。骨头的形状留下了飞行的线索。"),
                    ((5,18),"展品二  ·  这块圆形化石的表面还能看见螺旋状的纹路。"),
                    ((20,18),"展品三  ·  比较两边的骨骼，可以看出它们曾经属于同一个个体。"),
                    ((12,8),"岩层中的贝壳。很久以前，这里或许是一片大海。")],
          service=host(["化石研究室在进门的左手边。","靠近展台时请留意脚下。",
                       "博物馆后面是藏书室。","真想知道它们生活的年代是什么样。",
                       "我今天特意来看骨架。","书可以借阅，展品可不能带走。",
                       "每个展台都有自己的说明牌。"],"观众"),
          details=gallery,zoom=1.25,spawn=(12,25))
    # Show the central fossil above the aisle when entering from Nacrene.
    p.art["field_framing"]["views"]=[[12,26,12,6,39,1.11]]
    # Lateral counters keep restoration and the one-time fossil gift
    # out of the middle of the theft scene in both chapters.
    p.data["unova_anchors"].update(side1=[6,24],side2=[18,24])
    p.guests.update({(6,24),(18,24)})
    p.data["street_actors"]=sorted(p.guests)


def catalog(pic,d,theme):
    # Six bays, with the investigation surface running along the whole
    # front edge. The fifth bay has a hatch immediately behind it.
    for x in (4,11):
        for y in (2,10,18):
            u=x*16;v=y*16
            if x==11 and y==10:
                d.rectangle((u,v,u+63,v+15),fill="#a7764d",outline=INK)
                for j in range(u+3,u+60,5):
                    d.rectangle((j,v+2,j+3,v+12),fill=("#d98359","#67928d","#486888")[(j//5)%3],outline=WOOD)
                d.line((u+1,v+13,u+62,v+13),fill=GOLD)
                stair(d,12,9,False)
            else:
                from .habitation import cabinet
                cabinet(d,x,y,4,x+y)
            for j in (u+4,u+58):
                d.rectangle((j-2,v+10,j+2,v+13),fill="#eee2a3",outline=WOOD)
    from .arena_inlays import bookplates
    bookplates(d)
    for u in (83,211):
        d.rectangle((u-9,370,u+9,381),fill="#826256",outline=INK)
        d.ellipse((u-8,356,u+8,372),fill="#afa597",outline=INK)
        d.ellipse((u-5,359,u+5,366),fill="#d7d4b4",outline="#8b827e")
        d.line((u-3,363,u+2,363),fill=PALE)


@each(["bw_gym_nacrene"],[18])
def study(p):
    late=p.region=="b2"
    parts=[("chart",2,28,3),("books",13,28,4),("leaf",1,2),("leaf",17,2),
           ("leaf",1,12),("leaf",17,12),("leaf",1,23),("leaf",17,23),
           ("desk",2,6,4),("desk",12,6,4),("desk",3,14,4),("desk",12,14,4),
           ("exhibit",5,23),("exhibit",13,23),("sofa",2,21,3),("sofa",14,21,3)]
    parts.extend(("exhibit",x,y,4) for x in (4,11) for y in (2,10,18))
    if late:
        text="这儿从前是道馆。东排中间的书架后面，楼梯仍旧通往馆长的研究室。"
        shelves=[((5,18),"七宝市的铁路史。仓库和博物馆之间，曾经停着一列蒸汽机车。"),
                 ((12,10),"书页里还夹着旧时的谜语。书架后边的楼梯现在对外开放了。")]
    else:
        p.art["unova_marks"]="books"
        text="借阅札记  ·  从离入口最近的左侧书架开始。每次调查后，下一条线索就在书页里。"
        shelves=[]
    dress(p,"七宝市·藏书室" if late else "七宝市道馆·藏书室",(1,1,17,29),5,
          [(8,2,10,28)],parts,text,subjects=shelves,
          # The moving book is an event trigger, not a person.
          skip={(11,10)},details=catalog,zoom=1.28,spawn=(9,28),
          service=host(["找书的时候别忘了翻翻书里夹着的字条。","你要找的那本书，或许正在别人手里。"],"读者"))


@each([19])
def director(p):
    late=p.region=="b2"
    if late:inside(p,5,10,74,"助理","馆长把研究成果都留在这儿了。你可以慢慢看。")
    def fossil(pic,d,theme):
        from math import cos,sin
        # Chambers of an ammonite in the weave of the rug.
        u=5*16+8;v=13*16+6
        d.ellipse((u-30,v-35,u+30,v+33),fill=theme[2])
        d.ellipse((u-27,v-27,u+27,v+27),outline=theme[3])
        d.ellipse((u-24,v-24,u+24,v+24),outline=GOLD)
        for i in range(3,102):
            t=i/9;r=1+i*.18;x=u+round(cos(t)*r);y=v+round(sin(t)*r)
            if i>3:d.line((x0,y0,x,y),fill=PALE,width=2)
            if i%6==0 and i>36:
                d.line((x,y,u+round(cos(t-.16)*(r-9)),v+round(sin(t-.16)*(r-9))),fill=GOLD)
            x0,y0=x,y
    dress(p,"七宝博物馆·馆长研究室",(1,2,9,19),1,[(3,7,7,16)],
          [("chart",2,2,3),("books",7,2,3),("desk",4,5,3),("leaf",2,7),("leaf",8,7),
           ("books",1,10,2),("books",8,10,2),("sofa",1,15,2),("sofa",8,15,2),("leaf",9,18),("leaf",1,17)],
          "很多年前，海水在这一带退去，在岩石中留下层层印记。",
          subjects=[((4,5),"研究日志里夹着一张手绘的馆藏分布图，入口的左侧标着一颗小星星。")],
          upper=False,pads=[],zoom=1.45,spawn=(4,18),details=fossil)
