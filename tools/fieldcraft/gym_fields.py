"""Galar challenge fields. Each pitch retains its battle and rescue marks.

Both editions use one collision footprint. Keep the tournament stage visible
with the thumb controls in place and the trainers clear of the audience.
"""
import math
from PIL import Image,ImageDraw
from .plan import Plan,cells
from .towns import TOWNS
from .habitation import carpet,doormat,leaf,wood,PALE,WOOD,GOLD,INK
from .shops import JADE,PEARL,DENIM,PLUM,RUBY,BAMBOO,COIN
from .arena_halls import CLUB,emblem,patch,stage
from .turnstiles import (EDGE,STEEL_BLUE,LIT,metal,chevrons,gallery,aisle,
                         sightboard,signal)
from .tiles import surface,speckle
from .ravines import effect

TINT={1:JADE,2:DENIM,3:RUBY,4:COIN,-4:PLUM,5:PEARL,6:BAMBOO,-6:JADE,7:PLUM,8:DENIM}


def gym(n,part):
    return ("galar_turffield_" if n==1 else f"galar_gym_{n}_")+part


def base(n,part,data):
    mid=gym(n,part)
    data.update(style="gym",biome="interior")
    p=Plan(mid,data,"wall","pavers","iron")
    p.indoor=True
    p.data["hoenn_art"].pop("prop_cycles",None)
    p.data["hoenn_art"].pop("seats",None)
    p.data["hoenn_art"]["field_framing"]={"zoom":1.62}
    return p


def canvas(p,n,paint):
    if n in (4,6):
        alt=Image.new("RGB",(p.w*16,p.h*16),EDGE)
        paint(alt,-n)
        key=p.data["hoenn_art"]["scene"][0][:-4]+"_shield.png"
        p.sheets[key]=alt
    p.feature(lambda im:paint(im,n))


def skin(im,kind,box):
    l,t,r,b=box
    for y in range(t,b+1):
        for x in range(l,r+1):
            im.paste(surface(kind,speckle(x,y,71)%8),(x*16,y*16))


def pennant(d,x,y,n):
    u=x*16+8;v=y*16+13
    rim,shade,c,thread,tip=CLUB[n]
    d.line((u-12,v-34,u+12,v-34),EDGE,4)
    d.line((u-12,v-34,u+12,v-34),GOLD,2)
    for w,h,k in ((11,0,rim),(9,3,tip),(8,4,shade)):
        d.polygon([(u-w,v-32),(u+w,v-32),(u+w,v-8-h),(u,v-h),(u-w,v-8-h)],k)
    emblem(d,u,v-21,n)
    d.line((u-6,v-11,u+6,v-11),c)


def bulb(d,x,y,n):
    u=x*16+8;v=y*16+8
    rim,shade,c,thread,a=CLUB[n]
    d.rectangle((u-6,v-6,u+6,v+6),rim,EDGE)
    d.ellipse((u-4,v-5,u+4,v+3),a,EDGE)
    d.line((u-2,v-3,u+2,v-3),thread,2)


def bollard(d,x,y,n):
    u=x*16+8;v=y*16+14
    rim,shade,c,thread,a=CLUB[n]
    metal(d,u-7,v-20,u+7,v,shade,rim)
    for j in (-17,-12,-7):d.line((u-5,v+j,u+4,v+j),thread if j==-17 else a,2)


def fans(d,n):
    # The aisle in front of the broadcast box is divided from the field.
    r,shade,c,thread,a=CLUB[n]
    d.rectangle((0,0,463,95),EDGE)
    for l,z in [(1,10),(18,27)]:gallery(d,(l,1,z,4),n)
    for i in range(11,18):bulb(d,i,4,n)
    sightboard(d,232,37,n)
    for x in (1,8,20,27):pennant(d,x,4,n)
    aisle(d,0,80,463,95,n)
    for x in [4,9,19,24]:
        for v in [10,11]:d.line((16*x,v,16*x+31,v),thread)


def canopy(d,n):
    ink,s,c,lit,a=CLUB[n]
    for x in (24,439):
        d.line((x,62,x,354),ink,3)
        for y in range(70,351,27):
            d.ellipse((x-6,y-6,x+6,y+6),s,ink)
            d.ellipse((x-4,y-5,x+4,y+3),a,ink)
            d.ellipse((x-2,y-4,x+2,y),lit)


def hoop(d,u,v,r,colors):
    for offset,k in colors:
        z=r-offset
        d.ellipse((u-z,v-z,u+z,v+z),outline=k,width=2)


def orbit(u,v,r,index,count=8,phase=0.):
    angle=math.tau*(index+phase)/count
    return u+round(math.cos(angle)*r),v+round(math.sin(angle)*r)


def turf(im,n,mat):
    d=ImageDraw.Draw(im)
    rim,shade,c,thread,a=CLUB[n]
    u,v=232,208
    l,t,r,b=mat
    left=l*16;top=t*16;right=(r+1)*16-1;bottom=(b+1)*16-1
    def frame(inset,radius,k,w=2):
        d.rounded_rectangle((left+inset,top+inset,right-inset,bottom-inset),radius,outline=k,width=w)
    if n==1:
        # A mown oval with the two opposing marks inside it.
        for h,k in [(10,rim),(13,thread),(21,"#9cdb8b")]:
            d.ellipse((left+h,top+h,right-h,bottom-h),outline=k,width=2)
        for x in (left+38,right-38):
            d.ellipse((x-8,v-34,x+8,v+34),outline=thread,width=2)
        d.line((u-120,v,u+120,v),thread,2)
        for i in range(5):
            for j in [-1,1]:
                x,y=orbit(u,v,64,i,10,.5)
                d.polygon([(x-5,v+j*(y-v)),(x,v+j*(y-v)-8),(x+5,v+j*(y-v)),(x,v+j*(y-v)+8)],"#71be70","#b3df91")
    elif n==2:
        frame(4,6,rim,3)
        frame(7,4,thread)
        for s in (-1,1):
            for i in range(3):
                x=u+s*(94+i*18)
                d.line((x,top+10,x,bottom-10),shade,2)
                for y in (top+22,bottom-22):d.line((x-5,y,x+5,y),shade,3)
            for radius in (63,69,77):
                d.arc((u-radius,v-radius,u+radius,v+radius),15 if s==1 else 195,165 if s==1 else 345,thread,width=2)
    elif n==3:
        # Sprint oval. The staggered starting lines lead to the fire gate.
        for h,k in [(1,rim),(4,thread),(11,thread),(19,thread),(27,thread),(32,rim)]:
            frame(h,103-h,k,1 if h in (11,19) else 2)
        for s in (-1,1):
            for j in range(4):
                x=u+s*(31+5*j);y=(top+5+7*j) if s<0 else (bottom-33+7*j)
                d.line((x,y,x,y+8),thread,2)
            for j in (-1,1):
                x=u+s*100;y=v+j*28
                d.line((x-s*5,y-6,x,y,x-s*5,y+6),thread,3)
    elif n==4:
        frame(3,1,rim,4)
        for s in (-1,1):
            for i in (59,44):
                x=u+s*i
                d.rectangle((x-11,v-26,x+11,v+26),outline=thread if i==59 else rim,width=2)
        for h,k in [(0,shade),(1,a),(2,shade),(3,rim)]:
            d.rounded_rectangle((u-125+7*h,v-96+7*h,u+125-7*h,v+96-7*h),12-h,outline=k,width=3)
        for x in [u-104,u+104]:
            for y in [v-75,v+75]:d.ellipse((x-6,y-6,x+6,y+6),thread,rim)
    elif n==-4:
        frame(1,16,rim)
        hoop(d,u,v,97,[(0,shade),(6,a),(14,rim)])
        for i in range(12):
            x,y=orbit(u,v,79,i,12)
            d.polygon([orbit(u,v,r,i+q,12) for r,q in ((78,-.28),(95,0),(78,.28),(69,0))],shade,a)
            d.ellipse((x-3,y-3,x+3,y+3),rim,thread)
    elif n==5:
        # Stage petals and footlights sit below the trainers, outside
        # the centre disk where the questions are asked.
        frame(3,33,rim,5)
        for h in range(6):
            x,y=orbit(u,v,53,h,6)
            d.ellipse((x-38,y-33,x+38,y+33),outline=shade,width=5)
            d.ellipse((x-37,y-32,x+37,y+32),outline=thread,width=2)
        for x in range(left+30,right-28,16):
            for y in (top+11,bottom-11):d.ellipse((x-3,y-3,x+3,y+3),a,rim)
        for x in [left+24,right-24]:
            for i in (-1,1):
                y=v+i*25
                d.polygon([(x-5,y),(x,y-12),(x+5,y),(x,y+12)],shade,thread)
    elif abs(n)==6:
        frame(2,2,rim)
        count=8 if n>0 else 6
        for r0,k in [(97,shade),(94,thread),(82,shade)]:
            d.polygon([orbit(u,v,r0,i,count,.5) for i in range(count)],outline=k,width=3)
        for i in range(count):
            x,y=orbit(u,v,67,i,count,.5)
            if n<0:
                x2,y2=orbit(u,v,41,i,count,.5)
                d.line((x,y,x2,y2),thread,3)
            d.polygon([orbit(x,y,8,j,count,.5) for j in range(count)],outline=thread,width=2)
        for x in [l+2,r-2]:
            for y in [9,13,17]:emblem(d,x*16+8,y*16+8,n)
    elif n==7:
        # Painted levels on a road. Two cable runs follow the outer wall.
        for side in [-1,1]:
            edge=left if side<0 else right
            for i in range(22):
                x=edge-side*(i*5+7)
                h=speckle(i,4,99)%21+3
                d.line((x,v-h,x,v+h),a if i%2 else c,3)
            for i in (0,8):
                x=edge-side*(i+12)
                d.line((x,top,x,v-52,x-32*side,v-37,x-32*side,v+41,x,v+70,x,bottom-4),EDGE,2)
            x=u+side*62
            for y in (top+37,bottom-37):emblem(d,x,y,n)
            for y in range(top+4,bottom-19,21):
                x=u+side*97
                d.rectangle((x-1,y,x+1,y+12),thread)
    else:
        frame(4,20,rim,4)
        frame(11,16,c)
        for h,k in [(0,a),(6,rim),(12,thread)]:
            d.polygon([(u-133+h,v),(u,v-98+h),(u+133-h,v),(u,v+98-h)],outline=k,width=2)
        for s in [-1,1]:
            x=u+s*68
            d.line((x-9,v+22,x+9,v,x-9,v-22),thread,3)
    hoop(d,u,v,41,[(0,thread),(4,rim),(7,thread)])
    patch(d,14,13,n)


def stream(d,l,t,r,b,n):
    """Recess the edges of the water course and show the lane ropes."""
    d.rectangle((l,t,r,b),"#498ab1",INK)
    for y in range(t+5,b-4,9):
        for x in range(l+5,r-8,12):
            h=speckle(x,y,3)
            ux=x+h%5
            if h%3:d.line((ux,y,ux+4,y,ux+6,y-2),"#8fcfdd",2)
    for i in (l+4,r-4):
        for y in range(t+6,b-4,7):d.ellipse((i-2,y-2,i+2,y+2),PALE if y%2 else "#f16f4e",INK)


def lawn(d,l,t,r,b):
    for u in range(l,r,32):d.rectangle((u,t,min(u+31,r),b),("#58a471","#67b17d")[(u//32)%2])
    for v in range(t+4,b-4,5):
        for u in range(l+3,r-9,9):
            h=speckle(u,v,55)
            if h%4:continue
            d.line((u,v,u+3,v),"#458e62")
            d.point((u+4,v-1),"#9bcf75")


def ridge(d,l,t,r,b,n):
    """Irregular horizontal strata and veins on the two gym cliff faces."""
    if n>0:
        edge,low,base,high,cap,vein=("#563a3d","#7b5144","#a7734e","#bf8c56","#efd084","#f5c966")
    else:
        edge,low,base,high,cap,vein=("#354768","#526e9b","#6d9bbf","#9dcce1","#d6eff9","#e8fbff")
    d.rectangle((l,t,r,b),low,edge)
    if b-t<12 or r-l<12:return
    y=t+1
    while y<b:
        z=speckle(l,y,n+10)
        end=min(y+10+z%13,b)
        if end>=b-6:end=b
        x=l+1
        while x<r:
            seed=speckle(x,y,n+12)
            u=min(r,x+15+seed%18)
            if r-u<7:u=r
            if end-y>7 and u-x>6:
                h=(end-y)//3
                i=x+(u-x)//2
                k=2+seed%3
                d.polygon([(x,y+k),(x+3,y+1),(u-4,y),(u-2,y+3),(u-1,end-4),
                           (u-6,end-1),(x+2,end-2)],base,edge)
                d.polygon([(x+2,y+k),(x+4,y+1),(u-5,y+1),
                           (u-4,y+h),(i,y+h+seed%3),(x+2,y+h)],high)
                d.line((x+2,y+3,x+4,y+1,i+2,y+1),cap)
                if h>=4:
                    d.line((u-3,y+h+1,u-3,end-5,u-6,end-3),low,2)
                if seed%5==1 and u-x>=14:
                    d.line((i-4,y+3,i,y+h,i-1,end-5,i+3,end-3),vein,2)
                elif seed%3:
                    d.line((x+2,end-4,i-1,end-4,i+2,end-6),low)
            x=u
        y=end
    d.line((l+1,t+1,r-1,t+1),cap)
    d.line((l+1,b-1,r-1,b-1),edge)


def marquee(d,n):
    # Spikemuth has a street audience and sound equipment instead of a
    # power spot, an announcer's booth or a bank of tournament seats.
    d.rectangle((0,0,463,95),EDGE)
    d.rectangle((12,12,451,84),"#472f50",INK)
    d.rectangle((145,12,318,70),"#261f35",INK)
    for u in range(24,449,32):
        d.rectangle((u-4,16,u+4,72),STEEL_BLUE,INK)
        d.line((u-2,16,u-2,70),"#947398")
        d.line((u,36,u+32,17),"#947398",2)
        for y in [23,62]:d.ellipse((u-4,y-4,u+4,y+4),"#ef8699",INK)
    for i in range(3):
        d.line((184+i*48-15,32,184+i*48,56,184+i*48+15,32),"#ff8cb6",4)
    for x in (1,5,21,25):stage(d,x,5,3,"amp")
    stage(d,13,4,3,"mixer")
    stage(d,10,5,1,"mic")
    stage(d,18,5,1,"mic")
    for i in range(7):bulb(d,i+11,5,n)


# Locker, waiting lanes, and competition surface. The outside stands are
# physical stops, so a player always encounters a matching visible barrier.
PLANS={
    1:(4,6,24,20,"meadow"),2:(5,7,23,19,"quay"),
    3:(4,6,24,19,"brick"),4:(5,6,23,20,"teak"),
    5:(5,7,23,20,"rose"),6:(4,7,24,20,"sandstone"),
    7:(3,6,25,21,"slate"),8:(4,6,24,20,"basalt")}
ALTERNATE={-4:"slate",-6:"frost"}
BAYS={1:(7,21),2:(8,20),3:(6,22),4:(9,19),5:(7,21),6:(8,20),7:(5,23),8:(7,21)}


def wait_area(d,n,l,r,y):
    theme=TINT[n]
    for x in [l-1,r+1]:
        for row in range(y,26):bollard(d,x,row,n)
    for lo,hi in [(0,l-2),(r+2,28)]:
        if n==1:
            for i in range(lo,hi+1):
                for row in [y+1,24]:leaf(d,i,row,1 if i%2 else 0)
        elif n==2:stream(d,lo*16,y*16,(hi+1)*16-1,415,n)
        elif n==7:
            for row in (y+1,25):stage(d,lo,row,hi-lo+1,"amp")
        elif abs(n)==6:ridge(d,lo*16,y*16,(hi+1)*16-1,415,n)
        else:gallery(d,(lo,y,hi,25),n,-1 if lo==0 else 1)
    carpet(d,(12,y,16,25),theme,1)
    doormat(d,14,26,1,theme)


def paint_pitch(im,n):
    i=abs(n)
    l,t,r,b,kind=PLANS[i]
    k,j=BAYS[i]
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,463,431),EDGE)
    skin(im,"pavers" if n!=7 else "slate",(k,b+1,j,25))
    wait_area(d,n,k,j,b+1)
    for x,z,side in [(0,l-1,-1),(r+1,28,1)]:
        a=x*16;end=z*16+15
        if n==1:
            skin(im,"plank",(x,6,z,b))
            for row in range(7,b,2):
                for col in range(x,z+1):leaf(d,col,row,(row+col)%3)
            aisle(d,a+2,96,a+11,b*16+15,n,1)
        elif n==2:stream(d,a,96,end,b*16+15,n)
        elif abs(n)==6:ridge(d,a,96,end,b*16+15,n)
        elif n==7:
            skin(im,"slate",(x,6,z,b))
            for row in (7,10,13,16,19):
                stage(d,x,row,z-x+1,"amp")
                for col in range(x,z+1):bulb(d,col,row+1,n)
        elif n==5:
            skin(im,"teak",(x,6,z,b))
            for row in range(7,b,3):
                for col in (x+1,z-1):pennant(d,col,row,n)
        else:
            gallery(d,(x,6,z,b),n,side)
            if n==8:
                for row in (8,14,19):
                    pennant(d,x+2,row,n)
    if t==7:
        aisle(d,l*16,96,r*16+15,111,n)
    if i in (3,4,5,8):canopy(d,n)
    if n==7:marquee(d,n)
    else:fans(d,n)
    if i==1:lawn(d,l*16,t*16,r*16+15,b*16+15)
    else:skin(im,ALTERNATE.get(n,kind),(l,t,r,b))
    u,v=232,208
    if n==2:
        for x in (l*16+24,r*16-8):
            for y in range(t*16+18,b*16,20):
                d.line((x-5,y,x-1,y+3,x+4,y-2),CLUB[n][1],2)
    if n==3:
        for side in (-1,1):
            for i in range(5):
                x=u+side*(74+i*10)
                y=150+6*(i%2)
                for v in [y,416-y]:
                    d.polygon([(x-5,v),(x,v-8),(x+5,v),(x,v+8)],"#cc6044",GOLD)
    if n==-4:
        for j in (-1,1):
            for x in (8,20):patch(d,x,13+4*j,n)
    if n==8:
        for x in [110,354]:
            for y in [143,268]:
                for r0,k0 in [(18,"#6a73a3"),(12,"#7a83ae"),(6,"#5a6296")]:
                    d.polygon([(x-r0,y),(x,y-r0),(x+r0,y),(x,y+r0)],k0)
    turf(im,n,(l,t,r,b))
    # A display is mounted to the left of the tunnel. Its position stays
    # unobstructed even during the three-person emergencies.
    signal(d,k+2,b+2,TINT[n])
    if n==7:
        stage(d,j-3,b+2,2,"mixer")
    else:
        for x in [j-2,j-1]:leaf(d,x,b+2,abs(n)%3)


def block(p,box):
    l,t,r,b=box
    p.hard.update(cells(l,t,r,b))


def ground(n,data):
    p=base(n,"pitch",data)
    p.data["hoenn_art"]["field_framing"]={"zoom":1.54,"views":[[14,16,9,7,33]]}
    l,t,r,b,_=PLANS[n]
    k,j=BAYS[n]
    p.square("pavers",(l,t,r,b),(k,b+1,j,25),(14,26,14,26))
    p.actors.add((14,11))
    p.points((14,12),(14,25),(k+2,b+3))
    p.exits[p.warps[0]["to"]["map"]]=(p.spawn,"up")
    block(p,(k+2,b+2,k+2,b+2))
    block(p,(j-(3 if n==7 else 2),b+2,j-(2 if n==7 else 1),b+2))
    p.notice(k+2,b+2,"比赛信息")
    p.objects[-1].update(reading=True,match_card=n)
    canvas(p,n,paint_pitch)
    return p


for i in range(1,9):
    TOWNS[gym(i,"pitch")]=lambda data,n=i:ground(n,data)
