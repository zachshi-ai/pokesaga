"""Pastoria's pool. A pontoon is a contiguous region with a water
height, not a toggle on two cells at its ends. The same plan produces
every collision entry, the rails, the deck edges and the six views.
"""
from PIL import Image,ImageDraw
import numpy as np
from .plan import cells,adjacent
from .tiles import speckle,surface
from .interiors import hall,indoor,aisle
from .gymnasia import trophies,sign_exit,gym_views
from .galactic import counts

POOL="pastoria_city_gym"
DEEP="#172947";NAVY="#254a65";SKY="#6094b2";LINEN="#e8f6d6";AQUA="#7ae0d3"
PINE="#633e43";SHADE="#804f40";OAK="#ba784b";SUN="#f6be72";GOLD="#ffed9e"
COLOURS=("#ffcc39","#74d06d","#5faffb")
SHADOW=("#b55e28","#2b805d","#2856af")
LAKE=(("#51aec3","#438ca9","#2e7496","#88d6d1","#c3ede2"),
      ("#489fc5","#417fae","#295b87","#7acdcf","#b0f0d9"),
      ("#448bca","#386fb4","#305188","#64b8df","#b3e8f0"))


def areas(*rects):
    return set().union(*(cells(*r) for r in rects))


# Perimeter has a single SOUTH-bound spillway at the end. Walk back
# even before earning the local badge; it never gives early access.
LANDINGS=areas(
    (9,38,17,42),(10,36,12,37),(13,37,15,37), # entry
    (3,33,12,35),(1,33,2,34),(1,5,1,32),(2,5,2,6), # west aisle and sluice
    (5,28,10,30),(3,22,9,24), # Jacky is south, Damian north
    (15,33,23,35),(18,30,23,32), # Caitlyn at the east turnout
    (18,22,21,25),(17,12,23,16),(18,17,20,18), # Erick
    (12,8,20,9),(8,10,11,14),(10,9,11,9), # Walter
    (3,5,5,10),(3,4,5,4),(10,3,16,5),(10,6,11,6),
)-{(11,38),(15,38)}
DECKS=[areas((6,31,7,32),(13,34,14,34),(19,19,20,21),(6,9,7,10)),
       areas((6,25,7,27),(19,26,20,29),(17,10,18,11)),
       areas((10,23,17,24),(6,5,9,6))]
PROMENADE=cells(13,6,13,37)
MOVABLE=set().union(*DECKS)
FIXED=LANDINGS|MOVABLE|PROMENADE
assert not LANDINGS&MOVABLE and sum(map(len,DECKS))==len(MOVABLE)
RETURN_ONLY=PROMENADE-LANDINGS-MOVABLE
RIM=areas((9,38,17,42),(10,3,16,5),(10,6,11,6),(1,5,1,33))
LATERAL=areas((13,34,14,34),(6,9,7,10),(10,23,17,24),(6,5,9,6))
DRAIN=(1,32)


def wet_plan(key,doc):
    m=doc["platinum_gym"]
    if "source_classes" not in m:m["source_classes"]=m["classes"]
    m["classes"]=[[x,y,i]for i,area in enumerate([*DECKS,RETURN_ONLY])for x,y in sorted(area)]
    m["return_lane"]=[list(u) for u in sorted(PROMENADE)]
    for x,y,n in m["buttons"]:
        if (x,y)not in LANDINGS:raise ValueError((key,"stranded button",x,y))
    for n in doc["npcs"]:
        if tuple(n["at"])not in LANDINGS:raise ValueError((key,"stranded trainer",n["at"]))
    ph=doc["physics"]
    blocked=np.ones_like(ph["collision"],int)
    for x,y in FIXED:blocked[y,x]=0
    ph["collision"]=blocked.tolist()
    direction=np.zeros_like(blocked)
    direction[DRAIN[1],DRAIN[0]]=1
    ph["dirblock"]=direction.tolist()
    ph["authored_counters"]=True
    verify(doc)


def terrain(stage):
    return LANDINGS|DECKS[stage%3]|(PROMENADE if stage>=3 else set())


def verify(doc):
    # A player can trigger a control in any order. Check both directions
    # on the graph of (location, water level), including the early exit.
    from collections import defaultdict,deque
    triggers={(x,y):n for x,y,n in doc["platinum_gym"]["buttons"]}
    crowd={tuple(n["at"]) for n in doc["npcs"]}
    for after in (0,3):
        floors=[terrain(i+after)-crowd for i in range(3)]
        exits={(13,42,n)for n in range(3)}
        todo=deque(sorted(exits))
        visited=set(todo)
        back=defaultdict(set)
        while todo:
            x,y,level=current=todo.popleft()
            for a,b in adjacent((x,y)):
                if (a,b)not in floors[level] or (a,b)==DRAIN and y>b:continue
                nxt=(a,b,triggers.get((a,b),level))
                back[nxt].add(current)
                if nxt not in visited:visited.add(nxt);todo.append(nxt)
        reverse=set(exits);todo=deque(sorted(reverse))
        while todo:
            for v in back[todo.popleft()]:
                if v not in reverse:reverse.add(v);todo.append(v)
        if visited-reverse:raise ValueError(("stranded on a pontoon",min(visited-reverse)))
        reached={(a,b)for a,b,_ in visited}
        if set(triggers)-reached:raise ValueError(("unreachable buttons",set(triggers)-reached))
        for loc in crowd:
            if not reached.intersection(adjacent(loc)):raise ValueError(("unreachable instructor",loc))
        if not after and {i for x,y,i in visited if (x,y)==(13,5)}!={2}:raise ValueError("early gym shortcut")


def plank(d,x,y,brass=False,vertical=False):
    u=x*16;v=y*16
    def line(l,t,r,b,c):
        d.line((u+t,v+l,u+b,v+r) if vertical else (u+l,v+t,u+r,v+b),fill=c)
    z=speckle(x,y,818)
    d.rectangle((u,v,u+15,v+15),fill="#c38854" if not brass else "#daa262")
    for k in range(0,16,4):
        line(0,k,15,k,"#955545" if not brass else "#a36646")
        line(0,k+1,15,k+1,SUN if not brass else "#facc7c")
        a=2+(z+k)%7
        line(a,k+3,a+3,k+3,"#af754f")
        if (x+y+k//4)%3==0:
            a=6+k//2
            line(a,k,a,k+3,SHADE)


def button(d,x,y,kind,active=False,arrow=0):
    a=x*16;v=y*16
    dark=SHADOW[kind];col=COLOURS[kind]
    d.rounded_rectangle((a,v,a+15,v+15),3,fill=NAVY,outline=DEEP)
    d.rounded_rectangle((a+1,v,a+14,v+11),2,fill=dark,outline=LINEN if active else DEEP)
    d.rounded_rectangle((a+2,v+1,a+13,v+8),2,fill=col)
    d.line((a+4,v+2,a+10,v+2),fill=LINEN)
    if not arrow:
        for i in range(kind+1):
            v0=v+7-2*i
            d.line((a+4,v0,a+11,v0),fill=DEEP)
    else:
        s=1 if arrow>0 else -1
        for i in range(abs(arrow)):
            u=a+8+(i*5-2 if abs(arrow)==2 else 0)
            d.line((u-s,v+3,u+s,v+5,u-s,v+7),fill=DEEP,width=2)
    counts(d,a+8,v+12,kind+1,col)


def border(d,x,y,area):
    a=x*16;b=y*16
    for dx,dy,box in ((0,-1,(a,b,a+15,b)),(0,1,(a,b+14,a+15,b+14)),
                      (-1,0,(a,b,a,b+15)),(1,0,(a+15,b,a+15,b+15))):
        if (x+dx,y+dy)in area:continue
        d.line(box,fill=PINE,width=2)
        if dy==-1:
            d.line((a,b+1,a+15,b+1),fill=SUN)
            d.line((a+3,b+2,a+4,b+2),fill=SHADE)
        elif dy==1:
            d.line((a,b+13,a+15,b+13),fill=SUN)
        else:
            u=a+1 if dx<0 else a+13
            d.line((u,b,u,b+15),fill=SUN)
        if (dx and (x,y-1)not in area)or(dy and (x-1,y)not in area):
            u=a+12 if dx==1 else a
            v=b+12 if dy==1 else b
            d.rectangle((u,v,u+3,v+3),fill=SHADE,outline=DEEP)
            d.line((u+1,v+1,u+2,v+1),fill=GOLD)


def wave(d,x,y,z,s,quiet=False):
    base,edge,deep,glow,foam=LAKE[s]
    u=x*16;v=y*16
    d.rectangle((u,v,u+15,v+15),fill=base)
    for i in range(1 if quiet else 2):
        a=u+(z//(5+i))%9;b=v+2+i*7+z%4
        d.line((a,b,a+2,b+1,a+5,b+1,a+7,b),fill=edge)
        if i or z%4==1:d.line((a+1,b-1,a+3,b,a+5,b),fill=glow)
        if z%9==0:d.point((a+4,b),fill=foam)


def pontoon_ends(d,cells_open,stage):
    # Matching painted lugs at both banks, including for submerged gaps.
    # They live entirely within the water cell outside the walking surface.
    for i,bridge in enumerate(DECKS):
        for x,y in sorted(bridge):
            a=x*16;v=y*16
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                if (x+dx,y+dy)not in LANDINGS:continue
                u=a+7+dx*5;t=v+7+dy*5
                if dx:d.rectangle((u-2,t-6,u+2,t+6),fill=NAVY,outline=DEEP)
                else:d.rectangle((u-6,t-2,u+6,t+2),fill=NAVY,outline=DEEP)
                for j in range(i+1):
                    du=(2*j-i)*2
                    if dx:d.rectangle((u-1,t+du-1,u+1,t+du+1),fill=COLOURS[i])
                    else:d.rectangle((u+du-1,t-1,u+du+1,t+1),fill=COLOURS[i])


def posts(d,x,y):
    u=x*16+4;v=y*16+4
    d.ellipse((u-2,v+4,u+10,v+9),fill=NAVY)
    d.rectangle((u,v-4,u+8,v+6),fill=OAK,outline=DEEP)
    d.line((u+2,v-2,u+2,v+5),fill=SUN)
    d.ellipse((u,v-6,u+8,v),fill=SUN,outline=PINE)
    d.line((u+2,v-3,u+6,v-3),fill=SHADE)


def life_ring(d,u,v):
    d.ellipse((u-7,v-6,u+7,v+7),fill=DEEP)
    d.ellipse((u-6,v-6,u+6,v+6),outline="#f17d45",width=3)
    for a in (0,90,180,270):
        d.arc((u-6,v-6,u+6,v+6),a-12,a+12,fill=LINEN,width=3)


def paint(pic,p,stage):
    pic.paste(DEEP,(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic)
    level=stage%3
    base,edge,deep,glow,foam=LAKE[level]
    open_floor=terrain(stage)
    # Pool surround and concrete raceway. A window of blue is always
    # water, even when the neighbouring boardwalk is also in shadow.
    d.rectangle((5,9,418,606),fill=NAVY,outline="#101e35")
    for j in range(15,597,16):
        for a in (6,404):
            d.rectangle((a,j,a+13,j+15),fill="#658da4",outline=NAVY)
            d.line((a+2,j+1,a+12,j+1),fill="#b0d6cf")
            if j%80==15:
                d.rectangle((a+1,j+2,a+11,j+13),fill=DEEP)
                for h in (4,7,10):d.line((a+3,j+h,a+9,j+h),fill=SKY)
    for k in range(1,26):
        u=k*16
        d.rectangle((u,12,u+15,42),fill="#6498b4",outline=NAVY)
        d.line((u+1,13,u+14,13),fill=LINEN)
        d.rectangle((u+2,20,u+13,31),fill="#43709b",outline=DEEP)
        d.line((u+3,22,u+11,22),fill=SKY)
        if k%5==3:life_ring(d,u+8,28)
    for y in range(3,38):
        for x in range(1,26):
            a=x*16;v=y*16
            if (x,y)in open_floor:continue
            z=speckle(x,y,p.salt)
            wave(d,x,y,z,level)
            if y==3 or (x,y-1) in open_floor:
                extent=5-level
                d.rectangle((a,v,a+15,v+extent),fill=edge)
                d.line((a,v,a+15,v),fill=deep,width=2)
                if z%4==1:d.line((a+4,v+extent+1,a+8,v+extent+1),fill=foam)
            if (x+1,y) in open_floor:
                d.line((a+15,v,a+15,v+15),fill=deep,width=2)
                d.line((a+13,v+3,a+13,v+12),fill=edge)
            if (x-1,y) in open_floor:d.line((a,v,a,v+15),fill=glow)
            if (x,y+1) in open_floor:d.line((a,v+15,a+15,v+15),fill=glow)
    for x,y in sorted(open_floor):
        a=x*16;v=y*16
        if (x,y)in RIM:
            d.rectangle((a,v,a+15,v+15),fill="#aed4c9",outline="#7ea1a4")
            d.line((a+1,v+14,a+1,v+1,a+14,v+1),fill=LINEN)
        else:plank(d,x,y,(x,y) in MOVABLE or (x,y) in PROMENADE and stage>=3,
                   (x,y) in LATERAL)
    for x,y in sorted(open_floor):border(d,x,y,open_floor)
    for x,y in ((8,4),(22,6),(23,10),(8,17),(4,19),(8,21),(21,20),(17,26),
                (12,27),(5,31),(24,33),(3,32),(18,9),(4,14),(22,24)):
        if (x,y)not in open_floor|FIXED:posts(d,x,y)
    # Return chute: visible downward treads coincide with the direction bit.
    for i in range(4):
        d.line((18,513+i*4,29,513+i*4),fill=OAK,width=2)
        d.line((18,512+i*4,29,512+i*4),fill=SUN)
    for v in (505,515):d.line((20,v,24,v+3,28,v),fill=LINEN,width=2)
    for v in (111,207,303,399):
        d.line((19,v,24,v+4,29,v),fill=SHADE,width=3)
        d.line((19,v,24,v+4,29,v),fill=GOLD)
    pontoon_ends(d,open_floor,stage)
    for x,y,n in p.data["platinum_gym"]["buttons"]:button(d,x,y,n,n==level)
    for x in (6,9,17,20):
        u=x*16
        d.line((u,35,u+15,35),fill=COLOURS[level],width=3)
    for x in (13,21,25):
        v=x*16
        d.rectangle((405,v,418,v+39),fill=NAVY,outline=DEEP)
        for j in range(3):
            a=v+27-12*j
            d.rectangle((407,a,416,a+9),fill=COLOURS[j] if level==j else SHADOW[j],outline=LINEN if level==j else DEEP)
            for n in range(j+1):d.line((409,a+6-n*2,414,a+6-n*2),fill=DEEP)
    if stage>=3:
        for y in range(7,37,3):
            v=y*16
            d.line((211,v+5,216,v+9,221,v+5),fill="#915d42",width=3)
            d.line((211,v+5,216,v+9,221,v+5),fill=LINEN)
    d.rectangle((175,50,256,89),outline=SKY,width=2)
    d.rectangle((178,53,253,86),outline=LINEN)
    for x in (3,7,19,23):
        u=x*16
        d.line((u-12,606,u+24,606),fill=SKY,width=3)
        life_ring(d,u+6,600)
    for x in (9,17):
        a=x*16+(1 if x==9 else 14)
        d.line((a,610,a,686),fill=NAVY,width=3)
        d.line((a,610,a,686),fill=SKY)
        for b in range(614,685,24):
            d.rectangle((a-2,b,a+2,b+5),fill=SKY,outline=NAVY)
            d.line((a-1,b+1,a+1,b+1),fill=LINEN)
    d.rounded_rectangle((188,628,243,666),6,outline=SKY,width=2)
    d.rounded_rectangle((191,631,240,663),4,outline=LINEN)
    for v in range(642,654,5):
        d.line([(a,v+int(2*np.sin((a-194)/3.2))) for a in range(198,234)],fill="#649fb4",width=2)
    trophies(d,p,AQUA)
    sign_exit(d,13,42,NAVY,2)


@hall(POOL,survey=wet_plan)
def basin(p):
    indoor(p,box=(0,0,424,693),disjoint=True)
    aisle(p,[(13,42),(10,40),(11,37),(11,34),(4,34),(8,33),(12,35),(11,37),(13,42)])
    def render(pic):
        frames=[]
        for stage in range(6):
            img=Image.new("RGBA",pic.size)
            paint(img,p,stage)
            frames.append(img)
        pic.paste(gym_views(p,frames,1))
    p.depth.append(render)
