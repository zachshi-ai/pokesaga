"""Native return landings, indoor decoration, and chapter-specific room palettes."""
from PIL import ImageDraw
from .island import island, landmark
from .plan import VECTORS, FACES, cells
from .details import flowerbox, mosaic, stairs, inlay
from .venues import Facade
from . import research_floor as station
from .aisles import abandoned_floor
from .hideout import worn,pennant,fixture,briefing

# Outer edge, wall, inlay, lit edge and carpet.
JADE=("#284053","#557787","#82c8bf","#fff4b9","#407b85")
WINE=("#3a3046","#6e4651","#c6a27e","#ffe7aa","#904455")
AMBER=("#483645","#876554","#ddb274","#ffecb6","#ad613e")
ICE=("#334660","#6389a2","#a1d6df","#f3fdfe","#477895")
IRIS=("#37314f","#624e7c","#be8cbe","#fff0ce","#735389")
ROSE=("#512d42","#8e424e","#e1ad77","#ffde8f","#ac4744")
STEEL=("#2b3954","#596580","#9fa9bc","#e7f4fe","#505a72")


def hull(p,palette,windows=True):
    p.indoor=True
    w,h=p.w,p.h
    p.box("wall",(0,0,w-1,2),(0,3,0,h-1),(w-1,3,w-1,h-1),(1,h-1,w-2,h-1))
    def paint(im):
        f=Facade(im,0,0)
        b=f.fill
        dark,mid,rim,light,_=palette
        u,v=w*16-1,h*16-1
        b(0,0,u,47,dark)
        b(2,3,u-2,44,mid)
        b(4,4,u-4,6,rim)
        b(4,7,u-4,8,dark)
        b(4,39,u-4,40,rim)
        b(4,41,u-4,43,dark)
        for x in range(23,u-38,32):
            b(x,10,x+27,37,dark)
            b(x+2,12,x+25,35,mid)
            if windows:
                b(x+3,13,x+24,32,rim)
                b(x+3,13,x+24,21,light)
                b(x+12,12,x+14,34,mid)
                b(x+2,21,x+25,23,mid)
                b(x+2,32,x+25,34,dark)
            else:
                b(x+5,13,x+20,33,rim,dark)
                b(x+7,14,x+18,31,mid)
            b(x+29,8,x+30,42,dark)
        for x in (0,u-15):
            b(x,0,x+15,v,dark)
            b(x+3,4,x+12,v-4,mid)
            b(x+5,4,x+7,v-4,rim)
        b(0,v-15,u,v,dark)
        b(5,v-13,u-5,v-7,mid)
        b(8,v-13,u-8,v-12,rim)
        shadow=ImageDraw.Draw(im,"RGBA")
        shadow.rectangle((16,48,u-16,53),fill=(23,32,57,61))
        shadow.rectangle((16,54,19,v-16),fill=(23,32,57,45))
    p.feature(paint)


def portal(p,dest,x,y,side,theme,style="arch"):
    w=p.warp(dest)
    w.update(at=[x,y],trigger="step")
    d=FACES.index(side)
    dx,dy=VECTORS[d]
    landing=(x-dx,y-dy)
    p.exits[w["to"]["map"]]=(landing,FACES[(d+2)%4])
    p.doorsteps.add(landing)
    p.square(p.path,(min(x,landing[0]),min(y,landing[1]),max(x,landing[0]),max(y,landing[1])))
    if side=="up":
        p.hard.update(cells(x-1,y-2,x+1,y-1))
        p.cover.update(cells(x-1,y-2,x+1,y-1))
    def draw(im):
        f=Facade(im,x*16+8,y*16+8)
        b=f.fill
        dark,mid,rim,high,fill=theme
        if side=="up":
            if style=="steps":
                b(-23,-36,22,-6,dark)
                for j in range(5):
                    b(-17,-31+5*j,16,-28+5*j,mid)
                    b(-17,-29+5*j,16,-28+5*j,rim)
                for a in (-22,17):
                    b(a,-36,a+4,-7,rim)
                    b(a+1,-34,a+2,-9,high)
            else:
                f.oval(-23,-47,23,-7,mid,dark)
                f.oval(-20,-44,20,-8,rim,dark)
                b(-23,-28,23,-8,mid,dark)
                b(-15,-31,15,-8,dark)
                b(-11,-28,-1,-9,fill)
                b(1,-28,11,-9,fill)
                b(-10,-26,-2,-25,rim)
                b(2,-26,10,-25,rim)
                for a in (-22,16):
                    b(a,-27,a+6,-9,rim,dark)
                    b(a+2,-24,a+3,-12,high)
                f.poly([(-8,-37),(0,-44),(8,-37),(0,-31)],high,dark)
        elif side=="down":
            b(-22,-9,21,7,dark)
            b(-18,-8,17,8,mid)
            for v in [-6,-2,2]:b(-18,v,17,v+1,rim)
        else:
            b(-8,-21,7,21,dark)
            b(-6,-17,6,17,mid)
            for i in [-4,0,4]:b(i,-17,i+1,17,rim)
        b(-12,-7,11,6,dark)
        b(-11,-6,10,5,fill)
        for delta in (-1,3):
            f.q.line([(f.u+(delta+a)*dx-bb*dy,f.v+(delta+a)*dy+bb*dx) for a,bb in [(-2,-5),(1,0),(-2,5)]],fill=high,width=2)
    p.feature(draw)


def carpet(p,box,theme):
    l,t,r,b=box
    p.square(p.path,box)
    def draw(im):
        dark,mid,rim,high,fill=theme
        q=ImageDraw.Draw(im)
        def rect(i,c):
            q.rectangle((l*16+i,t*16+i,(r+1)*16-i-1,(b+1)*16-i-1),fill=c)
        for i,c in [(0,dark),(2,mid),(4,rim),(6,fill),(10,rim),(11,fill)]:
            rect(i,c)
        for u in (l*16+8,r*16+8):
            for v in range(t*16+12,b*16+6,16):
                q.polygon([(u-3,v),(u,v-4),(u+3,v),(u,v+4)],fill=rim,outline=dark)
    p.feature(draw)


def medallion(p,x,y,r,theme,style="four",*,bed=None):
    p.plaza(bed or p.path,(x-r,y-r,x+r,y+r))
    def draw(im):
        f=Facade(im,16*x+8,16*y+8)
        ink,wall,trim,light,floor=theme
        radius=r*16+3
        for i,c in [(0,ink),(2,wall),(6,trim),(8,floor),(14,light),(15,floor)]:
            s=radius-i
            f.oval(-s,-s,s,s,c)
        if style=="lift":
            for d in (-1,1):
                f.poly([(-27,2*d),(-16,2*d),(-16,-10*d),(0,-24*d),(16,-10*d),(16,2*d),(27,2*d),(27,-14*d),(0,-38*d),(-27,-14*d)],trim,ink)
            f.fill(-4,-9,4,9,light,ink)
        elif style=="shield":
            f.poly([(-27,-27),(27,-27),(25,10),(0,33),(-25,10)],trim,ink)
            f.poly([(-21,-22),(21,-22),(20,7),(0,26),(-19,7)],wall,ink)
            f.poly([(-14,-3),(0,-16),(14,-3),(0,13)],light,ink)
        elif style=="wing":
            for side in (-1,1):
                for v in range(3):
                    t=-24+v*12
                    f.poly([(0,t+17),(side*(44-8*v),t),(side*(32-8*v),t+13),(0,t+25)],trim,ink)
        elif style=="moon":
            f.oval(-25,-25,25,25,light)
            f.oval(-13,-26,29,16,floor)
        elif style=="rock":
            for a in (-1,1):
                f.poly([(0,-29),(a*24,-13),(a*17,16),(0,29)],trim,ink)
                f.poly([(0,-13),(a*11,-7),(a*9,7),(0,18)],floor,ink)
        elif style=="gear":
            for dx,dy in VECTORS:
                f.fill(dx*28-6,dy*28-6,dx*28+6,dy*28+6,trim)
                f.fill(dx*19+dy*19-6,dy*19-dx*19-6,dx*19+dy*19+6,dy*19-dx*19+6,trim)
            f.oval(-28,-28,28,28,trim)
            f.oval(-18,-18,18,18,wall)
            f.oval(-12,-12,12,12,floor)
        else:
            for dx,dy in VECTORS:
                f.poly([(dy*13,dx*13),(dx*37,dy*37),(-dy*13,-dx*13)],trim,ink)
            f.oval(-16,-16,16,16,light,ink)
            f.oval(-10,-10,10,10,floor,ink)
    p.feature(draw)


@island("league",base="slate",path="quay",size=(37,25),spawn=(18,14),editions=True)
def league(p):
    hull(p,JADE)
    p.lane(3,(18,23),(18,4))
    p.lane(3,(5,11),(31,11))
    p.lane(3,(5,5),(5,11),(5,17),(12,17),(12,11))
    p.lane(3,(31,5),(31,11),(31,17),(24,17),(24,11))
    p.lane(3,(12,5),(12,11))
    p.lane(3,(24,5),(24,11))
    carpet(p,(17,5,19,22),JADE)
    doors=[(5,"fighting",STEEL if p.ultra else ROSE),(12,"rock",AMBER),(24,"ghost",IRIS),(31,"flying",ICE)]
    def spokes(im):
        d=ImageDraw.Draw(im)
        for x,room,col in doors:
            outer=x in (5,31)
            sign=1 if x<18 else -1
            a=x*16+8
            b=(13 if outer else 11)*16+8
            end=18*16+8
            for size,c in [(13,col[0]),(9,col[2]),(5,col[4])]:
                d.line([(a,152),(a,b-14),(a+sign*14,b),(end,b)],fill=c,width=size,joint="curve")
            for i in range(a+sign*27,end,sign*24):
                d.polygon([(i-5,b),(i,b-4),(i+5,b),(i,b+4)],fill=col[3],outline=col[0])
    p.feature(spokes)
    medallion(p,18,12,4,JADE)
    for x,room,col in doors:
        carpet(p,(x-1,4,x+1,9),col)
        portal(p,"e4_"+room,x,4,"up",col)
    portal(p,"champion_room",18,3,"up",JADE,"steps")
    portal(p,"lanakila_119",18,23,"down",JADE)
    p.object("ice_shard",(8,7),(28,7),(8,16),(28,16))
    for x in [2,12,21,30]:
        flowerbox(p,x,20,4,"#99ecfa")
    p.prop("statue",(15,7),(21,7))
    p.prop("bench",(4,15),(11,15),(25,15),(32,15))
    p.notice(15,18,"天王的门分列左右。正中的阶梯通往冠军之间。")
    p.visitor(21,19,"联盟接待员","clerk","想继续挑战，请留在大厅里。从南门下山，本轮的挑战就结束了。","left")
    p.roster((18,10),guests=[(16,11),(20,11),(15,13),(21,13),(19,16)])


def arena_room(p,theme,emblem):
    from .island_inlay import prepare
    prepare(p,theme)
    hull(p,theme,emblem not in ("moon","rock"))
    p.square(p.path,(9,4,19,13),(7,14,21,17))
    p.lane(3,(14,11),(14,22))
    p.square(p.path,(5,10,23,17))
    carpet(p,(13,5,15,21),theme)
    medallion(p,14,9,4,theme,emblem)
    portal(p,"league",14,22,"down",theme)
    for x in [3,20]:
        flowerbox(p,x,20,6,theme[2])
    p.roster((14,7),guests=[(11,9),(17,9),(12,13),(16,13),(14,15)])


@island("e4_fighting",base="pavers",path="quay",editions=True)
def first_room(p):
    for x in (7,21):
        p.object("gongs",(x,6),(x,15))
    p.prop("column",(10,5),(18,5),(10,18),(18,18))
    arena_room(p,STEEL if p.ultra else ROSE,"gear" if p.ultra else "four")


@island("e4_rock",base="limestone",path="sandstone")
def rock(p):
    p.box("bluff",(1,3,4,11),(23,3,27,11),(1,14,3,20),(25,15,27,19))
    p.object("crystals",(8,7),(20,7))
    p.prop("boulder",(8,16),(20,16),(4,13),(24,13),size=(1,1))
    arena_room(p,AMBER,"rock")


@island("e4_ghost",base="slate",path="basalt")
def ghost(p):
    p.object("braziers",(7,6),(21,6),(8,13),(20,13),(10,19),(18,19))
    p.object("moai",(4,8),(24,8))
    arena_room(p,IRIS,"moon")


@island("e4_flying",base="frost",path="quay")
def flying(p):
    p.object("sun_disc",(6,6),(22,6))
    for x in [2,22]:
        flowerbox(p,x,14,5,"#fffce8")
    p.prop("column",(9,6),(19,6),(10,18),(18,18))
    arena_room(p,ICE,"wing")


@island("champion_room",base="slate",path="quay")
def champion(p):
    p.object("sun_disc",(14,5))
    p.object("ice_shard",(4,7),(24,7),(5,15),(23,15))
    p.prop("column",(8,9),(20,9),(9,18),(19,18))
    arena_room(p,JADE,"four")
    stairs(p,13,17,15,19)


@island("aether_entrance",base="frost",path="pavers",size=(31,23),spawn=(15,15))
def lobby(p):
    # Walking portals and the receptionist's lift menu share four destinations.
    hull(p,ICE)
    p.lane(3,(15,3),(15,21))
    p.lane(3,(1,10),(29,10))
    p.square("pavers",(6,8,24,12),(17,14,26,17))
    guide_line(p,[(2,10),(11,10)],station.CYAN)
    guide_line(p,[(19,10),(28,10)],station.GOLD)
    station.wayfinding(p,(4,10,"W",station.CYAN),(26,10,"E",station.GOLD))
    carpet(p,(14,4,16,20),ICE)
    medallion(p,15,10,4,JADE,"lift")
    portal(p,"aether_docks",15,21,"down",ICE)
    portal(p,"aether_mansion",15,3,"up",ICE,"steps")
    portal(p,"aether_lab",29,10,"right",STEEL)
    portal(p,"aether_conservation",1,10,"left",JADE)
    p.people((20,15,"left"))
    p.prop("officecounter",(23,15))
    p.object("capsule",(4,7),(26,7))
    p.prop("fountain",(8,6),(22,6))
    p.prop("bench",(5,16),(10,16),(23,19))
    flowerbox(p,3,13,6,"#ffaf7c")
    flowerbox(p,19,7,6,"#8be5bb")
    p.notice(12,16,"上层是宅邸，南侧是船坞。左侧去保护区，右侧去地下实验区。也可以请接待员选楼层。")
    p.roster((15,9),guests=[(13,10),(17,10),(12,12),(18,12),(15,12)],
             side=[(7,10),(24,10),(23,16),(5,17),(10,17),(19,10),(9,7),(25,18),(4,19)])


@island("aether_mansion",base="pavers",path="promenade",size=(27,28),spawn=(13,20))
def residence(p):
    hull(p,JADE)
    p.lane(3,(13,26),(13,4))
    p.square("promenade",(6,10,20,18))
    carpet(p,(12,5,14,25),JADE)
    medallion(p,13,13,4,JADE,"moon")
    portal(p,"aether_entrance",13,26,"down",JADE)
    portal(p,"rr_mansion",13,3,"up",WINE)
    p.object("capsule",(4,7),(22,7),(4,14),(22,14))
    p.prop("bookshelf",(8,5),(10,5),(17,5),(19,5))
    station.zone(p,(3,16,9,19),"#8c7d90",(170,118,142,34))
    station.zone(p,(17,16,23,19),"#7c96a4",(71,143,171,33))
    p.prop("desk",(7,18))
    p.prop("bookshelf",(19,18),(21,18))
    p.prop("plant_indoor",(4,17),(23,18),(6,22),(20,22))
    p.prop("statue",(9,22),(17,22))
    p.rail("white",(2,8),(6,8))
    p.rail("white",(20,8),(24,8))
    flowerbox(p,3,23,5)
    flowerbox(p,19,23,5)
    p.roster((13,11),guests=[(10,12),(16,12),(11,15),(15,15),(18,11)])


@island("rr_mansion",base="slate",path="basalt")
def castle(p):
    hull(p,WINE,False)
    p.lane(3,(16,3),(16,22))
    p.lane(3,(1,12),(30,12))
    p.lane(2,(6,6),(6,17),(25,17),(25,6))
    carpet(p,(2,11,16,13),IRIS)
    carpet(p,(17,11,29,13),ROSE)
    carpet(p,(15,4,17,21),WINE)
    medallion(p,16,12,4,WINE,"shield")
    portal(p,"rr_left",1,12,"left",IRIS)
    portal(p,"rr_right",30,12,"right",ROSE)
    portal(p,"rr_giovanni",16,3,"up",WINE)
    portal(p,"aether_mansion",16,22,"down",WINE)
    p.object("braziers",(13,6),(19,6),(12,19),(20,19))
    p.object("moai",(4,8),(27,8),(4,19),(27,19))
    p.prop("bookshelf",(7,5),(9,5),(23,5),(25,5))
    p.notice(13,15,"东西两翼各有机关。首领室在北面。")
    p.roster((16,10),side=[(14,12),(18,12),(16,7),(12,11)])


def wing(p,right):
    theme=ROSE if right else IRIS
    hull(p,theme,False)
    x=1 if right else 30
    p.lane(3,(x,12),(16,12))
    p.lane(3,(8,7),(8,17),(24,17),(24,7),(8,7))
    p.lane(3,(16,7),(16,17))
    p.square(p.path,(11,10,21,14))
    # Each pair of terminals feeds its own switch. Their cables stay
    # beneath the discs and never compete with the active puzzle icons.
    for u in (8,24):
        guide_line(p,[(u,7),(u,17)],theme[2])
        guide_line(p,[(u,7),(u,9),(16,12),(u,15),(u,17)],theme[2])
    for u,v,r in [(8,7,2),(8,17,2),(24,17,2),(24,7,2),(16,12,3)]:
        medallion(p,u,v,r,theme,"gear" if r>2 else "rock")
    p.prop("column",(4,9),(27,9),(4,16),(27,16))
    p.object("braziers",(12,5),(20,5))
    p.object("coil" if right else "reactor",(12,19),(20,19))
    p.prop("statue",(15,5),(17,5))
    if right:
        p.object("moai",(22,14))
    else:
        p.object("sun_disc",(9,14))
    portal(p,"rr_mansion",x,12,"left" if right else "right",theme)
    p.roster((16,9),side=[(8,7),(8,17),(24,17),(24,7),(16,11)] if right else [(24,7),(24,17),(8,17),(8,7),(16,11)])


@island("rr_left",base="slate",path="basalt")
def west(p):
    wing(p,False)


@island("rr_right",base="quay",path="pavers")
def east(p):
    wing(p,True)


@island("rr_giovanni",base="plank",path="slate")
def summit(p):
    hull(p,WINE,False)
    p.lane(3,(16,9),(16,22))
    p.square("slate",(9,8,23,14))
    carpet(p,(5,6,9,17),STEEL)
    carpet(p,(23,6,27,17),STEEL)
    carpet(p,(14,7,18,21),WINE)
    medallion(p,16,11,4,WINE,"shield")
    portal(p,"rr_mansion",16,22,"down",WINE)
    p.prop("desk",(16,7))
    for x in [5,7,9,23,25,27]:
        p.prop("bookshelf",(x,5))
    p.prop("column",(9,11),(23,11),(9,18),(23,18))
    p.object("braziers",(12,9),(20,9))
    p.object("archive",(6,18),(26,18))
    p.roster((16,10),side=[(16,8)])


def old_house(p,theme=WINE,day=False):
    hull(p,theme,day)
    if p.id.startswith("alola_shady_house"):
        worn(p)
        if p.w<50:
            for x in (p.w//2-4,p.w//2+4):pennant(p,x)
    # The broken slats run against the walls, clear of the lit floor.
    def draw(im):
        for x in (4,p.w-5):
            f=Facade(im,x*16,0)
            for a,b in ((0,0),(7,12)):
                f.poly([(-18+a,14+b),(17+a,9+b),(19+a,14+b),(-16+a,20+b)],"#997059","#513c42")
    p.feature(draw)


@island("shady_house",base="plank",path="clay")
def hideout(p):
    old_house(p)
    p.lane(3,(19,30),(19,10),(6,10),(6,21))
    p.lane(3,(19,18),(30,18),(30,5))
    p.lane(2,(6,21),(14,21),(19,25),(29,25),(29,18))
    p.square("clay",(13,14,23,20))
    carpet(p,(7,11,11,14),STEEL)
    carpet(p,(26,23,31,26),IRIS)
    carpet(p,(17,10,21,29),WINE)
    portal(p,"po",19,30,"down",WINE)
    portal(p,"shady_house_122",30,4,"up",AMBER,"steps")
    fixture(p,"shelf",*((x,5) for x in [5,7,9,16,18,20,22,24]))
    fixture(p,"desk",(9,17),(29,24))
    p.object("archive",(9,14),(24,8))
    p.object("barrel",(26,14),(33,12),(4,26))
    p.object("cargo",(5,10),(23,23),(32,27))
    p.prop("crate",(4,19),(14,8),(7,26),(33,19),(12,25))
    p.rail("iron",(14,12),(24,12))
    p.rail("iron",(25,9),(28,9))
    p.rail("iron",(32,9),(35,9))
    p.object("broken_sign",(15,17))
    carpet(p,(5,19,11,21),AMBER)
    carpet(p,(28,6,32,9),AMBER)
    p.notice(26,17,"往东北角上二楼。别再把空桶滚下来了！")
    p.roster((19,16),side=[(19,8),(9,18),(31,19)],guests=[(17,18),(21,18),(22,15),(17,14),(19,21)])


@island("shady_house_122",base="plank",path="basalt")
def upstairs(p):
    old_house(p)
    p.lane(3,(29,31),(29,25),(8,25),(8,7),(4,7))
    p.lane(3,(8,14),(26,14),(26,25))
    p.lane(2,(16,13),(16,26))
    p.square("basalt",(14,18,20,23))
    carpet(p,(14,14,19,19),WINE)
    p.lane(3,(15,11),(15,14))
    carpet(p,(12,9,17,11),AMBER)
    carpet(p,(7,12,9,26),IRIS)
    carpet(p,(23,12,28,15),IRIS)
    carpet(p,(27,27,31,30),AMBER)
    portal(p,"shady_house",29,31,"down",AMBER)
    portal(p,"shady_house_123",4,4,"up",IRIS)
    p.lane(3,(4,4),(4,7))
    fixture(p,"shelf",*((x,5) for x in [11,13,15,24,26,28]))
    fixture(p,"desk",(15,10),(26,10),(21,23))
    p.object("cargo",(4,16),(12,21),(22,29),(31,11))
    p.prop("crate",(6,28),(8,28),(20,9),(13,17),(28,22),(24,6))
    p.object("barrel",(21,18),(31,21))
    p.rail("iron",(12,27),(20,27))
    p.roster((16,18))


def corridor(p,source,target,tone,left=9,right=9):
    old_house(p,tone)
    middle=p.w//2
    p.lane(3,(1,left),(middle,left),(middle,right),(p.w-2,right))
    p.square(p.path,(middle-3,min(left,right)-2,middle+3,max(left,right)+2))
    portal(p,source,1,left,"left",tone)
    portal(p,target,p.w-2,right,"right",tone)
    p.roster((middle+2,left-1))


@island("shady_house_123",base="plank",path="clay")
def cabinet(p):
    fixture(p,"shelf",*((x,5) for x in [5,7,9,14,16,18]))
    fixture(p,"desk",(6,14))
    p.object("archive",(16,13))
    p.prop("bench",(14,16),(9,16))
    p.object("cargo",(19,16))
    corridor(p,"shady_house_122","shady_house_124",AMBER,11,8)
    carpet(p,(7,7,14,10),AMBER)


@island("shady_house_124",base="slate",path="plank",size=(23,19),spawn=(11,10))
def storage(p):
    p.object("cargo",(4,6),(8,7),(16,14),(19,6))
    carpet(p,(6,9,16,11),STEEL)
    p.object("barrel",(4,14),(7,14),(14,6))
    p.prop("crate",(8,5),(17,6),(19,14),(16,7),(6,16))
    corridor(p,"shady_house_123","shady_house_125",AMBER,10,10)


@island("shady_house_125",base="plank",path="clay",size=(23,20),spawn=(11,12))
def bedroom(p):
    carpet(p,(4,5,7,8),STEEL)
    carpet(p,(15,5,18,8),IRIS)
    fixture(p,"bed",(5,7),(16,7))
    fixture(p,"shelf",(10,5),(12,5))
    fixture(p,"desk",(16,16))
    p.prop("tv",(4,15))
    p.object("cargo",(8,17))
    corridor(p,"shady_house_124","shady_house_127",WINE,10,12)
    carpet(p,(8,8,13,12),WINE)


@island("shady_house_127",base="plank",path="basalt",size=(27,18),spawn=(13,10))
def passage(p):
    fixture(p,"shelf",*((x,5) for x in [4,6,12,14,20,22]))
    p.prop("column",(9,6),(18,6),(9,13),(18,13))
    p.object("broken_sign",(5,14))
    p.object("crate",(22,14))
    corridor(p,"shady_house_125","shady_house_129",IRIS,9,9)
    carpet(p,(3,8,23,10),IRIS)


@island("shady_house_129",base="quay",path="plank",size=(27,18),spawn=(13,10))
def balcony(p):
    hull(p,STEEL)
    p.lane(3,(1,10),(25,10))
    p.lane(3,(5,10),(5,6),(21,6),(21,10))
    portal(p,"shady_house_127",1,10,"left",IRIS)
    portal(p,"shady_house_131",25,10,"right",WINE)
    p.rail("iron",(2,14),(24,14))
    p.box("pine",(1,15,25,16))
    p.box("plank",(2,8,24,13))
    p.rail("iron",(8,7),(11,7))
    p.rail("iron",(15,7),(18,7))
    p.prop("streetlamp",(4,13),(22,13))
    p.prop("bench",(7,13),(19,13))
    flowerbox(p,8,4,4)
    flowerbox(p,15,4,4)
    p.roster((17,10))


@island("shady_house_131",base="plank",path="slate",size=(56,42),spawn=(28,29))
def hideout_boss(p):
    old_house(p)
    p.lane(3,(28,40),(28,9))
    p.lane(3,(11,11),(11,26),(45,26),(45,11))
    p.lane(3,(28,32),(43,32),(47,34),(50,34))
    p.lane(3,(11,13),(45,13))
    p.square("slate",(21,7,35,20))
    briefing(p)
    carpet(p,(10,29,17,32),STEEL)
    carpet(p,(39,23,42,28),STEEL)
    p.prop("barrier",(19,21),(35,23))
    carpet(p,(26,7,30,38),WINE)
    medallion(p,28,15,5,WINE,"gear")
    carpet(p,(7,24,12,28),AMBER)
    carpet(p,(43,24,48,28),AMBER)
    carpet(p,(22,9,34,10),WINE)
    portal(p,"shady_house_129",28,40,"down",AMBER)
    fixture(p,"desk",(28,8),(10,23),(46,23))
    fixture(p,"shelf",*((x,5) for x in [5,7,9,13,15,17,39,41,43,47,49,51]))
    p.prop("column",*((x,y) for x in (19,37) for y in (8,16,24,31)))
    p.object("barrel",(7,11),(8,34),(14,32),(39,38),(47,9),(51,24))
    p.object("cargo",(5,18),(15,19),(41,11),(47,19),(44,36),(50,32))
    p.object("archive",(9,8),(41,21))
    p.prop("crate",(16,25),(7,21),(8,15),(16,35),(45,31),(48,36),(48,14))
    p.prop("bench",(12,29),(17,29),(11,36),(23,34),(33,34))
    p.rail("iron",(15,21),(23,21),(23,25))
    p.rail("iron",(33,25),(33,21),(41,21))
    p.rail("iron",(6,37),(17,37))
    p.rail("iron",(41,29),(52,29))
    p.roster((28,12),guests=[(24,14),(32,14),(28,17),(23,18),(33,18)])


def shelves(p,x,y,n,empty=False):
    """Double-sided shelves. A gap between banks stays traversable on both rows."""
    rect=cells(x,y-1,x+n-1,y)
    p.cover.update(rect)
    p.hard.update(rect)
    def draw(im):
        b=Facade(im,x*16,y*16-16).fill
        end=16*n-1
        b(0,0,end,31,"#4a4451","#302f40")
        b(2,1,end-2,5,"#9e8c83")
        b(2,3,end-2,4,"#c9b9a2")
        colors=["#ac5b53","#826889","#4e9485","#bd9161","#647f9f"]
        for row in range(3):
            v=12+row*8
            b(1,v,end-1,v+1,"#9c887d")
            b(1,v,end-1,v,"#e4ceb3")
            for i in range(3,end-5,7):
                if (i*7+x+y+row*3)%(8 if empty else 4)<(6 if empty else 1): continue
                b(i,v-5,i+4,v-1,colors[(x+i+row)%5])
                b(i,v-4,i+3,v-4,"#f4dfb0")
        for u in (1,end-2):b(u,3,u+1,30,"#817272")
    p.feature(draw)


def clues(p):
    for rect in [(7,25,12,26),(24,18,25,19),(11,10,11,10)]:
        p.hard.update(cells(*rect))
        p.cover.update(cells(*rect))
    def draw(im):
        ink="#393743"
        # Counter, conveyor rollers and cash register.
        f=Facade(im,7*16,25*16)
        b=f.fill
        b(0,0,95,31,"#805656",ink)
        b(1,1,94,24,"#b4b7ac",ink)
        b(3,4,67,20,ink)
        for x in range(5,66,5):
            b(x,5,x+2,19,"#75818c")
            b(x,5,x,17,"#a1a7a6")
        b(72,5,92,19,"#eed8ad",ink)
        b(74,-2,89,11,"#788084",ink)
        b(76,0,87,8,"#273640")
        b(81,3,86,4,"#aedc75")
        # Bent wire trolley.
        f=Facade(im,24*16,18*16+2)
        b=f.fill
        b(-2,0,6,3,"#dd6a63",ink)
        b(4,3,6,22,ink)
        b(6,21,26,23,ink)
        f.poly([(4,5),(31,5),(27,18),(5,18)],"#8b97a0",ink)
        for u in range(8,28,5):b(u,7,u+1,17,"#50515a")
        b(6,11,28,12,"#d6d5c6")
        for x in (8,24):f.oval(x-3,23,x+3,28,"#757578",ink)
        # A toy bear held up by a loose thread.
        f=Facade(im,11*16+8,10*16+2)
        f.fill(-8,11,8,14,"#645369")
        for u in (-6,6):f.oval(u-3,-10,u+3,-4,"#d4a771",ink)
        f.oval(-6,-4,6,8,"#b87a57",ink)
        f.oval(-8,-9,8,1,"#e6b37e",ink)
        for u in (-4,3):f.fill(u,-5,u+1,-4,ink)
        f.fill(-1,-3,1,-2,"#6b403c")
        f.fill(0,-20,0,-10,"#c9bba0")
    p.feature(draw)


@island("megamart",base="slate",path="pavers")
def mart(p):
    old_house(p,STEEL)
    abandoned_floor(p,"register")
    p.feature(floor_cracks)
    p.lane(3,(18,35),(18,6),(30,6),(30,4))
    p.lane(3,(18,29),(6,29),(6,10),(15,10),(15,18),(30,18))
    p.lane(3,(28,7),(28,29),(18,29))
    p.square("pavers",(11,27,23,31),(13,10,21,14))
    portal(p,"14",18,35,"down",STEEL)
    portal(p,"megamart_133",30,4,"up",IRIS)
    for x,y in [(8,6),(8,15),(8,20),(21,11),(21,16),(21,25),(7,32),(24,32)]:
        shelves(p,x,y,6,True)
    p.object("crate",(4,6),(10,22),(31,12),(29,26),(16,6))
    p.object("barrel",(4,18),(32,22))
    p.prop("crate",(12,8),(24,7),(28,22),(22,29),(14,13))
    p.object("broken_sign",(13,30))
    clues(p)
    p.roster((18,17),side=[(10,27),(24,20),(11,11),(15,16),(27,24),(7,7),(20,31)])


@island("megamart_133",base="slate",path="quay")
def stockroom(p):
    old_house(p,STEEL)
    abandoned_floor(p,"supply")
    p.lane(3,(1,10),(29,10))
    p.lane(3,(6,10),(6,15),(21,15),(21,11))
    portal(p,"megamart",1,10,"left",STEEL)
    portal(p,"megamart_134",29,10,"right",IRIS)
    for x in (3,12,22):shelves(p,x,5,6,True)
    p.object("cargo",(5,8),(17,8),(24,8),(9,14),(13,15),(27,16))
    p.prop("crate",(4,14),(15,15),(20,16),(21,8),(24,14))
    p.object("barrel",(21,16),(4,17))
    p.roster((17,10))


def floor_cracks(im):
    draw=ImageDraw.Draw(im)
    for x,y,turn in [(9,24,-1),(15,28,1),(22,19,1),(27,24,-1),(15,14,-1),(25,9,-1),(21,28,1)]:
        line=[(x*16+i*turn,y*16+j) for i,j in [(0,0),(11,8),(14,18),(29,17),(33,27),(45,34)]]
        draw.line([(a,b+1) for a,b in line],fill="#b0afbd")
        draw.line(line,fill="#515265")
        draw.line([line[2],(line[2][0]-4,line[2][1]+7),(line[2][0]-5,line[2][1]+16)],fill="#656373")


@island("megamart_134",base="slate",path="basalt")
def abandoned(p):
    old_house(p,IRIS)
    abandoned_floor(p,"studio")
    p.lane(3,(1,19),(18,19),(18,9))
    p.lane(3,(6,19),(6,27),(17,27))
    p.square("basalt",(12,14,24,24))
    portal(p,"megamart_133",1,19,"left",IRIS)
    for x,y in [(5,8),(14,8),(23,8),(6,15),(24,15),(5,32),(23,32)]:
        shelves(p,x,y,7,True)
    p.object("barrel",(30,25),(5,12),(25,12),(12,30))
    p.object("cargo",(7,23),(27,20),(15,12))
    p.object("broken_sign",(22,27))
    p.prop("crate",(8,12),(13,21),(28,7),(31,16),(26,30),(5,30))
    p.feature(floor_cracks)
    p.field("shade",(8,22,13,25),(23,17,31,21),(22,22,28,25),(14,26,17,31))
    p.roster((18,16),guests=[(16,17),(20,17),(17,21),(19,21),(14,18)])


@island("observatory",base="slate",path="quay")
def sky_lobby(p):
    hull(p,STEEL)
    p.lane(3,(14,19),(14,9),(22,9),(22,4))
    p.lane(2,(5,7),(5,15),(21,15),(21,10))
    p.square("quay",(7,8,17,12))
    guide_line(p,[(7,7),(7,9),(16,9),(19,6),(22,6),(22,3)])
    guide_line(p,[(4,13),(8,13),(8,11),(22,11),(24,13)],"#ffcd7d")
    carpet(p,(13,10,15,18),ICE)
    portal(p,"hokulani",14,19,"down",ICE)
    portal(p,"observatory_151",22,3,"up",STEEL)
    p.object("dish",(7,7))
    p.object("coil",(18,6),(24,14))
    p.object("reactor",(8,14))
    workbench(p,(12,7))
    p.prop("pc",(4,13),(16,7))
    p.prop("bench",(9,17),(20,17))
    p.notice(18,10,"观测室在东北角。小心脚边，充电车上的小家伙又跑散了。")
    p.roster((14,9),side=[(6,8),(7,15),(23,15),(25,7),(21,14)])


def board(im,x,y):
    f=Facade(im,16*x,16*y)
    b=f.fill
    b(-32,-55,31,-10,"#546680","#292e41")
    b(-30,-52,28,-15,"#183b54","#a1bbc7")
    for i in range(3):
        for j in range(3):
            if (i,j)==(1,1):continue
            a,c=-17+i*16,-45+j*12
            f.oval(a-4,c-4,a+4,c+4,"#8cdcd1","#136361")
            b(a-2,c-2,a,c-1,"#fff9c9")
    for i in range(-18,20,5):b(i,-13,i+2,-12,"#fbd17d")


@island("observatory_151",base="basalt",path="slate")
def sky_workshop(p):
    hull(p,STEEL,False)
    p.lane(3,(2,11),(36,11))
    p.lane(2,(7,11),(7,16),(32,16),(32,11))
    p.square("slate",(12,8,23,13),(27,7,34,13))
    p.lane(3,(1,11),(5,11))
    portal(p,"observatory",1,11,"left",ICE)
    guide_line(p,[(3,7),(3,9),(7,9),(9,7),(9,5),(15,5)])
    guide_line(p,[(16,6),(20,6),(23,9),(28,9),(30,7),(30,6)])
    guide_line(p,[(6,15),(10,15),(12,13),(21,13),(23,15),(35,15)],"#ffcd7d")
    guide_line(p,[(26,7),(26,6),(28,4),(31,4),(33,6)],"#ffcd7d")
    medallion(p,29,11,4,STEEL,"gear")
    workbench(p,(8,7),(22,7))
    p.object("telescope",(33,8),(30,6))
    p.object("coil",(3,7),(26,7))
    p.object("reactor",(6,15),(35,15))
    p.prop("pc",(23,15),(10,15))
    p.prop("bench",(12,18),(19,18))
    p.hard.update(cells(14,5,17,7))
    p.cover.update(cells(14,5,17,7))
    p.feature(lambda im:board(im,16,8))
    p.roster((26,10),guests=[(24,12),(27,8),(29,10),(22,11),(30,12)])


@island("royal_dome",base="basalt",path="pavers",size=(35,29),spawn=(17,20))
def dome(p):
    hull(p,ROSE,False)
    p.lane(3,(17,27),(17,7))
    p.lane(3,(4,19),(30,19))
    p.square("pavers",(9,8,25,17))
    def railings(im):
        q=ImageDraw.Draw(im)
        for a,b,y,color in ((2,8,8,ICE),(2,8,12,ICE),(26,32,8,JADE),(26,32,12,JADE),
                            (2,8,16,ROSE),(2,8,25,ROSE),(26,32,16,AMBER),(26,32,25,AMBER)):
            u,v=a*16,y*16-7
            q.rectangle((u,v,(b+1)*16-1,v+6),fill=color[4],outline=color[0])
            for c in range(u+6,(b+1)*16-5,14):
                q.polygon([(c-4,v+3),(c,v+1),(c+4,v+3),(c,v+5)],fill=color[2])
        for u in (13,21):
            for y in range(20,26):
                x=u*16;a=y*16
                q.rectangle((x+3,a,x+12,a+15),fill=AMBER[0])
                q.polygon([(x+8,a+2),(x+11,a+8),(x+8,a+14),(x+4,a+8)],fill=AMBER[2])
    p.feature(railings)
    carpet(p,(16,13,18,26),ROSE)
    medallion(p,17,13,7,AMBER,"four")
    portal(p,"royal",17,27,"down",ROSE)
    for x in [7,17,27]:
        p.object("dome_seats",(x,5),depth=2)
    for x in [5,29]:
        p.object("dome_seats",(x,10),(x,14),(x,23),depth=2)
    for x,y,c in [(11,11,ICE),(23,11,JADE),(11,17,ROSE),(23,17,AMBER)]:
        medallion(p,x,y,2,c,"rock")
    p.prop("column",(9,21),(25,21),(13,24),(21,24))
    p.prop("bench",(8,18),(26,18))
    p.visitor(5,20,"前排观众","rocker","四角的颜色都不一样。站在这里，谁先动都看得清楚！","up")
    p.roster((17,13),guests=[(12,11),(22,11),(12,17),(22,17),(17,9)])


@island("aether_base_8",base="frost",path="quay",size=(33,25),spawn=(15,15))
def field_base(p):
    hull(p,ICE)
    p.lane(3,(1,15),(26,15),(26,9))
    p.lane(3,(8,15),(8,9),(22,9),(22,15))
    portal(p,"8",1,15,"left",ICE)
    station.zone(p,(5,5,16,8))
    station.zone(p,(20,5,27,8))
    station.zone(p,(19,18,28,21),"#bc9165",(239,191,94,50))
    station.zone(p,(8,10,16,13),"#638994",(64,154,152,45))
    guide_line(p,[(2,15),(8,15),(8,9),(22,9)],station.CYAN)
    station.wayfinding(p,(4,15,"W",station.CYAN))
    p.prop("officecounter",(12,12))
    p.visitor(9,11,"驻站研究员","scientist","我们在这里比较不同海岸的水样。最右边那台是刚从潜水艇上拆下来的。","down")
    p.visitor(22,19,"实验助理","woman","这些是今天采的样本，先贴好标签才能送出去。","right")
    p.prop("bench",(6,19),(10,19))
    p.prop("plant_indoor",(3,6),(29,5),(30,20))
    p.prop("pc",(6,7),(22,6))
    workbench(p,(10,7),(25,20))
    p.object("capsule",(15,6),(26,7))
    p.rail("white",(5,17),(12,17),(12,20))
    p.rail("white",(18,17),(18,20),(24,20))
    flowerbox(p,3,21,6)
    p.roster((14,13),side=[(10,13),(27,15),(23,9),(15,19)])


def workbench(p,*points):
    for x,y in points:
        cells_used=cells(x-2,y-2,x+2,y)
        p.cover.update(cells_used)
        p.hard.update(cells(x-2,y-1,x+2,y))
    def draw(im):
        for x,y in points:
            f=Facade(im,x*16+8,y*16+16)
            b=f.fill
            b(-39,-28,38,-1,"#8794a0","#394759")
            b(-37,-26,36,-11,"#e4eee7","#606e7d")
            for u in [-34,-11,12]:
                b(u,-10,u+19,-3,"#b9c8ca","#626d7c")
                b(u+7,-9,u+12,-8,"#50667e")
            b(-29,-43,0,-22,"#667791","#2c394c")
            b(-26,-40,-3,-26,"#195169","#293d58")
            for j in range(3):
                b(-24,-38+4*j,-11+j*3,-37+j*4,"#87d9d7")
            b(-27,-20,-2,-15,"#556779")
            b(-24,-18,-5,-17,"#c5d2ce")
            b(6,-29,29,-22,"#6e91ae","#2d5862")
            for u in [10,17,24]:
                b(u,-35,u+3,-20,"#99dbe0","#3b586b")
                b(u+1,-28,u+2,-22,"#668ad9" if u==10 else "#62b889")
                b(u,-35,u+3,-34,"#d4755f")
    p.feature(draw)


def partition(p,l,t,r,b,glass=True):
    """Solid partitions, with inset glass and mullions at regular intervals."""
    rect=cells(l,t,r,b)
    p.cover.update(rect)
    p.hard.update(rect)
    def draw(im):
        a,c=l*16,t*16
        w,h=(r-l+1)*16,(b-t+1)*16
        box=Facade(im,a,c).fill
        box(0,0,w-1,h-1,"#496177","#26384c")
        box(1,2,w-2,h-5,"#88a5b6")
        box(1,1,w-2,3,"#e2eff0")
        box(2,h-6,w-3,h-5,"#bfced9")
        if glass:
            for y in range(5,h-11,26):
                for x in range(4,w-16,26):
                    box(x,y,x+23,y+19,"#63aac3","#375d6f")
                    box(x+1,y+1,x+22,y+7,"#8bcdcf")
                    box(x+1,y+2,x+22,y+3,"#c3eeee")
    p.feature(draw)


def containment(p,left,top,right,bottom,theme):
    """Recessed equipment well edged with a continuous solid guard rail."""
    box=cells(left,top,right,bottom)
    p.cover.update(box)
    p.hard.update(box)
    def paint(im):
        width,height=(right+1-left)*16,(bottom+1-top)*16
        f=Facade(im,left*16,top*16)
        b=f.fill
        ink,wall,rim,lamp,plate=theme
        for i,c in [(0,ink),(2,rim),(6,wall),(8,ink),(10,plate),(14,ink)]:
            b(i,i,width-i-1,height-i-1,c)
        for u in range(20,width-20,18):b(u,16,u+1,height-16,wall)
        for v in range(20,height-20,18):b(16,v,width-16,v+1,wall)
        for x in [20,width-27]:
            b(x-2,14,x+6,height-14,ink)
            b(x,14,x+3,height-14,rim)
            b(x,14,x+1,height-14,lamp)
        a=width//2
        count=max(1,round(height/152))
        for j in range(count):
            y=height*(j*2+1)//(count*2)
            r=min(a-32,height//(count*2)-16,56)
            for t,c in [(0,ink),(3,wall),(6,rim),(9,ink),(13,wall),(17,plate)]:
                if t<r:f.oval(a-r+t,y-r+t,a+r-t,y+r-t,c,ink)
            for u,v in VECTORS:
                b(a+u*(r-7)-4,y+v*(r-7)-4,a+u*(r-7)+4,y+v*(r-7)+4,lamp,ink)
            if r>=24:
                f.oval(a-14,y-14,a+14,y+14,rim,ink)
                f.oval(a-11,y-11,a+11,y+11,lamp,ink)
                f.oval(a-7,y-7,a+7,y+7,plate)
        for y in [4,height-8]:
            for x in range(22,width-20,32):
                b(x,y-2,x+6,y+4,lamp,ink)
    p.feature(paint)


@island("aether_lab",base="frost",path="quay")
def lab(p):
    # The central chamber separates two long corridors. Windows give advance
    # sight of the rooms beyond, and the cross-aisles join above and below.
    hull(p,ICE,False)
    for u in [7,25,41,65]:
        p.lane(3,(u,12),(u,81))
    for y in [12,26,44,63,81]:
        p.lane(3,(7,y),(65,y))
    p.lane(3,(12,81),(12,85))
    p.lane(3,(48,43),(48,47))
    p.lane(3,(48,43),(65,43))
    p.lane(3,(14,62),(14,75),(24,75))
    p.square("quay",(23,60,27,67),(39,9,43,16),(8,80,15,85))
    p.box("quay",(6,11,66,13),(6,25,66,27),(6,43,66,45),(6,62,66,64),(6,80,66,82))
    p.box("quay",(6,11,8,82),(24,11,26,82),(40,11,42,82),(64,11,66,82))
    p.prop("pc",(13,21),(20,21),(28,22),(30,22),(60,22),(62,22),(10,37),(19,37),(29,40),(44,38),(60,38),(28,52),(56,60),(45,74),(61,74))
    for x,y in [(5,6),(8,6),(12,6),(38,7),(44,7),(68,7),(71,7),(71,21),(71,52),(71,77)]:
        p.object("capsule",(x,y))
    for x in [9,27,45,55]:
        partition(p,x,29,x+8,30)
    for x in [4,15,28,45,55]:partition(p,x,66,x+7,67)
    for x,y in [(11,16),(29,18),(50,10),(52,37),(12,48),(28,59),(51,62),(10,71),(49,72)]:
        workbench(p,(x,y))
    for y in (8,19,33,49,69,78):
        shelves(p,69,y+4,5)
    for y in [23,39,58,76]:
        partition(p,11,y,20,y+1)
        partition(p,45,y,54,y+1)
    containment(p,31,31,37,40,JADE)
    containment(p,30,47,37,55,JADE)
    containment(p,28,68,37,77,ICE)
    containment(p,46,14,55,20,STEEL)
    containment(p,45,51,54,56,ICE)
    containment(p,13,31,18,37,STEEL)
    containment(p,12,51,19,57,JADE)
    p.object("reactor",(16,20),(33,23),(34,11),(58,36),(43,76))
    p.object("coil",(22,38),(59,57),(58,77),(64,7))
    p.prop("bench",(19,28),(28,42),(44,60),(58,42),(18,78),(47,84))
    p.object("cargo",(5,72),(16,73),(19,71),(20,75),(38,84),(52,84),(56,85),(61,85))
    p.prop("crate",(17,70),(22,75),(4,85),(7,86),(34,85),(35,84),(50,86),(54,85))
    for x in (17,22,31,47,53):
        shelves(p,x,6,5)
    for x in [4,36,64]:flowerbox(p,x,88,5,"#7ae6ed")
    p.rail("iron",(2,20),(4,20))
    p.rail("white",(22,47),(22,56))
    p.rail("iron",(59,66),(62,66))
    p.rail("iron",(56,50),(56,54))
    p.rail("white",(38,15),(38,24))
    p.lane(3,(12,89),(12,82))
    p.lane(3,(65,63),(75,63))
    portal(p,"aether_entrance",12,89,"down",ICE)
    portal(p,"aether_lab_b",75,63,"right",STEEL)
    p.notice(15,79,"蓝线在西边转弯。沿线往北，过了左手边的货箱再向东走，前面就是B实验室。")
    p.notice(28,65,"东侧通往B实验室，西南角是大堂电梯。")
    p.notice(43,26,"北面是样本库，南面是中央隔离仓。")
    guide_line(p,[(12,87),(12,81),(7,81),(7,63),(74,63)])
    guide_line(p,[(41,61),(41,12),(27,12)],station.GOLD)
    station.wayfinding(p,(12,85,"S",station.CYAN),(7,71,"N",station.CYAN),
                       *((x,63,"E",station.CYAN) for x in (13,32,49,60,71)),
                       *((41,y,"N",station.GOLD) for y in (55,36,20)))
    for rect in [(9,14,14,17),(27,16,32,19),(48,8,53,11),(50,35,55,38),
                 (10,46,15,49),(26,57,31,60),(8,69,13,72),(47,70,52,73)]:
        station.zone(p,rect)
    p.visitor(18,63,"运货员","man","沿着这条走廊往右，经过两排机柜就是B实验室。我送货都走这条路。","right")
    p.visitor(36,12,"档案员","scientist","观察记录全在这里。今天从B实验室送上来的那份，单独装了一只箱子。","up")
    p.roster((26,61))


def deck(p, rooms, tone=STEEL):
    """Raised catwalk over an inaccessible service deck. The outline and its
    solid edge derive from the very same union of floor rectangles."""
    space=set()
    for r in rooms:space.update(cells(*r))
    unused=cells(1,3,p.w-2,p.h-2)-space
    p.hard.update(unused)
    p.cover.update(unused)
    def paint(im):
        q=ImageDraw.Draw(im)
        ink,mid,rim,light,plate=tone
        for x,y in sorted(unused):
            a,b=x*16,y*16
            q.rectangle((a,b,a+15,b+15),fill="#1d2c42")
            if (x%7 in (3,4)):
                q.rectangle((a+3,b,a+11,b+15),fill="#25364e")
                q.rectangle((a+4,b,a+5,b+15),fill="#30435e")
                if y%4==0:q.rectangle((a+2,b+1,a+12,b+5),fill="#344960",outline="#142234")
            if (y-2)%12==0:
                q.line((a,b+9,a+15,b+9),fill="#344560",width=3)
                q.line((a,b+8,a+15,b+8),fill="#485973")
                if x%5==1:q.line((a+6,b+8,a+10,b+8),fill="#509caa",width=2)
        for x,y in sorted(space):
            for dx,dy in VECTORS:
                if (x+dx,y+dy) not in unused:continue
                u,v=16*x+8,16*y+8
                for offset,c in [(13,ink),(12,plate),(11,mid),(10,ink),(9,light),(8,rim),(7,mid),(6,ink)]:
                    a,b=u+dx*offset,v+dy*offset
                    q.line((a+dy*8,b+dx*8,a-dy*8,b-dx*8),fill=c)
                if dy==1 and x%3==0:
                    q.rectangle((u-4,v+6,u+4,v+12),ink)
                    q.rectangle((u-2,v+8,u+2,v+10),light)
    p.feature(paint)


def guide_line(p,points,color="#7ce9e3"):
    """A continuous colour band helps with turns long before a door is on screen."""
    def paint(im):
        q=ImageDraw.Draw(im)
        coords=[(16*x+8,16*y+8) for x,y in points]
        for w,k in [(6,"#34526b"),(4,"#53969f"),(2,color)]:
            q.line(coords,fill=k,width=w,joint="curve")
        for a,b in coords[1:-1]:
            q.ellipse((a-5,b-5,a+5,b+5),fill=color,outline="#294061",width=2)
    p.feature(paint)


@island("aether_lab_b",base="frost",path="quay")
def lab_b(p):
    hull(p,ICE,False)
    # Airlock in the south, a loop through the secure lab, and a single
    # observation bridge to the isolated northern archive.
    rooms=[(5,74,29,89),(13,59,19,74),(11,54,34,68),
           (21,27,34,55),(16,25,33,40),(31,32,43,39),
           (39,24,57,55),(35,36,66,51),(40,47,56,66),
           (25,57,41,63),(45,18,51,27),(31,6,61,20)]
    deck(p,rooms,ICE)
    p.box("quay",(14,72,18,88),(14,58,28,71),(24,32,29,60),(25,58,51,62),
          (28,33,40,37),(46,18,50,57),(36,41,65,45))
    p.lane(3,(16,89),(16,60),(48,60),(48,14))
    p.lane(3,(26,60),(26,35),(48,35))
    p.lane(3,(40,43),(62,43),(62,48))
    p.lane(3,(40,14),(56,14))
    p.square("quay",(8,79,26,87),(12,58,31,65),(38,36,55,49),(25,31,31,38))
    guide_line(p,[(16,88),(16,61),(48,61),(48,51)])
    guide_line(p,[(26,58),(26,35),(40,35)],station.GOLD)
    guide_line(p,[(48,37),(48,14)],station.BLUE)
    station.wayfinding(p,(16,85,"S",station.CYAN),(16,71,"N",station.CYAN),
                       (20,61,"E",station.CYAN),(39,61,"E",station.CYAN),
                       (26,50,"N",station.GOLD),(26,39,"N",station.GOLD),
                       (48,30,"N",station.BLUE),(48,19,"N",station.BLUE))
    station.zone(p,(7,75,13,80),"#aa906d",(234,198,104,52))
    station.zone(p,(20,75,26,80),"#aa906d",(234,198,104,52))
    portal(p,"aether_lab",16,89,"down",STEEL)
    medallion(p,48,43,5,STEEL,"gear")
    workbench(p,(11,79),(23,79),(24,29),(38,12),(54,12),(43,29),(53,29),(62,41))
    partition(p,8,82,13,83)
    partition(p,19,82,26,83)
    partition(p,29,42,31,50,False)
    partition(p,41,32,44,33)
    partition(p,52,32,55,33)
    partition(p,50,55,55,56)
    partition(p,19,56,23,57)
    containment(p,41,52,45,57,JADE)
    containment(p,31,26,33,31,ICE)
    containment(p,57,46,60,50,ICE)
    p.object("capsule",(34,10),(58,10),(34,16),(59,16),(52,20),(44,20),
             (22,36),(46,27),(53,64),(19,66),(29,66),(33,61))
    p.object("coil",(45,11),(48,11),(53,51),(19,39))
    p.object("reactor",(18,31),(65,49),(43,64))
    p.object("archive",(21,32),(31,38),(19,62),(29,62),(26,86))
    p.object("cargo",(8,77),(25,76),(8,86),(32,58))
    p.prop("pc",(24,37),(54,39),(30,32),(44,18),(52,18),(22,66),(21,87),(51,64))
    p.prop("bench",(18,32),(46,64),(21,85),(12,87))
    p.prop("plant_indoor",(10,81),(24,81),(34,19),(56,19),(14,66))
    p.prop("crate",(6,78),(25,78),(8,85),(12,76),(21,76))
    for x,y,w in [(37,8,6),(50,8,6),(17,27,4),(27,55,5),(55,38,5)]:
        shelves(p,x,y,w)
    for x,y,h in [(14,68,6),(18,68,6),(46,21,5),(50,21,5),(22,42,10),(28,43,8)]:
        p.rail("iron",(x,y),(x,y+h-1))
    for x,y,w in [(33,58,6),(33,62,6),(36,37,4),(34,34,5),(57,50,5)]:
        p.rail("white",(x,y),(x+w-1,y))
    p.notice(18,85,"B实验室　从气闸沿蓝线前往观察台，黄色支线通往西侧样本台。")
    p.notice(24,62,"往东去观察台，往北是样本台。要返回主实验区，请走南侧的气闸。")
    p.notice(45,38,"观察台　向北过栈桥，尽头是独立保存的研究档案。")
    p.roster((48,41),side=[(44,43),(53,37),(24,43),(25,32)],guests=[(45,40),(49,39),(50,45),(44,41),(47,47)])
