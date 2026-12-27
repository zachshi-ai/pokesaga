"""The Crown survey route. East and west paths meet at the same survey station.
Walkable ledges, insulated pools, retreat sills and safe interaction squares
belong to the terrain plan. A hanging marker is never an invisible obstacle.
"""
from PIL import Image,ImageDraw
from .towns import district
from .plan import cells
from .tiles import speckle
from .ravines import effect
from .details import stairs
from .habitation import wood,PALE,INK,GOLD
from .gym_missions import arrow
from .moonhouse import crate,keg
from .turnstiles import metal,chevrons


# Bands of mineral colours match the posted survey notes at each fork.
RUBY=("#592d4c","#c13c50","#ff8861","#ffe798")
SILVER=("#363a58","#656490","#b2adc6","#e1edf4")
AZURE=("#284869","#3567bb","#57b8dd","#bbffff")
FROST=("#385280","#70a7c2","#afe6f6","#faffff")
INDIGO=("#362f60","#6b4ba9","#a892de","#f2d9ff")
AMBER=("#682e37","#d36945","#ffb648","#fff4c1")
ROSE=("#512a52","#ab3972","#ea5b90","#ffc7e0")
MARKS=[
    (RUBY,SILVER,"西边的红晶发烫，有火属性的反应。","东边的灰晶会响，探测到钢和超能力属性。"),
    (AZURE,FROST,"西边有水声，沿蓝晶寻找水属性的反应。","东边的冰晶上长了新芽，探测到草和冰属性。"),
    (INDIGO,AMBER,"西边的紫晶上有爪痕，有龙属性的反应。","东边有一根烧焦的羽毛，探测到火和飞行属性。")]


def opening(im,x,y,light):
    u=x*16+8;v=y*16+13
    d=ImageDraw.Draw(im)
    low,mid,hi,point=light
    for a,b,c in [(26,42,"#3f303f"),(24,40,"#a48f93"),(21,39,"#7e6676"),(18,36,low),(15,32,"#2c263d"),(11,29,"#161930")]:
        d.ellipse((u-a,v-b,u+a,v-b+2*a),c)
        d.rectangle((u-a,v-b+a,u+a,v-2),c)
    for i in (-1,1):
        for y1 in (5,14,23):
            x1=u+i*(21 if y1!=23 else 18)
            d.polygon([(x1-5,v-y1+4),(x1-4,v-y1-2),(x1,v-y1-6),(x1+5,v-y1-3),(x1+4,v-y1+4)],"#a28792",INK)
            d.line((x1-3,v-y1-1,x1,v-y1-4,x1+4,v-y1-2),"#d4b9ad")
        a=u+17*i
        d.rectangle((a-3,v-15,a+3,v-5),low,INK)
        d.rectangle((a-1,v-13,a+1,v-7),hi)
        d.point((a,v-12),point)
    d.polygon([(u-7,v-37),(u,v-44),(u+7,v-37),(u,v-29)],mid,low)
    d.polygon([(u-4,v-37),(u,v-41),(u+4,v-37),(u,v-33)],point)
    for j in (0,5):
        d.rectangle((u-12,v-6+j,u+11,v-2+j),"#856972",INK)
        d.line((u-10,v-5+j,u+9,v-5+j),"#ebc99c")
    for j in (-14,-9):arrow(d,u,v+j,0,-1,point)


def beacon(theme,phase):
    im=Image.new("RGBA",(30,34))
    d=ImageDraw.Draw(im)
    low,mid,hi,tip=theme
    d.ellipse((2,27,27,32),"#49394d",low)
    for u,v,dx,h in [(11,29,-7,14),(19,28,6,18),(15,29,-1,25),(10,31,-2,9),(20,30,3,11)]:
        t=v-h
        d.polygon([(u-4,v-2),(u-4+dx,t+6),(u+dx,t),(u+4+dx,t+5),(u+3,v),(u,v+2)],mid,low)
        d.polygon([(u,v-1),(u-3+dx,t+6),(u+dx,t+1),(u+1+dx,t+7)],hi)
        d.line((u-2+dx,t+5,u+dx,t+2,u+2+dx,t+5),tip)
    u,v=(14,5) if phase in (0,1,2) else (24,11)
    span=[1,4,2,3,1,0][phase]
    if span:
        d.line((u,v-span,u,v+span),tip)
        d.line((u-span,v,u+span,v),tip)
        d.point((u,v),"white")
    return im


def crystals(p,theme,*pts):
    frames=[]
    for phase in range(6):
        key=f"res://assets/street_layers/caverns/seam_{theme[1][1:]}_{phase}.png"
        p.sheets[key]=beacon(theme,phase)
        frames.append(key)
    for x,y in pts:
        effect(p,frames,x,y,[15,34],(x+2*y)%6)
        p.hard.add((x,y))
        p.cover.update(((x,y),(x,y-1)))


def trailhead(p,stone,tones):
    # Geology uses the joined outdoor tiles, including cliff edges and decks.
    p.data["biome"]="interior"
    p.sheltered=True
    p.data["service_counters"]=[]
    for npc in p.npcs:
        if npc.get("role","").startswith("venue_lair_"):
            npc["display_lift"]=6
    p.data["hoenn_art"].pop("prop_cycles",None)
    p.data["hoenn_art"]["field_framing"]={"zoom":1.67}
    if "fork" in p.id:
        p.data["hoenn_art"]["field_framing"]["views"]=[[12,9,12,7,20]]
    p.box(stone,(0,0,p.w-1,p.h-1))
    for gate,color in zip(p.warps[1:],tones):
        x,y=gate["at"]
        p.hard.update(cells(x-1,y-2,x+1,y))
        p.doorsteps.add((x,y+1))
        p.exits[gate["to"]["map"]]=((x,y+1),"down")
        p.square(p.path,(x-1,y+1,x+1,y+2))
        p.feature(lambda im,x=x,y=y,k=color:opening(im,x,y,k))
    x,y=p.warps[0]["at"]
    p.exit(p.warps[0]["to"]["map"],(x,y),width=1,length=3)
    p.exits[p.warps[0]["to"]["map"]]=(p.spawn,"up")
    def sill(im):
        d=ImageDraw.Draw(im)
        u=x*16+8;v=y*16
        wood(d,u-9,v-5,u+8,v+15)
        for s in (-1,1):
            a=u+17*s
            metal(d,a-5,v-9,a+5,v+13)
            d.rectangle((a-3,v-6,a+3,v-1),GOLD,INK)
        for j in (2,9):arrow(d,u,v+j,0,1)
    p.feature(sill)


def board(p,x,y,note,tone=SILVER):
    p.hard.add((x,y))
    p.notice(x,y,note)
    p.objects[-1].update(reading=True)
    def plaque(im):
        d=ImageDraw.Draw(im)
        u=x*16+8;v=y*16+14
        d.rectangle((u-3,v-10,u+3,v),"#a57e5b",INK)
        wood(d,u-10,v-23,u+10,v-6)
        d.rectangle((u-8,v-21,u+8,v-8),tone[3],tone[0])
        for j in (0,3,6):d.line((u-5,v-18+j,u+2+j//2,v-18+j),tone[0])
        d.rectangle((u+2,v-12,u+6,v-10),tone[1])
    p.feature(plaque)


def wayfinder(p,x,y,color,sign):
    def marks(im):
        d=ImageDraw.Draw(im)
        a=x*16+8;v=y*16+9
        for z in (-6,0,6):arrow(d,a+z,v,sign,0,color[3])
        for z in (-13,13):d.ellipse((a+z-2,v-2,a+z+2,v+2),color[2],color[0])
    p.feature(marks)


def fork(p):
    floor=int(p.id[-1])
    west,east,note1,note2=MARKS[floor-1]
    rock=("crag","icewall","bluff")[floor-1]
    bed=("cave","limestone","marl")[floor-1]
    p.strata=("slate","glacier","limestone")[floor-1]
    trailhead(p,rock,[west,east])
    p.points((12,7),(12,15))
    if floor==1:
        p.oval(bed,(1,3,10,12),(14,3,23,12),(4,7,20,16),(8,4,16,11))
        p.box(rock,(1,1,23,3),(2,13,6,14),(19,12,22,18))
        p.oval(rock,(10,9,14,11))
        p.lane(3,(12,15),(12,13),(8,10),(5,9),(5,4))
        p.lane(3,(12,13),(16,10),(19,9),(19,4))
        p.lane(2,(5,8),(8,7),(15,7),(19,8))
        crystals(p,ROSE,(12,10),(2,6),(22,7))
        crystals(p,ROSE,(7,14),(18,13))
        p.rail("iron",(8,13),(6,11))
        p.rail("iron",(16,13),(18,11))
        wayfinder(p,9,11,west,-1)
        wayfinder(p,15,11,east,1)
    elif floor==2:
        from .details import crossing
        p.oval(bed,(2,1,22,10),(1,8,23,14),(6,10,18,17))
        p.box(rock,(0,0,24,3))
        p.river("icewater",3,(1,7),(5,8),(11,10),(17,9),(23,7))
        p.oval("icewater",(8,9,16,11))
        p.box(bed,(3,4,7,6),(17,4,21,6),(3,11,6,12),(16,11,21,12))
        p.lane(3,(12,15),(12,13),(5,12),(5,4))
        p.lane(3,(12,13),(19,12),(19,4))
        p.lane(2,(5,5),(12,7),(19,5))
        for x in (5,19):crossing(p,x,6,11,True,"iron","teak")
        crystals(p,AZURE,(2,12),(13,4))
        crystals(p,FROST,(22,12),(10,4))
        p.prop("floe",(12,10))
        wayfinder(p,9,13,west,-1)
        wayfinder(p,15,13,east,1)
    else:
        p.oval(bed,(1,2,10,10),(15,1,23,10),(2,9,21,14),(6,10,18,16))
        p.box(rock,(0,0,24,3),(1,8,23,9))
        p.square(p.path,(10,6,14,7),(10,10,14,12))
        p.lane(3,(12,15),(12,12),(6,12),(5,10),(5,4))
        p.lane(3,(12,12),(18,12),(19,10),(19,4))
        p.lane(2,(5,5),(12,6),(19,5))
        p.box(rock,(9,8,15,9))
        stairs(p,4,8,6,9)
        stairs(p,18,8,20,9)
        p.prop("column",(3,8),(7,8),(17,8),(21,8))
        crystals(p,INDIGO,(7,14),(10,8))
        crystals(p,AMBER,(17,14),(14,8))
        wayfinder(p,9,12,west,-1)
        wayfinder(p,15,12,east,1)
    for x,c in ((3,west),(21,east)):crystals(p,c,(x,4))
    board(p,10,14,note1,west)
    board(p,14,14,note2,east)


for i,path in enumerate(("mist","quartz","dust"),1):
    district(f"crown_adventure_fork_{i}",("cave","limestone","marl")[i-1],path,"iron")(fork)

def halo(p,color,radius,boss=False):
    def lay(im):
        d=ImageDraw.Draw(im)
        u=216;v=141
        low,mid,hi,tip=color
        for r,w,k in [(radius,2,low),(radius-3,1,hi),(radius-7,2,mid)]:
            a=r*2//3
            for j in (20,110,200,290):
                d.arc((u-r,v-a,u+r,v+a),j,j+50,k,w)
        for i in (1,-1):
            for j in (1,-1):
                x=u+i*(radius*3//4);y=v+j*(radius*4//9)
                d.polygon([(x-5,y),(x,y-7),(x+5,y),(x,y+7)],mid,low)
                d.polygon([(x-3,y),(x,y-4),(x+2,y),(x,y+4)],hi)
        d.ellipse((u-18,v-8,u+18,v+8),low,hi)
        d.ellipse((u-12,v-5,u+12,v+5),mid,tip)
        if boss:
            for a in (-1,1):
                d.line((u+a*43,v,u+a*89,v),low,5)
                d.line((u+a*43,v,u+a*89,v),hi,2)
                for i in (59,71,83):
                    x=u+i*a
                    d.polygon([(x-6,v),(x,v-9),(x+6,v),(x,v+9)],mid,low)
                    d.line((x,v-5,x,v+5),tip)
    p.feature(lay)


def vent(d,u,v,k):
    low,mid,hi,tip=k
    for w,h,c in [(25,11,low),(22,8,mid),(18,5,hi),(10,2,tip)]:
        d.ellipse((u-w,v-h,u+w,v+h),c)
    for dx in (-15,0,15):
        d.line((u+dx,v-1,u+dx+2,v-8,u+dx-2,v-14,u+dx,v-18),tip)


def kiln(p):
    p.oval("marl",(3,2,22,12),(3,8,14,16),(13,6,25,13))
    p.box("crag",(0,0,26,3),(4,13,6,16),(14,13,25,18))
    p.oval("crag",(1,6,8,10),(17,8,23,11))
    p.oval("claypath",(3,8,13,16))
    p.lane(3,(13,16),(11,15),(8,14),(8,12),(12,9),(12,5),(13,4))
    p.lane(2,(15,8),(19,6),(21,6),(23,8),(23,11),(16,12),(14,10))
    crystals(p,RUBY,(5,7),(8,5),(18,12),(22,8),(15,15))
    p.prop("ore",(10,6),(3,12))
    for x,y in ((5,8),(20,10)):
        p.feature(lambda im,x=x,y=y:vent(ImageDraw.Draw(im),x*16+8,y*16+4,RUBY))
    p.rail("iron",(11,13),(15,13))


def foundry(p):
    p.oval("cave",(2,2,24,15),(8,10,22,17))
    p.box("crag",(0,0,26,3),(2,10,7,13),(18,7,23,9))
    p.oval("slate",(7,4,18,12))
    p.lane(3,(13,16),(18,14),(20,12),(20,11),(16,10),(13,9),(13,4))
    p.lane(2,(12,5),(6,5),(5,7),(8,9),(11,9))
    p.lane(2,(12,14),(10,13),(10,10))
    p.rail("iron",(8,10),(8,13))
    p.rail("iron",(17,7),(17,9))
    crystals(p,SILVER,(6,9),(18,6),(23,11),(9,14))
    p.prop("column",(8,6),(16,5),(16,13))
    p.prop("ore",(6,13),(22,6))
    stairs(p,18,12,20,13)
    def relic(im):
        d=ImageDraw.Draw(im)
        for x,y in [(4,10),(18,7)]:
            u=x*16;v=y*16+6
            metal(d,u,v,u+66,v+17,"#706080")
            for j in (9,23,37,51):
                d.ellipse((u+j,v+4,u+j+9,v+13),SILVER[0],GOLD)
                d.line((u+j+2,v+7,u+j+7,v+7),SILVER[3])
    p.feature(relic)


def delta(p):
    from .details import crossing
    p.oval("limestone",(2,1,23,12),(6,8,22,17))
    p.box("crag",(0,0,26,3))
    p.river("pool",4,(4,4),(6,8),(4,12),(12,13),(19,14),(22,18))
    p.oval("pool",(17,5,24,11))
    p.lane(3,(13,16),(13,4))
    p.lane(2,(12,6),(10,6),(9,8),(11,10),(14,10),(16,11),(19,12))
    crossing(p,13,10,15,True,"piling","plank")
    p.prop("lilies",(6,7),(21,9))
    p.box("limestone",(7,4,9,6),(7,10,9,11))
    crystals(p,AZURE,(8,5),(18,12),(8,11),(17,5))
    p.rail("iron",(10,11),(9,11))


def rime(p):
    p.oval("drift",(2,1,22,12),(8,7,24,16),(8,12,16,17))
    p.box("icewall",(0,0,26,3),(5,10,9,12),(16,9,19,11))
    p.oval("icewater",(3,5,9,9),(15,12,22,15),(18,4,23,7))
    p.lane(3,(13,16),(11,14),(11,11),(13,9),(13,4))
    p.lane(2,(12,8),(15,8),(21,9),(21,11),(23,13))
    p.lane(2,(9,4),(13,5),(17,4))
    p.box("drift",(9,7,11,7),(21,7,23,8))
    p.prop("pine",(10,7),(16,6),(24,9))
    p.prop("floe",(6,7),(19,14))
    crystals(p,FROST,(7,10),(18,9),(22,7),(9,15))
    stairs(p,10,11,12,12)


def fault(p):
    p.oval("cave",(2,2,23,11),(4,7,18,17),(17,5,24,15))
    p.box("crag",(0,0,26,3),(10,11,18,12),(5,6,8,9),(18,6,21,9))
    p.lane(3,(13,16),(9,14),(8,12),(8,11),(11,9),(13,9),(13,4))
    p.lane(2,(14,8),(17,10),(20,11),(20,13),(18,14),(12,14))
    p.rail("iron",(10,13),(17,13))
    p.prop("ore",(6,11),(16,5),(21,10))
    crystals(p,INDIGO,(7,7),(11,12),(18,8),(16,12),(8,14))
    stairs(p,7,11,9,12)


def updraft(p):
    p.oval("marl",(3,1,23,13),(10,10,23,16),(2,8,15,15))
    p.box("bluff",(0,0,26,3),(6,9,10,12),(15,10,18,13))
    p.oval("bluff",(16,1,20,7),(3,5,7,6))
    p.lane(3,(13,16),(17,15),(20,13),(20,8),(16,8),(13,8),(13,4))
    p.lane(2,(9,14),(5,13),(4,10),(5,8),(10,6),(13,7))
    stairs(p,19,10,21,11)
    p.rail("iron",(22,9),(22,12))
    crystals(p,AMBER,(5,5),(9,11),(18,6),(16,12),(22,13))
    p.prop("ore",(9,8),(14,13))
    def vents(im):
        d=ImageDraw.Draw(im)
        for x,y in ((7,10),(17,11)):vent(d,16*x+6,16*y+4,AMBER)
    p.feature(vents)


def cavern(p):
    _,_,floor,direction=p.id.split("_")
    n=int(floor)
    c=MARKS[n-1][int(direction=="right")]
    wall=("crag","icewall","crag")[n-1] if direction=="left" else ("crag","icewall","bluff")[n-1]
    p.strata=(("lava","slate"),("glacier","glacier"),("shale","iron"))[n-1][int(direction=="right")]
    trailhead(p,wall,[ROSE])
    ((kiln,foundry),(delta,rime),(fault,updraft))[n-1][int(direction=="right")](p)
    p.points((13,9),(13,16))
    p.plaza(p.path,(10,6,16,10))
    halo(p,c,39)


for stage,(l,r) in enumerate([(("marl","dust"),("cave","basalt")),
        (("limestone","quartz"),("drift","snowpath")),(("cave","mist"),("marl","dust"))],1):
    for side,(base,road) in [("left",l),("right",r)]:
        district(f"crown_adventure_{stage}_{side}",base,road,"iron")(cavern)

def stations(im):
    d=ImageDraw.Draw(im)
    for x,theme in [(7,AMBER),(21,AZURE)]:
        u=x*16+8;v=124
        low,mid,hi,tip=theme
        # Survey tents are closed with gauze. There is no implied walk-in door.
        d.ellipse((u-48,v-9,u+48,v+9),"#523f55")
        for dx in (-1,1):
            d.line((u+dx*8,v-53,u+dx*47,v+2),INK,3)
            d.line((u+dx*8,v-53,u+dx*47,v+2),PALE)
            d.line((u+dx*46,v+2,u+dx*48,v-4),INK,3)
        for a,b,t,col in [(43,19,28,low),(40,16,26,mid),(38,14,21,hi)]:
            d.polygon([(u-a,v),(u-a+5,v-b),(u-22,v-42),(u+19,v-44),
                       (u+a-8,v-t),(u+a,v-2)],col,low)
        d.rectangle((u-26,v-28,u+26,v-4),low,INK,2)
        for i in (-1,1):
            a=u+12*i
            d.rectangle((a-10,v-25,a+10,v-8),mid)
            for j in range(5):
                d.line((a-9,v-24+j*3,a+9,v-24+j*3),tip if j<2 else hi)
            d.line((a,v-26,a,v-6),low,2)
        d.polygon([(u-38,v-27),(u-24,v-46),(u+24,v-46),(u+38,v-27)],mid,low)
        d.line((u-36,v-30,u+36,v-30),hi,2)
        d.line((u-22,v-43,u+21,v-43),tip,2)
        for j in range(3):
            a=u-14+j*13
            d.line((a,v-42,a-1,v-34),hi,3)
    # Compact telemetry console overlooking the junction.
    for x in (20,21,22):metal(d,x*16,169,x*16+15,190)
    d.rectangle((323,151,364,178),SILVER[0],INK)
    d.rectangle((326,154,361,175),"#286674")
    for x in range(330,360,7):d.line((x,156,x,174),"#3e878f")
    d.line((328,165,336,165,340,161,345,171,349,157,354,165,360,165),AZURE[3],2)
    for u in (326,341,356):
        d.rectangle((u,181,u+6,184),ROSE[3],INK)
    for x in (6,7,8):wood(d,x*16,164,x*16+15,177)
    for x in (6,7,8):
        u=x*16+8
        d.ellipse((u-5,155,u+5,165),PALE,INK)
        d.pieslice((u-5,155,u+5,165),180,359,RUBY[1],INK)
        d.ellipse((u-2,158,u+2,162),SILVER[3],INK)
    for x in (4,5,9):
        crate(d,x,14)
    for x in (20,21):
        keg(d,x,15)
    for u in (200,264):
        chevrons(d,u-11,99,23)
    for i in (12,16):
        for y in (7,12):
            u=i*16+8;v=y*16+8
            d.line((u-5,v,u+5,v),SILVER[0],4)
            d.line((u-4,v,u+4,v),GOLD,2)


@district("crown_max_lair","cave","mist","iron")
def headquarters(p):
    p.strata="shale"
    trailhead(p,"crag",[ROSE])
    p.oval("cave",(1,3,16,15),(11,2,27,17),(4,7,24,16))
    p.box("crag",(0,0,28,4),(0,11,2,16),(23,13,28,18))
    p.lane(3,(14,17),(14,5))
    p.lane(3,(6,13),(10,11),(14,11),(18,13),(22,13))
    p.square("plank",(5,8,9,12),(19,8,23,12))
    p.square("slate",(12,7,16,10))
    p.square("basalt",(13,11,15,13))
    p.rail("iron",(12,12),(12,13))
    p.rail("iron",(16,12),(16,13))
    p.lane(2,(10,10),(12,8),(16,8),(18,10))
    p.people((7,9,"down"))
    p.npcs[0]["lines"]=["普通伙伴留在自己的队伍里。先到场地中间领一只租借伙伴，进洞后还能换队。"]
    p.actors.add((12,9))
    p.points((12,10),(14,9),(14,5),(7,11),(18,11))
    p.data["service_counters"]=[[x,10] for x in range(6,9)]
    for l,t,r,b in [(5,5,9,7),(19,5,23,7),(6,10,8,10),(20,10,22,11),(4,14,5,14),
                    (9,14,9,14),(20,15,21,15)]:
        p.hard.update(cells(l,t,r,b))
    crystals(p,ROSE,(11,5),(17,5),(3,8),(25,10))
    p.rail("iron",(11,6),(11,7))
    p.rail("iron",(17,6),(17,7))
    p.feature(stations)
    board(p,18,10,"调查记录　每层岔路口的两块牌子标着属性。打赢后可以换伙伴，再前往下一层。",ROSE)
    board(p,11,14,"租借须知　支洞南口通往岔道。从岔道南口回营地会结束调查。中途转移到别处时，保留层数和租借伙伴。",AMBER)


@district("crown_adventure_nest","cave","mist","iron")
def nest(p):
    p.strata="slate"
    trailhead(p,"crag",[])
    p.oval("cave",(1,1,25,15),(6,6,20,18))
    p.oval("crag",(1,5,5,15),(21,6,25,16),(10,0,16,3))
    p.oval("pool",(5,3,9,10),(17,3,21,10),(10,3,16,6))
    p.plaza("mist",(8,5,18,11))
    p.lane(3,(13,16),(13,8))
    p.lane(2,(12,14),(9,12),(7,9),(8,7),(13,6),(18,7),(19,9),(17,12),(14,14))
    p.square("basalt",(10,11,16,12))
    stairs(p,11,12,15,13)
    p.points((13,9),(13,16))
    crystals(p,ROSE,(3,6),(23,6),(4,12),(22,12),(10,15),(16,15),(13,2))
    p.rail("iron",(8,13),(10,13))
    p.rail("iron",(16,13),(18,13))
    halo(p,ROSE,57,True)
