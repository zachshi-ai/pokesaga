"""Matching cabin pads, four isolated breakers, cooling vessel and command deck."""
from PIL import ImageDraw
from .habitation import each,INK,PALE,GOLD,doormat,carpet,trim_room,furnish,footprints,exhibit
from .platforms import decks,arrow
from .soundstage import side_door
from .moorings import DARK,RIM,STEEL,LIGHT,BRASS,SEA,accumulator,turbine,cabinet_row
from .pastures import patch
from .native import coords
from .tiles import speckle,surface
from .centers import monitor
from .plan import cells

HULL=("#94bdbf","#42587a","#358398","#9fe8d5","quay")
BUNK=("#b9c7bf","#4b6179","#5379a2","#9cceed","teak")
CONTROL=("#7896aa","#364561","#913d52","#e8b46f","basalt")
CORAL="#f89773"

# Pair the colours *and* insignia, with a distinct lightning emblem
# reserved for the four relay islands. The bulbs number those circuits.
LINKS=[
    ((553,4,7),(559,2,2)),((553,4,12),(575,2,2)),
    ((553,18,7),(577,21,2)),((553,18,12),(578,29,8)),
    ((559,10,8),(576,29,2)),((560,2,2),(575,2,8)),
    ((560,10,8),(578,29,2)),((560,2,8),(577,29,2)),
    ((560,10,2),(577,21,8)),((575,10,2),(578,21,8)),
    ((576,21,8),(577,29,8)),
]
PADS={pt:(i,dest) for i,(a,b) in enumerate(LINKS) for pt,dest in ((a,b),(b,a))}


def telepad(d,x,y,k=11):
    u=x*16+8;v=y*16+8
    tone=BRASS if k<4 else ["#90e8af","#c2aff6","#7cd2ec",CORAL][(k-4)%4] if k<11 else SEA
    for pad,c in [(10,INK),(9,STEEL),(8,DARK),(7,tone),(6,RIM)]:
        d.rounded_rectangle((u-pad,v-pad,u+pad,v+pad),pad//2,fill=c)
    if k<4:
        d.polygon([(u,v-5),(u+3,v-5),(u,v-1),(u+4,v-1),(u-2,v+5),(u,v+1),(u-4,v+1)],fill=tone)
        for j in range(k+1):
            a=u+4*j-2*k
            d.rectangle((a-2,v+6,a+2,v+11),fill=DARK)
            d.rectangle((a-1,v+7,a+1,v+9),fill=PALE)
    elif k<8:
        d.line((u,v-5,u+5,v,u,v+5,u-5,v,u,v-5),fill=tone,width=2)
        d.line((u-1,v,u+1,v),fill=LIGHT)
    elif k<11:
        for i in (-3,2):arrow(d,u,v+i,0,-1,tone,size=4)
    else:
        d.ellipse((u-4,v-4,u+4,v+4),outline=SEA,width=2)
        d.rectangle((u-1,v-1,u+1,v+1),fill=PALE)


def grate(d,l,t,r,b):
    x=l*16;v=t*16;u=r*16+15;z=b*16+15
    d.rectangle((x,v,u,z),fill=RIM,outline=DARK,width=2)
    for i in range(x+5,u-5,5):
        d.line((i,v+3,i,z-4),fill=DARK,width=2)
        d.line((i+2,v+3,i+2,z-4),fill=STEEL)
    for j in [v+3,z-3]:
        d.line((x+2,j,u-1,j),fill=DARK,width=2)
        d.line((x+2,j-1,u-1,j-1),fill=BRASS)


def hatch(d,x,y,down=False):
    u=x*16;v=y*16
    if down:
        doormat(d,x,y,1,CONTROL)
        return
    d.rounded_rectangle((u-10,v-21,u+25,v+15),8,fill=RIM,outline=DARK,width=2)
    d.rounded_rectangle((u-7,v-18,u+22,v+13),6,fill=STEEL,outline=LIGHT,width=2)
    d.rounded_rectangle((u-3,v-14,u+18,v+9),5,fill=DARK)
    d.rectangle((u-3,v+3,u+18,v+14),fill=DARK)
    for i in (-6,17):
        d.rectangle((u+i,v-5,u+i+3,v+1),fill=BRASS,outline=DARK)
    for j in (1,8):arrow(d,u+8,v+j,0,-1,LIGHT,size=4)


def rail(d,u,y,z):
    d.line((u,y,u,z),fill=DARK,width=5)
    d.line((u,y,u,z),fill=STEEL,width=3)
    d.line((u+1,y,u+1,z),fill=LIGHT)
    for v in range(y,z,16):d.line((u-2,v,u+2,v),fill=RIM,width=3)


def walkway(pic,floor,main):
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width-1,pic.height-1),fill=DARK)
    for u in range(10,pic.width-6,45):
        for i in [0,9]:rail(d,u+i,0,pic.height)
        d.rectangle((u-5,0,u+13,pic.height),fill="#242e45")
    for x,y in sorted(floor):
        a=x*16;v=y*16
        pic.paste(surface("quay" if (x,y)in main else "basalt",speckle(x,y,11)%5),(a,v))
        if (x,y-1) not in floor:
            d.rectangle((a,v-9,a+15,v+1),fill=STEEL,outline=DARK)
            d.line((a,v-3,a+15,v-3),fill=RIM,width=2)
        if (x,y+1) not in floor:
            d.rectangle((a,v+14,a+15,v+22),fill=RIM,outline=DARK)
            d.line((a,v+14,a+15,v+14),fill=BRASS)
        for side in [-1,1]:
            if (x+side,y)not in floor:rail(d,a+(1 if side<0 else 14),v,v+15)
    return d


@each([],[553])
def relay(p):
    p.data["name"]="等离子驱逐舰·配电室"
    p.art["unova_marks"]="frigate"
    main=cells(9,3,13,15)|{(11,2),(11,16)}
    wings=set().union(*(cells(x,y,x+3,y+2) for x in (3,16)for y in (6,11)))
    floor=main|wings
    mask=patch(p)
    for x,y in floor-{(9,5),(13,5),(9,14),(13,14)}:mask[y,x]=True
    decks(p,(11,13),mask=mask,zoom=1.48)
    exhibit(p,13,14,"电网分成四路。请从甲板下到北舱，进房间找带闪电的地板。传送后踩下旁边的开关。")
    for x,s in ((5,1),(17,-1)):
        for y in (7,12):p.linking([(x,y),(x+s,y)])
    def paint(pic):
        d=walkway(pic,floor,cells(10,3,12,15)|wings)
        for y in (7,12):
            for x in (6,16):
                cable(d,x,y)
        for x in (9,13):
            for y in (5,14):monitor(d,x,y)
        for x,y in p.ports:
            if x==11:hatch(d,x,y,y==16)
            else:telepad(d,x,y,PADS[553,x,y][0])
        for x in (7,14):
            for y in (7,12):turbine(d,x*16+16,y*16+9,13,y)
        for x in (6,16):
            for y in (7,12):
                a=x*16;v=y*16
                d.rectangle((a,v,a+15,v+15),fill=DARK,outline=BRASS)
    p.depth.append(paint)


@each([],[558])
def corridors(p):
    # The forward and aft corridors are separate. Both return to the
    # *current* berth. Do not connect the two via a fake gap in the hull.
    rooms=[(12,13,20,28),(12,37,20,53)]
    floor=patch(p,*rooms)
    walls=[(15,19,17,22),(15,45,17,48)]
    for x,y in [(16,16),(16,26),(16,38),(16,51)]:walls.append((x-1,y,x+1,y))
    floor[patch(p,*walls)]=False
    for x,y in p.ports:floor[y,x]=True
    decks(p,(14,23),mask=floor,zoom=1.47,box=(9,9,24,58))
    exhibit(p,16,16,"北舱  ·  左列一至三号，右列四至六号。进舱后走上黄色闪电板，可以到对应的断电开关。")
    exhibit(p,16,38,"南舱  ·  右边第二间是休息舱，左边两扇门通往同一间食堂。")
    p.art["compartment_names"]=["北舱通道","南舱通道"]
    p.art["compartment_zoom"]=1.78
    p.data["name"]="等离子驱逐舰"
    p.art["compartments"]=[[10*16,(t-3)*16,13*16,(b-t+8)*16] for l,t,r,b in rooms]
    def paint(pic):
        d=walkway(pic,coords(floor),{(x,y) for x,y in coords(floor) if x in (13,14,18,19) or y in (17,24,42,50)})
        for l,t,r,b in rooms:
            for j in range(t,b+1,3):
                for x in (12,20):
                    u=x*16+6;v=j*16+6
                    d.rectangle((u,v,u+4,v+4),fill=SEA,outline=DARK)
        for y in (16,26,38,51):cabinet_row(d,15,y)
        for y in (19,46):accumulator(d,15,y,"#83cfe0")
        hatch(d,16,22)
        hatch(d,16,45,True)
        for wing in (11,21):
            for n,y in enumerate([15,21,27,39,45,51]):
                side_door(d,wing,y,wing==21)
                plate(d,wing*16+8,y*16-12,assignments(wing,n),BRASS if n<3 else SEA)
    p.depth.append(paint)


CONTENTS={
    559:("一号舱","一号电网由左上的传送板控制。右下的菱形板可以到另一侧的休息舱。",
         [("work",4,2,4),("drawers",4,3,2),("drawers",7,3,2),("tv",9,2,3),
          ("sofa",4,7,2),("sofa",7,7,2),("tea",4,9,5)],(3,6,8,9)),
    560:("二号舱","联络板  ·  跨舱传送板使用配对的图案，黄色闪电板才通往开关。",
         [("chart",4,2,5),("exhibit",4,3,3),("sofa",4,7,5),("tea",4,9,5)],(4,4,8,6)),
    575:("三号舱","上方的闪电板连到二号电网。对面六号舱的右下角通往最后一路开关。",
         [("books",4,2,5),("work",4,7,4),("drawers",4,9,4),("tv",10,9,2)],(4,4,8,6)),
    576:("四号舱","铺位已整理好。面对床铺调查就能休息。",[],None),
    577:("五号舱","三号电网  ·  检修时走左上方有三点的黄色传送板。",
         [("tank",23,2,5),("tea",23,3,5),("stove",23,7,2),("drawers",26,7,2),
          ("work",23,9,5)],(23,4,27,6)),
    578:("六号舱","四号电网  ·  检修人员请从右下方传送。其余地板通往其他舱室。",
         [("tv",21,2,3),("work",25,2,3),("tea",23,7,5),("sofa",23,9,5)],(22,4,28,6)),
    579:("值班室","值班记录上写着让人换班的时间。纸张还贴着新胶带。",
         [("chart",4,2,5),("books",1,2,3),("desk",4,4,5),("sofa",2,7,3),
          ("sofa",7,7,3),("work",9,2,3),("drawers",2,9,8)],(3,5,9,8)),
    581:("休息舱","这是下班船员的休息舱。面对床铺可以休息。",[],None),
    580:("医务室","药品已经全部封箱。要休息的话，可以到南边隔壁的船员铺位。",
         [("work",22,2,5),("tv",28,2,3),("drawers",23,3,4),("tea",23,6,4),
          ("sofa",23,8,4),("tank",28,9,3)],(22,4,27,7)),
    582:("货物室","冷藏物资请放在靠墙的柜子里。两排柜子之间要留出推车通道。",
         [("drawers",21,2,6),("tank",27,2,4),("drawers",22,4,3),("drawers",26,4,3),
          ("tea",22,7,7),("drawers",22,9,5)],(21,5,29,6)),
}


@each([],list(CONTENTS))
def cabins(p):
    tag=p.data["unova_zone_id"]
    title,note,parts,rug=CONTENTS[tag]
    berth=tag in (576,581)
    port=tag in (559,560,575,579)
    l,r=(1,11) if port else (20,30)
    theme=BUNK if berth else HULL if tag<=578 else CONTROL
    p.data["name"]="等离子驱逐舰·"+title
    if berth:
        # Compute the interaction cells from the actual beds so the
        # adjacent worktops can never trigger a rest.
        parts=[("work",23,2,2),("work",26,2,2)]
        parts+=[("bed",x,y)for x in (23,26)for y in (3,6,8)]
        if tag==581:parts+=[("chart",20,2,3),("tank",28,2,3)]
    if berth!=(p.data["unova_zone"] in ("plasma_frigate_15","plasma_frigate_20")):raise ValueError((tag,"berth"))
    if berth:p.data["unova_bunks"]=sorted(footprints([q for q in parts if q[0]=="bed"]))
    floor=patch(p,(l,2,r,9))
    for x,y in p.ports:floor[y,x]=True
    for x,y in footprints(parts):floor[y,x]=False
    decks(p,(l+5,5),mask=floor,zoom=1.94)
    if not berth:exhibit(p,*({559:(4,3),560:(4,3),577:(23,3)}.get(tag,parts[0][1:3])),note)
    elif tag==581:exhibit(p,20,2,note)
    for w in p.warps:
        x,y=w["at"]
        if y==5:continue
        i,(room,u,v)=PADS[tag,x,y]
        assert w["to"]["map"]=="unova_b2_zone_"+str(room)
        assert w["to"].get("arrival_from",w["to"]["at"])==[u,v]
    def paint(pic):
        d=trim_room(pic,l,2,r,9,theme)
        if rug:carpet(d,rug,theme)
        if berth:
            for y in (6,7,8,9):
                d.line((401,y*16+5,414,y*16+5),fill=BRASS)
        furnish(d,theme,parts)
        if tag==560:cabinet_row(d,4,3)
        outfits(d,tag,l)
        for x,y in p.ports:
            if y==5:side_door(d,x,y,port)
            else:telepad(d,x,y,PADS[tag,x,y][0])
    p.depth.append(paint)


@each([],[583])
def mess(p):
    p.data["name"]="等离子驱逐舰·食堂"
    parts=[("stove",1,3,3),("work",4,3,4),("tank",10,3,2),("register",2,5,5),
           ("drawers",1,14,3),("tea",6,14,4),("sofa",6,12,3),("register",1,18,4),
           ("tea",8,17,4),("drawers",6,20,6)]
    parts.extend([(k,x,y,w) for y,k in ((8,"tea"),(9,"sofa"))for x,w in ((2,4),(7,3))])
    p.npcs[0].update(name="厨师",lines=["炉子已经关了，今天的晚餐是冷盘。回船舱的话，两扇门都能走。"])
    floor=patch(p,(1,3,11,20),(12,6,12,6),(12,16,12,16))
    for x,y in footprints(parts):floor[y,x]=False
    decks(p,(5,10),mask=floor,zoom=1.72)
    exhibit(p,2,5,"菜单写着今日浓汤，背面却画了一条从厨房直通冷库的路线。")
    def paint(pic):
        d=trim_room(pic,1,3,11,20,BUNK)
        carpet(d,(1,7,10,10),CONTROL,1)
        carpet(d,(5,11,10,15),HULL)
        furnish(d,BUNK,parts)
        supper(d)
        for y in (6,16):side_door(d,12,y,True)
    p.depth.append(paint)


@each([],[554])
def cell(p):
    p.data["name"]="等离子驱逐舰·下层舱门"
    floor=patch(p,(7,1,15,7),(11,0,11,0))
    floor[patch(p,(7,4,9,4),(13,4,15,4))]=False
    decks(p,(11,3),mask=floor,zoom=2.04)
    def paint(pic):
        d=trim_room(pic,7,1,15,7,CONTROL)
        cabinet_row(d,7,4)
        cabinet_row(d,13,4)
        for s in (8,14):
            for j in range(4):
                u=16*s+j*7-2
                d.line((u,46,u+3,46),fill=LIGHT,width=2)
                d.line((u,48,u+3,48),fill=SEA if j!=2 else CORAL,width=2)
        hatch(d,11,0)
        carpet(d,(10,3,12,6),HULL)
        telepad(d,11,5)
    p.depth.append(paint)


@each([],["colress_lab"])
def laboratory(p):
    p.data["name"]="等离子驱逐舰·研究室"
    parts=[("work",5,3,5),("chart",1,3,3),("tv",11,3,3),
           ("books",1,9,2),("books",12,9,2),("exhibit",3,11,3),("exhibit",9,11,3)]
    floor=patch(p,(1,3,13,15))
    for x,y in footprints(parts):floor[y,x]=False
    for x in (2,10):floor[5:8,x:x+3]=False
    decks(p,(7,13),mask=floor,reserve={(7,4)},zoom=1.32)
    exhibit(p,4,11,"记录曲线在训练家靠近时突然升高。有人在这一段旁边画了三个问号。")
    def paint(pic):
        d=trim_room(pic,1,3,13,15,HULL)
        carpet(d,(5,4,9,10),CONTROL,2)
        for x in (2,10):accumulator(d,x,5,SEA)
        grate(d,5,12,9,12)
        furnish(d,HULL,parts)
        for x in (3,9):cabinet_row(d,x,11)
        telepad(d,7,14)
    p.depth.append(paint)


@each([],[556])
def chiller(p):
    p.data["name"]="等离子驱逐舰·制冷舱"
    p.data["unova_staging"]={"u2_ship_ice":{"story":[12,16],"guest1":[10,17]}}
    floor=patch(p,(5,9,19,18),(11,19,13,19),(12,20,12,20))
    floor[patch(p,(9,9,15,14),(5,13,7,13),(17,13,19,13))]=False
    decks(p,(12,18),mask=floor,reserve={(12,16),(10,17)},zoom=1.5)
    for x in (6,18):exhibit(p,x,13,"压缩机高负荷运转。舱壁在震动，机器外层凝着厚厚的霜。")
    def paint(pic):
        d=walkway(pic,coords(floor)|cells(5,9,19,18),cells(9,15,15,19))
        for x in (5,17):
            cabinet_row(d,x,13)
            for y in (10,16):turbine(d,56 if x==5 else 344,y*16,19,y)
        for x in (9,14):
            grate(d,x,9,x+1,14)
        u=200;v=229
        for width,drop,fill in [(47,0,DARK),(45,-3,STEEL),(42,-4,RIM),(39,-7,LIGHT),
                                (37,-11,"#287687"),(33,-13,"#57b1c4")]:
            d.rounded_rectangle((u-width,v-95-drop,u+width,v+drop),13,fill=fill,outline=INK)
        for i in range(15):
            a=u+speckle(i,5,6)%60-30
            b=v-23-speckle(i,12,6)%46
            d.ellipse((a,b,a+3,b+3),outline="#e4fbff")
        for i in (-30,-5,17):
            a=u+i
            d.polygon([(a,v-72),(a+10,v-79),(a+15,v-78),(a,v-33)],fill="#a5ebed")
        for i in (-22,0,22):
            d.polygon([(u+i-10,v-16),(u+i-5,v-31),(u+i,v-44),(u+i+8,v-26),(u+i+9,v-17)],
                      fill="#77c4d5",outline=LIGHT)
        for y in (v-94,v-14):
            d.rounded_rectangle((u-42,y,u+42,y+11),4,fill=STEEL,outline=DARK,width=2)
            d.line((u-39,y+2,u+39,y+2),fill=LIGHT)
            for i in range(-35,37,10):d.line((u+i,y+4,u+i,y+7),fill=RIM,width=3)
        hatch(d,12,20,True)
    p.depth.append(paint)


@each([],[557])
def bridge(p):
    p.data["name"]="等离子驱逐舰·指挥舱"
    cast={"story":[11,6],"guest1":[10,8],"guest2":[10,6]}
    p.data["unova_staging"]={"u2_purrloin":cast}
    floor=patch(p,(7,2,15,15),(10,16,10,16))
    parts=[("exhibit",7,2,3),("exhibit",13,2,3),("tv",10,2,3),
           ("sofa",8,4,2),("sofa",13,4,2),("work",7,12,3),("books",13,12,3)]
    for x,y in footprints(parts):floor[y,x]=False
    decks(p,(11,13),mask=floor,reserve=[tuple(q)for q in cast.values()],zoom=1.72)
    exhibit(p,7,12,"舱门外是巨人洞窟。左侧的小型传送板通向动力舱。")
    def paint(pic):
        d=trim_room(pic,7,2,15,15,CONTROL)
        carpet(d,(9,4,13,10),HULL,3)
        for x in (7,13):cabinet_row(d,x,2)
        furnish(d,CONTROL,parts)
        from .workbench import blueprint
        blueprint(d,136,194)
        d.line((165,28,175,28,180,21,184,35,188,29,198,29),fill=SEA,width=2)
        telepad(d,8,9)
        hatch(d,10,16,True)
    p.depth.append(paint)

# Gold panels follow 1–6 on the forward deck. Aft panels use the same
# pictograms as the rooms, including both doors into the mess.
def assignments(wing,n):
    return ([1,2,3,579,583,583] if wing==11 else [4,5,6,580,581,582])[n]


def plate(d,u,v,k,accent):
    from .railway import number
    d.rounded_rectangle((u-9,v-7,u+9,v+7),2,fill=RIM,outline=INK)
    d.rectangle((u-7,v-6,u+7,v+6),fill=DARK,outline=accent)
    if k<7:number(d,u+1,v+1,k,PALE)
    elif k==579:
        d.ellipse((u-4,v-4,u+4,v+4),fill=PALE)
        d.line((u,v-3,u,v,u+2,v+1),fill=INK)
    elif k==580:
        d.polygon([(u-5,v+1),(u+1,v-4),(u+5,v-1),(u-1,v+4)],fill=PALE)
        d.polygon([(u-5,v+1),(u-2,v-1),(u+1,v+2),(u-1,v+4)],fill=CORAL)
    elif k==581:
        d.rectangle((u-4,v-2,u+3,v),fill=PALE)
        d.line((u-5,v-4,u-5,v+3,u-5,v+1,u+5,v+1,u+5,v+3),fill=SEA,width=2)
    elif k==582:
        d.rectangle((u-4,v-3,u+4,v+3),fill=BRASS)
        d.line((u,v-3,u,v+3),fill=INK)
    else:
        d.line((u-3,v-4,u-3,v+4),fill=PALE)
        for i in (-5,-3,-1):d.line((u+i,v-4,u+i,v-1,u-3,v),fill=PALE)
        d.ellipse((u+2,v-4,u+5,v),fill=PALE)
        d.line((u+3,v,u+3,v+4),fill=PALE)


def outfits(d,tag,l):
    from .workbench import blueprint
    from .hearthpieces import papers
    from .calling_cards import cargo
    if tag<579:
        plate(d,16*l+88,11,(559,560,575,576,577,578).index(tag)+1,BRASS)
    else:plate(d,16*l+88,11,tag,SEA)
    if tag==559:blueprint(d,96,34)
    elif tag==575:papers(d,91,114,"#2a6881",True)
    elif tag in (576,581):
        tone=("#7b6098","#c5a9d6") if tag==581 else ("#31659e","#80c9e9")
        for x in (23,26):
            for j,y in enumerate((3,6,8)):
                u=x*16+2;v=y*16+26
                d.rectangle((u,v,u+26,v+2),fill=tone[0])
                d.rectangle((u,v,u+26,v),fill=tone[1])
        papers(d,385,34,tone[0])
    elif tag==577:blueprint(d,407,146)
    elif tag==578:
        blueprint(d,424,34)
        d.line((367,86,381,86,388,79,425,79,433,87,451,87),fill="#85b8c3",width=2)
        for j in (367,451):d.ellipse((j-3,83,j+3,89),outline="#b4e3cf",width=2)
        for j in range(4):
            x=400+6*j
            d.rectangle((x,103,x+2,104),fill=PALE)
    elif tag==579:
        papers(d,83,66,CORAL,True)
        d.rectangle((145,24,171,41),fill=RIM,outline=INK)
        for i in range(4):
            for j in range(3):
                u=148+6*i;v=27+4*j
                d.line((u,v,u+3,v),fill=SEA if (i+j)%3 else BRASS,width=2)
    elif tag==580:
        # Taped inventory and specimen bottles. The bunk next door is usable.
        for i in range(5):
            x=358+i*14
            d.rectangle((x,24,x+11,37),fill="#aac6c2",outline=INK)
            d.rectangle((x+4,25,x+7,34),fill="#fcf2cb")
            d.line((x+1,33,x+10,33),fill=STEEL)
        papers(d,403,100,"#7c649d",True)
        for i,c in enumerate((SEA,CORAL,BRASS)):
            x=379+5*i
            d.rectangle((x,96,x+4,102),fill=c,outline=INK)
            d.rectangle((x+1,94,x+3,95),fill=PALE)
    elif tag==582:
        for x in (362,381,400,419,438,455):cargo(d,x,118)
        for x in (360,386,416):cargo(d,x,39)
        for x in (364,384,428,448):cargo(d,x,69)


def supper(d):
    plate(d,111,26,583,SEA)
    for row,seats in [(8,[48,79,128,144]),(14,[111,142]),(17,[144,175])]:
        for u in seats:
            v=16*row+3
            d.ellipse((u-6,v-4,u+6,v+4),fill=LIGHT,outline=INK)
            d.ellipse((u-4,v-3,u+4,v+2),fill=PALE,outline="#c48f76")
            d.line((u-3,v,u+1,v-1),fill="#c8713a",width=2)
            d.rectangle((u+2,v-1,u+3,v+1),fill="#66ae5e")


def cable(d,x,y):
    # Keep the trench between the switch and the aisle clear. The cable
    # turns along the outside of the blade so it never reads as a bridge.
    s=1 if x==6 else -1
    u,v=x*16+8,y*16+8
    points=(u,v-8,u,v-22,u+49*s,v-22,u+49*s,v-6)
    for w,c in [(5,INK),(3,STEEL),(1,BRASS)]:d.line(points,fill=c,width=w)
    for i in (2,46):
        a=u+s*i
        d.rectangle((a-2,v-25,a+2,v-19),fill=RIM,outline=INK)
        d.line((a,v-24,a,v-22),fill=PALE)
