"""Matchday architecture: separate the teams from the spectator stands.

The players' aisle stays open from the south mat to the people on the field,
including when all the opening ceremony actors are present.
"""
import math
from PIL import Image,ImageDraw
from .arena_halls import CLUB,emblem,pennants,patch,booth,sound
from .galar_rooms import Room,interior
from .shops import JADE,PEARL,DENIM,COIN,PLUM,BAMBOO,RUBY
from .habitation import PALE,INK,GOLD,WOOD,clock,register,carpet,wood
from .island_halls import portal,AMBER,WINE,STEEL,ICE
from .railway import number
from .plan import cells
from .tiles import speckle
from .postwick_rooms import trophy_shelf
from .ravines import effect

STEEL_BLUE="#364461"
EDGE="#20293d"
LIT="#e4f2ef"
RED="#dd464f"
BLUE="#4285c4"


def aisle(d,l,t,r,b,team,axis=0):
    """Recessed barrier with lights facing the public side."""
    rim,shade,c,light,accent=CLUB[team]
    d.rectangle((l,t,r,b),EDGE)
    if not axis:
        d.rectangle((l+1,t+1,r-1,b-2),rim)
        d.line((l+2,t+1,r-2,t+1),light)
        d.line((l+2,b-4,r-2,b-4),c,2)
        for u in range(l+6,r-3,16):
            d.line((u,t+5,u+5,t+5),accent,2)
    else:
        d.rectangle((l+1,t+1,r-1,b-1),rim)
        d.line((l+2,t+2,l+2,b-2),light)
        d.line((r-3,t+1,r-3,b-2),c,2)
        for v in range(t+6,b-3,16):
            d.line((l+5,v,l+5,v+5),accent,2)


def fan(d,u,v,h,team):
    rim,shade,c,thread,accent=CLUB[team]
    d.rounded_rectangle((u-6,v-9,u+6,v+4),2,shade,EDGE)
    d.line((u-4,v-7,u+4,v-7),c)
    d.line((u-5,v+1,u+5,v+1),rim,2)
    if h%11<3:return
    cloth=(RED,BLUE,"#d29556",c,"#6fb68d",thread,shade,"#816aa3")[h//13%8]
    skin=("#fcd093","#df9c65","#fac497","#b5764e")[h//5%4]
    hair=("#4a3343","#ac6639","#63393a","#edbb63","#34435e")[h//7%5]
    d.rounded_rectangle((u-5,v-3,u+5,v+4),2,cloth,EDGE)
    d.ellipse((u-5,v-13,u+5,v-3),hair,EDGE)
    d.rectangle((u-3,v-8,u+3,v-4),skin)
    for x in (u-2,u+2):d.line((x,v-7,x,v-6),EDGE)
    if h%3==0:
        d.line((u-5,v-10,u+6,v-10),cloth,2)
        d.line((u+1,v-9,u+5,v-9),EDGE)
    elif h%3==1:
        d.line((u-4,v,u-6,v-4,u-6,v-8),skin,2)
    d.line((u-2,v+1,u+2,v+1),accent)


def gallery(d,box,n,side=0):
    l,t,r,b=box
    a,z=l*16,(r+1)*16-1
    top,bot=t*16,(b+1)*16-1
    d.rectangle((a-1,top-1,z+1,bot+1),STEEL_BLUE,EDGE)
    for y in range(t,b+1):
        v=y*16+9
        d.line((a+1,v+4,z-1,v+4),"#617196",2)
        for x in range(l,r+1):
            u=x*16+8
            opening=((x-l)%10==0 or x==r) if not side else (y-t)%7==5
            if opening:
                for j in (-6,-2,2):d.line((u-6,v+j,u+5,v+j),"#90a1af",2)
                continue
            fan(d,u,v,speckle(x,y,abs(n)*17+31),n)
    if not side:
        aisle(d,a,bot-8,z,bot,n)
    else:
        edge=z-7 if side<0 else a
        aisle(d,edge,top,edge+7,bot,n,1)


def bank(r,box,n,side=0):
    r.block(*box)
    r.paint(gallery,box,n,side)


def sightboard(d,u,v,n):
    rim,shade,c,thread,a=CLUB[n]
    for w,h,k in ((51,25,EDGE),(49,23,"#7a8ca3"),(47,21,rim),(45,19,EDGE)):
        d.rounded_rectangle((u-w,v-h,u+w,v+h),3,k)
    for side in (-1,1):
        for dx in range(5):
            for dy in range(2):
                x=u+side*(33+dx*4)
                d.rectangle((x-1,v-21+dy*3,x,v-20+dy*3),thread)
        x=u+side*24
        d.rectangle((x-16,v-11,x+16,v+11),RED if side<0 else BLUE,EDGE)
        d.line((x-14,v-9,x+14,v-9),thread)
        for i in range(3):
            d.ellipse((x-11+8*i,v-3,x-5+8*i,v+3),thread,EDGE)
    d.ellipse((u-12,v-12,u+12,v+12),shade,c)
    emblem(d,u,v,n)


def monitor(p,center,y,n,final=True):
    frames=[]
    for h in range(8):
        im=Image.new("RGBA",(104,52))
        d=ImageDraw.Draw(im)
        sightboard(d,52,26,n)
        for j in range(20):
            x=j*5+3
            d.line((x,42,x+2,42),LIT if j%8==h else CLUB[n][2],2)
        for x in (28,76):
            for a in range(3):
                u=x+8*(a-1)
                d.line((u-1,26,u+1,26),EDGE)
                if (h+a)%6==0:d.line((u-2,24,u+2,24),GOLD,2)
        key=f"res://assets/street_layers/rooms/fixtures/scores{n}_{h}.png"
        p.sheets[key]=im
        frames.append(key)
    effect(p,frames,center,y,[52,52],0)
    if final and n==9:
        flashes=[]
        for h in range(8):
            im=Image.new("RGBA",(104,52))
            d=ImageDraw.Draw(im)
            sightboard(d,52,26,n)
            for s in [-1,1]:
                u=52+24*s
                d.rectangle((u-16,15,u+16,36),CLUB[n][1],GOLD)
                for i in range(5):
                    a=u-10+i*5;z=19+((h+i*3)%9)
                    d.rectangle((a,z,a+2,z+6),CLUB[n][4] if i%2 else LIT)
                for i in range(14):
                    a=u-20+i*3;z=39+(i+h)%5
                    d.rectangle((a,z,a+1,z+1),[RED,BLUE,LIT,GOLD][(i+h)%4])
            key=f"res://assets/street_layers/rooms/fixtures/cup_{h}.png"
            p.sheets[key]=im
            flashes.append(key)
        art=p.data["hoenn_art"]
        art["story_scenery"]=["g_champion",frames[0],flashes[0]]
        art["prop_cycles"][flashes[0]]=flashes


def pitch(d,box,pivot,n,colors,lines):
    """A painted field, not wild grass. Keep the centre at the battle mark."""
    l,t,r,b=box
    a=l*16;b=(b+1)*16-1;t*=16;z=(r+1)*16-1
    u,v=pivot[0]*16+8,pivot[1]*16+8
    rim,shade,cloth,thread,c=CLUB[n]
    d.rectangle((a,t,z,b),colors[0])
    for x in range(a,z,64):
        d.rectangle((x,t,min(z,x+31),b),colors[1])
    for y in range(t+4,b-4,7):
        for x in range(a+4,z-8,11):
            h=speckle(x,y,n+39)
            if h%4:continue
            dx=h%6
            d.line((x+dx,y,x+dx+2,y),colors[2])
    d.rounded_rectangle((a+3,t+3,z-3,b-3),10,outline=lines,width=2)
    d.rounded_rectangle((a+7,t+7,z-7,b-7),7,outline=lines)
    for s in (-1,1):
        x=a+8 if s==-1 else z-8
        d.line((x,v-23,x-s*24,v-23,x-s*24,v+23,x,v+23),lines,2)
        for i in range(7):
            y=t+12 if s<0 else b-12
            k=u+8*(i-3)
            d.line((k-2,y,k+2,y),lines)
    d.line((u,t+8,u,b-8),lines,2)
    for size in (34,38):
        d.ellipse((u-size,v-size,u+size,v+size),outline=lines,width=2)
    patch(d,*pivot,n)


def signal(d,x,y,theme):
    u=x*16+8;v=y*16+14
    d.rectangle((u-4,v-9,u+4,v),WOOD,INK)
    d.rounded_rectangle((u-10,v-24,u+10,v-5),2,theme[1],INK)
    d.rectangle((u-8,v-22,u+8,v-9),theme[0],INK)
    d.rectangle((u-6,v-20,u+6,v-18),theme[2])
    for j in (14,11):d.line((u-5,v-j,u+4,v-j),theme[1])
    d.line((u-6,v-7,u+6,v-7),GOLD)


def stories(r,x,y,kind):
    r.block(x,y,x,y)
    r.paint(signal,x,y,r.theme)
    r.read(x,y,"赛程",venue_notice=kind)


def bypass(r,x,y,n,theme):
    # Separate doors for a gym challenge and a plot scene in the same building.
    p=r.p
    p.data["arena_lobby"]=n
    portal(p,f"gym_{n}_mission",x,y,"up",theme)
    if y==3:r.paint(pennants,x,n)
    for j in (-1,1):
        r.plants((x+j*2,y+1),kind=1)


@interior("galar_motostoke_stadium",31,25)
def opening(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.54,"views":[[15,10,8,5,88]]}
    r=Room(p,(1,3,29,23),RUBY,[(1,2),(8,1),(26,3)],floor="quay")
    r.entry(15,23)
    r.mat((14,12,16,22),1,RUBY)
    r.mat((3,4,5,11),1,BAMBOO)
    r.paint(pitch,(6,5,26,11),(15,8),3,("#439678","#52a37b","#85ba80"),"#d4e7b8")
    # Recess the threshold into the running track and line it up with the central mat.
    def lip(d):
        for u in (13*16,17*16):
            d.rectangle((u,193,u+15,205),"#8799a1")
            for v in (194,198,202):d.line((u+2,v,u+13,v),GOLD,2)
    r.paint(lip)
    bank(r,(10,1,27,3),3)
    bank(r,(28,5,29,11),3,1)
    monitor(p,15,3,3)
    bypass(r,5,3,3,AMBER)
    r.block(1,5,2,11)
    r.paint(gallery,(1,5,2,11),3,-1)
    for a,b in ((2,12),(18,28)):
        r.block(a,12,b,12)
        r.paint(aisle,16*a,12*16+3,16*(b+1)-1,12*16+14,3)
    # Registration is handled by the story clerk. Leave the challenge
    # counter to their right open after the ceremony.
    r.block(9,17,11,17,counter=True)
    r.paint(register,9,17,3,"desk",RUBY)
    r.mat((8,18,12,19),1,BAMBOO)
    r.plants((7,18),(13,18),(18,21),(26,21))
    stories(r,7,16,"opening")
    r.couch(2,16,4)
    r.couch(2,20,4)
    trophy_shelf(r,8,14,5)
    r.read(10,14,"号码牌放在一只铜盘里。第一次来，找盘子旁边的联盟接待员。")
    booth(r,21,3,17)
    r.couch(20,21,5)
    sound(r,19,14,1,"amp")
    sound(r,24,14,1,"amp")
    p.visitor(27,17,"场地监督","man","北边是开幕式的草坪，卡芜的道馆任务要到草坪左手边入场。","left")
    p.visitor(4,14,"陪同家长","pokefan_m","孩子想把自己的号码印在背上，昨晚一直没睡好。","right")
    p.visitor(19,10,"场边摄影师","scientist","选手上场时，能让我拍一张吗？","left")


@interior("galar_stadium",31,24)
def championship(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.48,"views":[[15,10,9,6,92]]}
    r=Room(p,(1,3,29,22),DENIM,[(2,2),(26,3)],floor="quay")
    p.warps[0]["trigger"]="down"
    r.entry(15,22)
    r.paint(pitch,(4,4,26,14),(15,9),9,("#41846b","#4b9476","#6aac7b"),"#ecf5c4")
    bank(r,(1,0,29,3),9)
    monitor(p,15,3,9)
    bank(r,(1,4,3,14),7,-1)
    bank(r,(27,4,29,14),8,1)
    for a,b in [(1,11),(19,29)]:
        bank(r,(a,15,b,16),8)
    r.mat((13,15,17,21),3,DENIM)
    r.paint(patch,15,18,9)
    r.plants((12,17),(18,17),(2,21),(28,21))
    r.block(5,19,9,19,counter=True)
    r.paint(register,5,19,5,"desk",DENIM)
    p.people((7,18))
    p.npcs[0].update(lines=["中间的选手通道直通场地。要找下一位对手，可以看通道右侧的赛程牌。"])
    r.mat((5,20,9,21),1,JADE)
    stories(r,19,19,"cup")
    trophy_shelf(r,22,18,5)
    r.read(24,18,"奖杯底座留着一圈空白，等今年的冠军来刻上名字。",venue_notice="cup")
    r.couch(22,21,5)
    p.visitor(10,20,"持票观众","youngster","站在这里也能感到看台在震动！","right")
    p.visitor(21,20,"赛事记者","scientist","我会在通道边等散场，再去找获胜的选手。","left")


def metal(d,a,t,z,b,steel="#758697",shadow=STEEL_BLUE):
    d.rectangle((a,t,z,b),steel,EDGE)
    d.line((a+1,b-1,z-1,b-1,z-1,t+1),shadow,2)
    d.line((a+1,b-3,a+1,t+1,z-2,t+1),"#bbcecf")
    for x in (a+3,z-3):
        for y in (t+3,b-3):d.point((x,y),EDGE)


def chevrons(d,a,v,width,col=GOLD):
    d.rectangle((a,v,a+width-1,v+8),EDGE)
    for x in range(a+2,a+width-6,10):
        d.polygon([(x,v+7),(x+3,v+1),(x+7,v+1),(x+4,v+7)],col)


def elevator(d,x,y,north=True):
    u=x*16+8;v=y*16+6
    metal(d,u-27,v-42,u+27,v+6)
    d.rectangle((u-21,v-38,u+21,v-6),EDGE)
    for a in (u-18,u+1):
        metal(d,a,v-35,a+17,v-5)
        d.rectangle((a+3,v-27,a+14,v-19),STEEL_BLUE,INK)
        d.line((a+4,v-22,a+11,v-26),"#77ccc5",2)
        d.point((a+11,v-25),PALE)
    d.rounded_rectangle((u-9,v-46,u+9,v-36),1,INK,STEEL_BLUE)
    k=1 if north else -1
    d.line((u-4,v-41+2*k,u,v-41-2*k,u+4,v-41+2*k),GOLD,2)
    chevrons(d,u-24,v-4,48)
    d.rectangle((u-8,v-6,u+7,v+8),EDGE,INK)
    for h in (-2,2):d.line((u-4,v+h+2,u,v+h-1,u+4,v+h+2),PALE,2)
    for a in (-24,24):
        for h in range(4):
            d.line((u+a,v-31+h*5,u+a,v-29+h*5),"#e57474" if h==3 else GOLD,2)


def elevator_gate(r,dest,x,y,north=True):
    p=r.p
    w=p.warp(dest)
    w.update(at=[x,y],trigger="up")
    p.doorsteps.add((x,y+1))
    p.exits[w["to"]["map"]]=((x,y+1),"down")
    for i in (-1,1):r.block(x+i,y,x+i,y)
    r.paint(elevator,x,y,north)


def tapestry(d,x,y,i):
    u=x*16;v=y*16+13
    rim=("#644157","#433868","#664556","#385277")[i]
    cloth=("#a74450","#63458d","#c36146","#4d7399")[i]
    a="#ffe58e"
    d.rectangle((u-16,v-41,u+16,v-39),GOLD,INK)
    d.rectangle((u-14,v-37,u+14,v-4),rim,INK)
    d.rectangle((u-11,v-35,u+11,v-7),cloth,a)
    for j in range(-12,14,4):d.line((u+j,v-6,u+j,v-2),GOLD)
    if i in (0,3):
        dx=1 if i==0 else -1
        d.ellipse((u-8,v-31,u-2,v-25),a)
        d.line((u-4,v-24,u,v-19,u+6*dx,v-22),a,2)
        d.polygon([(u-4,v-25),(u+1,v-25),(u+4,v-14),(u-7,v-14)],a)
        d.line((u-4,v-15,u-5,v-10),a,2)
        d.line((u+1,v-15,u+3,v-10),a,2)
    elif i==1:
        for h in [-5,0,5]:
            for j in range(-1,2):
                d.polygon([(u+h-3,v-21+6*j),(u+h,v-24+6*j),(u+h+3,v-21+6*j),(u+h,v-18+6*j)],rim if j==0 and h==0 else a)
    else:
        d.line((u-7,v-12,u+8,v-28),a,3)
        d.line((u-7,v-28,u+8,v-12),a,3)
        d.polygon([(u-6,v-27),(u+6,v-27),(u+4,v-17),(u,v-14),(u-4,v-17)],rim,a)


def pillar(d,x,y,tone):
    u=x*16+8;v=y*16+15
    paper,edge,body,lit,_=tone
    for w,h,f in ((8,4,edge),(7,7,lit),(6,29,edge),(4,29,paper)):
        d.rectangle((u-w,v-h,u+w,v),f,INK)
        v-=1
    d.line((u-2,v-24,u-2,v),PALE)
    for z in (-26,-6):
        d.rectangle((u-7,v+z-1,u+7,v+z+2),GOLD,INK)
    d.polygon([(u-6,v-29),(u-4,v-35),(u,v-31),(u+5,v-35),(u+6,v-29)],lit,INK)


@interior("galar_hammerlocke_castle_room",29,19)
def keep(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.6}
    r=Room(p,(1,3,27,17),BAMBOO,[(17,2),(20,2)],floor="promenade")
    r.entry(13,17)
    r.mat((12,4,16,16),1,DENIM)
    r.paint(patch,14,10,8)
    r.mat((2,4,9,8),1,RUBY)
    for i in range(4):
        x=i*2+3
        r.block(x-1,3,x,3)
        r.paint(tapestry,x,3,i)
        r.read(x-1,3,("第一幅挂毯。麦田旁，一位少年抬头仰望天空。","第二幅挂毯。黑云的中心有一点暗红。","第三幅挂毯。剑与盾的纹样绣在一起。","第四幅挂毯。城门开启，晨光照进街道。")[i])
    bypass(r,14,3,8,STEEL)
    for x in [10,18]:
        for y in [5,12,16]:
            r.block(x,y-1,x,y)
            r.paint(pillar,x,y,COIN)
    r.library(2,10,5)
    r.desk(3,14,5,0,service=False)
    r.read(5,14,"城堡平面图。西厅收藏古代挂毯，正中是龙之竞技场，东侧升降机前往地下。")
    r.couch(3,16,4)
    p.visitor(6,12,"档案员","gentleman","图案褪色了，反面的丝线还记得原来的颜色。","up")
    elevator_gate(r,"energy_plant",24,3,False)
    r.mat((23,4,25,7),1,COIN)
    r.plants((22,4),(26,4),(2,16),(8,16))
    stories(r,22,6,"plant")
    r.block(20,8,23,8)
    r.paint(aisle,320,8*16+3,383,8*16+14,8)
    r.mat((20,9,26,15),3,BAMBOO)
    booth(r,23,8,12)
    trophy_shelf(r,21,16,5)


def pipes(d,x,y,end,w):
    for j in range(w):
        u=x*16+6+j*16;v=y*16
        for dx,k in [(0,EDGE),(2,STEEL_BLUE),(4,"#758998"),(6,"#b3c5c6"),(8,"#d5dacc")]:
            d.line((u+dx,v,u+dx,end*16),k,3 if dx else 12)
        for h in range(v+12,end*16,39):
            metal(d,u-5,h,u+10,h+6)


def turbine(r,x,y):
    from .moorings import turbine as wheel
    p=r.p
    r.block(x-1,y-1,x+1,y+1)
    frames=[]
    for j in range(8):
        im=Image.new("RGBA",(48,48))
        pen=ImageDraw.Draw(im)
        metal(pen,0,0,47,47)
        wheel(pen,24,24,18,j/8)
        path=f"res://assets/street_layers/rooms/fixtures/rotor{j}.png"
        p.sheets[path]=im
        frames.append(path)
    effect(p,frames,x,y+1,[24,48],(x+y)%8)


def plant_core(r,x,y):
    p=r.p
    r.block(x-2,y-4,x+2,y)
    modes=[]
    for quiet in (False,True):
        lamps=("#69f4dd","#43bfcc","#3783b0") if quiet else ("#fff49a","#ff9e55","#f0426c")
        frames=[]
        for h in range(8):
            im=Image.new("RGBA",(80,80))
            d=ImageDraw.Draw(im)
            metal(d,0,0,79,79)
            for j,k in enumerate((EDGE,STEEL_BLUE,INK,lamps[1],EDGE,STEEL_BLUE,INK)):
                a=3+j*2
                d.ellipse((a,a,79-a,79-a),k)
            for k in range(12):
                t=math.tau*(k/12+(h/96 if not quiet else 0))
                u=40+round(math.sin(t)*18);v=40+round(math.cos(t)*18)
                d.line((40,40,u,v),lamps[(k+h)%3],3)
                d.ellipse((u-2,v-2,u+2,v+2),lamps[(k+h)%3],EDGE)
            for radius,k in ((13,INK),(11,lamps[2]),(9,lamps[1]),(5+h//4,lamps[0])):
                d.ellipse((40-radius,40-radius,40+radius,40+radius),k)
            for a in (4,68):d.rectangle((a,6,a+6,8),lamps[0 if h%4 else 1])
            path=f"res://assets/street_layers/rooms/fixtures/plant{int(quiet)}_{h}.png"
            p.sheets[path]=im
            frames.append(path)
        modes.append(frames[0])
        art=p.data["hoenn_art"]
        art.setdefault("prop_cycles",{})[frames[0]]=frames
    p.props.append([modes[0],x,y,[40,80]])
    p.data["hoenn_art"]["story_scenery"]=["g_rose",*modes]


def consoles(d,x,y,w):
    for i in range(w):
        a=(x+i)*16;v=y*16
        metal(d,a,v-7,a+15,v+14)
        d.rectangle((a+1,v-6,a+14,v+5),INK)
        col=("#68ebd2","#f18c77",GOLD)[i%3]
        for j in range(5):
            d.line((a+3+2*j,v+3,a+3+2*j,v+2-(i*7+j*3)%8),col)
        for j in range(3):d.line((a+3+3*j,v+10,a+4+3*j,v+10),INK,2)


def walkway(d,l,t,r,b):
    a=l*16;v=t*16;z=(r+1)*16-1;w=(b+1)*16-1
    d.rectangle((a,v,z,w),STEEL_BLUE,EDGE)
    for j in range(v,w,16):
        for i in range(a,z,32):
            metal(d,i,j,min(i+31,z),j+15,"#909eaa")
    for i in [a+4,z-5]:
        for j in range(v+1,w-8,10):
            d.line((i,j,i,j+6),GOLD,3)


@interior("galar_energy_plant",33,24)
def reactor(p):
    from .moorings import accumulator
    from .country_rooms import grate
    r=Room(p,(1,3,31,22),DENIM,[],floor="slate")
    p.data["hoenn_art"]["field_framing"]={"zoom":1.52}
    p.data["hoenn_art"].pop("prop_cycles",None)
    r.entry(16,22)
    r.paint(walkway,14,3,18,21)
    r.paint(walkway,11,8,21,10)
    r.paint(walkway,11,16,21,18)
    r.paint(walkway,11,15,21,15)
    elevator_gate(r,"tower_summit",16,3)
    for x in (1,30):
        r.block(x,3,x+1,22)
        r.paint(pipes,x,2,23,2)
    for x in (5,27):
        for y in (5,19):turbine(r,x,y)
        r.block(x-1,9,x+1,11)
        r.paint(accumulator,x-1,9,"#d5638b" if x==5 else "#8ecddd")
        r.block(x-2,14,x+2,15)
        r.paint(grate,x-2,14,x+2)
    for x in (9,22):
        for y in (5,11,18):
            r.block(x,y,x+1,y+2)
            r.paint(grate,x,y,x+1)
            r.paint(chevrons,x*16,(y+2)*16,32)
    for x in (11,19):
        r.appliance(x,3,3,"work")
        r.read(x+1,3,"塔顶升降机的总开关。要等反应炉稳定，轿厢才能上行。",venue_notice="reactor")
    for x in (10,19):r.appliance(x,21,4,"work")
    r.read(20,21,"中央反应炉的读数不停波动。",venue_notice="reactor")
    plant_core(r,16,15)
    for x in (11,19):
        r.paint(walkway,x,11,x+2,14)
    for x in (11,19):r.paint(consoles,x,3,3)
    for x in (10,19):r.paint(consoles,x,21,4)
