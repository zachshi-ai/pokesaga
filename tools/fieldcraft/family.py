"""Small addresses in both Unova chapters.

Give each family a floor plan, lighting, subject and a place to stand.
Reserve arrivals, actual cast, quest props and the player's two original
bedroom coordinates before deciding what may occupy a floor square.
"""
from scipy import ndimage
import numpy as np

from .districts import pickups
from .habitation import (each,init,trim_room,PALETTES,INK,WOOD,PALE,GOLD,
    doormat,carpet,casement,clock,leaf,stair,footprints,furnish,exhibit,
    conversation,table,cabinet)
from .plan import cells
from .native import coords
from .tiles import speckle,surface


def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])


def anchors(p,available):
    taken=set()
    out=[]
    for label in ["story","guest1","guest2","side1","side2","side3"]:
        desired=tuple(p.data["unova_anchors"][label])
        x,y=min(available-taken,key=lambda q:(dist(desired,q),q[1],q[0]))
        taken.add((x,y));out.append((x,y))
    return out


def floor_walk(p,people,start=None,stops=(),*,strict=True):
    # Start at a real inbound landing, not a dot in an unreachable
    # corner. Visit every other landing plus the inspection points.
    walk=coords(p.dry)-p.ports-people
    landings=sorted(walk&p.arrivals)
    if start is None:start=landings[0] if landings else p.spawn
    if start not in walk:raise ValueError((p.id,"blocked start",start))
    mask=np.zeros_like(p.dry)
    for x,y in walk:mask[y,x]=True
    labels,count=ndimage.label(mask)
    area=coords(labels==labels[start[1],start[0]])
    points=[start]
    for q in landings:
        if q not in area and strict:raise ValueError((p.id,"cut off landing",q))
        if q in area and q!=start:points.append(q)
    for q in sorted(set(stops)):
        around={a for a in area if dist(a,q)==1}
        if not around:
            if strict:raise ValueError((p.id,"unreachable object",q))
            continue
        if not around.intersection(points):
            points.append(min(around,key=lambda a:(a[1]!=q[1]+1,dist(a,points[-1]),a)))
    for _ in range(3):
        far=max(area,key=lambda q:(min(dist(q,a)for a in points),q[0],q[1]))
        if min(dist(far,a)for a in points)<4:break
        points.append(far)
    if len(points)>1:p.linking(points)


def flight(d,x,y,sign,rises):
    # Two floor squares wide, but only the first tread is a trigger.
    # The second square is the stairwell, not an extra place to stand.
    base=16*x+(0 if sign==1 else 15)
    def pt(i,j):return base+sign*i,y*16+j
    def poly(points,hue,stroke=INK):
        d.polygon([pt(i,j)for i,j in points],fill=hue,outline=stroke)
    def line(points,hue,n=1):
        d.line([pt(i,j)for i,j in points],fill=hue,width=n)
    def riser(i):return 7-i//2 if rises else 0+i//5
    poly([(0,1),(31,1),(31,15),(0,15)],"#362a3c")
    if rises:poly([(0,14),(30,-2),(31,14)],"#875238")
    for j in range(7,-1,-1):
        i=j*4
        h=riser(i)
        color=["#ffdfa1","#ebba73","#d2915b","#bb764f"][min(3,j//2) if not rises else j%2]
        poly([(i,h-5),(i+4,h-5),(i+4,h+6),(i,h+6)],color,"#77423f")
        line([(i+1,h-4),(i+1,h+5)],"#ffe3a2" if rises else color)
        if not rises and j>5:line([(i+1,h-5),(i+1,h+5)],"#633e42",2)
    for i,h in [(1,14),(29,14 if not rises else -1)]:
        line([(i,h),(i,h-8)],INK,4)
        line([(i,h-1),(i,h-7)],"#b77752",2)
    for off in [-1,0,1]:
        line([(0,5+off),(30,(-10 if rises else 5)+off)],INK if off else "#fac67c",2 if off else 1)
    for i in (1,29):
        h=4 if i==1 or not rises else -11
        poly([(i-2,h),(i,h-2),(i+2,h),(i,h+2)],GOLD)
    if not rises:
        line([(3,10),(9,10),(14,10)],"#f3c082")
        line([(10,8),(14,10),(10,12)],PALE,2)


def dress(p,name,extent,hue,rug,parts,note="",*,subjects=(),extra=(),pads=None,
          service=None,upper=False,details=None,skip=(),spawn=None,windows=None,zoom=None):
    """Only the step cells at the actual front door carry a doormat.
    The back wall shares a baseline with the first row of furniture.
    """
    from . import keepsakes
    zone=int(p.data["unova_zone_id"])
    parts=keepsakes.set_dress(zone,parts)
    if p.region=="b2" and (519<=zone<=525 or 543<=zone<=550):
        from .porters import floorplan
        parts=floorplan(parts,zone)
    l,t,r,b=extent
    if pads is None:pads=sorted((x,y)for x,y in p.ports if y==b+1)
    inner=cells(*extent)|set(pads)|set(extra)
    walls=footprints(parts)
    lifts={tuple(w["at"]) for w in p.warps if w.get("source_warp")=="elevator"}
    stairs={}
    for x,y in p.ports-set(pads)-lifts:
        sign=1 if (x-1,y) in p.arrivals else -1 if (x+1,y) in p.arrivals else 0
        if sign and (x+sign,y) in inner-walls-p.ports and (x+sign,y) not in p.arrivals:
            stairs[x,y]=sign
            walls.add((x+sign,y))
    if not walls<=inner:raise ValueError((p.id,"overhang",walls-inner))
    if walls&p.ports or not p.ports<=inner:raise ValueError((p.id,"doors",walls&p.ports,p.ports-inner))
    cast={tuple(a["at"])for a in p.data.get("unova_cast",[]) if len(a["at"])==2}
    from .housemates import slots
    visitors={tuple(n["at"])for n in p.npcs}|slots(p)
    crew=(cast-set(skip))|visitors|pickups(p.data)
    if not crew<=inner-walls:raise ValueError((p.id,"cast",crew-(inner-walls)))
    if crew&p.arrivals:raise ValueError((p.id,"actor at landing",crew&p.arrivals))
    spots=inner-walls-p.ports-crew
    target=spawn or p.spawn
    if not spawn and (393<=zone<=452 or 42<=zone<=61 or zone==494 or 519<=zone<=525 or 543<=zone<=550):
        if pads:target=(pads[len(pads)//2][0],b)
        elif (upper or lifts) and p.arrivals:
            target=min(p.arrivals,key=lambda q:(q[1],q[0]))
    if target not in spots:
        target=min(spots,key=lambda q:(dist(q,target),q[1],q[0]))
    safe=anchors(p,inner-walls-p.ports-p.arrivals-visitors-{target})
    box=(max(0,l-1),max(0,t-2),r+2,b+2)
    init(p,target,box,inner,wall=walls,anchors=safe)
    p.data["name"]=name
    if not zoom and (42<=zone<=61 or zone==494 or 519<=zone<=525 or 543<=zone<=550):
        zoom=max(1.62,min(2.,20/(b+2)))
    if zoom:p.art["field_framing"]={"zoom":zoom}
    theme=PALETTES[hue] if isinstance(hue,int) else hue
    code=int(p.data["unova_zone_id"])
    spots=[]
    for spot,text in subjects:
        exhibit(p,*spot,text)
        spots.append(spot)
    if note:
        x,y=parts[0][1:3]
        exhibit(p,x,y,note)
        spots.append((x,y))
    if service:conversation(p,service)
    # Some actor records are alternative stages of the same visit.
    # Only the live residents can obstruct a walk through the room.
    duty={tuple(row["at"]) for row in p.data["unova_cast"] if len(row.get("at",[]))==2 and 3000<=int(row.get("script",0))<4000}
    floor_walk(p,visitors|pickups(p.data)|duty,stops=spots+list(visitors))
    def paint(pic):
        d=trim_room(pic,l,t,r,b,theme)
        occupied={a for a,v in walls|set(stairs) if v==t}
        tops=[a for a in range(l,r-1) if occupied.isdisjoint(range(a,a+3))]
        chosen=windows
        if chosen is None:
            chosen=[min(tops,key=lambda j:abs(j+1-(l+r)//2))] if tops else []
        if t>=2:
            for i in chosen:casement(d,i*16+2,t*16-27,43,theme)
            spare=[i for i in range(l+1,r)if i not in occupied and all(i<k or i>k+2 for k in chosen)]
            if spare:clock(d,spare[-1]*16+8,t*16-17)
        if rug:
            rugs=[rug] if isinstance(rug[0],int) else rug
            for j,rect in enumerate(rugs):carpet(d,rect,theme,(code+j)%4)
        if code==440:keepsakes.lesson_floor(d)
        for x,y in p.ports-set(pads)-lifts:
            if (x,y) in stairs:flight(d,x,y,stairs[x,y],not upper)
            else:stair(d,x,y,not upper)
        if pads:
            assert set(pads)==cells(pads[0][0],pads[0][1],pads[-1][0],pads[0][1])
            doormat(d,*pads[0],len(pads),theme)
        furnish(d,theme,parts)
        if details:details(pic,d,theme)
        if code in (9,10,15,390,391,392,396):
            from .home_studies import mementos
            mementos(d,code,p.region=="b2")
        from .hearthpieces import special
        special(d,code,p.region=="b2")
        keepsakes.furnish(pic,d,code,p.region=="b2")
        if p.region=="b2" and (519<=code<=525 or 543<=code<=550):
            from .porters import detail
            detail(d,code)
    p.depth.append(paint)


def consoles(d,x,y):
    # Three little handhelds share a charging rack. The chair is on
    # the player's side, leaving a full tile between bed and screen.
    for i,c in enumerate(["#e67165","#78bea6","#6a98c9"]):
        u=(x+i)*16+8;v=16*y+4
        d.rounded_rectangle((u-5,v-4,u+5,v+4),2,fill=c,outline=INK)
        d.rectangle((u-2,v-2,u+2,v+1),fill="#304158")
        d.point((u+3,v-1),fill=PALE)
        d.line((u-1,v-1,u,v-2),fill="#b3d1d4")


START=list(range(393,396))+["bw_home_1f","bw_home_2f","bw_bianca_home","juniper_lab"]


@each(START,START+["b2_home"])
def beginnings(p):
    n=int(p.data["unova_zone_id"])
    late=p.region=="b2"
    if n==390:
        dress(p,"鹿子镇·家 一楼",(1,2,12,9),1,[(5,4,10,7),(5,8,7,9)],
            [("tv",6,2,2),("stove",10,2,3),("leaf",1,4),("tea",8,5,2),
             ("sofa",8,7,2),("books",1,6,2),("leaf",1,9,1),("leaf",12,9)],
            "正在播出两年前的联盟回顾。镜头里，观众纷纷站了起来。" if late else
            "清晨新闻正在介绍鹿子镇。画面里还能看到窗外的迎风草。",spawn=(6,9))
    elif n==391:
        if not late:
            # The event bank put the first visitor directly on top of
            # the upper landing. Both friends now flank the parcel.
            for a in p.data["unova_cast"]:
                if a["model"]==134:a.update(at=[4,5],facing="right")
                if a["model"]==7:a.update(at=[6,5],facing="left")
            p.data["street_visits"]=[dict(after="u1_started",before="u1_first_battle",person={
                "local_id":"juniper_parcel","at":[5,5],"unova_prop":"nuvema_parcel","name":"博士的礼物",
                "role":"u1_first_battle","lines":["红豆杉博士送来的礼物。"]})]
        def games(pic,d,theme):consoles(d,4,8)
        dress(p,"鹿子镇·自己的房间",(1,2,10,8),0,(3,4,7,7),
            [("drawers",4,8,3),("tv",4,2,2),("books",1,2,2),("work",1,5,2),
             ("bed",9,6),("leaf",1,8,1),("leaf",10,4)],
            "三个充电座还整齐地排在一起。中间那一个特别旧。" if late else
            "游戏机旁有一封信，约好三个人领到伙伴后，先来一场对战。",
            upper=True,details=games,windows=[6])
    elif n==392:
        dress(p,"鹿子镇·白露家 一楼",(1,2,12,9),3,(3,4,8,8),
            [("gallery",2,2,3),("stove",6,2,2),("books",11,5,2),("tea",6,5,2),
             ("sofa",6,7,2),("leaf",1,9,1),("leaf",11,9,2)],
            "墙上是研究所寄来的合影。白露站在最前面，笑得眯起了眼。" if late else "白露小时候画了一座绿色的小山。山顶上站着她和两位朋友。",
            spawn=(6,9),service=[("白露的妈妈","白露常带着笔记本跑去研究所，回家就跟我说今天见到了什么。"),
                     ("白露的爸爸","以前我老是担心白露出门。现在，听她讲路上的见闻成了我最期待的事。" if late else "我只是怕她走得太远，晚上还找不到回家的路。")])
    elif n==393:
        dress(p,"鹿子镇·白露的房间",(1,2,10,8),3,(2,4,7,7),
            [("work",7,2,3),("bed",9,6),("leaf",10,2,1),("tea",3,5,2),("books",1,8,2)],
            "一张湿地记录表，体长和脚印都量得仔细。页角画了朵小花。" if late else
            "旅行清单的第一项是帽子。第二项还是帽子，不过这次写着‘备用’。",upper=True)
    elif n==394:
        dress(p,"鹿子镇·黑连家 一楼",(1,2,12,9),2,(3,3,9,7),
            [("books",2,2,3),("tv",6,2,2),("tea",7,5,2),("sofa",2,7,3),("leaf",12,7),
             ("stove",11,4,2),("leaf",1,9)],
            "装订好的讲义旁夹着一张去桧扇市的车票。" if late else "书架上整齐地排着历届联盟的比赛年鉴。",
            service=[("黑连的家人","黑连会把每场对战记下来，就连输掉的那几场也一字不漏。")])
    elif n==395:
        dress(p,"鹿子镇·黑连的房间",(1,2,10,8),2,(4,3,8,7),
            [("books",7,2,4),("bed",1,7),("work",8,5,3),("leaf",1,4),("leaf",10,8)],
            "厚厚的备课本上写着，先听学生自己的想法。" if late else "对战笔记上用三种颜色标明了招式的属性。",upper=True)
    elif n==396:
        def research(pic,d,theme):
            # Mark the sample bench without turning the path under it
            # into a second floor. The connecting aisle is two tiles wide.
            for x,y in [(2,4),(6,4),(7,4)]:
                a=x*16+3;v=y*16-3
                d.rounded_rectangle((a,v,a+10,v+10),2,fill="#bbd6da",outline=INK)
                for j,c in enumerate(["#c56164","#e5b858","#67b4c3"]):
                    u=a+2+j*3
                    d.line((u,v+1,u,v+6),fill="#f3ebd3",width=2)
                    d.rectangle((u,v+4,u+1,v+7),fill=c)
        dress(p,"鹿子镇·红豆杉研究所",(1,2,15,10),2,[(2,5,6,7),(11,6,14,9)],
            [("chart",5,2,3),("tv",1,2,3),("books",13,2,3),("work",10,2,2),("drawers",2,4,1),
             ("drawers",6,4,2),("books",9,4,1),("tank",13,6,3),("drawers",1,8,2),("leaf",1,10),
             ("leaf",7,10,1),("tea",10,8,2),("leaf",15,10)],
            "研究札记上画的是水上飞机的航线，旁边标着‘向图鉴调查员发放许可’。" if late else
            "一张手绘的合众生态分布图。好几条道路旁还留着空白。",
            spawn=(4,10),details=research,subjects=[((13,6),"水槽里有好几种鱼鳞。钓竿架就在旁边。")])
    elif n==428:
        def desk(pic,d,theme):consoles(d,13,2)
        dress(p,"桧扇市·家",(1,2,16,9),4,[(3,4,8,7),(11,5,15,8),(4,8,6,9)],
            [("drawers",13,2,3),("tv",11,2,2),("stove",1,2,3),("work",6,2,2),
             ("leaf",9,2),("books",9,4,1),("leaf",9,5,2),("leaf",9,8,1),
             ("books",1,6,2),("tea",5,3,2),("bed",14,7),("leaf",1,9,2),("leaf",16,9)],
            "桌上留着一台旧游戏机。外壳上贴着小小的鹿子镇邮票。",details=desk,skip=cells(11,2,15,2))



def create():
    from PIL import Image,ImageDraw
    from .plan import ROOT
    box=Image.new("RGBA",(18,18))
    d=ImageDraw.Draw(box)
    d.ellipse((0,13,17,17),fill=(53,33,43,95))
    d.rectangle((2,7,15,16),fill="#9a3a47",outline=INK)
    d.rectangle((3,12,14,15),fill="#e4574c")
    d.rectangle((1,4,16,11),fill="#ef7251",outline=INK)
    d.line((2,5,15,5),fill="#ffbab0")
    d.rectangle((7,4,10,15),fill="#ffce5c")
    d.line((7,4,7,15),fill="#ffec87")
    d.rectangle((2,7,15,8),fill="#f7d56b")
    for a in (3,9):
        d.rounded_rectangle((a,0,a+5,4),1,fill=GOLD,outline=INK)
        d.line((a+1,2,a+3,2),fill="#b95233")
    d.rectangle((7,3,10,5),fill=PALE,outline=WOOD)
    box.save(ROOT/"assets/emerald/field/nuvema_parcel.png")



# Ground, upper storey, subject, colours. Steps are at the back, so
# supper tables and the classroom desk go to the side of the house.
ROWS=[
    (399,400,"唐草镇·林间小屋",4,
     "窗外的林子一直伸到一号道路。画里的人正和伙伴比脚印。",
     "书页上夹着三种叶子，在每片叶子旁都画了一只小小的脚印。",
     ["这里走两步就到镇上的高地。春天，窗台上常有野花的种子。","我认得一号道路那片草。贴着边走，就能看见冒出头的小家伙。"],
     ["我在楼上画画，偶尔也能听到广场上的谈话。","一把叶子就能拓出整片森林。"]),
    (401,402,"唐草镇·乐手家",0,
     "唱片封面上有两条交错的小路，一条通广场，一条通水边。",
     "手抄乐谱被翻得松松的。两把乐器要从不同的小节开始。",
     ["我习惯从窗外的脚步声猜猜，今天是谁来排练。"],
     ["晚饭前还可以练一遍。","楼下听得见吗？我已经把窗户关上了。"]),
    (403,404,"唐草镇·广场边",2,
     "冰箱上有张字条，提醒散会时不要挤在广场出口。",
     "屏幕上标出了两处集合地，广场和北侧的高地。",
     ["有活动时，大家就到广场中央去。门前这条巷子要留给回家的人。","天晴的时候，站在高处可以看见远处的关口。"],
     ["我在记录野生伙伴每天经过广场的时间。","从高处能看见草丛一块一块地晃动。"]),
    (9,"fennel_lab","三曜市·研究员公寓",1,
     "公告栏上贴着一张便条，来找真菰请从北侧木梯上楼。",
     "梦境记录留下两道弧线。旁边的玻璃管还残留着粉色的雾。",
     ["北边的木梯通到楼上的研究室。","听说东边的废墟里藏着很特别的梦。"],
     ["楼下的人说能听见机器的嗡嗡声，我却觉得很安静。","研究记录按日期排好了。"]),
    (11,12,"三曜市·料理教室",5,
     "一张写满了火候和份量的菜单，旁边有三色围裙。",
     "餐桌上摆了三套茶具，用来招待来访的训练家。",
     ["厨房靠着后窗，蒸汽才散得快。","长桌这边给来学做菜的人留着。","有的客人只吃微辣的味道。"],
     ["楼下忙起来，一条街都是饭菜的香味。","刚出炉的面包要等一等才能切。","下楼时小心，厨房的门开着呢。"]),
    (13,14,"三曜市·池畔寓所",3,
     "墙上的速写画着三曜市西面的水池，桥上映着花影。",
     "脚印记录簿。雨后要从花坛边绕行，以免把足迹冲掉。",
     ["我每天都带伙伴去西面的池边转一圈。","池边的小桥比从花圃里穿过去近多了。"],
     ["趴在楼上看池塘，总会发现新的东西。","我拿一张白纸，就能记下好多不同的足印。"]),
    (327,519,"4号道路·测绘公寓",5,
     "修路前后的对照图。新街区在沙丘边缘留了一排挡风的树。",
     "图上标了几个三角形，注明从哪一边能看见新的楼顶。",
     ["北边有开阔地，别在大风里走散了。","修路时，先在地上标出街角和排水沟的位置。"],
     ["楼上看得远，尤其是风停的时候。","我在量沙丘和楼房之间的距离。"]),
    (520,521,"4号道路·交换之家",4,
     "柜台上摆着两本图鉴。左边记着想找的伙伴，右边记着一起去过的地方。",
     "床头的小木箱上画着爪印，标签写着‘旅途中捡到的小礼物’。",
     ["要和我交换的事，可以站到桌子旁慢慢说。"],["伙伴第一次来城里，我就让它睡在窗边。"]),
    (522,523,"4号道路·南风楼",2,
     "凉水壶旁有好几双手套，都是给回来的工人准备的。",
     "训练用的秒表停在午后三点，门后挂着擦汗用的毛巾。",
     ["这里的风吹得人睁不开眼。进屋先把围巾上的沙掸掉吧。"],["沙地上跑步挺费劲，鞋底总被磨平。"]),
    (524,525,"4号道路·校刊编辑部",3,
     "门口摊着一版校刊，头条是四号道路上的新邻居。",
     "添过好几次的墨水瓶。稿纸上画了一座未完工的高楼。",
     [],["我喜欢从窗边看新建的街区。每个月画一张，变化就很明显了。"]),
]


def host(lines,who="住户"):return [(who,line) for line in lines]


def pair(p,n,a,b,title,theme,down,up,lower,upper):
    second=n==b
    if not second:
        if n==9 and p.region=="bw":
            for actor in p.data["unova_cast"]:
                if actor["model"]==12:actor["at"]=[6,3]
        # The rear staircase is accessible from either end of the
        # central aisle. Different houses work on alternate sides.
        pieces,mat={
            399:([("gallery",1,2,3),("books",11,2,3),("tea",8,4,2),("sofa",8,7,3),("leaf",1,9),("leaf",13,9,2)],(7,3,11,8)),
            401:([("tv",3,2,3),("books",10,2,3),("leaf",1,3),("sofa",3,7,3),("tea",3,5,2),("leaf",12,9,1)],(2,4,6,8)),
            403:([("stove",11,2,3),("tv",3,2,2),("leaf",1,2),("tea",10,4,2),("sofa",1,8,3),("leaf",13,9,1)],(2,5,6,8)),
            9:([("work",1,2,2),("tv",11,2,2),("books",1,7,3),("sofa",10,8,3),("tea",10,5,2),("leaf",13,4)],(9,4,12,8)),
            11:([("stove",11,2,3),("books",1,2,2),("tea",3,6,3),("sofa",3,8,3),("leaf",13,8,1)],(2,5,6,9)),
            13:([("chart",11,2,3),("tank",2,2,3),("tea",2,6,2),("sofa",3,8,3),("leaf",13,7,1),
                 ("books",12,5,2),("desk",10,8,2)],[(1,5,5,9),(9,6,12,9)]),
            327:([("chart",10,2,3),("work",1,2,2),("tea",4,6,3),("leaf",1,7,1),("books",12,8,2)],(2,4,7,7)),
            520:([("work",10,2,3),("books",2,2,3),("tea",9,6,3),("sofa",2,7,3),("leaf",13,9,2)],(8,5,12,8)),
            522:([("stove",11,2,3),("tv",1,2,3),("sofa",2,8,3),("tea",10,4,2),("leaf",11,8,1)],(9,3,12,6)),
            524:([("books",2,2,3),("work",11,2,2),("tea",3,6,3),("books",1,8,2),("leaf",13,9,1)],(2,4,6,7))
        }[n]
        dress(p,title+" 一楼",(1,2,13,9),theme,mat,pieces,down,service=host(lower),spawn=(7,9) if n in (9,11,13,327) else None)
    else:
        if n=="fennel_lab" or n==10:
            title="三曜市·真菰研究室" if p.region=="bw" else "三曜市·旧研究室"
            pieces=[("tv",3,2,3),("tank",1,2,2),("work",12,2,3),("books",13,6,2),("tea",5,5,3),("leaf",1,9)]
            def instrument(pic,d,theme):
                x,y=6*16+8,5*16
                for z,c in [(0,"#4d495e"),(2,"#e1d0d8"),(4,"#674b7b"),(6,"#a56499")]:
                    d.ellipse((x-12+z,y-11+z,x+12-z,y+10-z),fill=c,outline=INK)
                d.line((x-6,y-4,x-4,y-6,x,y-6),fill="#ffe1be",width=2)
                for i in (-15,10):
                    d.rectangle((x+i,y-12,x+i+5,y+4),fill="#9da4c5",outline=INK)
                    d.rectangle((x+i+1,y-9,x+i+4,y-2),fill="#f1a7cc")
            dress(p,title,(1,2,14,9),3,[(2,4,8,7),(10,6,12,9)],pieces,up,service=host(upper,"研究员"),
                  upper=True,spawn=(11,2),subjects=[((6,5),"紫色的观察窗旁刻着一个小小的月牙。")],details=instrument)
            return
        pieces,rug={
            400:([("books",4,2,3),("tea",4,5,2),("bed",10,7),("leaf",13,2),("gallery",1,2,2)],(2,4,6,8)),
            402:([("work",2,2,3),("books",6,2,2),("bed",1,8),("tea",10,5,2),("leaf",14,5)],(8,4,13,8)),
            404:([("tv",4,2,3),("books",1,2,2),("tea",9,5,2),("leaf",1,9),("sofa",7,8,3)],(6,4,11,8)),
            12:([("tea",7,5,4),("books",3,2,3),("leaf",1,5),("sofa",2,8,3),("tank",12,2,2)],(6,4,11,8)),
            14:([("work",6,2,2),("books",1,2,3),("tv",12,2,2),("sofa",2,7,2),("tea",8,6,2)],(6,4,11,8)),
            519:([("chart",3,2,3),("work",1,6,2),("tea",6,5,3),("bed",13,7),("leaf",11,9)],(5,4,10,7)),
            521:([("drawers",3,2,2),("bed",1,2),("tank",6,2,2),("tea",9,5,2),("leaf",14,9,1)],(8,4,12,8)),
            523:([("tv",5,2,3),("bed",12,7),("books",1,3,3),("tea",4,7,2),("leaf",11,9)],(3,5,8,9)),
            525:([("work",3,2,3),("books",12,2,3),("sofa",10,8,3),("tea",2,6,3),("bed",6,8)],(1,5,5,8)),
        }[n]
        room=(1,2,13 if n in (404,14) else 14,9)
        dress(p,title+" 二楼",room,theme,rug,pieces,up,upper=True,service=host(upper))


def lower_ids(pairs):return [n for row in pairs for n in row[:2]]


@each(lower_ids(ROWS[:6]),lower_ids(ROWS))
def neighbors(p):
    n=int(p.data["unova_zone_id"])
    row=next(row for row in ROWS if n in row[:2] or n==10 and row[0]==9)
    pair(p,"fennel_lab" if n==10 else n,*row)
