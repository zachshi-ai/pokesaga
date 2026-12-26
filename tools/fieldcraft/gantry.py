"""The mine gym. Bright platforms are in service, dark sockets
are waiting for the carriage. Lamps count floors. Two rails span a pit.
"""
from collections import deque
from PIL import Image,ImageDraw
from .interiors import hall,indoor,layout
from .gymnasia import trophies,sign_exit,gym_views
from .armatures import (
    platform, pit, cog, STEEL, AZURE, GRAPHITE, INK, LIT, GOLDEN, GLINT, COPPER, BASE, SUNK,
)


def floor_tiles(row):
    return {(i%32,i//32)for i,c in enumerate(row)if not c}


def lift_routes(plan,floors,cast):
    lines=plan["platforms"]
    berth={tuple(r[3*s:3*s+3]):(i,s,tuple(r[3-3*s:6-3*s]))
           for i,r in enumerate(lines)for s in (0,1)}
    seed=16,27,0,sum(r[6]<<i for i,r in enumerate(lines))
    queue=deque([seed]);back={seed:set()};used=set()
    while queue:
        state=queue.popleft()
        x,y,z,bits=state
        for a,b in ((x,y-1),(x,y+1),(x-1,y),(x+1,y)):
            if (a,b)not in floors[z]or(a,b,z)in cast:continue
            target=a,b,z,bits
            if (a,b,z)in berth:
                i,end,other=berth[a,b,z]
                if (bits>>i)&1==end:
                    target=(*other,bits^(1<<i))
                    used.add((i,end))
            if target not in back:queue.append(target);back[target]=set()
            back[target].add(state)
    exits={s for s in back if s[:3]==seed[:3]}
    queue=deque(exits)
    while queue:
        for parent in back[queue.popleft()]-exits:
            exits.add(parent);queue.append(parent)
    if len(used)!=len(lines)*2 or len(exits)!=len(back):
        raise ValueError(("lift ride without return",len(used),len(back)-len(exits)))
    return {s[:3]for s in back}


def bearings(_,doc):
    plan=doc["platinum_gym"]
    floors=[floor_tiles(r)for r in plan["states"]]
    for row in plan["platforms"]:
        for x,y,z in (row[:3],row[3:6]):
            if (x,y)not in floors[z]:raise ValueError((row,z))
    for n in doc["npcs"]:
        if tuple(n["at"])not in floors[n["elevation"]//10]:raise ValueError(n)
    cast={(*n["at"],n["elevation"]//10)for n in doc["npcs"]}
    seen=lift_routes(plan,floors,cast)
    # Empty service girders have no landings or visitors. They should
    # read as machinery, not as inviting but unreachable balconies.
    for z,deck in enumerate(floors):
        for x,y in deck.copy():
            if (x,y,z)in seen or (x,y,z)in cast:continue
            plan["states"][z][x+y*32]=1
            deck.remove((x,y))
    for x,y,z in cast:
        if not any((a,b,z)in seen for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):
            raise ValueError(("unreachable worker",x,y,z))
    # The four decks share a coordinate space. Each overlay replaces
    # the collision of this union, which also retains all NPC anchors.
    layout(doc,set.union(*floors))


def pad(name):
    stamp=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(stamp)
    c,hi,low=("#69d4b3","#e6ffc8","#227683")if name=="up"else(
        ("#ee8664","#fff3ac","#9b3b49")if name=="down"else(GOLDEN,GLINT,COPPER))
    d.rounded_rectangle((0,0,15,15),2,fill=INK)
    d.rectangle((1,1,14,14),fill=c,outline=low)
    d.line((2,13,2,2,13,2),fill=hi)
    d.line((2,14,14,14,14,2),fill=low)
    if name in ("up","down"):
        for y in (4,8):
            d.line((4,y+3,7,y,8,y,11,y+3),fill=INK,width=2)
    else:d.polygon([(3,8),(8,3),(13,8),(10,8),(10,12),(6,12),(6,8)],fill=INK)
    return stamp.rotate({"west":90,"east":270,"south":180,"down":180}.get(name,0))


def towpath(d,x,y,a,b):
    l=x*16+8;t=y*16+8;r=a*16+8;v=b*16+8
    vertical=x==a
    for delta in (-4,4):
        i,j=(delta,0)if vertical else(0,delta)
        d.line((l+i,t+j,r+i,v+j),fill=INK,width=4)
        d.line((l+i,t+j,r+i,v+j),fill=LIT,width=2)
        d.line((l+i,t+j,r+i,v+j),fill=STEEL)
    for w in range(10,max(v-t,r-l),12):
        u=l+(0 if vertical else w);z=t+(w if vertical else 0)
        d.rectangle((u-3 if vertical else u-1,z-1 if vertical else z-3,
                     u+3 if vertical else u+1,z+1 if vertical else z+3),fill=COPPER,outline=INK)


def pilot(d,u,v,level):
    d.rounded_rectangle((u-10,v-5,u+10,v+2),2,fill=GRAPHITE,outline=INK)
    d.line((u-8,v-4,u+8,v-4),fill=STEEL)
    for i in range(4):
        a=u-7+i*4
        d.rectangle((a,v-2,a+2,v),fill=GLINT if i<=level else BASE)


def machine(d,u,v,r,n):
    cog(d,u,v,r,n,r<40)
    d.ellipse((u-10,v-10,u+10,v+10),fill=SUNK,outline=INK,width=2)
    d.regular_polygon((u,v,7),6,fill=LIT,outline=INK)
    d.line((u-3,v-4,u+3,v-4),fill=STEEL)
    d.ellipse((u-2,v-2,u+1,v+1),fill=INK)


MACHINERY=[[(160,70,40),(329,64,41),(61,250,25)],
           [(77,266,41),(389,279,28),(276,109,33)],
           [(129,136,37),(302,287,53),(187,330,31)],
           [(128,273,53),(360,164,56),(344,263,32)]]
STRIPES=["#62a99e","#79a9d3","#be8e67","#d07b63"]


def intake(d,u,v,h):
    d.rounded_rectangle((u-10,v,u+10,v+h),4,fill=GRAPHITE,outline=INK)
    for delta,c in ((-7,SUNK),(-5,LIT),(-3,STEEL),(4,SUNK),(7,BASE)):
        d.line((u+delta,v+3,u+delta,v+h-2),fill=c,width=2)
    for y in (v+6,v+h//2,v+h-7):
        d.rounded_rectangle((u-12,y-3,u+12,y+4),1,fill=COPPER,outline=INK)
        d.line((u-10,y-2,u+10,y-2),fill=GOLDEN)
        for x in (u-9,u+8):d.rectangle((x,y,x+1,y+1),fill=GLINT)


def mine_hall(frame,p,z):
    plan=p.data["platinum_gym"]
    deck=floor_tiles(plan["states"][z])
    d=ImageDraw.Draw(frame)
    pit(d,3,5,508,458)
    for u,v,r in MACHINERY[z]:machine(d,u,v,r,z)
    if z==1:
        for u in (111,134,224,302):intake(d,u,54 if u<140 else 113,81 if u<140 else 58)
    if z==2:intake(d,32,52,122)
    for u in range(30,495,64):
        d.rectangle((u-17,22,u+17,39),fill=GRAPHITE,outline=INK)
        d.line((u-15,24,u+15,24),fill=STRIPES[z],width=3)
        pilot(d,u,35,z)
    for x,y,f,a,b,h,_ in plan["platforms"]:
        if f==h==z:towpath(d,x,y,a,b)
    aisle=set()
    for x,y in deck:
        if ((x-1,y)not in deck and (x+1,y)not in deck) or (
            (x,y-1)not in deck and (x,y+1)not in deck):aisle.add((x,y))
    platform(d,deck,aisle,set())
    for x,y in sorted(deck):
        if y<=2 or (x,y-1)in deck or (x,y)in aisle:continue
        u=x*16;v=y*16
        d.line((u+3,v+2,u+12,v+2),fill=STRIPES[z],width=2)
        if x%4==2 and (x,y-2)not in deck and y>3:pilot(d,u+8,v-5,z)
    if z==0:
        for x,y in ((8,14),(12,21),(16,21),(24,16),(27,26),(12,9)):
            u=x*16;v=y*16
            d.rectangle((u+1,v+2,u+29,v+13),fill=LIT,outline=GRAPHITE)
            for j in range(u+4,u+29,3):d.line((j,v+4,j,v+11),fill=BASE)
            d.line((u+3,v+3,u+28,v+3),fill=STEEL)
        for y in (23,24,25,26):
            for u in (257,269):
                v=y*16
                d.rectangle((u,v,u+1,v+13),fill=GLINT)
                d.line((u,v+14,u+1,v+14),fill=COPPER)
        trophies(d,p,AZURE)
        sign_exit(d,16,27,COPPER,2)
    if z==3:
        # Leader's dais with a steel hexagon, clear approach from the south.
        for r,c in ((19,BASE),(17,COPPER),(16,GLINT),(14,LIT),(12,STEEL),(7,BASE),(5,GRAPHITE)):
            d.regular_polygon((264,69,r),6,fill=c)
    for row in plan["platforms"]:
        for x,y,f in (row[:3],row[3:6]):
            if f!=z:continue
            u=x*16;v=y*16
            if all((i,j)in deck for i in (x-1,x,x+1)for j in (y-1,y,y+1)):
                for off in range(-4,21,5):
                    d.line((u+off,v-5,u+off+2,v-2),fill=COPPER,width=2)
                    d.line((u+off,v+17,u+off+2,v+20),fill=COPPER,width=2)
                for a in (u-3,u+18):d.line((a,v,a,v+15),fill=GOLDEN,width=2)
            d.rounded_rectangle((u,v,u+15,v+15),2,fill=BASE,outline=INK)
            d.ellipse((u+3,v+3,u+12,v+12),fill=GRAPHITE,outline=STEEL)
            d.ellipse((u+5,v+5,u+10,v+10),fill=SUNK,outline=INK)
            for a in (u+2,u+12):
                for b in (v+2,v+12):d.point((a,b),fill=GOLDEN)
            if row[2]!=row[5] and (x,y-2)not in deck and (x,y-1)not in deck:pilot(d,u+8,v-6,z)


@hall("canalave_city_gym",survey=bearings)
def forge(p):
    indoor(p,box=(0,0,512,464),disjoint=True)
    p.linking([(16,27),(16,26),(10,26),(9,22),(8,18),(13,16),(16,16),(8,16),(8,22),(16,26)])
    def render(pic):
        pieces={s:pad(s)for s in ("up","down","north","south","west","east")}
        views=[]
        for z in range(4):
            frame=Image.new("RGBA",pic.size,INK)
            mine_hall(frame,p,z)
            views.append(frame)
        pic.paste(gym_views(p,views,pieces=pieces))
    p.depth.append(render)
