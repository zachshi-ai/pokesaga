"""The farm lanes, wayside garden and valley campground on the first two islands."""
from PIL import ImageDraw
from .island import island
from .details import crossing,stairs,wetland,farm_shed,vegetable_rows,flowerbox
from .tiles import speckle
from .plan import cells
from .bungalows import EDGE,POST,SILL,GOLD,IVORY,window,hip,ROOFS


def gazebo(p,x,y,*,seat=True):
    p.square("teak",(x-2,y-3,x+2,y+2))
    lot=(x-2,y-3,x+2,y-1)
    p.hard.update(cells(*lot))
    p.cover.update(cells(*lot))
    p.shadows.append(lot)
    if seat:
        # Face into the garden. The generic bench search used the far
        # edge of the pad and often placed it outside the shelter.
        p.hard.update(cells(x-1,y,x+1,y))
        p.cover.update(cells(x-1,y,x+1,y))
    p.points((x,y+1))
    def shelter(im):
        d=ImageDraw.Draw(im)
        u=x*16+8;v=y*16-1
        d.rectangle((u-35,v-24,u+35,v),fill="#755844",outline=EDGE)
        for q in range(-33,33,5):
            d.line((u+q,v-22,u+q+1,v-5),fill="#986e46",width=2)
            d.line((u+q,v-14,u+q,v-6),fill=SILL)
        d.rectangle((u-33,v-21,u+33,v-16),fill="#836144",outline=EDGE)
        for a in (-35,30):
            d.rectangle((u+a,v-26,u+a+5,v+3),fill=POST,outline=EDGE)
            d.line((u+a+1,v-23,u+a+1,v+1),fill=SILL,width=2)
            d.rectangle((u+a-1,v-7,u+a+6,v-4),fill=GOLD,outline=EDGE)
        if seat:
            for a in (-17,13):
                d.rectangle((u+a,v+6,u+a+4,v+14),fill=POST,outline=EDGE)
            d.rectangle((u-22,v-5,u+22,v+10),fill=POST,outline=EDGE)
            d.rectangle((u-20,v-4,u+20,v+1),fill=SILL,outline=EDGE)
            d.rectangle((u-21,v+4,u+21,v+8),fill="#dea55e",outline=EDGE)
            d.line((u-20,v+5,u+20,v+5),fill=IVORY)
        hip(im,u-40,v-48,u+39,v-23,ROOFS["teal"])
        for a in (-30,-22,22,30):
            for i in range((abs(a)-10)//4):
                px=u+a+i%2*3;py=v-24+i*3
                d.ellipse((px-4,py-3,px+3,py+3),fill="#619544",outline="#3d634c")
                d.ellipse((px-2,py-1,px+1,py+2),fill=GOLD)
        for dx in (-11,0,11):
            d.line((u+dx,v-24,u+dx,v-17),fill=EDGE)
            d.ellipse((u+dx-3,v-20,u+dx+3,v-13),fill="#ef8d4f",outline=POST)
            d.line((u+dx-2,v-16,u+dx+2,v-16),fill=IVORY)
    p.feature(shelter)


def caravan(p,x,y):
    """Small wheeled kitchen, bright canvas, an outward facing serving window."""
    lot=(x-2,y-2,x+2,y)
    p.hard.update(cells(*lot))
    p.cover.update(cells(*lot))
    p.shadows.append(lot)
    def paint(im):
        u=x*16+8;v=16*y+15
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((u-39,v-44,u+38,v-6),7,fill="#c87040",outline=EDGE,width=2)
        d.rounded_rectangle((u-37,v-42,u+36,v-13),6,fill="#f2cc64",outline=POST)
        d.line((u-32,v-41,u+30,v-41),fill=IVORY,width=2)
        for a in (-26,24):
            d.ellipse((u+a-7,v-14,u+a+7,v),fill="#505065",outline=EDGE)
            d.ellipse((u+a-4,v-11,u+a+4,v-3),fill="#bbc4bc",outline=EDGE)
            d.point((u+a,v-7),fill=POST)
        window(im,u-30,v-31,30,14,True,False)
        window(im,u+12,v-30,17,12)
        d.rectangle((u-32,v-19,u+2,v-16),fill=IVORY,outline=EDGE)
        for i in range(8):
            a=u-35+i*5
            d.rectangle((a,v-37,a+5,v-32),fill="#d55646" if i%2 else IVORY,outline=POST)
        for dx in (-25,-20,-15):
            d.rectangle((u+dx,v-23,u+dx+3,v-19),fill="#fff3b8",outline=POST)
    p.feature(paint)


def sunflowers(p,*clusters):
    # The yellow flowers break up a green habitat. The blades themselves
    # are never hidden: small blooms are at their edges, large ones on turf.
    for x,y,r,t in clusters:
        p.field("green",(x-r+1,y-t+1,x+r-1,y+t-1))
        for n in range(-r,r+1):
            h=round((1-(n/r)**2)**.5*t)
            for sign in (-1,1):
                b=y+h*sign
                p.bed("golden",(x+n,b-1,x+n,b+int(n%3!=0)))
    def blooms(im):
        d=ImageDraw.Draw(im)
        def flower(u,v,z):
            d.line((u,v,u,v+3),fill="#43733c")
            d.line((u-2,v+1,u-1,v+3),fill="#589345")
            d.line((u-1,v+2,u+1,v+2),fill="#ab7131")
            d.line((u,v-2,u,v+1),fill="#fff3a6",width=2)
            d.line((u-2,v,u+2,v),fill="#ffe167",width=2)
            d.rectangle((u,v,u+1,v+1),fill="#ed9349" if z else "#e29c28")
            d.point((u-1,v-1),fill="#fffbd7")
        for x,y in sorted(set(p.habitat)|set(p.accents)):
            s=speckle(x,y,p.salt)
            if (x,y) in p.habitat:
                if s%3:flower(x*16+4+s%9,y*16+5+(s//11)%5,s%2)
            else:
                for a,b in ((4,5),(11,10),(5,12)):flower(x*16+a,y*16+b+s%3-1,s%3)
    p.feature(blooms)


@island("meadow",base="bank",path="trail")
def entry(p):
    p.oval("fern",(1,1,28,21))
    p.oval("lawn",(0,4,30,18))
    p.box("lawn",(25,8,30,14),(0,7,9,15))
    p.exit("3",(30,11))
    p.exit("melemele_meadow",(0,11))
    p.lane(3,(0,11),(7,11),(12,9),(18,9),(23,11),(30,11))
    p.lane(2,(8,11),(11,15),(17,15),(20,13),(21,11))
    p.lane(2,(15,9),(15,11))
    p.oval("lawn",(13,7,17,11))
    p.lane(3,(9,10),(12,12),(18,12),(21,10))
    p.square("teak",(12,7,18,11))
    p.arch(15,8,"festival_gate")
    p.prop("bench",(8,8))
    flowerbox(p,13,13,5,"#f6c744")
    p.lane(2,(15,8),(15,6),k="teak")
    p.rail("white",(12,7),(13,7))
    p.rail("white",(17,7),(18,7))
    p.rail("white",(13,5),(17,5))
    p.verge("lawn",(10,12,11,13),(18,14,19,15),(15,14,17,14))
    p.bed("golden",(10,12,11,13),(18,14,19,15),(15,14,17,14))
    p.prop("tree",(23,16),(18,5),(11,6))
    p.grove("tree",(1,1,8,5),(22,3,29,6),(0,16,7,20),(14,18,24,22))
    p.rail("white",(2,9),(7,9))
    p.rail("white",(24,13),(29,13))
    p.notice(19,12,"西边通往花园，想去３号道路请向东走。高草里的金花开了，里面常有小家伙藏着。")
    p.roster((12,10),side=[(12,13),(21,7)])
    sunflowers(p,(6,14,4,2),(15,5,5,2),(26,8,3,2),(24,16,4,2))


@island("melemele_meadow",base="bank",path="trail")
def meadow(p):
    p.oval("fern",(4,2,57,61),(1,11,43,38),(30,19,60,41))
    p.oval("lawn",(5,14,46,44),(16,8,52,40),(18,29,48,54))
    p.shape("water",(0,41),(10,38),(23,42),(31,39),(40,41),(53,37),(61,44),(61,51),
            (42,52),(30,47),(18,50),(6,47),(0,52))
    p.oval("lawn",(18,44,44,55))
    p.oval("bank",(7,49,21,59),(47,44,61,57),(5,4,20,15),(43,11,54,19))
    p.exit("meadow",(61,31))
    p.exit("seaward_cave",(0,27))
    p.lane(3,(0,27),(12,27),(18,23),(24,23),(26,28),(35,31),(42,30),(46,26),(52,26),(57,31),(61,31))
    p.lane(2,(19,23),(18,18),(23,14),(28,14),(34,12),(40,16),(40,22),(46,26))
    p.lane(2,(12,27),(12,32),(16,36),(23,36),(27,33),(27,28))
    p.lane(2,(35,31),(33,36),(28,37),(23,36))
    p.lane(2,(39,31),(39,36),(45,36),(51,34),(52,26))
    p.lane(2,(32,36),(32,42),(32,50),(28,53),(23,51))
    p.square("teak",(29,47,35,51))
    p.square("teak",(24,19,28,23))
    crossing(p,32,38,46,True,"white","plank")
    p.grove("tree",(33,8,37,12),(53,24,57,28),(10,29,12,33))
    p.verge("lawn",(26,30,28,31),(31,33,33,34),(38,29,39,30))
    p.bed("golden",(26,30,28,31),(31,33,33,34),(38,29,39,30))
    gazebo(p,26,20)
    gazebo(p,38,49)
    p.lane(2,(32,51),(38,51))
    p.rail("white",(8,24),(13,24))
    p.rail("white",(53,34),(58,34))
    p.rail("white",(16,38),(23,38))
    p.rail("white",(39,38),(47,38))
    p.rail("white",(35,46),(35,49))
    p.grove("tree",(2,4,13,14),(21,3,36,7),(39,1,51,7),(51,11,58,23),
           (3,32,8,37),(13,48,20,58),(42,50,52,61),(27,58,36,64))
    p.prop("tree",(21,10),(11,16),(54,22),(10,35),(21,50),(41,52),(45,22))
    p.prop("berry",(16,16),(36,17),(43,34),(51,22),(21,32),(26,54))
    p.prop("bench",(19,26),(36,33),(38,15),(28,49),(8,25))
    p.palms((14,39),(29,40),(47,39),(38,46),(23,47),(53,37))
    wetland(p,(10,42),(19,44),(26,43),(39,42),(51,44),(46,49))
    p.notice(14,29,"美乐美乐花园　顺着黄土路穿过西面的树篱去通海洞穴。南边的木桥通往赏花亭。")
    p.notice(30,36,"过桥去南亭，花蜜最香的是北边向阳那一片。")
    p.visitor(28,51,"观鸟人","aroma_lady","起风了！从南亭往北看，金黄色的花像海浪一样。","up")
    p.roster((50,27),guests=[(27,29)],side=[(34,25)])
    p.stage(a_nebby_meadow="story left",a_get_nebby="guest1 left")
    sunflowers(p,(8,19,6,5),(15,29,4,4),(20,29,4,5),(25,16,4,3),(31,21,5,7),
               (36,24,5,4),(42,23,4,5),(47,30,4,4),(24,39,5,2),(36,39,5,2),
               (26,48,4,3),(38,51,5,4),(32,55,6,2),(48,22,4,2))


@island("pikachu_valley",base="fern",path="trail")
def camp(p):
    p.shape("bank",(0,0),(30,0),(30,14),(25,10),(22,5),(10,6),(6,8),(0,9))
    p.oval("lawn",(1,5,29,19))
    p.oval("dust",(8,6,15,10))
    p.exit("4",(0,11))
    p.lane(3,(0,11),(10,11),(15,11),(22,14),(22,17))
    p.lane(2,(6,11),(8,16),(12,17),(18,17),(22,16),(25,13),(23,9),(15,9),(15,11))
    p.verge("lawn",(8,13,10,14),(17,14,20,15),(22,11,23,12))
    p.bed("golden",(8,13,10,14),(17,14,20,15),(22,11,23,12))
    caravan(p,12,8)
    p.object("tea",(18,9))
    p.prop("bench",(11,14),(24,17))
    p.prop("crate",(9,8),(21,9))
    p.prop("berry",(7,14),(20,18),(26,11))
    p.grove("tree",(1,2,7,7),(22,3,29,7),(26,15,29,21),(3,18,14,21))
    p.rail("fence",(1,9),(6,9))
    p.rail("fence",(13,19),(19,19))
    p.notice(6,9,"山谷营地　沿着果树绕一小圈就能回到拖车。西边出口通往４号道路。")
    p.visitor(18,10,"野餐客","woman","每到下午，就会有一队小脚印从果树旁经过。","left")
    p.visitor(13,9,"露营客","schoolkid","太阳升起来，黄色的花和来晒太阳的伙伴都在闪闪发亮。","right")
    p.roster((17,12),side=[(16,14)])
    sunflowers(p,(5,15,3,2),(10,17,3,2),(19,14,2,2),(25,14,3,2),(15,7,3,2))



@island("berry_fields",base="fern",path="trail")
def orchard(p):
    p.shape("bank",(0,0),(72,0),(72,18),(60,9),(42,6),(30,11),(11,12),(0,19))
    p.oval("water",(-4,16,13,31),(2,35,13,55),(46,45,78,64),(57,13,75,26))
    p.river("water",3,(6,6),(9,21),(8,39),(5,60))
    p.river("water",3,(67,23),(65,36),(69,43),(63,52))
    p.river("water",2,(7,50),(18,55),(31,54),(40,57),(52,56))
    p.oval("moss",(19,13,43,33),(43,23,60,41),(12,34,32,51))
    p.oval("lawn",(33,21,47,37),(20,37,34,49))
    p.oval("dust",(27,27,35,34),(50,15,59,22))
    p.exit("2",(35,61))
    p.lane(3,(35,61),(35,39),(35,31),(39,26),(46,26),(54,29))
    p.lane(2,(18,40),(25,40),(35,38),(46,39),(55,37),(58,32),(58,21))
    p.lane(2,(31,38),(31,34),(17,34),(17,38),(21,45),(29,48),(35,48))
    p.lane(2,(18,33),(16,24),(21,18),(34,18),(39,21),(39,26))
    p.lane(2,(16,30),(13,29),(13,23),(18,21))
    p.lane(2,(29,34),(29,31),(28,28),(28,21),(31,18))
    p.lane(2,(28,33),(35,33),(42,33),(47,39),(47,42),(39,48),(35,48))
    p.lane(2,(43,34),(48,33),(54,33),(55,26),(54,21),(45,21),(45,26))
    p.lane(2,(55,26),(51,26),(51,24))
    p.lane(2,(17,34),(11,34),(4,34),(4,30))
    p.square("plank",(2,29,5,35))
    crossing(p,7,34,15)
    crossing(p,35,51,59,True,"fence","plank")
    p.square("teak",(30,29,34,32))
    p.square("plank",(55,26,59,29))
    p.plaza("trail",(34,36,38,39))
    p.verge("meadow",(32,35,33,36),(32,40,33,41),(37,39,40,40),
            (36,31,37,32),(40,27,43,28),(49,27,51,27))
    p.bed("mix",(32,35,33,36),(32,40,33,41),(37,39,40,40),(36,31,37,32))
    p.rail("fence",(40,27),(43,27))
    p.prop("berry",(40,39),(48,41))
    p.plaza("trail",(23,38,26,40))
    p.visitor(40,36,"果园学徒","breeder","果穗太沉时要先把枝条托起来，免得一整枝压在路上。","right")
    farm_shed(p,31,28)
    farm_shed(p,53,19)
    p.object("windmill",(15,30),(44,18))
    p.object("barrel",(56,20),(32,31))
    p.prop("canvas",(25,36))
    p.square("trail",(24,37,27,39))
    p.visitor(25,37,"果园阿姨","woman","今天的收成都在这里了。")
    p.npcs[-1].update(shop=True,stallholder=True,counter_goods=[
         dict(name=nm,price=80,category="berry",berry=b) for nm,b in (("橙橙果","oran"),("桃桃果","pecha"),("樱子果","cheri"))])
    p.points((25,38),(39,34))
    p.visitor(51,20,"送果工","man","先拣出明天要送到好奥乐市的果子，剩下的就在西南边的棚下卖。","left")
    p.roster((37,37),side=[(30,31),(54,22)])
    for x,y,n in ((24,23,1),(24,27,1),(24,31,1),(20,23,1),(20,27,1),(20,31,1),(23,16,7),(35,12,5),(39,31,5),
                  (47,24,1),(47,36,3),(22,44,3),(25,47,3),(38,42,3),(29,37,1),(18,37,2),(43,40,1),(19,50,4),(44,46,3),(55,17,2)):
        p.prop("berry",*((x+3*i,y) for i in range(n)))
    vegetable_rows(p,(30,22,32,23),(13,37,15,40),(54,40,59,42),(20,14,26,15),(30,43,32,45))
    p.prop("crate",(29,29),(28,38),(19,40),(53,21),(58,23),(45,37),(43,28),(28,49))
    p.prop("bench",(31,37),(42,36),(38,50),(57,28),(14,34))
    p.prop("hay",(35,27),(29,20),(55,23),(17,43))
    p.grove("tree",(3,5,12,15),(14,5,21,11),(27,4,36,11),(44,7,55,13),
        (59,3,68,12),(2,52,14,61),(18,57,30,61),(50,56,57,61),(62,27,69,33),
        (14,49,19,52),(47,46,53,49),(41,11,44,14),(39,19,42,22))
    p.palms((11,32),(14,22),(15,46),(23,51),(39,53),(60,38),(61,28),(59,18))
    wetland(p,(8,20),(10,39),(5,44),(21,55),(41,57),(57,48),(62,20))
    for pts in [[(18,21),(18,29)],[(29,14),(38,14)],[(38,23),(32,23)],[(46,19),(49,19)],
        [(37,29),(44,29)],[(45,31),(45,35)],[(15,44),(15,47)],[(18,46),(18,48),(22,48)],
        [(37,50),(44,50)],[(33,49),(28,49)],[(60,26),(60,34)],[(58,44),(62,44)]]:p.rail("fence",*pts)
    p.bed("iris",(35,27,37,28),(26,37,29,38),(14,45,16,48),(23,49,26,50),(16,18,17,21))
    p.bed("mix",(40,26,43,27),(56,33,57,36),(37,51,40,52),(30,50,32,52),(44,24,47,25))
    p.notice(33,43,"树果园　向北是果树和仓棚，西边找阿姨买果子。南边过桥回２号道路。")
    p.notice(42,35,"树果成熟后才会掉下来。低枝旁留出一条路，收果时就不会踩到它们。")
