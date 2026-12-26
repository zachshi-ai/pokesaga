"""Sunyshore rotary bridges. Paint only the open spokes at an
axis. The brass machinery lies below the green enamel walkways.
"""
import math
from PIL import Image,ImageDraw
import numpy as np
from .plan import cells,adjacent
from .native import coords
from .interiors import hall,indoor
from .gymnasia import gym_views,trophies,sign_exit
from .caverns import exclude_void
from .galactic import DARK
from .galactic import bulkhead,INDUSTRY,AZURE,GOLD,OUT,DEEP,SUN,STEEL,PALE,GRAPHITE,projection
from .tidepool import button
from .gatehouses import bore
from .domestic import ICE

SUNNY="sunyshore_city_gym_room_"
INK="#16213a";BASE="#24304e";SUNK="#2d4161";LIT="#496181"
COPPER="#a56348";STAMP="#b57b42";GOLDEN="#edaf50";GLINT="#ffeb9e"
SEA="#437582";EDGE="#21576e";LANE="#58a3a1";LIGHT="#94d2be"
BRACES={1:[(5,13),(11,4)],2:[(14,20)],3:[(8,23)]}
HUBS={1:[(x,8) for x in (3,8,13)],
      2:[(x,y)for y in (8,13)for x in (6,11)],
      3:[(x,y)for y in (8,13,18)for x in (6,11,16)]}


def armature(k,m):
    exclude_void(m,single=True)
    spec=m["platinum_gym"]
    grid=m["physics"]["collision"]
    m["physics"]["authored_counters"]=True
    fixtures=m["objects"]
    fixtures[:]=[ob for ob in fixtures if not ob["source_script"].startswith("SunyshoreGym_")]
    for i,(x,y) in enumerate(BRACES[int(k[-1])]):
        if not grid[y][x]:raise ValueError((k,x,y,"occupied handwheel"))
        fixtures.append({"at":[x,y],"kind":"sign","source_script":"SunyshoreGym_"+("Return" if i else "Rewind"),
                         "source_facing":"BG_EVENT_DIR_ALL","baked":True})
    # A hub stays walkable through all four positions; the same cannot
    # be assumed for any spoke. Validate each trigger and NPC anchor.
    for i in range(4):
        walking,_=rotation(np.array(grid)==0,spec,i)
        for n in m["npcs"]+m["warps"]:
            if tuple(n["at"])not in walking:raise ValueError((k,n["at"],i,"no base"))


def rotation(base,m,turn):
    free=base.copy()
    spots=set()
    for i,(l,t,w,h) in enumerate(m["regions"]):
        free[t:t+h,l:l+w]=i not in m["states"][turn]
        spots.update(cells(l,t,l+w-1,t+h-1))
    return coords(free),spots


def cog(d,u,v,r,turn,cold=False):
    shadow="#3c435b" if cold else "#643d3e"
    low="#516888" if cold else "#895142"
    mid="#6687a0" if cold else "#b57246"
    high="#91a9b9" if cold else "#df9951"
    teeth=14 if r>=31 else 9
    contour=[]
    for i in range(teeth):
        for step,rate in ((0,.84),(.12,.84),(.2,1),(.61,1),(.68,.84)):
            a=math.tau*(i+step)/teeth+turn*math.pi/7
            contour.append((u+round(r*math.sin(a)*rate),v+round(r*math.cos(a)*rate)))
    d.polygon([(a,b+3)for a,b in contour],fill=shadow,outline=INK)
    d.polygon(contour,fill=mid,outline=INK)
    d.line(contour+[contour[0]],fill=high)
    for s,fill in ((.84,shadow),(.8,high),(.72,low),(.67,shadow),(.59,SUNK)):
        k=int(r*s);d.ellipse((u-k,v-k,u+k,v+k),fill=fill)
    for i in range(7):
        a=math.tau*i/7+turn*math.pi/7
        x=u+round(math.sin(a)*r*.65);y=v+round(math.cos(a)*r*.65)
        d.line((u,v,x,y),fill=INK,width=7)
        d.line((u,v,x,y),fill=low,width=5)
        d.line((u,v-1,x,y-1),fill=mid,width=3)
        if r>27:d.rectangle((x-1,y-1,x+1,y+1),fill=high,outline=shadow)
    d.ellipse((u-11,v-11,u+11,v+11),fill=low,outline=INK,width=2)


def rim(d,x,y,area,c,hi):
    u=x*16;v=y*16
    for other,line in zip(adjacent((x,y)),((u,v,u+15,v),(u+15,v,u+15,v+15),
                                           (u,v+15,u+15,v+15),(u,v,u,v+15))):
        if other in area:continue
        d.line(line,fill=INK,width=3)
        dx=x-other[0];dy=y-other[1]
        l,t,r,b=line
        d.line((l+dx,t+dy,r+dx,b+dy),fill=c,width=2)
        d.line((l+dx*2,t+dy*2,r+dx*2,b+dy*2),fill=hi)


def pit(d,l,t,r,b):
    d.rectangle((l,t,r,b),fill=BASE,outline=INK,width=3)
    for a in range(l+5,r-16,28):
        d.line((a,t,a,b),fill=INK,width=4)
        d.line((a-1,t,a-1,b),fill=SUNK)
    for v in range(t+9,b-4,18):
        d.line((l+2,v,r-2,v),fill=INK,width=3)
        for j in range(l+2,r-26,28):
            d.line((j,v-1,j+11,v-9,j+23,v-1),fill=SUNK,width=2)
            d.line((j+6,v,j+16,v),fill="#3c637b")
    for x in (l+2,r-2):
        d.line((x,t,x,b),fill=GRAPHITE,width=3)
        d.line((x,t+4,x,b-3),fill=STEEL)
        for v in range(t+6,b-1,28):d.line((x,v,x,v+6),fill=AZURE,width=2)


def wheel(d,x,y):
    u=x*16+8;v=y*16+6
    d.rounded_rectangle((u-8,v-11,u+7,v+9),2,fill=GRAPHITE,outline=INK)
    d.line((u-6,v-10,u+5,v-10),fill=STEEL)
    d.ellipse((u-6,v-7,u+5,v+4),fill=BASE,outline=INK)
    d.arc((u-5,v-6,u+4,v+3),215,502,fill=GLINT,width=2)
    d.polygon([(u-6,v-1),(u-6,v-6),(u-1,v-4)],fill=GOLDEN)
    d.line((u-3,v+7,u+3,v+7),fill=AZURE)


def platform(d,deck,rails,solid,raised=True):
    for x,y in sorted(deck):
        a=x*16;v=y*16
        if raised and (x,y+1)not in deck:
            d.rectangle((a,v+16,a+15,v+20),fill=BASE,outline=INK)
            d.line((a+2,v+17,a+13,v+17),fill=LIT)
            d.line((a+3,v+19,a+7,v+19),fill=COPPER)
        if (x,y) in rails:
            d.rectangle((a,v,a+15,v+15),fill=LANE)
            if (x,y-1)not in deck or (x,y+1)not in deck:
                d.line((a,v+6,a+15,v+6),fill=SEA)
                d.line((a,v+7,a+15,v+7),fill=LIGHT)
            else:
                d.line((a+6,v,a+6,v+15),fill=SEA)
                d.line((a+7,v,a+7,v+15),fill=LIGHT)
        else:
            d.rectangle((a,v,a+15,v+15),fill="#97abba",outline="#6e869a")
            d.line((a+1,v+14,a+1,v+1,a+14,v+1),fill="#bcd3d0")
            for u in (a+3,a+12):d.point((u,v+3),fill=GRAPHITE)
    for x,y in sorted(deck):
        if (x,y) in solid:rim(d,x,y,deck,GRAPHITE,SUN)
        else:rim(d,x,y,deck,EDGE,LIGHT)


def lightstrip(d,l,b,r,c):
    d.line((l,b,r,b),fill=OUT,width=4)
    d.line((l,b,r,b),fill=c,width=2)
    for x in range(l+5,r-6,18):d.line((x,b,x+2,b),fill=PALE)


def tower(pic,p,n,turn):
    pic.paste(DARK,(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic);spec=p.data["platinum_gym"]
    deck,rails=rotation(p.dry,spec,turn)
    right,bottom={1:(15,14),2:(16,21),3:(21,25)}[n]
    l=16;t=48;r=right*16+15;b=bottom*16+15
    pit(d,l-10,t,r+10,b+8)
    bulkhead(d,l,t-1,r-l+1,32,INDUSTRY)
    if n==1:
        projection(d,1,2,4)
        projection(d,12,2,4)
    if n==2:
        cog(d,236,297,29,(turn+2)%4,True)
    if n==3:
        projection(d,8,2,7)
        lightstrip(d,45,24,98,AZURE)
        lightstrip(d,268,24,309,AZURE)
    for i,(x,y) in enumerate(HUBS[n]):cog(d,x*16+8,y*16+8,37,turn if i%2 else -turn,i%2)
    rails.update(HUBS[n])
    platform(d,deck,rails,deck-rails)
    for x,y in HUBS[n]:
        u=x*16+8;v=y*16+8
        d.ellipse((u-7,v-7,u+7,v+7),fill=SEA,outline=EDGE)
        d.ellipse((u-4,v-4,u+4,v+4),fill=LIGHT,outline=EDGE)
        # Trace every connected direction across the hub.
        for a,b in adjacent((x,y)):
            if (a,b)in deck:
                dx=a-x;dy=b-y
                d.line((u,v,u+8*dx,v+8*dy),fill=EDGE,width=3)
                d.line((u,v,u+8*dx,v+8*dy),fill=PALE)
    for x,y,jump in spec["buttons"]:
        button(d,x,y,{1:2,2:0,-1:1}[jump],False,jump)
    for x,y in BRACES[n]:wheel(d,x,y)
    for x,y in [(4,13),(12,13)]if n==2 else []:
        if (x,y)in deck:d.rectangle((x*16+6,y*16+6,x*16+9,y*16+9),fill=GLINT)
    if n==1:lightstrip(d,181,182,246,AZURE)
    if n==2:
        lightstrip(d,25,293,125,AZURE)
        lightstrip(d,99,59,192,GOLDEN)
    if n==3:
        lightstrip(d,26,66,139,GOLDEN)
        lightstrip(d,232,66,333,GOLDEN)
        lightstrip(d,22,357,104,AZURE)
        lightstrip(d,238,357,335,AZURE)
        for size,c in ((25,EDGE),(23,GOLDEN),(22,GLINT)):
            d.ellipse((184-size,67-size//2,184+size,67+size//2),outline=c)
    trophies(d,p,GOLDEN)
    for w in p.warps:
        x,y=w["at"]
        if w["trigger"]=="up":bore(d,x,y,1,ICE)
        else:sign_exit(d,x,y,SEA,2)


@hall(" ".join(SUNNY+str(i)for i in range(1,4)),survey=armature)
def circuit(p):
    n=int(p.id[-1])
    r,b={1:(16,15),2:(17,22),3:(22,26)}[n]
    indoor(p,box=(3,0,r*16+13,b*16+12),disjoint=True)
    if n==1:p.linking([(8,14),(6,13),(8,11),(12,11),(15,13),(8,14)])
    if n==2:p.linking([(9,21),(13,20),(10,16),(2,16),(2,21),(9,21)])
    if n==3:p.linking([(11,25),(17,24),(21,23),(19,21),(12,21),(11,25)])
    def render(pic):
        frames=[]
        for i in range(4):
            frame=Image.new("RGBA",pic.size)
            tower(frame,p,n,i)
            frames.append(frame)
        pic.paste(gym_views(p,frames))
    p.depth.append(render)
