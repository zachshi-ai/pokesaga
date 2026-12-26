"""Arrival halls. Keep the street, north flight and cleared return paired."""
from .galar_rooms import Room,interior
from .shops import JADE,PEARL,DENIM,COIN,PLUM,BAMBOO,RUBY
from .island_halls import portal,AMBER,WINE,IRIS,ICE,STEEL
from .habitation import PALE,INK,GOLD,WOOD,clock,register,carpet
from .galar_style import clothing
from .postwick_rooms import trophy_shelf
from .railway import number

ADDED={2:"hulbury",4:"stow",6:"circhester"}
HALLS={1:"turffield_pitch_room",5:"ballonlea_fairy_room",7:"spikemuth_club_room",
       **{n:city+"_hall_room" for n,city in ADDED.items()}}


def legacy(mid,key):
    for n,city in ADDED.items():
        if {mid,key}=={"galar_"+city,f"galar_gym_{n}_mission"}:
            return "galar_"+HALLS[n]
    return key


def include(maps):
    # The former direct entrances have no reception floor. Split each
    # existing pair, retaining the street plot and both end coordinates.
    for n,city in ADDED.items():
        street="galar_"+city
        hall="galar_"+HALLS[n]
        field=f"galar_gym_{n}_mission"
        routes=[]
        for src,dst,arrival,trigger in [(field,street,[11,12],"down"),(street,field,[11,4],"step")]:
            w,=[w for w in maps[src]["warps"] if w["to"]["map"] in (dst,hall) and not w.get("lane")]
            if w["to"]["map"]==dst:
                routes.append(dict(at=arrival,trigger=trigger,to=w["to"].copy()))
                w["to"]=dict(region="galar",map=hall,at=arrival)
        if hall not in maps:
            if len(routes)!=2:raise ValueError((hall,"unpaired doors"))
            name=maps[field]["name"].partition("・")[0]+"・接待大厅"
            maps[hall]=dict(name=name,style="interior",biome="interior",switch_room="pitch",
                            switch_field_revision=1,hoenn_art={"p":[]},warps=routes,spawn=[11,12],
                            size=[23,15],objects=[],npcs=[])


# Rim, stroke, cloth, thread, accent.
CLUB={
    1:("#305956","#488b60","#89c86a","#fff4bd","#d9f78c"),
    2:("#285170","#367aab","#51b9cc","#e1ffff","#aedbff"),
    3:("#872d36","#b74733","#ee7440","#fff1bd","#ffc852"),
    4:("#6d4134","#a85336","#e78c38","#fff5c0","#f2d571"),
    -4:("#463461","#624890","#8263b2","#f6edfb","#95e1cc"),
    5:("#773761","#a34a82","#df83b3","#fff2e0","#f6b7dc"),
    6:("#754730","#ac7442","#caa462","#fff4b1","#e08049"),
    -6:("#245971","#3789a3","#9edfe1","#ffffff","#d6f2ff"),
    7:("#373045","#665371","#99749a","#ffedf4","#f5809e"),
    9:("#2f365c","#475090","#646ac0","#fff5b5","#ffd966"),
    8:("#36325a","#435689","#577ac2","#fffde6","#ee7559")
}


def emblem(d,u,v,n):
    rim,shade,c,thread,a=CLUB[n]
    def path(*points,w=2,k=thread):
        d.line([(u+x,v+y) for x,y in points],k,width=w)
    def dot(x,y,r,k=thread):
        d.ellipse((u+x-r,v+y-r,u+x+r,v+y+r),k)
    # Hand-set house emblems for the flags, upholstery and match lane.
    if n==1:
        d.polygon([(u-7,v+3),(u-4,v-4),(u+7,v-7),(u+5,v+2),(u-1,v+6)],thread)
        path((-6,5),(3,-3),w=1,k=shade)
    elif n==2:
        d.polygon([(u-6,v),(u,v-9),(u+6,v)],thread)
        dot(0,1,6)
        path((-3,1),(-3,3),(-1,4),(2,4),w=1,k=c)
    elif n==3:
        d.polygon([(u-7,v+3),(u-4,v-5),(u-2,v-1),(u+1,v-9),(u+7,v+1),(u+5,v+6),(u-5,v+6)],thread)
        path((-3,4),(0,-1),(2,4),k=c)
    elif n==4:
        for x in (-5,4):
            path((x-2,-6),(x+1,1),(x-1,5))
        path((-6,-3),(6,1),(0,6),(-6,3),(5,-2))
    elif n==-4:
        path((-7,5),(-6,-3),(-2,-6),(3,-6),(6,-2),(7,5),(3,3),(0,6),(-3,3),(-7,5))
        dot(-2,-1,1);dot(3,-1,1)
    elif n==5:
        for x,y in [(0,-5),(5,-1),(3,4),(-3,4),(-5,-1)]:dot(x,y,3)
        dot(0,0,2,k=shade)
    elif n==6:
        path((-7,5),(-2,-5),(1,1),(4,-4),(7,5),(-7,5))
        path((1,1),(-1,4))
    elif n==-6:
        for x,y in [(0,7),(6,4),(6,-4)]:path((-x,-y),(x,y),w=2)
        for x,y in [(0,6),(-5,-3),(5,-3)]:dot(x,y,2)
    elif n==9:
        d.polygon([(u-7,v-5),(u-3,v-1),(u,v-7),(u+3,v-1),(u+7,v-5),(u+5,v+3),(u-5,v+3)],a)
        path((-5,5),(5,5))
        dot(0,0,1,k=rim)
    elif n==7:
        path((-3,5),(-3,-4),(5,-6),(5,3))
        dot(-5,4,2);dot(3,2,2)
    else:
        path((-7,-6),(-6,1),(1,7),(7,-5),(1,-2),(-7,-6))
        path((-4,0),(3,2))


def pennants(d,center,n):
    rim,shade,c,thread,a=CLUB[n]
    for s in (-1,1):
        x=center*16+8+s*44
        d.rectangle((x-13,19,x+13,22),GOLD,INK)
        for o,h,k in ((0,54,rim),(2,51,c),(3,49,shade)):
            d.polygon([(x-10+o,22),(x+10-o,22),(x+10-o,h-6),(x,h),(x-10+o,h-6)],k)
        emblem(d,x,35,n)
        d.line((x-8,24,x+8,24),a)
    d.rounded_rectangle((center*16,16,center*16+16,30),3,shade,INK)
    number(d,center*16+8,23,abs(n),thread)


def patch(d,x,y,n):
    u=x*16+8;v=y*16+8
    rim,shade,c,thread,a=CLUB[n]
    for r,k in [(21,rim),(20,thread),(18,c),(16,shade),(14,rim),(13,shade)]:
        d.ellipse((u-r,v-r,u+r,v+r),k)
    for i in (11,17):
        for sign in (-1,1):
            d.line((u-2,v+sign*i,u+2,v+sign*i),a)
    emblem(d,u,v,n)


def edition(p,image):
    """Use the same physical floor and register for each edition."""
    n=p.data.get("arena_lobby")
    if n not in (4,6):return
    from PIL import ImageDraw
    alternate=image.copy()
    pen=ImageDraw.Draw(alternate)
    # Change the banners, full length runner and the local uniform.
    carpet(pen,(10,4,12,12),PLUM if n==4 else JADE,n%4)
    if n==6:outfit(pen,-n)
    pennants(pen,11,-n)
    patch(pen,11,8,-n)
    approach(pen,-n)
    p.sheets[p.data["hoenn_art"]["scene"][0][:-4]+"_shield.png"]=alternate


def booth(r,x,n,y=6):
    p=r.p
    r.block(x-2,y,x+2,y,counter=True)
    r.paint(register,x-2,y,5,"desk",r.theme)
    p.data["arena_desk"]=[x,y-1]
    p.actors.add((x,y-1))
    r.mat((x-2,y+1,x+2,y+2),1)
    r.plants((x-3,y),(x+3,y),kind=n%3)


def gate(r,n,flight,tint):
    p=r.p
    p.data["arena_lobby"]=n
    p.data["hoenn_art"]["field_framing"]={"zoom":1.52}
    r.mat((10,4,12,12),n%4,tint)
    r.entry(10 if n in (1,5,7) else 11,13)
    portal(p,"turffield_mission" if n==1 else f"gym_{n}_mission",11,3,"up",flight)
    r.paint(pennants,11,n)
    r.paint(patch,11,8,n)
    r.paint(approach,n)


def stage(d,x,y,w,style):
    a=x*16;b=y*16+14
    dark="#303047";glow="#fbaf69"
    for i in range(w):
        u=a+i*16
        if style=="amp":
            d.rounded_rectangle((u,b-23,u+15,b),2,"#6f6277",INK)
            d.rectangle((u+1,b-19,u+14,b-2),dark,INK)
            for s in [3,6,9,12]:d.point((u+s,b-21),glow)
            for z,k in [(6,"#97849c"),(5,dark),(3,"#544963"),(1,PALE)]:
                d.ellipse((u+8-z,b-10-z,u+8+z,b-10+z),k)
        elif style=="mic":
            d.ellipse((u+1,b-5,u+14,b),dark,INK)
            d.line((u+7,b-5,u+7,b-16,u+3,b-20),INK,3)
            d.line((u+7,b-5,u+7,b-16,u+3,b-20),"#928693")
            d.ellipse((u,b-24,u+6,b-18),PALE,INK)
        else:
            d.rectangle((u,b-12,u+15,b),WOOD,INK)
            d.rectangle((u+1,b-11,u+14,b-3),"#64607b",INK)
            for j in range(4):
                l=u+3+j*3
                d.line((l,b-10,l,b-4),INK)
                h=b-5-((i+j*3)%5)
                d.line((l-1,h,l+1,h),(PALE,glow,"#61dcd3")[j%3],2)


def sound(r,x,y,w,style):
    r.block(x,y,x+w-1,y)
    r.paint(stage,x,y,w,style)


def placard(d,x,y,theme,tokens):
    a=x*16;b=y*16+14
    for i,n in enumerate(tokens):
        u=a+16*i
        d.rectangle((u+4,b-4,u+11,b),WOOD,INK)
        d.rectangle((u+1,b-21,u+14,b-3),theme[0],theme[1])
        for j,c in enumerate(n):
            d.ellipse((u+5,b-19+5*j,u+9,b-15+5*j),c,INK)


@interior("galar_turffield_pitch_room",23,15)
def field(p):
    r=Room(p,(1,3,21,13),JADE,[(2,2),(5,2),(18,3)],floor="plank")
    gate(r,1,AMBER,JADE)
    booth(r,5,1)
    from .domestic import plant_box
    r.block(3,3,6,3)
    r.paint(plant_box,3,3,4,1)
    # A rack of rosettes and a view of the flock count at the right.
    trophy_shelf(r,15,3,5)
    r.read(17,3,"草编花环上别着四条小缎带。每过一座牧场，就点亮一条。",arena_record=1)
    r.mat((14,7,20,11),1,BAMBOO)
    r.couch(15,7,3)
    r.plants((20,3),(19,7),(2,11),(7,11))
    r.couch(3,11,4)
    p.visitor(15,9,"小牧童","schoolkid","我看见狗跑过来，羊群就散了！先找牵狗的训练家比试吧。","up")
    p.visitor(7,8,"牧场帮工","breeder","羊不往前走时，绕到它背后，把自己的影子留在后面。","left")


@interior("galar_hulbury_hall_room",23,15)
def tide(p):
    r=Room(p,(1,3,21,13),DENIM,[(2,4),(17,4)],floor="quay")
    gate(r,2,ICE,DENIM)
    booth(r,17,2,7)
    r.appliance(2,3,5,"tank")
    r.appliance(15,3,5,"tank")
    r.couch(3,11,4)
    r.block(3,7,5,7)
    r.paint(placard,3,7,DENIM,[["#e34f50"]*2,["#eec24b"]*3,["#55aff7"]*2])
    r.read(4,7,"三根小管按颜色各接成一组。打开一边，另一边就会停止出水。")
    r.plants((2,7),(6,7),(20,11),(2,11),kind=1)
    r.mat((14,10,19,12),3,JADE)
    r.couch(15,11,4)
    p.visitor(7,7,"水闸检修员","sailor","别只盯着眼前的水幕。转动阀门后，回头看看来路。","up")
    p.visitor(15,8,"候场选手","swimmer_f","从码头看，这儿的屋顶像一面船帆。","left")


@interior("galar_stow_hall_room",23,15)
def carousel(p):
    r=Room(p,(1,3,21,13),BAMBOO,[(2,2),(18,2)],floor="sandstone")
    gate(r,4,AMBER,COIN)
    booth(r,5,4,5)
    r.mat((15,5,19,9),2,COIN)
    r.library(16,3,4)
    r.plants((15,3),(20,3),(6,10),(2,10),kind=2)
    r.couch(3,10,3)
    r.couch(16,11,4)
    r.block(17,7,17,7)
    r.paint(placard,17,7,COIN,[["#c1443e","#f4c547","#c1443e"]])
    r.read(17,7,"试车场示意图。站在座椅两侧调整朝向，从下方按 A 入座。")
    p.visitor(15,8,"座椅技师","man","过弯前要看好红色弹簧的位置。","right")
    p.visitor(7,8,"遗迹向导","ruin_maniac","我进来取张座椅赛道的草图。你看，和山崖上刻下的旋纹很像。","right")


@interior("galar_ballonlea_fairy_room",23,15)
def theatre(p):
    r=Room(p,(1,3,21,13),PLUM,[(3,3),(17,3)],floor="plank")
    gate(r,5,IRIS,PEARL)
    booth(r,17,5,5)
    r.mat((2,4,7,10),1,PLUM)
    r.paint(drapes,1,8)
    r.paint(drapes,14,21)
    r.couch(3,5,4)
    r.couch(3,8,4)
    r.plants((2,5),(7,5),(2,8),(7,8),(20,11),(14,11),kind=2)
    r.library(3,3,4)
    r.plants((3,11),(6,11),kind=2)
    r.appliance(15,11,5,"gallery")
    r.read(17,11,"这里贴着以前的节目单。每张都把演员的名字排在最上面。")
    p.visitor(4,6,"剧场常客","old_woman","台上的人问起你刚才的对手，可别连她的名字都记不住。","up")
    p.visitor(15,8,"编剧","beauty","在这里，答对问题也能扭转战局。","down")


@interior("galar_circhester_hall_room",23,15)
def detector(p):
    r=Room(p,(1,3,21,13),DENIM,[(2,3),(18,3)],floor="limestone")
    gate(r,6,STEEL,DENIM)
    booth(r,5,6,7)
    r.block(3,3,7,3)
    r.paint(outfit,6)
    r.mat((14,5,20,9),3,COIN)
    trophy_shelf(r,16,3,4)
    r.couch(15,10,4)
    r.couch(4,11,4)
    r.block(15,7,18,7)
    r.paint(placard,15,7,DENIM,[["#b6d6b6"],["#92cd78"],["#ebba6f"]*2,["#d25453"]*3])
    r.read(16,7,"探测器从一格跳到三格时，先横移一步，再试着向前。")
    r.plants((3,11),(20,10),(15,3),(20,3),kind=1)
    p.visitor(15,8,"测量员","scientist","仪表跳得越快，你就越靠近陷坑。","up")
    p.visitor(7,9,"登山客","hiker","走到标记线再松口气。鞋印可不会告诉你哪里有洞。","left")


@interior("galar_spikemuth_club_room",23,15)
def club(p):
    r=Room(p,(1,3,21,13),PLUM,[],floor="teak")
    gate(r,7,WINE,PLUM)
    booth(r,17,7,7)
    r.paint(drapes,1,8)
    r.block(15,3,19,3)
    r.paint(clothing,17,3,["#755376","#c0678c","#46495e"])
    r.mat((2,4,8,8),3,PEARL)
    sound(r,2,4,2,"amp")
    sound(r,7,4,2,"amp")
    sound(r,5,6,1,"mic")
    sound(r,4,10,3,"mixer")
    r.read(5,10,"调音台上贴着一张纸条。最后一轮的鼓点留给观众来打。")
    r.couch(15,11,5)
    r.plants((14,10),(20,10),kind=2)
    p.visitor(8,9,"调音师","rocker","喇叭倒是有两对，这儿可没极巨化的能量点。","up")
    p.visitor(15,9,"听众","pokefan_f","我攒了好久的钱才买到前排票。顺着北门走，就能听到地下舞台的欢呼声。","left")


def drapes(d,x,r):
    a=x*16;b=r*16+15
    d.rectangle((a,16,b,19),WOOD,INK)
    for u in range(a,b-7,10):
        d.polygon([(u,20),(u+9,20),(u+5,32)],"#ab5072","#662d4f")
        d.point((u+5,33),GOLD)
    for u,s in ((a,1),(b,-1)):
        for i,c in [(14,"#642c51"),(12,"#ad4973"),(8,"#e48591"),(5,"#98365d")]:
            d.polygon([(u,20),(u+s*i,20),(u+s*i//2,41),(u+s*i,52),(u,54)],c)
        d.line((u,41,u+7*s,41),GOLD,2)


def outfit(d,n):
    rim,base,c,thread,a=CLUB[n]
    clothing(d,5,3,[base,c,a])


def approach(d,n):
    # Inlaid paths point to the test. The sides stay flush with the floor.
    rim,shade,c,thread,a=CLUB[n]
    for x,sign in [(9,-1),(13,1)]:
        u=x*16+8
        for v in [79,105,131,157,183]:
            if abs(n) in (1,5):
                for j,k in [(0,shade),(2,c)]:
                    d.polygon([(u-4+j,v),(u,v-6+j),(u+4-j,v),(u,v+6-j)],k)
            if n==2:
                d.line((u-4,v-2,u,v+2,u+4,v-2),shade,2)
                d.line((u-4,v+2,u,v+6,u+4,v+2),thread,2)
            if abs(n) in (4,6):
                d.rectangle((u-3,v-3,u+3,v+3),shade,rim)
                d.rectangle((u-1,v-1,u+1,v+1),a)
            if n==7:
                for j,k in enumerate([4,1,6,3,5]):
                    d.line((u-5+j*2,v-k,u-5+j*2,v+k),shade,1)
    if n==7:
        d.line((2*16+7,4*16+14,2*16+7,9*16+4,5*16+7,9*16+4,5*16+7,10*16),INK,2)
