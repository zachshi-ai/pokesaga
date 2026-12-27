"""Akala: cinder switchbacks, the ceremonial ring and the two mine portals."""
from math import sin,cos,tau
from PIL import Image,ImageDraw
from .island import island
from .details import stairs,railtrack
from .ravines import effect
from .grottos import chamber,tunnel
from .plan import cells
from .tiles import speckle


def fume_frame(t):
    """Fumarole rising from a warm vent. All twelve frames pin to the same lip."""
    im=Image.new("RGBA",(48,56))
    d=ImageDraw.Draw(im)
    for r,c in [(21,"#492f39"),(18,"#633e40"),(15,"#b96541"),(12,"#e68546"),(9,"#86323a")]:
        d.ellipse((24-r,44-r//3,24+r,44+r//3),fill=c)
    for x,y,r in ((4,43,3),(8,47,4),(15,50,3),(41,47,4),(35,50,2),(39,39,3),(13,40,3)):
        d.polygon((x-r,y,x-2,y-r,x+2,y-r,x+r,y+2,x,y+r),fill="#744443",outline="#392d39")
        d.line((x-2,y-r+1,x+1,y-r+1),fill="#c47652")
    for i in range(4):
        f=(t+i*5)%12
        x=15+6*i+round(sin(.7*f))
        d.line((x,44,x,44-f//3),fill="#ffca61")
    for n in range(3):
        f=(t+4*n)%12
        y=42-f*3
        x=24+round(f*sin(.4*f)/2)
        r=3+f//2
        for a,b,dark in ((2,1,True),(-2,-1,False)):
            rgb=(221,162,146) if dark else (255,234,195)
            d.ellipse((x+a-r,y+b-r,x+a+r,y+b+r),fill=rgb+((12-f)*15,))
    return im


def fumaroles(p,*holes):
    frames=[f"res://assets/street_layers/nature/fume_{t}.png" for t in range(12)]
    for key,t in zip(frames,range(12)):p.sheets[key]=fume_frame(t)
    for x,y in holes:
        p.hard.update(cells(x-1,y,x+1,y))
        p.cover.update(cells(x-1,y-2,x+1,y))
        effect(p,frames,x,y,[24,56],speckle(x,y)%12)


@island("wela",base="crag",path="ash",rim="fence")
def caldera(p):
    p.strata="lava"
    p.exit("7",(90,34))
    p.exit("wela_den",(45,0))
    chamber(p,(79,35,10,9),(79,19,6,7),(63,33,9,5),(63,47,6,9),(48,51,14,7),
            (40,37,12,6),(27,55,7,9),(34,67,7,6),(15,33,8,12),(22,20,10,5),
            (32,26,6,6),(49,20,11,7),(58,16,7,6),(46,8,6,5),floor="marl",colour="cave",border=2)
    p.oval("moss",(64,25,89,43),(70,13,84,31),(20,55,43,76),(4,23,18,43))
    p.oval("fern",(72,28,85,40),(21,57,30,68),(7,24,15,37))
    p.oval("crag",(68,39,77,49),(53,33,58,46),(41,25,51,31),(16,37,24,50),
           (28,39,35,47),(19,23,24,27),(49,5,55,11),(25,61,29,65))
    # Direct climb doubles back twice. The spur north of the gate and loop
    # around the lower cone let the player search the meadows without a fight.
    tunnel(p,(90,34),(79,34),(71,31),(64,31),(62,34),(62,47),(57,51),(43,51),
           (40,48),(40,38),(36,35),(30,35),(27,31),(27,25),(33,21),(45,21),
           (50,17),(50,14),(45,10),(45,0),bed="cave")
    p.lane(2,(79,34),(82,30),(82,24),(77,21),(78,17),(81,16))
    p.lane(2,(78,21),(73,24),(72,31))
    tunnel(p,(42,50),(34,51),(28,54),(28,59),(33,62),(34,70),width=2)
    p.lane(2,(33,62),(38,61),(40,55),(43,51))
    tunnel(p,(30,35),(23,35),(15,39),(11,36),(11,28),(14,22),(19,20),(27,25),width=2)
    p.lane(2,(11,26),(11,22),(16,20),(21,21))
    p.lane(2,(22,35),(17,32),(16,28),(13,27))
    p.lane(2,(50,17),(56,14),(61,15),(57,20),(51,22),(45,21))
    p.lane(2,(40,37),(34,38),(32,38))
    p.lane(2,(40,46),(38,46))
    p.plaza("ash",(74,31,83,37),(57,45,66,51),(35,33,44,39),(45,14,53,20))
    for x,y in ((62,39),(40,42),(27,29),(45,5)):stairs(p,x-1,y-1,x+1,y+1)
    stairs(p,37,20,39,22,across=True)
    p.rail("fence",(74,37),(79,37))
    p.rail("fence",(60,34),(60,37))
    p.rail("fence",(44,53),(52,53))
    p.rail("fence",(29,27),(29,31))
    p.rail("fence",(41,23),(44,23))
    p.rail("fence",(47,4),(47,8))
    p.grove("tree",(73,11,76,17),(84,22,89,30),(80,39,84,44),(65,26,71,29),
            (21,60,25,68),(27,68,31,72),(37,70,41,73),(6,27,9,34))
    p.prop("ore",(44,16),(62,17),(60,53),(40,34))
    p.prop("boulder",(46,16),(60,15),(60,50),(38,37))
    p.prop("stump",(75,30),(78,42),(26,57),(12,31))
    p.prop("boulder",(85,18),(77,25),(73,36),(68,29),(65,37),(60,44),(57,46),(55,55),
           (43,47),(34,55),(24,58),(36,66),(38,39),(44,37),(28,40),(24,32),(12,25),
           (18,31),(17,40),(25,20),(24,27),(33,18),(47,19),(50,23),(44,11),(49,5))
    p.prop("ore",(51,47),(24,54),(38,58),(19,36),(21,17),(32,26),(44,24),(54,17),(39,9))
    p.prop("cairn",(79,14),(58,35),(47,54),(28,65),(16,24),(34,23),(43,7))
    p.field("dry",(68,33,75,40),(73,18,80,31),(80,18,86,27),(79,36,88,42),(61,30,69,35),
           (22,55,34,62),(30,61,39,70),(36,53,42,62),(7,28,17,38),(13,21,18,30))
    p.bed("rose",(73,23,76,26),(81,37,85,40),(25,64,29,66),(37,63,39,67),(6,34,9,37))
    fumaroles(p,(66,43),(49,49),(29,57),(21,30),(36,30),(53,12))
    p.prop("bench",(79,31),(45,48),(31,24))
    p.notice(84,32,"维拉火山公园　沿西边的石阶绕到北坡。东边的草地通往观景台。")
    p.notice(37,49,"北面上山，南面是一片被火山灰埋过的草地。过了第二股白烟，就到了。")
    p.notice(47,11,"上方是试炼的舞台。下山时，顺着石堆走回东边的７号道路。")
    p.visitor(81,31,"公园看守","ranger","登上最北边的坡顶，就能看见两排火盆。离冒烟的裂缝远一点。","left")
    p.stations({174:(75,20,"right"),245:(64,48,"left"),246:(19,33,"down")})
    p.roster((52,19),side=[(82,23),(28,67)])
    p.stage(a_red="story left")


def arena(p,x,y):
    """A single inlaid stone floor. The dancers and the Totem use separate marks."""
    p.plaza("ash",(x-12,y-9,x+12,y+10))
    def marks(im):
        d=ImageDraw.Draw(im,"RGBA")
        u=x*16+8;v=y*16+8
        for r,a,c in [(153,6,"#7d4144"),(148,5,"#bb5d42"),(142,2,"#e2935e"),
                      (117,3,"#9e5343"),(113,2,"#d98454"),(64,4,"#aa5841"),(59,2,"#e99b63")]:
            for j in range(4):
                d.arc((u-r,v-r*3//4,u+r,v+r*3//4),10+j*90,80+j*90,fill=c,width=a)
        for j in range(16):
            if j%4==0:continue
            w=tau*j/16
            def at(phase,r):
                return round(u+r*cos(phase)),round(v+.75*r*sin(phase))
            d.polygon([at(w-.096,121),at(w,137),at(w+.096,121)],fill="#ae6348",outline="#8c4e46")
        for a,b in ((-64,32),(0,32),(64,32),(0,-48)):
            d.ellipse((u+a-19,v+b-9,u+a+19,v+b+9),fill=(202,125,74,105),outline="#93504a",width=2)
            d.arc((u+a-17,v+b-8,u+a+17,v+b+8),5,165,fill="#ebad6d",width=2)
        d.polygon([(u-24,v+4),(u-8,v-24),(u-4,v-14),(u+9,v-34),(u+25,v+4)],
                  outline="#93453e",fill="#c26243",width=2)
        d.polygon([(u-11,v),(u+7,v-18),(u+12,v)],fill="#ed994a")
    p.feature(marks)


@island("wela_den",base="crag",path="ash",rim="fence",spawn=(45,56))
def summit(p):
    p.strata="lava"
    p.exit("wela",(45,90))
    chamber(p,(45,80,6,7),(38,67,8,8),(48,58,8,6),(45,39,14,17),
            (27,40,5,9),(64,41,7,10),(44,24,13,5),(56,33,5,7),(36,55,5,5),
            floor="cave",colour="marl",border=2)
    p.oval("crag",(40,63,49,72),(29,35,34,43),(57,32,61,41),(35,26,41,30),(47,27,53,30))
    tunnel(p,(45,90),(45,77),(37,72),(37,65),(41,61),(45,61),(45,38),(45,27))
    p.lane(2,(45,76),(51,73),(53,63),(49,60),(45,60))
    tunnel(p,(45,55),(39,55),(27,45),(26,37),(30,31),(37,24),(46,24),(45,28),width=2)
    tunnel(p,(45,55),(54,52),(62,49),(66,43),(64,32),(55,25),(46,24),width=2)
    p.lane(3,(28,43),(39,43),(45,40),(55,43),(66,43))
    for y in [81,57,50,29]:stairs(p,44,y-1,46,y+1)
    arena(p,45,39)
    fumaroles(p,(48,78),(34,68),(53,66),(31,47),(42,22),(61,36),(57,47))
    p.prop("boulder",(42,81),(51,77),(33,64),(40,58),(46,65),(50,58),(35,49),(24,41),
           (30,36),(37,26),(47,22),(52,27),(57,33),(62,44),(64,48),(39,53),(49,54))
    p.prop("cairn",(35,55),(67,44),(33,23),(26,44))
    p.prop("ore",(42,75),(49,70),(36,60),(30,33),(39,25),(52,22),(65,40),(53,49))
    p.prop("cairn",(32,73),(48,62),(23,34),(57,26),(43,54))
    p.prop("bench",(30,41),(60,42),(49,56))
    p.rail("fence",(33,38),(33,41))
    p.rail("fence",(57,38),(57,41))
    p.rail("fence",(48,67),(48,72))
    p.rail("fence",(41,68),(41,71))
    p.object("braziers",(42,51),(48,51),(36,34),(54,34),(36,45),(54,45),(42,29),(48,29))
    p.notice(47,79,"循火盆直上山顶。卡奇站在舞台的南侧，霸主出现时会站在北侧的火纹上。")
    p.roster((43,45),side=[(45,36)])
    p.stage(a_dance="story down",a_fire="side1 down")


def workings(p,l,y,r):
    """The disused rail is safe to cross between the stationary ore carts."""
    p.square("ash",(l,y-1,r,y+1))
    railtrack(p,l,y,r)
    for x in (l+1,r-1):
        p.hard.update(cells(x-1,y,x+1,y))
        p.cover.update(cells(x-1,y-1,x+1,y))
    def carts(im):
        d=ImageDraw.Draw(im)
        for u in (l*16+24,r*16-8):
            v=y*16+9
            for dx in (-11,11):
                for rad,c in [(6,"#302735"),(4,"#676678"),(2,"#cfbec1")]:
                    d.ellipse((u+dx-rad,v-rad,u+dx+rad,v+rad),fill=c)
            d.polygon([(u-22,v-20),(u+22,v-20),(u+16,v-4),(u-16,v-4)],fill="#695c68",outline="#342f42")
            for i in (-16,-2,12):
                d.rectangle((u+i,v-16,u+i+3,v-5),fill="#878498")
                d.point((u+i+1,v-7),fill="#433342")
            d.line((u-19,v-4,u+19,v-4),fill="#3e3848",width=2)
            for dx,h in ((-12,4),(-7,8),(0,11),(8,7),(14,4)):
                d.polygon([(u+dx-5,v-18),(u+dx-2,v-18-h),(u+dx+4,v-16-h),(u+dx+6,v-18)],
                          fill="#ad7351",outline="#573643")
                d.line((u+dx-2,v-17-h,u+dx+2,v-16-h),fill="#e8b976")
            d.rectangle((u-23,v-20,u+23,v-16),fill="#aaa4a8",outline="#433748")
            d.line((u-20,v-19,u+15,v-19),fill="#e2d7cc")
    p.feature(carts)


@island("diglett_tunnel",base="crag",path="ash",rim="fence")
def mine(p):
    p.strata="copper"
    p.exit("heahea",(13,67))
    p.exit("9",(94,67))
    chamber(p,(13,56,7,8),(17,40,10,8),(32,35,10,5),(36,20,8,7),
            (55,24,9,6),(61,33,7,7),(50,43,8,6),(69,43,8,6),
            (80,31,9,7),(93,35,11,8),(90,49,7,6),(94,57,6,6))
    p.oval("crag",(15,43,21,50),(29,24,33,31),(39,29,48,35),(52,30,56,39),
           (68,30,76,38),(74,45,79,48),(87,36,93,42),(95,44,105,52))
    tunnel(p,(13,67),(13,43),(20,36),(36,36),(44,40),(53,40),(59,36),(59,30),
           (61,27),(70,27),(76,32),(83,32),(86,35),(86,46),(94,52),(94,67))
    tunnel(p,(32,36),(36,30),(36,21),(40,18),(49,18),(54,23),(59,27),(64,27),width=2)
    tunnel(p,(59,35),(62,40),(70,40),(77,43),(86,43),width=2)
    tunnel(p,(84,33),(90,29),(99,32),(101,39),(96,43),(86,46),width=2)
    p.lane(2,(13,52),(21,48),(24,40),(20,36))
    p.lane(2,(36,22),(37,17))
    p.lane(2,(50,40),(49,45),(55,46),(59,40),(59,35))
    p.lane(2,(65,27),(65,24),(61,23),(58,26))
    p.lane(2,(101,39),(104,40))
    p.plaza("ash",(9,49,17,56),(27,33,38,39),(56,26,63,35),(82,41,92,48),(90,51,98,57))
    workings(p,12,39,29)
    workings(p,43,43,61)
    workings(p,74,30,91)
    p.rail("iron",(31,39),(35,39))
    p.rail("iron",(38,25),(38,29))
    p.rail("iron",(60,30),(60,34))
    # A timber buffer and a warm lantern connect the post to the east fork.
    p.prop("streetlamp",(60,34),(45,42),(76,29))
    p.prop("crate",(61,31),(63,35),(59,29))
    p.object("barrel",(44,44),(90,31))
    p.rail("iron",(62,29),(68,29))
    p.rail("iron",(76,41),(82,41))
    p.rail("iron",(97,35),(97,39))
    p.rail("iron",(91,56),(91,60))
    stairs(p,12,57,14,59)
    stairs(p,35,26,37,28)
    stairs(p,93,58,95,60)
    p.object("barrel",(10,51),(20,34),(39,25),(55,33),(67,45),(92,32),(96,53))
    p.prop("crate",(17,53),(25,35),(30,31),(41,21),(54,27),(51,46),(72,45),(84,37),(96,47))
    p.prop("streetlamp",(15,56),(18,38),(34,33),(38,19),(56,40),(61,29),(83,31),(88,44),(92,53))
    p.prop("ore",(9,54),(9,36),(26,43),(33,16),(39,24),(46,16),(55,20),(62,25),
           (43,36),(52,47),(63,44),(69,38),(78,27),(91,40),(98,30),(87,48),(97,59))
    p.prop("boulder",(16,60),(21,45),(12,42),(25,34),(30,35),(34,28),(31,22),(44,21),(52,18),
           (47,41),(56,35),(66,30),(70,24),(63,37),(74,43),(81,35),(83,47),(94,36),(102,37),
           (97,43),(92,48),(87,55))
    p.prop("standing",(16,34),(28,38),(41,18),(57,27),(53,37),(77,32),(97,32),(96,58))
    p.notice(11,54,"地鼠隧道　身后是慷待市。沿着矿灯向东，过三段旧轨就能到９号道路。")
    p.notice(33,34,"北边的采石场有一条近路。沿东侧的巷道走，也能绕回有铁栏的岔口。")
    p.notice(61,36,"西南边的矿车旁通往慷待市。东边两条巷道，都能走到９号道路的出口。")
    p.notice(96,54,"下方通往９号道路。出洞往西是可霓可市，向东是回忆之丘。")
    p.stations({117:(25,37,"up"),118:(52,21,"down"),119:(84,45,"right")})
    p.roster((11,47),side=[(38,18),(69,44)])
