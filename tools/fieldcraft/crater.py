"""Crater rim, flooded passage and successive states of the inner basin."""
from PIL import ImageDraw,Image
from scipy import ndimage
import numpy as np
from .districts import district,guests,local,notice,rail
from .foothills import uplands
from .ascent import mouth,shrub,outcrops
from .native import coords
from .pastures import patch,contour
from .habitation import each
from .pinnacle import landing
from .karst import chamber,vein,snug,steps,lip,daylight
from .riverways import survey,mark
from .promenades import stairs
from .tiles import speckle,surface
from .trailers import streams


def choose_exit(p,start,*,frozen,thaw=None):
    # One threshold, one active destination. Old editions contained
    # overlapping doors, sometimes even on each other's return square.
    name="unova_"+p.region+"_zone_"
    keep=name+str(233 if frozen else 232)
    choices=[w for w in p.warps if w["to"]["map"] in {name+"232",name+"233"}]
    row=next(w for w in choices if w["to"]["map"]==keep)
    p.warps[:]=[w for w in p.warps if w is row or w not in choices]
    row["at"]=list(start)
    p.ports={tuple(r["at"])for r in p.warps}
    row["to"].pop("unova_thaw",None)
    if thaw:
        assert frozen
        row["to"]["unova_phase_exit"]={"flag":thaw,"target":{"map":name+"232","at":list(row["to"]["at"])}}


@district("bw b2","giant")
def hollow(p):
    p.data.update(name="巨人洞窟·外坡")
    land=patch(p,(7,25,25,27),(6,29,25,31),(19,26,21,28),(23,25,25,30),
        (12,24,12,24),(16,24,22,25),(17,17,19,23),(16,12,18,17),(19,16,21,17),
        (16,19,21,19),(15,15,19,18),(15,20,18,21),(18,19,21,21),
        (14,12,18,15),(22,17,23,20))
    stone=patch(p,(5,21,15,24),(10,20,16,23),(16,22,16,23),
        (8,28,17,29),(18,22,22,23),(13,15,14,18),(18,11,23,15),(21,22,25,24))
    green=patch(p,(7,25,10,27),(9,26,14,27),(18,26,20,28),(6,29,12,30),
        (16,16,18,18),(19,20,21,21),(19,29,22,31))
    dark=patch(p,(6,29,9,31),(23,25,25,28),(15,12,17,14))
    uplands(p,land,np.zeros_like(land),green,dark,stone)
    p.lane(2,(15,31),(24,30),(24,25),(12,25),(8,26))
    p.lane(2,(16,31),(7,30))
    p.lane(2,(17,25),(17,16),(17,13))
    p.lane(2,(18,17),(21,17),(21,19))
    p.lane(2,(18,20),(16,20))
    p.lane(3,(14,31),(17,31))
    p.linking([(14,31),(17,31),(7,30),(23,30),(23,25),(17,25),(12,25),(8,26),(17,21),
               (21,19),(17,16),(17,13)])
    p.bed("iris",(13,26,15,27),(19,16,20,17),(21,24,22,24))
    p.bed("mix",(16,13,18,15),(18,30,21,31))
    stairs(p,23,24,27,28)
    stairs(p,17,18,22,23)
    rail(p,"fence",(15,23,16,23),(19,23,21,23))
    notice(p,22,24,"← 巨人洞窟　↓ １３号道路　沿北边的石阶可以登上观景台。")
    local(p,15,15,"观测员","从这里望进环形山，中心的雪比周围的树高。走到水边要留神起雾。",21,"right")
    def arch(pic):
        mouth(pic,12,24)
        d=ImageDraw.Draw(pic)
        for x,y in ((10,24),(14,24),(15,28),(22,28)):
            if p.fixed[y,x]:shrub(d,x,y)
    p.depth.append(arch)


@each([231])
def rim(p):
    later=p.region=="b2"
    p.data.update(name="巨人洞窟·环形岩道")
    choose_exit(p,(23,50),frozen=later,thaw="u2_champion" if later else None)
    if not later:
        door=next(w["to"]for w in p.warps if w["at"]==[23,50])
        door["unova_phase_exit"]={"flag":"u1_frozen_spring","until":"us_bw_enc_646",
            "target":{"map":"unova_bw_zone_233","at":[26,78]}}
    # Wide chambers carve out the bends along the rim. The four spurs
    # to a pickup, lake or shortcut remain separated by real sockets.
    land=p.dry.copy()
    mark(land,True,(3,2,61,3),(2,5,5,12),(2,10,7,14),(3,14,6,21),
         (2,21,5,25),(4,25,5,32),(3,29,7,33),(5,31,7,35),(2,34,5,40),
         (4,38,7,43),(3,44,5,48),(3,47,4,55),(2,53,5,60),
         (6,55,6,56),(9,52,10,56),(9,52,11,54),(11,52,11,52),
         (12,58,16,60),(3,59,13,61),(13,59,35,61),(21,58,25,61),
         (28,59,32,60),(32,54,34,57),(30,52,33,53),
         (21,51,32,53),(23,50,23,50),(25,49,28,51),
         (30,51,46,52),(37,50,41,52),(47,50,52,51),(50,38,51,50),
         (48,42,51,44),(52,37,54,38),(31,53,35,54),
         (35,54,47,55),(46,55,48,58),(48,58,51,59),(52,54,53,58),
         (49,60,61,61),(54,60,56,62),(58,52,61,54),(60,52,61,61),
         (59,10,61,22),(58,17,60,20),(60,19,61,39),(58,25,61,29),
         (59,36,61,42),(60,43,61,52),(58,45,60,48),
         (54,48,56,51),(55,50,56,51),(56,52,56,54),
         (8,2,15,3),(11,7,14,8),(22,3,25,5),(24,4,26,6),
         (29,2,33,6),(35,3,41,4),(38,7,41,8),(47,2,52,4),(59,5,61,8))
    # Narrow crevices by the tombs are the only way round their pits.
    # The middle of the ring is solid mass with a spring on its east rim.
    if later:mark(land,True,(1,22,2,23),(62,12,62,12))
    wet=patch(p,(55,9,56,47),(54,12,55,18),(55,19,57,22),(54,24,56,28),
        (52,26,54,31),(54,29,56,32),(56,34,56,36),(54,37,56,38),
        (55,39,57,43),(54,44,56,47),(56,11,57,13))
    mark(wet,False,(54,9,54,10),(57,34,57,34),(54,8,56,8),(54,37,54,38))
    mark(land,False,(11,4,11,5),(14,4,14,6),(38,5,38,6),(41,5,41,6),
        (6,53,8,54),(6,57,10,58),(54,52,54,53),(57,50,57,51),
        (57,54,59,55),(55,54,56,54),(54,7,56,8),(54,4,56,6))
    # Connect the northern grotto to the aquifer only.
    mark(land,True,(54,5,56,8),(53,6,55,7),(53,54,55,54),(55,52,56,53),
         (12,3,13,4),(12,5,13,7),(39,5,40,7),(5,55,9,56))
    # The native lip points from (59..61,8) to the floor two tiles below.
    ledge=np.array(p.data["physics"]["ledge"],bool)
    land&=~(wet|ledge)
    wild=land&~patch(p,(21,50,25,53),(21,59,25,62),(1,20,5,23),(59,11,62,14),
        (5,55,9,56),(12,4,13,7),(39,4,40,7),(55,52,58,53))
    survey(p,~(land|wet),wet,wild,np.zeros_like(land))
    def light(pic):
        d=ImageDraw.Draw(pic)
        # Crystals of the same colour point to the two ends of the aquifer.
        for x,y in [(10,51),(13,6),(42,7),(23,49),(50,35),(52,36),(54,36),
            (56,4),(57,7),(57,14),(53,18),(52,25),(52,45),(57,48),(59,49),(21,57),(33,48)]:
            if p.fixed[y,x] and not ledge[y,x]:vein(d,x,y,"sea")
        for x,y in ((4,17),(5,35),(4,47),(16,2),(32,2),(60,14),(61,36),(61,50),
                    (24,51),(23,61),(15,58),(31,60),(51,46),(50,58)):
            if not p.dry[y,x]:continue
            for i in range(4):
                a=x*16+5+(i%2)*6
                b=y*16+2+i*3
                d.ellipse((a-2,b-1,a+1,b+1),fill="#c3b39e",outline="#897670")
    chamber(p,"slate",{(23,50):True},flights=[(3,44,4,45),
           (3,17,5,18),(60,32,61,33),(59,15,61,16),(22,51,24,52)],callback=light)
    # Terrain is entirely cavern floor, so a turn on the passage loop is
    # still a real walk through an encounter area. No painted road tiles.
    p.road[p.dry]="cave"
    p.linking([(23,61),(13,60),(15,58),(4,60),(4,56),(4,47),(5,41),(5,33),
        (4,24),(4,16),(4,8),(4,3),(12,3),(24,5),(33,4),(39,3),(50,3),(60,3),(60,8)])
    p.linking([(60,10),(61,12),(60,18),(60,27),(60,39),(60,46),(58,53),
               (61,56),(56,61),(40,61),(23,61)])
    p.linking([(23,51),(31,51),(40,51),(51,50),(51,40),(54,37)])
    p.linking([(32,55),(42,54),(47,58),(52,57),(54,54)])
    p.sail((54,37),(55,37),(54,30),(56,12),(55,9),(55,8),(55,7))
    p.sail((54,37),(55,38),(55,43),(55,47),(55,48),(55,51))
    notice(p,20,51,"↑ 林地　↓ 回１３号道路。沿东岸绕过地下河，水里还能游到蓝水晶下面。")
    if later:
        notice(p,58,12,"→ 青海波市　← 穿过环廊，去２３号道路。向南走过第一个拐角，再往西推石。")
        notice(p,3,20,"← ２３号道路　↓ 顺环道回１３号道路　↑ 上层有石洞，北崖只能向下跳。")
        guests(p,"u2_badge_8","u2_ship_ice",[(60,25,293,"up","等离子队队员","这里没有你要找的船。回去看看东南的海湾吧。")])
        guests(p,"u2_ship_ice","u2_ghetsis",[(3,23,293,"up","等离子队队员","去二十三号道路的路口已经封锁了！")])


def crystal(d,u,v,size,r):
    # Crystals are set back into the rock. The outline and reflection
    # both fall inside the inaccessible wall cells.
    base="#324369"
    for a,h in [(-4,size//2),(4,2*size//3),(0,size)]:
        x=u+a
        h+=r%4
        lean=1 if a>0 else -1
        d.polygon([(x-3,v),(x-3+lean*2,v-h+4),(x+lean*2,v-h),(x+3+lean*2,v-h+3),(x+3,v)],
                  fill="#75b1cd",outline=base)
        d.line((x-2,v-2,x+2*lean-2,v-h+4,x+2*lean,v-h+1,x+2*lean+1,v-h+4),fill="#e0ffff")
        d.line((x,v-2,x+2*lean,v-h+4),fill="#9cedff")
        d.line((x-3,v,x+3,v),fill="#4774a1")


@each(["giant_chamber"])
def deep(p):
    later=p.region=="b2"
    p.data.update(name="巨人洞窟·冰渠" if later else "巨人洞窟·冰湖深处")
    choose_exit(p,(16,30),frozen=True,thaw="u2_champion" if later else "us_bw_enc_646")
    # A pair of deep coves either side of the sanctuary, separated by
    # the stone spine in the second period. Avoid any compulsory swim.
    wet=patch(p,(9,4,13,10),(10,3,13,7),(9,8,12,14),(9,15,10,16),(8,8,12,10),
              (11,3,24,4),(21,4,24,16),(22,5,25,9),(20,10,23,17),
              (19,17,23,18),(21,15,25,17),(23,16,24,19))
    land=patch(p,(16,30,16,30),(12,24,20,29),(14,21,18,26),(15,10,17,21),
        (13,10,18,14),(16,12,19,17),(9,16,17,17),(8,6,10,7),(15,6,17,12),
        (16,16,18,20),(17,10,19,13),(19,6,20,10))
    if later:
        mark(wet,True,(10,2,24,4),(12,3,13,7),(13,6,13,7),(19,15,23,18),(21,18,24,19))
        mark(wet,False,(15,1,17,6))
        mark(land,True,(16,1,16,1),(15,2,17,6),(14,6,22,6),(18,6,19,11))
        mark(land,False,(15,7,17,7))
    else:
        mark(wet,True,(15,4,17,5),(19,4,20,5),(19,9,20,10))
        mark(land,True,(19,6,20,8),(10,17,11,17))
    land&=~wet
    survey(p,~(land|wet),wet,land&~patch(p,(12,22,20,30),(12,9,20,14)),np.zeros_like(land))
    def clusters(pic):
        d=ImageDraw.Draw(pic)
        for x,y in [(11,27),(21,27),(13,23),(19,23),(12,20),(21,21),(14,15),(13,15),
                    (18,8),(7,7),(7,14),(25,11),(26,9),(14,5),(17,9),(18,7)]:
            if p.fixed[y,x] and p.fixed[y-1,x]:
                crystal(d,16*x+8,16*y+15,16+speckle(x,y)%12,x%3)
        for x,y in ((13,12),(14,11),(18,11),(17,13),(15,14)):
            a=16*x+8;b=16*y+8
            d.line((a-7,b,a-3,b-2,a,b+1,a+3,b-1,a+5,b),fill="#dcebf5")
    chamber(p,"glacier",{},flights=[(15,19,17,21)],callback=clusters)
    p.road[p.dry]="cave"
    p.linking([(16,29),(16,18),(11,17),(16,15),(15,13),(16,8)])
    if later:
        p.linking([(16,13),(18,11),(19,8),(17,6),(16,2)])
        p.sail((19,13),(20,13),(23,14),(23,6),(21,3),(18,4))
    else:
        p.sail((19,13),(20,13),(22,11),(23,5),(16,4),(10,6),(11,13),(12,13),(13,13))
    p.sail((11,17),(10,16),(10,12),(11,7),(11,3),(12,3))


@each([], [604])
def hall(p):
    p.data.update(name="巨人洞窟·最深处")
    from .relic import start
    start(p,(15,45))
    p.art["field_framing"]={"zoom":1.63,"views":[[15,19,10,11,33,1.28]]}
    # Protect the actual staging line, including both positions of N
    # and the later stationary encounter. The southern corridor remains
    # quiet between the water cave and the battle.
    def ice(pic):
        d=ImageDraw.Draw(pic)
        for x,y in [(11,44),(18,44),(12,41),(18,41),(13,37),(18,38),(12,32),
                   (17,32),(11,28),(18,28),(10,24),(21,24),(8,19),(23,19),
                   (9,13),(21,13),(7,10),(10,7),(18,7),(22,8),(25,13),(14,5),(13,5)]:
            if not p.fixed[y,x]:continue
            size=24 if p.fixed[y-1,x] else 9
            crystal(d,x*16+8,y*16+15,size,speckle(x,y))
        # Branching hairline cracks around the two visitors' marks.
        # They are a change in the ice itself, not a second tiled floor.
        for col in ["#516ea3","#d8f0fe"]:
            for n,(x,y,dx,dy) in enumerate([(15,15,-6,-4),(15,15,3,-6),
                    (15,15,-5,4),(16,15,6,-1),(16,16,4,4),
                    (15,15,-3,-5),(16,16,0,7),(13,22,2,1)]):
                u=x*16+8
                v=y*16+8+(1 if col=="#d8f0fe" else 0)
                for k in range(11):
                    a=u+dx+speckle(n,k)%7-3
                    b=v+dy+speckle(k,n)%5-2
                    if not p.dry[b//16,a//16]:break
                    d.line((u,v,a,b),fill=col)
                    u,v=a,b
    chamber(p,"glacier",{},flights=[(14,42,17,43),(14,29,16,31)],callback=ice)
    p.road[p.dry]="cave"
    p.linking([(15,45),(15,40),(15,34),(15,27),(15,22),(18,19),(20,16),
        (14,15),(10,14),(8,11),(11,9),(14,7),(18,10),(23,15)])


def spring(p,late):
    # Take the west path above the fallen trees, around two one-way
    # ledges and back to the lip of the spring. A rise in the north
    # remains isolated above the snow line in the first period.
    green=patch(p,(17,48,23,52),(24,53,26,58),(19,55,20,59),(25,61,29,65),
        (18,66,21,68),(22,64,25,66),(31,64,36,67),(31,70,34,73),
        (19,36,23,45),(24,33,29,37),(24,38,28,41),(23,43,29,44),
        (28,29,33,34),(34,24,37,26),(39,26,42,28),(43,30,48,34),(48,26,52,27),
        (52,28,55,30),(54,34,57,37),(60,35,65,39),(67,34,69,37),(70,38,71,43),
        (60,46,63,52),(62,53,68,55),(68,46,71,50),(74,52,77,59),(67,60,71,64),
        (60,66,67,69),(53,70,59,72),(39,66,44,68),(46,63,49,69),(49,61,51,63),
        (34,54,38,57),(39,50,42,52),(72,32,75,38),(72,44,76,48),
        (33,39,37,43),(39,45,42,48),(45,37,49,41),(51,41,54,45))
    dark=patch(p,(19,50,20,53),(22,54,24,57),(23,63,24,69),(29,30,31,33),
        (24,36,26,39),(33,28,36,31),(39,30,41,33),(63,42,66,46),(75,54,78,57),
        (57,51,61,55),(67,60,70,62),(53,65,57,68),(33,52,35,57),(38,61,41,64),
        (52,37,55,40))
    land=patch(p,(24,75,27,78),(26,79,26,79),(23,70,27,75),(19,66,24,71),
        (18,67,22,70),(23,66,28,70),(25,62,32,67),(20,61,27,66),
        (18,57,29,61),(20,53,25,58),(18,48,28,53),(27,48,29,49),(27,51,29,61),
        (26,64,32,69),(31,68,36,73),(34,70,36,73),
        (20,42,24,46),(20,33,29,44),(18,37,22,42),(28,33,31,35),
        (28,29,35,34),(27,24,32,27),(28,26,34,30),(32,24,43,26),(39,24,45,25),
        (42,26,47,29),(41,29,45,33),(32,31,50,34),(35,28,38,34),(38,31,41,36),
        (49,26,51,29),(51,28,56,30),(51,30,54,33),
        (56,32,67,34),(56,34,57,37),(59,36,70,39),(58,38,63,40),
        (65,34,71,43),(61,39,67,46),(59,41,64,48),(58,46,63,55),(63,52,69,57),
        (67,45,70,56),(66,47,72,49),(68,52,76,57),(65,55,72,62),
        (73,51,77,61),(70,61,74,68),(68,67,73,72),(59,70,71,73),(56,66,68,70),
        (56,57,68,65),(56,62,60,69),(46,68,59,73),(44,60,50,68),
        (48,62,56,68),(38,69,46,74),(34,63,51,66),(34,60,42,65),(32,50,42,58),
        (35,54,39,61),(41,54,43,57),
        (33,39,37,46),(32,41,44,44),(35,45,43,48),(37,38,42,41),
        (39,37,55,41),(43,42,55,44),(42,41,45,46),(45,43,51,51),
        (50,45,53,48),(48,50,52,52),
        (61,23,63,29),(62,21,62,22),(60,27,72,29),(69,26,71,28),
        (71,28,76,31),(72,31,75,36),(73,36,76,45),(73,44,77,51))
    # Respect one-way cliff bands. Do not accidentally build a path
    # parallel to the lip which lets a player walk round its end.
    mark(land,False,(20,47,28,47),(48,24,48,30),(37,69,37,74),
        (31,59,33,64),(35,49,43,49),(52,34,55,36),
        (46,30,50,30),(66,44,71,44),(60,30,70,31),(72,34,72,44),(73,49,73,51))
    # Distant crater rim can only be approached via the ice in BW.
    mark(land,False,(71,32,71,38),(71,44,72,50),(74,51,74,51),(57,31,59,31))
    if late:
        mark(land,True,(29,58,36,64),(33,68,40,71),(40,57,59,69),(35,37,60,55),
             (47,32,59,49),(58,29,68,34),(48,48,65,61),(45,35,56,37),
             (54,45,58,52),(28,50,43,53),(62,40,75,52),(68,45,74,58),
             (42,44,44,58),(53,27,61,29),(34,60,60,63),(73,49,76,54),(54,34,57,37))
        # The ship has left. The old central forest is now an open scar.
        mark(green,False,(38,35,58,58),(43,33,55,62),(34,42,61,50))
        mark(dark,False,(34,34,61,63))
        mark(green,True,(37,36,41,39),(36,41,38,43),(37,48,40,51),
            (56,54,61,57),(58,37,61,39),(55,34,59,36),(46,59,50,61))
        mark(land,False,(43,40,44,41),(51,47,53,48),(49,49,51,50),(44,52,46,53),
             (55,41,56,44),(39,48,40,49),(51,57,53,58),(58,60,60,61))
    else:
        # A spring appears at the end of the innermost path. Approach
        # it from the north and the surrounding ridge disappears in snow.
        mark(land,True,(45,45,49,47),(42,46,43,46),(53,36,54,36),
             (49,27,51,30),(38,50,42,53),(75,51,76,53),(59,59,62,61))
        mark(land,False,(46,48,46,49),(47,49,49,50),(50,48,51,50))
        mark(land,True,(48,49,48,49))
        mark(green,False,(43,45,51,52))
        mark(land,False,(48,30,48,35),(33,37,56,37),(53,36,54,36),(56,38,58,44),
             (55,38,55,38),(71,31,71,44),(72,33,72,50),(72,51,74,51),(73,52,77,52),
             (35,49,42,49),(43,47,43,48),(42,49,42,49),(51,48,53,48))
        mark(land,True,(39,38,51,38),(46,49,46,51),(50,51,51,52),
             (50,54,51,60),(50,59,56,60))
    stone=patch(p,(15,18,80,23),(15,22,26,31),(15,30,20,32),
        (15,30,17,71),(17,62,19,66),(28,75,80,81),(14,74,23,80),
        (78,29,80,69),(77,22,82,47),(73,66,78,78),(77,59,79,67),
        (20,42,25,48),(45,24,50,29),(34,45,42,49),(68,41,71,48),
        (55,31,59,36),(56,34,59,37),(72,50,77,53),(36,69,38,73),
        (54,43,57,47))
    if late:
        mark(stone,True,(41,39,46,42),(48,45,54,51),(42,50,48,54),(53,38,57,45),
             (39,48,40,49),(50,57,53,58),(58,60,60,61))
    shores=ndimage.binary_dilation(land,iterations=4)
    stone&=shores
    uplands(p,land,np.zeros_like(land),green,dark,stone)
    p.lane(3,(26,78),(26,69),(22,68),(21,70),(19,70))
    p.lane(2,(26,69),(25,63),(23,60),(23,50),(22,48))
    p.lane(2,(23,50),(28,49))
    p.lane(2,(23,58),(28,58),(28,62),(30,64),(31,69),(34,71),(36,71))
    p.lane(2,(19,53),(19,49),(22,49))
    p.lane(2,(22,46),(22,37),(26,35),(30,34),(30,25),(42,25),(43,27),(47,27))
    p.lane(2,(25,35),(27,40))
    p.lane(2,(31,33),(43,33),(43,25),(47,27))
    p.lane(2,(39,33),(39,36))
    p.lane(2,(42,33),(54,32))
    p.lane(2,(49,27),(52,29),(54,30),(54,33))
    p.lane(2,(56,33),(68,33),(68,43))
    p.lane(2,(57,33),(57,37))
    p.lane(3,(59,37),(64,38),(63,45),(60,47),(60,54))
    p.lane(2,(64,39),(68,40),(68,43))
    p.lane(2,(60,53),(68,54),(68,45),(70,47))
    p.lane(3,(69,54),(74,55),(74,60),(71,61),(71,69),(68,72),(46,71),(45,65))
    p.lane(2,(68,72),(72,72))
    p.lane(2,(69,54),(66,61),(61,63),(58,69))
    p.lane(2,(47,71),(38,71))
    p.lane(2,(59,69),(54,65),(48,65),(48,61))
    p.lane(2,(47,64),(38,64),(37,54),(36,50))
    p.lane(2,(42,66),(42,61),(37,60))
    p.lane(2,(36,48),(36,42),(41,42),(41,39),(50,39),(49,44),(48,48))
    p.lane(2,(62,22),(62,28),(73,28),(74,37),(75,51))
    p.linking([(26,78),(26,69),(19,70),(23,53),(22,48),(28,49),(28,59),(34,71)])
    p.linking([(22,46),(23,37),(30,34),(31,25),(43,25),(47,27),(43,32),(39,36),(35,33)])
    p.linking([(49,27),(52,29),(54,32)])
    p.linking([(56,33),(57,36),(67,33),(68,43)])
    p.linking([(59,37),(63,40),(61,47),(60,53),(68,54),(69,46),(73,56),(72,64),
               (72,72),(58,71),(48,61),(41,71),(38,63),(37,55),(36,50)])
    p.linking([(62,22),(62,28),(73,29),(74,38),(75,51)])
    stairs(p,25,27,75,76)
    stairs(p,61,63,24,25)
    notice(p,24,73,"这座环形山有两层崖壁。上山走西北的小坡，下来时别错过林间的岔道。")
    p.bed("iris",(23,65,24,67),(27,71,28,73),(32,24,34,26),(36,36,38,37),
         (61,27,64,29),(74,32,75,35),(73,63,74,67))
    p.bed("mix",(62,40,64,43),(46,69,50,70),(54,70,55,72),(19,69,23,72),(20,53,23,55))
    def gates(pic):
        mouth(pic,62,21,hue="#cddff5")
        daylight(ImageDraw.Draw(pic),26,79)
    p.depth.append(gates)


@each([232])
def basin(p):
    late=p.region=="b2"
    p.data["name"]="巨人洞窟·陨坑" if late else "巨人洞窟·环林"
    if not late:
        # The innermost shelf needs a way out even after the encounter.
        for x in (50,51):
            if not any(w["at"]==[x,52]for w in p.warps):
                p.warps.append({"at":[x,52],"trigger":"down","source_warp":"ledge_down",
                    "to":{"region":"unova","map":p.data["id"],"at":[x,54],"unova_native":True}})
            p.ports.add((x,52))
            p.reserved.add((x,52))
            p.data["physics"]["ledge"][53][x]=2
        # Emerge into snow at the same point. The first step back is
        # clear and the abyss is crossed on a real, walkable snowfield.
        p.warps[:]=[w for w in p.warps if w.get("source_warp")!="frozen_spring"]
        p.warps.append({"at":[48,49],"trigger":"step","source_warp":"frozen_spring","unova_until":"us_bw_enc_646",
           "to":{"region":"unova","map":"unova_bw_zone_233","at":[48,49],"facing":"up","unova_native":True}})
        p.ports.add((48,49))
        p.reserved.add((48,49))
        landing(p,"giant_chamber",(16,29))
        for w in p.warps:
            if w["to"]["map"]=="unova_giant_chamber":
                w["to"].update(arrival_from=[16,30],facing="up",unova_requires=["us_bw_enc_646"],unova_denied="风雪封住了洞口，先去林子中央的泉眼看看。")
    spring(p,late)
    from .relic import start
    start(p,(26,78))
    if late:
        p.lane(3,(32,66),(42,61),(44,56),(47,54),(47,46),(51,42),(53,37),(56,33),(62,28))
        p.lane(2,(35,62),(37,50),(44,50))
        p.lane(2,(37,54),(44,54))
        p.lane(2,(62,43),(66,51),(68,55))
        p.lane(2,(68,44),(74,43))
        p.lane(2,(52,29),(62,29))
        p.lane(2,(44,55),(53,55),(55,51),(58,51),(60,54))
        p.lane(2,(27,64),(35,64))
        y,x=np.indices(p.dry.shape)
        r=((x-49)/11.5)**2+((y-48)/15.0)**2
        brown=r<1+np.sin(x*4-y*2)*.075
        p.land[brown&p.dry]="sand"
        p.road[brown&(p.road!="")]="sand"
        p.linking([(26,78),(35,64),(38,60),(44,54),(37,50),(47,46),
                   (52,40),(56,33),(62,28),(62,22)])
        p.linking([(68,46),(65,50),(60,53),(55,51),(50,55),(44,55)])
        local(p,42,55,"修复员","雪融掉以后才看到这里的伤痕。我们沿着这圈碎石种了第一批小树。",39,"right")
        def scar(pic):
            scar_tints(p,pic,brown)
            d=ImageDraw.Draw(pic)
            # Shallow curved grooves catch the light. The scoured centre
            # is navigable earth. Its deepest pockets have real rock rims.
            import math
            for i,j in [(47,39),(38,46),(53,53),(44,55),(58,44),(47,60)]:
                for n in range(18):
                    a=i*16+speckle(i,j,n)%53-25
                    b=j*16+speckle(j,i,n)%37-18
                    if p.dry[b//16,a//16] and not p.step[b//16,a//16]:
                        d.ellipse((a-1,b-1,a+2,b+1),fill="#db9e67",outline="#d5905e")
                        d.point((a,b-1),fill="#ffefa7")
            for a,b,start,end in [(40,49,12,258),(47,54,129,266),(60,67,205,367),
                    (79,90,28,135),(92,108,102,235),(116,134,24,124)]:
                for k in range(start,end,2):
                    t=math.radians(k)
                    u=779+int(math.cos(t)*a)
                    v=748+int(math.sin(t)*b)
                    if not p.dry[v//16,u//16] or p.step[v//16,u//16]:continue
                    for j,c in enumerate(("#d6a268","#e7b473","#ffe49c")):
                        d.line((u-2,v+j,u+1,v+j),fill=c)
            for y,x in sorted(zip(*np.where(brown&p.dry&~p.step))):
                x,y=int(x),int(y)
                a=16*x+7;b=16*y+8
                z=speckle(x,y,686)
                if z%6:continue
                dx=(x-48)//2;dy=(y-48)//2
                for j in (0,3):
                    d.line((a-j-dx,b-dy,a-j+dx,b+dy),fill="#c89461",width=2)
                    d.line((a-j-dx,b-dy+1,a-j+dx,b+dy+1),fill="#ffdf91")
            for x,y in ((43,41),(44,40),(51,47),(49,50),(55,43),(39,49),(45,53),(51,58),(60,60)):
                if p.fixed[y,x]:shrub(d,x,y)
        p.depth.append(scar)
    else:
        p.lane(2,(48,47),(45,47),(45,51),(51,51),(51,52))
        p.lane(2,(50,54),(50,59),(56,59),(59,62))
        p.linking([(36,48),(36,42),(41,39),(49,39),(48,48),(51,52)])
        p.linking([(50,54),(50,59),(56,59),(59,62)])
        notice(p,38,51,"越过北边的矮崖，绕到水声最响的地方。大家说，踩上发亮的泉眼就能听见雪山的呼唤。")
        def pool(pic):
            d=ImageDraw.Draw(pic)
            for x,y in [(46,49),(47,49),(49,49),(50,49),(48,50),(47,50),(49,50)]:
                if not p.fixed[y,x]:continue
                a=x*16;b=y*16
                d.rectangle((a,b,a+15,b+15),fill="#668a77")
                d.ellipse((a+1,b+4,a+13,b+14),fill="#a2af92",outline="#546477")
                d.line((a+4,b+6,a+10,b+6),fill="#e0dec1",width=2)
            u=48*16+8;v=49*16+8
            for i,h,k in [(19,11,"#42758b"),(17,10,"#82b8cb"),(14,8,"#b7feee"),(12,6,"#4e9ace"),(6,3,"#305b8e")]:
                d.ellipse((u-i,v-h,u+i,v+h),fill=k)
            d.line((u-4,v-1,u+3,v-1),fill="#eafffc")
            for x,y in ((46,49),(50,49),(47,50),(49,50)):
                vein(d,x,y,"glacier")
        p.depth.append(pool)


@each([233],[])
def whiteout(p):
    # The snow ledge lands on the same coordinate as the old spring.
    # Keep the two real exits and an open return all the way to the south.
    from .tiles import sprite
    p.data.update(name="巨人洞窟·雪封林地")
    p.reserved.discard(p.spawn)
    p.spawn=(48,49)
    p.data["spawn"]=list(p.spawn)
    p.reserved.add(p.spawn)
    landing(p,"bw_zone_231",(23,51))
    next(w["to"]for w in p.warps if w["at"]==[26,79]).update(arrival_from=[23,50],facing="down")
    field=contour(p,(20,35),(25,30),(34,24),(48,25),(61,28),(72,30),(76,37),
        (78,50),(74,62),(67,70),(58,73),(34,72),(27,68),(21,60),(18,42))
    mark(field,True,(62,21,62,27),(60,24,64,30),(23,65,29,70),(24,70,27,77),
        (25,76,27,78),(26,79,26,79),(76,35,77,44),(37,72,47,73))
    # The dark bands are the crowns of trees and boulders still visible
    # where the wind has stripped away the top layer of snow.
    ridges=[(21,39,25,42),(23,42,26,48),(25,45,29,48),(28,45,32,50),
        (28,33,35,35),(31,32,34,37),(36,34,41,36),(41,34,46,39),(37,35,42,38),
        (32,53,39,54),(33,54,35,57),(35,56,41,58),(40,53,43,56),
        (47,61,55,63),(53,58,60,61),(57,57,62,59),(59,54,67,57),
        (64,49,66,55),(68,49,74,51),(72,44,73,49),(69,40,72,44),
        (53,43,58,47),(49,40,55,45),(55,47,59,48),(59,42,61,45),
        (67,31,69,35),(51,31,54,34),(48,31,50,33),(30,61,32,63)]
    mark(field,False,*ridges)
    survey(p,~field,np.zeros_like(field),np.zeros_like(field),np.zeros_like(field))
    p.base="snow";p.path="snowpath";p.land.fill("snow")
    p.land[~field]="snowbank"
    y,x=np.indices(field.shape)
    p.land[field&(((x-48)/7.5)**2+((y-49)/4.9)**2<=1)]="ice"
    for cx,cy,rx,ry in [(27,54,3,6),(36,45,4,2),(42,29,6,2),
             (49,55,4,2),(67,61,4,2),(61,68,6,2),(46,66,8,2),(64,37,4,3)]:
        p.land[field&(((x-cx)/rx)**2+((y-cy)/ry)**2<=1)]="drift"
    p.lane(3,(26,78),(26,67),(30,66),(35,62),(43,61),(46,58),(46,54))
    p.lane(3,(51,53),(56,51),(61,51),(62,48),(63,42),(61,38),(58,35),(62,29),(62,22))
    p.lane(2,(28,65),(33,66),(36,68),(45,69),(61,66),(69,61),(73,55))
    p.lane(2,(26,68),(24,62),(23,51),(26,50),(31,51),(35,48),(35,43),(41,42),(44,45))
    p.lane(2,(35,44),(27,39),(26,34),(32,28),(44,28),(55,30),(63,29))
    p.lane(2,(62,42),(67,38),(71,38),(73,36))
    p.lane(2,(52,49),(56,50))
    p.road[p.road=="snowpath"]="drift"
    p.road[(p.land=="ice")]="ice"
    p.linking([(48,49),(55,50),(61,51),(63,44),(61,38),(58,35),(62,29),(62,22)])
    p.linking([(26,78),(26,68),(35,62),(46,58),(48,49),(35,46),(31,51),(24,60)])
    p.linking([(30,66),(44,69),(60,66),(69,61),(73,55)])
    p.linking([(35,44),(26,35),(33,28),(43,28),(62,29)])
    stairs(p,61,63,24,25)
    stairs(p,25,27,74,75)
    snug(p)
    def shelf(pic):
        # Snow-capped cliff edges trace the collision mask. Intact firs
        # and crystal outcrops are in groups, not randomly amid the trail.
        d=ImageDraw.Draw(pic)
        mask=ndimage.binary_dilation(field,iterations=3)&~field
        for x,y in sorted(coords(mask)):
            a=16*x;b=16*y
            if y+1==p.h or not field[y+1,x]:continue
            z=speckle(x,y)
            for i,c in enumerate(("#576993","#677fb4","#899fd4","#aac9e5","#bbdcee","#dff6fc")):
                j=b+15-i*2
                d.line((a,j,a+15,j),fill=c,width=2)
                if z%3==i%3:d.point((a+z%15,j-1),fill="#fbffff")
            if z%5==0:
                for k in [4,9,13]:
                    d.line((a+k,b+4,a+k,b+5+(z+k)%7),fill="#b9f4ff",width=2)
        from .windbreaks import highland
        highland(p,pic,field,True)
        crown=sprite("res://assets/switch_fields/props/snowtree.png")
        for l,t,r,b in ridges:
            for x in range(l,r,2):
                if x+1>r or speckle(x,t,43)%4==2:continue
                u=x*16+16-crown.width//2;v=(b+1)*16-crown.height
                if field[v//16:b+1,u//16:(u+crown.width+15)//16].any():continue
                pic.paste(crown,(u,v),crown)
        for x,y in ((25,54),(29,51),(36,44),(45,40),(56,36),(51,53),(66,48),(65,60),
                 (62,66),(51,67),(37,66),(35,64),(43,29),(40,43),(69,47),(24,59)):
            if not field[y,x]:continue
            a=x*16;b=y*16
            d.line((a-6,b,a+4,b-4,a+12,b-2,a+24,b-5),fill="#d6dfef",width=2)
            d.line((a-6,b-1,a+4,b-5,a+12,b-3,a+24,b-6),fill="#ffffff",width=2)
        for x,y in ((60,46),(59,47),(53,44),(30,47),(33,50),(54,60),(62,55),(40,35)):
            if p.fixed[y,x] and p.fixed[y-1,x]:crystal(d,x*16+8,y*16+14,20,speckle(x,y))
        for i in range(7):
            a=48*16+8;b=49*16+5
            dx,dy=((4,3),(4,-4),(-4,3),(-2,-4),(0,6),(5,1),(-6,0))[i]
            for j in range(11):
                c=a+dx+speckle(i,j)%7-3;e=b+dy+speckle(j,i)%5-2
                d.line((a,b,c,e),fill="#75a7ce")
                d.line((a,b-1,c,e-1),fill="#e4fbff")
                a,b=c,e
        daylight(d,26,79)
        # The mouth is cut into a tall glacier rather than standing
        # free on level snow. Its shadow ends at the actual threshold.
        for x in range(49,77):
            v=(22+abs(x-62)//4)*16
            u=x*16
            if x in (61,62,63):v=21*16
            for a in range(4):
                top=v-14
                z=speckle(x,a,74)
                d.rectangle((u,top,u+15,v),fill=("#526896","#6e84ad","#8eaadc","#bacee8")[a])
                d.polygon([(u,top),(u+14,top),(u+14,top+3),(u+10,top+7),
                    (u+3,top+6),(u,top+7)],fill=("#95b4d8","#aac9f1","#bddafa","#f5fafd")[a])
                d.line((u+z%9+1,top+5,u+z%9+3,v),fill="#829bc6",width=2)
                if not a:
                    d.line((u,v,u+15,v),fill="#435482")
                    if z%2:crystal(d,u+8,v-2,12,z)
                v=top
        for x in (55,59,65,68):
            crystal(d,x*16+8,21*16+5,21,x)
        mouth(pic,62,21,hue="#b7e4f3")
    p.depth.append(shelf)


def scar_tints(p,pic,brown):
    """Separate compacted earth from the pale paths feeding the basin.
    Roots reach over hard outcrops. Grass and drops retain their outlines."""
    from .groves import foliage
    a=np.array(pic)
    walkable=p.dry&~(p.step|p.encounters|p.wet)
    j,i=np.nonzero(walkable[30:66,32:66].repeat(16,0).repeat(16,1))
    i+=512
    j+=480
    c=a[j,i,:3].astype(np.int32)
    sand=(c[:,0]>c[:,2]+33)&(c[:,1]>c[:,2]+25)&(c[:,0]>=c[:,1]-9)
    radius=np.hypot((i-780)/175.,(j-759)/227.)
    erosion=np.sin(i/16+j/72)+.62*np.cos(j/35-i/27)+.35*np.sin(i/6-j/17)
    relief=radius+.023*erosion
    groove=np.sin(40*relief+.4*erosion)
    grain=np.cos(i/1.6+j*.39)*np.sin(j/1.4-i/3)
    ring=np.where((groove>.85)&(relief<.85),.17,.0)
    strength=np.clip(2.9-2.6*relief+ring+grain*.08,0,1.)
    strength*=sand
    shade=1.-np.clip(4*np.abs(relief-.49),0,1.)
    delta=np.clip(1.+ring+shade*.19+grain*.12,0,1.34)
    c=np.clip(c-strength[:,None]*delta[:,None]*np.array([12,41,36]),0,255)
    a[j,i,:3]=c
    pic.paste(Image.fromarray(a))
    for x,y in ((43,41),(44,40),(50,48),(54,45),(46,52),(41,51),(45,53),(52,58)):
        if not p.fixed[y,x] or not brown[y,x] or (x,y) in p.ports|p.reserved:continue
        tree=foliage("alder" if (x+y)%2 else "linden").resize((15,18),Image.Resampling.NEAREST)
        pic.alpha_composite(tree,(x*16,y*16-2))
