"""From the red cattle trail to the nursery pasture.

The two open-sided pens are behind real fencing. Visitors ring the gate
from the lane, while the service desk is just inside the nursery entrance.
"""
from PIL import ImageDraw
from .island import island
from .plan import cells
from .details import crossing,farm_shed,vegetable_rows,wetland
from .pastoral import nursery
from .habitation import wood,INK,GOLD,PALE,WOOD
from .centers import monitor


def house(im,cx,h):
    barn=nursery()
    im.alpha_composite(barn,(cx-barn.width//2,h-barn.height))


def corral(p,x,y,w,h,stock,handle):
    # The low south rail carries a brass ring. The walking path outside
    # must stay clear at each station, including when a side quest starts.
    end=x+w-1
    bottom=y+h-1
    p.rail("fence",(x,y),(end,y),(end,bottom),(x,bottom),(x,y))
    p.oval("dust",(x+1,bottom-4,end-1,bottom-1))
    inner=cells(x+1,y+1,end-1,bottom-1)
    p.hard.update(inner)
    p.cover.update(inner)
    if stock:
        p.data.setdefault("ranch_pens",[]).append(dict(bounds=[x+1,y+1,end-1,bottom-1],at=[handle,bottom],stock=stock))
    else:
        p.data["ranch_pens"]=[dict(bounds=[x+1,y+1,end-1,bottom-1],at=[handle,bottom],stock=[])]
    p.points((handle,bottom+1))
    p.hard.add((handle,bottom))
    p.notice(handle,bottom,"栅门旁挂着一枚铜铃。")
    p.objects[-1].update(reading=True,pen_bell=True)
    def draw(im):
        d=ImageDraw.Draw(im)
        # The inside is occupied by live companions, including those
        # left by the player. Straw is flush and the trough hugs the rail.
        from .tiles import speckle
        for i,j in sorted(inner):
            n=speckle(i,j,p.salt)
            if n%3==0:continue
            a=i*16+6+n%5;b=j*16+5+(n//7)%6
            for k in range(3):
                d.line((a-4+k*3,b+2,a+k*2,b-3+k),fill="#aa8847",width=2)
                d.line((a-4+k*3,b+1,a+k*2,b-4+k),fill="#f0ce78")
        a=x*16+22;b=y*16+11
        wood(d,a,b,a+42,b+12)
        d.rectangle((a+2,b+2,a+40,b+8),fill="#52899d",outline=INK)
        d.line((a+8,b+4,a+18,b+4),fill="#aeefe6")
        d.line((a+28,b+6,a+34,b+6),fill="#aeefe6")
        u=handle*16;v=bottom*16
        wood(d,u,v+3,u+15,v+13)
        d.rectangle((u+5,v+1,u+10,v+6),GOLD,INK)
        d.polygon([(u+2,v+10),(u+4,v+3),(u+11,v+3),(u+13,v+10)],fill=GOLD,outline=INK)
        d.line((u+6,v+4,u+5,v+7),fill=PALE)
        d.rectangle((u+5,v+10,u+10,v+12),GOLD,INK)
    p.feature(draw)


@island("paniola_ranch",base="fern",path="trail",rim="fence")
def ranch(p):
    p.data["ranch_pens"]=[]
    p.oval("moss",(3,63,36,82),(34,53,50,59),(18,19,33,39),(71,44,83,54),(59,6,71,20),(57,63,79,74))
    p.oval("dust",(14,50,21,56),(75,70,81,77),(17,22,25,29),(34,16,44,22),(58,12,64,17))
    p.shape("bank",(0,0),(41,0),(38,7),(32,12),(21,13),(16,18),(12,18),(0,25))
    p.shape("bank",(61,0),(90,0),(90,15),(82,8),(72,6),(66,7))
    p.shape("bank",(0,75),(11,75),(21,79),(39,81),(51,86),(57,88),(0,88))
    p.oval("water",(-6,24,21,50),(17,39,29,51),(73,6,95,23),(75,26,85,39),(7,61,23,73))
    p.river("water",4,(17,45),(34,46),(45,42),(56,42),(61,40),(65,33),(72,31),(79,32),(80,13))
    p.river("water",3,(14,67),(8,75),(0,76))
    p.exit("paniola",(0,58))
    p.exit("5",(55,0))
    p.exit("6",(73,88))
    p.lane(3,(0,58),(18,58),(24,62),(34,62),(40,65),(51,65),(56,61),(67,61),(73,66),(73,88))
    p.lane(3,(56,62),(56,32),(51,28),(51,15),(55,10),(55,0))
    p.lane(3,(59,61),(61,64),(67,64),(69,62))
    p.lane(3,(64,61),(69,56),(72,56),(72,50))
    p.lane(2,(6,58),(14,51),(22,54),(32,54),(40,50),(46,51),(52,55),(56,55))
    p.lane(2,(18,58),(25,58),(29,54),(33,54),(33,40),(38,35),(46,34),(51,28))
    p.lane(2,(33,39),(26,35),(26,26),(35,22),(44,22),(51,18))
    p.lane(2,(51,24),(62,24),(66,20),(66,14),(61,10),(55,10))
    p.lane(2,(56,33),(64,30),(62,24))
    p.lane(2,(31,62),(31,71),(40,74),(48,74),(56,69),(61,61))
    p.lane(2,(55,69),(60,76),(69,76),(73,72),(80,69),(82,61),(79,56),(72,56))
    p.lane(2,(56,51),(62,49),(68,49),(69,56))
    p.lane(2,(82,61),(82,47),(74,42),(69,42),(63,47),(62,49))
    p.lane(2,(73,79),(82,77),(82,68))
    p.plaza("trail",(54,59,59,63),(29,52,34,56),(48,19,54,23))
    p.verge("meadow",(58,57,61,59),(60,62,63,63),(67,62,69,63),(69,58,72,60),(37,50,39,52))
    p.bed("mix",(58,57,59,59),(71,58,72,60),(37,50,39,52))
    p.rail("fence",(60,58),(62,58))
    p.rail("fence",(70,60),(72,60))
    p.prop("hay",(61,59),(71,59),(42,49))
    p.grove("tree",(37,72,41,77),(39,46,43,49),(74,55,78,58))
    p.square("teak",(68,50,76,52))
    p.venue("nursery",72,50,3,6,house)
    crossing(p,56,38,46,True,"fence","plank")
    crossing(p,33,42,50,True)
    farm_shed(p,22,27)
    farm_shed(p,39,21)
    farm_shed(p,60,16)
    farm_shed(p,19,54)
    farm_shed(p,78,76)
    corral(p,35,58,13,6,[241,241],41)
    corral(p,37,24,11,8,[128],42)
    corral(p,61,66,9,6,[749],66)
    p.object("windmill",(28,22),(61,46),(25,71),(71,15))
    p.object("trough",(15,56),(26,66),(45,68),(52,47),(31,30),(47,15),(62,21),(76,73))
    for rect in [(6,15,15,23),(3,48,9,54),(2,62,7,68),(24,75,29,78),
                 (48,76,57,84),(58,80,68,88),(78,80,90,88),(86,52,90,72),
                 (83,38,90,44),(68,36,73,40),(72,20,76,26),(64,2,74,8),
                 (39,3,49,13),(21,10,29,15),(34,8,37,15),(18,30,23,37),(35,36,43,40),
                 (45,53,47,55),(63,52,66,55),(21,50,25,51)]:
        p.grove("tree",rect)
    vegetable_rows(p,(28,27,32,29),(28,32,32,33),(57,17,61,18),(79,50,80,53),
        (45,77,49,78),(77,63,79,66),(36,67,40,68))
    p.rail("fence",(4,60),(14,60))
    p.rail("fence",(14,49),(18,49))
    p.rail("fence",(34,16),(43,16))
    p.rail("fence",(49,10),(49,16))
    p.rail("fence",(46,33),(51,33))
    p.rail("fence",(58,32),(58,36))
    p.rail("white",(68,53),(70,53))
    p.rail("white",(74,53),(77,53))
    p.rail("fence",(75,78),(75,85))
    p.rail("fence",(51,71),(54,74))
    p.rail("fence",(20,64),(24,64),(24,68))
    p.rail("fence",(76,58),(79,58))
    p.field("green",(28,35,36,41),(44,35,52,41),(25,50,31,57),(47,45,53,51),
            (57,10,65,15),(66,24,73,32),(73,40,84,47),(65,52,70,59),(78,55,85,64))
    p.field("dry",(23,72,32,78),(35,69,43,74),(48,66,55,72),(55,72,61,78),
            (64,74,72,82),(76,70,84,75),(52,16,58,23),(46,25,52,30))
    p.prop("hay",(33,14),(73,42),(59,8),(23,34),(51,52),(24,18),(38,57),(21,56),(30,59),(28,69),(46,71),(54,68),(50,55),(25,24),(33,25),(45,20),
            (46,39),(67,22),(66,59),(75,62),(76,75),(79,48),(64,48),(65,11),(72,77))
    p.prop("berry",(17,52),(27,35),(33,20),(59,24),(69,18),(49,33),(79,43),(78,79),(47,77))
    p.prop("crate",(17,54),(60,20),(28,24),(40,19),(77,68),(25,63),(50,73),(77,52))
    p.prop("bench",(58,54),(60,35),(17,60),(69,51),(46,23),(25,39))
    p.prop("streetlamp",(68,50),(76,50))
    p.palms((9,50),(12,52),(20,37),(18,52),(70,28),(72,24),(70,39),(86,33),(29,43))
    wetland(p,(12,39),(18,43),(23,47),(14,65),(17,69),(73,33),(81,29),(80,18))
    p.bed("mix",(21,51,24,53),(15,61,19,62),(50,49,53,50),(59,51,60,54),
            (34,20,35,22),(53,6,54,9),(65,18,68,19),(77,49,77,51),(69,54,70,54))
    p.bed("iris",(49,37,52,38),(58,36,61,37),(69,43,72,43),(77,40,80,41),(20,37,23,39),(37,19,39,20))
    p.bed("rose",(34,64,37,65),(47,63,49,64),(67,72,69,73),(36,32,39,33))
    p.notice(10,56,"欧哈纳牧场　顺着黄土路往东走，看到北边的双木桥就快到寄放屋了。")
    p.notice(53,60,"北过木桥到５号道路，往东南走６号道路。东北角的绿顶房子通向寄放屋。")
    p.notice(52,24,"顺着北坡去５号道路。牛棚在西边，走西桥也能回到镇上。")
    p.notice(75,81,"往南是６号道路。北面的奶牛围栏边有一只铜铃。")
    p.visitor(22,56,"赶牛人","man","有些孩子整天往围栏边跑，就是想听那声铃响。","right")
    p.visitor(61,19,"挤奶工","woman","一早挤好的奶，已经送去欧哈纳镇的餐厅了。","left")
    p.stations({122:(49,71,"left"),123:(74,64,"left"),124:(75,42,"left"),125:(32,59,"right")})
    p.roster((52,62),guests=[(51,60),(60,64)],side=[(26,56),(76,55),(74,52)])
    p.stage(a_stoutland="story right",a_recon_ranch="guest1 right,guest2 left")



def porch(p,x,y):
    # y is the customer-facing edge. Keep an open passage behind the attendant.
    p.square("teak",(x-5,y-5,x+5,y+2))
    p.hard.update(cells(x-4,y-5,x+4,y-2))
    p.cover.update(cells(x-4,y-5,x+4,y-2))
    p.hard.update(cells(x-2,y,x+2,y))
    p.hard.update(((x-4,y),(x+4,y)))
    p.data["service_counters"]=[[c,y] for c in range(x-2,x+3)]
    p.visitor(x,y-1,"寄放屋店员","woman","想把伙伴留在牧场吗？")
    p.npcs[-1].update(regional_nursery=True)
    p.points((x,y+1),(x+4,y+1))
    p.objects=[o for o in p.objects if not o.get("native_fixture")]
    p.objects.append(dict(kind="pc",at=[x+4,y],native_fixture=True))
    p.notice(x-4,y,"寄放屋　寄放时每只收取５００元，领回免费。寄放期间等级不变。走到北面的铜铃旁，可以看望寄放的伙伴。")
    p.objects[-1].update(reading=True)
    def draw(im):
        d=ImageDraw.Draw(im)
        from .bungalows import hip,ROOFS,window
        from .clinics import bank
        from .shops import BAMBOO
        l=(x-4)*16;v=y*16;r=(x+5)*16-1
        wood(d,l,v-54,r,v-18)
        for a in (l+15,r-40):window(im,a,v-41,24,20,True,True)
        hip(im,l-3,v-76,r+3,v-46,ROOFS["moss"])
        for z in (l+2,r-9):
            wood(d,z,v-44,z+7,v-1)
            d.rectangle((z-1,v-6,z+8,v-1),fill=WOOD,outline=INK)
        u=x*16+8
        d.ellipse((u-10,v-67,u+10,v-44),fill="#eabb68",outline=INK)
        d.ellipse((u-7,v-64,u+7,v-47),fill=PALE,outline=WOOD)
        for a,b in ((-2,-56),(2,-51),(5,-58)):
            d.ellipse((u+a-2,v+b-2,u+a+1,v+b+1),fill="#63ad74")
        bank(d,x-2,x+2,y,BAMBOO,screens=(x+2,))
        monitor(d,x+4,y)
        d.rectangle((l+1,v-4,l+14,v+12),fill=WOOD,outline=INK)
        d.rectangle((l+3,v-2,l+12,v+8),fill=PALE)
        for b in (v,v+3,v+5):d.line((l+5,b,l+10,b),fill=WOOD)
    p.feature(draw)


@island("nursery",base="fern",path="trail",rim="hedge")
def yard(p):
    p.oval("moss",(13,23,49,40),(31,44,49,58),(9,11,26,28))
    p.shape("bank",(0,0),(39,0),(34,7),(24,9),(0,18))
    p.shape("bank",(52,48),(60,38),(60,62),(43,62))
    p.oval("water",(-3,29,12,55),(8,44,25,55),(46,-4,62,12))
    p.river("water",3,(52,0),(53,18),(48,26),(49,44),(42,48),(32,48),(18,49))
    p.exit("paniola_ranch",(30,62))
    p.lane(3,(30,62),(30,39))
    p.lane(3,(15,41),(42,41))
    p.lane(3,(25,37),(25,41))
    p.lane(2,(15,41),(15,31),(20,29),(41,29),(45,33),(45,38),(42,41))
    p.lane(2,(21,41),(21,33),(26,29),(24,23),(26,14),(33,11),(40,14),(45,19),(45,33))
    p.lane(2,(18,30),(16,23),(16,16),(24,14),(26,14))
    p.lane(2,(16,37),(20,37),(25,37))
    p.lane(2,(30,53),(21,57),(14,57),(8,54))
    p.lane(2,(30,53),(38,53),(43,56),(49,54))
    p.plaza("trail",(28,39,32,43),(28,51,32,54),(40,38,45,41))
    p.verge("meadow",(20,38,21,39),(33,40,35,41),(40,39,42,40),(23,42,26,43))
    p.bed("mix",(20,38,21,39),(33,40,35,41),(23,42,26,43))
    crossing(p,30,45,51,True,"white","plank")
    porch(p,30,37)
    corral(p,28,18,14,10,[],34)
    farm_shed(p,20,22)
    farm_shed(p,42,12)
    farm_shed(p,45,52)
    p.object("windmill",(11,27),(40,36),(35,15))
    p.object("trough",(27,26),(39,32),(19,18),(36,44),(38,51))
    p.prop("hay",(19,24),(11,24),(13,34),(29,16),(41,16),(43,31),(42,39),(36,52),(46,56))
    p.prop("crate",(24,40),(42,53),(21,13),(37,36),(18,20))
    p.prop("streetlamp",(24,38),(36,38),(27,55),(33,55))
    p.prop("bench",(23,43),(41,43),(21,31),(38,30),(28,11),(17,59),(41,54))
    p.palms((11,37),(16,45),(22,46),(43,43),(45,25),(50,16),(9,55),(15,53))
    wetland(p,(6,36),(9,47),(20,50),(50,7),(51,20),(49,37),(24,49))
    p.prop("berry",(16,10),(19,27),(10,20),(39,14),(43,24),(54,32),(45,46),(37,57))
    for a in [(2,7,12,19),(16,4,24,10),(26,3,33,8),(38,1,45,7),
              (45,8,50,13),(53,16,60,30),(51,32,60,43),(47,44,54,49),(41,58,52,61),
              (4,56,10,61),(19,59,25,62),(3,22,8,29),(16,33,18,35),(23,43,27,46)]:
        p.grove("tree",a)
    vegetable_rows(p,(8,15,12,16),(8,18,12,19),(19,34,20,35),(35,54,37,55),(39,38,40,39))
    for pts in [[(10,28),(14,28)],[(13,12),(13,20)],[(23,17),(23,21)],[(31,10),(37,10)],
                [(47,17),(47,24)],[(46,30),(46,35)],[(34,42),(37,42)],
                [(26,56),(26,60)],[(34,56),(34,60)],[(14,44),(21,44)]]:p.rail("fence",*pts)
    p.bed("mix",(14,24,15,27),(23,24,24,28),(19,39,20,40),(25,43,28,44),(38,44,43,45),
            (25,54,26,55),(32,57,33,60),(27,57,28,60),(37,16,39,17))
    p.bed("rose",(28,28,31,28),(37,28,40,28),(26,40,27,40),(33,40,34,40),(15,12,19,13))
    p.visitor(43,27,"放牧人","ranger","你寄放的伙伴就在围栏里。去摇摇黄铜铃，它们会认出你的。","left")
    p.visitor(23,31,"散步的女孩","lass","我喜欢绕着棚子走到水边，再顺着栅栏回到北边的小径。","right")
    p.notice(32,53,"北过白木桥就是寄放处。左侧的牌子上有价目，右边是电脑。南门出去回欧哈纳牧场。")
    p.roster((38,41))
