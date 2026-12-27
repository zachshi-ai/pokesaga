"""One old house seen on three returns. The organ, stair and fireplace
stay fixed. The furniture blocking the two stair landings changes and
each new unbolted door lights its own lamp. The returning staircase and
the outside doormat always remain usable, including with old saves.
"""
import numpy as np
from scipy import ndimage
from PIL import ImageDraw,Image

from .districts import guests
from .habitation import (each,exhibit,furnish,footprints,carpet,doormat,clock,
                         stair,trim_room,wood)
from .relic import start,trails
from .plan import cells
from .native import coords
from .tiles import speckle,surface

NIGHT="#171628"
BEAM="#3b273b"
RIM="#70444b"
SKY="#6491ac"
MOON="#fff5c9"
THREAD="#d1a065"
WOOD="#965c49"
BLUE="#43394e"
GOLD="#fcc85a"
SHADE="#30273d"
HALL=("#b28c82","#59364a","#71334e","#dbac6d","teak")
CELLAR=("#706275","#432e45","#405372","#b69a68","plank")
NURSERY=("#b6999f","#4c3b57","#57547a","#d5b3a0","teak")


def lay(p,name,spawn,layout,fittings,walks,*,anchors=None,frame=(),hide=()):
    floor=layout-footprints(fittings)-set(hide)
    p.dry.fill(False)
    for x,y in floor:p.dry[y,x]=True
    p.fixed=~p.dry
    p.hard=coords(p.fixed)
    p.data["name"]="陌生人之家·"+name
    p.art["field_framing"]={"zoom":1.65}
    p.art["camera_bounds"]=[n*16 for n in frame]
    start(p,spawn,anchors)
    blocked=(p.reserved|p.arrivals)-floor
    if blocked:raise ValueError((p.id,"sealed in",sorted(blocked)))
    # The original rooms have indoor encounters. Keep that classification
    # in all three presentations and exempt the stair and threshold cells.
    p.step=p.encounters=p.dry.copy()
    check=p.dry.copy()
    for x,y in p.ports:
        p.step[y,x]=check[y,x]=False
    islands,total=ndimage.label(check)
    if total!=1:raise ValueError((p.id,"island",np.bincount(islands.ravel()),sorted(coords((islands>0)&(islands!=islands[spawn[1],spawn[0]])))[:10]))
    ph=p.data["physics"]
    ph["collision"]=p.fixed.astype(int).tolist()
    ph["grass"]=p.step.astype(int).tolist()
    p.indoor=True
    trails(p,*walks)


def sconce(d,x,y,lit=True):
    d.polygon([(x-5,y-2),(x,y-14),(x+5,y-2),(x,y+4)],fill=RIM,outline=BEAM)
    d.line((x,y-3,x,y+2),fill=THREAD,width=2)
    d.rectangle((x-4,y-4,x+4,y-2),fill=THREAD,outline=BEAM)
    d.rectangle((x-2,y-9,x+2,y-5),fill="#eadcb3",outline=RIM)
    if lit:
        d.polygon([(x,y-15),(x+2,y-11),(x,y-9),(x-2,y-11)],fill=GOLD)
        d.point((x,y-11),fill=MOON)


def rose(d,u,v,r=16):
    for w,c in [(r+2,BEAM),(r,THREAD),(r-1,RIM),(r-3,BLUE),(r-5,SKY)]:
        d.ellipse((u-w,v-w,u+w,v+w),fill=c)
    for x,y in [(0,1),(1,1),(1,0),(-1,1)]:
        s=r-3 if x*y==0 else round((r-3)*.7)
        d.line((u-x*s,v-y*s,u+x*s,v+y*s),fill=RIM,width=2)
    d.ellipse((u-6,v-6,u+6,v+6),fill="#243254",outline=THREAD)
    d.ellipse((u-4,v-4,u+3,v+4),fill=MOON)
    d.ellipse((u-1,v-4,u+4,v+1),fill="#243254")


def portal(d,x,y,opened):
    u=x*16+8;v=(y+1)*16
    for pad,c in [(14,BEAM),(12,WOOD),(10,THREAD),(9,BEAM),(8,"#171329" if opened else RIM)]:
        d.rounded_rectangle((u-pad,v-17-pad,u+pad,v),pad//2,fill=c)
        d.rectangle((u-pad,v-12,u+pad,v),fill=c)
    if opened:
        d.rectangle((u-8,v-4,u+8,v-1),fill=THREAD)
        for j in (-9,-5):d.line((u-4,v+j,u,v+j-3,u+4,v+j),fill=MOON,width=2)
    else:
        d.rectangle((u-6,v-21,u+6,v-2),outline=BEAM)
        d.line((u-11,v-7,u+11,v-16),fill=BEAM,width=6)
        d.line((u-11,v-7,u+11,v-16),fill="#9a624f",width=3)
        for a,b in [(-9,-8),(9,-15)]:d.point((u+a,v+b),fill=MOON)
    for s in (-1,1):sconce(d,u+s*20,v-7,opened)


def newel(d,x,y):
    u=x*16+8;v=y*16+11
    d.rectangle((u-5,v-15,u+5,v+2),fill=RIM,outline=BEAM)
    d.line((u-3,v-10,u-3,v),fill=WOOD,width=3)
    for h in (-13,0):
        d.rectangle((u-7,v+h-2,u+7,v+h+1),fill=WOOD,outline=BEAM)
        d.line((u-5,v+h-1,u+5,v+h-1),fill=THREAD)
    d.ellipse((u-4,v-23,u+4,v-15),fill=WOOD,outline=BEAM)
    d.line((u-2,v-20,u,v-21),fill=GOLD,width=2)


def balcony(d,l,r,y):
    a=l*16;b=(r+1)*16-1;v=y*16
    d.rectangle((a,v-4,b,v+15),fill=BEAM,outline=NIGHT)
    d.rectangle((a,v-4,b,v+11),fill=RIM)
    for t in range(a+7,b-5,8):
        d.line((t,v-3,t,v+11),fill=BEAM,width=3)
        d.line((t-1,v-2,t-1,v+9),fill=WOOD)
        d.ellipse((t-2,v,t+2,v+4),fill=THREAD,outline=BEAM)
    d.rectangle((a-1,v-7,b+1,v-3),fill=WOOD,outline=BEAM)
    d.line((a,v-6,b,v-6),fill=THREAD)
    newel(d,l,y)
    if r>l:newel(d,r,y)


def marquetry(d,region):
    a,b,c,z=region
    for x in (a*16+5,(c+1)*16-5):
        d.line((x,b*16+4,x,(z+1)*16-5),fill=RIM,width=3)
        d.line((x,b*16+4,x,(z+1)*16-5),fill=THREAD)
    for y in (b*16+4,(z+1)*16-5):
        d.line((a*16+4,y,(c+1)*16-6,y),fill=RIM,width=3)
        d.line((a*16+4,y,(c+1)*16-6,y),fill=THREAD)
        for x in (a*16+5,(c+1)*16-5):
            d.polygon([(x-4,y),(x,y+4),(x+4,y),(x,y-4)],fill=THREAD,outline=BEAM)


def lace(d,u,v):
    for x,y in ((28,0),(24,8),(17,17),(8,25),(0,30)):
        d.line((u,v,u+x,v+y),fill="#997f86")
    for r in (9,18,24):
        d.line((u+r,v,u+r-4,v+r//3,u+round(.58*r),v+round(.6*r),u+r//4,v+r-3,u,v+r),fill="#b0a7a3")


def moonlight(pic,box,source=()):
    # A single cast for the whole room keeps movable furniture, the
    # floor and the back wall in the same lighting.
    y,x=np.indices((pic.height,pic.width))
    grade=np.zeros_like(x,float)+.32
    for a,b,r,g in source:
        grade-=g*np.maximum(0,1-((x-a*16)**2+(y-b*16)**2)/(16*r)**2)**2
    light=Image.new("RGBA",pic.size,"#1a173a")
    mask=Image.fromarray((255*np.clip(grade,0.,.51)).astype("uint8"))
    pic.paste(light,(0,0),mask)



def organ(d,x,y):
    u=x*16;v=y*16
    d.rectangle((u+1,v-17,u+46,v+13),fill=RIM,outline=NIGHT,width=2)
    for i in range(7):
        a=u+6+i*6
        t=v-30+abs(i-3)*4
        d.rectangle((a-2,t,a+2,v-5),fill=THREAD,outline=BEAM)
        d.line((a-1,t+1,a-1,v-9),fill=MOON)
        d.line((a-1,v-8,a+1,v-8),fill=RIM)
    for j in range(2):
        wood(d,u+2,v-4+j*8,u+45,v+6+j*8)
        d.rectangle((u+4,v-3+j*8,u+43,v+2+j*8),fill=MOON)
        for i in range(12):
            a=u+6+i*3
            d.line((a,v-3+j*8,a,v+2+j*8),fill=RIM)
            if i%7 not in (2,6):d.line((a,v-3+j*8,a,v-1+j*8),fill=NIGHT,width=2)


def marble(d,x,y):
    u=x*16;v=y*16
    d.rectangle((u,v-16,u+47,v+15),fill="#967975",outline=BEAM)
    for i in (1,36):
        for j in range(-11,11,6):
            d.rectangle((u+i,v+j,u+i+10,v+j+5),fill="#b49686",outline=RIM)
    d.rectangle((u+12,v-11,u+36,v+15),fill=NIGHT,outline=BEAM)
    for i in range(4):
        a=u+15+i*6
        d.polygon([(a-3,v+11),(a,v-2+i%2*5),(a+3,v+12)],fill="#d65842")
        d.ellipse((a-1,v+7,a+1,v+11),fill=GOLD)
    for j in (-16,14):
        d.rectangle((u-2,v+j-3,u+49,v+j+2),fill="#b29078",outline=BEAM)
        d.line((u,v+j-1,u+46,v+j-1),fill=THREAD)
    clock(d,u+23,v-25)


def rug_stair(d,stage):
    for h in range(7):
        t=19*16+h*6
        d.rectangle((17*16-2,t,20*16+2,t+5),fill=WOOD,outline=BEAM)
        d.rectangle((17*16+5,t,20*16-5,t+4),fill="#963d5b",outline=RIM)
        d.line((17*16+5,t,20*16-5,t),fill="#d87d72")
        for x in (17*16+4,20*16-4):d.line((x,t,x,t+4),fill=THREAD)
    for x in (16,20):
        a=x*16+8
        d.line((a,18*16+5,a,22*16-4),fill=BEAM,width=8)
        d.line((a-1,18*16+5,a-1,22*16-4),fill=THREAD,width=3)
        for y in (19,21):newel(d,x,y)
    if stage<2:
        for h in (3,9):
            d.line((17*16-1,19*16+h,20*16+2,19*16+h),fill=BEAM,width=4)
            d.line((17*16-2,19*16+h,20*16+1,19*16+h),fill="#f0cc82",width=2)
            for j in range(17*16-1,20*16,7):
                d.ellipse((j-1,19*16+h-2,j+4,19*16+h+2),fill=BEAM,outline=THREAD)
        d.rectangle((18*16+3,19*16+2,18*16+13,19*16+12),fill="#ac6549",outline=BEAM)
        d.point((18*16+8,19*16+6),fill=MOON)


def phases(d,stage):
    u=18*16+8
    v=24*16+13
    for a in (-1,1):
        for j in (22,25,28):
            x=u+a*29;y=j*16+7
            d.line((x,y-12,x,y+12),fill="#aa5a65")
            d.polygon([(x,y-6),(x+3,y),(x,y+6),(x-3,y)],outline=THREAD)
    d.ellipse((u-19,v-19,u+19,v+19),outline="#ad6262",width=2)
    for a in (-1,1):
        d.line((u,v+a*36,u,v+a*19),fill=THREAD)
        d.polygon([(u,v+a*33),(u-4,v+a*28),(u,v+a*23),(u+4,v+a*28)],outline=THREAD)
        for b in (-1,1):d.ellipse((u+15*a-1,v+15*b-1,u+15*a+1,v+15*b+1),fill=THREAD)
    d.ellipse((u-13,v-13,u+13,v+13),fill=BLUE,outline=THREAD)
    d.ellipse((u-9,v-9,u+9,v+9),fill=MOON if stage==2 else GOLD)
    if stage<2:
        if stage==0:d.ellipse((u-6,v-10,u+10,v+5),fill=BLUE)
        else:d.rectangle((u+1,v-10,u+10,v+10),fill=BLUE)
    else:
        d.point((u,v-6),fill=THREAD)
        for x,y in ((3,4),(-4,-3),(-3,2)):d.ellipse((u+x,v+y,u+x+2,v+y+1),fill="#d3b999")


def scuffs(p,d,late):
    # The first visit uses the low aisle. After the shelves move the
    # drag marks climb past the label, then cross under the far window.
    route=([(4,14),(4,11),(12,11),(12,9),(18,9),(18,7),(26,7),(26,12),(29,12),(29,15)] if late else
           [(4,14),(4,13),(13,13),(13,11),(26,11),(26,13),(29,13),(29,15)])
    for (x,y),(a,b) in zip(route,route[1:]):
        dx,dy=int(np.sign(a-x)),int(np.sign(b-y))
        for t in range(16*(abs(x-a)+abs(y-b))):
            u,v=x*16+8+t*dx,y*16+8+t*dy
            if not p.dry[v//16,u//16]:raise ValueError((p.id,"scratch in wall",u,v))
            for off in (-3,3):
                s=speckle(u+off,v-off)
                if s%15<4:continue
                i=u+off*dy;j=v+off*dx
                d.point((i,j),fill="#dec290" if late else "#785749")
                if s%6>1:d.point((i+dy,j+dx),fill="#b39880" if late else "#bd926c")
    for x,y in route[1:-1]:
        u=x*16+8;v=y*16+8
        d.ellipse((u-3,v-3,u+3,v+3),outline="#c1a17a" if late else "#825a45")
    for x in (4,29):
        u=x*16+8
        sconce(d,u,110,x==29)
        if late and x==29:sconce(d,u-13,110,True)


def easel_view(d,x,y,width,bridge=False):
    d.rectangle((x,y,x+width-1,y+14),fill="#46567e" if not bridge else MOON,outline=BEAM)
    if bridge:
        for u in (x+6,x+width-7):
            d.line((u,y+3,u,y+12),fill=RIM,width=2)
        d.line((x+2,y+10,x+width-3,y+10),fill=BLUE)
        d.arc((x+6,y-4,x+width-7,y+7),0,180,fill=WOOD)
    else:
        u=x+width//2
        d.ellipse((u-5,y+2,u+4,y+11),fill=MOON)
        d.ellipse((u-1,y+1,u+5,y+8),fill="#46567e")
        for i in range(3,width-3,7):d.point((x+i,y+2+i%9),fill=GOLD)
        d.line((x+4,y+12,x+width-5,y+12),fill=SKY)


def room_clue(d,n):
    from .hearthpieces import papers
    from .workbench import lamp,easel
    if n==513:easel_view(d,67,36,26,True)
    elif n==569:
        for x in (108,131):
            d.ellipse((x-7,47,x+7,53),fill=NURSERY[2],outline=BEAM)
            d.ellipse((x-5,47,x+5,51),fill=MOON,outline=THREAD)
            for a in (x+7,x+9):d.line((a,46,a,53),fill=BEAM)
        d.line((120,42,120,52),fill=MOON,width=3)
        d.line((120,41,120,39),fill=BEAM)
        d.line((120,38,122,36,120,34,121,31),fill="#aba3a8")
    elif n==570:
        d.rectangle((99,132,140,147),fill=MOON,outline=RIM)
        for x,y,w in ((105,136,9),(115,142,11),(124,139,4),(129,135,7)):
            d.rectangle((x,y,x+w,y+2),fill=RIM)
        d.line((104,143,109,143,112,140,116,140,116,135,127,135),fill="#b95648")
        lamp(d,144,150)
    elif n==571:
        papers(d,120,51,RIM,True)
        d.line((132,53,136,47),fill=RIM,width=2)
        lamp(d,88,127)
        for x in (147,156):d.line((x,128,x,139),fill=THREAD,width=2)
    else:
        easel_view(d,99,36,42)
        easel_view(d,163,84,42,True)
        easel(d,72,135)
        for i,c in enumerate((GOLD,SKY,"#ca5054",MOON)):
            d.ellipse((155+i*7,160,160+i*7,164),fill=c,outline=BEAM)
        d.line((173,162,182,153),fill=WOOD,width=2)
        d.line((181,155,184,151),fill=SKY,width=2)
        # Frame the shallow alcove that contains the loose item.
        for x in (159,221):d.rectangle((x,2,x+3,34),fill=RIM,outline=BEAM)
        d.rectangle((158,1,225,9),fill=RIM,outline=BEAM)
        d.line((161,8,223,8),fill=THREAD)
        d.rectangle((166,11,216,24),fill=BLUE,outline=RIM)
        for x in range(169,215,9):d.line((x,12,x,23),fill=THREAD)
        d.line((167,18,215,18),fill=THREAD)


def wing(picture,p,n,group,rails,locks):
    d=trim_room(picture,1,14,35,30,HALL,windows=((3,2),(14,2),(21,2),(32,2)),void=NIGHT)
    u=18*16+8
    d.rounded_rectangle((u-44,136,u+44,203),29,fill=RIM,outline=BEAM,width=2)
    d.rounded_rectangle((u-39,140,u+39,211),29,fill=HALL[0],outline=THREAD)
    rose(d,u,166,22)
    for x in (4,31):marquetry(d,(x,23,x+1,28))
    for x in (6,23):carpet(d,(x,23,x+7,28),HALL,1 if x==6 else 2)
    carpet(d,(16,21,20,30),HALL,1)
    phases(d,n)
    carpet(d,(14,15,22,17),NURSERY,1)
    for x in (1,33):
        for i in range(9):
            y=18*16+8*i
            d.rectangle((x*16,y,x*16+47,y+7),fill=RIM,outline=BEAM)
            d.line((x*16+3,y+2,x*16+44,y+2),fill=WOOD,width=2)
            for a in (x*16,x*16+44):
                d.line((a,y,a,y+7),fill=THREAD,width=3)
    # The mezzanine sits above a continuous panelled fascia.
    upper=picture.crop((16,14*16,36*16,20*16))
    upper=Image.blend(upper,Image.new(upper.mode,upper.size,"#9c7f89"),.23)
    picture.paste(upper,(16,14*16))
    for a in (7,28):
        for i in range(5):
            v=20*16-4+i*5
            d.rectangle((a*16,v,a*16+31,v+4),fill=RIM,outline=BEAM)
            d.line((a*16+2,v+1,a*16+30,v+1),fill=THREAD)
    for l,r in rails:balcony(d,l,r,20)
    for x in (6,30):
        if (x,20) in p.ports:
            u=x*16
            d.rounded_rectangle((u-4,305,u+19,336),5,fill=WOOD,outline=BEAM,width=2)
            d.rounded_rectangle((u-1,310,u+16,332),4,fill=NIGHT,outline=BEAM)
            stair(d,x,20,x==30)
            sconce(d,u+7,20*16-2,True)
        else:
            newel(d,x,20)
    for x in (13,23):
        if n==1:
            d.rectangle((x*16-1,20*16-7,x*16+16,21*16+2),fill=NIGHT,outline=THREAD)
            doormat(d,x,20,1,NURSERY)
            sconce(d,x*16-7,20*16,True)
            sconce(d,x*16+22,20*16,True)
    rug_stair(d,n)
    for x,y in [(11,13),(25,13),(18,12)]:portal(d,x,y,n==2)
    for x in (8,28):
        for y in (22,25,28):
            d.ellipse((x*16,y*16+12,x*16+9,y*16+15),fill="#865b56")
    for x in (2,34,14,22):
        d.line((x*16+8,475,x*16+8,481),fill=RIM,width=2)
    furnish(d,HALL,group)
    marble(d,6,14)
    organ(d,28,14)
    # Everything on these slides occupies its actual colliding square.
    for a,b,c in locks:
        d.line((a*16-4,b*16+16,(a+c)*16+3,b*16+16),fill=BEAM,width=2)
        d.line((a*16-4,b*16+17,(a+c)*16+3,b*16+17),fill=THREAD)
    for x in (15,21):sconce(d,x*16+7,30*16+5)
    lace(d,17,195)
    lace(d,4*16+1,22*16)
    doormat(d,17,31,3,HALL)
    moonlight(picture,(1,13,35,30),[(7,15,5,.27),(18,13,6,.28),(18,30,5,.22),
         (6,20,3,.29 if n<2 else .04),(30,20,3,.28 if n>0 else .04),
         (13,20,4,.20 if n==1 else .04),(23,20,4,.20 if n==1 else .04)])


@each([],[462,511,514])
def hall(p):
    n=[462,511,514].index(int(p.id.split("_")[-1]))
    back=cells(1,14,35,30)|cells(17,31,19,31)
    if n==2:back|={(11,13),(25,13),(18,12)}|cells(16,13,20,13)
    rails=[(4,5),(9,12),(14,16),(20,22),(24,27),(31,32)]
    closed=set()
    for a,b in rails:closed|=cells(a,20,b,20)
    for x in (16,20):closed|=cells(x,19,x,21)
    if n<2:closed|=cells(17,19,19,19)
    if n!=1:closed|={(13,20),(23,20)}
    closed|={(6,20)} if n==2 else set()
    if not n:closed.add((30,20))
    if n!=1:rails=[(4,5),(9,16),(20,27),(31,32)]
    for x in (6,30):closed|={(x,19),(x,21)}
    if n==1:
        # Doors face the upper balcony. The lower side is the back
        # of a bookcase so it cannot take a player upstairs from below.
        closed|={(13,21),(23,21)}
    closed|=cells(6,14,8,14)|cells(28,14,30,14)
    fittings=[("leaf",1,14),("books",2,14,3),("books",32,14,3),("leaf",35,14),
        ("work",14,14,2),("tea",21,14,2),("tea",9,26,3),("tea",25,26,3),
        ("sofa",8,24,4),("sofa",25,28,4),("leaf",12,28),("leaf",24,24),
        ("books",1,30,4),("books",32,30,4),("work",15,29,1),("leaf",21,29),
        ("leaf",6,21),("leaf",30,21)]
    if n==1:fittings.extend([("chest",12,21,2),("chest",23,21,2)])
    if n==0:fittings.extend([("leaf",30,20),("tea",28,19,2),("leaf",30,19)])
    if n==2:fittings.extend([("books",6,20,2),("leaf",6,19)])
    slides=[
        [(2,24,2),(10,18,4),(23,18,4),(26,24,4)],
        [(1,23,3),(8,18,4),(25,18,3),(9,28,3)],
        [(1,23,3),(33,23,3),(8,16,2),(26,16,2)]
    ][n]
    for x,y,w in slides:fittings.append(("books",x,y,w))
    ways=[
        [(17,30),(18,22),(24,26),(32,24),(34,17),(27,16),(13,16),(7,20)],
        [(29,20),(34,17),(23,19),(13,19),(7,20),(7,26),(17,30)],
        [(29,20),(29,23),(18,27),(17,30),(18,22),(18,13),(11,14),(25,14)]
    ][n]
    lay(p,["旧门厅","东西回廊","月光楼梯"][n],(18,27),back,fittings,[ways],
        frame=(0,8,37,32),hide=closed)
    p.art["field_framing"].update(zoom=1.38,views=[[18,15,8,4,47],[18,28,8,4,-20]])
    messages=["西侧的楼梯口挂着一盏亮灯。钟摆下面刻着两道往东的箭头。","原来靠墙的书柜挪到了楼梯口。二楼回廊边，藏着两道小门。","大厅正中的锁链开了。月光正落在最高处那扇门上。"]
    exhibit(p,15,29,messages[n])
    exhibit(p,7,14,"壁炉上方的钟停在午夜前一分钟。摇椅已经空了，炉火却还亮着。")
    exhibit(p,29,14,"管风琴里传来低沉的风声。琴键上落满了灰，只有最右边的一枚干干净净。")
    if n:
        x=21 if n==1 else 18
        guests(p,"u2_badge_6","us_b2_lunar",[(x,16,9,"left" if n==1 else "up","透明的女孩",
            "你又回到这里了。看看回廊边上那两间屋子吧。再去一次西边的地下室，别走错楼梯了……" if n==1 else
            "我找不到那片羽毛了。你能帮我看看月亮窗下面的房间吗？")])
        p.data["street_visits"][-1]["person"]["apparition"]=True
    p.depth.append(lambda pic:wing(pic,p,n,fittings,rails,slides))



def cellar_wall(d,x,y,w):
    a=x*16;v=y*16
    r=a+w*16-1
    d.rectangle((a,v-3,r,v+15),fill=BEAM,outline=NIGHT)
    for j in range(3):
        for i in range(-1,2*w):
            u=a+i*8+(j%2)*4
            if u+7<a or u>r:continue
            left=max(u,a);right=min(u+7,r)
            d.rectangle((left,v+5*j,right,v+5*j+4),fill="#655466",outline=SHADE)
            d.line((left+1,v+5*j+1,right-1,v+5*j+1),fill="#9b807f")
    d.rectangle((a,v-5,r,v+1),fill="#94808a",outline=SHADE)
    d.line((a+1,v-4,r-1,v-4),fill="#d2b4a0")
    for x in range(a+15,r-3,16):d.line((x,v-4,x,v),fill=SHADE)


def crate(d,x,y):
    u=x*16+1;v=y*16-3
    d.rectangle((u,v+4,u+14,v+18),fill="#805448",outline=BEAM)
    d.rectangle((u,v,u+14,v+14),fill=WOOD,outline=BEAM)
    for i in (2,12):d.line((u+2,v+i,u+12,v+14-i),fill="#d2945f",width=2)
    d.rectangle((u+1,v+1,u+13,v+13),outline=THREAD)
    for i in (2,12):d.point((u+i,v+2),fill=BEAM)


def keg(d,x,y):
    u=x*16+8;v=y*16-1
    d.rounded_rectangle((u-7,v-1,u+7,v+15),5,fill=WOOD,outline=BEAM)
    d.ellipse((u-7,v-3,u+7,v+5),fill=THREAD,outline=BEAM)
    for j in (6,10):d.line((u-6,v+j,u,v+j+1,u+6,v+j),fill=BEAM,width=2)
    for i in (-3,0,3):d.line((u+i,v-1,u+i,v+3),fill=RIM)


@each([],[510,512])
def basement(p):
    late=p.id.endswith("512")
    # Both stairwells take a side step into the dry landing, facing the
    # same way as in the upstairs hall. The crates switch the central
    # path from the short lower gallery to the long upper gallery.
    floor=cells(1,7,30,13)|cells(1,14,5,15)|cells(26,14,30,15)
    walls=[(6,9,4),(6,10,4),(12,8,5),(14,12,3),(21,9,5),(21,10,2),(24,10,2)]
    piles=([(3,7,3),(8,12,2),(8,13,2),(10,7,2),(10,8,2),(15,10,2),
            (17,10,4),(17,11,2),(22,11,1),(24,11,1),(25,13,1),(27,13,1),(28,8,2)]
            if late else
            [(3,7,2),(8,7,1),(8,8,1),(10,11,3),(10,12,3),(15,13,2),
             (17,7,1),(17,8,1),(20,7,1),(20,8,1),(20,9,1),(20,10,1),
             (23,13,2),(26,7,3),(27,12,1)])
    block=cells(1,14,1,15)|cells(30,14,30,15)
    for x,y,w in walls+piles:block|=cells(x,y,x+w-1,y)
    for x in [3,28]:block|={(x,14)}
    pos=[(4,8),(6,7),(11,10),(12,12),(26,8),(28,12)] if late else [
          (18,10),(18,9),(19,10),(13,12),(19,11),(18,12)]
    lay(p,"东窖" if late else "西窖",(4,12),floor,[],
        [[(2,15),(4,11),(10,10),(13,10),(16,9),(19,12),(26,11),(29,15)]],
        frame=(0,4,32,18),anchors=pos,hide=block)
    p.art["field_framing"]["zoom"]=1.57
    exhibit(p,15,8,"木箱上贴着旧货签，『孩子的房间，二楼朝北』。两条油漆线都指着东侧的楼梯。" if late else
            "这批蜡烛应该放在回廊南侧，两扇向下开的门旁。沿地上的滑痕就能找到出口。")
    def paint(pic):
        d=trim_room(pic,1,7,30,13,CELLAR,windows=[(12,3),(24,2)],void=NIGHT)
        for a in [2,26]:
            for y in (14,15):
                for x in range(a,a+4):
                    pic.paste(surface("plank",speckle(x,y)%8),(x*16,y*16))
            d.line((a*16,256,(a+4)*16-1,256),fill=WOOD,width=3)
        scuffs(p,d,late)
        for x,y,w in walls:cellar_wall(d,x,y,w)
        for x,y,w in piles:
            for i in range(w):(keg if (x+y)%3==0 else crate)(d,x+i,y)
        for x in (3,28):
            newel(d,x,14)
            stair(d,x,15,x==3)
        for x in (3,9,19,26):sconce(d,x*16+8,110,x!=19 or late)
        for x,y in [(5,10),(10,9),(13,9),(18,12),(26,10)]:
            if not p.dry[y,x]:continue
            for j in [5,9]:
                d.line((x*16+2,y*16+j,x*16+9,y*16+j),fill="#b08466")
                d.point((x*16+12,y*16+j),fill=THREAD)
        lace(d,16,84)
        lace(d,21*16,10*16)
        d.rectangle((242,130,252,139),fill=MOON,outline=BEAM)
        d.line((245,133,250,133),fill=RIM)
        d.line((245,136,248,136),fill=RIM)
        moonlight(pic,None,[(4,9,5,.28),(13,9,5,.18),(23,10,6,.24),(29,15,4,.27)])
    p.depth.append(paint)


ROOMS={
    513:("月亮窗",NURSERY,
        [("books",1,3,3),("bed",11,3),("work",4,3,2),("leaf",13,3),("tea",3,7,2),
         ("sofa",2,5,3),("chest",11,7,3),("leaf",12,10),("leaf",2,11)],
        (4,3,"画纸上是一座有两座高塔的大桥。白色的羽毛悬在半空，背面用铅笔写着『醒来』。")),
    569:("餐厅",HALL,
        [("chest",1,3,4),("tea",6,3,3),("stove",11,3,2),("leaf",13,3),
         ("sofa",2,7,3),("sofa",10,7,3),("leaf",11,11),("tea",6,9,3)],
        (7,3,"餐桌上多摆了一副碗筷，蜡烛刚刚熄灭。楼下的木箱又在响了。")),
    570:("藏书室",CELLAR,
        [("books",1,3,4),("books",6,3,3),("books",10,3,4),
         ("books",2,6,3),("books",10,6,3),("work",6,9,3),("sofa",2,10,3),("leaf",12,10)],
        (7,9,"调查笔记里夹着一幅地下室平面图。第二道楼梯通向二楼。")),
    571:("客房",NURSERY,
        [("bed",2,3),("bed",11,3),("tea",6,3,3),("books",5,8,1),("chest",9,8,1),
         ("leaf",1,7),("leaf",13,7),("sofa",2,11,3),("sofa",10,11,3)],
        (7,3,"留宿登记簿上的最后一页写着，『隔壁房间的孩子，昨夜又没睡着』。")),
    572:("画室",HALL,
        [("gallery",2,3,3),("chart",6,3,3),("leaf",13,4),("gallery",10,6,3),
         ("work",3,8,3),("tea",9,10,3),("leaf",2,11)],
        (7,3,"墙上挂着月亮的草图。画框后面掉出了一张小纸条，『我把那片羽毛放在中间的房间了』。"))
}


@each([],list(ROOMS))
def bedrooms(p):
    n=int(p.id.split("_")[-1])
    name,palette,group,(x,y,note)=ROOMS[n]
    room=cells(1,3,13,12)|cells(6,13,8,13)
    if n==572:room|=cells(10,2,13,2)
    anchors=[(7,7),(5,6),(9,6),(7,5) if n==513 else (4,9),(10,9),(7,10)]
    if n==572:anchors[3]=(4,10)
    lay(p,name,(7,11),room,group,[[(6,12),(7,10),(5,5),(9,5),(10,8),(9,11),(8,12)]],
        anchors=anchors,frame=(0,0,15,15))
    p.art["field_framing"]={"zoom":1.55,"views":[[7,10,7,4,22,1.44]]}
    exhibit(p,x,y,note)
    def chamber(pic):
        d=trim_room(pic,1,3,13,12,palette,windows=[(6,3)] if n==513 else [(2,2),(10,2)],void=NIGHT)
        if n==572:
            d.rectangle((158,0,226,50),fill=palette[1],outline=NIGHT)
            d.rectangle((160,4,223,32),fill=palette[0],outline=palette[1])
            for u in range(160,224,8):d.line((u,7,u,29),fill=palette[3])
            for i in range(10,14):pic.paste(surface("teak",speckle(i,2)%8),(16*i,32))
        carpet(d,(4,5,10,10),palette,1 if n!=513 else 2)
        marquetry(d,(1,3,13,12))
        if n==513:
            rose(d,120,27,20)
            # The light under the window directs the eye to the actual
            # conversational square. The feather itself is never cloned.
            shade=Image.new("RGBA",pic.size)
            ray=ImageDraw.Draw(shade)
            ray.polygon([(102,47),(138,47),(157,132),(83,132)],fill=(160,191,255,41))
            for i in (-9,9):ray.line((120+i,55,120+2*i,123),fill=(254,246,255,57),width=2)
            pic.paste(shade,(0,0),shade)
        furnish(d,palette,group)
        room_clue(d,n)
        for i in (1,13):sconce(d,i*16+8,45,n!=570)
        doormat(d,6,13,3,palette)
        if n in (569,570,571):lace(d,17,19)
        moonlight(pic,None,[(7,5,5,.26),(7,11,5,.13)])
    p.depth.append(chamber)
