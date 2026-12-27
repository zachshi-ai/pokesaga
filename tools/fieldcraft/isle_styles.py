"""Five paired training rooms and their two different tower scrolls."""
from PIL import Image,ImageDraw
from .island_halls import portal,ICE,WINE
from .country_rooms import house
from .galar_rooms import interior
from .shops import DENIM,BAMBOO
from .habitation import PALE,INK,WOOD,GOLD,wood
from .gym_missions import arrow


def stroke(d,u,v,flow,ink):
    if flow:
        for shift in (-4,0,4):
            d.line((u-8,v+shift+1,u-4,v+shift-2,u+4,v+shift+1,u+8,v+shift-2),ink,2)
    else:
        d.polygon([(u-8,v+4),(u-1,v-7),(u+2,v-8),(u+1,v-1),
                   (u+9,v-6),(u,v+8),(u-3,v+9),(u-1,v+2)],ink)


def book(flow):
    im=Image.new("RGBA",(28,22))
    d=ImageDraw.Draw(im)
    dark,mid,edge,lit,c=ICE if flow else WINE
    wood(d,3,10,24,21)
    d.polygon([(2,14),(6,3),(22,3),(26,14)],PALE,INK)
    for x in (2,23):
        d.line((x+2,3,x+1,15),dark,4)
        d.line((x+1,4,x,13),edge)
    for y in (6,9,12):
        d.line((8,y,13,y-1,18,y),c)
    d.line((8,17,20,17),GOLD)
    d.line((20,0,20,6),PALE)
    d.line((17,3,23,3),PALE)
    return im


def wall(d,flow,level):
    dark,mid,edge,lit,c=ICE if flow else WINE
    for x in (14,96,165,237):
        d.rectangle((x,6,x+6,53),WOOD,INK)
        for i in (10,39,48):d.line((x+1,i,x+6,i),GOLD,2)
        d.line((x+2,14,x+2,36),edge)
    for v in (4,12):
        d.rectangle((11,v,244,v+6),WOOD,INK)
        d.line((14,v+1,241,v+1),GOLD)
    for x in (27,227):
        d.rectangle((x-6,14,x+6,46),c,dark)
        d.polygon([(x-6,46),(x+6,46),(x,51)],c,dark)
        for j in range(level):d.line((x-3,20+j*5,x+3,20+j*5),lit,2)
    u=136
    if level==5:
        d.rectangle((114,13,158,45),dark,INK)
        d.rectangle((120,14,152,44),c)
        d.rectangle((124,16,148,42),"#efdfb3",edge)
        stroke(d,u,29,flow,dark)
        d.rectangle((116,13,156,16),GOLD,INK)
        d.rectangle((116,42,156,45),GOLD,INK)
    else:
        d.rectangle((111,14,161,40),dark,INK)
        d.rectangle((114,16,158,38),c,edge)
        stroke(d,u,27,flow,lit)
        d.line((118,43,154,43),edge,2)
    for x in (81,181 if level==5 else 105):
        d.line((x,15,x,25),INK)
        d.rounded_rectangle((x-5,21,x+5,35),4,edge,INK)
        d.rectangle((x-3,23,x+3,31),lit)
        for y in (23,31):d.line((x-4,y,x+4,y),mid)
        d.line((x,35,x,40),GOLD,2)


NUMBERS=("010110010010111","111001111100111","111001111001111",
         "101101111001001","111100111001111")


def drill(d,flow,level):
    """The outer lanes carry the exercise even when two actors cover the seal."""
    dark,mid,edge,lit,c=ICE if flow else WINE
    # Repeat the floor number on the north wall and count motifs on both flanks.
    for x in (93,177):
        lo,hi=109-level*6,111+level*6
        d.polygon([(x,lo-3),(x+9,lo+2),(x+9,hi-2),(x,hi+3),
                   (x-9,hi-2),(x-9,lo+2)],mid,dark)
        for i in range(level):
            v=lo+7+12*i
            if flow:
                d.arc((x-7,v-5,x+1,v+4),10,169,edge,2)
                d.arc((x,v-4,x+7,v+4),190,349,lit,2)
            else:
                d.polygon([(x-6,v+2),(x,v-4),(x+6,v+2),(x,v)],lit)
                d.line((x-2,v+3,x+2,v+3),edge)
    for x in (46,):
        d.rectangle((x-9,12,x+9,40),dark,INK)
        d.rectangle((x-7,14,x+7,38),c,edge)
        for i,b in enumerate(NUMBERS[level-1]):
            if b=="1":
                u=x-4+3*(i%3);v=19+3*(i//3)
                d.rectangle((u,v,u+2,v+2),lit)
        for v in (12,39):d.line((x-10,v,x+10,v),GOLD,2)
    # Waves gather into a whirlpool. The striking practice converges on a point.
    if flow:
        for i in range(level):
            start=210+(360*i)//level
            r=25 if level%2 else 26
            d.arc((135-r,110-r,135+r,110+r),start,start+286//level,c,5)
            d.arc((112,87,158,133),start,start+262//level,lit,1)
        for i in range(level-1):
            r=12+i*2
            d.arc((135-r,110-r,135+r,110+r),16+90*i,101+90*i,mid,2)
    else:
        for side in (-1,1):
            for h in range(level):
                y=110+(h-(level-1)/2)*9
                x=135+side*(21-int(abs(y-110)*.53))
                d.polygon([(x+5*side,y-5),(x-5*side,y),(x+5*side,y+5),
                           (x+2*side,y)],c)
                d.line((x+3*side,y-5,x-5*side,y),lit)
        if level==5:
            d.polygon([(135,93),(148,110),(135,127),(122,110)],c,dark)
    stroke(d,135,110,flow,lit if (level==5 and not flow) else c)


def tatami(d,flow,level):
    dark,mid,edge,lit,c=ICE if flow else WINE
    ground=("#cece99","#d5cc8c","#cfc081","#e6c086","#dec387")[level-1]
    d.rectangle((62,66,207,154),dark,INK)
    d.rectangle((64,68,205,152),c,edge)
    for i in range(3):
        for j in range(3):
            u=69+i*44;v=73+j*25
            d.rectangle((u,v,u+43,v+24),ground,dark)
            for z in range(2,24,3):
                d.line((u+1,v+z,u+42,v+z),"#efd699")
    for s in (-1,1):
        for x in (0,5):
            u=135+s*(59-x)
            d.line((u,76,u,143),c,2)
    for r,col in [(28,mid),(25,edge),(23,ground)]:
        d.ellipse((135-r,110-r,135+r,110+r),col)
    drill(d,flow,level)
    for x in (65,205):
        for y in (72,145):d.line((x-2,y,x+1,y),lit,2)


def training(d,x,y,form,flow):
    u=x*16+8;v=y*16+15
    dark,mid,edge,lit,c=ICE if flow else WINE
    if form=="dummy":
        wood(d,u-8,v-4,u+7,v)
        d.line((u,v-26,u,v-2),INK,7)
        d.line((u,v-26,u,v-2),WOOD,5)
        d.line((u-9,v-19,u+9,v-19),INK,5)
        d.line((u-8,v-18,u+8,v-18),GOLD,2)
        for j in (12,24):d.rounded_rectangle((u-5,v-j-4,u+5,v-j+3),3,c,INK)
    elif form=="drum":
        wood(d,u-7,v-8,u+7,v)
        d.ellipse((u-9,v-23,u+9,v-5),mid,INK)
        d.ellipse((u-7,v-22,u+7,v-9),lit,dark)
        for i in (1,-1):
            d.line((u+i*3,v-4,u-i*6,v-16),dark,3)
            d.line((u+i*3,v-4,u-i*6,v-16),GOLD)
    elif form=="rack":
        d.rectangle((u-8,v-16,u+7,v-1),dark,INK)
        for x in (-5,0,5):
            d.line((u+x,v-24+x//2,u+x,v-3),GOLD,3)
            d.line((u+x,v-22+x//2,u+x,v-18+x//2),c,3)
        wood(d,u-8,v-11,u+7,v)
    else:
        for k in range(3):
            d.rounded_rectangle((u-8,v-k*5-6,u+7,v-k*5),2,edge if k%2 else c,dark)
            d.line((u-5,v-k*5-4,u+3,v-k*5-4),lit)


def plaque(d,x,y,level):
    u=x*16+8;v=y*16
    d.rectangle((u-4,v,u+3,v+15),WOOD,INK)
    wood(d,u-10,v-7,u+10,v+9)
    d.rectangle((u-7,v-5,u+7,v+5),PALE,INK)
    for i in range(level):
        x1=u-2*(level-1)+4*i
        d.line((x1,v-2,x1,v+2),WOOD,2)


def descent(d,flow):
    dark,mid,edge,lit,c=ICE if flow else WINE
    u=120;v=184
    d.rectangle((u-20,v-7,u+20,v+8),dark,INK)
    for i in (-5,-1,3,7):d.line((u-12,v+i,u+12,v+i),edge,2)
    for x in (u-18,u+14):wood(d,x,v-9,x+4,v+9)
    arrow(d,u,v-3,0,1,lit)
    arrow(d,u,v+2,0,1,lit)


LESSONS={
    "dark":["先稳住脚步，等对手出招。","力气再大，也要先让拳头打中目标。",
            "假动作也会露出破绽。看清对方的重心。","把全身的力量集中到最后一击。","拳落之前，先想清楚为何要出拳。"],
    "water":["重心压低，像海上的小舟那样顺势移动。","接住第一阵浪，后面还有第二阵。",
             "脚步一停，连招就断了。","每一拳都给下一拳留下余地。","一阵浪退去时，另一阵浪已经来了。"]}


def level_room(p):
    level=p.data["tower_floor"]
    style=p.data["tower_style"]
    flow=style=="water"
    r=house(p,"",7,DENIM if flow else BAMBOO,[(3,2)]+([(12,2)] if level==5 else []),
            "plank" if flow else "teak",entrance=0)
    r.paint(wall,flow,level)
    r.paint(tatami,flow,level)
    p.points((8,6),(8,7))
    if level<5:
        target=p.warps[1]["to"]["map"]
        portal(p,target,12,3,"up",ICE if flow else WINE,"steps")
        p.warp(target)["trigger"]="up"
    else:
        p.sheets[f"res://assets/emerald/field/armor_{style}_book.png"]=book(flow)
        p.points((8,4))
    left,right=[("rack","pads"),("dummy","drum"),("pads","rack"),("drum","dummy"),("drum","drum")][level-1]
    if flow:left,right=right,left
    for x,y,form in [(2,4 if level%2 else 5,left),(13,8 if level in (1,4) else 6,right)]:
        r.block(x,y,x,y)
        r.paint(training,x,y,form,flow)
    r.plants((2,10),(13,10),kind=1 if flow else 0)
    r.block(2,7,2,7)
    r.paint(plaque,2,7,level)
    rule="胜过门生后，从右上角的楼梯上楼。" if level<5 else "通过师傅的考验后，带着熊徒弟在北墙前按 A 读卷轴。"
    r.read(2,7,p.data["name"]+"　"+LESSONS[style][level-1]+rule)
    if level>1:r.paint(descent,flow)


for branch in ("dark","water"):
    for level in range(1,6):
        interior(f"armor_{branch}_floor_{level}",16,13,"plank" if branch=="water" else "teak")(level_room)
