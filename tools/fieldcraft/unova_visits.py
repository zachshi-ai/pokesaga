"""Walkable event interiors used by both chapters of the Unova story.

A one-off activity does not add an edge to the overland warp graph.
The player can leave a visit without changing their outdoor coordinates.
"""
import math
from .event_halls import Room, NAVY, BLUE, GOLD, IVORY, MINT, rug, gold_post
from .domestic import INDIGO, PINE, BERRY, GRAPE, SPICE, ICE
from .railway import local_train
from .tiles import speckle

STEEL=("#f1e5c8","#243450","#395577","#7ddfcc","quay")
CEDAR=("#fffbc9","#5b3b34","#755542","#cfe888","plank")


class Stop(Room):
    def __init__(self, era, zone, w, h, spawn, floor="quay"):
        super().__init__("unova_%s_zone_%d"%(era,zone),w,h,spawn,era,surface_name=floor)

    def guest(self,name,x,y,gfx,face="down",role="visitor"):
        row=dict(name=name,at=self.coord(x,y),facing=face,role=role)
        row["unova_gfx" if isinstance(gfx,int) else "unova_actor"]=gfx
        self.actors.append(row)


def station(era):
    # The local stock has the same 10-cell wheelbase as the outbound platforms.
    r=Stop(era,76,43,14,(21,12))
    r.block(1,2,41,4)
    d=r.d
    d.rectangle((0,0,r.width-1,95),fill=NAVY)
    for y,color in [(5,BLUE),(18,"#637f9a"),(20,BLUE),(26,"#121d32"),(84,"#162333"),(92,"#8d9c99")]:
        d.line((0,y,r.width,y),fill=color,width=2)
    for i in range(2,42,4):
        x=i*16
        d.rounded_rectangle((x-17,9,x+17,15),2,fill=BLUE)
        d.line((x-15,11,x+15,11),fill=MINT,width=2)
    for i,k in enumerate((6,16,26,36)):
        local_train(d,k,6,i)
        r.doors.append([k,6])
    for y in (97,99,110,204):
        d.line((16,y,r.width-17,y),fill=GOLD if y!=110 else NAVY,width=2)
    for x in range(17,r.width-16,6):
        d.rectangle((x,103,x+2,105),fill=IVORY)
    for x in (1,11,21,31,41):
        r.plant(x,7,x%3)
        if x in (1,41):r.plant(x,12)
    for x in (4,13,27,36):
        r.bench(x,10,3,INDIGO if x<20 else BERRY)
        r.plant(x-1,10)
    r.mat(21)
    r.guest("检票员",19,8,68,"right","ticket")
    r.guest("乘客",10,9,73,"left")
    r.guest("乘客",32,10,15,"up")
    r.guest("乘客",33,9,44,"down")
    r.save("platform",1.5)


def carriage(era):
    r=Stop(era,75,23,12,(11,10))
    d=r.d
    r.walls(STEEL)
    for u in range(24,340,40):
        d.rounded_rectangle((u-6,6,u+26,24),3,fill=BLUE,outline="#cadce2")
        d.rectangle((u-3,8,u+23,21),fill="#23394d")
        d.line((u+7,19,u+15,10),fill="#536682",width=2)
        d.line((u+2,19,u+8,13),fill="#536682")
        d.line((u-6,28,u+25,28),fill=MINT,width=2)
        for v in (u+1,u+19):
            d.line((v,25,v,30),fill=GOLD)
            d.ellipse((v-2,30,v+2,34),outline=IVORY)
    rug(r,(85,52,282,134),STEEL)
    d.line((90,93,277,93),fill="#cde3df",width=2)
    for size,col in [(23,"#cde3df"),(20,STEEL[2]),(9,"#cde3df"),(6,STEEL[1])]:
        d.ellipse((184-size,93-size,184+size,93+size),fill=col)
    for x in (1,18):
        for y in (3,9):r.bench(x,y,4,INDIGO if x==1 else BERRY)
    for x in (1,21):
        for y in (5,7):gold_post(r,x,y)
    r.guest("对手",11,3,76,"down","opponent")
    r.guest("列车员",19,6,68,"left","ticket")
    r.guest("观众",2,6,22,"right")
    r.doors=[[11,7]]
    r.mat(11,PINE)
    r.save("carriage",1.5)


def crown(d,x,y,r,tone):
    # Bevelled clusters instead of repeated leaf-square stamps.
    for k in range(6):
        t=math.pi*k/3
        v=y+round(math.sin(t)*r*.56)
        u=x+round(math.cos(t)*r*.56)
        for j,col in enumerate(tone):
            a=r//2+1-j
            d.ellipse((u-a,v-a-j,u+a,v+a-j),fill=col)
        d.line((u-2,v-3,u,v-5,u+2,v-5),fill="#b0d277")
    d.ellipse((x-r//2,y-r//2-3,x+r//2,y+r//2-3),fill=tone[-1])


def partition(r,x,y,w,wood):
    r.block(x,y,w)
    d=r.d
    l=x*16;t=y*16
    h=l+w*16-1
    d.rounded_rectangle((l,t-3,h,t+14),3,fill="#423632" if wood else NAVY)
    if wood:
        d.rectangle((l+2,t+3,h-2,t+11),fill="#946347")
        for u in range(l+3,h-4,7):
            d.line((u,t+8,u+2,t+9),fill="#d39c5a")
        for k in range(w):
            u=(x+k)*16+8
            crown(d,u,t,8,("#264b42","#377655","#74ac61"))
            if speckle(x+k,y)%3==0:
                d.ellipse((u-3,t-5,u+3,t+1),fill="#fff6b4",outline="#c7283a")
    else:
        d.rectangle((l+2,t,h-2,t+10),fill=STEEL[2],outline="#668aa3")
        d.line((l+4,t+2,h-4,t+2),fill=MINT,width=2)
        for u in range(l+7,h-2,16):
            d.line((u,t+6,u+2,t+10),fill=GOLD,width=2)


def grove_border(r):
    d=r.d;w=r.width;h=r.height
    d.rectangle((0,0,w-1,31),fill="#443531")
    for i in range(0,w,6):
        d.line((i,2,i+1,24,i+3,30),fill="#855540",width=4)
        d.line((i,5,i,18),fill="#be864d")
    def bark(x,sign):
        for yy in range(36,h-13):
            t=round(3*math.cos(yy*.05)+math.cos(yy*.11))
            if yy%69>37:continue
            width=10+max(0,yy%69-30)
            for i in range(width):
                p=x+sign*(i+t)
                d.point((p,yy),fill=("#493332","#765044","#9b6452","#e0a55c","#7f4e3e")[i//2%5])
    for x,s in ((1,1),(w-2,-1)):
        bark(x,s)
        for y in range(6,h,21):
            r0=9+speckle(x,y)%5
            if y%69 in range(16,42):continue
            crown(d,x+speckle(y,x)%6*s,y,r0,("#1b3d33","#265645","#498250"))
    for x in range(-4,w+11,13):
        crown(d,x,6+speckle(x,4)%12,11+speckle(x,17)%6,("#2c4a38","#34755b","#58a364"))
    for x in range(10,w,13):
        crown(d,x,h-1-speckle(x,h)%5,8+speckle(h,x)%6,("#163d3a","#285745","#468452"))


def portal(r,x,slot,wood):
    if not wood:
        r.portal(x,slot,STEEL)
        return
    r.doors.append(r.coord(x,2))
    a=x*16+8;d=r.d
    for j,col in enumerate(("#403232","#996544","#da9657","#aa683d","#272534")):
        d.chord((a-18+j,2+j,a+18-j,42),180,360,fill=col)
        d.rectangle((a-18+j,21,a+18-j,31),fill=col)
    for i in range(slot):
        u=a-4*(slot-1)+8*i
        d.ellipse((u-2,11,u+2,15),fill=IVORY)
    for i in (1,4,8):
        d.line((a-11,29+i,a+11,29+i),fill="#dbb376",width=2)


def stone_court(r):
    """The original four push sequences are in a practice court to
    the left. The guard can be reached even before a partner knows HM04.
    """
    from .strength import normalize
    w,h=r.data["size"]
    holes=[[0]*w for _ in range(h)]
    pits=[]
    for x,y in [(3,4),(8,4),(3,9),(8,9)]:
        cells=[[x+i,y+j] for j in (0,1) for i in (0,1)]
        for i,j in cells:
            assert not r.solid[j,i]
            holes[j][i]=1
        pits.append(cells)
    r.mechanics.update(hole=holes,strength_pits=pits)
    normalize({"physics":r.mechanics,"objects":r.data["objects"],"id":r.mid})
    d=r.d
    rug(r,(27,47,183,191),CEDAR)
    for i,j in ((3,4),(8,4),(3,9),(8,9)):
        x=i*16+16;y=j*16+16
        d.rounded_rectangle((x-20,y-20,x+19,y+19),5,fill="#513836",outline=GOLD,width=2)
    for x,y,length in [(2,2,3),(8,2,3),(2,13,4),(8,13,3)]:
        partition(r,x,y,length,True)
    for y in (3,5,10,12):
        partition(r,12,y,1,True)
    for y in (4,6,11):r.plant(12,y,2)
    for i in range(7):
        y=61+16*i
        for x in (26,186):
            d.line((x,y,x+2,y-2,x+4,y),fill=IVORY,width=2)


def challenge(wood,index,zone):
    w,h=(19,15) if index in (1,4) else (23,17)
    mid=w//2
    if zone==485:w,mid=27,19
    r=Stop("b2",zone,w,h,(mid,h-2),"plank" if wood else "quay")
    d=r.d
    if wood:grove_border(r)
    else:r.walls(STEEL)
    theme=CEDAR if wood else STEEL
    if zone in (485,487):
        kind="boulder" if zone==485 else "cut"
        assert [obj["kind"] for obj in r.data["objects"]]==[kind]*4
        r.more.update(trail_object=kind)
        if zone==485:stone_court(r)
    if index==0:
        rug(r,(mid*16-10,39,mid*16+26,(h-2)*16+12),theme)
        portal(r,mid,1,wood)
        for x in (2,w-7):
            for y in (5,12):partition(r,x,y,5,wood)
            r.bench(x+1,8,3,PINE if wood else INDIGO)
        for x in (8,14):
            for y in (4,11):
                if wood:r.plant(x,y)
                else:gold_post(r,x,y)
        r.guest("领路员",mid+2,7,155 if wood else 76,"left","host")
        r.guest("探险者",4,9,48,"right")
        kind="lobby"
    elif index in (1,3):
        # A short way back around every barrier and three clear thresholds.
        for i,x in enumerate((3,mid,w-4)):portal(r,x,i+1,wood)
        fences=([(3,5,5),(11,5,5),(1,9,4),(7,9,5),(14,9,4)] if index==1 else
                [(1,5,4),(7,5,3),(13,5,3),(18,5,4),(5,9,5),(13,9,5),(1,12,6),(16,12,6)])
        if zone==487:
            # The four young trees shorten a loop but never lock a door.
            # A whole trunk fits in the gap even with the leaves in front.
            fences=[(1,4,2),(4,4,5),(10,4,1),(13,5,3),(18,5,4),(1,10,2),
                    (4,10,5),(10,10,2),(13,9,5),(16,12,6)]
            for y in (4,10):
                for x in (3,9):
                    a=x*16+8;b=y*16+8
                    d.ellipse((a-8,b-6,a+7,b+6),fill="#735037",outline="#573934")
                    d.arc((a-7,b-5,a+6,b+5),10,160,fill="#d1a85a",width=2)
                    for yy in (b-11,b+10):
                        d.line((a-3,yy+1,a,yy-1,a+3,yy+1),fill=IVORY,width=2)
        for x,y,length in fences:partition(r,x,y,length,wood)
        for x,y in ((2,7),(w-3,h-3),(mid,4)):r.plant(x,y,2 if wood else 1)
        r.guest("登高客",mid+1,h-4,67,"left","climber")
        kind="upper" if index==1 else "lower"
    else:
        champion=index==4
        y=7 if champion else 8
        u=mid*16+8;v=y*16+5
        rug(r,(u-79,v-53,u+79,v+53),PINE if wood else STEEL)
        for i in range(8):
            t=math.pi*i/4
            a=u+round(37*math.cos(t));b=v+round(37*math.sin(t))
            d.polygon(((a-3,b),(a,b-4),(a+3,b),(a,b+4)),fill=IVORY)
        for e,col in [(26,IVORY),(23,theme[2]),(20,GOLD),(17,theme[2])]:
            d.ellipse((u-e,v-e,u+e,v+e),fill=col)
        if wood:
            d.polygon(((u-10,v+9),(u-7,v-4),(u+10,v-11),(u+5,v+7)),fill="#a5cf74")
            d.line((u-10,v+8,u+6,v-7),fill=IVORY,width=2)
        else:
            for i in range(3):
                a=u-8+i*6
                d.rectangle((a,v-6-i*3,a+3,v+8),fill=MINT)
        for x in ((w-4,) if zone==485 else (2,w-4)):
            for k in (4,h-4):
                if wood:partition(r,x,k,2,True)
                else:gold_post(r,x,k)
        r.guest("区域首领" if champion else "守门训练家",mid,y-3,155 if wood else 76,"down","opponent")
        if champion:
            r.guest("裁判",2,y,68,"right","judge")
            r.guest("裁判",w-3,y,68,"left","judge")
        r.doors=[[mid,y+2]]
        kind="head" if champion else "guard"
    for obj in r.data["objects"]:
        x,y=obj["at"]
        assert not r.solid[y,x] and [x,y] not in r.doors and all(g["at"]!=[x,y] for g in r.actors)
    r.mat(mid,PINE if wood else INDIGO)
    r.save(kind,1.6 if wood and w==19 else 1.5)


def services():
    for era in ("bw","b2"):
        station(era)
        carriage(era)
    for wood,order in [(True,[480,482,485,487,492]),(False,[481,483,484,486,493])]:
        for i,z in enumerate(order):challenge(wood,i,z)

def footlight(d,x,y,col=IVORY):
    d.rectangle((x-4,y-3,x+4,y+4),fill=NAVY)
    d.rectangle((x-3,y-2,x+3,y+2),fill=col,outline=GOLD)
    d.line((x-2,y-1,x+2,y-1),fill="#ffffff")


def auditorium(era):
    # The same 480 x 320 scene is used full-frame during the performance.
    r=Stop(era,78,30,20,(14,15),"teak")
    d=r.d
    red,mid,pale=("#711d3e","#ba3850","#fd6967") if era=="bw" else ("#522250","#913b68","#e16e81")
    d.rectangle((0,0,479,152),fill="#16162f")
    for i in range(105):
        u,v=speckle(i,2)%480,24+speckle(i,4)%86
        d.point((u,v),fill="#77769c")
        if i%3==0:d.line((u-1,v,u+1,v),fill=IVORY)
    for u in (110,212,268,370):
        d.polygon([(u-4,22),(u+4,22),((u-230)*.7+276,138),((u-230)*.7+180,138)],fill="#303055")
        d.polygon([(u,24),(u+3,24),((u-230)*.7+252,138),((u-230)*.7+193,138)],fill="#424268")
    for a,t in ((6,NAVY),(5,GOLD),(3,mid),(2,red)):
        d.rounded_rectangle((19-a,105-a,460+a,176+a),24,fill=t)
    d.rounded_rectangle((19,104,460,159),21,fill="#c78866",outline="#ffcea2",width=2)
    for y in range(110,156,5):
        d.line((32,y,447,y),fill="#b9735a")
    for u in (128,240,352):
        for k,col in ((52,"#dfae74"),(47,"#f2cb80"),(42,"#ffe9ab")):
            d.ellipse((u-k,131-k//4,u+k,131+k//4),fill=col)
    for u in range(48,440,16):footlight(d,u,167)
    for left in (True,False):
        def dx(u):return u if left else 479-u
        for i in range(6):
            a=i*15
            d.polygon([(dx(a),8),(dx(a+18),8),(dx(a//3+15),86),(dx(a*3//4+21),145),
                       (dx(a*3//4+10),151),(dx(a*3//4),145),(dx(a//3),86)],fill=mid,outline=red)
            d.line((dx(a+6),14,dx(a//3+4),86,dx(a*3//4+7),143),fill=pale,width=3)
        for k,col in enumerate((red,GOLD,IVORY,GOLD,red)):
            d.line((dx(0),85+k,dx(42),79+k),fill=col,width=2)
        for k in range(3):
            u=dx(43)
            v=50+k*21
            d.rounded_rectangle((u-9,v-9,u+9,v+9),4,fill=NAVY,outline="#8b5c6c")
            d.ellipse((u-6,v-6,u+6,v+6),fill=IVORY,outline=GOLD,width=2)
    for u in range(0,480,60):
        d.pieslice((u-10,-23,u+70,35),0,180,fill=red,outline=GOLD,width=2)
        d.arc((u-7,-24,u+67,29),0,180,fill=pale,width=4)
    d.rectangle((0,0,479,9),fill=mid)
    r.block(0,2,30,5)
    for x in (0,26):r.block(x,7,4,4)
    for y in (12,15,17):
        for x in (2,8,17,23):
            r.bench(x,y,5,BERRY if era=="bw" else GRAPE)
    rug(r,(211,178,268,311),GRAPE if era=="b2" else BERRY)
    for y in range(162,186,5):
        d.rectangle((210,y,269,y+4),fill=mid,outline=red)
        d.line((211,y,268,y),fill=GOLD)
    for i,x in enumerate((3,5,10,11,18,21,25,27)):
        r.guest("观众",x,13 if i%3==0 else 16,[73,14,55,22,48,44,19,67][i],"up")
    r.guest("音乐剧团长",5,9,44,"right")
    r.mat(14,GRAPE)
    r.save("musical",1)


def hall(era):
    r=Stop(era,145,30,20,(14,14),"promenade")
    d=r.d
    tint=INDIGO if era=="bw" else GRAPE
    deep,lite=tint[1],tint[2]
    for v in range(18):
        col=[NAVY,deep,lite,"#d6ac74"][min(3,v//5)]
        d.rectangle((0,v*4,479,v*4+3),fill=col)
    for x in range(19,467,33):
        d.line((x,2,x,50),fill=IVORY,width=3)
        d.line((x+3,2,x+3,50),fill=GOLD,width=3)
    for z,base in enumerate((46,51,57,62)):
        d.line((0,base,479,base),fill=[IVORY,GOLD,IVORY,deep][z],width=4)
    for a in range(32):
        u=a*15+6
        d.polygon(((u,18),(u-4,26),(u,34),(u+4,26)),fill=IVORY if a%2 else GOLD)
    rug(r,(47,68,432,200),tint)
    for x in (3,26):
        for y in (13,17):r.plant(x,y,1)
    for x in (1,28):
        for y in (5,9,13,17):
            gold_post(r,x,y)
            a=x*16+8;b=y*16
            d.ellipse((a-5,b-18,a+5,b-9),outline="#ec9c41",fill=IVORY,width=2)
    for i in range(6):
        u=90+60*i
        for y in (113,168):
            for radius,col in ((26,deep),(24,GOLD),(22,tint[3]),(19,lite)):
                d.ellipse((u-radius,y-radius//3,u+radius,y+radius//3),fill=col)
    for radius,col in ((38,NAVY),(35,GOLD),(32,deep),(29,lite),(26,deep)):
        d.ellipse((239-radius,31-radius,239+radius,31+radius),fill=col)
    d.polygon(((218,22),(230,33),(239,15),(248,33),(260,22),(255,43),(223,43)),fill=GOLD,outline=IVORY,width=2)
    d.line((225,47,253,47),fill=GOLD,width=5)
    for u,v in ((218,20),(260,20),(239,13)):
        d.ellipse((u-3,v-3,u+3,v+3),fill=IVORY,outline=GOLD)
    for y in range(201,219,6):
        d.rectangle((45,y,434,y+5),fill="#e5b871",outline="#a06951")
        d.line((46,y,433,y),fill=IVORY,width=2)
    rug(r,(170,216,309,310),tint)
    r.block(1,2,28,2)
    for x in (1,26):
        for y in (13,17):r.plant(x+1,y)
    r.guest("阿戴克" if era=="bw" else "艾莉丝",17,14,"alder" if era=="bw" else "iris","left")
    r.save("hall",1)


def celebrations():
    for era in ("bw","b2"):
        auditorium(era)
        hall(era)
