"""Two surveys through Reversal Mountain. Cool springs have a round
blue waymark, the hot galleries a red chevron. The twin thresholds
originally occupied the same tiles on both sides of the mountain.
"""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage
from .districts import district,retire,shop,rail,reopen,local,notice,pickups
from .ascent import mouth,shrub,cairn
from .quarry import scree
from .foothills import uplands
from .pastures import patch
from .habitation import each,exhibit
from .promenades import stairs
from .quays import medallion
from .riverways import mark
from .relic import start,trails,entry,marker
from .karst import rim,snug,steps,block
from .native import coords
from .tiles import speckle
from .east_unova import neighbors

INK="#3c3141"
BLUE="#71daf3"
RED="#f7694f"
SUN="#ffe092"
GREY="#a68b8e"


def split(p,replacements):
    for gate in p.warps:
        key=(gate["to"]["map"],tuple(gate["to"].get("at",())))
        if key in replacements:
            pt=replacements[key]
            gate["at"]=list(pt)
            p.ports.add(pt)
            p.reserved.add(pt)
    assert len({tuple(w["at"])for w in p.warps if w.get("trigger")=="step"})==sum(w["trigger"]=="step" for w in p.warps)


def blaze(d,u,v,hot):
    d.rounded_rectangle((u-7,v-6,u+7,v+6),3,fill=INK,outline="#72534e")
    if hot:
        d.polygon([(u-5,v+4),(u,v-5),(u+5,v+4)],fill=RED)
        d.line((u-2,v+3,u,v-1,u+2,v+3),fill=SUN)
    else:
        d.ellipse((u-4,v-4,u+4,v+4),fill=BLUE)
        d.ellipse((u-2,v-2,u+2,v+2),fill="#327998")
        d.line((u-2,v-2,u-1,v-3),fill="#fffbd7")


def port(pic,x,y,face,hot):
    d=ImageDraw.Draw(pic)
    entry(d,x,y,face,stone=GREY,glow=RED if hot else BLUE)
    dx,dy={"left":(-1,0),"right":(1,0),"up":(0,-1),"down":(0,1)}[face]
    blaze(d,x*16+8+15*dx,y*16+7+15*dy,hot)


def resort_gate(p):
    # The two town exits are in the same cliff face but on distinct
    # treads of the work road. Return to the matching tread in each case.
    split(p,{("unova_b2_zone_542",(26,25)):(5,14)})
    reopen(p,(5,14,7,14))
    p.lane(2,(5,14),(8,14),(8,13),k="dunes")
    p.paving((5,12,7,14))
    p.arrivals.add((6,14))
    # Two narrow shelves on the projected quarry bank were only
    # reachable by entering town from the southern coast. Rejoin
    # the foreman's path, the lower dig and the shore road itself.
    from .districts import fixture
    from .sandstone import fold,agave,boulder
    from .tiles import surface
    from PIL import Image
    reopen(p,(5,6,12,7),(8,7,10,11),(6,10,8,14),(5,15,10,18),
           (7,18,8,23),(5,23,9,26),(6,26,8,31),(11,17,15,19),
           (13,12,16,14),(11,10,13,12),(12,6,15,7),(13,5,14,8),
           (15,14,16,18),(11,26,14,29),(8,26,12,27))
    p.lane(2,(8,12),(8,7),(6,7),(5,7),(5,3),k="dunes")
    p.lane(2,(8,12),(8,17),(7,18),(7,31),k="dunes")
    p.lane(2,(7,26),(13,26),(13,30),k="shell")
    p.lane(2,(8,13),(15,13),k="dunes")
    p.lane(2,(11,24),(11,19),(15,19),(15,14),k="plank")
    p.lane(1,(11,24),(7,24),k="plank")
    p.lane(2,(10,7),(13,7),(13,11),k="dunes")
    p.linking([(6,11),(8,12),(8,7),(5,3),(8,7),(8,18),(7,23),(7,30),
               (7,26),(13,26),(13,30),(11,24),(15,18),(15,13)])
    p.art["field_framing"]={"zoom":1.48,"views":[[7,13,8,8,12],[32,11,9,6,33]]}
    for pt in [(14,11),(15,20),(5,17),(11,17)]:fixture(p,"lantern",*pt,width=1)
    fixture(p,"palm",14,25,width=1)
    local(p,11,7,"工头","清理北面的碎石时，石缝里闪了一下。领到灯的人可以去调查，别靠近铲斗。",36,"down")
    notice(p,10,15,"西边的两条岔道都能穿过反转山。蓝圆标通往地底湖，红三角通往熔岩洞。南边的木栈道去海堤。")
    def pair(pic):
        alt=fold(Image.new("RGBA",pic.size),p,True)
        pic.paste(alt.crop((0,0,17*16,25*16)),(0,0))
        pic.paste(alt.crop((0,25*16,11*16,32*16)),(0,25*16))
        pic.paste(alt.crop((17*16,0,23*16,5*16)),(17*16,0))
        for y in range(2,6):
            for x in range(6,11):pic.paste(surface("dunes",speckle(x,y)%8),(x*16,y*16))
        for x,y in sorted(coords(p.dry)):
            if x<17 and y<=24 and p.road[y,x]=="plank":
                pic.paste(surface("plank",speckle(x,y)%8),(x*16,y*16))
        d=ImageDraw.Draw(pic)
        for y in range(32,92,10):
            for x in (114,154):
                d.line((x,y,x,y+6),fill="#b07c50",width=3)
                d.line((x+1,y+6,x+2,y+7),fill="#ffdb8d")
        for x,y in [(4,7),(9,20),(7,5),(13,21),(12,8),(10,20),(5,29),(15,8)]:
            if p.fixed[y,x]:agave(d,x*16+8,y*16+12,x+y)
        for x,y in [(2,17),(3,9),(4,20),(13,2),(9,29),(11,4)]:
            if p.fixed[y,x]:boulder(d,x*16+8,y*16+14,x+y)
        # Survey truck on the service pad. Its cab and wheel stops
        # fit between the two walkable approaches to the hidden stone.
        l,t=6*16,3*16
        d.rounded_rectangle((l+2,t+22,l+74,t+46),7,fill="#8d5a49")
        d.rectangle((l+4,t+21,l+74,t+38),fill="#644c50",outline=INK,width=2)
        d.rounded_rectangle((l+4,t+7,l+29,t+34),4,fill="#d58837",outline=INK,width=2)
        d.rectangle((l+5,t+15,l+25,t+24),fill="#527088",outline=INK,width=2)
        d.line((l+7,t+20,l+16,t+16,l+23,t+16),fill="#91d8df",width=2)
        d.rectangle((l+4,t+6,l+29,t+14),fill="#f3bb46",outline="#724144")
        d.line((l+6,t+8,l+27,t+8),fill="#fff7a8",width=2)
        d.rectangle((l+32,t+5,l+75,t+33),fill="#daa14a",outline=INK,width=2)
        d.rectangle((l+35,t+8,l+72,t+21),fill="#7b5653",outline="#fbd570",width=2)
        for j in [39,51,65]:boulder(d,l+j,t+21,j)
        for j in range(36,73,6):d.line((l+j,t+23,l+j,t+30),fill="#956342",width=2)
        for j in (16,50,65):
            for k,c in [(8,INK),(6,"#4c4954"),(4,"#b7b1a5"),(2,"#7f6259")]:
                d.ellipse((l+j-k,t+37-k,l+j+k,t+37+k),fill=c)
        for y,hot in [(11,False),(14,True)]:
            # A marked sill points left; a full height entrance above
            # the bottom step would cover the next vent's return lane.
            v=y*16+8
            for r,tint in [(19,"#654236"),(17,"#a96d49"),(14,"#e5aa73"),(11,"#614441"),(9,"#242131")]:
                d.rounded_rectangle((77-r,v-r-3,96,v+r-1),r-1,fill=tint)
            d.rectangle((76,v-9,94,v+7),fill="#242131")
            for j in range(3):
                u=84+j*4
                d.rectangle((u,v-8,u+2,v+7),fill="#a77258")
                d.line((u+2,v-8,u+2,v+7),fill="#ffdda4")
            for u in (88,93):
                d.line((u+2,v-4,u-1,v,u+2,v+4),fill="#fff4da",width=2)
            blaze(d,71,v-1,hot)
        # The deck approaches the lower ledge on the level, never
        # through a railing or the sign that points to the seawall.
        u,v=12*16+8,24*16+8
        d.rectangle((u-2,v-1,u+2,v+7),fill="#7d5843",outline=INK)
        d.rectangle((u-7,v-8,u+7,v+2),fill="#59818c",outline=INK)
        d.line((u-4,v-5,u,v-1,u+4,v-5),fill="#fff8df",width=2)
    p.depth.append(pair)
    stairs(p,7,8,19,20)
    stairs(p,8,9,8,9)
    from .promenades import beach
    p.existing((11,25,18,31),(16,24,18,25))
    beach(p,(16,28),(11,26,17,31),(10,26,10,27),(15,25,17,25))
    # A low foredune where the work yard ends and the beach begins.
    def bank(pic):
        d=ImageDraw.Draw(pic)
        for x in range(10,17):
            d.line((x*16,408,x*16+15,408),fill="#795643",width=2)
            d.line((x*16,406,x*16+15,406),fill="#e9b26c",width=2)
            d.rectangle((x*16+1,401,x*16+5,412),fill="#a67557",outline="#805849")
            d.line((x*16+2,402,x*16+4,402),fill="#ffe7a4")
        for i in (11,12,15):agave(d,16*i+6,410,i)
    p.depth.append(bank)
    reopen(p,(45,18,46,20))
    beach(p,(38,22),(45,18,51,20),(47,17,51,17))
    p.keep[15:18,45:60]=False
    p.square("promenade",(47,15,51,16),(52,16,59,17))
    p.paving((47,15,51,16),(52,16,59,17))
    stairs(p,47,51,16,17)
    rail(p,"fence",(46,16,46,16),(52,15,59,15))
    p.keep[16:18,60:64]=False
    p.square("promenade",(60,16,63,17))
    p.paving((60,16,63,17))
    # The beach and the bay are a single walkable shore.
    # The actual cross-region wharf is on the higher deck.
    p.linking([(6,11),(8,13),(6,14)])


@district("b2","reverse")
def exterior(p):
    retire(p,"c83b27")
    for actor in p.data["unova_cast"]:
        if actor["script"]==7115:
            p.reserved.discard(tuple(actor["at"]))
            actor["at"]=[39,12]
    split(p,{("unova_b2_zone_537",(25,26)):(18,6),("unova_b2_zone_541",(8,14)):(24,18),
             ("unova_b2_zone_541",(12,7)):(33,14)})
    p.arrivals.update([(18,7),(24,19),(34,14)])
    start(p,(4,18))
    p.data["name"]="反转山·山路镇一侧"
    # Follow the contour of the old ash path. Its first branch leads to
    # two recessed northern adits, the other turns past the ridge house.
    land=p.dry.copy()
    mark(land,True,(0,16,9,20),(8,13,10,22),(10,20,17,23),(14,20,20,22),
         (17,18,21,22),(17,11,20,17),(17,8,20,12),(13,7,19,8),(18,6,18,6),
         (19,17,21,23),(19,22,29,24),(24,18,24,18),(24,19,29,23),
         (25,24,31,25),(28,25,34,26),(30,26,40,27),(37,23,40,27),
         (37,17,39,24),(38,17,45,18),(40,17,45,22),(33,14,39,14),
         (34,11,36,12),(36,12,38,14),(37,13,38,18),(33,14,35,15),
         (37,11,39,12),(38,12,39,13),(38,17,41,17),(41,21,45,24))
    mark(land,False,(20,6,20,8),(15,9,16,10),(23,17,28,17),
         (31,7,32,17),(40,9,47,15),(39,16,41,16),(45,16,47,16))
    mark(land,True,(43,16,43,16))
    # Retain the two trainers and the pickups, including the shelf to
    # the northwest of the house. The single open tile below each mouth
    # is the return landing, never part of the neighbouring trigger.
    for x,y in p.reserved|p.arrivals:
        if p.inside((x,y)):land[y,x]=True
    ash=patch(p,(0,0,39,20),(13,14,31,22),(22,0,56,12),(30,13,37,23),
              (14,25,39,31),(0,0,22,13),(22,20,24,21))
    water=patch(p)
    green=patch(p,(3,11,8,14),(2,14,5,15),(3,15,4,17),(6,13,10,14),
         (10,21,16,24),(13,20,15,21),(24,23,31,26),(28,25,35,26),
         (35,26,37,27),(41,22,45,24),(42,25,44,27),(44,20,46,21))
    dark=patch(p,(4,11,7,13),(14,22,16,24),(28,24,31,25),(43,23,45,25))
    woods=~patch(p,(40,11,46,16),(38,16,41,16),(44,16,47,17),(40,22,40,22))
    uplands(p,land,water,green,dark,ash,woods)
    p.art["field_framing"]={"zoom":1.58,"views":[[16,7,9,6,45],[43,17,8,6,50]]}
    p.lane(3,(0,18),(8,18),(9,20),(19,20))
    p.lane(2,(18,21),(18,13),(18,8),(14,8),(14,6))
    p.lane(2,(18,8),(18,6))
    p.lane(1,(13,11),(17,11))
    p.lane(2,(20,20),(20,22),(26,22),(26,19))
    p.lane(2,(24,21),(24,18))
    p.lane(2,(26,18),(26,22),(29,25),(32,26),(38,26),(38,17),(43,17))
    p.lane(2,(37,18),(37,12),(34,12),(34,11))
    p.lane(2,(33,11),(35,11))
    p.lane(2,(33,14),(38,14))
    p.lane(2,(43,17),(43,21))
    p.square("trail",(13,7,18,8),(24,19,28,20),(37,16,38,19),(43,16,43,16))
    shop(p,"haunt",43,16,depth=2,width=5)
    stairs(p,17,20,13,14)
    stairs(p,37,39,20,21)
    p.bed("iris",(2,15,4,16),(8,21,9,23),(20,15,21,17),(29,20,30,22),(37,23,39,24),
          (40,17,41,20),(44,17,46,18),(44,26,46,27))
    p.bed("mix",(6,16,7,17),(11,22,13,24),(16,11,17,12),(42,21,45,22))
    rail(p,"iron",(40,16,41,16),(45,16,46,16))
    notice(p,12,19,"北坡的蓝圆标通地底湖，红三角通熔岩洞。沿着有草的南坡往东走是陌生人之家。")
    notice(p,16,7,"两条通道都往东通涟漪镇。第一次来，先走左边蓝圆标的洞，在横道西口找白露。")
    notice(p,29,20,"南坡两条支道通向山腹。看见岔口后向北走可回主洞，往东通往旧宅外的小平台。")
    notice(p,45,18,"陌生人之家　朝东的窗户常年亮着灯，却没人去换过灯芯。")
    def ridge(pic):
        # Blend the top ledges with the rock faces under the same
        # mountain. Keep the cliff rock behind, not over, the door art.
        heights=ndimage.distance_transform_cdt(p.fixed&ash,metric="chessboard")
        scree(pic,p,heights,False)
        d=ImageDraw.Draw(pic)
        for x,y,hot in [(14,6,False),(18,6,True),(27,18,False),(24,18,True)]:
            mouth(pic,x,y,hue="#db9062" if hot else "#b9caca")
            blaze(d,x*16+8,y*16-16,hot)
        for y,hot in [(11,False),(14,True)]:port(pic,33,y,"left",hot)
        cairn(d,11*16+7,16*16+12)
        for x,y in [(21,11),(10,15),(15,18),(23,20),(31,22),(40,13),(40,14),(40,15)]:
            if p.fixed[y,x]:shrub(d,x,y)
    p.depth.append(ridge)
    p.linking([(0,18),(10,20),(18,20),(18,14),(18,8),(14,7),(18,7)])
    p.linking([(18,20),(20,22),(24,19),(27,19),(26,22),(31,26),(38,26),
               (38,17),(43,17),(38,17),(34,14),(34,11)])



def create():
    # A single, narrow house marker used to cover both the approach
    # and half of the lane by the ridge. Two full storeys plus two
    # dormers and a recessed porch occupy a five-tile foundation.
    from .bungalows import FOLDER
    from PIL import Image
    pic=Image.new("RGBA",(86,110))
    d=ImageDraw.Draw(pic)
    dark="#322c46"
    dim="#584e5d"
    wood="#836459"
    floor="#ad8260"
    light="#dab482"
    roof="#465065"
    trim="#8490a1"
    def panel(a,b,c,e,col,edge=dark):
        d.rectangle((a,b,c,e),fill=col,outline=edge)
    def casement(x,y,lit=False):
        panel(x-6,y-12,x+6,y+2,dim)
        d.ellipse((x-6,y-16,x+6,y-7),fill=dim,outline=dark)
        d.ellipse((x-4,y-14,x+4,y-5),fill=SUN if lit else dark)
        panel(x-4,y-10,x+4,y,SUN if lit else dark,None)
        if lit:panel(x-3,y-9,x-1,y-1,"#fff7b3",None)
        d.line((x,y-14,x,y+1),fill=wood)
        d.line((x-5,y-7,x+5,y-7),fill=wood)
        panel(x-7,y+1,x+7,y+4,light)
    d.rounded_rectangle((0,96,85,109),5,fill="#161b376e")
    panel(10,14,16,38,wood)
    panel(8,11,18,16,dim)
    panel(6,36,79,105,wood)
    for v in range(42,100,5):
        d.line((8,v,77,v),fill=floor,width=3)
        d.line((8,v-1,77,v-1),fill="#bd9570")
    for a in (7,25,58,74):
        panel(a,41,a+4,102,dim)
        d.line((a+1,43,a+1,101),fill=light)
    for a in (17,67):
        casement(a,62,a==67)
        casement(a,94)
    for v in [65,98]:
        panel(4,v,81,v+6,dim)
        d.line((5,v+1,80,v+1),fill=light)
        for a in range(7,81,7):d.line((a,v+2,a,v+4),fill=wood,width=2)
    for j in range(8):
        y=12+j*4
        a=13-j
        panel(a,y,85-a,y+5,roof)
        d.line((a+1,y+1,84-a,y+1),fill=trim)
        for x in range(a+4,85-a,7):d.line((x,y+2,x+1,y+3),fill="#31364a")
    for c,w,base in [(16,13,43),(69,13,43),(43,19,51)]:
        h=w*2
        panel(c-w+4,base-16,c+w-4,base,dim)
        d.polygon([(c-w,base-11),(c,base-h-10),(c+w,base-11)],fill=wood,outline=dark)
        for j,tone in enumerate([dark,trim,roof,roof,dark]):
            d.line((c-w-2,base-9+j,c,base-h-11+j,c+w+2,base-9+j),fill=tone)
        panel(c-1,base-h-14,c+1,base-h-9,dim)
        casement(c,base-5)
        d.line((c-w+5,base-1,c+w-5,base-1),fill=light)
    panel(29,48,57,104,dim)
    for x in (35,50):casement(x,63)
    panel(30,70,55,103,wood)
    panel(34,79,51,105,dark)
    panel(36,79,49,104,"#493747")
    panel(38,81,47,88,"#312f44")
    d.line((43,82,43,87),fill=wood)
    panel(46,93,48,94,SUN,None)
    for j in range(3):
        panel(27-j*2,68+j*3,58+j*2,71+j*3,roof)
        d.line((28-j*2,69+j*3,57+j*2,69+j*3),fill=trim)
    for x in [27,55]:
        panel(x,75,x+4,102,wood)
        panel(x-1,98,x+5,104,dim)
        d.line((x+1,77,x+1,96),fill=light)
    for v in [103,106]:
        panel(32,v,53,v+3,dim)
        d.line((33,v+1,52,v+1),fill="#b3a599")
    for a,b,h in [(8,47,13),(79,67,9),(22,92,6),(33,52,4)]:
        for j in range(h):
            u=a+speckle(a,j)%7-4
            v=b+j*3
            d.ellipse((u-3,v-3,u+2,v+2),fill="#527467",outline="#344747")
            d.line((u-1,v-2,u+1,v-2),fill="#9caa6a")
    pic.save(FOLDER/"town_haunt.png")


NAMES=("西坡入口","采样室","主洞","火山口","南坡岔道","东坡出口")
PARTS=("approach","pocket","main","hearth","terrace","east")
FACING={(29,4):"right",(25,27):"down",(27,6):"up",(21,25):"left",
        (4,9):"left",(8,57):"down",(78,46):"down",(40,49):"up",
        (62,29):"right",(91,9):"right",(10,25):"down",(8,2):"up",
        (13,7):"right",(8,15):"down",(21,4):"left",(27,25):"right"}


def main_floor(p,hot):
    # Several isolated floor strips in the matrix lay between the old
    # overpass and the lake. Keep the shore navigable without Surf and
    # give the eastern cut an exit in *both* surveys.
    land=p.dry.copy()
    water=p.wet.copy()
    if hot:
        mark(land,True,(79,18,81,34),(78,23,82,27),(71,39,79,40),
             (74,38,76,41),(39,16,39,16),(57,32,57,32),(87,57,87,57),
             (26,9,29,11),(28,11,31,12),(30,12,33,13),(32,11,35,12),
             (34,9,36,11),(36,9,39,10),(32,13,33,16),(32,15,39,16),
             (59,37,61,48),(60,45,64,48),(64,46,68,47))
    else:
        mark(land,True,(61,28,65,30),(65,29,70,30),(59,38,61,47),
             (56,38,60,40),(64,29,65,32),(19,7,22,9),(21,6,25,7),
             (24,5,28,6),(27,6,30,8),(30,7,32,8),(46,9,49,12),
             (49,11,53,12),(52,10,54,12))
        # The old lakes were lines of water isolated in black tiles.
        # Join unlike shores around a rock outcrop in each basin.
        mark(water,True,(29,17,46,20),(31,15,35,23),(34,18,44,22),
             (32,21,35,24),(36,21,39,25),(40,20,43,23),(44,18,47,20),
             (55,22,72,26),(58,21,65,27),(62,21,73,23),(68,23,73,27),
             (13,34,21,39),(16,32,21,40),(11,36,21,38),(19,31,22,36),
             (13,39,17,40),(31,43,47,47),(33,42,37,46),(35,46,45,48),
             (43,44,48,46),(27,46,32,47))
        mark(water,False,(35,20,36,21),(63,23,64,24),(16,36,17,36),(39,44,41,45))
        water&=~land
        p.wet=water
        p.sail((28,19),(31,20),(34,23),(39,18),(47,19),(48,19))
        p.sail((55,20),(59,23),(67,25),(71,26),(71,28))
        p.sail((17,33),(18,36),(13,37),(15,39),(17,41))
        p.sail((29,48),(36,47),(45,44),(48,46),(49,47))
    p.wet=water
    p.fixed=~(land|water)
    p.hard=coords(p.fixed|water)
    p.dry=land
    p.step=p.encounters=(land|water)&~patch(p,*[(x,y,x,y)for x,y in p.ports])
    ph=p.data["physics"]
    ph["collision"]=p.fixed.astype(int).tolist()
    ph["water"]=water.astype(int).tolist()
    ph["grass"]=p.encounters.astype(int).tolist()
    ph["phenomena"]=["".join(r)for r in np.where(water,"4",np.where(p.encounters,"2","0"))]
    assert ndimage.label(p.dry)[1]==1,p.id
    assert not (p.reserved & coords(p.wet)),(p.id,p.reserved & coords(p.wet))
    if not hot:p.data["unova_staging"]={"u2_reverse":{"story":[8,9]}}
    neighbors(p,{(80,8):("地质队员","往东走是涟漪镇。往下绕过熔岩池是火山口。" if hot else "这条路直通涟漪镇。沿南边的岩壁走，还有一间能采到水之宝石的小洞。")})
    trails(p,[(5,9),(15,9),(26,9),(39,9),(61,9),(78,9),(90,9)],
           [(7,10),(7,22),(6,36),(7,48),(8,56),(22,57),(40,55),(40,50)],
           [(40,55),(60,55),(69,54),(81,56),(88,56)],
           [(66,10),(66,19),(50,19),(71,19),(71,35),(68,43),(69,51),(60,47),(60,32)],
           [(80,10),(80,17),(80,35),(78,44),(78,45)])
    if hot:p.linking([(60,32),(61,29),(59,20)])
    else:p.linking([(60,32),(65,29),(71,29)])


def hot_pools(p,part):
    shape=(
        [(16,10,21,13),(18,9,20,13),(18,17,22,20),(16,17,19,18),
         (27,19,29,24),(29,20,30,22),(26,10,30,14)],
        [(5,10,7,12),(7,12,9,14),(10,15,16,17),(13,14,20,16),(14,17,20,19),
         (18,18,20,24),(19,25,20,26)],
        [(12,13,19,17),(15,14,21,15),(14,16,17,19),(20,12,24,14),(25,12,28,15),
         (29,14,31,19),(31,17,36,22),(33,19,38,23),(38,18,46,21),(41,16,44,22),
         (40,23,42,24),(43,18,47,20),(13,33,21,40),(12,35,15,38),(19,31,22,42),
         (21,34,25,38),(54,23,56,27),(50,24,54,26),(48,22,52,25),
         (62,24,67,26),(65,22,69,25),(64,27,69,35),(62,33,66,36),
         (73,30,77,34),(72,34,76,36),(72,21,75,23),(75,22,77,28),(35,43,47,47),
         (32,45,37,46),(36,46,44,48),(44,44,48,46),(27,46,32,47),
         (48,50,57,52),(50,53,53,54),(52,51,58,53),(85,10,91,15),(84,13,87,18)],
        [(6,6,13,9),(7,5,10,9),(5,9,6,16),(14,9,16,15),(15,11,17,13),(5,16,8,20),
         (7,18,8,21),(12,17,15,20),(13,16,15,18),(13,19,14,22)],
        [(4,5,6,7),(5,8,6,11),(10,10,13,13),(10,12,11,14)],
        [(17,6,21,9),(19,8,22,13),(20,13,21,17),(27,18,30,23),(28,16,29,18)]
    )[part]
    melt=patch(p,*shape)&p.fixed
    for x,y in p.ports:
        melt[y-1:y+2,x-1:x+2]=False
    # Skip one-tile sparks left behind closed walls after masking.
    groups,count=ndimage.label(melt)
    if count:melt&=(np.bincount(groups.ravel())[groups]>1)
    # Recess the molten surface below a two-pixel rim. A few clinker
    # rafts and glowing seams follow the flow rather than a tile grid.
    return melt


def molten(pic,melt):
    from PIL import Image
    y,x=np.where(melt)
    l,t,r,b=int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)
    mask=np.repeat(np.repeat(melt[t:b,l:r],16,0),16,1)
    y,x=np.indices(mask.shape)
    depth=ndimage.distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]
    distortion=1.4*np.sin(x*.31+y*.13)+1.8*np.cos(y*.4-x*.09)
    current=np.cos((x+1.4*distortion)*.09)+np.sin(.32*y+.5*distortion)+np.sin((x-y)*.15)
    edge=depth+distortion
    palette=["#3f2532","#6f3337","#a13c2a","#d34a24","#ee6522","#f98b23","#ffb436","#ffec71"]
    tone=np.select([edge<.4,edge<2,edge<3,edge<5,current<-1.86,current<-1,current<.1,current<1.35,current<2.25],[0,1,3,6,1,2,3,4,5],default=6)
    tone[(current>2.65)&(edge>4)]=7
    base=np.array(pic.crop((l*16,t*16,r*16,b*16)))
    ramps=np.array([tuple(bytes.fromhex(c[1:])) for c in palette],dtype="uint8")
    base[mask,:3]=ramps[tone[mask]]
    pic.paste(Image.fromarray(base),(l*16,t*16))


def mainline(pic,p,hot):
    # Travellers can identify the east gallery in either direction even
    # without relying on red/blue. White arrows point to the coast.
    d=ImageDraw.Draw(pic)
    for x in (12,21,36,44,56,72,84):
        y=9
        if not p.dry[y,x] or (x,y) in p.reserved:continue
        u=x*16+8;v=y*16+10
        for i in (-4,1):
            d.line((u+i-2,v-4,u+i+2,v,u+i-2,v+4),fill="#684548",width=3)
            d.line((u+i-2,v-5,u+i+2,v-1,u+i-2,v+3),fill="#fff1d1",width=2)
    for x,y in [(13,7),(47,7),(72,7),(86,7)]:
        if p.fixed[y,x]:blaze(d,16*x+8,16*y+9,hot)


def vent(pic,p,hot):
    d=ImageDraw.Draw(pic)
    x,y=10*16+8,13*16+6
    for r,c in [(38,"#362533"),(35,"#aa6953"),(33,"#5b4650"),(29,"#322330"),
                (26,"#df5d27" if hot else "#3e769c"),(23,"#ffbd3e" if hot else "#90e9f8"),(21,"#673e38"),
                (19,"#8e6051"),(17,"#bb8658")]:
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    for i in range(10):
        a=x+round(np.cos(.2+i*np.pi/5)*32)
        b=y+round(np.sin(.2+i*np.pi/5)*32)
        d.ellipse((a-3,b-3,a+3,b+4),fill="#af7460",outline="#362533")
        d.line((a-1,b-2,a+1,b-2),fill="#fbd683")
    d.rectangle((x-19,y-18,x+19,y+45),fill="#99604a")
    for i in range(-15,45,7):
        d.line((x-18,y+i,x+18,y+i),fill="#d09563",width=2)
        d.line((x-18,y+i+2,x+18,y+i+2),fill="#744c42")
    d.polygon([(x-10,y-4),(x,y-17),(x+10,y-4)],outline="#ffd464",width=2)
    for i in (-20,20):
        d.line((x+i,y-17,x+i,y+36),fill="#593842",width=3)
        d.line((x+i,y-17,x+i,y+36),fill="#eda259")


def survey(d,x,y,hot):
    """Faceted samples from the red and blue drifts sit in a bolted wall tray."""
    ink="#2a1c32"
    core,mid,light=("#a83932","#fa6c39","#ffed87") if hot else ("#334c94","#22afdc","#a2fffe")
    u=x*16+8;v=y*16+13
    d.rectangle((u-20,v-6,u+20,v+2),fill="#67424b",outline=ink)
    d.line((u-18,v-5,u+18,v-5),fill="#ebc886")
    for i in (-16,16):
        d.rectangle((u+i-2,v-7,u+i+2,v+2),fill="#787585",outline=ink)
        d.point((u+i,v),fill="#fbefd0")
    for a,h,lean in ((-9,10,-3),(9,12,3),(0,18,1)):
        k=u+a;top=k+lean;b=v-5
        d.polygon([(k-4,b),(top-4,b-h+5),(top,b-h),(top+4,b-h+4),(k+4,b),(k,b+2)],fill=core,outline=ink)
        d.polygon([(k-2,b),(top-3,b-h+5),(top,b-h+2),(top+1,b-h+5),(k,b+1)],fill=mid)
        d.line((k-2,b-2,top-3,b-h+5,top,b-h+2,top+2,b-h+4),fill=light)
        d.point((top,b-h+2),fill="#ffffff")


def firelight(pic,p,pool):
    # Cast the light over land only, never across a cavern or an entrance.
    from PIL import Image
    depth=ndimage.distance_transform_edt(~pool.repeat(4,0).repeat(4,1))
    strength=Image.fromarray(np.clip(100-11*depth,0,94).astype("uint8"))
    a=np.array(pic)
    glow=np.asarray(strength.resize(pic.size,Image.Resampling.BILINEAR))
    cells=p.dry.repeat(16,0).repeat(16,1)&(glow>6)
    alpha=glow[cells,None]/255.
    a[cells,:3]=a[cells,:3]*(1-alpha)+np.array([255,99,35])*alpha
    pic.paste(Image.fromarray(a))


@each([],list(range(531,543)))
def tunnels(p):
    zone=int(p.id.split("_")[-1])
    hot=zone>=537
    part=(zone-531)%6
    name=("熔岩洞" if hot else "地底湖")
    p.data["name"]="反转山·"+name+NAMES[part]
    # The second branch now has its own permanent trailheads and loot.
    p.data.update(reversal_branch=PARTS[part],unova_technical=False,unova_technical_reason="")
    p.art["field_framing"]={"zoom":1.6 if part==2 else 1.83}
    p.rural=True
    spots=((25,25),(24,25) if hot else (26,7),(6,9),(10,22),(8,4),(24,5))
    returns={537:{(25,27):[18,7]},541:{(13,7):[34,14],(8,15):[24,19]},542:{(27,25):[6,14]}}
    for w in p.warps:
        at=tuple(w["at"])
        if at in returns.get(zone,{}):w["to"]["at"]=returns[zone][at]
    start(p,spots[part])
    flights=[]
    if part==0:
        trails(p,[(25,26),(25,15),(16,15),(25,15),(25,7),(28,4)])
        flights=[(24,20,26,22),(23,10,27,11)]
    elif part==1:
        if hot:trails(p,[(22,25),(24,20),(24,12),(15,11),(12,8),(7,6)])
        else:trails(p,[(27,7),(25,10),(19,10),(12,10),(13,15)])
    elif part==2:
        main_floor(p,hot)
        flights=[(7,17,8,19),(65,14,66,16),(39,51,41,52)]
    elif part==3:
        trails(p,[(10,24),(10,15),(9,13),(10,16),(7,16),(7,10),(13,10),(13,16),(10,16)])
        flights=[(9,18,11,20)]
    elif part==4:
        trails(p,[(8,3),(8,7),(12,7),(8,7),(8,14)])
        flights=[(7,10,9,11)]
    else:
        trails(p,[(22,4),(23,9),(26,10),(26,15),(25,20),(26,25)])
        flights=[(24,20,26,22)]
    snug(p)
    if part==5:p.art["camera_bounds"][0]=14*16
    if part==1:
        sample=11 if hot else 13
        exhibit(p,sample,5,"红晶样本的底部变成了玻璃。采集记录上写着，北边的高温裂口刚刚结出一批新晶体。" if hot else
                "蓝晶样本上挂着水珠。石板上刻着一幅旧水位图，脚下这条隧道曾经也在湖底。")
    p.land.fill("cave")
    p.base=p.path="cave"
    p.habitat={}
    theme="lava" if hot else "slate"
    pool=hot_pools(p,part) if hot else p.wet
    points=[]
    for x,y in sorted(coords(pool)):
        if speckle(x,y,29)%12==1:points.append([x,y])
    if part==3:points+=[[8,13],[12,13]]
    if points:p.art["thermal_springs"]={"hot":hot or part==3,"points":points}
    def cavern(pic):
        rim(pic,p,theme)
        d=ImageDraw.Draw(pic)
        if hot:
            gap=ndimage.distance_transform_cdt(~(p.dry|pool),metric="chessboard")
            for x,y in sorted(coords((gap>0)&(gap<4)&~ndimage.binary_dilation(p.dry))):
                pic.paste(block(theme,speckle(x,y)%23,y+1<p.h and pool[y+1,x],int(gap[y,x])),(x*16,y*16))
            molten(pic,pool)
            firelight(pic,p,pool)
        if part==1:survey(d,sample,5,hot)
        for l,t,r,b in flights:
            assert p.dry[t:b+1,l:r+1].all(),(p.id,l,t,r,b)
            steps(d,l,t,r,b)
        if part==2:mainline(pic,p,hot)
        if part==3:vent(pic,p,hot)
        for w in p.warps:
            x,y=w["at"]
            port(pic,x,y,FACING[x,y],hot)
    p.depth.append(cavern)
    if part==0:marker(p,21,7,"往东穿过横道就能到涟漪镇。地底湖入口有研究员等候。")
    if part==1:
        if hot:marker(p,21,20,"熔岩冷却，凝出红色晶体。往西北方找找，也许能在岩壁边发现火之宝石。")
        else:marker(p,24,13,"古老的岩层里有深蓝色的结晶。留心东南角的小石堆。")
    if part==2:
        marker(p,14,7,"白色箭头指向涟漪镇。西侧岔路通向山谷。贴着南侧岩壁向东走，可以从下方接近火山口。")
        marker(p,42,50,"北侧为火山口。南侧外环往西绕回旧宅，往东通向采样室。")
        marker(p,77,11,"往东，涟漪镇。往西，山路镇。沿着岔道往南走可以到下层。")
    if part==3:marker(p,8,18,"不时从岩石深处传来震动。石台中央有一处可以嵌入火山镇石的凹槽。")
    if part==4:marker(p,6,6,"北方通山腹，东方是旧宅外的小平台，南方通山路镇一侧的坡道。")
    if part==5:marker(p,24,13,"沿阶梯下山，转向东就是涟漪镇。")
