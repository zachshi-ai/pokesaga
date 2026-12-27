"""A ring concourse with colour-coded lines and the depot at its far end.

Each line colour is carried from the information board to the platform
and the train livery. Boarding cells have separate return positions.
"""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
import math
from .habitation import (each,init,trim_room,carpet,doormat,exhibit,furnish,footprints,
                         conversation,clock,casement,wood,PALETTES,leaf,sofa)
from .plan import cells,raster
from .districts import local,retire,notice,fixture,shop,rail,support
from .native import coords
from .relic import start
from .riverways import survey
from .sanctuary import grove_edge
from .pastures import patch
from .skyway import seat
from .east_unova import neighbors
from .tiles import surface,speckle
from .tubeline import railbed,roundel

DARK="#161e32"
INK="#2f3044"
STEEL="#657189"
LIT="#acbbc2"
PALE="#f8f0cb"
GOLD="#fbc850"
BLUE="#487e9a"
RED="#c25843"
SEATS="#436085"
# index, counter, sign, line. Indices match the eight exits in room 66.
LINES=[
    ("单打列车","#52bc80","#30764f","选三位伙伴上车。每七场为一轮，连胜纪录会带到下一轮。"),
    ("超级单打列车","#73e7b4","#168481","单打列车达到二十一连胜，这条线就会开放。"),
    ("双打列车","#eb7064","#9a3848","双打列车每人带四位伙伴，先上场的是排在最前面的两位。"),
    ("超级双打列车","#ff9c66","#b95331","双打列车达到二十一连胜，才能参加超级双打。"),
    ("连胜记录室","#619fda","#365f9d","乘客能在这里查询四条线路的最高连胜纪录。"),
    ("工分兑换处","#b08cd8","#6e449f","打赢比赛攒下的工分，可以在柜台换到道具。"),
    ("乘客休息室","#f5ba5f","#9c5e40","长途旅行很累吧？让同行的伙伴也休息一下。"),
    ("金轮镇列车","#fb81a3","#b5436f","往东走，粉色列车就在站台旁。到金轮镇特别快。")]
GATES=[(23,24,0,1),(28,18,1,0),(26,10,1,0),(22,6,0,-1),
       (5,21,0,1),(4,11,-1,0),(9,25,0,1),(8,7,-1,0)]
# Printed at the ticket window, on the route map and above the carriage.
NUMBERS=("111101101101111","010110010010111","111001111100111","111001111001111",
         "101101111001001","111100111001111","111100111101111","111001010010010","111101111101111","111101111001111")


def number(d,u,v,n,colour=PALE):
    for k,bit in enumerate(NUMBERS[n]):
        if bit=="1":d.rectangle((u+(k%3)*2-3,v+(k//3)*2-5,u+(k%3)*2-2,v+(k//3)*2-4),fill=colour)


def target(d,u,v,index,size=11):
    _,c,s,_=LINES[index]
    for j,colour in enumerate([INK,PALE,c,s]):
        r=size-j
        d.ellipse((u-r,v-r,u+r,v+r),fill=colour)
    number(d,u+1,v+1,index+1)


def stripe(d,points,c,b,thick=6):
    for a,w in [(b,thick+3),(c,thick),(PALE,1)]:
        d.line(points,fill=a,width=w,joint="curve")


def arch(d,x,y,index,dx,dy):
    _,c,s,_=LINES[index]
    u=x*16+8;v=y*16+8
    def r(l,t,w,h,a,b=None):
        d.rectangle((u+l,v+t,u+l+w-1,v+t+h-1),fill=a,outline=b)
    # Dark recess beyond a stairway. The chevron always points out.
    r(-10,-9,21,18,s,INK)
    r(-9,-8,19,3,c)
    if dx==0:
        for i in range(4):
            r(-8,-6+4*i,17,2,LIT)
            r(-8,-5+4*i,17,1,STEEL)
    else:
        for i in range(4):r(-7+4*i,-7,2,15,LIT,STEEL)
    for off in (-10,10):
        x1=u+off*dy
        y1=v-off*dx
        d.line((x1-dx*8,y1-dy*8,x1+dx*22,y1+dy*22),fill=INK,width=5)
        d.line((x1-dx*7,y1-dy*7,x1+dx*21,y1+dy*21),fill=c,width=2)
        d.rectangle((x1-2,y1-2,x1+2,y1+2),fill=GOLD,outline=INK)
    tip=(u+dx*5,v+dy*5)
    pts=[(u-3*dx+5*dy,v-3*dy-5*dx),tip,(u-3*dx-5*dy,v-3*dy+5*dx)]
    d.line(pts,fill=INK,width=5)
    d.line(pts,fill=PALE,width=2)
    target(d,u+20*dx,v+20*dy,index,12)


def terrazzo(pic,mask):
    ground=mask.copy()
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width,pic.height),fill=DARK)
    # Terrace and safety fascia. Upper corners use the identical outline
    # as the collision floor so there is no walkable black at the walls.
    rim=ndimage.binary_dilation(ground,iterations=1)&~ground
    for x,y in sorted(coords(rim)):
        u=x*16;v=y*16
        d.rectangle((u,v,u+15,v+15),fill="#4f5369",outline="#353e5a")
        if y+1<ground.shape[0] and ground[y+1,x]:
            d.rectangle((u,v-4,u+15,v+12),fill="#8296a8",outline=INK)
            d.line((u,v,u+15,v),fill=LIT,width=3)
            d.line((u+2,v+6,u+13,v+6),fill=STEEL,width=3)
            d.line((u+3,v+6,u+11,v+6),fill=GOLD,width=1)
        else:
            d.line((u+2,v+2,u+13,v+2),fill=STEEL,width=2)
            d.line((u+3,v+6,u+12,v+6),fill=INK)
    for x,y in sorted(coords(ground)):
        pic.paste(surface("quay" if rim[y-1:y+2,x-1:x+2].any() else "pavers",speckle(x,y)%4),(x*16,y*16))
    return d


def concourse(pic,p,floor):
    d=terrazzo(pic,floor)
    u,v=16*16,15*16+8
    for r,a in [(89,INK),(86,STEEL),(83,LIT),(80,INK),(75,"#1f354f")]:
        d.ellipse((u-r,v-r,u+r,v+r),fill=a)
    for t in range(0,72):
        x=math.cos(t*math.pi/36);y=math.sin(t*math.pi/36)
        d.line((u+round(81*x),v+round(81*y),u+round(84*x),v+round(84*y)),fill=INK)
    # Recessed clockwork and central clock tower.
    for dx,dy,r in [(-32,24,25),(31,-30,20),(22,25,24),(-21,-34,19)]:
        a,b=u+dx,v+dy
        for i in range(12):
            x=math.sin(i*math.pi/6);y=math.cos(i*math.pi/6)
            d.line((a+round(r*x),b+round(r*y),a+round((r-7)*x),b+round((r-7)*y)),fill="#677f8a",width=6)
        for j,c in [(r-4,STEEL),(r-8,"#264055"),(6,STEEL),(3,DARK)]:
            d.ellipse((a-j,b-j,a+j,b+j),fill=c)
    d.rounded_rectangle((u-19,v-30,u+19,v+37),6,fill=STEEL,outline=INK,width=3)
    d.rectangle((u-10,v-26,u+10,v+32),fill=BLUE,outline=INK)
    for a in (-14,11):d.rectangle((u+a,v-10,u+a+4,v+31),fill=LIT)
    d.ellipse((u-31,v-55,u+31,v+7),fill=INK)
    d.ellipse((u-28,v-52,u+28,v+4),fill=GOLD)
    d.ellipse((u-24,v-48,u+24,v),fill=PALE,outline=INK,width=2)
    for i in range(12):
        x=round(19*math.sin(i*math.pi/6));y=round(19*math.cos(i*math.pi/6))
        d.rectangle((u+x-1,v+y-25,u+x+1,v+y-23),fill=INK)
    d.line([(u-11,v-33),(u,v-24),(u+15,v-33)],fill=INK,width=3)
    d.ellipse((u-3,v-27,u+3,v-21),fill=RED)
    # The ring is divided into pairs of lines. The long southern lane
    # connects the city to the board rather than a blank tunnel.
    ring=[(16,25),(23,21),(25,18),(24,11),(21,8),(15,6),(10,8),(7,12),(6,16),(8,19),(12,23),(16,25)]
    def pix(points):return [(x*16+8,y*16+8)for x,y in points]
    stripe(d,pix(ring),PALE,STEEL,5)
    starts=[(23,21),(25,18),(24,11),(21,8),(8,19),(7,12),(12,23),(10,8)]
    for i,((x,y,dx,dy),pt) in enumerate(zip(GATES,starts)):
        _,c,s,_=LINES[i]
        line=[pt,(x-dx,y-dy),(x,y)]
        stripe(d,pix(line),c,s,8)
        target(d,*pix([pt])[0],i)
        arch(d,x,y,i,dx,dy)
    for x in (247,279):
        stripe(d,[(x,25*16+8),(x,589)],"#6c96a3",STEEL,4)
    for y in (26,28,30,32,34):
        a=y*16+8
        for x in (242,287):
            d.rectangle((x-4,a-3,x+4,a+4),fill=INK)
            d.line((x-3,a,x+3,a),fill=GOLD,width=2)
    d.rounded_rectangle((240,590,287,608),3,fill="#a14344",outline=INK)
    d.line((257,596,264,602,271,596),fill=PALE,width=2)
    # Reception desk, integrated information board and platform markers.
    for x,y in INFOS:
        a=x*16;b=y*16
        d.rounded_rectangle((a,b-13,a+15,b+12),2,fill=STEEL,outline=INK)
        d.rectangle((a+1,b-12,a+14,b+4),fill="#3a5570",outline=INK)
        d.line((a+3,b-9,a+12,b-9),fill=PALE,width=2)
        for j in range(3):
            d.line((a+4,b-5+j*3,a+11,b-5+j*3),fill=[GOLD,LIT,"#53c4a9"][j])
    for col,nums in [(13,[7,5,4,6]),(19,[3,2,1,0])]:
        a=col*16+8
        d.rounded_rectangle((a-11,466,a+11,581),5,fill="#3a4b63",outline=INK,width=2)
        for k,j in enumerate(nums):
            target(d,a,480+29*k,j,10)


INFOS=[(15,30),(17,30),(10,17),(21,17)]


@each([66])
def ring(p):
    p.data["name"]="对战地铁·齿轮站"
    # Circular footway interrupted only by genuine numbered departures.
    y,x=np.indices(p.dry.shape)
    r=((x-15.5)**2+(y-15)**2)
    floor=((r<=13.1**2)&(r>=5.7**2))|patch(p,(14,26,18,36),(16,37,16,37))
    for i,(a,b,u,v) in enumerate(GATES):
        floor|=patch(p,(min(a,a-3*u),min(b,b-3*v),max(a,a-3*u),max(b,b-3*v)))
        for h in range(1,4):
            if 0<=a+u*h<p.w and 0<=b+v*h<p.h:floor[b+v*h,a+u*h]=False
    for a,b,u,v in GATES:floor[b,a]=True
    # Broad jambs at each gate. A second corridor must not lead
    # through the back of the gate or into a strip of dead pavement.
    for a,b,u,v in GATES:
        for k in range(-1,2):
            for h in range(1,5):
                i,j=a+u*h+v*k,b+v*h-u*k
                if 0<=i<p.w and 0<=j<p.h:floor[j,i]=False
    # Keep the decorative number pylons outside the entry hall.
    init(p,(16,35),(0,0,33,39),coords(floor),wall=INFOS,
         anchors=[(22,19),(21,20),(23,19),(20,21),(23,17),(19,22)])
    p.art["field_framing"]={"zoom":1.5}
    for i,(a,b,u,v) in enumerate(GATES):
        x,y=a+v,b-u
        if not p.fixed[y,x]:continue
        exhibit(p,x,y,str(i+1)+" 号站台　"+LINES[i][0])
    for a,b in INFOS:
        exhibit(p,a,b,"西侧　从北往南\n8 金轮镇　6 工分兑换　5 连胜记录　7 休息室" if a<=15 else
                "东侧　从南往北\n1 单打　2 超级单打　3 双打　4 超级双打")
    neighbors(p,{(25,15):("乘客","向东的两座闸机，一边是超级单打，另一边是双打。看地上的数字。"),
        (7,16):("铁路迷","粉色八号线是客运列车，开往金轮镇。沿着环廊往左上角走。"),
        (15,7):("站务员","记好站台号码。超级列车验票的时候，要看普通列车的连胜纪录。")})
    p.linking([(16,36),(16,29),(16,24),(19,21),(23,23),(27,18),(25,10),(22,7),
               (16,6),(9,7),(5,11),(5,20),(9,24),(16,24),(16,36)])
    p.depth.append(lambda pic:concourse(pic,p,floor))


def local_train(d,x,y,i,door=True):
    """Carriage seen from platform level, including the lit threshold."""
    _,c,deep,_=LINES[i]
    a=x*16+8;b=y*16
    roof=66
    # Couplings and wheel bogies below the body.
    d.rectangle((a-80,b-15,a+80,b-7),fill=DARK,outline=STEEL)
    for h in [-65,-49,49,65]:
        for r,col in [(7,DARK),(5,STEEL),(3,INK),(1,LIT)]:
            d.ellipse((a+h-r,b-8-r,a+h+r,b-8+r),fill=col)
    d.rounded_rectangle((a-77,b-roof+6,a+77,b-10),5,fill=LIT,outline=INK,width=2)
    d.rectangle((a-75,b-48,a+75,b-17),fill="#d8d7c5")
    d.rectangle((a-75,b-22,a+75,b-11),fill=deep,outline=INK)
    d.rectangle((a-75,b-51,a+75,b-43),fill=c,outline=INK)
    d.rectangle((a-74,b-20,a+74,b-16),fill=c)
    d.rounded_rectangle((a-76,b-roof,a+76,b-roof+13),6,fill="#b7bdbe",outline=INK)
    for h in [-55,33]:
        d.rectangle((a+h,b-64,a+h+23,b-56),fill="#8597a1",outline=STEEL)
        for j in range(0,19,3):d.line((a+h+2+j,b-63,a+h+2+j,b-57),fill=INK)
    d.line((a-72,b-53,a+72,b-53),fill=PALE)
    d.line((a-68,b-65,a+68,b-65),fill="#e0e6de")
    for h in [-70,-42,18,46]:
        u=a+h
        d.rounded_rectangle((u,b-42,u+23,b-24),3,fill=INK)
        d.rectangle((u+2,b-40,u+21,b-26),fill="#346289")
        d.rectangle((u+2,b-40,u+21,b-36),fill="#79b7c8")
        d.line((u+4,b-31,u+13,b-40),fill="#8cd6db",width=2)
        d.line((u+9,b-32,u+16,b-39),fill="#93c1c9")
        d.line((u+1,b-35,u+22,b-35),fill=INK)
        d.line((u,b-23,u+23,b-23),fill=PALE)
    d.rectangle((a-14,b-45,a+14,b-5),fill=INK,outline=DARK)
    for h in (-13,10):
        d.rectangle((a+h,b-43,a+h+3,b-6),fill=STEEL)
        d.line((a+h+1,b-40,a+h+1,b-22),fill=GOLD)
    for j in range(3):
        d.line((a-11,b-3-j*3,a+11,b-3-j*3),fill=LIT,width=2)
    if door:
        d.rectangle((a-11,b-39,a+11,b-12),fill=DARK)
        d.rectangle((a-8,b-23,a+8,b-12),fill="#425270")
        d.line((a-8,b-2,a+8,b-2),fill=GOLD,width=2)
    else:
        for h in (-10,1):
            d.rectangle((a+h,b-42,a+h+9,b-11),fill="#d4d8d1",outline=INK)
            d.rectangle((a+h+2,b-39,a+h+7,b-24),fill=BLUE,outline=INK)
            d.line((a+h,b-19,a+h+9,b-19),fill=c,width=3)
    target(d,a,b-53,i,10)


def platform(p,pic,floor,i,theme,pieces):
    title,c,shade,desc=LINES[i]
    d=terrazzo(pic,floor)
    # Concourse end and the ticket window. The two staff are on the
    # public side so talking never relies on invisible counter reach.
    for y in (5,6):
        d.rectangle((63,y*16,178,y*16+15),fill=STEEL,outline=INK)
    d.rectangle((66,82,174,107),fill="#365375",outline=INK,width=2)
    for n in range(3):
        u=75+34*n
        d.line((u,87,u+21,87),fill=c,width=3)
        for j in range(3):
            d.line((u,92+j*4,u+16+(n+j)%4*2,92+j*4),fill=PALE if j==2 else LIT)
    d.line((66,109,174,109),fill=GOLD,width=2)
    clock(d,47,100)
    # Tunnel wall, columns and overhead fluorescent lamps.
    d.rectangle((192,100,479,216),fill="#353f56",outline=INK)
    for a in range(195,464,46):
        d.rectangle((a,106,a+37,154),fill="#4c5c76",outline=STEEL,width=2)
        d.line((a+1,136,a+36,136),fill=c,width=4)
        d.line((a+2,139,a+34,139),fill=LIT)
        d.rectangle((a-1,112,a+38,122),fill=INK)
        d.line((a+1,114,a+35,114),fill=LIT)
        d.line((a+3,117,a+33,117),fill=PALE,width=2)
        for j in range(4):
            d.line((a+4,125+j*2,a+30,125+j*2),fill=INK)
    d.rectangle((192,191,479,223),fill=DARK)
    for x in range(193,472,10):
        d.rectangle((x,191,x+4,223),fill="#514755",outline=INK)
    for y in (200,215):
        d.line((192,y,479,y),fill=STEEL,width=4)
        d.line((192,y,479,y),fill=LIT)
    if i in (0,1,2,3,7):
        local_train(d,26,14,i,False)
        local_train(d,16,14,i,i==7)
    else:
        # Upper gallery windows overlooking sidings. No false doors in
        # the records office, the BP desk, or the waiting room.
        for x in range(197,443,50):
            d.rectangle((x,144,x+40,198),fill=INK,outline=STEEL,width=3)
            d.rectangle((x+5,149,x+36,175),fill="#547c97")
            d.line((x+9,170,x+26,153),fill="#749caf",width=4)
            d.rectangle((x+6,185,x+35,191),fill=c)
            d.line((x+20,146,x+20,178),fill=INK,width=2)
        d.rectangle((193,201,473,222),fill=STEEL,outline=INK)
        d.rectangle((193,204,473,213),fill=c,outline=INK)
        for x in range(199,466,27):
            d.rectangle((x,206,x+14,209),fill=PALE)
        d.line((194,218,471,218),fill=LIT)
    # Tactile strip. It ends at the actual staircase to the left.
    stripe(d,[(40,184),(134,184),(174,244),(260,244)],c,shade,5)
    for x in range(195,463,7):
        d.rectangle((x,225,x+3,227),fill=GOLD,outline="#a5794e")
        d.line((x,225,x+2,225),fill=PALE)
    d.line((195,229,462,229),fill="#a48550")
    arch(d,2,11,i,-1,0)
    target(d,103,184,i,10)
    if i==7:
        d.rectangle((251,224,277,238),fill=shade,outline=INK)
        d.line((259,234,264,229,269,234),fill=PALE,width=2)
    for a in (223,351,430):
        d.line((a,301,a,317),fill=STEEL,width=3)
        d.line((a-11,318,a+11,318),fill=INK,width=4)
        d.rectangle((a-6,303,a+6,307),fill=c,outline=INK)
    furnish(d,theme,pieces)
    from .concourse import panel,line_map
    from .calling_cards import badges,card
    from .hearthpieces import papers
    if i==4:
        panel(d,307,212,42)
        badges(d,403,212,42)
        papers(d,383,275,c,True)
    elif i==5:
        badges(d,323,212,42)
        card(d,330,275,c);card(d,342,276,GOLD)
    elif i==6:
        line_map(d,371,212,42)
    else:
        panel(d,403,260,26,i%2==0)
    for j in range(2 if i in (2,3) else 1):
        u=152+j*11
        d.rectangle((u-4,92,u+4,103),fill=c,outline=INK)
        d.line((u,94,u,100),fill=PALE)
        if i in (1,3):d.line((u-2,97,u+2,97),fill=PALE)


@each(range(67,75))
def platform_level(p):
    i=int(p.id.split("_")[-1])-67
    title,c,shade,desc=LINES[i]
    p.data["name"]="齿轮站·%d 号线·%s"%(i+1,title)
    floor=cells(3,7,11,17)|cells(2,11,2,11)|cells(12,14,28,18)|cells(8,18,11,18)
    furniture=[("leaf",4,7),("leaf",10,7),("sofa",4,16,3),("books",9,17,2),("leaf",28,17)]
    if i==4:furniture.extend([("chart",19,14,3),("gallery",25,14,3),("tea",23,17,2)])
    elif i==5:furniture.extend([("work",20,14,3),("books",24,14,3),("tea",20,17,2)])
    elif i==6:furniture.extend([("sofa",18,14,3),("leaf",21,14),("tank",23,14,3),("sofa",23,17,3)])
    else:furniture.extend([("sofa",19,17,3),("work",25,17,2)])
    wall=footprints(furniture)
    anchors=[(8,12),(7,12),(9,12),(10,14),(11,15),(14,16)]
    init(p,(5,11),(0,4,30,20),floor,wall=wall,anchors=anchors)
    theme=("#b7c8cd",shade,c,"#d8dce1","pavers")
    if i==7:
        for w in p.warps:
            if w.get("source_warp")=="anville_train":w["to"]["at"]=[16,39]
    else:
        local(p,16,14,"检票员" if i<4 else ("记录员","兑换员","值班员")[i-4],desc,75)
        p.npcs[-1]["rail_counter"]=i
    for person in p.npcs:
        if person["at"]==[7,7]:
            person.update(name="站务员",lines=[desc])
            if i!=7:person["rail_counter"]=i
        if person["at"]==[8,7]:person.update(name="检票员",lines=[desc])
    exhibit(p,9,17,"齿轮站导览　从西侧阶梯回到环廊。\n%d 号线　%s\n%s"%(i+1,title,desc))
    exhibit(p,25,17 if i<4 or i==7 else 14,
            "车身上是粉色的 8 号标记。去金轮镇要从西侧敞开的车门上车。" if i==7 else desc)
    p.linking([(3,11),(7,8),(7,11),(10,15),(16,15),(26,15),(27,17),(24,18),(16,17),(14,16),(9,16)])
    p.depth.append(lambda pic:platform(p,pic,floor_mask,i,theme,furniture))
    floor_mask=np.zeros_like(p.dry)
    for x,y in floor:floor_mask[y,x]=True


def north_yard(d):
    # A working radial shed at the end of the footpath. Windows,
    # turntable bridge and stalls all share one centre line.
    u=41*16;v=13*16-2
    d.rounded_rectangle((u-52,v-4,u+52,v+103),6,fill="#b6a78d",outline=INK,width=2)
    for i in (-1,1):
        for y in range(v+38,v+98,8):
            x=(y-v-38)//3
            d.rectangle((u+i*x-17,y,u+i*x+17,y+4),fill="#906354",outline=INK)
        for sign in (-1,1):
            for w,c in ((5,INK),(3,STEEL),(1,LIT)):
                d.line((u+sign*9,v+34,u+sign*9+i*22,v+96),fill=c,width=w)
        d.rounded_rectangle((u+i*20-13,v+92,u+i*20+13,v+100),2,fill=RED,outline=INK)
        for j in range(4):
            x=u+i*20-10+j*6
            d.line((x,v+98,x+3,v+94),fill=GOLD,width=2)
    for r,c in [(132,INK),(129,"#776951"),(126,"#958582"),(120,"#afa08c")]:
        d.pieslice((u-r,v-r,u+r,v+r),180,360,fill=c)
    for a in np.arange(-3,4)*.36:
        def pt(h,k):
            return (u+round(h*math.sin(a)+k*math.cos(a)),v+round(-h*math.cos(a)+k*math.sin(a)))
        def block(l,t,r,b,col):
            d.polygon([pt(l,t),pt(l,b),pt(r,b),pt(r,t)],fill=col,outline=INK)
        block(70,-13,126,13,"#a95e51")
        block(80,-11,124,11,"#cc785a")
        for k in range(-9,11,4):d.line([pt(81,k),pt(122,k)],fill="#e59a72")
        block(61,-13,82,13,"#a9a09b")
        block(61,-10,78,10,INK)
        block(63,-8,77,8,DARK)
        block(74,-12,77,12,RED)
        for k in (-5,5):
            d.line((pt(35,k),pt(64,k)),fill=INK,width=3)
            d.line((pt(35,k),pt(64,k)),fill=LIT,width=1)
        for j in (62,79):d.line((pt(j,-12),pt(j,12)),fill=INK,width=2)
    for r,c in [(47,INK),(45,LIT),(40,STEEL),(37,DARK)]:
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    for j in range(0,360,15):
        a=j*math.pi/180
        x=u+round(math.cos(a)*43);y=v+round(math.sin(a)*43)
        d.rectangle((x-1,y-1,x+1,y+1),fill=INK)
    d.rectangle((u-41,v-12,u+41,v+12),fill="#aa7652",outline=INK)
    for x in range(u-39,u+42,5):d.line((x,v-11,x,v+11),fill="#815149")
    for y in (v-6,v+6):
        d.line((u-42,y,u+42,y),fill=INK,width=4)
        d.line((u-41,y,u+41,y),fill=STEEL,width=2)
    for a in (-1,1):
        x=u+36*a
        d.rectangle((x-7,v+9,x+6,v+17),fill=BLUE,outline=INK)
        for j in range(4):d.line((x-5+j*3,v+10,x-7+j*3,v+14),fill=GOLD,width=2)
    d.rectangle((u-18,v-15,u+18,v+10),fill="#446783",outline=INK)
    d.rectangle((u-2,v-23,u+15,v-2),fill=RED,outline=INK)
    d.rectangle((u,v-20,u+13,v-5),fill="#4b6d7b",outline=INK)
    d.rectangle((u+3,v-18,u+10,v-14),fill="#89bdd0")
    d.rectangle((u-17,v-22,u-10,v-9),fill=INK)
    d.line((u-18,v-21,u-9,v-21),fill=STEEL,width=3)
    for x in (u-13,u-1,u+11):
        d.ellipse((x-6,v+1,x+6,v+13),fill=INK)
        d.ellipse((x-4,v+3,x+4,v+11),fill=STEEL,outline=LIT)
    d.line((u-13,v+8,u+11,v+8),fill=PALE,width=2)


def town_art(pic):
    d=ImageDraw.Draw(pic)
    # Tracks sit under the broad public bridge. Keep both sets of
    # retaining walls and the clipped moving trains below its edge.
    for a in [24,28]:railbed(d,a*16,0,1023)
    for x in [23,26,27,30]:
        u=x*16
        d.rectangle((u,0,u+15,1023),fill="#605d68",outline=INK)
        for y in range(0,1024,20):
            d.rectangle((u+1,y,u+14,y+5),fill="#93735b",outline=INK)
            d.rectangle((u+3,y+1,u+11,y+2),fill="#c09878")
        d.line((u+4,0,u+4,1023),fill=LIT,width=2)
    for j in range(37,40):
        for x in range(22,32):pic.paste(surface("teak",speckle(x,j)%4),(x*16,j*16))
    for y in (36,40):
        v=y*16
        d.rectangle((350,v,513,v+15),fill=INK)
        d.rectangle((351,v+1,512,v+14),fill="#9c493f")
        for a in range(352,510,16):
            d.rectangle((a,v+2,a+15,v+12),fill="#653d49",outline=INK)
            d.line((a,v+10,a+8,v+3,a+15,v+10),fill="#c47954",width=3)
            d.rectangle((a-1,v-5,a+3,v+14),fill="#8d5042",outline=INK)
            d.line((a-1,v-4,a+3,v-4),fill=GOLD)
        d.rectangle((349,v-3,514,v),fill="#e38b59",outline=INK)
        for x in [350,510]:
            d.rectangle((x-3,v-15,x+3,v+6),fill=INK)
            d.rectangle((x-4,v-21,x+4,v-12),fill=GOLD,outline=INK)
            d.line((x-2,v-19,x+2,v-19),fill=PALE,width=2)
    # The local rolls out of an independent tunnel; the platform ends at
    # a buffer stop, short of the through line to the east.
    d.rectangle((0,575,343,606),fill="#4e4957",outline=INK)
    for k in range(0,340,8):
        d.rectangle((k,578,k+5,605),fill="#907360",outline=INK)
    for y in [584,599]:
        d.line((0,y,343,y),fill=STEEL,width=5)
        d.line((0,y,343,y),fill=LIT,width=2)
    d.rounded_rectangle((339,574,350,606),2,fill=RED,outline=INK)
    for a in range(577,601,6):d.line((341,a+4,348,a),fill=GOLD,width=2)
    d.rectangle((126,547,159,612),fill=STEEL,outline=INK,width=2)
    d.rectangle((139,562,159,609),fill=DARK,outline=INK,width=2)
    for y in (546,555,607):d.rectangle((123,y,163,y+6),fill=LIT,outline=INK)
    local_train(d,16,38,7)
    d.rectangle((246,608,281,623),fill="#9f365b",outline=INK)
    d.line((259,619,264,613,269,619),fill=PALE,width=2)
    for x in (186,303):
        d.rectangle((x,608,x+30,610),fill=GOLD)
    north_yard(d)
    for x in (180,279):
        d.line((x,625,x+52,625),fill="#9a9078",width=3)
        for i in range(x+2,x+51,5):d.rectangle((i,624,i+2,626),fill=GOLD)
    # The pink route meets the same carriage as the ring's eighth platform.
    stripe(d,[(264,625),(264,636),(311,636),(327,620),(346,620)],LINES[7][1],LINES[7][2],4)
    target(d,292,636,7,9)
    for x in (362,502):
        d.line((x,612,x,633),fill=PALE,width=2)
        d.line((x+5,612,x+5,633),fill=PALE,width=2)


@each([418])
def depot(p):
    p.data["name"]="金轮镇"
    p.art["camera_bounds"]=[0,3*16,56*16,61*16]
    p.art["field_framing"]={"zoom":1.5,"views":[[41,21,14,13,71],[40,38,10,7,30]]}
    p.art["rail_bays"]=[[0,35],[41,63]]
    p.art["rail_columns"]=[24,28]
    retire(p,"565399ae")
    p.base="lawn";p.path="trail";p.land.fill("lawn")
    late=p.region=="b2"
    # West side is serviced by the local line only. The two other tracks
    # are through lines and have no at-grade crossing.
    yard=patch(p,(11,38,22,43),(13,43,18,46),(16,44,19,52),(20,43,22,51),
        (9,48,22,52),(11,51,21,55),(13,47,18,54),(15,46,17,47),
        (21,37,34,39),(31,36,37,42),(32,30,36,41),(33,28,38,33),(35,25,43,30),
        (35,37,46,42),(38,39,40,51),(36,42,42,43),(43,38,48,47),
        (31,47,47,51),(32,49,45,53),(37,50,42,54),(44,46,49,50),
        (44,32,49,41),(43,20,49,36),(46,15,49,22),(47,16,51,21),
        (36,21,44,27),(33,18,36,22),(32,14,33,20),(34,19,38,23),
        (44,19,47,22),(36,20,39,21),(43,20,46,21))
    yard[14:20,38:44]=False
    blank=np.zeros_like(yard)
    survey(p,~yard,blank,blank,blank)
    start(p,(16,39),[(36,39),(34,39),(38,39),(33,41),(39,41),(36,41)])
    for w in p.warps:
        if w["source_warp"]=="anville_train":w["to"]["at"]=[16,15]
    forest=~yard&~patch(p,(23,0,30,63),(32,9,48,13),(37,14,43,19),(11,34,20,37))
    grove_edge(p,forest)
    p.land[forest]="fern"
    p.land[14:20,38:44]="basalt"
    p.rural=True
    p.kerb=("trail","pavers")
    p.lane(3,(19,39),(22,38),(34,38),(39,39),(45,39))
    p.lane(2,(15,41),(15,45),(16,48),(16,53),(21,51),(21,42),(20,40))
    p.lane(2,(15,50),(11,50))
    p.square("trail",(12,50,15,51))
    p.lane(2,(35,38),(34,34),(34,31),(38,27),(41,27),(45,30),(46,35),(46,40))
    p.lane(2,(37,27),(37,23),(38,22),(44,22),(47,20),(47,16))
    p.lane(2,(37,22),(34,20),(33,17))
    p.lane(2,(45,22),(45,30))
    p.lane(3,(39,39),(39,48),(39,50))
    p.lane(2,(45,40),(46,43),(46,48),(43,50),(33,50))
    p.lane(2,(35,48),(35,50))
    p.lane(2,(44,48),(44,50))
    p.square("pavers",(11,38,21,41))
    p.square("teak",(22,37,31,39))
    p.square("promenade",(36,21,45,22))
    p.doormat(16,38,"slate")
    shop(p,"watchhouse",40,37)
    shop(p,"harvest",35,47)
    shop(p,"mill",44,47)
    p.lane(2,(40,38),(40,39))
    rail(p,"fence",(10,48,12,48),(11,53,14,53),(17,55,19,55),(32,53,36,53),
         (42,53,45,53),(41,30,43,30),(35,31,36,31),(34,42,36,42))
    rail(p,"iron",(22,42,22,49),(31,41,31,42),(31,47,31,50),(32,31,32,35),
         (36,20,40,20),(42,20,45,20),(49,24,49,29))
    for x,y in ((19,41),(33,34),(47,37),(38,48),(42,48)):
        fixture(p,"lantern",x,y)
    notice(p,14,39,"金轮镇站　齿轮站 8 号线\n从粉色车门上车。铁道东边是镇子，西边是铁路小公园。")
    rail(p,"iron",(37,17,37,19),(44,17,44,19))
    notice(p,33,16,"一号库　检修室。\n高架桥西边的粉色列车是镇上唯一的客运列车。")
    notice(p,41,20,"扇形车库　请站在护栏外参观。\n车库前的转台可以让车头换一个方向。")
    notice(p,38,37,"金轮镇　车务员之家\n沿铁道向北可到车库和检修台。")
    notice(p,37,47,"西边是修表铺，东边是铁路爱好者的家。")
    p.bed("rose",(11,41,12,42),(13,54,15,54),(10,52,11,52),(32,51,34,52),
        (40,52,42,52),(43,42,44,43),(32,40,33,40),(39,25,40,25),(47,26,48,27))
    p.bed("iris",(19,53,20,54),(17,43,18,43),(38,51,39,52),(46,49,48,49),
        (35,41,36,41),(45,35,45,36),(35,28,36,28),(44,23,45,23),(49,17,50,18))
    seat(p,12,49,"一列快车驶过公园。草叶轻轻颤动了一下。")
    seat(p,43,25,"从这里能望见扇形车库，最中间那条铁轨正好对着转台。")
    seat(p,35,52,"从这里能听见修表铺叮叮当当的声音。")
    neighbors(p,{(31,38):("车务员","往北看，转台旁的车头能开进七座库房。车辆整备的时候，桥下的快车照常通行。"),
        (22,52):("检修员","桥上的红色护栏刚刚换过。站在桥中央往下看，能同时看见两条线路。"),
        (36,50):("长者","车库在镇子北边，修表铺就在我身后。以前乘务员出发前，都要到铺子里对一次表。"),
        (15,51):("小旅客","我在找车头。爷爷说绕过林子，就能到桥上看车。")})
    for x,y,gfx,name,words in [
        (26,38,155,"乐手","车轮压过接缝，咔哒、咔哒。换了车速，节拍也跟着变了。"),
        (37 if late else 36,27,27,"铁路迷","别错过北面的转台。左边那条路能看进车库，右边那条能看清车身。")]:
        p.reserved.discard((x,y))
        local(p,x,y,name,words,gfx)
    p.linking([(16,39),(15,41),(15,50),(11,50),(16,53),(21,50),(21,42),(20,39),
               (26,39),(34,38),(40,38),(39,49),(35,48),(35,50),(44,48),(46,41),
               (46,34),(45,27),(47,16),(41,21),(33,17),(37,26),(34,32),(33,38),(16,39)])
    p.depth.append(town_art)


COTTAGES={
    419:("车务员之家",2,(3,4,8,7),
         [("chart",5,2,3),("books",9,2,2),("sofa",8,7,3),("tea",8,5,2),("leaf",1,6)],
         "工作簿上画着车库。七扇门共用一个转台，今天轮到中间那间检修。"),
    420:("修表铺",4,(4,4,9,7),
         [("work",4,2,3),("books",9,2,2),("leaf",1,2),("sofa",1,7,2),("tea",9,6,2)],
         "装着小齿轮的木盒。盒盖上刻着一座圆形车站，钟面刚好在正中央。"),
    421:("铁道迷之家",0,(2,4,7,7),
         [("gallery",2,2,3),("sofa",8,6,2),("books",9,2,2),("leaf",1,7),("tea",2,6,2)],
         "车票排成整齐的两行。最上面的那张褪了色，还能看清一个粉色的 8。")}


@each([419,420,421])
def cottages(p):
    n=int(p.data["unova_zone_id"])
    title,style,mat,items,line=COTTAGES[n]
    p.data["name"]="金轮镇·"+title
    wall=footprints(items)
    floor=cells(1,2,11,8)|cells(4,9,6,9)
    init(p,(5,8),(0,0,13,10),floor,wall=wall,
         anchors=[(5,6),(4,6),(6,6),(4,7),(7,7),(5,7)])
    row=items[0]
    exhibit(p,row[1]+1,row[2],line)
    conversation(p,{
        419:[("车务员","列车还没出库。先把车头转到对应的轨道上，再开出去。"),("小助手","我把今天的检修班次写在墙上了。")],
        420:[("钟表匠","齿轮站的大钟慢了一分钟。换掉一颗磨损的齿轮，走时又准了。")],
        421:[("收藏家","我把坐过的车票都收在窗下的册子里。第一次来金轮镇，我还没窗台高。")]
        }[n])
    theme=PALETTES[style]
    def paint(pic):
        d=trim_room(pic,1,2,11,8,theme)
        casement(d,23 if n!=421 else 94,4,37,theme)
        carpet(d,mat,theme,n%4)
        furnish(d,theme,items)
        doormat(d,4,9,3,theme)
        if n==420:
            for u in (75,93,111):clock(d,u,12)
        elif n==419:clock(d,135,12)
        from .keepsakes import railway
        railway(d,n)
    p.linking([(4,8),(6,8),(7,6),(row[1]+1,3),(5,7)])
    p.depth.append(paint)
