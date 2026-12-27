"""Wyndon's central tower before and after the cup.

Keep the street threshold, lift and rail platform in the same positions
on either side of the change in ownership.
"""
from PIL import Image,ImageDraw
from .galar_rooms import interior,Room
from .shops import DENIM,COIN,BAMBOO,RUBY,PLUM,JADE,PEARL
from .habitation import INK,GOLD,PALE,WOOD,wood,clock,register
from .ticket_halls import punch,rail_window,departures
from .turnstiles import (elevator_gate,metal,STEEL_BLUE,EDGE,LIT,BLUE,RED,bank,pitch,aisle,monitor,stories)
from .arena_halls import patch
from .postwick_rooms import trophy_shelf
from .country_rooms import tea
from .ravines import effect
from .tiles import speckle


def platform_marks(d):
    # A short dotted strip leads to three actual turnstiles. Leave the
    # elevator aisle and the clerk's position outside the marking.
    for x in (21,23,25):
        u=x*16+8
        for v in (221,229):
            d.line((u-5,v+3,u,v,u+5,v+3),fill="#80573d",width=3)
            d.line((u-5,v+2,u,v-1,u+5,v+2),fill=PALE,width=2)
        for dx in (-10,10):
            for v in (211,215,219,223,227,231):
                d.rectangle((u+dx,v,u+dx+1,v+1),fill=GOLD)


def terminal(r):
    p=r.p
    p.feature(lambda im:rail_window(im,18,26,COIN))
    r.mat((19,11,25,15),1,COIN)
    r.paint(platform_marks)
    r.block(18,12,19,12)
    r.paint(departures,18,12,GOLD)
    for x in (21,23,25):
        r.block(x,12,x,12)
        r.paint(punch,x,12,COIN)
        r.read(x,12,"单轨列车检票机。",monorail_gate=True)
    p.data["monorail_stop"]=[23,13]
    p.points((21,13),(23,13),(25,13))
    r.plants((18,15),(26,15),kind=1)
    p.visitor(26,10,"站务员","man","从这排闸机可以回宫门市车站。把单轨列车钥匙贴上去就行。","left")


def lobby(p,theme):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.55}
    r=Room(p,(1,3,27,17),theme,[(2,4),(8,3)],floor="pavers")
    p.warps[0]["trigger"]="down"
    r.entry(14,17)
    r.mat((13,4,15,16),0,theme)
    r.plants((11,4),(17,4),(2,15),(10,15),kind=1)
    r.mat((3,10,8,14),1,theme)
    r.couch(4,11,4)
    r.couch(4,14,4)
    r.paint(clock,6*16+15,30)
    return r


def desk(r,x,y,w,theme):
    r.block(x,y,x+w-1,y,counter=True)
    r.paint(register,x,y,w,"till",theme)


def rose(d,x,y):
    u=x*16+8;v=y*16+10
    d.ellipse((u-18,v-22,u+18,v+2),INK)
    d.ellipse((u-17,v-23,u+17,v),GOLD,WOOD)
    d.ellipse((u-13,v-21,u+13,v-5),"#407979",INK)
    for dx,dy in [(-8,-9),(6,-9),(0,-5),(0,-16)]:
        a=u+dx;t=v+dy
        d.ellipse((a-6,t-15,a+6,t+1),"#507c50",INK)
        for i,j in ((0,-5),(-4,-7),(4,-7)):
            d.ellipse((a+i-3,t+j-5,a+i+3,t+j+1),"#f1757c","#804866")
            d.point((a+i,t+j-2),PALE)


@interior("galar_rose",29,19)
def reception(p):
    r=lobby(p,PEARL)
    elevator_gate(r,"rose_lift",14,3)
    r.mat((3,4,10,8),2,PEARL)
    desk(r,4,7,5,PEARL)
    p.people((6,6))
    terminal(r)
    p.npcs[0]["lines"]=["北面是直通会长办公室的观景电梯，东南是返回宫门市车站的单轨闸机。"]
    r.plants((3,7),(9,7),(26,4),(18,4),kind=2)
    r.mat((19,5,25,9),2,JADE)
    r.block(21,7,23,7)
    r.paint(rose,22,7)
    r.read(22,7,"花盆底下贴着浇水记录。最新的一行写着，今晚还要去顶层。")
    stories(r,11,13,"lobby")
    p.visitor(20,8,"园丁","aroma_lady","天黑了，办公室还亮着灯。每天给花浇水时都能看见。","right")


def glass(width,h,high,phase):
    """Seen through the lift in two moving strips; the office sees the skyline."""
    im=Image.new("RGBA",(width,h))
    d=ImageDraw.Draw(im)
    for j,k in enumerate(("#474376","#635c95","#8d769e","#cc919e","#f6ba94")):
        d.rectangle((0,j*h//5,width-1,(j+1)*h//5),k)
    if high:
        d.ellipse((width-26,6,width-18,14),"#ffdda4")
    for i in range(22):
        u=speckle(i,1,34)%width
        v=speckle(i,3,58)%(h//2)
        d.point((u,v),PALE)
    for j in range(3):
        base=("#615478","#494666","#323753")[j]
        for i in range(-1,width//16+1):
            block=speckle(i,j,77)
            u=i*16+4-j*5
            top=h//3+(block%16)+j*6
            if not high:top=top-20+(phase if j==2 else phase//2)
            w=9+block%9
            if top>=h:continue
            d.rectangle((u,top,u+w,h+15),base,EDGE)
            d.line((u+4,top,u+4,top-3),EDGE)
            for x in range(u+3,u+w-1,4):
                for y in range(top+3,h,6):
                    if speckle(x,y-top,19)%4:d.line((x,y,x+1,y),GOLD if (x+y-top)%3 else "#a9d9db",2)
    if not high:
        # A second layer of steel girders moves past the lift glazing.
        for j in range(-2,5):
            v=j*24+phase*2
            d.line((0,v,width-1,v-11),STEEL_BLUE,3)
            d.line((0,v+1,width-1,v-10),LIT)
            d.line((0,v,width-1,v),EDGE,3)
    for u in range(0,width,32):
        d.rectangle((u,0,u+3,h-1),STEEL_BLUE,EDGE)
        d.line((u+2,1,u+2,h-1),LIT)
        d.line((u+5,10,u+13,2),"#cccde8",2)
    d.rectangle((0,0,width-1,h-1),outline=EDGE,width=2)
    d.line((0,h-4,width-1,h-4),GOLD,2)
    return im


def skyline(r,x,w,static=False):
    p=r.p
    r.block(x,3,x+w-1,3)
    frames=[]
    for j in range(1 if static else 12):
        path=f"res://assets/street_layers/rooms/fixtures/"+("skyline" if static else f"lift{j}")+".png"
        p.sheets[path]=glass(w*16,48,static,j)
        frames.append(path)
    if static:p.props.append([frames[0],x,3,[8,48]])
    else:effect(p,frames,x,3,[8,48],0)


def indicator(d,x,y,n,done):
    a=x*16;v=y*16+13
    metal(d,a,v-29,a+15,v)
    for i in range(n):
        k=GOLD if done else "#9c4550"
        d.rectangle((a+4,v-8-8*i,a+11,v-3-8*i),k,INK)
        d.line((a+5,v-7-8*i,a+9,v-7-8*i),PALE)


def brocade(d,u,v,high):
    """A copper lift dial repeated on the director's smaller rose rug."""
    ink,body,thread=PEARL[1:4] if high else PLUM[1:4]
    gold="#edb976" if high else "#e7bedb"
    for sign in (-1,1):
        a=u+sign*36
        d.line((u+sign*20,v,u+sign*64,v),ink,2)
        d.line((a,v-2,a+sign*25,v-2),thread)
        for l in (37,51,61):
            x=u+sign*l
            for k in (-1,1):
                d.polygon(((x,v),(x+sign*3,v+k*5),(x,v+k*10),(x-sign*3,v+k*5)),gold,ink)
    r=22 if high else 30
    for j,c in ((0,ink),(2,gold),(5,ink)):
        d.ellipse((u-r+j,v-r+j,u+r-j,v+r-j),body,c,width=2)
    if high:
        for x,y in ((-7,2),(7,3),(0,-7)):
            d.polygon(((u+x-8,v+y+2),(u+x-4,v+y-7),(u+x+5,v+y-7),(u+x+7,v+y-1),(u,v+9)),thread,ink)
        d.ellipse((u-7,v-7,u+7,v+7),ink,gold,2)
        d.arc((u-4,v-4,u+4,v+5),80,325,thread,2)
    else:
        for sign in (-1,1):
            t=v+sign*14
            d.line((u-10,v+sign*5,u,t,u+10,v+sign*5),ink,6)
            d.line((u-10,v+sign*5,u,t,u+10,v+sign*5),gold,3)
        d.line((u-15,v,u+15,v),ink,3)
        for i in range(-1,2):d.ellipse((u+8*i-2,v-2,u+8*i+2,v+2),gold,ink)


@interior("galar_rose_lift",19,16)
def lift(p):
    r=Room(p,(1,3,17,14),DENIM,[],floor="quay")
    p.data["hoenn_art"]["field_framing"]={"zoom":1.72}
    r.entry(9,14)
    skyline(r,1,6)
    skyline(r,12,6)
    elevator_gate(r,"rose_suite",9,3)
    r.mat((4,5,13,11),0,PLUM)
    r.paint(brocade,144,136,False)
    for x in (2,16):
        for j in [5,9]:
            r.block(x,j,x,j+2)
            r.paint(aisle,x*16+2,j*16,x*16+13,(j+3)*16-1,7,1)
    r.block(14,7,14,7)
    modes=[]
    for mode in (False,True):
        path=f"res://assets/street_layers/rooms/fixtures/safety{int(mode)}.png"
        im=Image.new("RGBA",(16,32))
        indicator(ImageDraw.Draw(im),0,1,3,mode)
        p.sheets[path]=im
        modes.append(path)
    p.props.append([modes[0],14,7,[8,32]])
    p.data["hoenn_art"]["story_scenery"]=["g_lift_3",*modes]
    r.read(14,7,"升降机检查灯",venue_notice="lift")
    r.plants((4,13),(14,13))


@interior("galar_rose_suite",25,18)
def office(p):
    r=Room(p,(1,3,23,16),COIN,[],floor="teak")
    p.data["hoenn_art"]["field_framing"]={"zoom":1.6}
    r.entry(11,16)
    skyline(r,4,15,True)
    r.mat((6,6,15,10),1,PEARL)
    r.paint(brocade,176,136,True)
    r.mat((10,11,12,15),2,PEARL)
    r.library(1,3,3)
    r.library(19,3,5)
    r.desk(7,5,7,0,service=False)
    r.paint(register,7,5,7,"desk",BAMBOO)
    r.read(12,5,"一份写满批注的供电预测。从这里一直算到一千年后。")
    r.plants((5,6),(15,6),(1,10),(21,5),(5,14),(18,14),kind=2)
    r.couch(1,6,4)
    r.couch(18,8,4)
    r.mat((16,10,22,13),3,JADE)
    tea(r,17,11,5)
    r.read(19,11,"连茶都没喝完就匆匆离开了。")
    trophy_shelf(r,2,12,5)


def signs(d,x,y):
    u=x*16;v=y*16+10
    for j,c in enumerate((RED,BLUE)):
        a=u+j*23
        d.rectangle((a+6,v-8,a+12,v-2),INK)
        d.rectangle((a,v-22,a+19,v-5),c,EDGE)
        for n in range(1+j):
            i=a+9 if not j else a+5+8*n
            d.ellipse((i-3,v-17,i+3,v-11),PALE,EDGE)
            d.line((i-2,v-14,i+2,v-14),EDGE)


@interior("galar_battle_tower",29,19)
def tower(p):
    r=lobby(p,DENIM)
    # The challenge room can always be left from the south mat.
    # Returning to it requires a registered squad.
    elevator_gate(r,"battle_tower_field",14,3)
    r.paint(patch,14,9,9)
    r.mat((4,4,10,9),1,DENIM)
    desk(r,5,7,5,DENIM)
    r.mat((18,4,25,9),0,JADE)
    desk(r,18,7,4,JADE)
    desk(r,23,7,3,COIN)
    p.people((7,6),(20,6),(24,6))
    terminal(r)
    r.plants((4,7),(10,7),(22,7),(26,7))
    r.block(5,4,7,4)
    r.paint(signs,5,4)
    trophy_shelf(r,9,3,2)
    stories(r,11,12,"record")
    p.visitor(16,13,"新手教练","battle_girl","先从右边借一支队伍，再去左边选单打或双打。赢下比赛的 BP 可以在最右边兑换道具。","left")


@interior("galar_battle_tower_field",25,20)
def court(p):
    r=Room(p,(1,3,23,18),PLUM,[],floor="quay")
    p.data["hoenn_art"]["field_framing"]={"zoom":1.58,"views":[[12,11,6,5,54]]}
    r.entry(12,18)
    p.people((12,8))
    bank(r,(1,1,23,3),9)
    bank(r,(1,5,2,13),9,-1)
    bank(r,(22,5,23,13),9,1)
    r.paint(pitch,(3,5,21,13),(12,9),9,("#457e94","#497d97","#7a9daf"),"#dbf2ed")
    for a,b in ((2,9),(15,22)):
        r.block(a,14,b,14)
        r.paint(aisle,a*16,14*16+3,b*16+15,14*16+14,9)
    r.mat((11,14,13,17),1,DENIM)
    stories(r,9,16,"lineup")
    r.plants((3,16),(21,16),kind=1)
    r.couch(4,16,4)
    r.couch(17,16,4)
    monitor(p,12,3,9,final=False)
