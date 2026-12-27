"""Two approaches to the headwaters. Black and pale masonry label the
corresponding flights on both sides of every shared hall."""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage

from .ascent import mouth,summit_arch,outcrops,cairn,shrub
from .districts import district,fixture,shop,notice,local,rail,reopen
from .habitation import each,exhibit
from .karst import snug,chamber,lip,daylight,steps
from .pinnacle import landing
from .pastures import patch,contour,grove,spillway
from .promenades import stairs,opaque
from .riverways import mark,survey
from .sanctuary import grove_edge
from .native import coords
from .plan import cells
from .tiles import speckle,surface,sprite
from .colonnade import cornice,pillar,arch,pennant,IVORY,GOLD,LIGHT,INK,DEEP
from .passport import plaque

NIGHT=("#494361","#bd6051","#fff3a6")
DAWN=("#e3d5b5","#337aa0","#b3fcff")
RISERS=[(6,9,7,7),(30,27,31,7),(57,54,57,8)]


def bifurcate(p,rows):
    """Only one step warp can be active on a given tile. Keep the two
    entrances physically apart, including both ends of the return."""
    for w in p.warps:
        i=w["to"]["map"].rsplit("_",1)[-1]
        if not i.isdigit():continue
        for goal,before,after in rows:
            if int(i)!=goal or tuple(w["at"]) not in (before,after):continue
            w["at"]=list(after)
            p.targets.add(after)
            p.reserved.add(after)
            p.ports.add(after)
    steps=[tuple(w["at"])for w in p.warps if w["trigger"]=="step"]
    assert len(steps)==len(set(steps)) and all(c in steps for _,_,c in rows)


def cap(d,u,v,light):
    shade,flag,trim=DAWN if light else NIGHT
    d.polygon([(u-9,v),(u+9,v),(u+8,v+15),(u,v+20),(u-8,v+15)],fill=flag,outline=INK)
    d.line((u-7,v+2,u-7,v+14,u,v+18,u+7,v+14,u+7,v+2),fill=trim)
    d.rectangle((u-10,v-3,u+10,v+1),fill=shade,outline=INK)
    if light:
        d.polygon([(u-4,v+10),(u,v+4),(u+4,v+10),(u,v+14)],fill=trim)
    else:
        d.ellipse((u-4,v+5,u+4,v+13),fill=trim)
        d.ellipse((u-1,v+5,u+4,v+10),fill=flag)


def threshold(pic,x,y,light):
    d=ImageDraw.Draw(pic)
    u=x*16+8;v=y*16
    shade,flag,trim=DAWN if light else NIGHT
    mouth(pic,x,y,hue=shade)
    d.polygon([(u-28,v-25),(u-17,v-39),(u+17,v-39),(u+28,v-25)],fill=shade,outline=INK)
    d.line((u-24,v-27,u-16,v-36,u+16,v-36,u+24,v-27),fill=flag,width=2)
    cornice(d,u-26,u+26,v-25)
    for dx in (-25,25):
        pillar(d,u+dx,v-21,29,True)
        cap(d,u+dx,v-22,light)
    plaque(d,u,v-32,flag)


def pair_steps(pic,y,pairs):
    d=ImageDraw.Draw(pic)
    for a,b in pairs:
        for x,c in ((a,NIGHT),(b,DAWN)):
            u=x*16;v=y*16
            d.rectangle((u-3,v,u+18,v+22),fill=c[0],outline=INK)
            daylight(d,x,y)
            d.rectangle((u-2,v+16,u+17,v+21),fill=c[1],outline=INK)
            for j in (1,12):d.line((u+j,v+18,u+j+2,v+18),fill=c[2],width=2)


def causeway(pic):
    """The trail from Route 23 runs over a cut before turning uphill."""
    d=ImageDraw.Draw(pic)
    # Ten masonry spans. Fill the spandrels before cutting the arch
    # openings. A recessed, shaded treetop layer shows through below.
    v=51*16;left=36*16;right=74*16
    d.rectangle((left,v+2,right-1,v+62),fill="#856e67",outline=INK)
    for j in range(8):
        z=v+3+j*8
        d.line((left,z,right-1,z),fill="#674e54")
        d.line((left,z+1,right-1,z+1),fill="#aa8a74")
        for a in range(left+j%2*8,right-1,16):d.line((a,z,a,z+7),fill="#674e54")
    piers=[left+6+round(i*(right-left-13)/10) for i in range(11)]
    for a,b in zip(piers,piers[1:]):
        u=(a+b)//2
        for r,col in [(28,INK),(26,"#e5c594"),(23,"#ab775a"),(22,"#513f46"),(20,"#283942")]:
            z=v+43-r
            d.ellipse((u-r,z,u+r,v+43+r),fill=col)
            d.rectangle((u-r,v+43,u+r,v+64),fill=col)
        d.rectangle((u-25,v+61,u+25,v+71),fill="#376450")
        for j in range(6):
            x0=u-18+j*6
            y0=v+54+speckle(j,u)%9
            d.ellipse((x0-3,y0-6,x0+5,y0+5),fill="#24534e")
            d.line((x0-1,y0-3,x0+1,y0-6,x0+4,y0-4),fill="#49825f",width=2)
    for x in piers:
        pillar(d,x,v+13,48)
        cornice(d,x-8,x+8,v+10)
    for x in range(36,74):
        u=x*16
        for row in (47,51):
            z=row*16
            d.rectangle((u,z+1,u+15,z+12),fill="#74585f",outline=INK)
            for s in (1,11):
                d.rectangle((u+s,z+2,u+s+3,z+10),fill=IVORY,outline=INK)
            d.line((u,z+2,u+15,z+2),fill="#f5da96",width=2)
            d.line((u,z+9,u+15,z+9),fill="#ae7957",width=2)
            if x%5==3 or x in (36,73):
                d.rectangle((u+2,z-2,u+13,z+12),fill="#c3a173",outline=INK)
                d.rectangle((u+1,z-4,u+14,z),fill=IVORY,outline=INK)
                if row==47:
                    d.rectangle((u+4,z-14,u+11,z-4),fill="#ffca5a",outline=INK)
                    d.line((u+6,z-12,u+6,z-6),fill=LIGHT,width=2)
                    d.polygon([(u+2,z-14),(u+8,z-20),(u+13,z-14)],fill=DEEP,outline=INK)
    for j,hue in enumerate(["#ae8a67","#bf668d","#80b954","#f9d16b","#cc8548","#70bed1","#a78cf9","#527ac2"]):
        y=45-j*3
        for x in (28,35):
            u=x*16+8;v=y*16+8
            pillar(d,u,v-28,28)
            d.ellipse((u-8,v-43,u+8,v-27),fill=DEEP,outline=INK)
            plaque(d,u,v-35,hue)
        if j in (0,7):
            for x in (27,36):
                pennant(d,x*16+8,y*16-10,24,"league")


@each([], [573])
def forecourt(p):
    p.data["name"]="冠军之路·徽章长廊"
    p.data["unova_staging"]={"u2_waterfall":{"story":[80,47]}}
    bifurcate(p,[(594,(28,15),(36,15))])
    for w in p.warps:
        if w["to"]["map"] in ("unova_b2_zone_587","unova_b2_zone_594"):
            w["to"]["unova_requires"]=["u2_ghetsis","u2_waterfall"]+["u2_badge_"+str(i)for i in range(1,9)]
            w["to"]["unova_denied"]="进山前请集齐本次旅程的八枚徽章，在长桥东头和Ｎ见一面。他有东西要交给你。"
    land=patch(p,(21,15,25,18),(23,16,39,21),(28,15,28,15),(36,15,36,15),(39,16,49,21),
        (40,19,48,22),(47,12,50,18),(51,15,53,23),(47,14,52,19),
        (25,20,37,23),(29,22,34,47),(26,28,36,33),(26,26,34,32),(27,33,35,36),
        (27,45,35,50),(29,48,74,50),(73,46,83,52),(76,48,82,55),(77,55,81,57),
        (79,58,79,58),(48,19,49,26),(38,25,47,26),(38,26,40,32),
        (38,32,51,33),(40,29,48,30),(42,28,47,30),(45,27,49,29),
        (51,23,53,27),(51,25,57,28),(56,27,57,31),(55,30,61,31),
        (52,30,54,30),(51,31,53,37),(54,31,54,32),(47,34,49,38),(48,36,58,37),
        (47,37,54,39),(51,41,61,42),(60,40,64,41),(62,37,64,40),
        (61,32,62,37),(56,34,60,36),(57,36,60,38),(59,39,62,40),
        (50,17,62,18),(62,14,63,17),(62,13,67,14),(66,11,72,13),
        (70,12,72,18),(71,16,77,18),(76,9,78,16))
    mark(land,False,*[(x,y,x,y) for x in (28,35) for y in range(24,46,3)])
    p.land.fill("lawn")
    grove(p,land,np.zeros_like(land),hardscape=[
        (23,10,46,15),(26,23,37,47),(36,44,73,55),(78,58,80,59)])
    p.land[patch(p,(23,10,46,15),(36,44,73,55),(26,24,37,47))&p.fixed]="crag"
    p.land[patch(p,(26,25,37,34))&p.fixed]="bluff"
    # Forest grows up the sides, leaving a view under the arch.
    p.land[patch(p,(35,52,74,55),(36,44,73,45))&p.fixed]="pine"
    p.lane(3,(79,58),(79,49),(31,49),(31,18),k="promenade")
    p.lane(3,(23,18),(46,18),k="promenade")
    p.lane(2,(28,15),(28,18),k="slate")
    p.lane(2,(36,15),(36,18),k="pavers")
    p.square("promenade",(77,47,81,51))
    p.square("promenade",(28,29,34,31))
    p.square("promenade",(29,46,33,49))
    p.lane(2,(47,18),(48,18),(48,25),(39,25),(39,32),(51,32),(52,36),(53,39))
    p.lane(2,(48,17),(62,17),(62,13),(67,13),(67,12),(71,12),(71,17),(77,17),(77,10))
    p.lane(2,(48,18),(48,14),(52,16),(52,26),(56,26),(56,30),(61,30),
           (62,32),(62,40),(53,41))
    p.lane(2,(39,30),(42,30),(47,29),(48,25))
    p.lane(2,(50,37),(59,37),(61,40))
    p.lane(2,(48,22),(49,22))
    p.lane(2,(52,20),(53,20))
    p.lane(2,(51,33),(53,31))
    p.lane(2,(54,30),(52,31),(51,33))
    shop(p,"clinic",43,16,mat="rose")
    p.lane(2,(43,16),(43,18),k="promenade")
    rail(p,"fence",(74,45,77,45),(81,45,83,45),(74,53,75,53),(82,56,82,57),
         (22,19,23,19),(39,22,39,23),(44,23,46,23),(28,36,28,42),(35,37,35,41),
         (24,24,27,24),(35,24,38,24),(27,43,28,43),(35,43,36,43))
    notice(p,81,53,"冠军之路　← 徽章长廊、登山口、宝可梦中心　↓ ２３号道路")
    notice(p,32,17,"西面的弯月旗通黑石水厅，东面的菱形旗通白石水厅。两厅在林地相接。右手边是宝可梦中心。")
    notice(p,47,19,"东边是旧城遗址。断墙缺口只能向西跳下，回登山口请沿林道往西。")
    local(p,30,27,"验章员","拱桥尽头是两座石门。八枚徽章都带齐了吗？临行前也别忘了跟桥东头的人道别。",21,"right")
    local(p,76,47,"护桥人","山下那个戴黑帽的训练家，一直站在桥口望着远处。你们认识吗？",24,"right")
    local(p,22,16,"老登山客","原先从这儿往西走也是一条路。山上塌了几段，后来新修了这座大桥。",36)
    p.bed("mix",(76,50,77,52))
    p.bed("rose",(40,16,41,17))
    p.bed("iris",(25,20,26,22))
    p.bed("mix",(33,27,35,29))
    p.bed("iris",(27,31,28,33))
    p.bed("mix",(48,12,50,13))
    stairs(p,29,34,23,24)
    stairs(p,29,34,42,43)
    p.land[58:60,78:81]="bluff"
    p.arrow(79,58,"down")
    def entry(pic):
        d=ImageDraw.Draw(pic)
        causeway(pic)
        for x in (28,36):threshold(pic,x,15,x==36)
        for y in [20,21,22]:lip(d,51,y,"left")
        for x,y in [(41,27),(50,33),(53,35),(54,35),(58,29),(57,29),(59,32),
            (49,32),(60,38),(46,26),(47,41),(71,15),(67,15)]:
            if p.fixed[y,x]:pillar(d,x*16+8,y*16-4,15)
    p.depth.append(entry)
    p.linking([(79,57),(79,47),(73,49),(35,49),(31,47),(31,30),(31,20),(28,16),(36,16),
               (43,17),(49,22),(39,25),(42,30),(51,33),(53,39),(59,37),(62,40),(53,20),(77,10)])


@each([],[588])
def clearing(p):
    p.data["name"]="冠军之路·双门林地"
    bifurcate(p,[(595,(10,3),(14,3)),(594,(17,24),(21,24))])
    land=patch(p,(8,4,17,10),(10,3,10,3),(14,3,14,3),(6,6,9,11),(6,10,10,13),
        (6,14,8,17),(6,18,6,18),(6,19,8,23),(8,23,10,25),(6,25,10,27),
        (13,11,13,12),(12,13,14,16),(11,17,14,20),(12,19,23,21),(13,21,23,23),
        (16,9,20,12),(16,7,20,11),(17,12,20,18),(17,18,22,21),(21,10,25,12),
        (24,4,26,9),(22,6,24,8),(25,9,26,11),(17,24,17,24),(21,24,21,24))
    p.land.fill("lawn")
    grove(p,land,np.zeros_like(land),grass=[(17,12,20,17),(20,18,22,20),(11,14,12,18),
        (6,6,8,13),(7,10,11,12),(6,20,7,22),(14,7,16,9),(23,10,25,11)],
        deep=[(24,4,26,7),(22,6,25,8),(6,25,8,27)],hardscape=[(15,24,23,26),(8,0,16,3)])
    p.land[patch(p,(8,0,16,3),(15,24,23,26))&p.fixed]="bluff"
    p.lane(2,(10,3),(10,6),(12,7),(13,11),(13,14),(12,18),(14,20),(17,22),(21,22))
    p.lane(2,(14,3),(14,6),(18,9),(18,18),(18,22))
    p.lane(2,(10,10),(7,12),(7,16),(6,18),(7,22),(9,24),(7,26))
    p.lane(2,(10,9),(14,9),(19,10),(25,11),(25,8),(25,4))
    p.lane(2,(17,24),(17,22),(21,22),(21,24))
    p.lane(2,(7,12),(9,10),(11,9))
    p.lane(2,(7,17),(6,19))
    p.bed("iris",(15,4,17,6))
    p.bed("mix",(21,21,23,21))
    rail(p,"fence",(8,3,9,3),(15,3,17,3),(16,24,16,24),(22,24,23,24))
    notice(p,16,21,"北边通往瀑布，南边回到水厅。红毯接黑石路，蓝毯接白石路。大树旁还有一条近路。")
    def fringe(pic):
        d=ImageDraw.Draw(pic)
        for x in (10,14):
            steps(d,x,3,x,3)
            cap(d,(x-1 if x==10 else x+1)*16+8,32,x==14)
        pair_steps(pic,24,[(17,21)])
        for x in (17,21):cap(d,(x-1 if x==17 else x+1)*16+8,24*16-13,x==21)
    p.depth.append(fringe)
    p.linking([(17,23),(21,23),(18,21),(18,13),(18,9),(25,10),(25,5),(14,4),(10,4),(8,12),(7,17)])
    p.linking([(6,19),(8,22),(9,24),(7,26)])
    snug(p)


@each([], [590])
def gorges(p):
    p.data["name"]="冠军之路·会合石窟"
    bifurcate(p,[(595,(a,27),(b,27)) for a,b,_,_ in RISERS])
    for x in (9,27,54):
        reopen(p,(x,27,x,27),(x,26,x+2,26))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for a,b,c,e in RISERS:
            pair_steps(pic,27,[(a,b)])
            for x in (a,b):cap(d,x*16+8,28*16+5,x==b)
        steps(d,30,0,30,1)
        for a in (29,31):pillar(d,a*16+8,1,26,True)
    chamber(p,"copper",{(30,1):True},flights=[(29,13,32,14),(20,22,21,22),(37,21,38,21)],
            glints=[(17,6),(22,9),(41,9),(12,19),(45,19),(50,23)],callback=paint)
    p.lane(3,(6,26),(9,26),(8,24),(7,20),(21,20),(22,17),(37,17),(37,22),(42,22),(42,25),(56,25),(57,26))
    p.lane(2,(8,25),(11,25),(11,20),(15,20))
    p.lane(2,(11,25),(11,26),(14,26))
    p.lane(2,(19,25),(19,20))
    p.lane(2,(54,26),(57,26),(58,24),(58,20),(58,24),(49,24),(49,20),(42,20))
    p.lane(3,(27,26),(28,23),(30,21),(30,11),(27,11),(27,9),(32,9))
    p.lane(3,(27,26),(30,26))
    p.lane(2,(30,23),(30,26))
    p.lane(2,(31,10),(31,6),(29,6),(29,8),(26,8),(23,6),(20,4),(5,4),(5,5))
    p.lane(2,(30,2),(30,6),(34,6),(38,5),(56,5))
    p.linking([(6,26),(9,26),(7,20),(21,20),(27,26),(30,26),(31,10),(37,17),(54,26),(57,26),(58,21)])
    p.linking([(5,5),(19,4),(24,7)])
    p.linking([(29,6),(30,2)])
    p.linking([(33,6),(38,5),(56,5)])


@each([], [591])
def echo_pool(p):
    p.data["name"]="冠军之路·回声潭"
    chamber(p,"sea",{},flights=[(15,13,17,14)],glints=[(22,16),(26,18),(18,26),(11,18),(13,9)])
    p.lane(3,(13,29),(12,27),(6,27),(6,22),(13,22),(20,21),(21,17),(16,17),(16,7),(17,5),(24,5),(24,6))
    p.lane(2,(5,25),(3,21),(4,17),(5,16),(12,16))
    p.lane(2,(17,17),(22,17),(23,18))
    p.lane(2,(20,25),(20,26))
    p.lane(2,(28,20),(29,20))
    p.lane(2,(26,28),(27,29))
    p.linking([(13,29),(7,27),(5,22),(5,16),(12,16),(15,21),(21,21),(21,17),(17,12),(17,5),(24,6)])
    p.sail((21,22),(23,22),(25,24),(28,21),(28,20))
    p.sail((21,22),(23,22),(21,25),(20,25),(22,25),(26,26),(26,28))


@each([], [593])
def gallery(p):
    p.data["name"]="冠军之路·断桥"
    chamber(p,"slate",{},flights=[(11,11,11,12),(23,12,23,13)],glints=[(18,6),(17,9),(10,15),(24,21)])
    p.lane(3,(12,20),(11,19),(11,10),(16,10),(16,8),(21,8),(23,9),(23,19),(16,17),(16,20))
    p.lane(2,(10,10),(10,6),(15,6),(15,9))
    p.lane(2,(15,6),(17,7),(19,7))
    p.lane(2,(23,10),(28,10),(28,11))
    p.lane(2,(23,19),(23,25))
    p.lane(2,(23,9),(25,6),(29,6),(29,2))
    p.lane(2,(11,14),(14,14),(14,17))
    p.linking([(12,20),(11,15),(16,9),(23,9),(28,11),(23,16),(17,16),(16,19)])


@each([], [596])
def backstage(p):
    p.data["name"]="冠军之路·旧堡连廊"
    # A corridor between the castle ruin and a natural cliff edge.
    def tunnel(pic):
        d=ImageDraw.Draw(pic)
        for x in range(11,29):
            for y in range(6,9):
                pic.paste(surface("basalt",speckle(x,y)%8),(16*x,16*y))
        for j in (10,14,18,22,26):
            for v in (82,150):
                pillar(d,j*16+6,v-27,35)
                if v==82 and j%8==2:pennant(d,j*16+20,v-23,24,"shauntal")
        u=29*16;v=6*16
        d.rectangle((u-1,v-6,u+16,v+16),fill=INK,outline=GOLD)
        for x in (u+4,u+10):d.line((x,v+3,x+4,v+8,x,v+13),fill=LIGHT,width=2)
    chamber(p,"slate",{(29,6):True},flights=[(2,13,4,14)],glints=[(8,4),(5,12),(7,18)],callback=tunnel)
    p.lane(3,(4,22),(4,10),(6,7),(28,7),(28,6))
    p.lane(2,(3,21),(3,16))
    p.linking([(4,22),(3,17),(4,12),(6,7),(18,7),(28,6)])


@each([], [228])
def rival(p):
    p.data["name"]="冠军之路·峰顶隧道"
    from .relic import start
    start(p,(22,12))
    landing(p,"victory",(36,6))
    p.data["unova_staging"]={"u2_rival_road":{"story":[14,7]}}
    for w in p.warps:
        if w["to"]["map"]=="unova_victory":
            w["to"]["unova_requires"]=["u2_rival_road"]
            w["to"]["unova_denied"]="阿修还在隧道里等你。若是没遇到他，先去山脚长桥东头找Ｎ。"
    chamber(p,"limestone",{},flights=[(21,10,23,11)],glints=[(7,5),(5,6),(16,5)])
    p.lane(3,(22,12),(22,7),(9,7),(9,9))
    p.linking([(22,12),(20,7),(15,7),(10,7),(9,9)])


@district("b2","victory",base="dust",path="trail")
def crest(p):
    p.data.update(name="冠军之路·眺望台",spawn=[30,8],unova_anchors={})
    p.spawn=(30,8)
    p.arrivals=(p.arrivals-{(37,5)})|{(36,6)}
    p.reserved-=p.guests
    p.guests=set()
    land=patch(p,(30,5,30,5),(36,5,36,5),(28,6,39,9),(26,6,29,8),(31,9,34,10),(36,6,40,7))
    from .ascent import rock_floor
    rock_floor(p,~land,np.zeros_like(land))
    p.land[14:]="crag"
    p.lane(3,(30,5),(30,8),(36,8),(36,5))
    p.lane(2,(27,7),(39,7))
    p.linking([(36,6),(33,8),(30,6)])
    rail(p,"fence",(28,10,30,10),(35,10,39,10),(31,11,34,11))
    notice(p,28,6,"山顶眺望台　金色山门通向联盟。下山请走东面的隧道。")
    local(p,39,7,"巡山员","沿着东侧山壁还能找到老城堡的连廊。下雨天记得穿好防滑鞋。",36,"left")
    def paint(pic):
        d=ImageDraw.Draw(pic)
        outcrops(pic,p,p.dry)
        summit_arch(pic,30,5)
        mouth(pic,36,5)
        for x in [26,33,40]:cairn(d,x*16+8,6*16)
        for x in [27,39]:pennant(d,x*16,45,33,"league")
    p.depth.append(paint)
    snug(p,pad=(4,5,4,4))
    from .alpenglow import view_ledge
    view_ledge(p)


def pool_house(pic,p,east):
    d=ImageDraw.Draw(pic)
    colors=DAWN if east else NIGHT
    flag=colors[1]
    shade="#906b4b" if east else "#525477"
    slate="promenade" if east else "quay"
    # Large chambers have flagstones. Break their narrow borders with
    # individual chips instead of alternating unrelated floor textures.
    for x,y in sorted(coords(p.dry)):
        u=x*16;v=y*16
        z=speckle(x,y,110)
        if east:hi,lo,body="#e3cda5","#aa8c68","#cfb890"
        else:hi,lo,body="#bec5c6","#697789","#999fa8"
        d.rectangle((u,v,u+15,v+15),fill=lo)
        d.rounded_rectangle((u+1,v+1,u+15,v+15),2,fill=body)
        d.line((u+1,v+3,u+3,v+1,u+13,v+1),fill=hi)
        if z%17==4:
            d.line((u+11,v+1,u+11,v+4,u+9,v+5,u+9,v+8,u+5,v+11),fill=lo)
            d.point((u+10,v+7),fill=hi)
        if z%4==2:
            d.line((u+4,v+6,u+6,v+6),fill=lo)
            d.line((u+6,v+7,u+7,v+7),fill=hi)
        if p.fixed[y-1,x]:d.line((u,v,u+15,v),fill=shade,width=3)
    for y in [14,33,49]:
        for x in [7,14,21,30,31,40,47,50,56]:
            if not p.fixed[y,x] or p.wet[y,x] or not p.fixed[y-1,x]:continue
            if not p.dry[y:y+2,x-1:x+2].any():continue
            pillar(d,x*16+8,y*16-10,21)
    for x,y in [(7,16),(23,5),(34,7)]:
        threshold(pic,x,y,east)
    for x,t,b in [(11,26,32),(53,46,51),(53,29,33),(35,31,34),(38,48,51)]:
        if p.dry[t:b+1,x-1:x+2].all():steps(d,x-1,t,x+1,b)
    for x,y in [(7,21),(36,43),(51,57),(49,13),(39,39),(18,54)]:
        if not p.dry[y-1:y+2,x-1:x+2].all():continue
        u=x*16+8;v=y*16+8
        for r,c in [(18,shade),(15,colors[2]),(13,colors[0]),(11,flag)]:
            d.polygon([(u-r,v),(u,v-r),(u+r,v),(u,v+r)],fill=c)
        plaque(d,u,v,colors[2])
    for w in p.warps:
        if w["trigger"]!="step":lip(d,*w["at"],w["trigger"])
    daylight(d,50,61)
    cap(d,49*16+8,61*16-5,east)


@each([], [587,594])
def foundation(p):
    east=p.data["unova_zone_id"]==594
    p.data.update(name="冠军之路·"+("白石水厅" if east else "黑石水厅"),
                  unova_technical=False,unova_technical_reason="")
    if east:
        landing(p,"b2_zone_573",(36,16))
        landing(p,"b2_zone_588",(21,23))
    else:
        # The little ledge above the centre was visible, with five live
        # drop triggers and no route to their take-off in the old plan.
        reopen(p,(35,22,36,22),(36,21,37,21))
    # The bridge covers the old waterway. Landing stages on either side
    # keep both banks accessible when a swimmer goes under the deck.
    reopen(p,(24,36,25,37),(29,37,31,37),(30,36,31,37))
    p.step[38:41,26:30]=False
    p.encounters[38:41,26:30]=False
    p.data["physics"]["grass"]=p.encounters.astype(int).tolist()
    chamber(p,"limestone" if east else "slate",{},callback=lambda pic:pool_house(pic,p,east))
    from .highlands import boardwalk
    boardwalk(p,[(27,28,38,40,False)],deck=(26,37,4,5))
    p.lane(3,(50,60),(53,58),(53,36),(53,30),(53,22),(53,14),(50,13),(36,13),(34,8))
    p.lane(2,(34,8),(37,8),(37,13))
    p.lane(2,(50,13),(51,16))
    p.lane(3,(36,13),(33,13),(33,21),(36,21),(36,26),(35,28))
    p.lane(2,(36,12),(36,18),(36,21),(39,21),(37,24),(36,27))
    p.lane(3,(7,17),(10,19),(10,34),(11,36),(16,36),(17,39),(25,39),
           (35,39),(38,40),(38,53),(38,55),(33,55))
    p.lane(3,(38,55),(45,55))
    p.lane(3,(35,30),(35,38),(35,43),(38,43))
    p.lane(3,(53,39),(38,39))
    p.lane(2,(23,6),(23,11))
    p.lane(2,(24,39),(24,36),(25,36))
    p.lane(2,(30,39),(30,36))
    p.lane(2,(46,57),(39,57),(38,56))
    p.lane(2,(33,55),(33,58),(38,58),(38,55))
    p.lane(3,(12,53),(16,54),(28,55),(28,58),(20,58),(13,59))
    p.lane(2,(46,55),(48,55),(53,55))
    p.lane(2,(30,55),(32,55))
    p.lane(2,(29,58),(30,58))
    p.lane(2,(39,21),(49,21),(52,22))
    p.linking([(7,17),(10,22),(10,33),(12,36)])
    p.linking([(23,6),(23,11)])
    p.linking([(12,53),(21,54),(28,55),(14,59)])
    p.linking([(33,55),(38,53),(38,44),(35,39),(35,30),(30,36),(25,36),(19,39)])
    p.linking([(50,60),(53,46),(53,39),(48,55)])
    p.linking([(34,8),(38,13),(50,13),(51,16)])
    if east:
        p.linking([(38,40),(50,39),(53,53)])
        p.linking([(35,27),(39,21),(48,21),(52,22)])
    else:
        p.linking([(34,8),(36,18),(36,21),(36,25)])
        p.linking([(53,39),(53,23)])
    p.sail((25,36),(26,36),(27,37),(27,42),(27,48),(10,48),(10,51),(11,52),(12,52))
    p.sail((30,36),(29,36),(28,34),(27,29),(23,25),(23,12),(23,11))


def bluffs(p):
    # Soft scrub belongs to level ground behind the rim. Strata in the
    # escarpment follow real collision and stop above every waterfall.
    rim=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    p.land[p.fixed]="bluff"
    band,_=ndimage.label(rim>3)
    p.land[(band>0)&(np.bincount(band.ravel())[band]>=18)]="crag"
    woods=rim>5
    p.land[woods]="pine"
    grove_edge(p,woods)
    p.depth.append(lambda pic:outcrops(pic,p,p.dry|p.wet))


def hillside(p,land,wet,light,dark):
    green=patch(p,*light)&land
    deep=patch(p,*dark)&land
    for x,y in p.ports|p.arrivals:
        green[y,x]=deep[y,x]=False
    p.base="lawn";p.land.fill("lawn");p.path="trail"
    survey(p,~(land|wet),wet,green&~(wet|deep),deep&~wet)
    bluffs(p)
    p.rural=True
    snug(p)


@each([], [589,595])
def cataract(p):
    pale=p.data["unova_zone_id"]==595
    p.data.update(name="冠军之路·"+("白石瀑谷" if pale else "黑石瀑谷"),unova_technical=False,unova_technical_reason="")
    if pale:
        landing(p,"b2_zone_588",(14,4))
        for w in p.warps:
            if w["to"]["map"]!="unova_b2_zone_590":continue
            for _,b,c,e in RISERS:
                if w["at"]==[c,e]:w["to"]["at"]=[b,26]
    # The continuous waterway runs beneath the bridge. The two gates
    # trade places across the river between the red and blue variants.
    # There is one high pool. It has to be reached from the foot of the falls.
    land=patch(p,(5,23,10,27),(7,28,7,28),(9,25,18,27),(12,26,22,29),(19,24,23,27),
        (3,9,11,11),(5,8,9,16),(7,7,7,7),(6,16,9,19),(9,10,13,13),
        (10,13,16,14),(13,7,17,14),(14,5,17,8),(17,9,20,11),(18,10,22,14),
        (29,9,32,16),(31,7,31,8),(30,8,32,9),(29,15,31,17),
        (39,8,43,11),(40,10,42,13),(40,7,41,7),
        (55,9,61,11),(57,8,57,8),(60,7,68,11),(61,4,68,7),(62,9,63,17),
        (67,5,75,7),(72,6,75,12),(64,15,68,17),(65,14,72,18),
        (66,18,72,19),(69,10,77,12),(75,9,83,13),(76,11,82,13),
        (80,11,83,19),(80,23,84,26),(81,27,81,27),(62,25,67,26),(65,27,65,27),
        (87,9,93,13),(86,10,90,14),(85,10,88,12),(92,11,93,22),
        (83,21,93,22),(86,23,93,23),(84,13,88,14),(83,10,85,12))
    wet=patch(p,(3,20,91,22),(11,19,27,22),(21,17,27,20),(23,13,26,18),(26,16,37,19),
        (34,7,37,18),(35,6,38,10),(38,16,57,20),(39,17,47,22),(50,20,61,24),
        (56,22,69,24),(57,21,61,25),(68,22,77,23),(73,16,79,21),
        (84,16,91,19),(87,15,89,17),(24,23,26,26))
    # Stair-step the banks around the foothills. Keep an unbroken
    # two-tile channel at the crossing and leave headroom above the lip.
    mark(wet,True,(2,21,3,21),(15,17,18,18),(13,18,19,18),(19,16,22,18),
        (22,15,25,16),(24,11,25,13),(27,15,27,16),(26,23,26,24),
        (32,23,35,24),(29,23,32,23),(48,16,50,18),(50,14,53,17),
        (51,13,52,14),(53,15,55,17),(48,22,52,23),(49,24,52,24),
        (58,18,61,20),(58,17,59,18),(59,24,62,25),(70,23,73,24),
        (75,15,78,15),(77,14,77,14),(85,15,86,15))
    mark(wet,False,(37,16,40,16),(41,16,43,17),(45,16,46,16),
         (55,24,56,24),(52,19,53,19),(45,22,48,22),(34,7,34,7))
    wet[16,37]=True
    # The rocky spit at the very east carries a trainer or an item.
    wet[21:24,84:94]=False
    wet[21:23,83]=False
    wet[16:18,29:33]=False
    wet[17,29:32]=False
    mark(land,True,(83,23,86,23),(83,24,85,24))
    if not pale:
        a=80
        # Leave both mouths of the south-east bridge clear. Bring
        # the right bank trail around its foot, never onto its side.
        mark(land,True,(80,19,82,23))
        mark(land,False,(83,20,84,22))
        mark(wet,True,(83,20,84,22))
    else:
        a=6
        mark(land,True,(6,19,8,23),(8,15,12,16))
        mark(land,False,(84,8,85,14))
    wet&=~land
    hillside(p,land,wet,
       [(10,11,16,14),(14,5,17,8),(18,25,23,29),(64,6,68,11),(66,14,69,17),
        (77,10,81,12),(85,21,91,22),(89,11,93,12)],
       [(14,26,17,29),(15,9,17,10),(68,9,71,11),(87,9,91,10)])
    p.land[patch(p,(19,25,23,27),(5,17,9,19),(28,14,32,17),(38,8,39,10),
        (62,25,67,26),(55,9,57,11),(78,18,84,26),(90,16,93,18))&p.dry]="sand"
    p.land[patch(p,(a,19,a+2,23))]="lawn"
    p.lane(2,(7,28),(7,25),(12,26),(18,27),(22,26),(22,24))
    p.lane(2,(7,7),(7,13),(7,18))
    p.lane(2,(7,11),(15,11),(16,7),(14,6))
    p.lane(2,(14,11),(19,11),(19,12),(22,12),(22,13))
    p.lane(2,(31,7),(31,12),(30,15),(30,17))
    p.lane(2,(39,9),(41,9),(41,12),k="lawn")
    p.land[8:12,39:43]="lawn"
    p.lane(2,(57,8),(57,10),(62,10),(63,6),(74,6),(74,10),(81,11),(81,19))
    p.lane(2,(62,10),(62,16),(66,16),(68,18),(71,18))
    p.lane(3,(65,27),(65,25))
    p.lane(2,(81,27),(81,24),(82,23),(85,23),(86,22),(92,22),(92,11),(82,11))
    p.lane(2,(74,11),(69,11))
    p.lane(3,(a+1,18),(a+1,24))
    p.lane(2,(7,25),(7,23),(5,23),(5,25))
    p.lane(2,(65,26),(65,25))
    p.lane(2,(80,24),(82,24))
    from .highlands import boardwalk
    boardwalk(p,[(a,a+2,20,22,True)],deck=(a-1,19,5,5))
    assert p.art["overpass"]["arches"],p.id
    spillway(p,34,11,37,15)
    p.sail((22,13),(23,13),(24,17),(24,20),(30,19),(35,16),(55,20),(65,23),(65,25))
    p.sail((37,10),(36,8),(38,9),(39,9))
    p.sail((7,23) if not pale else (5,25),(5,23),(5,21),(10,21),(21,21),(24,25),(23,25))
    p.sail((65,25),(65,24),(75,21),(79,20),(84,20),(90,19),(92,18))
    p.linking([(7,8),(7,14),(7,18),(15,11),(21,12)])
    p.linking([(7,27),(7,23),(15,26),(22,25)])
    p.linking([(31,8),(30,13),(30,16)])
    p.linking([(39,9),(41,10)])
    p.linking([(65,26),(64,25)])
    p.linking([(57,9),(63,7),(70,6),(74,11),(81,14),(81,19)])
    p.linking([(57,10),(62,16),(67,17),(70,18)])
    p.linking([(81,26),(82,23),(85,23),(91,22),(92,14),(88,11)])
    p.linking([(7,23),(7,18)] if pale else [(81,19),(81,24)])
    rail(p,"fence",(3,16,4,16),(12,15,15,15),(70,8,71,8),(78,14,79,14),(82,9,85,9))
    p.bed("iris",(4,9,5,10))
    p.bed("mix",(42,8,43,9),(40,12,42,13))
    p.bed("rose",(63,4,65,5))
    p.bed("iris",(6,25,7,26))
    notice(p,9,24,"桥在这侧。沿红色或蓝色的旗子找同色阶梯，谷中水路横贯东西。" if pale else
           "对岸有上山的洞口。可以冲浪过去，也可以沿着水路往东，到石桥下看一看。")
    notice(p,84,24,"河流向西，桥在另一头。学会冲浪的伙伴能带你渡过河谷。" if pale else
           "沿桥直上再向西走，就能找到会合石窟。水路还通往瀑布脚下。")
    def tops(pic):
        d=ImageDraw.Draw(pic)
        for x,y in ((7,7),(31,7),(57,8)):threshold(pic,x,y,pale)
        for x,y in ((7,28),(65,27),(81,27)):
            daylight(d,x,y)
            cap(d,x*16+8,(y+1)*16+4,pale)
        for u,v in ((3,8),(4,8),(12,9),(14,4),(13,16),(17,16),
            (22,9),(23,10),(27,12),(38,6),(44,11),(46,11),(47,12),
            (49,12),(54,13),(57,12),(60,14),(63,3),(74,4),(74,15),
            (78,27),(79,27),(85,25),(87,25),(94,20),(9,28),(11,29),(25,28),
            (29,25),(37,25),(38,25),(50,26),(52,26),(59,27),(68,26),(72,26)):
            if p.fixed[v,u]:shrub(d,u,v)
        for u in (33,38):
            x=u*16
            for j in range(11*16,16*16):
                k=speckle(u,j//5)%4+3
                if u==33:a,b=x+16-k,x+16
                else:a,b=x-1,x+k
                d.line((a,j,b,j),fill="#6e7372")
                d.line((a+1,j,b-1,j),fill="#88b1ac")
                if j%7==0:d.line((a,j,b,j),fill="#e3f8d8")
        for u,v in ((20,17),(21,17),(25,14),(35,17),(36,17),(51,16),(57,21),(17,20),(65,22),
            (70,21),(88,19),(77,17),(49,19),(40,18)):
            if not p.wet[v,u]:continue
            for i in range(3):
                a=u*16+speckle(u,v,i)%11
                b=v*16+speckle(v,u,i)%12
                d.line((a,b+1,a+3,b,a+5,b+1),fill="#8cd4e5")
    p.depth.append(tops)


@each([], [592])
def stair_mountain(p):
    p.data.update(name="冠军之路·双峰阶地")
    # The two thin upper paths share a small stone landing. The shelf
    # between the old castle and the broken bridge is a separate level.
    # Do not join it to the road above, even at their closest point.
    land=p.dry.copy()
    mark(land,True,(28,10,37,12),(29,13,30,15),(30,15,32,18),(31,18,32,23),
         (34,17,36,18),(36,18,37,23),(39,19,40,22),(40,20,45,20),
         (13,15,15,17),(20,22,21,26),(20,26,22,28),(41,26,43,28),
         (43,23,45,26),(26,32,36,34),(28,35,33,35),(29,8,37,10),(28,2,37,4),
         (6,41,10,42),(15,48,19,49),(51,48,57,49),(12,28,13,28),
         (49,27,53,28),(27,17,30,18),(33,16,36,17),(56,17,58,19))
    mark(land,False,(28,17,29,17),(29,4,29,4))
    green=np.array(p.data["physics"]["grass"],bool)
    dark=np.array(p.data["physics"]["dark_grass"],bool)
    # Preserve every meadow; new switchbacks and overlooks are plain ground.
    survey(p,~land,np.zeros_like(land),green&land&~dark,dark&land)
    p.base="lawn";p.land.fill("lawn");p.path="trail"
    p.rural=True
    bluffs(p)
    for w in p.warps:
        if w["to"]["map"]=="unova_b2_zone_596":
            w["to"]["unova_requires"]=["u2_champion"]
            w["to"]["unova_denied"]="旧堡的连廊还在整修。成为合众冠军后，再从断桥绕过来。"
    # The climb winds west and east around the central shelves.
    p.lane(2,(16,48),(9,48),(9,42),(18,42),(18,37),(15,37),(15,32),
           (7,32),(7,27),(12,27),(12,19),(8,19),(8,11),(53,11),
           (53,18),(57,18),(57,27),(52,27),(52,32),(56,32),(56,37),
           (51,37),(51,42),(45,42),(45,48),(53,48))
    p.lane(2,(9,43),(8,39))
    p.lane(2,(15,31),(18,31),(18,29),(21,28),(21,24))
    p.lane(3,(52,32),(46,32),(44,30),(43,27),(44,24))
    p.lane(3,(33,11),(33,2))
    p.lane(2,(29,22),(32,22),(32,16),(30,16),(30,11))
    p.lane(2,(30,16),(35,17),(36,17),(36,22),(40,22),(40,19),(44,19))
    p.lane(2,(26,32),(35,32))
    p.lane(3,(16,48),(16,49),(11,49))
    p.lane(2,(15,37),(10,37))
    p.lane(2,(56,37),(44,37))
    p.lane(2,(20,24),(21,23))
    p.lane(2,(44,25),(45,24))
    p.lane(2,(35,3),(33,3),(29,3))
    p.lane(2,(31,9),(35,9))
    p.linking([(16,48),(9,46),(18,40),(15,35),(10,37),(15,31),(21,24),
               (7,29),(12,22),(8,15),(25,11),(33,11),(33,2)])
    p.linking([(53,48),(45,45),(51,39),(45,37),(56,34),(52,31),(44,25),(52,29),
               (57,23),(53,15),(41,11),(33,11)])
    p.linking([(33,11),(30,14),(31,17),(29,22),(36,18),(40,20),(44,19)])
    p.linking([(26,32),(35,32)])
    for x,t,b in [(8,13,15),(12,21,24),(7,29,30),(15,34,35),(18,39,40),(9,44,47),
                 (53,13,15),(57,21,25),(52,29,30),(56,34,35),(51,39,40),(45,44,47),(33,5,7)]:
        stairs(p,x-1,x+1,t,b)
    notice(p,28,9,"峰顶隧道向北。中间小道可下到回声潭，也可以从东边的洞口绕到旧堡连廊。")
    notice(p,34,34,"向西回断桥，向东进旧堡连廊。成为冠军后，连廊的修缮就会结束。")
    rail(p,"fence",(12,13,17,13),(20,13,24,13),(38,13,42,13),(45,13,48,13),
         (26,13,28,13),(29,25,31,25),(34,25,37,25))
    def peaks(pic):
        d=ImageDraw.Draw(pic)
        for x,y in [(16,47),(53,47),(29,21),(44,18),(26,31),(35,31)]:
            mouth(pic,x,y,hue="#a97985" if x==35 else "#d6af7b")
        # The last tile is at the northern edge. Use steps ascending out
        # of view, rather than cutting the top off a cave facade.
        steps(d,33,0,33,1)
        for a in (-1,1):
            pillar(d,33*16+8+a*16,1,29,True)
            pennant(d,33*16+8+a*31,0,24,"league")
        for x,y in [(6,11),(15,9),(22,9),(26,11),(40,10),(43,9),(48,9),(56,11),
            (10,17),(14,22),(4,26),(5,31),(18,34),(20,32),(11,35),(17,38),
            (45,33),(52,22),(57,16),(42,36),(54,41),(8,49),(55,50)]:
            if p.fixed[y,x]:shrub(d,x,y)
    p.depth.append(peaks)
    p.bed("iris",(28,2,30,3))
    p.bed("rose",(36,3,37,4))
    p.bed("mix",(29,34,32,35))
    p.bed("iris",(18,10,21,10))
    p.bed("mix",(46,10,48,10))
    assert ndimage.label(p.dry)[1]==2
    snug(p)
