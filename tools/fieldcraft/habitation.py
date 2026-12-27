"""Unova interiors. All dimensions are in tiles. Free cells, characters,
stairs and the usable part of each picture share the same local origin."""
from functools import lru_cache
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np

from .native import coords,local as region_path
from .districts import district
from .east_unova import neighbors
from .plan import cells
from .tiles import surface,sprite,speckle

INK="#353347"
PALE="#fff0bc"
GOLD="#f9c96d"
DARK="#171f31"
WOOD="#785446"
GLASS="#75b2bd"
# Wallpaper, dark wood trim, fabric, fabric trim, paving.
PALETTES=[
    ("#eac897","#785249","#b84e50","#f5b476","plank"),
    ("#e5d3a8","#725044","#35787b","#9ccec2","teak"),
    ("#bcdad6","#405675","#486599","#9bbbd2","quay"),
    ("#dcc6a8","#66505a","#88628b","#f4d998","plank"),
    ("#d1d5ac","#5b6a52","#62834e","#badf7f","promenade"),
    ("#efba99","#7a4948","#ba6741","#ffe298","teak"),
    ("#a6a5aa","#353145","#b84542","#f06f4d","basalt"),
]


def each(bw,b2=None):
    def register(fn):
        for tag,keys in [("bw",bw),("b2",bw if b2 is None else b2)]:
            if not keys:continue
            names=" ".join(tag+"_zone_"+str(i) if type(i)==int else i for i in keys)
            district(tag,names,"plank","plank",yards=False)(fn)
        return fn
    return register


def init(p,spawn,box,floor,*,wall=(),anchors=()):
    allowed=floor-set(wall)
    targets=set(p.ports)|p.arrivals|set(tuple(r["at"]) for r in p.npcs)
    if not targets<=allowed or spawn not in allowed:
        raise ValueError((p.id,"misaligned",sorted(targets-allowed),spawn))
    p.data["street_plan"]=1
    p.spawn=spawn
    p.data["spawn"]=list(spawn)
    p.art["camera_bounds"]=[i*16 for i in box]
    if anchors:
        names=("story","guest1","guest2","side1","side2","side3")
        assert len(anchors)==len(names)
        assert set(anchors)<=allowed
        p.data["unova_anchors"]={key:list(pos)for key,pos in zip(names,anchors)}
    p.guests={tuple(n["at"])for n in p.npcs}|{tuple(v) for v in p.data.get("unova_anchors",{}).values() if len(v)==2}
    p.data["street_actors"]=sorted(p.guests)
    p.fixed[:,:]=True
    for x,y in allowed:p.fixed[y,x]=False
    p.hard=coords(p.fixed)
    p.dry=~p.fixed
    p.data["physics"]["collision"]=p.fixed.astype(int).tolist()
    if p.step.any() or p.wet.any():raise ValueError((p.id,"not a regular interior"))
    p.road[p.dry]="plank"
    p.indoor=True
    # Verify that the entire advertised walking surface is physically
    # connected to the room and no empty strip behind the wall is free.
    test=p.dry.copy()
    for x,y in p.ports:test[y,x]=False
    _,n=ndimage.label(test)
    if n!=1:raise ValueError((p.id,"unconnected interior",n))
    return allowed


def carpet(d,area,theme,design=0):
    paper,ink,body,lit,_=theme
    l,t,r,b=area
    a,v=l*16+2,t*16+2
    c,z=r*16+13,b*16+13
    for j,col in enumerate((ink,lit,body,body,lit,body)):
        d.rounded_rectangle((a+j,v+j,c-j,z-j),max(0,4-j),fill=col)
    for x in range(a+6,c-3,4):
        d.line((x,z,x,z+2),fill=lit)
        d.line((x,v,x,v-2),fill=lit)
    if design==1:
        for j in range(a+11,c-7,13):
            for k in (v+9,z-9):
                d.polygon([(j-3,k),(j,k-3),(j+3,k),(j,k+3)],outline=lit)
    elif design==2:
        for j in range(9,min((z-v)//2,(c-a)//2),9):
            d.rounded_rectangle((a+j,v+j,c-j,z-j),6,outline=lit)
    elif design==3:
        x,y=(a+c)//2,(v+z)//2
        r=min((c-a)//2,(z-v)//2)-8
        if r>3:
            d.ellipse((x-r,y-r,x+r,y+r),outline=lit)
            for sign in (-1,1):
                d.line((x+sign*4,y-r+4,x+sign*4,y+r-4),fill=lit,width=2)


def casement(d,u,v,w,theme):
    _,ink,base,trim,_=theme
    d.rectangle((u,v,u+w-1,v+20),fill=ink,outline=INK)
    d.rectangle((u+2,v+2,u+w-3,v+16),fill=GLASS,outline=INK)
    d.rectangle((u+3,v+3,u+w-4,v+8),fill="#9bd7d5")
    for i in range(7,w-3,11):
        d.line((u+i-4,v+9,u+i+2,v+3),fill="#daf7db",width=2)
    d.line((u+w//2,v+2,u+w//2,v+16),fill=ink,width=2)
    d.line((u+1,v+10,u+w-2,v+10),fill=ink)
    d.rectangle((u-1,v+18,u+w,v+20),fill=PALE,outline=ink)
    for a,side in ((u,1),(u+w-1,-1)):
        d.polygon([(a,v),(a+side*6,v),(a+side*2,v+11),(a+side*5,v+17),(a,v+17)],
                  fill=base,outline=ink)
        d.line((a,v+10,a+side*3,v+10),fill=trim,width=2)


def clock(d,u,v):
    d.ellipse((u-8,v-8,u+8,v+8),fill=WOOD,outline=INK)
    d.ellipse((u-6,v-6,u+6,v+6),fill=PALE,outline=GOLD)
    d.line((u-4,v-2,u,v,u+2,v-4),fill=INK,width=2)


def leaf(d,x,y,kind=0):
    u,v=x*16+8,y*16+15
    d.ellipse((u-7,v-4,u+7,v),fill="#654945")
    d.polygon([(u-6,v-10),(u+6,v-10),(u+4,v-1),(u-4,v-1)],fill="#bc6e52",outline=INK)
    d.line((u-5,v-7,u+5,v-7),fill=GOLD,width=2)
    for a,b in [(-4,-13),(4,-14),(0,-18),(0,-12)]:
        d.ellipse((u+a-4,v+b-4,u+a+4,v+b+4),fill="#5f9948",outline="#325643")
        d.line((u+a-2,v+b-2,u+a,v+b-3),fill="#bde574")
        if kind:d.rectangle((u+a,v+b,u+a+2,v+b+2),fill="#f3bb63" if kind%2 else "#ff9990")


def wood(d,l,t,r,b,trim=GOLD):
    d.rounded_rectangle((l,t+3,r,b+2),2,fill="#8e6550",outline=INK)
    d.rectangle((l,t,r,b-4),fill="#cb9560",outline=INK)
    d.line((l+1,t+1,r-1,t+1),fill="#ffe1a0")
    d.line((l+1,b-5,r-1,b-5),fill=trim)
    d.line((l+2,b,r-2,b),fill=WOOD)


def table(d,l,t,r,b,kind=0):
    u,v=l*16+1,t*16-2
    right,bottom=(r+1)*16-2,(b+1)*16-2
    wood(d,u,v,right,bottom)
    if kind%4==0:
        # Tea and a ceramic bowl.
        a=(u+right)//2
        d.ellipse((a-5,v+2,a+5,v+9),fill=PALE,outline=WOOD)
        d.line((a-2,v+5,a+1,v+5),fill="#c26550",width=2)
        if right-u>24:
            d.rectangle((u+3,v+4,u+7,v+8),fill="#7ebdbf",outline=INK)
            d.rectangle((right-7,v+3,right-3,v+7),fill="#86b6bc",outline=INK)
    elif kind%4==1:
        d.rectangle((u+2,v+2,u+11,v+9),fill=PALE,outline=WOOD)
        d.line((u+6,v+3,u+6,v+7),fill="#ba8a68")
        d.line((u+8,v+5,u+9,v+5),fill="#666d67")
    elif kind%4==2:
        d.rounded_rectangle((u+4,v+3,right-5,v+8),2,fill="#517899",outline=INK)
        d.line((u+6,v+5,u+7,v+5),fill=GOLD,width=2)
    else:
        d.rectangle((u+2,v+2,right-2,v+9),fill="#e8d6a9",outline=WOOD)
        d.line((u+4,v+6,u+6,v+4,right-4,v+6),fill="#678d85",width=2)


def cabinet(d,x,y,w,seed):
    a=x*16+1
    b=y*16+14
    c=a+w*16-3
    wood(d,a,b-26,c,b)
    for j in range(2):
        v=b-23+j*10
        d.rectangle((a+2,v,c-2,v+8),fill="#583d47")
        for i,u in enumerate(range(a+3,c-4,4)):
            n=speckle(i,j,seed)
            d.rectangle((u,v+1+n%3,u+2,v+8),fill=("#68a299","#d36b53","#6d8dae","#cfaa57","#b87da5")[n%5])
            d.line((u,v+6,u+1,v+6),fill=PALE)


def trim_room(pic,left,top,right,bottom,theme,*,floor=None,windows=(),void=DARK):
    """Back wall occupies the two rows above the first standable row."""
    paper,edge,_,trim,mat=theme
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width-1,pic.height-1),fill=void)
    a,b=16*left,16*top
    r,v=(right+1)*16-1,(bottom+1)*16-1
    d.rectangle((a-10,b-32,r+10,v+9),fill=edge,outline=INK,width=2)
    for j in range(top,bottom+1):
        for i in range(left,right+1):
            pic.paste(surface(floor or mat,speckle(i,j,42)%8),(16*i,16*j))
    d.rectangle((a,b-29,r,b-2),fill=paper,outline=INK)
    for u in range(a+4,r-2,8):d.line((u,b-28,u,b-8),fill="#be976d" if mat=="plank" else trim)
    d.rectangle((a,b-8,r,b-1),fill=edge,outline=INK)
    d.line((a+2,b-6,r-2,b-6),fill=trim)
    d.line((a,b,r,b),fill=edge,width=2)
    for x in (a-8,r+2):
        d.rectangle((x,b-28,x+5,v+2),fill=trim,outline=INK)
        for y in range(b-21,v,16):d.line((x+1,y,x+4,y),fill=edge)
    for x,w in windows:casement(d,x*16+2,b-27,w*16-4,theme)
    d.line((a,v+2,r,v+2),fill=trim,width=2)
    return d


GATES={
    91:("五号道路","雷文市",0),92:("雷文市","十六号道路",0),
    369:("村庄桥","十二号道路",1),366:("十一号道路","村庄桥",1),
    320:("二号道路","唐草镇",4),318:("十七号水路","一号道路",2),
    27:("七宝市","三号道路",3),133:("双龙市","十一号道路",2),
    131:("九号道路","双龙市",2),447:("二十号道路","立涌市",1)}


def track(d,l,t,r,b,theme):
    a,v,c,z=l*16,t*16,r*16+15,b*16+15
    _,ink,fill,lit,_=theme
    d.rectangle((a,v,c,z),fill=fill)
    for y in (v,z-4):
        for i,color in enumerate([ink,lit,fill,lit,ink]):d.line((a,y+i,c,y+i),fill=color)
    for x,sign in ((a+7,-1),(a+38,-1),(c-7,1),(c-38,1)):
        y=(v+z)//2
        for u in (x,x-sign*6):
            d.line((u-sign*4,y-5,u+sign,y,u-sign*4,y+5),fill=PALE,width=2)
    for x in (a,c-3):
        for y in (v-2,z-1):
            d.rectangle((x-3,y-4,x+5,y+6),fill=ink,outline=INK)
            d.rectangle((x-1,y-2,x+3,y+3),fill=GOLD,outline=ink)
            d.line((x,y-1,x,y+1),fill=PALE)


@each([n for n in GATES if n!=447],list(GATES))
def post(p,destination=None):
    number=int(p.id.split("_")[-1])
    west,east,tone=destination or GATES[number]
    p.data["name"]=west+"／"+east+"关口"
    # A working space behind the desk is connected at its left end.
    # Both portal bands stay three tiles deep. The former editor padding
    # beyond the bottom/right edges is neither floor nor a restore point.
    room=cells(2,2,14,8)|cells(1,4,1,6)|cells(15,4,15,6)|cells(10,1,14,1)
    anchors=[(8,6),(6,6),(10,6),(5,7),(9,7),(8,8)]
    fixed=cells(11,2,14,2)|{(2,2),(14,8),(2,8)}|cells(6,2,8,2)
    init(p,(5,5),(1,0,16,10),room,wall=fixed,anchors=anchors)
    p.data["service_counters"]=[[13,2]]
    p.linking([(2,4),(14,4),(14,5),(2,5),(2,6),(14,6),(10,3),(10,1)])
    for n in p.npcs:
        if n["at"]==[13,1]:
            n.update(name="关口值班员",unova_gfx=76,lines=["往左是"+west+"，往右是"+east+"。","沿地毯走就能穿过关口。"])
        elif n.get("name") in ("居民","过路人"):
            if n["at"][0]<8:n.update(name="旅人",lines=["刚从"+west+"来。穿过右边的门就是"+east+"了。"])
            else:n.update(name="行人",lines=["我去"+west+"。走左边的通道最近。"])
    def art(pic):
        theme=PALETTES[tone]
        d=trim_room(pic,2,2,14,8,theme,floor="promenade",windows=[(2,3),(6,3)])
        d.rectangle((10*16,0,239,32),fill=theme[1],outline=INK)
        d.rectangle((161,6,238,31),fill=theme[0],outline=INK)
        for a in (164,180,196,212,228):
            d.line((a,9,a,29),fill=theme[3],width=2)
        wood(d,176,34,239,47)
        d.rectangle((181,25,195,34),fill="#556578",outline=INK)
        d.rectangle((183,27,193,32),fill="#7bbfbd")
        d.line((185,29,189,29),fill=PALE)
        for a in (200,223):d.rectangle((a,32,a+7,37),fill=PALE,outline=WOOD)
        leaf(d,2,2)
        leaf(d,2,8,tone)
        leaf(d,14,8,tone)
        # A two-bank map and a clock. The arrow at the door points
        # away from the information counter on both sides.
        clock(d,87,16)
        wood(d,96,29,143,47)
        d.rectangle((99,20,140,40),fill="#82ac6a",outline=INK)
        d.line([(100,36),(112,34),(118,25),(129,34),(139,31)],fill="#f9d875",width=2)
        d.line((123,21,122,27,126,32,125,39),fill="#568fa9",width=3)
        d.rectangle((105,30,110,35),fill="#bd4742",outline=INK)
        d.rectangle((130,28,135,33),fill="#49728d",outline=INK)
        track(d,1,4,15,6,theme)
        x,y=136,87
        d.ellipse((x-17,y-17,x+17,y+17),fill=theme[1],outline=PALE)
        d.ellipse((x-14,y-14,x+14,y+14),fill=theme[2],outline=theme[3])
        from .hearthpieces import route_tag
        n={91:5,92:16,369:12,366:11,320:2,318:17,27:3,133:11,131:9,447:20,379:15}[number]
        route_tag(d,x,y,n,theme,(-1 if number in (91,366,320,318,131,447,379) else 1,0))
    p.depth.append(art)


FLATS={124:"龙之馆",126:"东台民居",128:"西巷民居",130:"东廊民居",135:"北街民居"}
LOWER={("opelucid_house" if n==124 else n-1):n for n in FLATS}


def stair(d,x,y,rises):
    a,v=x*16,y*16
    d.rectangle((a,v,a+15,v+15),fill="#2c283f",outline=INK)
    for j in range(4):
        u=a+j*4
        shade=("#8c795f","#ac8c65","#caa87c","#f6d590")[j if rises else 3-j]
        d.rectangle((u,v+1,u+2,v+14),fill=shade)
    for s in (v-1,v+14):d.rectangle((a-1,s,a+16,s+2),fill=WOOD,outline=INK)
    sign=1 if rises else -1
    for i in (a+5,a+10):
        d.line((i-sign*2,v+4,i+sign*2,v+8,i-sign*2,v+11),fill=INK,width=3)
        d.line((i-sign*2,v+4,i+sign*2,v+8,i-sign*2,v+11),fill=PALE)


def doormat(d,x,y,n,theme):
    u=x*16;t=y*16
    c=u+n*16-1
    d.rectangle((u-4,t-2,c+4,t+15),fill=theme[1],outline=INK)
    d.rectangle((u,t,c,t+15),fill=theme[2],outline=theme[3])
    for v in (t+4,t+9):d.line(((u+c)//2-5,v,(u+c)//2,v+3,(u+c)//2+5,v),fill=PALE,width=2)


@each(list(LOWER)+list(FLATS))
def terraces(p):
    tag=p.id.split("_")[-1]
    key=int(tag) if tag.isdigit() else "opelucid_house"
    up=key in FLATS
    n=key if up else LOWER[key]
    i=list(FLATS).index(n)
    theme=PALETTES[i]
    p.data["name"]="双龙市·"+FLATS[n]+(" 二楼" if up else " 一楼")
    # Each building keeps the same colour on both levels. Home and
    # work surfaces differ so the staircase is a reliable landmark.
    pieces=[
        [("books",5,4,2),("books",12,6,3),("work",13,11,2)],
        [("stove",5,4,2),("tank",12,6,3),("sofa",7,12,2)],
        [("books",5,4,3),("tv",12,6,2),("tea",13,12,2)],
        [("tank",5,4,2),("gallery",12,6,2),("sofa",7,12,2)],
        [("chart",5,4,2),("books",12,6,3),("tea",13,12,2)]
    ][i] if not up else [
        [("chart",12,4,2),("bed",5,10)],
        [("books",12,4,2),("sofa",12,12,2)],
        [("work",12,4,2),("bed",5,10)],
        [("gallery",11,4,2),("tv",12,6,2)],
        [("tv",12,4,2),("sofa",5,12,2)]
    ][i]
    extra=footprints(pieces)
    for actor in p.data.get("unova_cast",[]):
        if tuple(actor["at"]) in extra:raise ValueError((p.id,"resident",actor["at"]))
    # Both floors share a stairwell. Leave a clear walk across the landing
    # and a full-width approach to the three exterior stepping tiles.
    if up:
        room=cells(5,6,14,13)|cells(9,4,14,5)
        blocks=cells(5,6,6,6)|cells(8,10,10,11)|{(14,13),(14,6)}
        anchors=[(10,9),(8,9),(12,9),(7,11),(13,10),(10,12)]
        init(p,(10,4),(4,2,16,15),room,wall=blocks|extra,anchors=anchors)
        p.linking([(10,4),(11,6),(11,8),(7,8),(7,12),(11,12)])
    else:
        room=cells(5,6,14,13)|cells(5,4,10,5)|cells(8,14,10,14)
        blocks={(6,9),(12,9),(6,12),(12,12)}
        init(p,(9,13),(4,2,16,15),room,wall=blocks|extra)
        if n==124:p.art["field_framing"]={"zoom":1.56}
        p.linking([(8,13),(10,13),(9,11),(9,8),(9,4)])
    def art(pic):
        # A single floor below the landing. Step and return crests are
        # exactly one tile apart, so no immediate reverse warp.
        d=trim_room(pic,5,6,14,13,theme,windows=[(5,3) if up else (12,3)])
        start,end=(9,14) if up else (5,10)
        for y in range(4,6):
            for x in range(start,end+1):
                pic.paste(surface(theme[-1],speckle(x,y,n)%8),(x*16,y*16))
        a,b=start*16,(end+1)*16-1
        d.rectangle((a,34,b,63),fill=theme[0],outline=INK)
        d.rectangle((a,56,b,63),fill=theme[1],outline=INK)
        d.line((a,59,b,59),fill=theme[3],width=2)
        d.rectangle((a,34,b,38),fill=theme[1],outline=INK)
        for x in (a-5,b+1):
            d.rectangle((x,35,x+4,95),fill=theme[1],outline=INK)
            d.line((x+1,38,x+1,90),fill=theme[3])
        clock(d,a+17 if up else b-17,48)
        casement(d,a+43 if up else a+6,39,41,theme)
        stair(d,9 if up else 10,4,not up)
        if up:
            carpet(d,(7,8,11,12),theme,1+i%3)
            cabinet(d,5,6,2,n)
            leaf(d,14,13,i)
            leaf(d,14,6,i)
            table(d,8,10,10,11,i)
        else:
            carpet(d,(7,7,11,12),theme,i%4)
            for x,y in sorted(blocks):leaf(d,x,y,i)
            if n==124:insignia(d,9*16+8,10*16)
            doormat(d,8,14,3,theme)
        furnish(d,theme,pieces)
        from .hearthpieces import parlor
        parlor(d,n,up,theme)
    p.depth.append(art)


def backdrop(d,l,t,r,b,bg,scene):
    d.rectangle((l,t,r,b),fill=bg,outline=INK)
    if scene=="hills":
        d.rectangle((l+1,b-5,r-1,b-1),fill="#62996c")
        d.polygon([(l+1,b-4),(l+9,t+4),(l+16,b-4)],fill="#44707b")
        d.line((l+6,t+7,l+9,t+4,l+12,t+7),fill=PALE)
        d.ellipse((r-9,t+3,r-5,t+7),fill=GOLD)
    elif scene=="waves":
        d.rectangle((l+1,b-7,r-1,b-1),fill="#508eac")
        for x in range(l+3,r-4,8):
            d.line((x,b-3,x+3,b-5,x+5,b-4),fill="#b7eee1")
        d.ellipse((l+6,t+3,l+11,t+8),fill="#ffcc74")
    else:
        d.rectangle((l+4,t+2,l+10,b-2),fill="#6c8170")
        for u in range(l+13,r-2,5):
            d.line((u,t+3,u,b-3),fill="#a0735c",width=2)


def bed(d,x,y,theme):
    u=x*16
    v=y*16-5
    _,ink,body,lit,_=theme
    d.rounded_rectangle((u+1,v+2,u+30,v+36),3,fill=ink,outline=INK)
    d.rectangle((u+2,v,u+29,v+29),fill="#b39689",outline=INK)
    d.rounded_rectangle((u+5,v+2,u+26,v+11),3,fill="#fff1cd",outline=ink)
    d.rectangle((u+3,v+11,u+28,v+30),fill=body,outline=ink)
    d.rectangle((u+3,v+12,u+28,v+15),fill=lit)
    d.line((u+5,v+16,u+5,v+27),fill=lit)
    d.line((u+2,v+31,u+29,v+31),fill=GOLD,width=2)


def sofa(d,x,y,w,theme):
    u,v=x*16,y*16
    a=u+w*16-2
    _,ink,body,lit,_=theme
    d.rounded_rectangle((u+1,v-6,a,v+15),3,fill=ink,outline=INK)
    d.rounded_rectangle((u+2,v-5,a-1,v+3),3,fill=body,outline=INK)
    d.line((u+5,v-4,a-4,v-4),fill=lit)
    for i in range(w):
        l=u+3+16*i
        d.rounded_rectangle((l,v+4,l+11,v+12),2,fill=body)
        d.line((l+1,v+5,l+10,v+5),fill=lit)
    for j in (u+1,a-4):d.rounded_rectangle((j,v,j+4,v+12),2,fill=lit,outline=ink)


def console(d,x,y,w,kind):
    a,v=x*16,y*16
    z=a+w*16-1
    wood(d,a,v,z,v+14)
    if kind in ("tv","tank","chart","gallery","work"):
        d.rectangle((a+2,v-13,z-2,v+5),fill="#525268",outline=INK)
        if kind=="tv":
            d.rectangle((a+4,v-11,z-4,v+1),fill="#30475f",outline=INK)
            d.line((a+7,v-3,a+14,v-10),fill="#7e96ac",width=2)
            d.line((a+11,v-3,a+15,v-7),fill="#7e96ac")
            d.point((z-5,v+3),fill="#89de83")
        elif kind=="tank":
            d.rectangle((a+4,v-10,z-4,v+2),fill="#609ec4")
            for j in (0,3,7):
                d.line((a+7+j,v+1,a+8+j,v-6+(j%5)),fill="#567f52",width=2)
            d.ellipse((z-14,v-8,z-8,v-4),fill=GOLD,outline=WOOD)
            d.line((z-15,v-7,z-17,v-9),fill=GOLD,width=2)
            d.line((a+4,v-10,z-4,v-10),fill="#8ddadb")
        elif kind=="gallery":backdrop(d,a+3,v-12,z-3,v+2,"#78bea9","hills")
        elif kind=="chart":backdrop(d,a+3,v-12,z-3,v+2,"#94d6ce","waves")
        else:backdrop(d,a+3,v-12,z-3,v+2,"#ebd692","paper")
    elif kind=="stove":
        d.rectangle((a+1,v-6,z-1,v+7),fill="#b2aaa2",outline=INK)
        for j in range(w):
            u=a+8+j*16
            d.ellipse((u-5,v-4,u+5,v+5),fill="#5e5450",outline=INK)
            d.arc((u-3,v-2,u+3,v+3),140,345,fill=GOLD)
        d.rectangle((a+3,v-11,a+14,v-2),fill="#66838f",outline=INK)
        d.line((a+1,v-11,a+15,v-11),fill=INK,width=2)
        d.line((a+5,v-9,a+5,v-6),fill="#bae0d4")
    else:
        for j in range(w):
            a1=a+j*16+2
            d.rectangle((a1,v+1,a1+11,v+8),fill="#b57b59",outline=WOOD)
            d.line((a1+4,v+3,a1+7,v+3),fill=GOLD,width=2)


def register(d,x,y,w,kind,theme):
    # Keep the worktop inside the counter tile. A raised sign on the
    # north edge would put the clerk's feet on top of their own till.
    a=x*16;b=y*16;c=a+w*16-1
    wood(d,a,b,c,b+14)
    d.line((a+2,b+11,c-2,b+11),fill=theme[2],width=2)
    d.line((a+1,b+9,c-1,b+9),fill=WOOD)
    if kind=="desk":
        # Exercise book, pencil and pot of ink.
        u=(a+c)//2-3
        d.rectangle((u-5,b+1,u+6,b+8),fill="#fff0c1",outline=WOOD)
        d.line((u,b+2,u,b+7),fill="#b39079")
        d.line((u-3,b+4,u-1,b+4),fill="#7391a0")
        d.line((u+2,b+4,u+4,b+4),fill="#7391a0")
        d.line((u+8,b+7,u+11,b+2),fill="#964e44")
        d.rectangle((c-6,b+3,c-3,b+7),fill="#718ab7",outline=INK)
    else:
        d.rounded_rectangle((a+3,b,a+14,b+7),1,fill="#707486",outline=INK)
        d.line((a+5,b+2,a+12,b+2),fill="#caffd1",width=2)
        for i in range(a+5,a+14,2):d.point((i,b+5),fill=PALE)
        d.rectangle((c-12,b+2,c-4,b+7),fill=PALE,outline=WOOD)
        d.line((c-11,b+4,c-7,b+4),fill=theme[2])


def furnish(d,theme,group):
    for piece in group:
        kind,x,y,*rest=piece
        w=rest[0] if rest else 1
        if kind=="exhibit":continue  # A custom display fills this physical footprint.
        if kind=="sofa":sofa(d,x,y,w,theme)
        elif kind=="leaf":leaf(d,x,y,w)
        elif kind=="bed":bed(d,x,y,theme)
        elif kind=="books":cabinet(d,x,y,w,x*y)
        elif kind in ("desk","register"):register(d,x,y,w,kind,theme)
        elif kind=="tea":table(d,x,y,x+w-1,y,0)
        else:console(d,x,y,w,kind)


def footprints(group):
    out=set()
    for kind,x,y,*rest in group:
        w=2 if kind=="bed" else rest[0] if rest and kind!="leaf" else 1
        pad=cells(x,y,x+w-1,y+(kind=="bed"))
        assert not out&pad,(group,out&pad)
        out.update(pad)
    return out


def exhibit(p,x,y,text):
    if not p.fixed[y,x]:raise ValueError((p.id,"floating note",x,y))
    p.objects.append({"at":[x,y],"kind":"sign","street_notice":True,"text":text})


# Address, wall textiles, rug corners, furniture base positions, a detail
# that can be inspected from the aisle. Human/companion positions are fixed.
COTTAGES={
    371:("13号道路·西湾小屋",3,(3,4,8,7),
         [("chart",7,2,3),("leaf",1,2),("books",2,2,2),("tea",3,6,2),("sofa",8,8,3)],
         "海图上用白线画了三座木桥，蓝线从桥下穿过，一直通到东边的草岛。"),
    373:("13号道路·观潮屋",1,(4,5,7,7),
         [("books",7,2,3),("leaf",11,2),("sofa",1,7,3),("work",8,5,2),("chart",1,2,3)],
         "风向记录写满了整本。东风起的时候，漂流瓶总被送到木桥下方。"),
    106:("帆巴市·码头值班室",2,(5,4,9,7),
         [("chart",2,2,3),("books",8,2,3),("leaf",1,2),("sofa",8,7,3),("tea",9,5,2)],
         "一张潮汐表。港口的工作船和客船各有停靠的位置。"),
    117:("雪花市·壁炉小屋",5,(4,5,8,7),
         [("stove",5,2,2),("books",9,2,2),("bed",1,2),("sofa",9,7,3),("tea",3,6,2)],
         "炉边晾着一双雪靴。旁边的便笺上写着：结冰后记得从雪堆那边过去。"),
    256:("村庄桥·西口之家",1,(4,4,8,7),
         [("chart",8,2,3),("stove",1,2,2),("leaf",11,2),("tea",2,6,2),("sofa",8,7,3)],
         "画里能看见桥的四个拱洞。两端通行人，中间走水路。"),
    257:("村庄桥·邻里客厅",0,(4,4,9,7),
         [("stove",1,2,3),("books",5,2,2),("leaf",11,2),("sofa",1,7,3),("tea",6,5,2)],
         "一锅汤正冒着热气。窗边的食谱上沾着几枚小小的脚印。"),
    258:("村庄桥·钓客小屋",2,(4,5,8,7),
         [("tank",7,2,3),("chart",2,2,2),("leaf",10,2),("bed",10,5),("tea",2,6,2)],
         "水草间有一群小鱼。鱼缸下压着一张标了上下游的钓点图。"),
    259:("村庄桥·看守之家",4,(2,4,7,7),
         [("gallery",2,2,2),("books",7,2,3),("leaf",1,2),("sofa",9,7,3),("tea",10,6,2)],
         "从钟塔上画下来的风景。河水一路流到桥的另一边。"),
    260:("村庄桥·观景小屋",3,(3,4,9,7),
         [("tv",4,2,2),("books",8,2,3),("leaf",11,2),("sofa",1,7,3),("leaf",10,7)],
         "电视正在介绍河畔的景色。有人在画面里一闪而过。"),
    261:("村庄桥·东口之家",5,(4,4,7,7),
         [("books",4,2,3),("bed",9,2),("leaf",1,2),("tea",2,6,2),("sofa",9,7,2)],
         "有一本旧相册。第一页上，六户人家的门前都摆着花盆。"),
    336:("六号道路·林间小屋",4,(3,4,8,6),
         [("work",7,2,2),("books",2,2,3),("leaf",11,2),("sofa",8,7,3),("leaf",1,7)],
         "墙上钉着一年四季的叶片标本，颜色从浅绿一直变到深褐。"),
    343:("七号道路·交换小屋",0,(3,4,9,7),
         [("work",4,2,3),("books",8,2,2),("leaf",1,2),("sofa",1,6,2),("leaf",10,7)],
         "留言板上写着交换前的约定。先确认伙伴的名字，再看清对方愿意交换什么。"),
    344:("七号道路·屋檐下",3,(5,4,9,7),
         [("tv",7,2,2),("stove",1,2,2),("leaf",11,2),("bed",10,6),("tea",2,7,2)],
         "天气预报里提到了雷雨。窗台上整齐地放着几把借给旅人的伞。"),
    415:("涟漪镇·海滨小屋",1,(3,4,9,7),
         [("tank",2,2,3),("books",8,2,2),("leaf",11,2),("tea",2,6,2),("leaf",11,7)],
         "玻璃缸里摆着打捞起来的陶片。每件下面都标着深度。"),
    416:("涟漪镇·海风别墅",2,(4,4,9,7),
         [("chart",2,2,3),("books",8,2,3),("leaf",1,6),("leaf",11,6),("sofa",8,8,2)],
         "窗前的海图上画着四道不同颜色的水流。浪花下面还藏着别的通道。"),
    417:("涟漪镇·海景别墅",3,(3,4,10,7),
         [("books",1,2,3),("chart",8,2,3),("leaf",10,7),("leaf",1,6),("sofa",2,8,2)],
         "架子上全是旧书。摊开的那一本讲述了神奥古代遗迹的历史。"),
    476:("二十三号道路·山腰住屋",5,(4,4,8,7),
         [("gallery",8,2,3),("leaf",4,2),("stove",1,2,2),("tea",2,6,2),("sofa",9,7,2)],
         "画框里夹着一片风干的叶子。上面有一条铅笔画的山间小径。"),
    477:("二十三号道路·旅人小屋",4,(5,4,9,7),
         [("work",4,2,3),("bed",1,2),("books",8,2,3),("sofa",1,7,3),("leaf",11,7)],
         "地图上圈出了最后一段上坡。旁边摆着擦干净的登山靴。"),
}


@each(sorted(set(COTTAGES)-{476,477}),sorted(set(COTTAGES)-{106,417}))
def cottage(p):
    n=int(p.id.split("_")[-1])
    household(p,n)
    title,colour,rug,pieces,text=COTTAGES[n]
    if n==344:pieces=pieces+[("exhibit",5,2,2)]
    if n==371:pieces=[("exhibit",2,2,2) if a[0]=="books" else a for a in pieces]
    if p.region=="b2" and n==415:
        title="涟漪镇·鉴定小屋"
        # Leave room directly in front of the visiting appraiser at (2,5).
        pieces=[("work",1,4,2) if kind=="tea" else (kind,*spec)
                for kind,*spec in pieces]
    p.data["name"]=title
    theme=PALETTES[colour]
    floor=cells(1,2,11,8)|cells(5,9,7,9)
    blocked=footprints(pieces)
    cast={tuple(n["at"])for n in p.data.get("unova_cast",[]) if len(n["at"])==2}
    if blocked&cast:raise ValueError((p.id,"cast",blocked&cast))
    landing=(5,8) if 256<=n<=261 or n==336 else (6,8) if n in (343,344,371,373,415,416,417,476,477) else (5,4)
    init(p,landing,(0,0,13,10),floor,wall=blocked)
    kind,x,y,w=pieces[0]
    exhibit(p,x,y,text)
    # Include the interactive piece in the route. The entire three-wide
    # mat leads out to the very same street and never triggers on entry.
    p.linking([(5,8),(7,8),(6,7),(x+1,y+1)])
    def art(pic):
        d=trim_room(pic,1,2,11,8,theme,windows=[])
        # Reserve the panel above the bed and wall furniture.
        used={a for a,b in blocked if b==2}
        slots=[a for a in range(1,10) if used.isdisjoint(range(a,a+3))]
        if slots:casement(d,slots[0]*16+2,3,43,theme)
        for k in (() if n==259 else (6,10,3,8,1)):
            if k in used or slots and slots[0]<=k<slots[0]+3:continue
            clock(d,k*16+8,14)
            break
        carpet(d,rug,theme,(n+int(p.region=="b2"))%4)
        if n in (416,417):
            from .keepsakes import indoor_sea
            indoor_sea(d,n,theme)
        furnish(d,theme,pieces)
        from .hearthpieces import special
        special(d,n,p.region=="b2")
        from .keepsakes import routes
        routes(d,n,p.region=="b2")
        doormat(d,5,9,3,theme)
    p.depth.append(art)


def conversation(p,addresses):
    people=[n for n in p.npcs if n.get("unova_gfx") not in (111,126,127,128,129,130,131)
            and n.get("local_id","").startswith("unova_ambient_")]
    for person,(name,line) in zip(people,addresses):
        if person.get("name") in ("居民","邻居",name):
            person.update(name=name,lines=[line])


def household(p,n):
    late=p.region=="b2"
    text={
        371:[("老船长","以前这儿得绕着水路走。现在从海滩沿着坡道上去，就能走到北面的村子。"),("船员","房子左边是西湾。要去大海，朝着桥下的亮光游吧。")],
        373:[("观测员","往东走到第一座木桥，就能下水。那边的小岛还有一片深色的草。"),("小读者","我画的海图就在那边架子上！")],
        106:[("码头工人","从这里往港口去，先看栈桥上的告示，就知道船停在哪边了。"),("商贩","卸完货我就来看看潮汐表。涨潮的日子，船会停得近些。")],
        117:[("屋主","靴底结了冰，得先在门口蹭一蹭。"),("老人","河面上的路和季节有关系。夏天记得带上会冲浪的伙伴。"),("孩子","下雪以后，原来够不着的地方也能走上去了！")],
        256:[("老住户","从西关口出来，顺着河岸走，两端的桥洞都通人。"),("邻居","我家靠近西口。再往西就是十一号道路。")],
        257:([("厨师","以前摆在河边的餐桌搬进屋里了。今天来吃饭的全是老朋友。"),
              ("熟客","好久不见，还是那股烤面包的香气。"),("小客人","它刚把桌子擦得干干净净！"),("小客人","吃饱了再去球场吧。")]
             if late else [("邻居","河边的三明治店从早忙到晚，午饭得早点去。"),("孩子","我每次都选靠河的座位。")]),
        258:[("钓客","北边小岛上有深色的草丛。要过去，先走到岸边再下水。")],
        259:[("看守","桥头木板下的铆钉，我每周都要数两趟。"),("游客","站在钟塔下面，抬头就能看见斜拉索一直连到桥面。")],
        260:[("居民","我们从旧相册里找到了桥下那家三明治店的照片。"),("邻居","新球场就在以前摆桌子的地方。")],
        261:[("屋主","走东关口能去十二号道路。在我家门口顺着石砖向右就好。")],
        336:[("护林员","这本标本册收的是同一棵树的叶子。四个季节各夹了一片。"),("家人","回去过河的时候认准木桥。沿岸的草丛里也很热闹。")],
        343:[("旅行者","我在留言板上写下了想交换的伙伴。"),("邻居","遇到合意的伙伴，先回中心把它带到队伍里来。")],
        344:[("邻居","山里常有阵雨，我会留一把伞在门边。"),("老人","木板打湿会滑，走积木似的高架路时要留神。"),("住户","雨停以后，屋檐上的水珠还会滴好久。")],
        415:[("访客","遗迹里带出来的东西别急着卖。有人专门收集那些古代遗物。")],
        476:[("登山客","再往山上走，能望见联盟的方向。")],
        477:[("屋主","鞋带系紧了吗？山路转弯多，别赶得太急。")],
    }
    conversation(p,text.get(n,[]))


def insignia(d,u,v):
    for sign,c in ((1,"#fce6b9"),(-1,"#313451")):
        def pt(x,y):return u+x*sign,v+y*sign
        d.polygon([pt(*q)for q in ((3,-28),(17,-19),(22,-6),(22,6),(11,19),(4,18),(6,11),
            (12,10),(16,4),(15,-9),(4,-12),(7,-16),(-3,-20),(2,-20))],fill=c,outline="#573c50")
        a,b=pt(11,-15)
        d.rectangle((a-1,b-1,a+1,b+1),fill=GOLD)
    d.ellipse((u-5,v-5,u+5,v+5),fill="#c89565",outline=INK)
    d.ellipse((u-3,v-3,u+3,v+3),fill=PALE)



def visiting_positions(events):
    locations={"bw_trade_emolga":([4,5],64),"bw_trade_munchlax":([9,5],13),
               "bw_thunder_link":([9,5],20)}
    for e in events:
        if e["id"] in locations:
            e["pos"],e["unova_gfx"]=locations[e["id"]]

VERTICAL={
    "90":("雷文市","四号道路",0,"沙地里有两条路，南下去飞云市，向西可以去沙漠。"),
    "132":("十号道路","双龙市",2,"去联盟前补好药品。再往前就要查验徽章了。"),
    "159":("沙漠腹地","沙漠入口",5,"风大的时候很容易错过路口。要是迷了路，沿脚印回这里。"),
    "372":("十三号道路","涟漪镇",1,"从北门绕过坡道，会看见横跨海湾的木桥。"),
    "438":("十九号道路","桧扇市",4,"沿北边的路去算木镇。长草里会遇见野生的宝可梦。"),
    "453":("宝可梦好莱坞","立涌市",3,"摄影棚在北面。银幕上的怪兽好大，拍摄现场却比我还矮。"),
    "north":("四号道路","飞云市",0,"南门出去直走，顺着中央大道就能走回市内。"),
}


@each([90,132,159,372,"castelia_gate_north"],[159,372,438,453,"castelia_gate_north"])
def vertical_post(p):
    code=p.id.split("_")[-1]
    north,south,tint,hint=VERTICAL[code]
    theme=PALETTES[tint]
    p.data["name"]=north+"／"+south+"关口"
    room=cells(1,2,9,13)|cells(4,1,6,1)|cells(4,14,6,14)
    fittings=[("leaf",1,2),("leaf",9,2),("sofa",1,12,2),("chart",7,2,2)]
    if code=="453":fittings[3]=("books",7,2,2)
    desk=cells(8,12,9,12)
    walls=footprints(fittings)|desk|{(9,9),(1,9)}
    init(p,(5,4),(0,0,11,15),room,wall=walls)
    p.data["service_counters"]=[[9,12]]
    exhibit(p,7,2,hint)
    for n in p.npcs:
        if n["at"]==[9,11]:
            n.update(unova_gfx=76,name="关口值班员",facing="down",
                lines=["北门通往"+north+"，南门通往"+south+"。",hint])
        elif n.get("name") in ("居民","旅人"):
            n.update(name="旅人",lines=["从"+north+"走来，正好坐一会儿。"])
    p.linking([(4,2),(4,13),(6,13),(6,2),(7,3),(7,12)])
    def hallway(pic):
        d=trim_room(pic,1,2,9,13,theme,floor="promenade",windows=[(1,2)])
        furnish(d,theme,fittings)
        clock(d,55,15)
        leaf(d,1,9,tint)
        leaf(d,9,9,tint)
        # A public return lane along each edge of the strip. The cashier is
        # approachable from the end without standing on an arrival cell.
        wood(d,128,190,159,207)
        d.rectangle((130,185,141,195),fill="#496074",outline=INK)
        d.rectangle((132,187,139,191),fill="#87c4c8")
        d.rectangle((147,193,154,197),fill=PALE,outline=WOOD)
        strip=Image.new("RGB",(224,48))
        track(ImageDraw.Draw(strip),0,0,13,2,theme)
        pic.paste(strip.transpose(Image.Transpose.ROTATE_270),(64,16))
        x=87;y=119
        d.ellipse((x-19,y-19,x+19,y+19),fill=theme[1],outline=PALE)
        d.ellipse((x-16,y-16,x+16,y+16),fill=theme[2],outline=theme[3])
        from .hearthpieces import route_tag
        n={"90":4,"132":10,"372":13,"438":19,"north":4}.get(code,0)
        route_tag(d,x,y,n,theme,(0,1 if code=="90" else (0 if code=="159" else -1)))
        for i in (64,107):
            d.rectangle((i,4,i+4,17),fill=theme[1],outline=INK)
            d.line((i+2,6,i+2,17),fill=theme[3])
        d.rectangle((69,5,106,15),fill=INK)
        d.rectangle((69,2,106,6),fill=theme[3],outline=INK)
    p.depth.append(hallway)
