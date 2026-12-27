"""Two decades of the resort district. Maintain a continuous swimming boundary."""
from PIL import Image,ImageDraw
import numpy as np

from .districts import district,retire,shop,fixture,building,row,rail,local,notice,pads,reopen
from .spokes import grove
from .avenues import enter
from .east_unova import neighbors
from .quays import medallion
from .bungalows import IVORY
from .tiles import sprite,surface,speckle,rail as edge
from .boulevard import disc,texture


def sea(p,*rects):
    """One shallow-water tile row at the join had the wrong terrain in both
    eras. Walk and Surf must agree on both banks, including the destination
    tuple on the directional warp. Keep the old dry spawn for save repair.
    """
    for l,t,r,b in rects:
        for y in range(t,b+1):
            for x in range(l,r+1):
                if p.fixed[y,x] or p.step[y,x] or (x,y) in p.guests or (x,y)==p.spawn:
                    raise ValueError((p.id,"occupied shore",x,y))
                p.wet[y,x]=True
                p.dry[y,x]=False
                p.hard.add((x,y))
                p.data["physics"]["water"][y][x]=1
    for w in p.warps:
        if w.get("source_warp")=="matrix":
            x,y=w["at"]
            w["to"]["surf_arrival"]=bool(p.wet[y,x])
    p.data["street_plan"]=1
    p.data["street_disjoint"]=True


def parasol(p,x,y,tone):
    fixture(p,building("parasol_"+tone),x+1,y+1,anchor=[27,43],width=2,depth=2)


def resort(p):
    retire(p,"08f78139","1f5ab3ea","6d3b663c")
    shop(p,"clinic",56,11,mat="rose")
    shop(p,"lane_gateway",48,7,width=5)
    screen_gate(p)
    p.lane(3,(48,7),(48,13),(56,13),(56,11))
    p.lane(3,(48,13),(50,14),(50,17),(63,17),k="shell")
    p.lane(3,(48,7),(48,12),(50,13),(56,13))
    p.lane(2,(56,13),(59,13))
    p.lane(3,(50,17),(48,22),(28,22),(17,22),(17,31),k="shell")
    p.lane(2,(30,22),(30,18),k="shell")
    p.lane(2,(47,15),(47,18),(49,18),k="shell")
    # The open beach is sand. Keep its rolling edge and foam. Only add
    # a few shell trails below the end of each staircase.
    p.existing((45,16,63,31),(14,21,44,29),(14,31,44,31),(19,30,44,30))
    p.box("shell",(45,6,52,16),(53,8,59,14))
    p.paving((53,9,59,13),(47,7,51,13),(47,14,51,15))
    p.box('promenade',(47,8,51,15),(53,9,59,14))
    row(p,"lantern",(46,12),(52,12))
    row(p,"planter",(54,11),(58,11))
    notice(p,59,12,"蓝莓学园的接驳点在东边。沿着下面的海滩走，会到涟漪湾。")
    local(p,52,17,"救生员","过了那几块黑礁，水就深了。要去南边的道路，沿海滩绕过去也行。",27,"right")
    sea(p,(19,31,52,31))
    p.sail((49,22),(50,22),(58,21),(63,21),(34,31),(17,29))


@district("bw","undella",path="promenade",yards=False)
def manor(p):
    resort(p)
    enter(p,[(48,7),(12,11),(25,11),(32,11),(40,11)])
    # The veranda stands above the actual threshold, and the foot of
    # the stairs opens to an unbroken ornamental garden.
    reopen(p,(9,11,17,12),(4,13,18,19))
    p.paving((2,2,20,19),(20,13,22,19),(19,9,21,12),(2,2,17,13))
    shop(p,"estate",12,11,depth=6,width=13)
    shop(p,"terrace",25,11,width=5)
    shop(p,"surf",32,11)
    shop(p,"salon",40,11,width=4)
    p.lane(3,(3,14),(12,14),(12,11))
    p.lane(3,(12,14),(20,14),(23,13),(48,13))
    p.lane(2,(7,14),(7,18),(12,18),(12,14))
    p.lane(2,(7,18),(4,21),(4,23),(6,24),(10,24),(11,21),(8,18))
    p.lane(2,(25,11),(25,13))
    p.lane(2,(32,11),(32,14))
    p.lane(2,(40,11),(40,13))
    p.lane(2,(17,30),(13,30),k="shell")
    p.lane(2,(30,17),(30,22),k="shell")
    p.existing((29,18,32,21))
    p.paving((2,20,11,24))
    p.bed("mix",(18,10,18,12))
    p.oval("meadow",(2,11,8,17),(12,11,21,19),(3,19,10,24))
    p.bed("mix",(6,11,10,12),(14,11,17,12),(15,17,18,18),(9,16,10,16),(5,21,5,23),(10,21,10,22))
    p.bed("rose",(2,3,4,7),(3,16,5,18),(13,19,16,19),(2,22,2,23),(19,8,19,12))
    row(p,"bench",(16,16),(5,12))
    row(p,"palm",(3,10),(19,10),(6,17),(18,18),(29,11),(36,11),(44,11),width=1)
    row(p,"lantern",(10,11),(14,11),(24,15),(38,15))
    rail(p,"hedge",(3,19,4,19),(13,19,16,19),(19,19,21,19))
    reopen(p,(30,16,32,17))
    p.lane(3,(31,13),(31,21))
    rail(p,"fence",(27,16,29,16),(33,16,43,16))
    stairs(p,30,32,16,17)
    p.box("shell",(22,17,26,19),(28,17,44,22))
    p.paving((23,18,25,19),(28,18,43,19))
    beach(p,(35,22),(28,18,43,20),(12,28,13,29),(11,30,12,30))
    parasol(p,34,18,"rust")
    parasol(p,41,18,"teal")
    p.data["street_refuges"]=[[42,18,43,18],[42,19,43,19]]
    fixture(p,"palm",24,19,width=1)
    p.paving((23,18,26,20))
    beach(p,(26,15),(23,18,26,21))
    row(p,"palm",(23,17),width=1)
    local(p,10,17,"园丁","宅子西面挡得住海风。喷泉旁这几株花，开得比海边早半个月。",23,"left")
    local(p,36,20,"拾贝人","退潮的时候，沿着礁石找，有时能捡到一对花纹完全相同的贝壳。",17,"down")
    neighbors(p,{(42,15):("度假客","从栅栏这边能看到整片海滩。要下去，走中间那道台阶就行。")})
    # Replace the old white placeholders and level the terrace beneath the tables.
    fountain(p,7,22)
    p.linking([(12,12),(25,12),(32,12),(40,12),(48,8),(56,12),(59,13),
        (63,17),(17,31),(13,30),(21,14),(11,18)])


def fountain(p,x,y):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a,b=x*16+8,y*16+8
        for radius,dy,ink in ((23,2,"#614d51"),(22,0,"#9b8b7e"),(21,-2,"#ffefc7"),(18,-2,"#896e5b"),
                (17,-2,"#447fa0"),(15,-1,"#6fbcca"),(12,0,"#9adee9")):
            r=round(radius*.75)
            d.ellipse((a-radius,b+dy-r,a+radius,b+dy+r),fill=ink)
        d.ellipse((a-8,b-6,a+8,b+2),fill="#beb197",outline="#756260")
        d.rectangle((a-2,b-17,a+2,b-2),fill="#ffe3b7",outline="#775751")
        d.ellipse((a-11,b-23,a+11,b-14),fill="#e5c899",outline="#725d53")
        d.ellipse((a-9,b-22,a+9,b-17),fill="#5cacc8",outline=IVORY)
        for j in (-1,1):
            d.line([(a,b-20),(a+j*4,b-28),(a+j*9,b-26),(a+j*13,b-7)],fill="#d9fbf5",width=2)
            d.line((a+j*11,b-6,a+j*15,b-6),fill="#f2fff6")
    p.depth.append(draw)



def beach(p,swatch,*patches):
    """Continue the local sand pattern beneath furniture instead of placing a
    rectangular sample of foreign sand, retaining all existing foam rows."""
    key,x,y=p.art["scene"]
    u=swatch[0]*16-x
    v=swatch[1]*16-y
    tile=sprite(key).crop((u,v,u+16,v+16))
    def veil(pic):
        for l,t,r,b in patches:
            for j in range(t,b+1):
                for i in range(l,r+1):
                    if p.wet[j,i]:raise ValueError((p.id,"sand in water",i,j))
                    pic.paste(tile,(i*16,j*16))
    p.depth.append(veil)


def stairs(p,left,right,top,bottom):
    assert p.dry[top:bottom+1,left:right+1].all()
    def stair(pic):
        d=ImageDraw.Draw(pic)
        a,b=left*16,(right+1)*16-1
        t=top*16
        for j in range(t,(bottom+1)*16,8):
            d.rectangle((a,j,b,j+7),fill="#c2a585",outline="#84635a")
            d.rectangle((a+1,j+1,b-1,j+4),fill="#ebce9f")
            d.line((a+1,j+1,b-1,j+1),fill="#fff1c2")
        for i in (a,b-4):
            d.rectangle((i,t-4,i+4,(bottom+1)*16-1),fill="#b58253",outline="#6d4e49")
            d.line((i+1,t-2,i+1,(bottom+1)*16-2),fill="#f5c774")
            for j in (t-6,(bottom+1)*16-6):
                d.rectangle((i-1,j,i+5,j+6),fill="#daaf74",outline="#624548")
                d.line((i,j+1,i+4,j+1),fill="#ffefbf")
    p.depth.append(stair)


@district("b2","undella",base="promenade",path="sandstone",yards=False)
def marine(p):
    resort(p)
    enter(p,[(48,7),(24,9),(41,9)])
    retire(p,"6a31a59e","e352e770")
    shop(p,"terrace",24,9,width=5)
    shop(p,"surf",41,9,width=5)
    shop(p,"tube",32,10,width=8)
    # Leave the construction site as a different district. A wooden loading
    # platform leads around the excavation to the opening in the rock.
    p.lane(3,(5,11),(7,13),(17,13),k="dunes")
    p.lane(3,(16,13),(46,13),(48,13))
    p.lane(2,(24,9),(24,13))
    p.lane(3,(32,10),(32,13))
    p.lane(2,(41,9),(41,13))
    p.lane(2,(15,13),(15,19),(11,19),(11,24),k="plank")
    p.paving((17,5,45,16),(53,10,59,14),(17,17,27,22),(53,14,59,15))
    p.keep[21:23,17:28]=False
    p.paving((17,16,19,17),(29,14,31,17),(32,16,45,17))
    p.box("promenade",(45,10,45,16),(53,10,59,15))
    p.box("lawn",(18,7,20,11),(26,9,29,11),(35,9,38,11),(43,7,45,11))
    p.bed("rose",(18,10,19,11),(26,10,29,11),(35,10,38,11),(43,10,44,11))
    # There was a blank, solid span even where the terrace joined the
    # lower walkway. Keep a wall at the change in level, with two stairs.
    reopen(p,(29,14,31,17),(17,16,19,17),(17,18,27,22))
    p.lane(3,(30,13),(30,22),k="promenade")
    p.lane(3,(18,14),(18,22),k="promenade")
    p.square("plank",(17,18,27,22))
    p.paving((28,17,31,17))
    p.existing((28,18,44,23))
    stairs(p,29,31,16,17)
    stairs(p,17,19,16,17)
    row(p,"lantern",(20,15),(28,15),(36,15),(19,9),(45,9))
    row(p,"palm",(26,10),(38,10),(44,10),(22,16),(40,16),width=1)
    row(p,"bench",(24,15),(43,15))
    rail(p,"fence",(20,17,27,17),(33,17,39,17),(41,17,45,17))
    # Deck seating behind the strip of pale sand.
    beach(p,(38,22),(32,18,45,22),(14,24,16,27))
    parasol(p,33,18,"rose")
    parasol(p,41,18,"blue")
    fixture(p,"canvas",24,19,width=4)
    fixture(p,"goods",24,20,width=3)
    row(p,"palm",(21,20),(27,20),width=1)
    local(p,22,20,"饮品摊主","越过沙滩沿海岸往南，就能到１４号道路。冰饮料要出发前喝！",19,"down")
    local(p,34,11,"隧道向导","看，屋顶的玻璃拱顶一直延伸到海底。那头就是青海波市。",22,"left")
    neighbors(p,{(53,14):("旅行者","穿过西边的工地就能进反转山。先去红屋顶的中心歇一歇吧。")})
    from .caldera import resort_gate
    resort_gate(p)
    p.linking([(6,11),(15,13),(11,24),(24,10),(32,11),(41,10),(48,8),(56,12),
               (59,13),(63,17),(30,18),(18,20),(17,31)])


def screen_gate(p):
    # Avoid the water-coloured filler above the disused survey line.
    def blank(pic):
        key,x,y=p.art["scene"]
        sample=sprite(key).crop((43*16,0,45*16,3*16))
        for u in (46,48,50,52):pic.paste(sample,(u*16,0))
    p.depth.append(blank)



def waterfall(p,x,y,x1,y1,banks):
    """The froth at each side is not a second way up the vertical drop."""
    grid=p.data["physics"]
    falls=grid.setdefault("waterfall",np.zeros_like(p.fixed,dtype=int).tolist())
    assert p.wet[y-1:y1+2,x:x1+1].all(),(p.id,x,y)
    for r in range(y,y1+1):
        for c in range(x,x1+1):
            falls[r][c]=1
    for a,b,c,d in banks:
        for j in range(b,d+1):
            for i in range(a,c+1):
                if (i,j) in p.reserved or (i,j) in p.arrivals:
                    raise ValueError((p.id,"blocked along cascade",i,j))
                assert not p.encounters[j,i]
                grid["collision"][j][i]=1
                grid["water"][j][i]=0
                p.fixed[j,i]=True
                p.wet[j,i]=False
                p.hard.add((i,j))
    def highlights(pic):
        d=ImageDraw.Draw(pic)
        for a,b,c,e in banks:
            for j in range(b,e+1):
                for i in range(a,c+1):
                    u,v=16*i+8,16*j+8
                    d.ellipse((u-6,v-5,u+6,v+5),fill="#297875",outline="#b6efcb")
                    d.polygon([(u-5,v+2),(u-4,v-4),(u,v-7),(u+4,v-5),(u+5,v+2),(u+1,v+4)],
                         fill="#70665e",outline="#344252")
                    d.line((u-3,v-3,u,v-5,u+3,v-4),fill="#b4b0a2",width=2)
                    d.line((u+3,v-1,u+2,v+2,u-1,v+3),fill="#453f4e")
        for j in range(y,y1+1):
            for i in range(x,x1+1):
                v=j*16+(speckle(i,j,p.salt)%8)
                u=i*16+4
                d.line((u,v,u,v+5),fill=(195,244,246,197),width=2)
                d.line((u+5,v-4,u+5,v+6),fill=(220,249,247,108))
    p.depth.append(highlights)


def thickets(p):
    """Continue the woods behind the southern exit. This is the back of
    the gatehouse, leaving just the small entry platform on the trail."""
    from .airstrip import woodland
    woodland(p)
    from .windbreaks import tree
    def woods(pic):
        for x in range(0,44,2):
            for y in (58,60,62,64,66):
                if y==58 and 16<=x<=22:continue
                if x>=28 and y==58:continue
                leaf=tree(p,x,y,False)
                pic.alpha_composite(leaf,(16*x,16*y+16-leaf.height))
        key,x,y=p.art["scene"]
        tile=sprite(key).crop((61*16,3*16,62*16,4*16))
        for i in range(36,51):
            if p.fixed[0,i]:continue
            pic.paste(tile,(i*16,0))
        # These edge cells are land on both sides. Keep the line of
        # froth on the first wet tile so boots never stand on blue water.
        for k in (49,50):pic.paste(tile,(k*16,16))
    p.depth.append(woods)


@district("bw b2","14",path="trail",yards=False)
def falls(p):
    sea(p,(51,0,85,1))
    waterfall(p,17,35,19,38,[(16,38,16,38),(20,35,20,38)])
    waterfall(p,38,30,40,34,[(37,30,37,34),(41,30,41,34)])
    enter(p,[(5,37)],{(19,56):(0,1)})
    # Only mark the surveyed sand and bridge planks. The switchback on
    # the southern bank and all three wooden bridges remain visible.
    p.lane(3,(39,0),(39,3),(49,3),(50,4),(75,4),(75,23),(62,23),(62,35),
           (57,35),(57,48),(55,51),(52,52),(45,51),(20,51),(20,55))
    p.lane(3,(48,0),(48,4),(60,4),(77,4),(83,4))
    p.lane(2,(39,1),(48,1),(48,3))
    p.lane(2,(43,0),(43,1))
    p.lane(2,(50,2),(55,2))
    p.lane(2,(50,1),(50,4))
    p.lane(2,(55,2),(82,2),(82,5))
    p.lane(2,(70,6),(82,6))
    p.lane(2,(5,37),(5,42),(13,43),(15,43))
    p.lane(2,(21,35),(21,33),(36,33))
    p.lane(2,(43,31),(43,36),(47,36))
    p.lane(2,(59,23),(63,23),(63,30))
    p.lane(2,(60,33),(56,33),(55,30),(52,30))
    p.lane(2,(57,43),(53,43))
    p.lane(2,(19,55),(20,54))
    p.lane(2,(30,40),(30,45),(30,51))
    p.lane(2,(43,51),(43,46),(48,43))
    p.lane(2,(52,16),(52,18))
    p.lane(2,(21,33),(21,36))
    p.lane(2,(10,43),(16,43))
    p.existing((0,0,95,8),(74,15,76,22),(61,24,63,30),(56,37,58,41),
               (26,45,31,54),(38,48,40,54),(44,48,49,55),(0,26,36,44))
    # Keep the path below the cliffs. The previous scene had an abrupt,
    # bright cut at every stair.
    from .east_unova import blend
    p.existing((17,44,59,55),(51,24,64,36),(0,0,95,24),(51,35,59,48),(29,42,50,49))
    from .airstrip import worn
    worn(p,[(75,9),(75,15)],[(75,23),(62,23)],[(62,31),(62,35),(57,35),(57,36)],
        [(57,41),(57,47),(55,49),(54,52),(50,52)],[(44,51),(20,51),(20,55)],
        [(14,43),(6,43),(5,39)],[(21,35),(21,33),(35,33)])
    blend(p,[("b4ff83 89d57c","trail",17,43,60,55),("b4ff83 89d57c","trail",73,9,77,16)])
    row(p,"palm",(48,4),(64,4),(80,6),width=1)
    row(p,"lantern",(18,55),(22,55))
    notice(p,52,44,"北边的木桥通往海滩。要去西边的社，沿河岸向上游找瀑布。")
    notice(p,16,42,"沿瀑布往下能回到三座木桥旁。逆流而上需要攀瀑。")
    p.bed("mix",(59,33,59,34),(53,47,54,48),(52,51,53,51),(24,50,24,52))
    p.bed("iris",(77,11,77,12),(57,30,57,32),(11,44,12,45),(59,45,59,46))
    medallion(p,5,37,"up")
    thickets(p)
    p.linking([(19,55),(30,51),(45,51),(57,45),(57,38),(62,28),(75,22),(75,10),
               (75,5),(47,0),(39,0)])
    p.linking([(5,38),(15,43)])
    p.sail((15,43),(18,40),(27,42),(30,43),(30,45))
    p.sail((43,35),(43,37),(55,39),(55,43))
    p.sail((17,34),(19,34),(21,34),(36,33))
    p.sail((52,18),(54,23),(42,26),(39,28))
    p.sail((53,2),(53,0),(84,0),(80,2))


def pontoons(p):
    """One survey drives water, encounters, collision, the shore and deck.
    Do not leave an invisible, walkable copy of the old piers in the lagoon.
    """
    p.land[:,:]="sea"
    # Main pier turns west to the gym leader's swimming steps and the
    # village. Walk around three smaller loops without having to Surf.
    p.box("plank",(25,26,27,40),(23,28,31,29),(25,24,29,28),(6,27,26,29),
          (4,26,9,28),(7,23,11,27),(12,26,20,30),(17,31,20,33),
          (13,12,15,27),(0,12,14,14),(9,9,13,13),(1,6,3,12),
          (1,3,7,7),(6,1,11,3),(6,3,7,6),(9,1,19,2),(12,2,16,4),
          (17,2,19,7),(17,6,29,8),(26,3,31,7),(29,8,31,28),
          (13,10,19,12),(17,7,19,11),(18,11,29,12),(13,18,30,20),
          (21,15,25,18),(1,14,3,22),(2,19,6,22),(4,22,6,27),(3,21,7,22))
    p.box("teak",(25,30,27,40),(1,8,3,11),(1,15,3,18),(6,3,7,5),
          (4,23,6,25),(13,15,15,17),(13,21,15,25),(29,13,31,17),(29,21,31,23))
    p.box("sea",(12,3,16,4),(1,15,3,18),(7,21,7,22))
    p.box("plank",(4,14,6,21),(1,19,6,22),(17,1,19,8))
    p.box("teak",(4,15,6,18),(17,3,19,5))
    p.box("plank",(4,23,6,23),(24,29,27,30))
    p.box("sea",(11,3,11,3))
    p.box("plank",(7,2,10,4),(26,8,27,9),(9,8,13,9),(25,23,28,24))
    # Widen the fishing platform, leaving the main ramp three tiles wide.
    p.box("plank",(17,31,21,32),(3,25,6,28),(29,15,31,19))
    p.box("sea",(21,32,21,32))
    p.shape("sand",(25,36),(28,36),(29,39),(31,40),(31,46),(30,49),
            (31,54),(30,58),(26,60),(20,60),(17,62),(9,62),(6,60),
            (1,59),(0,57),(0,51),(2,46),(1,43),(5,40),(8,40),
            (9,37),(16,36),(19,38),(23,39))
    p.box("plank",(25,34,27,40))
    p.box("lawn",(9,40,23,55),(11,39,19,42),(3,43,11,52),(11,53,20,57),
          (5,52,8,54),(24,41,28,46),(22,47,29,55),(23,45,26,48),
          (20,54,26,56))
    p.box("promenade",(20,48,29,54))
    p.box("lawn",(24,53,29,54))
    p.wet=p.land=="sea"
    p.fixed[:,:]=False
    p.step[:,:]=False
    p.encounters=p.wet.copy()
    from .details import harbor
    berths=[(9,18),(18,16),(4,37),(22,34)]
    for x,y in berths:
        if not p.wet[y,x-1:x+2].all():raise ValueError(("grounded",x,y))
        p.wet[y,x-1:x+2]=False
        p.fixed[y,x-1:x+2]=True
        p.encounters[y,x-1:x+2]=False
    p.dry=~(p.wet|p.fixed)
    p.hard={(int(x),int(y)) for y,x in zip(*np.nonzero(p.wet))}
    harbor(p,*berths)
    f=p.data["physics"]
    f["water"]=p.wet.astype(int).tolist()
    f["grass"]=p.wet.astype(int).tolist()
    f["collision"]=p.fixed.astype(int).tolist()
    f["phenomena"]=["".join("4" if b else "0" for b in row) for row in p.wet]
    # All stand points, story appearances, return positions, and old matrix
    # links remain where they were. The deck and the two channels
    # beside it use different crossing rules even on the same coast.
    for x,y in p.arrivals|p.reserved:
        channel=x==0 and (5<=y<=11 or 15<=y<=24)
        if p.wet[y,x]!=(y==63 or channel):raise ValueError((p.id,"adrift",x,y))
    for w in p.warps:
        x,y=w["at"]
        if p.wet[y,x]!=bool(w["to"].get("surf_arrival",False)):
            raise ValueError(("seam",w))
    p.substrate=lambda _,pic:opaque(pic)
    p.reveal_water=True
    p.underlay[:,:]=True
    p.data["street_plan"]=1


def opaque(pic):
    pic.putalpha(255)
    return pic


@district("b2","humilau",path="plank",yards=True)
def stilt_village(p):
    retire(p,"e59d641d","e2fe43ed","e730dfc5","08f78139")
    pontoons(p)
    homes={(4,5):"blue",(29,5):"rose",(11,11):"rye",(9,25):"teal",(27,27):"rust"}
    enter(p,[(15,44),*homes])
    for (x,y),tone in homes.items():
        shop(p,"pier_"+tone,x,y,width=4,depth=2,mat="cocoa")
    row(p,building("deckhouse"),(23,17),(3,20),width=4,depth=2)
    p.lane(3,(0,13),(14,13),(14,28),(26,28),(26,40))
    p.lane(3,(4,6),(2,6),(2,13),(5,13),(5,28),(15,28))
    p.lane(2,(4,6),(6,6),(6,1),(18,1),(18,7),(30,7),(30,28),(26,28))
    p.lane(2,(11,11),(11,13))
    p.lane(2,(29,5),(29,7))
    p.lane(2,(4,5),(4,7))
    p.lane(2,(9,25),(9,28))
    p.lane(2,(27,27),(27,29))
    p.lane(2,(14,11),(17,11),(17,7))
    p.lane(2,(18,11),(30,11))
    p.lane(3,(14,19),(30,19))
    p.lane(3,(14,29),(19,29),(19,32))
    p.lane(2,(11,1),(11,2))
    p.lane(2,(18,26),(18,27))
    p.lane(2,(30,28),(27,28))
    p.lane(2,(25,40),(26,40))
    p.road[p.land=="teak"]="teak"
    # Service plaza, a dry coast road, then a path down to Route 21.
    shop(p,"clinic",7,48,mat="rose")
    shop(p,"wave_hall",15,44,depth=4,width=7)
    fixture(p,building("shore_stop"),27,52,width=6,depth=4,anchor=[55,85])
    p.lane(3,(26,41),(26,46),(15,46),(15,58),k="promenade")
    p.lane(3,(15,44),(15,47),k="promenade")
    p.lane(3,(7,48),(7,51),(23,51),k="promenade")
    p.lane(2,(5,49),(7,49),k="promenade")
    p.lane(2,(20,46),(20,51),k="promenade")
    p.lane(2,(7,53),(7,55),(15,55),k="shell")
    p.lane(3,(15,59),(15,61),k="shell")
    p.lane(2,(9,61),(17,61),k="shell")
    p.lane(2,(10,49),(10,42),(10,39),k="trail")
    p.box("lawn",(9,41,10,50))
    p.square("promenade",(5,48,9,50))
    p.lane(2,(26,42),(26,41),k="promenade")
    p.lane(2,(14,55),(14,57),k="promenade")
    p.lane(2,(8,55),(10,55),k="shell")
    p.lane(2,(9,56),(9,60),k="shell")
    medallion(p,23,51,"right")
    stairs(p,25,27,40,41)
    stairs(p,14,16,57,58)
    p.linking([(7,49),(7,51),(22,51),(15,45),(26,41),(26,30),(27,28),(29,6),
               (17,7),(4,6),(0,13),(11,12),(14,20),(9,26),(16,28),(19,32),(15,61)])
    p.sail((13,62),(13,63),(17,63),(17,62))

    p.sail((19,33),(19,34),(14,35),(7,35),(6,39))
    # Lamp markers give every turn a visible destination. Mooring posts
    # are on the edge, so neither the swimmer nor a visitor loses room.
    row(p,"lantern",(1,7),(27,7),(17,10),(12,14),(25,18),(6,26),
        (20,30),(28,29),(25,39),(27,39),(20,44),(12,52),(21,49),
        (5,48),(9,48),(12,56),(18,56))
    row(p,"crate",(1,21),(2,21),(21,18),(31,8),(3,26),width=1)
    row(p,"planter_compact",(3,5),(6,5),(28,5),(9,11),(8,25),
        (25,27),(4,26),(17,26),(12,44),(18,44),(22,49),(22,53),width=1)
    row(p,"bench",(9,3),(15,26),(2,22),(18,49),(24,44),(24,54))
    row(p,"palm",(5,44),(8,44),(23,42),(28,44),(30,46),(28,56),(25,55),
        (3,52),(3,55),(8,58),(17,54),(19,56),(13,54),(6,42),(2,45),(23,57),width=1)
    rail(p,"white",(3,53,5,53),(8,53,12,53),(11,57,13,57),(17,57,20,57),
         (21,42,22,42),(20,43,20,43),(24,43,24,43),(28,42,28,43))
    rail(p,"piling",(21,6,25,6),(13,1,15,1),(19,20,21,20),(26,20,28,20))
    p.bed("mix",(3,47,4,48),(6,53,6,53),(7,54,8,54),(12,45,13,46),
        (17,44,18,44),(11,48,13,49),(22,47,24,47),(11,54,12,54),(24,53,28,54))
    p.bed("iris",(5,44,8,45),(9,43,9,46),(17,48,18,49),(17,53,18,55),
          (12,54,13,54),(21,41,24,41),(28,45,28,46),(20,54,21,55))
    parasol(p,3,56,"blue")
    parasol(p,5,56,"rye")
    parasol(p,22,58,"teal")
    notice(p,12,30,"西边的两户人家之间可以上桥。沿着栈道一直往西北走，能到２２号道路。")
    notice(p,22,44,"向北去海上村庄，向西去道馆。海洋隧道和南滩在下方。")
    notice(p,13,56,"２１号水路　从台阶下去，在沙滩边使用冲浪。")
    notice(p,3,12,"２２号道路　　向西　←\n海洋隧道　　东南　↘")
    from .districts import guests
    guests(p,"u2_shadow","u2_marlon",[(21,50,64,"right","道馆向导","正在找西子伊？从前面地砖上的罗盘往南看，他刚从海里游回来。")])
    guests(p,"u2_marlon","u2_badge_8",[(17,45,64,"left","道馆向导","馆主回来了！水滴标志下方就是道馆入口。")])
    guests(p,"u2_badge_8","u2_crustle",[(4,14,64,"up","道馆向导","２２号道路就在左边。你拿到了海浪徽章，可以过去啦。")])
    neighbors(p,{(26,43):("引路人","沿着长桥往北走，第一个路口左转就是下水的平台。"),
        (16,30):("泳客","我喜欢从这儿游到南边的沙滩。再沿着东边那座长桥走回来。"),
        (20,18):("渔夫","潮水涨到木桩上第一道白线的时候，小鱼就会躲到栈道下面。"),
        (17,1):("观海客","天气好的时候，从这儿甚至能看清海面下的鱼群。"),
        (30,18):("修船师","栈道交叉的地方都有灯。褐色的柱子能系小艇。"),
        (5,27):("邻居","这五户人家是靠木桥连起来的。向北走，过路口再走一段就到蓝顶的家了。")})
    for n in p.npcs:
        n["unova_gfx"]={43:27,30:21,18:64 if n["at"][0]==20 else 67,1:35,27:28}[n["at"][1]]
    disc(p,15,51,22)
    disc(p,14,13,16)
    deck_details(p)


def deck_details(p):
    def draw(im):
        d=ImageDraw.Draw(im)
        for j,i in zip(*np.nonzero(np.isin(p.land,["plank","teak"]))):
            x,y=int(i),int(j)
            u,v=x*16,y*16
            if y+1<p.h and p.wet[y+1,x]:
                # Beam runs below the top planks, with short upright
                # pilings and reflections under the edge of the deck.
                d.rectangle((u,v+15,u+15,v+20),fill="#795140")
                d.line((u,v+16,u+15,v+16),fill="#ae7953")
                d.line((u,v+20,u+15,v+20),fill="#4b3d43")
                if x%2==0:
                    d.rectangle((u+5,v+13,u+11,v+24),fill="#8c5d45",outline="#513d42")
                    d.line((u+7,v+14,u+7,v+22),fill="#d49962")
                    d.line((u+3,v+25,u+8,v+25,u+9,v+24,u+12,v+24),fill="#98dbe2")
            for dx in [-1,1]:
                if not 0<=x+dx<p.w or not p.wet[y,x+dx] or y%3!=1:continue
                a=u+8+dx*6
                d.rectangle((a-2,v+3,a+3,v+11),fill="#9e795c",outline="#573f42")
                d.line((a-1,v+6,a+2,v+6),fill=IVORY,width=2)
                d.ellipse((a-3,v-1,a+4,v+4),fill="#efc077",outline="#694f43")
                d.line((a-1,v+1,a+1,v+1),fill=IVORY)
        for x,y in [(18,33),(11,27),(23,12),(7,14)]:
            a,b=16*x,16*y
            # A short ladder, set into the plank edge, marks a swim spot.
            if not p.wet[y+1,x]:continue
            for i in (2,12):
                d.rectangle((a+i-1,b+9,a+i+2,b+22),fill="#c3d9ce",outline="#415573")
            for i in (11,16,21):d.line((a+4,b+i,a+11,b+i),fill="#fff8cf",width=2)
        for dx in (-1,0,1):
            a=15*16+8+11*dx
            b=16*60+3
            d.line((a-4,b,a,b+4,a+4,b),fill="#94735a",width=2)
    p.depth.append(draw)
