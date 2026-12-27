"""Gardens, archives and the branching roads around the island altars."""
from .island import island
from .details import crossing, flowerbox, stairs
from .island_halls import hull, portal, carpet, medallion, JADE, WINE, AMBER, ICE, IRIS, ROSE, STEEL
from .venues import Facade
from .plan import cells


from .reading_rooms import library


@island("malie_library",base="teak",path="plank",size=(29,22),spawn=(14,14))
def stacks(p):
    library(p)


@island("malie_library_2f",base="teak",path="plank",size=(29,22),spawn=(3,6))
def old_stacks(p):
    library(p,True)


def rift(p,dest,x,y,theme,emblem="four",label=None):
    """A floating, coloured arch. The spark at its foot is the actual threshold."""
    p.jetty(dest,x,y,"up","slate",symbol="path")
    p.hard.update(cells(x-1,y-3,x+1,y-1))
    p.cover.update(cells(x-1,y-3,x+1,y-1))
    def paint(im):
        f=Facade(im,x*16+8,y*16+3)
        ink,mid,rim,light,fill=theme
        f.oval(-27,-10,27,7,ink)
        f.oval(-24,-8,24,5,mid)
        for radius,c in ((23,ink),(21,mid),(19,light),(17,rim),(15,fill),(12,mid),(9,ink)):
            f.oval(-radius,-27-radius,radius,-27+radius,c)
        for u,v in [(-17,-45),(14,-10),(18,-39),(-13,-14),(4,-40),(13,-28),(-8,-34),(1,-19)]:
            f.fill(u-2,v,u+2,v,light)
            f.fill(u,v-2,u,v+2,light)
        if emblem=="moon":
            f.oval(-6,-33,6,-21,light)
            f.oval(-2,-35,7,-24,ink)
        elif emblem=="sun":
            f.oval(-6,-33,6,-21,light)
            f.oval(-3,-30,3,-24,rim)
        else:
            f.poly([(-5,-26),(0,-35),(5,-26),(0,-20)],light)
        for i in (-20,20):
            f.poly([(i-4,-3),(i-3,-19),(i,-24),(i+3,-19),(i+4,-3)],mid,ink)
            f.fill(i-1,-18,i,-5,rim)
    p.feature(paint)
    if label is not None:p.notice(x+2,y,label)


@island("poni_wormhole",base="shadow",path="slate",rim="frost",size=(53,42),spawn=(26,23))
def wormhole(p):
    p.shape("crag",(0,0),(52,0),(52,6),(47,5),(39,4),(15,4),(0,6))
    p.oval("pool",(12,9,40,31))
    p.oval("mist",(14,10,38,29))
    p.oval("pool",(17,12,35,27))
    p.oval("pool",(6,29,16,39),(37,29,47,39))
    p.lane(3,(7,13),(45,13),(45,26),(7,26),(7,13))
    p.lane(3,(26,12),(26,34))
    p.lane(3,(7,20),(45,20))
    p.lane(3,(18,26),(18,38),(34,38),(34,26))
    p.lane(3,(18,33),(34,33))
    p.lane(3,(26,31),(26,38))
    p.lane(3,(7,16),(11,18),(11,26))
    p.lane(3,(41,26),(41,18),(45,16))
    for x in (7,19,33,45):
        p.lane(3,(x,8),(x,13))
        p.lane(3,(x,23),(x,25))
    p.lane(3,(19,13),(19,18),(26,20))
    p.lane(3,(33,13),(33,18),(26,20))
    medallion(p,26,20,4,IRIS)
    for x,y,dest,col in [(7,8,"ultra_forest",JADE),(19,8,"ultra_jungle",ROSE),(33,8,"ultra_plant",ICE),
            (45,8,"ultra_desert",AMBER),(7,23,"ultra_crater",WINE),(45,23,"ultra_ruin",STEEL),
            (18,23,"ultra_deep_sea",IRIS),(34,23,"ultra_space_wilds",JADE)]:
        rift(p,dest,x,y,col,label="光洞深处通往"+p.warp(dest)["alola_label"]+"。")
    rift(p,"altar",18,35,AMBER,"sun","日轮祭坛的光。")
    rift(p,"moone",34,35,ICE,"moon","月轮祭坛的光。")
    p.object("crystals",(4,17),(11,15),(37,17),(47,17),(14,28),(40,28),(30,39))
    p.object("amethyst",(4,21),(49,28),(24,10),(22,36),(31,34),(4,29))
    p.object("vortex",(26,8))
    p.prop("streetlamp",(5,12),(47,12),(5,26),(47,26))
    p.rail("frost",(12,11),(15,11))
    p.rail("frost",(36,11),(40,11))
    p.rail("frost",(24,27),(24,31))
    p.rail("frost",(28,27),(28,31))
    p.notice(29,29,"南面两座光门返回日轮或月轮祭坛。其他八扇门旁的石牌标着各自的目的地。")
    p.roster((24,22))


@island("ultra_deep_sea",base="limestone",path="mist",rim="frost")
def deep(p):
    p.shape("crag",(0,0),(54,0),(54,9),(40,4),(28,8),(14,3),(0,7))
    p.shape("deep",(0,18),(7,16),(14,23),(17,26),(27,28),(38,22),(54,25),(54,39),(0,39))
    p.oval("pool",(28,4,40,17),(4,9,10,16))
    p.oval("mist",(6,23,18,35),(35,22,49,35))
    p.river("water",3,(36,14),(41,22),(49,26),(54,26))
    p.lane(3,(12,28),(12,21),(18,15),(23,11),(31,11),(42,11),(46,13),(46,19),(40,26),(40,28))
    p.lane(3,(12,31),(40,31))
    p.lane(3,(12,21),(16,24),(16,30),(12,31))
    p.lane(3,(42,24),(45,27),(45,30),(40,31))
    p.lane(3,(17,17),(26,20),(32,17),(40,17),(46,19))
    p.lane(2,(14,17),(13,11),(20,9),(23,12))
    p.lane(3,(46,11),(46,18))
    p.plaza("mist",(12,9,22,16))
    crossing(p,27,11,41,surface="slate",style="frost")
    crossing(p,17,31,37,surface="slate",style="frost")
    crossing(p,42,20,24,True,"frost","slate")
    p.lane(3,(42,21),(44,19),k="slate")
    p.lane(3,(42,25),(40,27),k="slate")
    p.square("slate",(39,19,45,26),(31,16,40,19),(11,20,14,22),(44,25,46,27))
    medallion(p,18,13,4,IRIS,"moon",bed="mist")
    rift(p,"altar",12,28,AMBER,"sun","日轮祭坛")
    rift(p,"moone",40,28,ICE,"moon","月轮祭坛")
    rift(p,"poni_wormhole",46,10,IRIS,label="回到究极之洞")
    p.object("amethyst",(5,8),(12,9),(22,8),(26,16),(51,13),(48,20),(15,32))
    p.object("crystals",(11,18),(24,12),(22,24),(38,9),(51,22),(36,29),(44,34))
    p.object("jelly",(9,27),(16,8),(26,9),(29,23),(41,14),(39,34),(11,34))
    p.object("coral",(4,16),(17,20),(26,24),(48,17),(42,33))
    p.roster((18,12),guests=[(16,13),(20,13),(18,15)],side=[(32,18)])


@island("canyon_175",base="marl",path="quartz",rim="iron")
def trial(p):
    p.shape("bluff",(0,0),(9,0),(6,12),(8,24),(5,35),(10,43),(7,53),
          (3,60),(6,68),(3,76),(7,88),(0,88))
    p.shape("bluff",(23,0),(14,0),(21,9),(15,20),(21,28),(17,40),(21,49),
          (19,56),(23,65),(18,76),(19,88),(23,88))
    p.box("crag",(0,0,23,3))
    p.oval("crag",(9,12,14,19),(8,56,14,65))
    p.oval("water",(6,30,10,36),(16,67,21,70))
    p.exit("canyon_174",(12,88))
    p.lane(3,(12,88),(12,78),(8,73),(7,63),(8,54),(13,49),(14,42),(12,39),(12,34),
           (16,29),(12,23),(7,17),(7,8))
    p.lane(3,(12,78),(15,73),(13,69),(17,64),(17,53),(13,49))
    p.lane(2,(11,24),(16,20),(17,13),(17,8))
    p.lane(3,(7,10),(17,10))
    p.plaza("sandstone",(8,42,19,54))
    medallion(p,13,47,4,AMBER,"shield")
    p.square("quartz",(14,26,17,31),(11,33,13,40),(8,73,10,77),(9,77,15,78))
    for y in [28,33,74,82]:
        x={28:16,33:12,74:9,82:12}[y]
        stairs(p,x-1,y,x+1,y+2)
    p.arch(12,80,"stone_arch")
    p.arch(12,38,"stone_arch")
    p.object("ruin_idol",(13,43),(7,69),(16,23))
    p.object("braziers",(9,50),(18,48),(6,77),(17,77),(7,26),(15,35))
    p.prop("boulder",(4,36),(17,31),(9,38),(11,57),(10,68),(17,72),(9,84))
    p.prop("cairn",(6,55),(11,26),(16,57),(16,83))
    p.rail("iron",(10,30),(10,33))
    p.rail("iron",(14,67),(14,69))
    p.box("limestone",(19,6,20,8))
    rift(p,"altar",7,7,AMBER,"sun","日轮祭坛。日光照到的石阶连着天际。")
    rift(p,"moone",17,7,ICE,"moon","月轮祭坛。月光照到的石阶连着天际。")
    p.notice(15,85,"考验之间。两条石道在龙纹台汇合，穿过第二道石拱便是祭坛。")
    p.roster((13,46))


def altar_plan(p,sun):
    """The main procession leads up five stair flights. Side terraces loop past
    the water gardens and overlook. They never cut through the ritual dais."""
    theme=AMBER if sun else IRIS
    curb="sandstone" if sun else "quay"
    path="claypath" if sun else "mist"
    rock="chalk" if sun else "crag"
    water="pool" if sun else "water"
    disc="sun_disc" if sun else "moon_disc"
    # Mountains encircle the plateau. Successive shelves leave a walkable
    # silhouette even at a distance from the middle of the shrine.
    p.oval("limestone",(15,-9,115,153))
    p.oval("marl" if sun else "shadow",(17,5,113,100))
    p.oval("fern",(31,75,99,156))
    p.oval("sand" if sun else "limestone",(42,79,88,145))
    p.oval("crag",(19,39,42,59),(91,42,120,56),(23,79,40,104),(92,78,111,100))
    p.oval(water,(28,23,54,53),(76,23,102,53),(21,64,50,80),(80,64,109,80),
        (46,88,59,110),(71,88,84,110),(44,119,58,132),(72,119,86,132))
    p.oval(rock,(34,32,46,46),(84,32,96,46),(27,67,43,75),(87,67,103,75))
    p.box(rock,(48,31,82,34),(36,55,94,58),(41,83,89,86),(37,115,93,117),
          (41,136,89,140))
    p.box("limestone",(57,134,73,161))
    p.oval("lawn" if sun else "pine",(27,86,40,98),(90,86,103,98),(35,112,49,132),(81,112,95,132))
    # Irregular cliffs enclose the procession without closing any crossing.
    p.shape(rock,(0,0),(130,0),(130,69),(127,46),(116,22),(107,8),(86,11),(77,6),(53,6),(45,11),(23,8),(10,36),(0,71))
    p.shape(rock,(0,74),(17,85),(21,107),(31,115),(41,134),(51,146),(57,150),(57,161),(0,161))
    p.shape(rock,(130,74),(115,85),(110,103),(99,119),(89,134),(79,146),(73,150),(73,161),(130,161))
    p.exit("canyon_175",(65,161),kind="quartz")
    p.lane(5,(65,157),(65,28))
    p.lane(3,(65,161),(65,154),k="quartz")
    p.plaza(curb,(53,138,77,150))
    for y,span in [(144,14),(60,37)]:
        # The stair landings are broad enough to see both branches before turning.
        p.lane(3,(65-span,y),(65+span,y),k=curb)
    p.square(curb,(57,71,73,82),(57,48,73,55),(58,18,72,29))
    p.lane(5,(65,68),(65,25),k=curb)
    p.lane(3,(65,12),(65,25),k=curb)
    p.lane(3,(29,16),(101,16),k=curb)
    p.lane(3,(65,23),(52,23),(46,16),k=curb)
    p.lane(3,(65,23),(78,23),(84,16),k=curb)
    for s in (-1,1):
        def side(width,*points,k=None):
            p.lane(width,*[(65+s*dx,y) for dx,y in points],k=k)
        side(3,(11,144),(21,136),(25,128),(25,114),(21,106),(22,95),(26,89),(26,82),(12,82),(7,77),k=path)
        side(2,(25,123),(31,119),(32,104),(26,101),(23,94),k=path)
        side(3,(1,113),(15,113),(25,108),k=curb)
        # Carry the stone through the junction beside each water garden.
        middle=65+s*23
        p.plaza(curb,(middle-3,105,middle+3,111))
        p.grove("tree",(65+s*28-2,111,65+s*28,116))
        p.grove("tree",(65+s*20-3,114,65+s*20,117))
        p.prop("standing",(65+s*32,116),(65+s*30,105))
        p.bed("rose" if sun else "iris",(65+s*28-1,107,65+s*28+1,110))
        p.rail("iron",(65+s*19,107),(65+s*19,109))
        side(2,(6,134),(20,134),(26,128),k=path)
        side(3,(7,77),(12,82),(36,82),(43,76),(43,59),(36,50),(39,33),(36,22),(36,13),k=curb)
        side(3,(21,60),(29,55),(38,55),(45,48),(45,34),(39,29),k=path)
        side(3,(2,51),(11,51),(11,36),(16,28),(24,16),k=curb)
        side(3,(12,44),(19,44),(25,39),(36,39),k=curb)
        side(3,(3,61),(9,67),(10,77),(3,79),k=curb)
        side(3,(9,78),(13,74),(14,60),k=curb)
        a=65+s*43
        p.square(curb,(a-1,78,a+1,83),(min(a,65+s*36),82,max(a,65+s*36),83))
        crossing(p,a,62,80,True,"frost",curb)
        for i in (6,11,17):
            xx=65+s*i
            if i!=6:
                p.rail("iron",(xx,90),(xx,99))
                p.rail("iron",(xx,123),(xx,129))
        x=65+s*36
        p.object("braziers",(x+3*s,15),(x-3*s,15))
        p.grove("tree",(x-6,92,x+5,104),(x-6,32,x+3,46),(x-4,60,x+4,66))
        p.grove("tree",(65+s*25-6,119,65+s*25+6,134))
    # Meeting terraces have a continuous stone apron. Paths change
    # material where the slopes start, not along a diagonal through it.
    for left,right in ((27,46),(84,103)):
        p.square(curb,(left,54,right,61))
        p.rail("iron",(left+2,53),(right-4,53))
    p.square(curb,(49,142,81,146),(53,141,77,147))
    p.square(curb,(25,53,29,55),(101,53,105,55))
    for x in (31,43,87,99):
        p.object("sea_lantern",(x,59))
    # The side portals lie on separate terraces. The long-distance bridge has
    # its own emblem and return pad so it cannot swallow a local destination.
    p.lane(3,(108,61),(117,61),(121,66),(121,76),k="slate")
    p.lane(3,(121,76),(113,82),(101,82),k="slate")
    p.plaza("slate",(116,65,124,73))
    p.square(curb,(107,59,109,62),(100,81,109,83))
    p.square(curb,(98,12,104,17))
    p.jetty("pass_ultra_megalopolis",121,69,"right","slate",symbol="path")
    p.arch(114,61,"stone_arch")
    p.notice(118,68,"这是跨区光桥。穿过光桥是究极大都会，沿原路回来会回到当前祭坛。")
    p.plaza(curb,(51,61,79,84))
    altar_inlay(p,theme)
    medallion(p,65,73,9,theme,"four" if sun else "moon")
    medallion(p,65,51,5,theme,"rock")
    medallion(p,65,24,5,theme,"gear")
    from .observatory import markers
    markers(p,theme,sun)
    p.object(disc,(65,69))
    for y in [31,55,84,115,137,151]:
        stairs(p,63,y,67,y+3)
        for x in (61,69):
            p.object("braziers" if sun else "ice_shard",(x,y+3))
            p.rail("iron",(x,y-3),(x,y-1))
    p.arch(65,157,"stone_arch")
    p.arch(65,106,"stone_arch")
    for x in (29,101):
        p.arch(x,21,"stone_arch")
    for x in (50,80):
        p.arch(x,60,"stone_arch")
    p.object("ruin_idol",(55,73),(75,73),(57,47),(73,47),(59,25),(71,25),(56,142),(74,142))
    p.object("gongs",(54,78),(76,78),(60,110),(70,110))
    p.prop("lilies",(39,28),(91,28),(32,66),(98,66),(51,102),(79,102),(49,123),(81,123),solid=False)
    p.prop("boulder",(60,38),(70,38),(58,119),(72,119),(39,103),(91,103),(46,135),(83,135),
        (54,91),(76,91),(47,62),(83,62),(31,23),(99,23),(60,157),(70,157))
    p.prop("cairn",(57,146),(73,146),(61,95),(69,95),(48,83),(82,83),(58,42),(72,42))
    p.bed("rose" if sun else "iris",(50,137,56,143),(74,137,80,143),(28,87,36,93),(94,87,102,93),
       (57,75,61,78),(69,75,73,78),(53,62,61,65),(69,62,77,65),(51,14,61,18),(69,14,79,18))
    p.notice(69,156,"沿中轴石阶登上祭坛。两侧外廊绕过水庭，也能到达祭台。")
    p.notice(61,81,"西北的紫色光门去究极空间，北面是大都会。东北的光门通往究极之洞。")
    p.notice(70,61,"沿东廊越过石拱，走到最东面的平台是跨区光桥。")
    rift(p,"ultra_deep_sea",29,13,IRIS,label="究极空间")
    rift(p,"megalopolis",65,12,ICE,label="究极大都会")
    rift(p,"poni_wormhole",101,13,JADE,label="究极之洞")
    p.roster((65,73),guests=[(63,74),(67,74),(65,76),(61,71),(69,71)],side=[(71,70),(59,70)])


@island("altar",base="chalk",path="sandstone",rim="iron")
def sun(p):
    altar_plan(p,True)


@island("moone",base="crag",path="quay",rim="iron")
def moon(p):
    altar_plan(p,False)


def altar_inlay(p,theme):
    import math
    from PIL import ImageDraw
    ink,mid,trim,light,field=theme
    # Low waystones alternate with the braziers. Stop each run at a landing.
    points=[(x,y) for y in (28,41,64,91,101,122,130,146) for x in (61,69)]
    for x,y in points:
        p.hard.add((x,y))
        p.cover.update(cells(x,y-2,x,y))
    def draw(im):
        q=ImageDraw.Draw(im)
        for x,y in points:
            f=Facade(im,x*16+8,y*16+15)
            for y1,y2,half,color in ((-6,0,10,mid),(-10,-5,8,trim),(-31,-9,6,mid),(-35,-30,9,trim)):
                f.fill(-half,y1,half,y2,color,ink)
            f.fill(-3,-29,-1,-11,trim)
            f.fill(3,-29,5,-11,field)
            f.oval(-5,-44,5,-33,trim,ink)
            f.fill(-2,-42,1,-39,light)
        # Repeated inlaid stonework marks the centre of the climb, with a
        # separate termination at the top and the bottom of each flight.
        for start,end in [(27,30),(35,45),(60,62),(83,83),(88,103),(108,114),(119,135),(141,150),(155,156)]:
            for d in [-1,1]:
                u=65*16+8+32*d
                a,b=start*16,(end+1)*16-1
                q.rectangle((u-2,a,u+2,b),fill=mid)
                q.line((u,a,u,b),fill=trim,width=2)
                for v in range(a+8,b,32):
                    q.polygon([(u,v-6),(u+5,v),(u,v+6),(u-5,v)],light,ink)
        cx,cy=65*16+8,73*16+8
        def polar(angle,r):return round(cx+math.cos(angle)*r),round(cy+math.sin(angle)*r)
        for i in range(16):
            a=math.pi*i/8
            q.polygon([polar(a-0.115,147),polar(a,170 if i%2==0 else 156),polar(a+0.115,147)],fill=mid,outline=ink)
            q.line([polar(a,148),polar(a,164 if i%2==0 else 152)],fill=light,width=2)
    p.feature(draw)


@island("malie_garden",base="lawn",path="trail")
def malie_garden(p):
    # The tea island is visible on the way in. The high bridge and the
    # lantern walk give different approaches to the north pavilion.
    p.shape("bank",(0,0),(115,0),(115,13),(101,10),(82,13),(67,7),(37,11),(20,7),(0,12))
    p.shape("bank",(0,0),(10,9),(7,28),(11,42),(5,58),(9,80),(21,95),(64,100),(98,94),(107,76),
        (104,58),(110,40),(106,12),(115,13),(115,109),(0,109))
    p.oval("meadow",(10,21,35,47),(58,11,95,32),(75,59,100,89),(13,62,47,91))
    p.oval("water",(25,20,81,56),(42,27,99,74),(15,36,71,75),(31,58,87,91))
    p.oval("lawn",(28,26,52,39),(66,31,82,50),(34,47,77,73))
    p.oval("meadow",(36,54,72,71),(45,44,64,53),(48,25,58,42))
    p.oval("lawn",(82,31,95,48),(74,65,105,88),(17,46,34,64),(27,64,42,76))
    p.oval("water",(48,29,54,34),(72,72,85,82))
    p.oval("lawn",(44,58,64,101),(29,59,46,88),(14,56,32,76))
    p.oval("sand",(35,61,50,73),(58,66,73,77),(73,38,90,44))
    p.oval("lawn",(10,37,24,61),(57,14,75,25),(81,69,96,84),(70,80,88,95),
         (36,80,48,91),(94,39,105,65),(62,34,71,47))
    p.box("lawn",(62,20,72,23),(95,46,101,63),(14,46,22,59))
    p.oval("water",(41,78,48,83),(28,58,38,69))
    p.oval("lawn",(38,68,50,76))
    p.bed("iris",(38,68,45,71))
    p.grove("tree",(43,72,47,76))
    p.prop("bamboo",(43,70),(47,73))
    # Keep the inlet meandering below the bamboo walk and back to
    # the main lake. It has to survive the last layer of planted banks.
    p.river("water",4,(29,45),(31,52),(34,58),(32,64),(31,72),(27,77))
    p.river("water",4,(40,21),(43,24),(48,23),(52,22),(57,22))
    p.oval("water",(46,35,59,45),(72,29,87,35),(23,30,30,38))
    p.exit("malie",(55,109),kind="clay")
    p.lane(3,(55,109),(55,64),k="clay")
    p.lane(3,(55,93),(38,93),(24,90),(15,78),(15,59),(21,48),(21,29),(27,17),(58,17),(70,20),
             (91,20),(100,30),(100,55),(93,71),(93,85),(85,92),(68,93),(55,93))
    p.lane(3,(15,64),(28,64),(34,61),(55,61),(66,61),(80,61),(95,61),(100,56))
    p.lane(3,(52,64),(52,48),(53,17))
    p.lane(2,(21,33),(36,33),(39,30),(46,30),(47,35),(53,36))
    p.lane(2,(27,17),(14,22),(14,32),(21,38))
    p.lane(3,(43,17),(43,32))
    p.lane(2,(68,20),(68,25),(80,25),(85,25),(85,20))
    p.lane(2,(80,20),(80,36),(82,36),(82,41),(90,41),(100,34))
    p.lane(3,(73,61),(73,42),(78,41))
    p.lane(2,(93,70),(84,70),(84,83),(92,83))
    p.lane(2,(55,75),(69,75),(76,85),(84,92))
    p.lane(2,(52,86),(42,88),(35,79),(35,69),(41,66),(55,64))
    p.lane(2,(15,77),(26,75),(30,68),(27,63))
    p.lane(2,(19,85),(29,85),(35,79))
    p.lane(2,(42,61),(42,54),(51,48),(60,48),(65,52),(65,60))
    p.lane(2,(20,40),(29,41),(32,34))
    p.plaza("promenade",(46,55,62,66))
    p.verge("lawn",(42,56,45,59),(61,63,65,65),(46,65,48,67),(60,54,62,57))
    p.bed("rose",(46,65,48,67),(60,54,62,57),(61,63,65,65))
    p.grove("tree",(65,67,69,71),(62,36,68,41),(95,27,99,32),(94,53,98,57),(57,48,60,51))
    p.prop("bamboo",(60,67),(68,66),(67,44),(95,55),(102,30),(94,34))
    p.rail("white",(61,66),(65,66))
    p.rail("white",(44,56),(44,57))
    p.rail("white",(62,55),(65,55))
    def terrace(im):
        # Flush brick inlay below the tea stand. Leave room for all
        # three story groups and for the approach to the sign.
        q=Facade(im,54*16+8,61*16+8)
        for r,c in [(41,"#996051"),(39,"#e0ab88"),(37,"#fff2bb"),(34,"#bf7964"),(32,"#f1d7a5")]:
            q.oval(-r,-r,r,r,c)
        for i in (-1,1):
            for j in (-1,1):
                q.poly([(i*2,j*3),(i*15,j*5),(i*21,j*20),(i*7,j*16)],"#99b690","#6c8578")
                q.q.line((54*16+8+i*7,61*16+8+j*7,54*16+8+i*16,61*16+8+j*15),fill="#fff2bb",width=2)
        q.oval(-6,-6,6,6,"#bb6148","#7b5048")
    p.feature(terrace)
    p.square("plank",(48,53,60,56),(72,36,84,42),(32,28,44,34))
    # Stalls open onto a landing. A northbound visitor can already
    # see the bridge mouth before reaching either counter.
    crossing(p,53,18,46,True,"fence")
    crossing(p,43,18,28,True,"fence")
    crossing(p,21,33,32,style="fence")
    crossing(p,68,61,95,style="fence")
    crossing(p,80,26,36,True,"fence")
    p.lane(3,(38,64),(48,64))
    crossing(p,26,64,40,style="fence")
    p.square("plank",(22,39,30,43),(28,34,32,43),(67,24,82,26),(71,43,75,59))
    p.rail("fence",(22,44),(32,44))
    p.rail("fence",(22,39),(22,43))
    p.rail("fence",(23,38),(27,38))
    p.rail("fence",(33,36),(33,43))
    p.rail("fence",(67,27),(77,27))
    p.rail("fence",(71,44),(71,58))
    p.rail("fence",(75,44),(75,58))
    p.rail("fence",(72,36),(77,36))
    p.rail("fence",(32,27),(40,27))
    p.rail("fence",(37,35),(43,35))
    for y in range(35,38):p.fences.pop((51,y),None)
    for x in range(72,75):p.fences.pop((x,59),None)
    p.square("teak",(53,74,72,77),(70,76,75,85))
    p.arch(55,104,"festival_gate")
    p.arch(55,87,"festival_gate")
    p.arch(53,19,"festival_gate")
    p.object("tea",(54,55),(78,39),(38,30),depth=2)
    p.object("pergola",(23,13),(96,84),(39,77))
    p.object("bell",(43,56),(92,23))
    p.object("sea_lantern",(50,56),(58,56),(18,65),(44,64),(50,82),(58,82),(42,30),
             (34,30),(71,59),(94,59),(74,41),(83,41),(53,99),(57,99),(36,91),(76,91))
    for x in (52,58):
        p.rail("fence",(x,96),(x,101))
        p.rail("fence",(x,69),(x,78))
    p.rail("fence",(12,40),(12,50))
    for x in range(28,32):p.fences.pop((x,35),None)
    p.rail("fence",(96,38),(96,47))
    p.rail("fence",(70,18),(79,18))
    p.rail("white",(29,95),(38,95))
    p.rail("white",(71,95),(85,95))
    p.grove("tree",(3,0,14,17),(28,5,47,11),(58,6,81,13),(87,0,115,15),(100,12,115,24),
         (103,36,115,61),(101,66,112,89),(83,96,114,107),(55,102,76,109),(26,97,52,109),
         (0,83,18,109),(0,59,8,80),(0,16,10,59),(20,18,23,25),(18,70,23,74))
    p.prop("bamboo",(15,16),(19,18),(24,27),(15,43),(11,59),(19,70),(27,79),(32,88),
           (38,97),(48,87),(62,86),(71,96),(90,89),(88,70),(45,59),(64,64),(36,37),(87,18),(95,25))
    p.prop("tree",(21,15),(44,26),(34,36),(63,16),(77,15),(85,39),(92,45),(20,55),
         (23,61),(37,68),(59,74),(52,80),(62,94),(95,81))
    p.prop("berry",(31,18),(94,18),(22,80),(79,85),(88,38),(54,90))
    p.prop("bench",(46,58),(62,58),(41,32),(34,32),(78,42),(16,27),(39,91),(96,85),(46,90))
    p.prop("lilies",(35,43),(43,21),(62,35),(76,53),(78,78),(90,55),(44,81),(24,48),(33,53),(64,81),solid=False)
    p.field("green",(9,24,19,37),(23,16,34,25),(60,12,74,24),(85,15,97,28),(87,33,101,44),
          (90,63,103,77),(81,71,92,85),(67,84,81,92),(43,87,56,99),(28,80,45,90),(16,64,27,81),
          (14,48,23,62),(42,34,53,39),(53,44,64,49))
    p.field("shade",(25,66,35,75),(29,87,38,95),(67,91,79,99),(17,35,24,44))
    p.bed("rose",(50,102,54,107),(56,102,60,107),(46,94,53,96),(57,94,63,96),
         (49,68,61,70),(42,58,46,62),(60,61,65,65),(16,52,19,55),(14,20,17,23),
         (37,14,42,15),(74,20,80,22),(90,84,96,88),(40,76,44,79),(25,73,30,76))
    p.bed("iris",(21,82,26,86),(29,72,33,75),(16,55,20,58),(40,53,44,56),
         (32,32,37,36),(59,13,64,18),(83,38,88,42),(79,85,84,88),(55,84,59,88))
    p.notice(57,96,"穿过两座朱红色门楼就是湖心茶亭。东西两条岸路在北面长桥汇合。")
    p.notice(48,64,"西面是竹径，东面长桥通往赏花小亭。湖心茶亭请往北走。")
    p.notice(56,17,"沿木桥向南回到湖心茶亭。左手的廊桥可以绕到西边竹林。")
    p.visitor(57,57,"泡茶师","old_man","从南门进，听到亭里的水开了，正好停下来等一杯茶。","left")
    p.visitor(41,34,"赏花人","woman","我先沿着湖岸慢慢走了一圈。回茶亭时，走长桥就快多了。","right")
    p.stations({266:(31,86,"left"),276:(85,40,"left"),279:(91,75,"up"),
        460:(54,80,"down"),461:(52,74,"right"),462:(57,68,"left"),463:(50,67,"right"),471:(56,87,"up")})
    p.roster((54,59),guests=[(56,60)],side=[(45,65),(21,74),(88,78)])


@island("ulaula_meadow",base="meadow",path="trail")
def flower_meadow(p):
    p.shape("bank",(0,0),(101,0),(101,103),(0,103))
    p.oval("fern",(5,-3,97,108))
    p.shape("lawn",(18,8),(39,7),(49,11),(66,8),(79,11),(97,34),(81,53),(87,83),
             (54,99),(34,95),(20,71),(3,62),(2,46),(19,35))
    p.oval("meadow",(13,25,48,57),(54,22,83,57),(39,64,78,92))
    p.oval("water",(9,55,38,70),(46,39,72,61),(58,64,80,78))
    p.river("water",4,(0,63),(24,63),(39,56),(48,53),(72,46),(87,41),(101,42))
    p.river("water",3,(64,49),(74,59),(74,72))
    p.oval("lawn",(46,49,65,59),(14,52,30,59))
    p.oval("meadow",(54,54,65,61),(19,54,40,59))
    p.box("lawn",(41,24,47,65),(40,0,50,12),(25,84,37,103))
    p.river("water",5,(30,63),(38,60),(42,54),(47,51),(53,47))
    p.oval("water",(39,50,49,60))
    p.exit("16",(31,103))
    p.exit("17",(44,0))
    p.lane(3,(31,103),(31,89),(39,77),(44,68),(44,55),(44,0))
    p.lane(3,(23,46),(23,36),(29,23),(44,23),(56,23),(75,23),(80,29),(80,37))
    p.lane(3,(44,55),(34,55),(26,53),(20,49),(20,37),(27,32))
    p.lane(3,(44,55),(60,55),(80,55),(88,56),(88,66))
    p.lane(3,(23,38),(32,38),(38,35),(44,35),(55,35),(63,30),(78,30))
    p.lane(3,(39,78),(44,80),(58,80),(74,80),(83,74),(88,66))
    p.lane(2,(42,68),(31,75),(24,72),(18,69))
    p.lane(2,(36,54),(35,44),(27,42),(18,43),(11,49),(16,53),(23,53))
    p.lane(2,(42,86),(54,91),(61,86),(67,80))
    p.lane(2,(51,80),(50,67),(54,62),(57,55))
    p.lane(2,(23,33),(19,24),(26,19),(35,24))
    p.lane(2,(31,90),(40,88),(46,80))
    p.lane(3,(44,13),(32,13),(29,17),(29,23))
    p.lane(3,(44,13),(61,13),(67,18),(67,26))
    p.lane(3,(25,54),(25,71))
    p.lane(3,(80,32),(80,55))
    crossing(p,25,59,72,True)
    crossing(p,44,49,65,True)
    crossing(p,80,36,52,True)
    crossing(p,59,55,82)
    p.square("plank",(36,53,57,57))
    p.square("teak",(56,53,61,57))
    p.square("plank",(78,31,82,38))
    p.square("teak",(78,50,82,56))
    p.square("plank",(16,67,26,71),(34,44,37,56))
    p.plaza("promenade",(39,30,48,38),(23,19,32,24),(63,18,72,24))
    p.grove("tree",(5,46,9,51),(11,55,15,60),(89,48,93,52),(91,59,94,65),
            (37,18,41,21),(39,40,42,44))
    p.bed("rose",(9,51,11,54),(88,51,92,54),(40,39,42,42),(38,20,40,22))
    p.prop("bench",(8,53),(91,52),(40,45))
    p.rail("white",(8,48),(11,48))
    p.rail("white",(91,46),(94,46))
    def bloom(im):
        from PIL import ImageDraw
        from math import pi,sin,cos
        d=ImageDraw.Draw(im)
        for a,b,size in ((44,34,29),(28,21,19),(68,21,19)):
            u=16*a+8;v=16*b+8
            for r,c in ((size,"#9e7264"),(size-2,"#ffeab6"),(size-4,"#527767")):
                d.ellipse((u-r,v-r,u+r,v+r),c)
            for j in range(5):
                dx=round(.48*size*sin(j*2*pi/5))
                dy=round(-.48*size*cos(j*2*pi/5))
                w=size//4
                d.ellipse((u+dx-w,v+dy-w,u+dx+w,v+dy+w),"#eac6c8","#724c65")
            d.ellipse((u-5,v-5,u+5,v+5),"#f2c86c","#704553")
    p.feature(bloom)
    p.square("plank",(23,52,28,60))
    for y in (53,57):
        for x in (79,80,81):p.fences.pop((x,y),None)
    for y in (54,55,56):
        for x in (42,46):p.fences.pop((x,y),None)
    p.arch(31,94)
    p.arch(44,6)
    rift(p,"lake_sunne",27,19,AMBER,"sun","左边是日轮湖。只有月亮照耀的世界才能走这条路。")
    rift(p,"lake_moone",68,19,ICE,"moon","右边是月轮湖。只有太阳照耀的世界才能走这条路。")
    p.object("pergola",(36,17),(52,33),(71,85),(49,85))
    p.object("sea_lantern",(24,50),(39,52),(49,58),(73,53),(82,35),(47,26),(42,73),(62,16))
    p.prop("bench",(35,18),(52,34),(52,85),(67,78),(18,68),(38,57),(72,23))
    p.prop("lilies",(14,61),(29,66),(57,44),(64,47),(71,70),(75,64),(88,41),solid=False)
    p.rail("white",(33,85),(38,81))
    p.rail("white",(30,26),(37,26))
    p.rail("white",(50,25),(57,25))
    p.rail("white",(49,10),(56,10))
    p.rail("fence",(21,76),(27,76))
    p.rail("fence",(55,77),(64,77))
    p.grove("tree",(0,7,25,16),(25,3,40,9),(49,3,79,10),(76,9,99,28),(85,29,100,38),
                  (2,22,14,43),(7,68,18,85),(85,60,99,83),(64,87,90,100),(37,95,57,103),
                  (8,83,28,100),(10,36,19,41),(18,79,24,88))
    p.prop("tree",(20,33),(38,27),(53,20),(71,29),(83,47),(31,73),(39,83),(74,85),(60,94),(46,90))
    p.prop("berry",(26,34),(61,24),(16,51),(47,65),(40,75),(68,82),(76,38))
    p.prop("boulder",(75,33),(31,58),(38,65),(16,73),(54,89),(57,62))
    # Alternate colour beds with traversable encounter pockets. Flower
    # ribbons face the footpaths. The centre of each bed is tall grass.
    for i,(x,y,w,h) in enumerate([(33,32,7,4),(61,29,6,4),(70,36,6,4),(22,41,6,5),(33,48,6,5),
              (52,40,5,4),(71,60,6,4),(35,68,5,5),(51,72,7,6),(35,84,6,5),
              (60,87,8,4),(75,81,5,4),(20,26,5,4),(53,18,6,4),(82,28,5,4)]):
        p.field("green" if i%3 else "shade",(x-w+1,y-h+1,x+w-1,y+h-1))
        for j in range(-w,w+1):
            r=round(h*(1-(j/w)**2)**.5)
            for sign in (-1,1):
                v=y+sign*r
                p.bed("rose" if i%4 else "iris",(x+j,v-1,x+j,v+int(j%3!=1)))
    p.notice(33,91,"花园中央的栈桥直通17号道路。西面的短桥通往赏花台，东面长桥可绕回南入口。")
    p.notice(41,31,"沿中央小路向北到17号道路。日轮湖在左，月轮湖在右。")
    p.visitor(51,36,"赏花人","aroma_lady","高草边上的花开得最密。走木板路去对岸，就不会踩进草丛了。","left")
    p.stations({291:(29,40,"right"),343:(49,54,"right"),428:(70,56,"left")})
    p.roster((46,36))


def sacred_lake(p,sun):
    theme=AMBER if sun else IRIS
    p.oval("water",(1,2,31,24))
    p.oval("limestone",(10,4,22,16))
    p.oval("lawn",(23,1,32,11),(0,1,10,12))
    p.exit("ulaula_meadow",(16,27))
    p.lane(3,(16,27),(16,12))
    p.oval("water",(6,5,11,12),(21,5,26,12))
    p.square("teak",(3,7,5,9),(27,7,29,9))
    p.square("sandstone" if sun else "quay",(12,8,20,13))
    crossing(p,16,16,25,True,"fence")
    crossing(p,5,8,12,style="fence")
    crossing(p,20,8,27,style="fence")
    p.object("sun_disc" if sun else "moon_disc",(16,7))
    medallion(p,16,11,3,theme,"four" if sun else "moon",bed="sandstone" if sun else "quay")
    p.prop("tree",(4,4),(8,5),(25,4),(29,6))
    p.prop("lilies",(7,13),(22,18),(24,13),solid=False)
    p.bed("iris" if sun else "rose",(3,7,8,11),(24,8,28,10))
    p.notice(14,25,"桥的尽头是湖中祭台，东西小桥各有一处眺望台。")
    p.roster((15,13),side=[(16,10)])


@island("lake_sunne",base="marl",path="quartz",spawn=(16,21))
def lake_sun(p):
    sacred_lake(p,True)


@island("lake_moone",base="limestone",path="mist",spawn=(16,21))
def lake_moon(p):
    sacred_lake(p,False)
