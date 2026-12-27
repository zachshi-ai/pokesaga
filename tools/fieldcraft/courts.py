"""School courts, the concert cellar, restaurant, and the tournament hall."""
from PIL import ImageDraw
from .habitation import (each,init,PALETTES,INK,WOOD,PALE,GOLD,carpet,exhibit,trim_room,
                         doormat,leaf,furnish,footprints,casement,conversation)
from .family import dress,host,floor_walk
from .academy import inside,doorway
from .plan import cells
from .tiles import speckle,surface,sprite
from .native import coords

def unproject(p,*kinds):
    """Retire links inferred from isolated floor fragments. Keep the
    other mechanisms and all actual entrances intact."""
    for row in p.data.get("unova_mechanisms",[]):
        if row["kind"] not in kinds:continue
        for q in (tuple(row["from"]),tuple(row["to"])):
            p.ports.discard(q)
            p.reserved.discard(q)
            p.arrivals=p.arrivals-{q}
    p.warps[:]=[w for w in p.warps if not any(
        w.get("source_warp","").startswith("mechanism_"+k+"_") for k in kinds)]
    p.data["unova_mechanisms"]=[r for r in p.data.get("unova_mechanisms",[])if r["kind"]not in kinds]


def tile(pic,k,*areas):
    for l,t,r,b in areas:
        for x in range(l,r+1):
            for y in range(t,b+1):
                pic.paste(surface(k,speckle(x,y,b)%6),(x*16,y*16))


def arena(d,l,t,r,b,*,horiz=True,trim=PALE,line="#f1bf85"):
    u,v,a,z=l*16+4,t*16+4,(r+1)*16-5,(b+1)*16-5
    x=(u+a)//2;y=(v+z)//2
    rad=min(22,(z-v)//4,(a-u)//4)
    d.rounded_rectangle((u,v,a,z),7,outline=trim,width=2)
    d.rounded_rectangle((u+4,v+4,a-4,z-4),4,outline=line)
    d.line((x,v+1,x,z-1)if horiz else(u+1,y,a-1,y),fill=trim,width=2)
    for s in (-1,1):
        i=x+s*((a-u)//3) if horiz else x
        j=y if horiz else y+s*((z-v)//3)
        d.ellipse((i-9,j-9,i+9,j+9),outline=trim,width=2)
        d.ellipse((i-6,j-6,i+6,j+6),outline=line)
    d.ellipse((x-rad,y-rad,x+rad,y+rad),outline=trim,width=2)
    d.ellipse((x-rad+5,y-rad+5,x+rad-5,y+rad-5),outline=line)
    d.ellipse((x-5,y-5,x+5,y+5),fill=line,outline=trim,width=2)


def bench(d,x,y,width,color="#b96351"):
    a,b=x*16,y*16
    for u in [a+4,a+16*width-8]:
        d.rectangle((u,b+6,u+3,b+15),fill="#80715e",outline=INK)
    d.rectangle((a,b-5,a+width*16-1,b+10),fill=color,outline=INK)
    for v in (b-3,b+2,b+6):
        d.line((a+1,v,a+width*16-2,v),fill="#f4c889")
        d.line((a+1,v+2,a+width*16-2,v+2),fill=WOOD)
    for u in range(a+3,a+width*16-1,12):d.point((u,b+1),fill=INK)


def score(d,x,y,w):
    u=x*16;v=y*16
    for i in [u+6,u+16*w-9]:
        d.rectangle((i,v-10,i+3,v+14),fill="#9ca5a3",outline=INK)
    d.rectangle((u,v-12,u+16*w-1,v+6),fill="#54718a",outline=INK)
    d.rectangle((u+3,v-9,u+16*w-4,v+3),fill="#273951",outline="#a7cbcb")
    for x1 in range(u+6,u+16*w-8,10):
        for j in range(3):
            d.line((x1,v-6+3*j,x1+3+(j+x1)%4,v-6+3*j),fill=GOLD if x1<u+8*w else "#85ddb1")


@each([],["b2_gym_aspertia"])
def schoolyard(p):
    # Recess the exit into the back of the school. A three-wide lane
    # lets players walk around each practice pair to face them directly.
    box=(5,1,25,23)
    walls=set()
    for x in (6,22):
        for y in (3,8,14,20):walls|=cells(x,y,x+2,y)
    walls|=cells(10,22,11,23)|cells(15,22,20,23)|cells(19,1,21,1)
    init(p,(13,21),(1,0,30,28),cells(*box)|p.ports,wall=walls,
         anchors=[(15,2),(11,3),(19,3),(8,18),(22,18),(19,20)])
    p.art["field_framing"]={"zoom":1.16}
    p.data["name"]="桧扇市道馆·操场"
    p.linking([(13,23),(15,20),(17,19),(15,16),(13,10),(15,7),(15,3),(20,6),(20,19)])
    exhibit(p,19,1,"对战记录  ·  从南侧球场开始，向两名学生发起挑战。北边等着你的是馆主黑连。")
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill="#193f39")
        tile(pic,"lawn",(2,0,28,26))
        tile(pic,"promenade",(9,1,21,21),(12,22,14,24))
        # Clay is a play surface, not the brick paving used on the
        # approach. Fine flecks wear away around each centre circle.
        d.rectangle((160,64,335,319),fill="#d88b59",outline="#af6646")
        for y in range(68,318,4):
            for x in range(164,335,4):
                k=speckle(x,y,89)
                if k%3==0:
                    d.line((x,y+k%4,x+1,y+k%4),fill=("#c78052","#e29860","#efaa6a")[k%7//3])
        d.line((161,192,334,192),fill="#ac604b",width=2)
        for a,b in [(4,11),(12,19)]:arena(d,10,a,20,b)
        for x in (6,22):
            for y in (3,8,14,20):bench(d,x,y,3)
        score(d,19,1,3)
        from .arena_inlays import clay
        clay(p,pic,d)
        for x0,x1 in [(10,11),(15,20)]:
            u=x0*16;v=22*16;c=(x1+1)*16-1
            d.rectangle((u,v,c,v+31),fill="#3e6951",outline="#325664")
            for j in range(u+2,c,7):
                for k in (v+6,v+17):
                    d.ellipse((j-2,k-4,j+5,k+4),fill="#639c53",outline="#39634d")
                    d.line((j-1,k-2,j+2,k-3),fill="#abd160")
            d.rectangle((u,v+24,c,v+31),fill="#d59769",outline=WOOD)
            d.line((u+1,v+25,c-1,v+25),fill=PALE)
        for x in (4,26):
            a=x*16+8
            d.line((a,3,a,384),fill=WOOD,width=4)
            for y in range(8,380,24):
                d.rectangle((a-3,y-4,a+3,y+4),fill="#dbab7b",outline=WOOD)
        # School's back porch extends south of the playable yard.
        d.rectangle((76,394,422,451),fill="#8a4a45",outline=WOOD)
        for y in range(395,448,7):
            d.line((78,y,420,y),fill="#e79262",width=3)
            d.line((78,y+4,420,y+4),fill="#613d48")
        doormat(d,13,24,1,PALETTES[0])
    p.depth.append(paint)


@each([],["b2_zone_7"])
def eatery(p):
    for x,y,g,n,text in [
            (5,8,179,"伯特","看我的拿手好菜！连盘子都是热的。"),
            (16,14,178,"寇恩","热菜出锅时刚好把水倒满，才能让客人安心享用。"),
            (13,10,85,"天桐","这里曾经是道馆。现在，我们一起招待从各地来的客人。")]:
        inside(p,x,y,g,n,text)
    dress(p,"三曜市·三兄弟餐厅",(3,1,19,18),0,[(9,4,13,18),(4,6,8,15),(14,6,18,15)],
          [("gallery",12,1,3),("stove",4,1,3),("drawers",16,1,4),
           ("register",6,3,5),("tank",15,3,2),("leaf",3,5),("leaf",19,5),
           ("leaf",3,15),("leaf",19,15),("sofa",4,17,3),("sofa",15,17,3)]
          +[("tea",x,y,3)for x in (5,15)for y in (6,9,12,15)],
          "照片里，三兄弟站在一道红色的帷幕前。脚下还有三块不同颜色的踏板。",
          spawn=(11,18),zoom=1.34,details=place_settings,
          subjects=[((6,9),"伯特的招牌菜。掀开锅盖，一股辛辣的香味扑鼻而来！"),
                    ((16,12),"杯壁上凝着水珠。寇恩在饮料里放了几片薄荷叶。"),
                    ((7,15),"天桐调了两份沙拉。嫩叶上还沾着细小的水珠。")],
          service=host(["三个人一起开店，比从前还热闹。","要坐在靠窗的位子吗？","这杯水来得真及时。","我特意绕到这儿来吃午饭。"],"食客"))


def place_settings(pic,d,theme):
    # The three old gym symbols are woven into the runner. Coloured
    # settings correspond to the courses on the left and right.
    fabrics=("#5d965a","#be5940","#3e7caa")
    for i,k in enumerate([1,0,2]):
        u=160+24*i;v=218
        d.polygon([(u-12,v),(u,v-13),(u+12,v),(u,v+13)],fill=GOLD,outline=WOOD)
        d.polygon([(u-9,v),(u,v-10),(u+9,v),(u,v+10)],fill="#fff0c3")
        emblem(d,u,v,k)
    for j,x in enumerate((5,15)):
        for i,y in enumerate((6,9,12,15)):
            k=((2,1,2,0),(0,1,2,0))[j][i]
            u=x*16+23;v=y*16+4
            d.rectangle((u-13,v-5,u+13,v+5),fill=fabrics[k],outline=WOOD)
            d.line((u-11,v+6,u+11,v+6),fill=GOLD)
            d.ellipse((u-7,v-5,u+7,v+4),fill=PALE,outline=WOOD)
            if k==2:
                for a in (-3,3):
                    d.rectangle((u+a-2,v-6,u+a+2,v+1),fill="#6ec6e1",outline=INK)
                    d.line((u+a-1,v-4,u+a-1,v-2),fill=PALE)
                    d.point((u+a+1,v-6),fill="#438b54")
            elif k==1:
                d.ellipse((u-5,v-4,u+5,v+2),fill="#c7602c",outline=WOOD)
                for a in (-3,0,3):d.line((u+a,v-2,u+a-1,v),fill="#ffda78")
            else:
                for a in (-3,2,0):d.ellipse((u+a-2,v-4+(a%3),u+a+2,v+1+(a%3)),fill="#9ace50",outline="#387353")
                d.line((u-1,v,u+1,v-1),fill="#ea714e",width=2)


def emblem(d,u,v,k):
    color=["#76ce71","#f36847","#5eabdf"][k]
    if k==0:
        d.polygon([(u-5,v+4),(u-5,v),(u-2,v-4),(u+5,v-5),(u+4,v+2),(u,v+5)],
                  fill=color,outline=INK)
        d.line((u-5,v+5,u+2,v-2),fill="#345b48")
    elif k==1:
        d.polygon([(u-4,v+3),(u-5,v-1),(u-3,v),(u,v-6),(u+2,v-2),(u+4,v-3),(u+5,v+2),(u+1,v+5),(u-2,v+5)],fill=color,outline=INK)
        d.line((u,v,u+1,v+3),fill=GOLD,width=2)
    else:
        d.polygon([(u,v-6),(u+5,v+1),(u+4,v+4),(u,v+6),(u-4,v+4),(u-5,v+1)],fill=color,outline=INK)
        d.line((u-2,v,u-2,v+2,u,v+3),fill="#d7f6fa")


@each(["bw_gym_striaton"],[])
def curtains(p):
    # Two tile islands were joined by an accidental 'ride' at the door.
    # The waiter now has a real serving aisle instead.
    unproject(p,"curtain")
    p.art["unova_marks"]="drapes"
    p.data["unova_staging"]={"u1_badge_1":{"story":[12,3],"guest1":[9,3],"guest2":[15,3]}}
    inside(p,15,41,187,"向导","看帷幕上的图案。选克制它的踏板，绿叶是草，红火是火，蓝色水滴是水。")
    parts=[("stove",4,2,3),("drawers",18,2,3),("leaf",7,3),("leaf",17,3),
           ("work",3,11,3),("tank",19,11,3),("register",5,41,3),("leaf",18,41)]
    for x in (5,18):
        for y in (7,10,18,21,28,31,38):parts.append(("tea",x,y,2))
    for y in (14,24,34):
        parts.extend([("exhibit",3,y,8),("exhibit",14,y,8)])
    dress(p,"三曜市道馆·餐厅",(3,2,21,42),0,[(8,3,16,11),(8,15,16,22),(8,25,16,32),(8,35,16,41)],
          parts,"锅里飘出一阵香味，炉灶上贴着一张写有今日菜式的纸。",
          details=theater,skip={(9,14),(9,24),(9,34)},spawn=(12,41),zoom=1.32)
    p.road_requests.clear()
    p.linking([(11,42),(15,36),(12,34),(9,31),(9,26),(12,24),(15,21),(12,16),(12,14),(12,4)])


def theater(pic,d,theme):
    from .arena_inlays import menu
    menu(d)
    for y,k in ((34,1),(24,2),(14,0)):
        v=y*16
        for a,b in [(48,175),(224,351)]:
            d.rectangle((a,v-15,b,v+15),fill="#692d47",outline=INK)
            for u in range(a+2,b-2,9):
                d.rectangle((u,v-13,u+4,v+13),fill="#af3b46")
                d.line((u,v-13,u,v+10),fill="#e7664e")
            d.line((a,v+11,b,v+11),fill=GOLD,width=2)
            d.line((a,v-14,b,v-14),fill=WOOD,width=3)
        for x in (10,14):
            u=x*16+8
            d.ellipse((u-8,v-6,u+7,v+9),fill="#fff1be",outline=INK)
            emblem(d,u,v+1,k)
        for j,x in enumerate((9,12,15)):
            u=x*16;v1=(y+2)*16
            d.rounded_rectangle((u,v1,u+15,v1+15),3,fill="#42344a",outline=INK)
            d.rectangle((u+2,v1+1,u+13,v1+12),fill=PALE,outline=GOLD)
            emblem(d,u+8,v1+7,j)


def auditorium(pic,d,theme):
    # Control booths and a raised ring. Keep the two-bank partition
    # aligned to the gap at the middle, not to the camera.
    tile(pic,"basalt",(4,8,30,21),(31,13,41,17))
    tile(pic,"quay",(31,14,41,16))
    d.rectangle((112,144,447,335),fill="#567b97",outline=INK)
    for u in range(116,445,16):
        d.line((u,146,u,333),fill="#597e9a",width=8)
    for a,color in [(148,"#d7715b"),(399,"#64b1c3")]:
        d.rounded_rectangle((a,209,a+13,270),5,fill=color,outline=PALE)
    for x in range(32,42,3):
        a=x*16+8;v=15*16+8
        d.line((a+2,v-4,a-2,v,a+2,v+4),fill=PALE,width=2)
    from .hallmarks import rondel
    # Separate folding seats from the one-tile aisles between the banks.
    for y in (6,7,22,23):
        v=y*16
        for x in range(5,41,4):
            body,lit=("#597397","#9cbbd6") if x<23 else ("#974f60","#e6907b")
            d.rectangle((x*16,v-6,x*16+47,v+14),fill="#4e566c")
            for u in range(x*16+1,x*16+47,12):
                d.rounded_rectangle((u,v-5,u+10,v+10),2,fill=body,outline=INK)
                d.line((u+1,v-3,u+9,v-3),fill=lit,width=2)
                d.line((u+2,v+3,u+8,v+3),fill=INK)
                d.line((u+2,v+5,u+8,v+5),fill=lit,width=2)
                for a in (u+1,u+9):
                    d.line((a,v+2,a,v+8),fill="#8090a3")
                    d.line((a,v+10,a,v+13),fill=INK)
    arena(d,7,9,27,20,trim="#fff4c9",line="#5d7d90")
    rondel(d,279,239,244,theme,17)
    score(d,13,5,9)
    d.rectangle((41*16+8,13*16+9,43*16+2,17*16+9),fill="#25273e",outline="#65494c")
    for v in (14,15,16):
        u=42*16;v=v*16
        d.line((u+2,v+4,u+7,v+8,u+2,v+12),fill=GOLD,width=2)
    for x in (4,30):
        for y in (9,19):
            u=x*16;v=y*16
            d.rectangle((u-2,v-6,u+12,v+10),fill="#4f556b",outline=INK)
            d.ellipse((u-2,v-5,u+12,v+8),fill="#7b84a1",outline=INK)
            d.ellipse((u+1,v-2,u+9,v+5),fill="#bde7ee",outline="#5c85a8")
            d.line((u+3,v,u+6,v),fill="#fbfded",width=2)


@each([],[192,193])
def championship(p):
    if p.data["unova_zone_id"]==193:
        pos=(3,4,41,24)
        pieces=[("exhibit",13,5,9),("work",35,5,5),("work",35,20,4)]
        pieces.extend(("exhibit",x,y,3)for y in (6,7,22,23)for x in range(5,41,4))
        pieces.extend(("exhibit",x,y,1)for y in (9,19)for x in (4,30))
        inside(p,32,12,72,"裁判","现在是参观时间。要报名参加挑战，请从右边的出口回到大厅。")
        dress(p,"世界锦标赛·赛场",pos,2,None,pieces,"积分牌正在重置。下一轮的比赛名单会在这里显示。",
              extra=cells(42,14,42,16),details=auditorium,spawn=(40,15),zoom=1.22)
        p.road_requests.clear()
        p.linking([(41,14),(35,15),(27,15),(18,15),(5,18),(5,11),(24,12),(32,15),(41,16)])
        return
    def lobby(pic,d,theme):
        doorway(d,14,1)
        from .hallmarks import rondel
        score(d,12,3,7)
        # A narrow neck in the carpet follows the width between the counters.
        d.rectangle((224,262,271,315),fill=theme[2])
        for u,s in ((224,1),(271,-1)):
            d.line((u,268,u,306),fill=theme[1])
            for h in (1,4):d.line((u+s*h,268,u+s*h,306),fill=theme[3])
        rondel(d,247,354,244,theme,17)
        for x in (8,22):
            for y in (9,15,21):
                u=x*16+8;v=y*16+8
                d.polygon([(u-6,v),(u,v-6),(u+6,v),(u,v+6)],fill="#d0dce1",outline="#6d8aa2")
                d.ellipse((u-3,v-3,u+3,v+3),fill=GOLD,outline=WOOD)
        for v in (8,13,20,24):
            u=247;v=v*16+7
            d.line((u-4,v+2,u,v-2,u+4,v+2),fill=PALE,width=2)
    dress(p,"世界锦标赛·大厅",(3,1,27,25),2,[(13,3,16,16),(12,19,18,25),(4,12,9,19),(20,12,26,19)],
          [("chart",6,1,3),("exhibit",12,3,7),("gallery",21,1,4),("leaf",3,3),("leaf",27,3),
           ("register",4,7,3),("register",24,7,3),("register",10,18,4),("register",17,18,4),
           ("tv",4,12,3),("tv",24,12,3),("sofa",4,18,4),("sofa",23,18,4),
           ("desk",8,14,3),("tea",20,14,3),("tank",5,24,4),("tank",22,24,4),
           ("leaf",3,25),("leaf",27,25),("leaf",9,8),("leaf",21,8)],
          "报名处在入口左前方。沿正中的地毯往里走，可以从北门进入赛场参观。",
          service=host(["报完名，先看看对阵表。","今天会轮到谁当我的对手？","有点紧张啊。","屏幕上会显示对战组合。",
               "这边是参观通道。","去大厅左侧就能报名。","我会记录参赛选手的胜场。","想练习的话记得先调整队伍。"],"观赛者"),
          details=lobby,zoom=1.28,spawn=(15,25))
    for spot,line in [((18,18),"参观赛场请走北侧通道。左侧柜台负责报名。"),((8,14),"对阵表上记着刚打完的一场轮盘对战。")]:
        exhibit(p,*spot,line)
    p.data["unova_anchors"]["side1"]=[12,17]
    p.guests.add((12,17))
    p.data["street_actors"]=sorted(p.guests)


NIGHT=("#797298","#434363","#764976","#eda3a1","basalt")


def cabinet(d,x,y):
    u=x*16;v=y*16
    d.rectangle((u,v-14,u+29,v+14),fill="#36324d",outline=INK)
    d.rectangle((u+2,v-12,u+27,v+11),fill="#5e5271",outline="#908596")
    for a,b,r in [(u+11,v+2,8),(u+21,v-6,4)]:
        d.ellipse((a-r,b-r,a+r,b+r),fill="#332e45",outline=INK)
        d.ellipse((a-r+2,b-r+2,a+r-2,b+r-2),outline="#867694")
        d.ellipse((a-2,b-2,a+2,b+2),fill="#64647d")


def stage(pic,d,theme):
    from .arena_inlays import soundcheck
    soundcheck(d)
    tile(pic,"slate",(1,1,15,5))
    for x in (1,14):
        for y in (3,7,12):cabinet(d,x,y)
    for y in (0,5):
        v=y*16+10
        for x in range(48,225,5):
            d.rectangle((x,v,x+3,v+2),fill=GOLD if x%2 else "#ee8396",outline="#814363")
    # A compact drum kit faces the crowd; the band stand to either side.
    u=5*16+8;v=3*16+5
    for i in (-1,1):
        a=u+13*i
        d.line((a,v-9,a,v+10),fill=INK,width=3)
        d.ellipse((a-7,v-12,a+7,v-7),fill="#dda84c",outline=INK)
        d.line((a-4,v-11,a+3,v-11),fill=PALE)
    d.ellipse((u-9,v-7,u+9,v+10),fill=PALE,outline=INK,width=2)
    d.ellipse((u-6,v-4,u+6,v+7),fill="#d7566e",outline=INK)
    d.line((u-2,v+2,u+1,v-2,u+3,v+3),fill=PALE)
    for x,y in ((7,4),(12,3)):
        u=x*16+8;v=y*16+8
        d.line((u-5,v+3,u+5,v+3),fill=INK,width=2)
        d.line((u,v+1,u,v-14),fill=INK,width=3)
        d.line((u,v,u,v-14),fill="#afaab8")
        d.line((u-5,v-16,u+4,v-13),fill=INK,width=4)
        d.ellipse((u-6,v-19,u-2,v-14),fill=PALE,outline=INK)
    for i in range(6):
        for j in range(5):
            if j>=2 and 1<=i<=4:continue
            u=3*16+i*30;v=6*16+j*21
            d.polygon([(u,v),(u+7,v+5),(u,v+10),(u-7,v+5)],outline=("#895d79","#857396")[(i+j)%2])
    for u in (56,207):
        d.rectangle((u-5,0,u+5,9),fill=INK)
        d.rectangle((u-3,3,u+3,7),fill="#f9cb77")


@each([],[455,"b2_gym_virbank"])
def club(p):
    if p.data["unova_zone_id"]==455:
        inside(p,7,3,187,"向导","前面就是舞台。先找左边的鼓手和右边的吉他手，等他们停下来再和馆主说话吧。")
        def foyer(pic,d,theme):
            doorway(d,8,0)
            cabinet(d,9,9)
            # Northward cellar stairs reach the backstage landing.
            for j in range(5):
                b=16*(12-j)
                for i in range(4):
                    d.rectangle((16,b+i*4,131,b+i*4+3),fill=("#585671","#8d889c","#635f82","#9d99b4")[i])
                    d.line((17,b+i*4+3,130,b+i*4+3),fill="#403358")
            for u in (22,56,116):
                v=10*16+9
                d.line((u-5,v+3,u,v-3,u+5,v+3),fill="#ffe3a7",width=2)
        dress(p,"立涌市道馆·地下通道",(1,1,10,15),NIGHT,[(6,2,9,6),(1,13,4,15)],
              [("gallery",1,1,3),("books",1,4,2),("register",3,5,2),
               ("leaf",5,1),("leaf",10,1),("sofa",6,14,3),("exhibit",9,9,2)],
              "手绘海报上写着今晚的演出阵容。舞台在北门后面。",details=foyer,zoom=1.32,extra={(8,0)},spawn=(2,14))
        return
    inside(p,3,10,22,"听众","鼓点停下来时，我甚至能听见自己心跳的声音！")
    inside(p,12,11,20,"听众","吉他手在舞台右边。")
    dress(p,"立涌市道馆·现场舞台",(1,1,15,14),NIGHT,[(5,9,11,14)],
          [("exhibit",x,y,2)for x in (1,14)for y in (3,7,12)]
           +[("exhibit",4,3,3),("exhibit",7,4),("exhibit",12,3)],
          "音箱后面写着一个名字，看起来是乐手在上面签的字。",details=stage,zoom=1.35,spawn=(8,13))
    p.art["unova_marks"]="soundcheck"
