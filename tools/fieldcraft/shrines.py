"""Four approaches, with a shared carved lintel and a distinct island seal.

The lower walk is optional, the centre of each court remains a place for
a duel, and the upper platform has its own post-League encounter slot.
"""
from PIL import ImageDraw
from .island import island
from .island_halls import AMBER,ROSE,IRIS,JADE,medallion
from .plan import cells
from .details import stairs


def sanctuary(p,x,y,theme,mark,material):
    """An open, stepped stone shrine at the head of the outdoor court."""
    p.square(material,(x-4,y,x+4,y+6))
    p.cover.update(cells(x-4,y-5,x+4,y))
    p.hard.update(cells(x-4,y-5,x+4,y))
    p.shadows.append((x-4,y-5,x+4,y))
    for u in (x-4,x+4):
        p.hard.update(cells(u,y+1,u,y+6))
    stairs(p,x-1,y+6,x+1,y+7)
    ink,shade,light,glint,body=theme
    def facade(im):
        d=ImageDraw.Draw(im)
        cx=x*16+8
        by=(y+1)*16-2
        def band(l,a,r,b,color=shade,pale=light):
            d.rectangle((cx+l,by+a,cx+r,by+b),color,ink)
            d.line((cx+l+1,by+b-2,cx+l+1,by+a+1,cx+r-1,by+a+1),pale)
            if b-a>9 and r-l>9:
                d.line((cx+l+3,by+a+2,cx+r-2,by+a+2,cx+r-2,by+b-2),ink)
        def dot(u,v,r,color):
            d.polygon([(cx+u+du,by+v+dv) for du,dv in ((0,-r),(r,0),(0,r),(-r,0))],color,ink)
        # Stone courses, recessed central panel, illuminated capitals and
        # converging angled pediments. Match each motif to the ground inlay.
        band(-64,-60,64,-5)
        for row in range(6):
            for i in range(-2,3):
                u=i*22-11*(row%2)
                band(max(u-10,-61),-57+row*8,u+11,-49+row*8,body)
        band(-25,-72,25,-7)
        band(-21,-70,21,-12,ink)
        band(-19,-62,19,-13,body)
        for sign in (-1,1):
            for n in range(2):
                u=sign*(34+22*n)
                band(u-10,-54,u+10,-6)
                band(u-7,-51,u+7,-14,body)
                band(u-4,-50,u+4,-12,shade,light)
                for h in (-40,-27):dot(u,h,5,light)
                for a in (-57,-17):
                    band(u-11,a,u+11,a+6)
                    band(u-9,a+6,u+9,a+10)
                band(u-13,-66,u+13,-58)
                dot(u,-62,4,glint)
            for i in range(6):
                z=i*7+13
                band(sign*z-7,-82+i*3,sign*z+7,-76+i*3,body,glint)
        band(-19,-87,19,-77)
        band(-14,-92,14,-87)
        dot(0,-83,6,glint)
        for r,c in [(20,ink),(18,light),(16,shade),(14,body)]:
            d.ellipse((cx-r,by-45-r,cx+r,by-45+r),c)
        if mark=="wing":
            for s in (-1,1):
                for i in range(3):
                    d.line((cx+s*2,by-39-i*3,cx+s*(7+i*2),by-43-i*4),glint,2)
        elif mark=="moon":
            d.ellipse((cx-9,by-55,cx+9,by-36),glint)
            d.ellipse((cx-6,by-56,cx+11,by-39),body)
        elif mark=="rock":
            dot(0,-45,12,glint)
            dot(0,-45,5,shade)
        else:
            for dx,dy in [(-6,0),(6,0),(0,6),(0,-6)]:dot(dx,dy-45,6,glint)
        for v in (-10,-5):
            band(-69,v,69,v+5)
            for u in range(-58,63,19):d.point((cx+u,by+v+2),ink)
        for s in (-1,1):
            for i in range(6):
                u=cx+s*65
                v=by+2+16*i
                d.rectangle((u-5,v,u+5,v+15),shade,ink)
                d.line((u-4,v+1,u-4,v+14),light,2)
                d.line((u-3,v+8,u+2,v+8),glint)
        for r,c in ((18,ink),(16,light),(14,body),(10,light),(8,shade)):
            d.ellipse((cx-r,by+37-r//2,cx+r,by+37+r//2),c)
    p.feature(facade)
    p.object("braziers",(x-3,y+5),(x+3,y+5))


def inscription(p,x,y,text):
    p.meeting.add((x,y+1))
    p.object("ruin_idol",(x,y))
    p.notice(x,y,text)
    p.objects[-1]["reading"]=True


@island("conflict",base="crag",path="sandstone",rim="piling")
def conflict(p):
    # The pass ends facing east. Follow the wall of the arena north, or
    # turn south between the two gongs to visit the small votive terrace.
    p.box("marl",(4,6,20,18),(4,25,19,44))
    p.oval("dust",(1,14,22,34),(3,31,21,46))
    p.oval("fern",(4,9,8,15),(16,9,21,14),(5,32,19,44))
    p.oval("bluff",(1,29,6,36),(15,35,22,39),(14,15,18,19))
    p.exit("mahalo_bridge",(0,25))
    p.lane(3,(0,25),(12,25),(12,10))
    p.lane(2,(5,25),(5,19),(9,17),(12,17))
    p.lane(2,(15,25),(19,25),(20,30),(15,32),(8,32),(8,40),(12,43),(16,41),(16,33))
    p.lane(3,(12,27),(12,36))
    p.plaza("sandstone",(7,19,17,29))
    medallion(p,12,24,4,AMBER,"wing")
    sanctuary(p,12,6,AMBER,"wing","sandstone")
    stairs(p,11,30,13,31)
    p.object("gongs",(8,29),(16,29))
    p.object("braziers",(5,24),(18,24),(8,16),(15,16))
    inscription(p,12,37,"石上的两翼朝向大海。背后刻着一座山，中间只有一道可以走过的桥。")
    p.rail("piling",(6,28),(6,30))
    p.rail("piling",(17,28),(17,30))
    p.rail("piling",(9,45),(15,45))
    p.prop("bamboo",(5,13),(18,12),(15,36),(9,38),(14,44))
    p.oval("moss",(18,19,22,25),(0,21,5,23))
    p.bed("mix",(18,19,22,25),(1,21,5,23))
    p.prop("bamboo",(19,20),(3,22),(15,40))
    p.prop("cairn",(8,21),(15,18),(6,42),(17,40))
    p.prop("boulder",(7,34),(19,19),(20,12),(10,39),(15,42))
    p.bed("rose",(5,9,8,13),(17,9,19,13),(8,34,10,39),(14,33,15,39))
    p.roster((12,22),guests=[(12,9)],side=[(12,40),(12,8)])
    p.stage(a_guardian="story down,guest1 down")


@island("life",base="bluff",path="promenade")
def life(p):
    # A procession of flowers between basalt outcrops. The two passages
    # beyond the battle court meet at the foot of the jewel stairs.
    p.oval("marl",(1,3,22,22),(0,15,23,38),(4,31,21,49))
    p.river("moss",6,(4,10),(7,20),(4,28),(9,38),(9,45))
    p.river("lawn",5,(17,7),(18,18),(16,30),(19,36),(14,45))
    p.oval("crag",(0,27,4,36),(11,13,15,20),(17,21,23,27),(6,38,10,44))
    p.box("dust",(7,3,15,13),(10,42,17,48))
    p.exit("akala_outskirts",(12,49))
    p.lane(3,(12,49),(12,41),(15,37),(15,32),(12,29),(12,24))
    p.lane(2,(12,39),(7,36),(7,29),(12,28))
    p.lane(3,(12,24),(8,20),(8,14),(11,13),(11,9))
    p.lane(2,(13,24),(17,19),(17,13),(13,13))
    p.plaza("promenade",(6,19,17,29))
    medallion(p,12,24,4,ROSE,"rock")
    sanctuary(p,11,5,ROSE,"rock","rose")
    stairs(p,14,32,16,33)
    stairs(p,11,43,13,45)
    p.object("braziers",(9,46),(15,46),(5,26),(18,26),(12,18))
    p.prop("altarpost",(5,22),(17,22),(9,31),(13,37))
    p.prop("shard",(4,12),(6,18),(19,16),(19,30),(6,39),(15,42))
    p.prop("boulder",(5,10),(17,10),(8,32),(11,15),(13,15),(20,21))
    p.prop("berry",(4,15),(20,12),(17,35),(5,35))
    p.grove("tree",(2,4,6,9),(16,4,21,9),(20,19,22,23),(2,30,4,38),(17,39,21,45))
    p.rail("fence",(6,27),(6,30))
    p.rail("fence",(17,30),(17,36))
    p.rail("fence",(9,43),(9,45))
    inscription(p,11,34,"失去光泽的矿石浮雕上冒出了绿芽。总有人来这里献花。")
    p.bed("rose",(4,11,7,19),(3,26,6,29),(10,31,12,36),(16,27,19,35),(14,41,17,45))
    p.bed("mix",(17,9,19,17),(4,32,7,38),(16,37,19,40),(9,40,11,43))
    p.roster((12,22),side=[(11,7)])
    p.stage(a_olivia="story down")


@island("abundance",base="chalk",path="sandstone")
def abundance(p):
    # A sunken garden below the dunes. The small irrigation channel
    # divides into two basins that embrace the harvest court.
    p.oval("dust",(1,12,20,35),(3,1,18,21),(0,26,21,48))
    p.oval("moss",(1,7,19,21),(2,13,17,34),(4,32,17,43))
    p.oval("lawn",(4,7,17,19),(6,12,19,26),(2,24,15,39))
    p.river("pool",3,(4,9),(4,24),(7,30),(7,35),(9,37))
    p.oval("pool",(2,17,7,27),(13,25,18,35),(6,33,15,38))
    p.river("pool",2,(17,10),(17,21),(16,29))
    p.box("moss",(14,32,19,40),(16,23,19,27),(6,27,9,30),(13,27,15,30))
    p.exit("haina",(11,49))
    p.lane(3,(11,49),(11,41),(11,27),(11,21),(9,16),(9,11))
    p.lane(2,(11,41),(5,39),(4,33),(7,29),(10,28))
    p.lane(2,(10,40),(17,38),(18,29),(15,24),(14,18),(10,14))
    p.oval("moss",(15,28,19,35))
    p.plaza("sandstone",(6,18,16,29))
    p.plaza("sandstone",(8,39,14,43))
    medallion(p,11,24,4,JADE)
    sanctuary(p,9,6,JADE,"four","sandstone")
    from .details import crossing
    crossing(p,11,31,40,True)
    stairs(p,10,44,12,45)
    p.object("braziers",(8,43),(14,43),(6,28),(15,28),(7,17),(12,17))
    p.prop("lilies",(6,21),(4,26),solid=False)
    p.prop("bamboo",(5,13),(3,17),(15,11),(3,28),(20,27),(13,41))
    p.prop("berry",(5,29),(16,34),(8,40),(16,15))
    p.palms((4,36),(16,38),(18,12),(15,19),(6,40),(18,24))
    p.prop("boulder",(6,44),(14,46),(6,12),(17,28))
    p.rail("piling",(16,23),(16,26))
    p.rail("piling",(6,30),(8,30))
    inscription(p,17,35,"下雨时，田里的水顺着石渠汇进池子。丰收时，第一篮树果就摆在这里。")
    p.bed("mix",(5,8,7,15),(13,11,16,18),(4,29,7,34),(14,32,18,37))
    p.bed("iris",(13,20,18,27),(5,26,8,32),(3,35,7,41),(13,38,16,42))
    p.roster((11,22),side=[(5,34),(9,8)])


@island("hope",base="crag",path="quay")
def hope(p):
    # A tidal court carved out of a grotto, between two low cascades.
    from .details import crossing
    from .ravines import waterfall,whitewater
    p.oval("water",(0,6,21,34),(1,26,20,46))
    p.oval("deep",(1,17,9,29),(13,28,20,39))
    p.oval("limestone",(4,14,18,35),(3,33,15,42),(7,39,15,49),(6,9,17,22))
    p.oval("moss",(3,23,8,33),(5,34,10,41),(14,17,18,20))
    p.oval("water",(7,32,16,39))
    p.river("water",4,(0,15),(10,16),(21,14))
    p.oval("crag",(1,3,6,13),(15,4,20,13))
    p.box("limestone",(7,5,15,14),(4,30,10,34),(6,34,8,35),(12,26,15,33))
    waterfall(p,3,9,3,4)
    waterfall(p,16,9,3,4)
    whitewater(p,(1,12,20,43))
    p.exit("poni_breaker_coast",(11,49))
    p.lane(3,(11,49),(11,40),(5,38),(5,31),(11,26),(11,18),(11,11))
    p.lane(2,(12,42),(14,39),(14,29),(11,26))
    p.plaza("quay",(6,18,16,29))
    p.plaza("quay",(8,40,14,44))
    medallion(p,11,24,4,IRIS,"moon")
    sanctuary(p,11,6,IRIS,"moon","quay")
    crossing(p,11,14,18,True,surface="teak")
    crossing(p,14,32,40,True,surface="teak")
    stairs(p,10,45,12,46)
    p.object("braziers",(7,19),(15,19),(7,28),(15,28),(8,44),(14,44))
    p.rail("piling",(3,33),(3,38))
    p.rail("piling",(5,40),(8,40))
    p.rail("piling",(15,30),(17,30))
    inscription(p,9,33,"潮水年年淹没石座，又在落潮后留下洁白的小贝壳。")
    p.prop("bamboo",(5,23),(17,19),(6,31),(5,28))
    p.prop("lilies",(9,36),(6,19),(3,30),(16,15),(13,15),solid=False)
    p.prop("shard",(8,42),(14,20),(4,30))
    p.bed("iris",(5,21,8,30),(14,17,17,25),(5,31,9,37),(7,39,11,41))
    p.roster((11,22),guests=[(13,24)],side=[(7,35),(11,8)])
    p.stage(a_hapu_chosen="story down,guest1 left")
