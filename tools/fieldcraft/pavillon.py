"""The interior grid and its furnishing footprints for Kalos."""
from PIL import Image,ImageDraw
import numpy as np
from .habitation import (PALETTES,INK,PALE,GOLD,carpet,leaf,wood,table,cabinet,sofa,bed,
                         casement,console,clock,stair,doormat)
from .kalos import (quarter,pin,resident,patch,layout,marker,lining,threshold,outlets,PORTS,
                    MATCHES,signs,place)
from .plan import cells
from .districts import support
from .details import mosaic
from .tiles import surface,speckle


def doors(mid,*links):
    for target,x,y,direction in links:threshold(mid,target,x,y,direction)


def access(p):
    mid=p.id[6:]
    for w in p.warps:
        x,y=w["at"]
        key=mid,w["to"]["map"][6:]
        if key in PORTS:
            a,b,f=PORTS[key]
            if (a,b)!=(x,y):raise ValueError((p.id,"entrance",x,y))
        elif p.data.get("kalos_center") and y==20:f="down"
        elif key in MATCHES:
            f=next(d for (a,b,d),_ in MATCHES[key] if (a,b)==(x,y))
        else:
            for dx,dy,f in ((0,1,"up"),(0,-1,"down"),(1,0,"left"),(-1,0,"right")):
                if (x+dx,y+dy)in p.arrivals:break
            else:raise ValueError((p.id,key,"no matching return",x,y))
        yield w,x,y,f


def room(p,*parts,tone=0,windows=(),steps=(),zoom=2.03,floor=None,extra_wall=(),floor_ports=()):
    """Frame free cells. A side transition and a staircase have a distinct
    sill and a safe approach. Arrows are embedded into the door mats."""
    shape=patch(p,*parts)
    for rect in extra_wall:shape&=~patch(p,rect)
    theme=PALETTES[tone]
    p.palette=theme
    p.indoor=True
    p.art["field_framing"]={"zoom":zoom}
    layout(p,shape)
    p.land[:]=floor or theme[-1]
    p.hall=shape
    north=[];south=[];lateral=[]
    for w,x,y,f in access(p):
        if not shape[y,x]:raise ValueError((p.id,"outside portal",x,y))
        w["trigger"]="step"
        marker(p,x,y,f)
        p.arrows.pop()
        if (x,y) in steps or (x,y) in floor_ports:continue
        if f=="up":
            if y>0 and shape[y-1,x]:raise ValueError((p.id,"interior north",x,y))
            north.append((x,y))
        elif f=="down":south.append((x,y))
        else:lateral.append((x,y,f))
    lining(p,shape,palette=tone,windows=windows,north=north,south=south)
    def doorframes(pic):
        d=ImageDraw.Draw(pic)
        for x,y,way in lateral:
            a=x*16;v=y*16;u=a+(16 if way=="right" else -6)
            d.rectangle((u,v-5,u+5,v+16),fill=INK)
            d.rectangle((u+2,v-4,u+3,v+13),fill=theme[3])
            stair(d,x,y,way=="right")
        for x,y in steps:stair(d,x,y,steps[x,y])
    p.depth.append(doorframes)


def rug(p,*rects,pattern=0,tone=None):
    theme=PALETTES[tone] if tone is not None else p.palette
    for l,t,r,b in rects:
        if not p.hall[t:b+1,l:r+1].all():raise ValueError((p.id,"rug boundary",l,t,r,b))
    def spread(pic):
        d=ImageDraw.Draw(pic)
        for rect in rects:carpet(d,rect,theme,pattern)
    p.depth.insert(0,spread)


def furniture(p,*specs):
    for kind,x,y,*dims in specs:
        w=dims[0] if dims else 1
        h=dims[1] if len(dims)>1 else 1
        if kind=="bed":w=h=2
        if not p.hall[y:y+h,x:x+w].all():raise ValueError((p.id,"outside",kind,x,y))
        support(p,cells(x,y,x+w-1,y+h-1))
    def decorate(pic):
        d=ImageDraw.Draw(pic)
        for kind,x,y,*dims in sorted(specs,key=lambda s:(s[2],s[1])):
            w=dims[0] if dims else 1
            h=dims[1] if len(dims)>1 else 1
            theme=p.palette
            if kind=="bed":bed(d,x,y,theme)
            elif kind=="green":leaf(d,x,y,(x+y)%3)
            elif kind in ("sofa","seat"):sofa(d,x,y,w,theme)
            elif kind=="shelf":cabinet(d,x,y,w,x+y)
            elif kind=="pier":column(d,x,y,theme)
            elif kind in ("tv","tank","chart","gallery","work"):console(d,x,y,w,kind)
            elif kind in ("desk","tea","salon","display"):
                table(d,x,y,x+w-1,y+h-1,{"tea":0,"desk":1,"salon":2,"display":3}[kind])
            else:raise KeyError((p.id,kind))
    p.depth.append(decorate)


def column(d,x,y,theme):
    a=x*16;v=y*16
    cream="#fae5bd"
    d.rectangle((a+1,v-17,a+14,v+14),fill=cream,outline=INK)
    for i,c in ((2,"#cbac93"),(5,"#fff1d2"),(10,"#c19987"),(13,"#997574")):
        d.line((a+i,v-15,a+i,v+9),fill=c,width=2)
    for z in (v-20,v+8):
        d.rectangle((a-1,z,a+16,z+7),fill="#c69570",outline=INK)
        d.rectangle((a,z+1,a+15,z+3),fill=cream)
        d.line((a+1,z+4,a+14,z+4),fill=theme[1])
        d.line((a+1,z+5,a+14,z+5),fill=GOLD)


def note(p,x,y,text):
    if (x,y) not in p.support:raise ValueError((p.id,"no furniture",x,y))
    p.objects.append(dict(kind="sign",at=[x,y],text=text,street_notice=True,native_fixture=True))


doors("palace",("palace_approach",45,27,"down"),
      ("zone_289",22,9,"up"),("zone_290",32,9,"up"),("zone_291",58,9,"up"),("zone_292",68,9,"up"),
      ("zone_293",15,11,"left"),("zone_295",75,11,"right"))
doors("zone_293",("palace",7,13,"left"),("zone_294",30,13,"right"),
       ("zone_297",16,10,"up"),("zone_298",25,10,"up"))
doors("zone_295",("palace",29,13,"right"),("zone_294",6,13,"left"),
       ("zone_299",11,10,"up"),("zone_300",20,10,"up"))
doors("zone_294",("zone_293",19,17,"left"),("zone_295",53,17,"right"))
outlets("zone_294","zone_301",*[
    ((31+3*i,14,"up"),(75+3*i,107,"down"))for i in range(4)])


@quarter("palace",kind="inside")
def palace(p):
    pin(p,spawn=(45,24),meet=[(44,19),(46,18)])
    room(p,(15,9,75,16),(39,6,51,24),(41,25,49,27),tone=3,floor="promenade",zoom=1.76,
        steps={(15,11):False,(75,11):True},windows=[(18,9,2),(26,9,3),(35,9,2),(41,6,2),(48,6,2),
        (53,9,2),(62,9,3),(71,9,2)])
    rug(p,(43,7,47,26),(16,11,41,13),(49,11,74,13),pattern=1)
    for x in (17,26,35,55,64,73):
        furniture(p,("pier",x,10),("pier",x,15))
    for x in (20,30,52,65):
        furniture(p,("sofa",x,16,3),("green",x-1,16),("green",x+3,16))
    for x in (40,50):
        furniture(p,("green",x,7),("pier",x,10),("pier",x,16),("pier",x,21),("green",x,24))
    furniture(p,("gallery",39,18,3),("shelf",49,18,3),("green",41,26),("green",49,26))
    note(p,40,18,"这幅地图标着北面的后花园。二楼的走廊用两座楼梯接到东西两端。")
    resident(p,42,23,"clerk","引路人","往北穿过大厅就是后花园。要上露台，到长廊最左边或最右边上楼。")
    resident(p,24,14,"gentleman","参观者","走廊两侧的房间，从左往右是餐厅、乐室、书房和展室。","right")
    resident(p,63,10,"beauty","访客","东西两边的楼梯在二楼连着。不必特意原路返回。","left")
    p.linking([(45,26),(45,21),(45,12),(45,7),(22,10),(16,11),(32,10),(45,13),(58,10),(68,10),(74,11)])


@quarter("zone_293 zone_295",kind="inside")
def wings(p):
    west=p.id=="kalos_zone_293"
    shift=0 if west else -1
    l=7+shift;r=30+shift
    pin(p,spawn=(l+11,14))
    room(p,(l,10,r,16),(l+7,17,l+16,19),tone=0 if west else 1,zoom=1.81,
       steps={(7,13):False} if west else {(29,13):True},
       windows=[(l+2 if west else l+8,10,2),(l+12 if west else l+17,10,2)])
    rug(p,(l+1,12,r-1,14),(l+8,16,l+15,18),pattern=2)
    furniture(p,("green",l,10),("green",r,10),("green",l,16),("green",r,16),
              ("sofa",l+2,16,3),("sofa",r-4,16,3),("green",l+7,18),("green",l+16,18),
              ("tea",l+11,18,2),("seat",l+10,18),("seat",l+13,18))
    for x in ([12,20,29] if west else [7,16,24]):furniture(p,("pier",x,10))
    if west:resident(p,21,15,"clerk","侍者","露台往右走。隔着玻璃也能看见烟花，可惜听不见声响。","left")
    else:resident(p,15,11,"woman","绣工","露台就在左手边。回一楼请走右边的楼梯。")


@quarter("zone_294",kind="inside")
def upper_gallery(p):
    pin(p,spawn=(36,19))
    room(p,(19,14,53,21),(26,22,46,25),tone=3,floor="promenade",zoom=1.84,
        windows=[(21,14,3),(26,14,3),(43,14,3),(48,14,3)])
    rug(p,(20,16,52,18),(29,20,43,24),pattern=2)
    for x in [20,25,30,41,46,51]:
        furniture(p,("pier",x,15),("pier",x,20))
    for x in (27,44):furniture(p,("green",x,23))
    furniture(p,("sofa",34,24,5),("tea",35,22,3),("seat",33,22),("seat",39,22))
    resident(p,42,15,"clerk","管家助理","四扇门都通向露台，推开哪一扇都可以。")
    p.linking([(20,17),(31,15),(34,15),(37,15),(40,15),(52,17)])


def pianola(pic,x,y):
    d=ImageDraw.Draw(pic)
    a=x*16+1;b=y*16+14
    d.rectangle((a,b-21,a+61,b),fill="#554658",outline=INK)
    d.rectangle((a+2,b-18,a+59,b-10),fill="#725161",outline=INK)
    d.rectangle((a+14,b-27,a+46,b-13),fill=PALE,outline=INK)
    d.line((a+30,b-26,a+30,b-13),fill=GOLD)
    for j in (15,19,23):
        for i in (0,15):
            d.line((a+17+i,b-j,a+28+i,b-j),fill="#b49580")
            d.line((a+18+i+j%8,b-j,a+20+i+j%8,b-j-1),fill=INK)
    for j in range(14):
        u=a+3+j*4
        d.rectangle((u,b-9,u+2,b-2),fill="#fff2ce")
        if j%7 not in (2,6):d.rectangle((u+2,b-9,u+4,b-6),fill=INK)
    d.line((a+1,b,a+60,b),fill="#c79462")


@quarter("zone_289 zone_290 zone_291 zone_292 zone_297 zone_298 zone_299 zone_300",kind="inside")
def cabinets(p):
    n=p.data["kalos_zone"]
    tone={289:0,290:3,291:1,292:2,297:4,298:5,299:3,300:2}[n]
    pin(p,spawn=(8,12))
    room(p,(3,4,14,12),(6,13,9,14),tone=tone,windows=[(5,4,2),(11,4,2)],zoom=2.16,
        floor="promenade" if n in (289,292,300) else "teak" if n==299 else "plank")
    furniture(p,("green",3,4),("green",14,4),("green",3,12),("green",14,12))
    if n==289:
        rug(p,(4,6,13,10))
        furniture(p,("shelf",7,4,4),("tea",6,7,6,3),("seat",5,8),("seat",12,8),
           *(("seat",x,y)for x in (6,8,10)for y in [6,10]))
        resident(p,4,6,"clerk","司餐员","靠近厨房的位子总是最先闻到甜点香味。")
        note(p,6,9,"长桌上摆着刚切好的树果派。")
    elif n==290:
        rug(p,(5,6,12,11),pattern=2)
        support(p,cells(7,5,10,5))
        p.depth.append(lambda pic:pianola(pic,7,5))
        furniture(p,("seat",8,6,2),("sofa",5,10,3),("sofa",10,10,3))
        resident(p,12,6,"beauty","听众","乐手去花园找那只失踪的伙伴了。他连琴谱都没来得及收。","left")
        note(p,7,5,"乐谱的一角印着一枚小小的爪印。")
    elif n==291:
        rug(p,(6,6,12,10))
        furniture(p,("shelf",7,4,4),("shelf",3,6,3),("shelf",3,8,3),("shelf",3,10,3),
            ("shelf",12,6,3),("desk",8,8,3),("seat",9,7),("green",13,10))
        note(p,4,8,"《庭园手记》\n西北角的四叶园里，四座小花坛总被绕得寸草不生。")
        resident(p,11,7,"schoolkid","小读者","终于找到写树果的那本书了。橙橙果和桃桃果可以种在一起！")
    elif n==292:
        rug(p,(5,5,12,11),pattern=2)
        furniture(p,("gallery",7,4,4),("display",5,7,2),("display",11,7,2),("display",8,10,2))
        note(p,8,10,"玻璃柜上留着长笛形状的凹槽。笛子现在由管家收着。")
        resident(p,12,10,"gentleman","鉴赏家","看那对小杯子。左边的杯沿有一道金线，是补过的。","left")
    elif n==297:
        rug(p,(4,6,8,10),pattern=2)
        furniture(p,("bed",12,5),("bed",9,5),("shelf",4,4,3),("tea",5,8,2),("sofa",4,6,3),
           ("desk",10,11,4))
        note(p,10,11,"《访客名簿》\n昨晚住在这里的人，来自７号道路对岸的城堡。")
    elif n==298:
        rug(p,(4,6,11,10))
        furniture(p,("gallery",7,4,4),("shelf",4,5,2),("salon",7,7,4,2),("seat",8,9,2),
            ("seat",6,8),("seat",11,8),("shelf",12,10,3))
        resident(p,5,9,"woman","香水师","从西边的房间开窗就能闻到玫瑰的味道，这边是鸢尾。","right")
    elif n==299:
        rug(p,(6,5,12,11),pattern=2)
        furniture(p,("chart",7,4,4),("salon",7,7,5),("salon",7,9,5),
            ("green",4,7),("green",4,9),("desk",11,11,3))
        note(p,9,9,"这一条绣着香殿的花园。连草坪里的小径都能看清。")
        note(p,8,7,"用彩线勾出了河上的吊桥，桥中间绣着一团滚圆的影子。")
    else:
        rug(p,(4,5,13,10),pattern=2)
        furniture(p,("tank",6,4,6),("sofa",7,8,4),("green",4,6),("green",13,6),
            ("desk",4,11,3),("shelf",11,11,3))
        resident(p,9,6,"scientist","看护人","长池和花园的水是相通的。在木桥上也可以试试钓竿。","up")


@quarter("zone_301",kind="inside")
def balcony(p):
    from .native import BUILDERS
    from .bungalows import IVORY
    import json
    pin(p,spawn=(79,105),meet=[(79,102),(83,103)])
    ground=patch(p,(69,102,90,107),(73,101,86,101))
    layout(p,ground)
    p.indoor=True
    p.palette=PALETTES[3]
    p.art["field_framing"]={"zoom":1.31,"views":[[79.5,101,15,10,58]]}
    p.border=(9,13,9,2)
    p.hall=ground
    p.land[:]="promenade"
    for x in range(75,85,3):
        marker(p,x,107,"down","zone_294")
        p.arrows.pop()
    furniture(p,("green",69,102),("green",90,102),("green",69,107),("green",90,107),
         ("sofa",71,106,2),("sofa",87,106,2))
    def view(pic):
        # Project a miniature from the same four planted quadrants. Never
        # reuse the old unconnected 3D panorama in the playable background.
        path,build=BUILDERS["kalos_parfum_garden"]
        field=build(json.loads(path.read_bytes()))
        field.prepare()
        garden=field.draw_layer().convert("RGB").crop((12*16,15*16,109*16,126*16))
        x0=80*16
        sill=101*16
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,sill-1),fill="#20243f")
        d.rectangle((0,108*16,pic.width,pic.height),fill="#20243f")
        for j,c in enumerate(("#304366","#354d78","#425d8b","#55789f","#698ca5",
            "#89a9bf","#b7c6c0","#dcd5bb","#f8d29d","#f6b18b")):
            b=sill-220+j*12
            d.rectangle((0,b,pic.width,b+14),fill=c)
        for j in range(105):
            u=x0-360+speckle(4,j,14)%720
            v=sill-231+speckle(j,3,6)%81
            d.point((u,v),fill="#fff1d6")
        for line,c in enumerate(["#7587a0","#546a80","#354f63"]):
            for j in range(-19,20):
                x=x0+j*22
                h=7+speckle(j,line,23)%25
                base=sill-87+line*5
                d.polygon([(x-51,base),(x-13,base-h-12),(x-5,base-h-13),(x,base-h-17),
                           (x+13,base-h-10),(x+26,base-h-8),(x+57,base)],fill=c)
        d.rectangle((x0-390,sill-100,x0+390,sill-1),fill="#325847")
        for j in range(4):
            for i in range(-33,34):
                x=x0+i*11+5*(j%2)
                v=sill-93+j*24-speckle(i,j,4)%11
                d.ellipse((x-10,v-9,x+11,v+18),fill="#2a6d56",outline="#234551")
                d.arc((x-8,v-7,x+9,v+14),195,325,fill="#68994d",width=2)
        for v in range(100):
            w=126+v
            sy=v*garden.height//100
            band=garden.crop((0,sy,garden.width,(v+1)*garden.height//100))
            row=band.resize((2*w,1),Image.Resampling.BOX)
            pic.paste(row,(x0-w,sill-101+v))
        for l,r,t in [(66,73,102),(73,87,101),(87,94,102)]:
            begin=l*16;end=r*16
            y=t*16-2
            d.rectangle((begin,y-2,end,y+1),fill=INK)
            d.line((begin,y-2,end,y-2),fill="#ffdda4")
            for i in range(begin,end,6):
                d.line((i,y-13,i,y-3),fill=INK,width=2)
                d.line((i,y-12,i,y-4),fill="#cc957c")
            d.rectangle((begin,y-15,end,y-12),fill=GOLD,outline=INK)
            for i in range(begin,end+1,32):
                d.rectangle((i-3,y-16,i+3,y),fill="#b98778",outline=INK)
                d.line((i-1,y-14,i-1,y-2),fill="#ffdeae",width=2)
                d.rectangle((i-5,y-19,i+5,y-15),fill=IVORY,outline=INK)
                d.ellipse((i-3,y-25,i+3,y-19),fill=GOLD,outline=INK)
        for u in (69*16,91*16):
            sign=-1 if u<x0 else 1
            l,r=sorted([u,u+sign*370])
            d.rectangle((l,sill+16,r,sill+111),fill=INK)
            for y in range(sill+17,sill+110,8):
                d.line((l,y,r,y),fill="#536782",width=5)
                d.line((l,y,r,y),fill="#adc1c7")
        d.rectangle((x0-400,108*16,x0+400,108*16+5),fill="#edc195",outline=INK)
        for x in range(75,85,3):doormat(d,x,107,1,p.palette)
    p.depth.insert(0,view)
    p.linking([(75,106),(70,104),(78,102),(86,103),(84,106)])


outlets("shabboneau_castle","zone_15",((9,13,"up"),(6,16,"down")),((25,13,"up"),(12,16,"down")))
threshold("zone_15","zone_16",8,9,"up")
outlets("battle_chateau","zone_333",((2,10,"left"),(11,17,"down")),((24,10,"right"),(25,17,"down")))
threshold("zone_333","zone_331",17,10,"down")


@quarter("shabboneau_castle",kind="inside")
def keep(p):
    p.data["name"]="逊毕勒城・大厅"
    pin(p,spawn=(16,24),meet=[(16,21),(18,22)],side1=(26,16))
    room(p,(6,12,12,21),(22,12,28,21),(6,18,28,23),(10,24,24,26),(14,27,18,27),
        tone=2,steps={(9,13):True,(25,13):False},windows=[(7,12,2),(26,12,2),(15,18,5)],zoom=1.91)
    rug(p,(8,14,10,20),(24,14,26,20),(12,19,21,22),(14,23,18,26),tone=3)
    furniture(p,("chart",15,18,5),("pier",13,18),("pier",21,18),
        ("sofa",10,25,3),("sofa",21,25,3),("green",14,26),("green",19,26))
    for x in (6,22):
        furniture(p,("green",x,13),("green",x+6,13),("pier",x+1,16),("pier",x+5,16),
         ("shelf",x,22,3),("green",x+5,22))
    resident(p,9,21,"gentleman","老管家","左右两座楼梯都通钟楼。楼上的东西不多，钟却一直走得准。","right")
    note(p,16,18,"城堡领地旧图　镇西的道路在树果园前分岔。向西过桥是对战城堡，向北是香殿。")


@quarter("zone_15",kind="inside")
def belfry(p):
    p.data["name"]="逊毕勒城・钟楼"
    pin(p,spawn=(9,13))
    room(p,(4,9,14,16),(6,6,7,8),(10,6,12,8),tone=2,steps={(6,16):False,(12,16):True},
          windows=[(6,6,2),(10,6,3)],floor="teak")
    rug(p,(7,11,11,14))
    furniture(p,("shelf",4,9,2),("shelf",13,9,2),("green",4,14),("green",14,14),
        ("pier",6,11),("pier",12,11),("green",6,6),("green",12,6),("desk",11,8,2))
    note(p,11,8,"修钟人的笔记　发条今天上过了。提醒大家别靠在钟摆旁边。")
    resident(p,9,15,"youngster","来访的孩子","妹妹先从右边跑上来，竟然比我还快！","up")


@quarter("zone_16",kind="inside")
def bells(p):
    p.data["name"]="逊毕勒城・钟室"
    pin(p,spawn=(9,12))
    room(p,(4,5,14,13),(6,4,12,4),(7,14,11,15),tone=0,windows=[(7,4,2),(11,4,2)])
    rug(p,(6,8,12,12),pattern=2)
    furniture(p,("shelf",4,6,2),("shelf",13,6,2),("desk",11,10,3),
        ("seat",12,9),("green",6,4),("green",4,12),("green",14,12))
    support(p,cells(8,5,10,7))
    def bellwork(pic):
        d=ImageDraw.Draw(pic)
        u=9*16+8;y=7*16+12
        for a in (u-13,u+11):
            d.rectangle((a,y-42,a+4,y),fill="#976942",outline=INK)
        d.rectangle((u-19,y-50,u+19,y-44),fill="#90554c",outline=INK)
        for a in (u-8,u+8):d.line((a,y-43,a,y-15),fill=GOLD,width=2)
        d.ellipse((u-5,y-12,u+5,y-3),fill=GOLD,outline=INK)
        d.polygon([(u-16,y-10),(u-9,y-20),(u-7,y-31),(u+7,y-31),(u+9,y-20),(u+16,y-10)],fill="#d69f49",outline=INK)
        d.line((u-11,y-14,u-7,y-19,u-4,y-29),fill=PALE,width=2)
        d.line((u-12,y-11,u+13,y-11),fill=PALE)
        clock(d,u,y-44)
    p.depth.append(bellwork)
    note(p,9,7,"钟声越过喷泉，能一直传到西门。")
    resident(p,6,10,"schoolkid","小女孩","哥哥还在楼下找我吗？我在这儿数钟声呢。","right")


@quarter("daycare",kind="inside")
def nursery(p):
    pin(p,spawn=(8,17),side1=(8,12))
    room(p,(3,10,13,18),(6,19,9,20),(6,6,11,9),tone=4,windows=[(7,6,3)],floor="plank",zoom=2.21)
    rug(p,(5,14,11,17),pattern=2)
    furniture(p,("bed",6,6),("bed",10,6),("green",3,10),("green",13,10),
        ("shelf",4,10,2),("work",10,11,3),("salon",4,12,4),("desk",9,12,3),
        ("sofa",3,16,2),("green",13,18),("tea",12,15,2))
    resident(p,12,16,"breeder","照料员","把伙伴交给婆婆后出去走走。沿着７号道路跑一圈，回来再问问她。","up")
    note(p,6,12,"幼年伙伴的足印按日期贴在册子里。有两行足印长得很像。")


@quarter("zone_353",kind="inside")
def field_house(p):
    pin(p,spawn=(8,9))
    room(p,(3,4,14,10),(6,11,9,11),tone=5,windows=[(6,4,3)],zoom=2.3)
    rug(p,(8,6,13,9))
    furniture(p,("green",3,4),("shelf",4,4,2),("salon",10,4,4),("green",14,4),
          ("green",3,9),("tea",10,7,2),("seat",9,7),("seat",12,7),("green",14,10))
    resident(p,6,6,"woman","堆肥师","三颗树果就能做一批肥。堆肥机在屋外的西边，记得在播种前施肥。","right")
    note(p,11,4,"园艺日历　播种、发芽、长高、开花。每个阶段都可以浇一次水。")


@quarter("battle_chateau",kind="inside")
def salon(p):
    pin(p,spawn=(13,13),side1=(13,7))
    room(p,(2,7,24,13),(6,3,20,14),(10,15,16,16),tone=0,floor="promenade",
        windows=[(6,3,2),(12,3,3),(19,3,2)],zoom=1.9)
    rug(p,(8,6,18,13),(12,14,14,15),pattern=2)
    furniture(p,("pier",7,6),("pier",19,6),("pier",7,13),("pier",19,13),
        ("shelf",12,3,3),("green",3,7),("green",23,7),
        ("sofa",3,12,3),("sofa",21,12,3),("green",9,14),("green",17,14))
    resident(p,16,10,"beauty","来访的男爵","打算挑战哪位客人，得去问管家。两边走廊的尽头都是花厅。","left")
    resident(p,4,8,"clerk","衣帽间侍者","左边是休息室，右边是阅览室。想对战的话，先找大厅北侧的管家。")
    mosaic(p,13,10,"#965773",23)


@quarter("zone_333",kind="inside")
def arcade(p):
    pin(p,spawn=(18,7))
    room(p,(8,4,28,9),(8,10,14,17),(22,10,28,17),(16,10,19,10),tone=0,
         windows=[(10,4,3),(17,4,3),(24,4,3)],floor="promenade",zoom=1.91)
    rug(p,(10,5,26,8),(10,10,12,16),(24,10,26,16),tone=4)
    for x in (8,22):
        furniture(p,("green",x,4),("green",x+6,4),("pier",x,8),("pier",x+6,8),
                  ("pier",x,13),("pier",x+6,13),("green",x,16),("green",x+6,16))
    resident(p,15,7,"gentleman","看花人","身后的门里满是晚开的花。再往前走就绕回大厅了。","right")


@quarter("zone_330 zone_331 zone_332",kind="inside")
def booths(p):
    n=p.data["kalos_zone"]
    pin(p,spawn=(9,11))
    flower=n==331
    room(p,(4,5,14,13),*((7,3,11,4),) if flower else ((7,14,10,15),),tone=n-329,
        windows=[] if flower else [(5,5,2),(11,5,2)],floor="promenade")
    rug(p,(6,7,12,11),tone=4 if flower else n-329,pattern=2)
    if flower:
        for y in (6,8,10,12):furniture(p,("green",5,y),("green",13,y))
        furniture(p,("sofa",8,13,3),("green",7,12),("green",11,12),("tea",9,10))
        note(p,9,10,"放在玻璃瓶里的晚香花刚刚开。花枝上绑着金色丝带。")
        resident(p,8,8,"woman","花艺师","把一支晚开的花留到宴会散场时送给客人，这是这里的习惯。","down")
    elif n==330:
        furniture(p,("green",4,5),("tea",8,9,3),("sofa",8,7,3),("seat",7,9),("seat",11,9),
                ("green",14,5),("green",4,13),("shelf",12,12,3))
        resident(p,6,10,"beauty","歇脚的客人","别急着走。今天可以挑战的客人，管家那儿有一份名单。","right")
    else:
        furniture(p,("green",4,5),("green",14,5),("shelf",8,5,3),("shelf",4,7,3),
                 ("shelf",12,7,3),("desk",8,9,3),("seat",9,8))
        note(p,9,9,"旧名册　爵位一栏改过许多次。每次改动旁都有管家的签字。")


def install(p,*chips):
    """Anchor an existing local exhibit to its occupied floor cells, then
    draw at the object's own pixel scale. Each has a unique physical base."""
    from kalos_field_landmarks import display,furniture_sprite
    for name,x,y,*zoom in chips:
        key=name if name.startswith("xy_") else "kalos_"+name
        k=zoom[0] if zoom else 1
        r=int((furniture_sprite(key).width*k-1)//32)
        feet=cells(x-r,y,x+r,y)
        support(p,feet)
        p.artists.append(([key,x,y,k],feet))
        if key in ("xy_flareconsole","xy_powercore","kalos_rosette"):
            from .plinths import support_console
            assert k==1 and r==1
            p.depth.append(lambda pic,key=key,x=x,y=y:support_console(pic,key,x,y))
        p.depth.append(lambda pic,key=key,x=x,y=y,k=k:display(pic,key,x,y,16,k))
