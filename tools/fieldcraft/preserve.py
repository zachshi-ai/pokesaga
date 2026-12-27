"""Permission flight. The pilot waits on the shore by the floats.
The wetland meadow lies at the far end of the survey circuit rather
than on the landing strip. Three shoreline caches require Surf.
"""
from PIL import ImageDraw
from .districts import district,notice,rail,local
from .pastures import patch,contour,grove,reeds
from .riverways import mark
from .relic import start
from .trailers import streams
from .karst import snug
from .tiles import speckle,surface
from .native import coords

NAVY="#243850"
OCEAN="#327288"
SKY="#94d3d6"
YELLOW="#e9ae34"
GOLD="#ffdf7a"
IVORY="#fff6d9"
WING="#9bafb4"


def floats(d,x,y):
    u=16*x+8
    v=16*y+10
    for side in (-1,1):
        a=u+side*18
        d.rounded_rectangle((a-5,v-48,a+5,v),5,fill=NAVY)
        d.rounded_rectangle((a-4,v-47,a+4,v-3),4,fill=WING)
        d.line((a-2,v-44,a-2,v-7),fill=IVORY,width=2)
        d.line((a,v-10,u,v-20),fill=NAVY,width=3)
        d.line((a,v-41,u,v-34),fill=NAVY,width=3)
        def sidewall(points,c):
            d.polygon([(u+side*i,v+j) for i,j in points],fill=c,outline=NAVY)
        sidewall([(1,-56),(19,-54),(21,-49),(2,-49)],YELLOW)
        sidewall([(2,-39),(50,-32),(54,-29),(54,-22),(3,-23)],IVORY)
        sidewall([(43,-33),(51,-32),(54,-29),(54,-22),(43,-22)],YELLOW)
        d.line((u+side*32,v-32,u+side*32,v-24),fill=WING)
        d.line((u+side*4,v-28,u+side*40,v-26),fill=GOLD,width=3)
        d.line((u+side*5,v-24,u+side*42,v-24),fill=WING)
    d.polygon([(u-3,v-63),(u+3,v-63),(u+8,v-30),(u+8,v-10),(u+3,v-5),
               (u-3,v-5),(u-8,v-10),(u-8,v-30)],fill=IVORY,outline=NAVY)
    d.rounded_rectangle((u-3,v-66,u+3,v-49),3,fill=GOLD,outline=NAVY)
    d.rounded_rectangle((u-6,v-30,u+6,v-15),4,fill=OCEAN,outline=NAVY)
    d.line((u-4,v-19,u-4,v-26,u-1,v-28),fill=SKY,width=2)
    d.line((u,v-29,u,v-15),fill=IVORY)
    d.line((u-6,v-23,u+6,v-23),fill=IVORY,width=2)
    d.rectangle((u-7,v-12,u+7,v-9),fill=YELLOW,outline="#92613a")
    d.line((u-11,v-6,u+11,v-6),fill=NAVY,width=3)
    d.ellipse((u-3,v-9,u+3,v-3),fill=GOLD,outline=NAVY)


@district("b2","b2_zone_584")
def wetland(p):
    p.rural=True
    p.data["street_disjoint"]=True
    start(p,(19,36),[(24,37),(24,39),(23,41),(41,35),(20,35),(25,43)])
    land=contour(p,(17,19),(24,16),(28,23),(26,28),(29,34),(27,43),(30,52),
                 (28,56),(20,56),(19,47),(16,43),(17,38),(16,35),(14,34),(14,25))
    land|=contour(p,(27,45),(36,44),(38,39),(35,34),(39,30),(41,25),(45,24),
                 (46,30),(49,34),(47,41),(46,45),(48,50),(43,54),(34,57),
                 (26,56),(27,51),(35,53),(42,50),(43,44),(39,44),(35,46),(27,47))
    mark(land,True,(37,32,45,39),(41,38,44,44),(32,31,38,34),(33,33,36,37),
         (28,45,37,46),(27,53,35,55),(37,51,43,52),(40,48,44,52),
         (36,39,39,44),(25,31,27,46),(17,35,22,39),(13,10,16,13),
         (15,11,18,12),(43,11,46,14),(41,12,45,14),(31,17,35,21),(32,19,37,20),
         (25,50,27,55),(20,17,23,21),(22,47,26,52),(42,43,44,49))
    mark(land,False,(23,23,25,24),(25,36,26,38),(32,33,33,34),(35,37,38,39),(38,38,40,39),(37,36,37,38),
         (32,54,33,54),(37,49,38,50),(46,43,47,45),(23,48,24,48))
    water=contour(p,(8,14),(16,8),(25,6),(32,9),(38,7),(49,10),(52,16),(50,22),(55,28),
                  (52,33),(49,30),(47,20),(43,19),(40,22),(37,28),(34,29),
                  (30,24),(29,19),(24,15),(17,18),(15,30),(12,36),(10,32),(8,33))
    water|=patch(p,(10,12,22,18),(13,19,17,24),(12,22,17,27),(9,27,16,33),
        (9,31,20,35),(11,35,15,38),(12,36,13,41),(16,31,22,33),
        (22,10,45,15),(28,14,36,19),(39,15,47,20),(36,21,40,25),
        (47,17,51,25),(45,19,48,23),(32,25,38,29),(34,27,39,34),(37,31,38,33),
        (35,37,38,39),(38,38,40,39),(37,36,37,38),(30,37,34,41),(31,40,37,43),(32,42,35,44),(33,43,34,44),
        (37,47,40,49),(36,48,39,50),(34,49,37,51),(28,48,31,50))
    body=patch(p,(16,32,22,32),(18,31,20,34),(19,30,19,30))
    water|=patch(p,(16,30,22,34),(13,30,17,33),(14,31,17,35))
    mark(land,False,(16,30,22,34),(14,31,17,34))
    # The recovered research party occupies the clearing around the
    # eastern event bank. The three collectibles stay at their own sites.
    for x,y in p.reserved:
        if not body[y,x]:land[y,x]=True
    p.reserved.discard((19,34)) # model 228 is the aircraft itself
    water&=~(land|body)
    grove(p,land,water,hardscape=[(16,30,22,34)],
       grass=[(18,20,22,25),(19,19,20,22),(15,24,20,28),(23,24,26,28),
              (24,29,27,32),(25,33,27,34),(24,39,25,43),(26,41,27,42),
              (37,30,43,33),(42,29,46,32),(45,33,49,37),(44,35,45,39),(42,39,44,40),
              (37,38,38,42),(34,31,36,33),(29,52,34,53),(32,55,36,56),
              (22,47,24,51),(19,49,21,53),(21,53,22,55),(44,47,47,50)],
       deep=[(31,18,34,20),(33,18,36,19),(39,30,41,31),(46,33,47,35),(30,52,32,53)])
    streams(p,kind="pool",open_banks=[(16,30,22,34)])
    def ripple(pic):
        for x,y in sorted(coords(body)):pic.paste(surface("pool",speckle(x,y)%8),(x*16,y*16))
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(body)):
            if not land[y-1,x] and not land[y+1,x]:continue
            v=y*16 if land[y-1,x] else (y+1)*16-1
            for i,c in enumerate(["#53677d","#89a579","#dcf6d9","#97dbde"]):
                j=v+i*(1 if land[y-1,x]else -1)
                d.line((x*16,j,x*16+15,j),fill=c)
        for x,y in sorted(coords(water)):
            seed=speckle(x,y,317)
            if seed%15 or not 11<=y<=52 or 15<=x<=22 and y>=28:continue
            u=x*16+8;v=y*16+8
            for a,b,w in [(u-2,v,5),(u+3,v+4,3)]:
                d.ellipse((a-w,b-w+2,a+w,b+w),fill="#347f89")
                d.ellipse((a-w,b-w+1,a+w,b+w-1),fill="#7ebb5a",outline="#346649")
                d.line((a,b-w+2,a+w-2,b),fill="#c6d96e")
            if seed%2:
                d.ellipse((u-5,v-4,u,v),fill="#ef92b6",outline="#fcf3d2")
                d.point((u-3,v-2),fill="#fff394")
        # A split trunk marks the turn to the clearing.
        u=36*16+7;v=35*16+12
        d.ellipse((u-9,v-6,u+9,v+2),fill="#4f885b")
        d.polygon([(u-8,v),(u-4,v-8),(u-6,v-16),(u-2,v-11),(u+3,v-20),
                   (u+4,v-11),(u+9,v-13),(u+5,v-7),(u+8,v)],fill="#ad6740",outline="#593f40")
        d.line((u+4,v-17,u,v-11,u-1,v-4,u-3,v-1),fill="#ffcb6d",width=2)
    p.depth.append(ripple)
    snug(p)
    p.art["field_framing"]={"zoom":1.5,"views":[[19,36,9,6,45],[41,36,9,7,20]]}
    p.square("plank",(17,35,22,36),(19,37,20,38))
    p.lane(2,(21,38),(23,38),(23,44),(26,45),(28,45))
    p.lane(2,(23,38),(23,30),(21,28),(21,17))
    p.lane(1,(21,27),(16,27),(15,29))
    p.lane(2,(27,45),(35,45),(38,43),(39,41))
    p.lane(2,(38,36),(41,36),(42,41),(42,47),(42,50))
    p.lane(2,(42,50),(37,53),(35,54),(25,54),(25,46))
    p.lane(1,(38,36),(37,35),(37,34),(34,34),(34,32))
    p.lane(1,(40,36),(42,36),(42,41),(38,43))
    p.lane(1,(23,47),(21,48),(21,53),(24,54))
    p.square("plank",(28,45,34,46))
    from .districts import support
    support(p,{(36,35)})
    reeds(p,(29,51),(30,51),(36,40),(17,23),(42,26))
    p.square("trail",(37,40,38,44),(39,41,41,42),(41,45,43,48),(34,53,39,54),
             (38,34,43,37),(21,37,23,40),(23,44,28,47),(24,52,28,55))
    # Round out the landings and leave room around the encounter.
    for l,t,r,b in [(21,37,21,38),(23,46,23,47),(38,34,39,34),(43,37,43,37),
                    (24,52,24,52),(25,55,26,55),(38,40,38,40),(41,48,41,48)]:
        p.verge("lawn",(l,t,r,b))
    p.bed("iris",(18,38,20,40),(26,43,27,44),(21,43,22,46),(34,34,37,36),
        (37,35,39,38),(41,32,44,34),(44,37,46,40),(39,50,43,52),(24,50,26,52))
    p.bed("mix",(16,28,19,29),(22,18,25,19),(42,25,45,27),(14,12,17,13),
        (37,42,40,44),(43,44,46,45),(30,55,33,56),(25,47,27,49),(44,13,45,14))
    rail(p,"fence",(17,37,18,37),(21,37,21,37),(28,44,31,44),(28,47,31,47))
    notice(p,22,37,"保护区停机坪　回吹寄市请找风露。北边有湖，东边是湿地。禁止在草丛里生火。")
    notice(p,22,44,"这里有两条观察路线。过木桥往东可直达湿地。南行穿过草地，沿水塘走也能到。")
    notice(p,22,17,"看，湖面露出三块浅滩。冲浪时小心，北岸的水一下就深了。")
    local(p,25,44,"湿地调查员","看见那棵被劈开的老树了吗？别追脚印，去东岸的蓝花旁边等它。",36,"left")
    p.linking([(19,36),(22,38),(23,41),(23,45),(30,45),(38,43),(41,42),(41,36),(42,45),(42,50),
               (39,52),(34,54),(25,54),(25,46),(23,45)])
    p.linking([(23,39),(23,30),(16,27),(21,26),(21,17)])
    for l,t,r,b in [(13,10,18,13),(41,11,46,14),(31,17,37,21)]:
        p.square("lawn",(l,t,r,b))
    p.sail((21,17),(21,15),(14,14),(14,11),(21,12),(33,16),(33,19),(37,16),(45,14),(45,13))
    p.sail((21,17),(18,15),(11,17),(12,31),(15,35),(17,36))
    p.depth.append(survey_plane)
    def shore_grass(pic):
        from .groves import floret
        from .wayside import spring
        for x,y,k in [(13,12,1),(14,12,1),(15,13,1),(16,11,0),(17,11,0),(17,12,1),
                      (41,13,2),(42,14,2),(43,14,3),(46,11,3),(45,11,3),(44,11,2),
                      (35,17,0),(31,17,0),(31,20,1),(34,21,1)]:
            if (x,y)in p.reserved or p.step[y,x] or not p.dry[y,x]:continue
            n=speckle(x,y,208)
            tuft=floret(k,n%5) if n%3 else spring(n%15)
            pic.alpha_composite(tuft,(16*x,16*y))
    p.depth.append(shore_grass)


def survey_plane(pic):
    d=ImageDraw.Draw(pic)
    floats(d,19,34)
    for x,y in [(16,35),(22,35),(17,36),(22,36)]:
        u=x*16+8;v=y*16+5
        d.rectangle((u-2,v-3,u+3,v+7),fill="#986349",outline=NAVY)
        d.ellipse((u-3,v-6,u+4,v),fill="#f8da93",outline=NAVY)
