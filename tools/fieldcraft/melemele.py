"""Landings and walks on the first island. Keep each path on its own bank."""
from PIL import ImageDraw
from .island import island
from .details import stairs,crossing,flowerbox,mosaic
from .island_porches import (EDGE,IVORY,WHITE,GOLD,LEAF,SAND,LAGOON,HIBISCUS,PEACOCK,
             FACINGS,wall,glass,trough,balustrade,coin,hip,gable,course,thatch,lintel,sidepost)


def dwelling(p,dest,x,y,kind):
    def paint(im,c,b):
        d=ImageDraw.Draw(im)
        w=im.width-1
        color=(HIBISCUS,LEAF,LAGOON,SAND)[kind]
        wall(d,(4,32,w-4,b-2),FACINGS[("shell","jade","milk","copper")[kind]],wood=True)
        if kind==0:
            # The village hall has a tall, two-stage roof and a covered porch.
            thatch(d,12,4,w-12,33)
            thatch(d,0,24,w,49)
            gable(im,c,47,26,color,height=26)
            coin(d,c,38,"bell",color)
            for u in (7,30,w-30,w-7):sidepost(d,u,49,b-4,SAND)
            for u in (11,w-25):
                glass(d,u,55,15,13,bars=5)
                balustrade(d,u-2,b-10,18)
            course(d,32,w-32,53,HIBISCUS)
        else:
            thatch(d,0,4,w,29)
            if kind==2:gable(im,c,32,17,color,height=20)
            if kind==3:
                for u in (14,64):
                    d.polygon([(u,14),(u-6,24),(u+5,24)],fill=SAND[0])
                    d.polygon([(u,17),(u-4,23),(u+3,23)],fill=LAGOON[3])
            course(d,3,w-3,32,color)
            for u in (9,w-20):
                glass(d,u,40,12,12,bars=4)
                trough(d,u-1,53,14,"#fa7e68" if kind==1 else "#f6dc7f")
        lintel(d,c,b-1,color,glassdoor=False)
    p.venue(dest,x,y,3 if not kind else 2,5 if not kind else 4,paint)


def festival_ring(p):
    p.square("plank",(10,11,16,17),(9,12,17,16),(11,10,15,18))
    for x in (9,17):
        p.object("sea_lantern",(x,11),(x,17))
    p.rail("fence",(10,10),(11,10))
    p.rail("fence",(15,10),(16,10))
    def paint(im):
        d=ImageDraw.Draw(im)
        u,v=216,232
        for radius,color,w in [(54,"#80514a",4),(52,"#f7d895",3),(48,"#a25942",2),(23,"#fce2ad",2)]:
            d.ellipse((u-radius,v-radius,u+radius,v+radius),outline=color,width=w)
        for upper in (1,-1):
            t=v+9*upper
            d.line((u-49,t,u+49,t),fill="#fce2ad",width=2)
            for side in (-1,1):
                x=u+side*46;y=v+44*upper
                d.polygon([(x,y-6),(x-6,y),(x,y+6),(x+6,y)],fill="#fac274",outline="#844846")
        d.ellipse((u-8,v-8,u+8,v+8),fill="#a05d48",outline="#ffe7a5",width=2)
        for y in (10,18):
            for dy,col in [(1,"#704642"),(3,"#eeb36b"),(6,"#95573b"),(9,"#ffe6b8"),(12,"#804838")]:
                d.line((192,16*y+dy,239,16*y+dy),fill=col,width=2)
    p.feature(paint)


@island("iki",path="trail")
def village(p):
    p.box("bank",(0,0,27,3))
    p.oval("meadow",(0,9,9,21),(16,9,27,16))
    p.exit("1",(27,23))
    p.exit("mahalo",(10,0))
    p.lane(3,(27,23),(24,23),(23,19),(18,16),(13,15))
    p.lane(3,(10,0),(10,5),(13,8),(13,14))
    p.lane(2,(13,8),(9,9),(5,10),(5,13),(10,14))
    p.lane(2,(13,10),(19,10),(22,11),(22,14),(19,16))
    p.lane(2,(4,20),(4,22),(10,22),(13,19),(13,15))
    p.lane(2,(19,25),(23,25),(24,23))
    p.lane(2,(19,25),(15,25),(12,21))
    p.verge("lawn",(12,20,14,21),(9,6,10,8),(20,13,20,14),(5,11,6,12))
    p.lane(2,(10,23),(12,20),(13,19))
    p.verge("meadow",(2,20,3,21),(8,21,9,21),(14,23,15,24),(21,16,22,17),
            (9,6,9,7),(16,6,17,8),(24,12,25,13),(4,12,5,12))
    p.bed("mix",(2,20,3,21),(24,12,25,13),(21,16,22,17))
    dwelling(p,"hala_house",5,9,0)
    dwelling(p,"iki_west_house",4,20,1)
    dwelling(p,"iki_east_house",22,10,2)
    dwelling(p,"iki_south_house",19,24,3)
    stairs(p,9,2,11,3)
    festival_ring(p)
    p.grove("tree",(0,0,8,3),(12,0,27,5),(0,9,1,15),(1,24,10,27),(22,15,27,18))
    p.palms((8,15),(18,8),(26,14),(13,26),(25,6))
    p.prop("berry",(7,18),(15,6))
    p.grove("tree",(21,0,27,4),(1,24,9,26),(12,20,15,21))
    p.bed("rose",(3,11,5,12),(8,6,9,8),(21,21,22,23),(7,24,9,25))
    p.bed("mix",(19,13,20,14),(5,21,8,21),(16,23,17,24))
    p.bed("iris",(1,10,2,13),(9,18,10,20))
    p.rail("fence",(1,23),(6,23))
    p.rail("fence",(23,15),(26,15))
    p.rail("fence",(7,6),(7,8))
    p.prop("bench",(16,9),(6,14))
    p.bed("rose",(14,5,17,7),(7,21,10,21),(8,16,9,18))
    p.bed("iris",(24,10,26,12),(13,22,15,25),(3,12,6,13),(18,14,21,15))
    p.notice(12,4,"马哈罗山路　石阶通往山间吊桥。过桥向东就是战争遗迹。")
    p.notice(24,21,"利利小镇　祭典台在西北面。往东回１号道路。")
    p.visitor(18,13,"祭典帮手","lass","灯油添好了。我得把通往哈拉家的西边小路也扫干净。","left")
    p.roster((13,13),guests=[(11,14),(15,14),(15,16),(10,7),(16,15)],
             side=[(23,12),(11,7),(6,21),(16,18),(1,11),(23,14),(18,25)])
    p.stage(a_search_hala="guest4 right",a_starter_gift="story down,guest1 right,guest2 left",
            a_first_battle="guest5 left",a_stone="guest4 right",
            a_festival="story down,guest1 right,guest2 left,guest3 up",
            a_hala="story down",a_festival_final="guest5 left,guest1 right,guest2 left,guest3 up")



@island("mahalo",path="trail")
def approach(p):
    # Trees enclose a zigzag stone climb; the ravine is only visible
    # from the last turn. A parallel bamboo walk leads to the bell.
    p.shape("bank",(0,0),(27,0),(27,5),(14,7),(12,13),(5,15),(0,24))
    p.shape("bank",(27,15),(27,27),(23,27),(22,24),(18,21),(6,21),(10,18),(21,18))
    p.oval("fern",(5,9,17,19),(21,15,27,24))
    p.river("water",3,(0,13),(6,11),(13,7),(21,7),(27,5))
    p.oval("lawn",(6,8,11,14),(12,4,21,12))
    p.oval("pool",(1,14,7,19))
    p.box("lawn",(7,7,11,9))
    p.exit("iki",(19,27))
    p.exit("mahalo_bridge",(27,10))
    p.lane(3,(19,27),(19,24),(14,22),(14,16),(16,13),(16,10),(27,10))
    p.lane(2,(14,16),(9,16),(9,11),(13,10),(16,10))
    p.lane(2,(16,23),(21,23),(24,17),(23,13),(20,10))
    p.lane(2,(9,12),(9,9),(13,7),(16,10))
    p.plaza("trail",(13,14,16,16))
    p.verge("lawn",(12,12,13,13),(16,14,18,16))
    p.bed("rose",(12,12,13,13),(16,14,18,15))
    p.verge("lawn",(17,15,18,16),(10,10,11,11),(11,15,12,15),(18,22,19,22),(20,11,21,11))
    p.bed("mix",(17,15,18,16),(10,10,11,11),(18,22,19,22),(20,11,21,11))
    stairs(p,13,18,15,20)
    stairs(p,8,12,10,13)
    p.arch(19,10,"festival_gate")
    p.object("bell",(9,8))
    p.object("sea_lantern",(12,21),(16,21),(20,7))
    p.grove("tree",(0,0,8,10),(12,0,26,5),(1,20,12,27),(22,20,27,27),(15,16,23,19))
    p.prop("bamboo",(6,13),(7,11),(8,17),(22,13),(22,5),(10,23),(27,23))
    p.prop("tree",(4,20),(9,21),(18,16),(22,16),(25,6))
    p.prop("lilies",(6,16),(4,17),(19,6),solid=False)
    p.rail("fence",(22,8),(25,8))
    p.rail("fence",(10,17),(12,17))
    p.rail("fence",(16,17),(19,17))
    p.rail("fence",(22,25),(22,27))
    p.prop("bench",(21,23))
    p.bed("iris",(7,14,8,17),(10,6,15,8),(21,11,23,13))
    p.bed("rose",(16,24,17,25),(22,19,24,21),(9,14,14,17))
    p.notice(17,23,"石阶直上到红门，东面通吊桥。左边竹林里的古钟还留着祈愿的绳结。")
    p.notice(9,8,"钟身刻着几行字。风起时，不要靠近吊桥两边的绳索。")
    p.objects[-1]["reading"]=True
    p.roster((13,15),guests=[(15,14),(14,13)])


def ropes(p,y,a,b):
    # Hanging cords occupy the same cell as the solid balustrade. The
    # centre stays clear at every animation frame and the shadow falls
    # to the ravine side, never across the character's feet.
    def paint(im):
        d=ImageDraw.Draw(im)
        for side in (-1,1):
            h=(y+side*2)*16+8
            left=a*16+24
            right=b*16-8
            r=right-left
            gap=min(25 if side<0 else 16,r//7)
            for i in range(0,r,16):
                x=left+i
                top=h-15-round(gap*(2*i/r-1)**2)
                d.line((x,top,x,h),fill="#513f4a",width=3)
                d.line((x,top,x,h-1),fill="#dfab69")
                if i in (0,r-16):
                    d.rectangle((x-4,h-36,x+4,h+4),fill="#ad6a42",outline="#573b45")
                    for t in (h-33,h-26,h-8):
                        d.line((x-4,t,x+4,t),fill="#ffc575",width=2)
                elif i%64==0:
                    d.polygon([(x,top+1),(x+10,top+1),(x+4,top+12)],fill="#fa8d64",outline="#874538")
            strand=[(left+i,h-15-round(gap*(2*i/r-1)**2)) for i in range(0,r-15,2)]
            d.line(strand,fill="#614043",width=4)
            d.line(strand,fill="#f3b973",width=2)
    p.feature(paint)


@island("mahalo_bridge",base="bank",path="trail")
def valley(p):
    # Forest rim, sheer escarpment and a deep river bed. A central
    # refuge gives the characters a place to meet off the narrow deck.
    from .ravines import waterfall,whitewater,shade_bridge,flock
    p.river("bluff",62,(47,0),(43,16),(51,37),(57,52),(49,61),(57,89))
    p.river("crag",48,(50,0),(42,19),(56,42),(52,58),(57,74),(61,89))
    p.river("deep",27,(49,0),(39,16),(43,27),(52,37),(54,53),(44,61),(58,74),(60,89))
    p.oval("deep",(28,20,52,49),(62,46,75,61),(40,57,57,78),(55,71,76,90))
    p.river("water",8,(47,0),(37,13),(39,24),(46,32),(54,43),(52,51),(44,62),(59,73),(58,89))
    p.oval("crag",(50,6,58,13),(53,10,61,25),(30,15,38,21),(30,40,36,52),
                    (64,39,73,48),(55,50,64,56),(38,56,42,63),(42,65,54,72),(67,73,76,82))
    p.oval("water",(34,20,44,24),(48,39,54,50),(53,56,61,65))
    p.oval("moss",(51,5,58,9),(31,15,36,18),(58,50,63,53),(45,64,51,68),(68,73,73,77))
    p.oval("bluff",(27,20,34,29),(47,20,50,22),(67,17,74,26),(35,43,39,48),(74,42,81,55))
    p.oval("lawn",(28,21,33,25),(69,15,75,19),(44,65,48,67))
    p.oval("water",(35,24,42,28),(47,40,54,48),(44,56,54,62))
    # Each drop is the low point of a connected ledge, with a clear
    # approach above the lip and a plunge pool beneath it.
    p.river("crag",4,(23,21),(34,21),(41,21),(55,20),(66,19))
    p.river("crag",4,(22,39),(37,39),(42,40),(49,40),(56,38),(66,41))
    p.river("crag",5,(29,56),(50,58),(58,58),(74,55))
    p.oval("crag",(32,19,37,24),(40,17,46,22),(40,38,46,42),(50,36,54,42),
                  (50,55,54,60),(57,54,64,59))
    p.oval("moss",(41,18,43,20),(42,38,45,39),(60,55,63,57),(48,56,51,58))
    p.prop("boulder",(42,19),(43,39),(61,56),(49,57))
    p.oval("water",(37,14,41,19),(46,35,51,39),(52,51,57,56))
    waterfall(p,37,19,5,5)
    waterfall(p,47,38)
    waterfall(p,54,56)
    flock(p,45,29)
    flock(p,53,48,5)
    whitewater(p,(22,1,80,88))
    shade_bridge(p,26,32,56)
    p.shape("lawn",(0,7),(15,10),(27,17),(25,29),(30,35),(22,44),(26,56),
            (19,64),(18,81),(0,80))
    p.shape("lawn",(98,8),(77,13),(73,20),(77,29),(73,34),(72,48),(79,55),
            (76,68),(84,77),(99,80))
    p.oval("fern",(2,41,22,74),(80,43,95,68),(6,9,23,26),(79,10,94,24))
    p.oval("meadow",(4,18,17,43),(80,21,99,45))
    p.oval("bluff",(54,26,71,43))
    p.oval("lawn",(56,25,70,39))
    p.box("lawn",(96,29,99,35),(63,28,66,32))
    p.oval("pool",(76,11,83,20),(13,54,25,65),(0,19,6,26),(88,43,98,54))
    p.oval("meadow",(18,50,24,55))
    p.prop("lilies",(5,23),(17,63),(92,49),(90,46),solid=False)
    p.exit("mahalo",(0,32))
    p.exit("conflict",(99,32))
    p.lane(3,(0,32),(23,32),(59,32),(68,32),(99,32))
    p.lane(2,(6,32),(8,21),(17,18),(20,21),(20,32))
    p.lane(2,(9,32),(13,39),(12,47),(16,53),(16,60),(21,57),(20,49),(18,42),(23,32))
    p.lane(2,(85,32),(84,20),(79,20),(79,24),(82,30),(86,33))
    p.lane(2,(94,32),(90,38),(90,47),(87,57),(82,59),(80,54),(81,41),(84,32))
    p.square("plank",(57,29,68,35),(77,18,81,21),(13,58,18,61),(18,57,21,59),(20,55,21,56))
    p.rail("piling",(13,59),(13,61))
    p.rail("piling",(19,59),(19,61))
    p.rail("piling",(76,18),(76,21))
    p.prop("lilies",(22,58),(80,16),solid=False)
    p.grove("tree",(64,15,69,27),(27,21,34,26),(68,73,74,77),(51,4,57,9),
            (44,63,52,68),(57,50,63,53),(31,14,36,18))
    p.bed("iris",(26,19,34,23),(46,64,48,67),(50,6,54,9),(21,23,24,29))
    p.prop("bamboo",(78,58),(16,58),(10,62),(79,25))
    p.prop("berry",(13,57),(80,27),(13,30))
    p.square("teak",(20,30,26,34),(74,30,79,34))
    for a,b in [(24,57),(68,78)]:
        crossing(p,a,32,b,style="piling")
        ropes(p,32,a,b)
    p.rail("piling",(57,28),(68,28))
    p.rail("piling",(57,36),(59,36))
    p.rail("piling",(63,36),(65,36))
    # A real view of each fall at phone scale. On the west bank the
    # little gallery ends above the pool; the two flights from the
    # central deck meet on a lower terrace behind the second waterfall.
    p.lane(3,(20,22),(34,22))
    p.box("moss",(25,20,33,25))
    p.square("teak",(29,20,34,24))
    p.rail("piling",(28,19),(34,19))
    p.rail("piling",(29,25),(34,25))
    p.box("teak",(35,20,35,24))
    p.rail("piling",(35,20),(35,24))
    p.object("sea_lantern",(29,20),(29,24))
    p.notice(24,20,"水声从北边来。木廊尽头正对上游的瀑布。")
    p.oval("bluff",(53,37,67,46),(57,42,70,55),(60,51,67,62))
    p.oval("fern",(55,38,67,43),(59,44,69,53),(61,52,65,60))
    p.box("moss",(54,38,61,42),(57,37,66,41),(59,55,64,58),(60,49,65,56))
    p.lane(3,(61,35),(61,41),(54,41))
    p.lane(3,(67,35),(67,45),(64,48),(60,43),(60,41))
    p.lane(3,(64,48),(62,51),(62,56),(60,57))
    p.square("plank",(57,35,68,35))
    stairs(p,60,37,62,39)
    stairs(p,66,38,68,40)
    stairs(p,61,50,63,52)
    p.square("teak",(52,38,57,42),(58,55,63,59))
    p.rail("piling",(52,38),(52,42))
    p.rail("piling",(53,43),(58,43))
    p.rail("piling",(58,55),(58,59))
    p.rail("piling",(59,60),(63,60))
    p.rail("fence",(64,52),(64,57))
    p.rail("fence",(69,37),(69,44))
    p.prop("bamboo",(58,39),(63,43),(67,50),(65,52))
    p.prop("cairn",(64,39),(63,46),(65,57))
    p.prop("bench",(56,38),(63,55))
    p.bed("rose",(63,38,65,42),(61,44,65,46),(64,48,67,52))
    p.bed("iris",(58,40,59,43),(60,47,63,49),(61,53,63,55))
    p.notice(59,37,"沿石阶下到观瀑台。往左看第二道落差，再沿花坡下行就是第三道。")
    p.rail("piling",(13,62),(18,62))
    p.rail("piling",(77,17),(81,17))
    p.rail("fence",(22,24),(22,28))
    p.rail("fence",(21,43),(21,48))
    p.rail("fence",(78,38),(78,49))
    p.rail("fence",(14,16),(19,16))
    p.rail("fence",(88,27),(94,27))
    p.rail("fence",(81,62),(87,62))
    p.grove("tree",(1,6,25,16),(0,14,5,29),(0,35,8,75),(10,65,20,80),
           (13,26,15,28),(16,38,17,46),(73,7,99,16),(91,16,99,27),(92,40,99,78),
           (83,64,95,77),(83,40,87,51),(60,25,64,27))
    p.prop("bamboo",(11,24),(22,36),(10,48),(18,56),(89,22),(87,30),(87,40),(93,57))
    p.prop("tree",(19,29),(4,35),(12,28),(9,56),(11,64),(15,21),(82,26),(94,36),(83,37),(81,52))
    p.prop("cairn",(16,28),(14,49),(87,54),(91,30),(7,41),(13,21),(84,15))
    p.prop("boulder",(11,17),(8,39),(20,41),(21,53),(81,24),(95,30),(89,52),(86,62))
    p.prop("bench",(11,20),(89,29),(17,61),(84,58))
    p.prop("lilies",(34,26),(51,11),(56,69),solid=False)
    p.object("sea_lantern",(22,30),(22,34),(57,29),(57,35),(68,29),(68,35),(79,30),(79,34))
    p.bed("iris",(10,20,14,22),(12,35,17,36),(19,51,22,54),(81,50,84,54),(84,26,88,29),(86,59,89,61))
    p.bed("rose",(85,38,87,43),(92,34,95,35),(5,27,8,30),(59,37,66,38))
    p.notice(19,30,"马哈罗吊桥　桥心有避风台。穿过两段木桥，沿东岸石道去战争遗迹。")
    p.notice(77,34,"战争遗迹往东。下山回利利小镇，过桥往西。")
    p.visitor(78,20,"观鸟人","ranger","沿着河找一找。那些飞得很低的鸟，会在岩台上停一会儿。","down")
    p.roster((62,32),guests=[(61,30),(60,34)],side=[(15,59)])
    p.stage(a_bridge="story up,guest1 down")
