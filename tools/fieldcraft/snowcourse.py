"""Snowpoint ice school. Survey complete glides between stopping points.
An ice square seen only in the middle of a glide is not a place to turn.
"""
from PIL import Image,ImageDraw
from .tiles import speckle
from .plan import adjacent,cells
from .interiors import hall,indoor
from .alpine import spruce
from .armatures import rim
from .gymnasia import trophies,sign_exit

NIGHT="#162641";STEEL="#33517a";SHELF="#6882a7";SHADE="#719cbe";ICE="#87cfee"
GLASS="#addef5";PEARL="#d7f1f6";SNOW="#fffff2";COLD="#5baada";PINE="#378c89"
TEAK="#ad6844";GINGER="#e39753";HONEY="#ffdc8c";TOFFEE="#71454a"
CHANNELS=(8,11,14,16)
DRIVES=((0,-1,1,2),(0,1,2,1),(-1,0,8,4),(1,0,4,8))


def measure(m,seal=None):
    ph=m["physics"]
    wall=ph["collision"];ice=ph["slide"];rail=ph["dirblock"]
    balls={tuple(n["at"])for n in m["npcs"] if n["platinum_gfx"].endswith("SNOWBALL")}
    trainers={tuple(n["at"])for n in m["npcs"]}-balls
    home=(11,28)
    queue=[home];seen={home};paint={home};launch=set();back={home:set()}
    for stand in queue:
        for dx,dy,mask,rev in DRIVES:
            x,y=stand
            while True:
                a,b=x+dx,y+dy
                if wall[b][a] or (a,b)in trainers or (a,b)==seal:break
                if rail[y][x]&rev or rail[b][a]&mask:break
                if (x,y)!=stand:launch.add((a,b))
                x,y=a,b;paint.add((x,y))
                if not ice[y][x]:break
            back.setdefault((x,y),set()).add(stand)
            if (x,y)not in seen:seen.add((x,y));queue.append((x,y))
    if seal:
        if seen&set(adjacent((11,3))):raise ValueError(("ice bypass",seal))
        return
    if balls-launch:raise ValueError(("cannot break",balls-launch))
    exits={home};queue=[home]
    for stop in queue:
        for pt in sorted(back[stop]-exits):
            exits.add(pt);queue.append(pt)
    if seen-exits:raise ValueError(("frozen in place",seen-exits))
    for pt in trainers:
        if not seen&set(adjacent(pt)):raise ValueError(("passing at speed",pt))
    return paint|trainers


def rink(_,m):
    ph=m["physics"];s=ph["dirblock"];ice=ph["slide"]
    # Rails along the dais and the raised centre path. The level
    # crossings through the snowballs are the four open seams.
    for y in (3,4):s[y][10]=4;s[y][12]=8
    for x in (10,12):s[4][x]|=1
    for y in (6,9,12,15):s[y][11]=12
    for x,y in ((5,4),(18,4),(3,5),(7,16)):ice[y][x]=0
    path=measure(m)
    for y,arr in enumerate(ph["collision"]):
        for x in range(len(arr)):
            if (x,y)not in path:
                arr[x]=1;ice[y][x]=0;s[y][x]=0
    if measure(m)!=path:raise ValueError("snowbank interrupts a run")
    for y in CHANNELS:measure(m,(11,y))
    ph["authored_counters"]=True
    m["frozen_floor"]=True


def flake(d,u,v,r):
    for dx,dy in ((r,0),(0,r),(r-2,r-2),(r-2,2-r)):
        d.line((u-dx,v-dy,u+dx,v+dy),fill=PEARL)
    d.ellipse((u-1,v-1,u+1,v+1),fill=SNOW)


def snowbank(d,x,y,bank):
    u=x*16;v=y*16
    # Connect snow caps along a shelf. Exposed outer corners have ice
    # facets instead of a white square at every missing skating cell.
    d.rounded_rectangle((u,v+2,u+15,v+15),4,fill=STEEL)
    d.rounded_rectangle((u+1,v+1,u+14,v+14),3,fill=SHADE)
    d.rounded_rectangle((u+1,v,u+14,v+10),3,fill=PEARL,outline=SNOW)
    if (x,y-1)in bank:d.rectangle((u+1,v,u+14,v+5),fill=PEARL)
    if (x,y+1)in bank:d.rectangle((u+1,v+6,u+14,v+17),fill=PEARL)
    else:
        d.line((u+4,v+10,u+11,v+10),fill=GLASS)
        for a in (u+4,u+9):d.line((a,v+9,a,v+12),fill=PEARL)
    for i in (-1,1):
        if (x+i,y)in bank:
            a=u+(0 if i<0 else 11)
            d.rectangle((a,v+2,a+4,v+9),fill=PEARL)
            if (x,y+1)in bank and(x+i,y+1)in bank:d.rectangle((a,v+9,a+4,v+17),fill=PEARL)
        else:
            a=u+(1 if i<0 else 14)
            d.line((a,v+5,a,v+11),fill=GLASS)
    for i in range(3):
        a=u+3+speckle(x,y,i)%8;b=v+3+speckle(y,x,i+23)%5
        d.line((a,b,a+2,b),fill=SNOW if i else GLASS)


def pillar(d,x,y):
    u=x*16+7;v=y*16+12
    for delta,h in ((-4,7),(4,8),(0,12)):
        a=u+delta
        d.polygon(((a,v-h),(a-3,v-h+4),(a-2,v),(a+2,v),(a+3,v-h+4)),fill=COLD,outline=STEEL)
        d.line((a-1,v-h+4,a,v-h+2,a,v-2),fill=SNOW)
        d.line((a+1,v-h+3,a+1,v-1),fill=GLASS)


def landing(d,footprint,top=False):
    for x,y in sorted(footprint):
        u=x*16;v=y*16
        d.rectangle((u,v,u+15,v+15),fill=GINGER if not top else "#d58e57")
        for i in (1,8):
            d.line((u,v+i,u+15,v+i),fill=TEAK)
            d.line((u,v+i+1,u+15,v+i+1),fill="#f9bd76")
            if (x+y+i)%3==0:d.line((u+7,v+i+2,u+7,v+i+6),fill=TEAK)
    for x,y in sorted(footprint):rim(d,x,y,footprint,TEAK,HONEY)
    if top:
        d.rounded_rectangle((167,50,200,76),7,fill=STEEL,outline=TOFFEE,width=2)
        d.rounded_rectangle((169,52,198,74),5,fill=PINE,outline=HONEY)
        flake(d,183,63,8)
    else:
        d.rectangle((173,404,194,460),fill=STEEL,outline=HONEY)
        for v in (409,422,435):d.line((178,v+5,184,v,190,v+5),fill=GLASS,width=2)


def stoppers(d,x,y,colour=GINGER):
    u=x*16;v=y*16
    d.rectangle((u,v,u+15,v+15),fill=colour,outline=TOFFEE)
    d.line((u+1,v+14,u+1,v+1,u+14,v+1),fill=HONEY)
    for i in (4,8,12):
        d.line((u+2,v+i,u+13,v+i),fill=TEAK)
        d.line((u+4,v+i+1,u+10,v+i+1),fill=HONEY)
    for a in (u+2,u+13):d.point((a,v+13),fill=TOFFEE)


def bumper(d,x,y,mask):
    u=x*16;v=y*16
    for n,(dx,dy)in enumerate(((0,1),(0,-1),(-1,0),(1,0))):
        if not mask&(1<<n):continue
        a=u+(1 if dx<0 else 14 if dx>0 else 0)
        b=v+(1 if dy<0 else 14 if dy>0 else 0)
        line=(a,b,a+abs(dy)*15,b+abs(dx)*15)
        d.line(line,fill=NIGHT,width=3)
        d.line(line,fill=STEEL)
        for k in (2,13):
            i=a+abs(dy)*k;j=b+abs(dx)*k
            d.rectangle((i-1,j-1,i+1,j+1),fill=SNOW,outline=SHELF)


def glasshouse(d):
    d.rectangle((5,11,362,471),fill=STEEL,outline=NIGHT,width=3)
    d.rectangle((11,17,356,467),fill=SHADE,outline=GLASS)
    for x in range(1,22):
        u=x*16
        d.rectangle((u,20,u+15,44),fill=STEEL,outline=NIGHT)
        if (x%4)==3:
            d.rectangle((u+1,21,u+14,43),fill=PINE)
            flake(d,u+7,31,5)
        else:
            d.rectangle((u+2,22,u+13,35),fill=COLD,outline=GLASS)
            d.line((u+3,28,u+9,22),fill=PEARL,width=2)
            d.line((u+3,33,u+12,24),fill=ICE)
            d.line((u+2,39,u+13,39),fill=PEARL)
    for u in (9,357):
        for v in range(49,457,16):
            d.rectangle((u,v,u+3,v+12),fill=GLASS,outline=STEEL)


def arena(pic,p):
    ph=p.data["physics"]
    pad={pt for pt in cells(1,3,21,28)if not ph["collision"][pt[1]][pt[0]]}
    bank=cells(1,3,21,28)-pad-{(9,27),(13,27)}
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width,pic.height),fill=NIGHT)
    glasshouse(d)
    d.rectangle((16,48,351,463),fill=ICE)
    for u in range(8,599,81):
        # Long continuous window reflections. Clip them to the ice field.
        for offset,width,c in ((0,7,"#9cd7ef"),(11,2,GLASS)):
            a=u+offset
            lo=max(49,(a-349)*2);hi=min(461,(a-18)*2)
            if lo<hi:d.line((a-lo//2,lo,a-hi//2,hi),fill=c,width=width)
    for x,y in sorted(pad):
        u=x*16;v=y*16
        if not ph["slide"][y][x]:
            stoppers(d,x,y)
        else:
            if speckle(x,y,15)%6==0:
                d.line((u+4,v+9,u+7,v+6),fill=PEARL,width=2)
                d.line((u+9,v+8,u+11,v+6),fill=GLASS)
            if x==11 and y in CHANNELS:
                for a in (u+2,u+13):
                    d.line((a,v+4,a,v+11),fill=COLD,width=2)
                    d.point((a,v+8),fill=SNOW)
    for x,y in sorted(bank):snowbank(d,x,y,bank)
    spare=bank.copy()
    for x,y in sorted(bank,key=lambda p:(p[1],p[0])):
        patch=cells(x,y,x+1,y+2)
        if patch<=spare:
            spruce(pic,x,y,x+y)
            spare-=patch
    for x,y in sorted(spare):
        if (x-1,y)not in bank and (x+1,y)not in bank and (x,y+1)not in bank:pillar(d,x,y)
    landing(d,cells(9,3,13,4),True)
    landing(d,cells(10,25,12,27)|cells(9,28,13,28))
    for x,y in sorted(pad):
        if ph["dirblock"][y][x]:bumper(d,x,y,ph["dirblock"][y][x])
    trophies(d,p,GLASS)
    sign_exit(d,11,28,PINE,2)


@hall("snowpoint_city_gym",survey=rink)
def session(p):
    indoor(p,box=(0,6,368,480))
    p.linking([(11,28),(10,28),(9,28),(10,28),(10,25),(11,25),(11,28),(13,28),(11,28)])
    p.depth.append(lambda pic:arena(pic,p))
