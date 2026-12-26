"""Oreburgh climbing wall and Hearthome theatre. A transition is always
on the painted threshold. Overlaid puzzle states are authored in world
pixels and indexed by the engine's collision state.
"""
import json
import math
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .native import coords,local
from .plan import cells,adjacent,write_json
from .tiles import speckle
from .karst import snug,daylight
from .interiors import hall,indoor
from .caverns import exclude_void
from .vaults import WALLS,brickwork,column,jewel,INK,DARK,GOLD,BRASS,BONE
from .galactic import suites,portal
from .domestic import light

FANTINA="hearthome_city_gym_"
STAGE=FANTINA+"leader_room"
LOBBY=FANTINA+"entrance_room"
PUZZLES=[FANTINA+"trainer_room_1",FANTINA+"trainer_room_2"]
NIGHT="#322445";GAUZE="#b087b9";MAGIC="#6a5691";WINE="#623753"
VIOLET="#9866a5";VIOLET_LIGHT="#dca3cb";POOL="#7ee9db"
TILE="res://assets/street_layers/"


def legacy():
    # Three retired technical maps had returns into empty space below
    # the shared boss scene. Retain their return only, directly at the
    # door used after solving the two rooms in this game.
    for suffix in ("elevator_room_1","trainer_room_1","trainer_room_2"):
        path=local("sinnoh","hearthome_city_dp_gym_"+suffix)
        doc=json.loads(path.read_bytes())
        for w in doc["warps"]:
            if w["to"]["map"]=="sinnoh_"+STAGE:w["to"]["at"]=[4,13]
        write_json(path,doc)


def arrange_room(key,m):
    name=key[7:]
    ph=m["physics"]
    if name==STAGE:
        # These three doors belonged to the other floor plan. Never let
        # the active player leave the gym into a technical map.
        old=[w for w in m["warps"] if "_dp_gym_" in w["to"]["map"]]
        if old:
            m["archived_thresholds"]=old
            m["warps"]=[w for w in m["warps"] if w not in old]
        for n in m["npcs"]:
            if n["local_id"].startswith("LOCALID_BOLLARD_"):
                n["name"]="剧场护栏"
                n["source_script"]="HearthomeGym_Bypass"
        ph["collision"]=[[int(not ((2<=x<=6 and 8<=y<=13) or (1<=x<=7 and 9<=y<=12)
                           or (8<=x<=14 and 9<=y<=10) or (13<=x<=14 and 3<=y<=9)))
                           for x in range(32)] for y in range(32)]
        m["spawn"]=[4,12]
    elif name in PUZZLES:
        n=1+PUZZLES.index(name)
        m["spawn"]=[8,9] if n==1 else [14,21]
        people={tuple(a["at"]) for a in m["npcs"]}
        no_hint=people|{(x,y-1)for x,y in people}|{tuple(w["at"]) for w in m["warps"]}
        no_hint.add(tuple(m["spawn"]))
        g=m["platinum_gym"]
        g["clues"]=[[x,y] for x,y in g["clues"] if (x,y) not in no_hint]
    exclude_void(m,single=True)
    if name in PUZZLES:
        b=np.asarray(ph["collision"],bool)
        for x,y in people:b[y,x]=True
        labels,_=ndimage.label(~b)
        x,y=m["spawn"]
        if not labels[y,x] or any(labels[b,a]!=labels[y,x] for a,b in g["clues"]):
            raise ValueError((key,"unreachable hint"))


def gym_views(p,phases,start=0,pieces=None):
    # 'phases' contains full-size floors in collision-state order.
    # Keep the starting frame as the base street image, never duplicate it.
    views=[];sprites={}
    p.room_layers={}
    for i,pic in enumerate(phases):
        tag=p.id+"-state"+str(i)+".png"
        if i!=start:
            p.room_layers[tag]=pic
            views.append(TILE+tag)
        else:views.append("")
    for name,pic in (pieces or {}).items():
        tag=p.id+"-icon-"+name+".png"
        p.room_layers[tag]=pic
        sprites[name]=TILE+tag
    p.art["gym_floor"]={"views":views,"start":start,"pieces":sprites}
    return phases[start]


def panel(d,u,v,emblem,c):
    # Inlaid, readable even at a one-pixel scale. There are no letters.
    d.rounded_rectangle((u+1,v+1,u+14,v+14),3,fill=NIGHT,outline="#e3dfb4")
    if emblem in ("circle","sun","moon","donut"):
        r=3 if emblem=="sun"else 4
        d.ellipse((u+8-r,v+8-r,u+8+r,v+8+r),fill=c)
        if emblem=="sun":
            for a,b in ((0,5),(5,0),(0,-5),(-5,0),(3,3),(-3,3),(3,-3),(-3,-3)):
                d.point((u+8+a,v+8+b),fill=BONE)
        if emblem=="moon":d.ellipse((u+7,v+2,u+13,v+10),fill=NIGHT)
        if emblem=="donut":d.ellipse((u+6,v+6,u+10,v+10),fill=NIGHT)
    elif emblem=="square":d.rectangle((u+4,v+4,u+11,v+11),fill=c)
    else:
        shape={"triangle":[(3,11),(8,4),(12,11)],
               "star":[(8,3),(9,6),(13,6),(10,9),(11,12),(8,10),(4,12),(5,9),(3,6),(6,6)],
               "heart":[(4,4),(6,4),(8,6),(10,4),(12,4),(12,8),(8,12),(3,7)]}[emblem]
        d.polygon([(u+x,v+y)for x,y in shape],fill=c)


def token(shape):
    img=Image.new("RGBA",(16,16))
    panel(ImageDraw.Draw(img),0,0,shape,POOL)
    return img


def draw_statue(d,x,y,colour=BONE):
    a=x*16;t=y*16
    d.ellipse((a-2,t+8,a+17,t+15),fill="#4e424e")
    d.rectangle((a,t+5,a+15,t+13),fill="#78737f",outline=INK)
    d.line((a+1,t+6,a+14,t+6),fill="#d4c9b2")
    d.rectangle((a+3,t+7,a+12,t+10),fill="#c89247",outline=INK)
    d.line((a+5,t+8,a+10,t+8),fill=BONE)
    d.ellipse((a+1,t-9,a+14,t+4),fill="#b8b2aa",outline=INK)
    d.line((a+4,t-6,a+7,t-7),fill="#ffebca",width=2)
    d.line((a+2,t-2,a+13,t-2),fill="#665e68",width=2)
    jewel(d,a+8,t-2,colour)


def trophies(d,p,colour=BONE):
    for ob in p.objects:
        if ob.get("source_script","").endswith("GymStatue"):draw_statue(d,*ob["at"],colour)


def sign_exit(d,x,y,c,arrows=1):
    u=x*16;v=y*16
    d.rectangle((u-1,v,u+16,v+15),fill=c,outline=INK)
    for a in (u+1,u+14):d.line((a,v+2,a,v+13),fill=BRASS)
    for i in (4,9)if arrows==2 else (6,):d.line((u+4,v+i,u+8,v+i+4,u+12,v+i),fill=BONE,width=2)


def arch(d,x,y,symbol=None):
    a=x*16;v=y*16
    d.rounded_rectangle((a-6,v-19,a+21,v+15),6,fill=MAGIC,outline=NIGHT)
    d.rounded_rectangle((a-2,v-14,a+17,v+15),4,fill=DARK,outline=GAUZE)
    for i in (a-5,a+18):
        d.rectangle((i,v-11,i+3,v+15),fill=VIOLET,outline=NIGHT)
        d.line((i+1,v-9,i+1,v+12),fill=GAUZE)
        d.rectangle((i-1,v+11,i+4,v+15),fill=GOLD,outline=NIGHT)
    d.rectangle((a,v,a+15,v+15),fill=NIGHT)
    d.line((a+1,v+13,a+14,v+13),fill=GAUZE)
    if symbol is None:jewel(d,a+8,v-12,BONE)
    else:panel(d,a,v-16,symbol,POOL)
    d.line((a+4,v+9,a+8,v+6,a+12,v+9),fill=BRASS,width=2)


def velvet(d,u,v,w=12):
    d.line((u-2,v,u+w+1,v),fill=NIGHT,width=4)
    d.line((u-2,v-1,u+w+1,v-1),fill=BRASS)
    for j in range(w):
        h=17+int(3*math.sin(3.14*j/w))
        d.line((u+j,v+1,u+j,v+h),fill=("#502842","#9b395d","#bf5366","#7b354f")[j%4])
        d.point((u+j,v+h),fill=BRASS)


def theatre(pic,p,style):
    pic.paste(DARK,(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic)
    g=coords(p.dry)
    # The maze is made of low upholstered rails, not a field of upright
    # blocks. Tops and brass end posts sit exactly on the solid cells.
    minx=min(x for x,y in g);maxx=max(x for x,y in g)
    miny=min(y for x,y in g);maxy=max(y for x,y in g)
    l=minx*16;t=miny*16;r=maxx*16+15;b=maxy*16+15
    c=("#211e38","#342749","#4a3862","#72507c","#ae78a4")
    d.rounded_rectangle((l-10,t-35,r+10,b+10),5,fill=c[2],outline=c[0])
    brickwork(d,(l-9,t-31,r+9,t-1),c)
    for h in (-32,-28,-2):d.line((l-8,t+h,r+8,t+h),fill=BRASS if h==-28 else c[0])
    for a in (l-9,r+8):
        d.line((a,t-30,a,b+7),fill=NIGHT,width=2)
        d.line((a+(-2 if a>r else 2),t,a+(-2 if a>r else 2),b+7),fill=VIOLET)
    for y in range(miny,maxy+1):
        for x in range(minx,maxx+1):
            u=x*16;v=y*16
            if (x,y) in g:
                d.rectangle((u,v,u+15,v+15),fill="#80668e" if style=="clue" else "#a37789")
                for dx,dy in ((4,4),(12,12)):
                    d.line((u+dx-1,v+dy,u+dx+1,v+dy),fill="#916e96")
                if (x,y-1) not in g:
                    d.line((u,v+1,u+15,v+1),fill=c[2],width=3)
                    d.line((u,v+3,u+15,v+3),fill=c[3])
                if (x-1,y)not in g:d.line((u,v,u,v+15),fill=c[2])
                if (x+1,y)not in g:d.line((u+15,v,u+15,v+15),fill=c[4])
                if (x,y+1)not in g:d.line((u,v+15,u+15,v+15),fill=c[1])
            elif style=="clue":
                d.rectangle((u,v,u+15,v+15),fill=c[1])
                if (x,y-1) in g or y==miny:
                    d.rectangle((u,v,u+15,v+4),fill=c[3])
                    d.line((u,v+1,u+15,v+1),fill=GAUZE)
                    if (x-1,y) in g or (x+1,y) in g or x==minx:
                        d.rectangle((u+5,v,u+10,v+6),fill=c[0])
                        d.rectangle((u+6,v+1,u+9,v+3),fill=BRASS)
                for i,dx in ((0,-1),(14,1)):
                    if (x+dx,y) in g:
                        d.line((u+i,v+1,u+i,v+14),fill=c[3],width=2)
                        d.line((u+i,v+2,u+i,v+13),fill=c[4])
                if (x,y+1) in g:
                    d.line((u,v+13,u+15,v+13),fill=VIOLET)
                    d.line((u,v+15,u+15,v+15),fill=c[0])
            else:
                d.rectangle((u,v,u+15,v+15),fill=NIGHT)
    if style=="clue":
        m=p.data["platinum_gym"]
        for x,y,kind in m["doors"]:arch(d,x,y,kind)
        if len(m["doors"])>3:
            for x in (1,22):seating(d,x,19,6,4)
        for a in (l+3,r-15):velvet(d,a,t-24)
        for x,y in g:
            if (x-1,y) not in g and (x,y-1)not in g and y>miny+1:
                if (x-1,y-1) not in g:jewel(d,x*16-6,y*16-7,VIOLET_LIGHT)
        gym_views(p,[pic],pieces={s:token(s)for x,y,s in m["doors"]})
    if style=="lead":
        # Balcony and a proscenium spanning the hall, the west lobby
        # and the musicians' box. The bright passage is the side exit.
        brickwork(d,(16,48,207,127),c)
        brickwork(d,(112,121,207,143),c)
        for a in (16,114,159):velvet(d,a,49,42 if a!=16 else 92)
        for a in (138,179):
            column(d,a,140,70,c)
            jewel(d,a,98,BRASS)
        d.rounded_rectangle((48,68,95,100),7,fill=NIGHT,outline=BRASS,width=2)
        d.ellipse((60,71,83,95),fill="#d8ad9c",outline=VIOLET_LIGHT)
        d.ellipse((66,69,86,90),fill=NIGHT)
        jewel(d,81,80,POOL)
        seating(d,9,11,5,3)
        for x in (2,6):
            column(d,x*16+8,127,62,c)
            light(d,x*16+8,108,GAUZE)
        brickwork(d,(48,99,95,126),c)
        velvet(d,48,99,48)
        for j in (21,24,27):
            d.ellipse((72-j,168-j//2,72+j,168+j//2),outline=BRASS if j==24 else WINE)
        d.line((128,159,217,159,217,66),fill=VIOLET,width=2)
        for y in (5,6,7):jewel(d,201,y*16+7,VIOLET_LIGHT)
        portal(d,14,3,2,POOL)
    if style=="lobby":
        seating(d,8,5,4,4)
        arch(d,4,2)
        for a in (28,103,137):velvet(d,a,23,14)
        portal(d,11,3,2,POOL)
        for x in (2,4,6):jewel(d,x*16+8,84,GOLD)
        trophies(d,p,VIOLET_LIGHT)
    for w in p.warps:
        if w["trigger"]=="down":sign_exit(d,*w["at"],WINE,2)


@hall(" ".join([STAGE,LOBBY,*PUZZLES]),survey=arrange_room)
def atelier(p):
    indoor(p,disjoint=True)
    snug(p,pad=(1,3,1,1))
    suites(p)
    p.depth.append(lambda pic:theatre(pic,p,"clue" if p.id[7:] in PUZZLES else "lead" if p.id[7:]==STAGE else "lobby"))


def seating(d,x,y,w,h):
    # Tiered seats beyond the stage. The trim lies on the outer edge;
    # no seats project onto the playable carpet.
    l=x*16;t=y*16
    d.rectangle((l,t,l+w*16-1,t+h*16-1),fill="#2b213f",outline=NIGHT)
    for i in range(h):
        b=t+i*16
        for j in range(w):
            a=l+j*16
            d.rounded_rectangle((a+2,b+2,a+13,b+13),2,fill="#703952",outline=NIGHT)
            d.rectangle((a+3,b+3,a+12,b+8),fill="#9e485c",outline="#4f2941")
            d.line((a+4,b+4,a+10,b+4),fill="#c76167")
            d.line((a+4,b+10,a+11,b+10),fill="#984962")
    d.line((l,t,l+w*16-1,t),fill=GOLD)
    d.line((l,t+1,l+w*16-1,t+1),fill="#624152")


def outcrop(d,u,v,z):
    d.rectangle((u,v,u+15,v+15),fill="#6a4740")
    for a,b,r,h in ((0,3,8,9),(6,2,15,10),(1,7,12,15)):
        l=u+a;t=v+b;r=u+r;y=v+h
        d.polygon([(l,t+2),(l+3,t-2),(r-2,t-1),(r,t+3),(r-2,y),(l+2,y-1)],
                  fill="#a56548" if z%4 else "#a57955",outline="#5b4345")
        d.line((l+1,t+2,l+3,t-1,r-2,t),fill="#de995f",width=2)
        d.line((r-1,t+3,r-3,y-1,l+2,y-2),fill="#844738")
    if z%4==1:jewel(d,u+8,v+8,"#b3e1dd")


def flights(d,x,y,right,bottom,shade="#b67c56"):
    l=x*16;t=y*16;r=right*16+15;b=bottom*16+15
    d.rectangle((l,t,r,b),fill=INK)
    for v in range(t,b,4):
        d.rectangle((l+2,v+1,r-2,v+3),fill=shade)
        d.line((l+2,v+1,r-2,v+1),fill="#f1c48e")
    for a in (l,r-1):
        d.line((a,t,a,b),fill="#623f39",width=2)
        d.line((a,t,a,b),fill="#d8964d")
        for v in (t,b-2):d.rectangle((a,v,a+1,v+1),fill=BONE)


def handrail(d,u,t,b):
    for a,c in ((0,INK),(1,"#916044"),(2,BRASS),(4,INK)):
        d.line((u+a,t,u+a,b),fill=c)
    for v in range(t+2,b,9):
        d.rectangle((u-1,v,u+5,v+4),fill="#996547",outline=INK)
        d.line((u,v+1,u+4,v+1),fill=BRASS)


@hall("oreburgh_city_gym",survey=arrange_room)
def excavation(p):
    from .vaults import chamber_box
    from .adits import beam
    indoor(p)
    snug(p,pad=(2,3,2,1))
    suites(p)
    def draw(pic):
        chamber_box(pic,p,"rust")
        d=ImageDraw.Draw(pic)
        # The coal deck, plateau and quarry floor read as three levels.
        for y in range(3,25):
            for x in range(1,11):
                u=x*16;v=y*16
                z=speckle(x,y,55)
                if p.fixed[y,x]:
                    outcrop(d,u,v,z)
                elif y<15 or (x<=2 and y<=18):
                    base="#c28f64" if 3<=x<=7 and y<9 else "#b9845b"
                    d.rectangle((u,v,u+15,v+15),fill=base)
                    for j in range(z%4+1):
                        a=u+(z+j*7)%13;b=v+(z//11+j*5)%15
                        d.line((a,b,a+1,b),fill="#ddab78")
                        d.line((a+1,b+1,a+2,b+1),fill="#9b624d")
        for a in (20,148):
            column(d,a,47,29,WALLS["rust"])
            jewel(d,a,32,BONE)
        for y in (6,8):flights(d,5,y,5,y)
        flights(d,9,11,9,11)
        flights(d,5,13,5,14)
        flights(d,2,19,2,20)
        # The one-way ledges follow the engine's four directional bits.
        for y,row in enumerate(p.data["physics"]["dirblock"]):
            for x,bit in enumerate(row):
                if bit in (4,8):handrail(d,16*x+(13 if bit==8 else -2),y*16,y*16+15)
        d.rectangle((51,49,124,94),outline="#955447",width=2)
        d.rectangle((53,51,122,92),outline="#efc27a")
        for j in range(3):
            for s in (-1,1):
                jewel(d,88+(17+j*10)*s,32,BRASS if j%2==0 else "#6dd8d4")
        for h in (15,16,17):
            for u in range(64,128,4):
                v=h*16
                d.rectangle((u,v,u+3,v+15),fill="#b8744c",outline="#875042")
                d.line((u+1,v,u+1,v+15),fill="#d79657")
        for a in (65,125):
            d.line((a,240,a,287),fill="#494754",width=3)
            d.line((a,240,a,287),fill="#c2ad8c")
        trophies(d,p,"#f39a53")
        sign_exit(d,5,24,"#a45642",2)
    p.depth.append(draw)


GARDEN=("#214046","#245c4b","#338259","#67a74c","#91cf65","#d9e676")
BLOOMS=(("#a44057","#eb7060","#ffae77"),("#b86d3b","#f6b238","#ffea90"),
        ("#347466","#81cccb","#d6ffdf"),("#7e508a","#c47fbc","#f8bbdf"))


def florets(d,u,v,colour=0):
    ink,petal,high=BLOOMS[colour]
    d.ellipse((u-4,v-3,u+4,v+4),fill=GARDEN[1])
    for a,b in ((-2,0),(0,2),(2,0),(0,-2)):
        d.rectangle((u+a-1,v+b-1,u+a+1,v+b+1),fill=petal)
        d.line((u+a-1,v+b-1,u+a,v+b-1),fill=high)
        d.line((u+a-1,v+b+1,u+a+1,v+b+1),fill=ink)
    d.rectangle((u-1,v-1,u+1,v+1),fill="#fae474")
    d.point((u-1,v-1),fill=BONE)


def privet(d,x,y,z,colour=None):
    a=x*16;b=y*16
    low,base,green,middle,light,high=GARDEN
    d.rectangle((a,b,a+15,b+15),fill=base)
    d.rectangle((a,b+12,a+15,b+15),fill=low)
    for i in (0,4,8,12):
        u=a+i;t=b+13-z%2
        d.line((u,t,u+2,t+1,u+4,t),fill=green)
    for i,j in ((10,8),(4,9),(13,4),(3,4),(8,3)):
        u=a+i;t=b+j
        d.ellipse((u-4,t-3,u+4,t+4),fill=green)
        d.ellipse((u-4,t-3,u+4,t+2),fill=middle)
        d.arc((u-3,t-2,u+3,t+4),190,300,fill=light,width=2)
        if (j+z)%3==0:d.line((u,t-2,u+1,t-3),fill=high)
    if colour!=None:
        for i in (-1,1):florets(d,a+8+i*4,b+6+(z%5-2)*i,colour)


def greenhouse(d,x,y,w):
    l=x*16;v=y*16;r=l+w*16-1
    d.rectangle((l,v-31,r,v-1),fill=GARDEN[1],outline=DARK)
    for u in range(l,r,16):
        d.rectangle((u+1,v-27,u+14,v-9),fill="#7bc3b4",outline=GARDEN[0])
        d.line((u+2,v-26,u+13,v-26),fill="#beebcb")
        d.line((u+3,v-16,u+10,v-23),fill="#9cdabe",width=2)
        d.line((u+1,v-18,u+14,v-18),fill=GARDEN[1])
        d.line((u+8,v-27,u+8,v-9),fill=GARDEN[1])
        for j in range(5):
            a=u+j*3;t=v-6-speckle(a,j,18)%7
            d.line((a+1,t,a+2,v-5),fill=GARDEN[2],width=3)
            d.line((a,t,a+1,t+2),fill=GARDEN[4])
    for j,c in ((-30,"#a06148"),(-29,"#e1af70"),(-6,"#9a583e"),(-5,"#de9957"),(-3,"#a06148")):
        d.line((l+1,v+j,r-1,v+j),fill=c)
    for u in range(l,r,48):
        d.rectangle((u,v-30,u+3,v-1),fill="#8e714c",outline=GARDEN[0])
        d.line((u+1,v-26,u+1,v-2),fill="#ddb86a")
        jewel(d,u+2,v-17,GARDEN[5])


def clock_state(p,i):
    m=p.data["platinum_gym"]
    g=p.dry.copy()
    g[7:20,5:18]=np.array(m["states"][i]).reshape((13,13))==0
    g[19,1:22]&=~np.array(m["fountain"][i],bool)
    return coords(g)


def flower_clock(pic,p,i):
    from .tiles import surface,joined
    from .tidepool import wave,plank,border
    d=ImageDraw.Draw(pic)
    pic.paste("#19303b",(0,0,pic.width,pic.height))
    frame=(9,10,358,454)
    d.rounded_rectangle(frame,7,fill="#325746",outline=INK,width=2)
    d.rounded_rectangle((13,14,354,451),6,fill="#68854c",outline="#baad61")
    greenhouse(d,1,3,21)
    ground=clock_state(p,i)
    arms=cells(5,7,17,19)&ground
    wheel=(11*16+8,13*16+8)
    u,v=wheel
    def path(x,y):
        return (abs(x-11)<=1 and y>=21) or (y==21 and 4<=x<=18) or (x==11 and y==20) or (x==11 and y==6)
    for y in range(3,28):
        for x in range(1,22):
            a=x*16;b=y*16;z=speckle(x,y,p.salt)
            if (x,y) in ground:
                if path(x,y):
                    edge=sum(1<<j for j,(x1,y1)in enumerate(adjacent((x,y)))if not path(x1,y1))
                    pic.paste(joined("trail","lawn",edge,0,z%4),(a,b))
                else:pic.paste(surface("lawn",z%4),(a,b))
                if not path(x,y) and z%3==1:
                    d.line((a+3,b+4,a+5,b+6,a+7,b+4),fill="#5da552")
                if (x,y-1)not in ground:d.line((a,b,a+15,b),fill=GARDEN[2],width=2)
            elif y==19 and x not in range(5,18):
                wave(d,x,y,z,0)
                if x in (2,3,19,20):
                    d.ellipse((a+2,b+6,a+14,b+13),outline="#a9eae2")
                    d.line((a+4,b+9,a+5,b+4,a+8,b+2,a+11,b+5,a+12,b+9),fill="#d5f2e6",width=2)
                    d.line((a+8,b+1,a+8,b+8),fill="#ffffff")
            elif (x,y) in ((8,25),(14,25)):
                pic.paste(surface("lawn",z%4),(a,b))
            elif abs(x-11)<=6 and abs(y-13)<=6:
                privet(d,x,y,z)
            else:
                rose=((x//4+y//8)%4 if y<9 or y>18 or z%3==0 else None)
                privet(d,x,y,z,rose)
    # Rings of flowers are set out on the dial, not sprinkled on grass.
    for r,c in ((102,GARDEN[0]),(101,BRASS),(99,GARDEN[1]),(96,GARDEN[0]),(65,GARDEN[1]),
                (60,GARDEN[4]),(42,GARDEN[0])):
        d.ellipse((u-r,v-r,u+r,v+r),outline=c,width=2)
    for k,(r,count) in enumerate(((24,16),(36,24),(49,28),(55,34),(72,46),(84,54),(92,60))):
        for j in range(count):
            angle=math.tau*(j+0.5*(k%2))/count
            a=u+round(r*math.cos(angle));b=v+round(r*math.sin(angle))
            colour=(0 if k in (1,2)else 1 if k in (0,3)else (j*12//count)%2+2 if k==4 else 0 if k==5 else 1)
            florets(d,a,b,colour)
    for j in range(12):
        ang=math.tau*j/12
        a=u+round(89*math.sin(ang));b=v-round(89*math.cos(ang))
        d.ellipse((a-7,b-7,a+7,b+7),fill=INK,outline=BRASS)
        jewel(d,a,b,BONE if j%3==0 else GARDEN[4])
    for x,y in sorted(arms):
        plank(d,x,y,True,y==13 and x!=11)
    for x,y in sorted(arms):
        border(d,x,y,ground)
    if i:
        d.ellipse((u-10,v-10,u+10,v+10),fill="#a25c44",outline=INK,width=2)
        d.ellipse((u-7,v-7,u+7,v+7),fill=BRASS,outline=BONE)
        jewel(d,u,v,"#c74558")
    else:
        for j in range(8):
            a=u+round(8*math.cos(math.tau*j/8));b=v+round(8*math.sin(math.tau*j/8))
            d.ellipse((a-5,b-5,a+5,b+5),fill="#e2595b",outline="#874251")
        d.ellipse((u-6,v-6,u+6,v+6),fill="#ffe67b",outline="#9c6740")
    # Direction toward the next speaker. A completed garden has an
    # unmarked through route back to the public vestibule.
    if i in (1,2,3):
        dx,dy=((1,0),(-1,0),(0,-1))[i-1]
        for k in (32,62,85):
            a=u+dx*k;b=v+dy*k
            line=[(a-2*dx-4*dy,b-2*dy+4*dx),(a+2*dx,b+2*dy),(a-2*dx+4*dy,b-2*dy-4*dx)]
            d.line(line,fill="#85543c",width=4)
            d.line(line,fill=BONE,width=2)
    for x in (1,21):florets(d,x*16+8,3*16+5,3)
    # The greenhouse dais and the three waiting spots have the same
    # scalloped edging, clear of any flower a character cannot step on.
    for x,y,col in ((11,4,1),(2,7,2),(14,22,0),(20,17,3)):
        u=x*16+8;v=y*16+10
        r=19 if y==4 else 8
        for i,c in enumerate(("#538b59","#edd384")):
            d.ellipse((u-r+i,v-r//2+i,u+r-i,v+r//2-i),outline=c)
    trophies(d,p,GARDEN[5])
    sign_exit(d,11,27,GARDEN[1],2)


@hall("eterna_city_gym",survey=arrange_room)
def garland(p):
    indoor(p,box=(8,9,360,457),disjoint=True)
    p.linking([(11,27),(11,25),(11,22),(13,22),(18,21),(20,23),(20,26),
               (11,26),(4,26),(4,21),(10,21),(11,19),(11,22),(9,24),(10,25),(11,27)])
    def render(pic):
        views=[]
        for i in range(5):
            layer=Image.new("RGBA",pic.size)
            flower_clock(layer,p,i)
            views.append(layer)
        pic.paste(gym_views(p,views))
    p.depth.append(render)
