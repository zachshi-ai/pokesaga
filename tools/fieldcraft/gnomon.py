"""Anistar's west-facing waterfront and the two arms of the sundial."""
from PIL import ImageDraw
import math
import numpy as np
from scipy import ndimage
from .kalos import (quarter,pin,route,patch,oval,layout,front,marker,rail,signs,place,
                    seat,outdoor_fixtures,resident,outlets,patio,rise,threshold,runout,strip,woods)
from .plan import cells
from .districts import support
from .pavillon import doors
from .fen import walkways
from .arrondissements import square,basin
from .details import mosaic

doors("anistar",("zone_212",47,67,"left"),("zone_213",100,76,"down"),
      ("center_anistar",64,61,"up"),("zone_218",83,61,"up"),("zone_219",99,61,"up"),
      ("zone_220",83,42,"up"),("zone_221",105,25,"up"))
outlets("anistar","anistar_sundial",
        ((63,48,"left"),(84,126,"down")),((63,28,"left"),(110,126,"down")),
        *[((63,y+dy,"left"),(x+dy,126,"down")) for y,x in [(48,84),(28,110)] for dy in [-1,1]])


@quarter("anistar",base="lawn",path="promenade")
def town(p):
    pin(p,spawn=(60,67),side8=(98,65))
    route(p,4,(47,67),(101,67))
    route(p,3,(100,67),(100,76))
    route(p,3,(73,67),(73,28),(105,28))
    route(p,3,(63,28),(73,28))
    route(p,3,(63,48),(99,48),(99,40))
    route(p,3,(91,28),(91,67))
    route(p,2,(105,28),(108,31),(108,45),(105,48),(96,48))
    for x,y,h in [(64,61,67),(83,61,67),(99,61,67),(83,42,48),(85,25,28),(105,25,28)]:
        route(p,2,(x,y+1),(x,h))
    p.square("promenade",(96,40,102,45),(62,63,66,67),(80,63,86,67),(96,63,102,67))
    for x,y in [(73,48),(91,28),(91,48)]:
        square(p,x,y,5,"quay")
    p.scenic=[[99,41,11,7,68]]
    p.scenic_zoom=1.50
    green=patch(p,(47,66,55,69),(53,62,73,70),(58,56,68,65),(69,26,79,70),
        (78,56,103,70),(87,28,94,65),(96,69,104,73),(99,73,101,76),
        (68,43,100,51),(79,37,86,44),(94,33,105,47),(96,19,108,33),
        (81,19,88,27),(72,23,91,32),(63,27,72,29),(63,47,72,49))
    green|=oval(p,(65,57,81,72),(85,56,103,72),(62,47,78,64),(78,34,94,49),
                 (69,19,92,33),(90,24,111,36),(94,34,110,50),(63,21,78,34))
    green|=ndimage.binary_dilation(p.road!="",iterations=2)
    green&=~patch(p,(40,61,46,70),(96,77,112,83),(58,21,67,34),(58,35,67,51),
        (77,34,80,39),(60,50,66,54),(69,53,70,56),(104,53,113,59))
    green|=patch(p,(63,27,72,29),(63,47,72,49),(64,26,69,30),(64,46,69,50),(68,25,71,51),(72,22,80,28),(88,23,96,26),
                  (72,45,78,50),(62,55,67,62))
    sea=oval(p,(16,10,69,62),(25,20,67,58))|patch(p,(35,22,67,54))
    sea&=~green
    layout(p,green,water=sea,liquid="sea",forest=~green)
    p.decorative=sea
    p.road[~p.dry]=""
    marker(p,47,67,"left","zone_212")
    marker(p,100,76,"down","zone_213")
    runout(p,47,67,"left")
    runout(p,100,76,"down")
    for y in (28,48):
        marker(p,63,y,"left","anistar_sundial")
        walkways(p,(63,y-1,70,y+1),style="piling")
        for dy in (-1,1):
            marker(p,63,y+dy,"left","anistar_sundial")
            p.arrows.pop()
        runout(p,63,y,"left",3,True,12)
    for w in p.warps:
        if w["to"]["map"]=="kalos_anistar_sundial":w.update(kalos_label="日晷北栈道" if w["at"][1]<40 else "日晷南栈道")
    front(p,"center_anistar","@clinic",mat="rose")
    front(p,"zone_218","$couture")
    front(p,"zone_219","$clock",depth=6)
    front(p,"zone_220","$studio")
    front(p,"zone_221","$rue")
    front(p,"zone_216","$cocoa")
    front(p,"gym_anistar","$clockface",depth=6,mat="slate")
    rise(p,72,37,74,38,4,4,"stone")
    rise(p,90,36,92,37,3,2,"stone")
    rise(p,107,35,109,36,3,3,"stone")
    rail(p,"iron",(68,31,68,36),(69,39,69,45),(69,51,69,54),
         (53,64,59,64),(55,70,63,70),(76,69,82,69),(93,70,98,70),(94,73,98,73),
         (79,29,82,29),(87,30,89,30),(101,30,104,30),(95,44,96,44),(102,44,104,44))
    rail(p,"hedge",(78,45,81,45),(85,45,87,45),(80,62,81,62),(85,62,88,62),
         (96,62,97,62),(101,62,103,62),(78,52,84,52),(94,52,101,52))
    outdoor_fixtures(p,trees=[(55,63),(60,61),(68,61),(69,58),(78,60),(88,59),(94,58),
        (104,63),(104,69),(98,74),(86,70),(75,72),(66,70),(78,55),(85,54),
        (78,42),(87,42),(78,31),(81,26),(71,25),(94,24),
        (101,25),(109,26),(106,32),(96,32),(107,42),(106,48),(95,40)],
        lamps=[(53,66),(65,64),(70,66),(76,66),(80,64),(88,66),(94,66),(101,72),
               (71,53),(70,47),(76,47),(76,41),(70,29),(76,29),(88,27),(95,29),(102,27),
               (87,49),(94,49),(96,42),(102,42),(93,55),(90,39),(109,39)],
        urns=[(61,61),(80,61),(86,61),(79,42),(95,61),(103,61),(82,25)])
    p.bed("iris",(56,65,59,65),(78,63,81,64),(85,63,87,64),(96,63,97,63),(101,63,103,63),
               (94,45,97,45),(101,45,104,45),(93,32,95,33),(71,40,71,42))
    p.bed("rose",(77,44,81,44),(85,44,87,44),(79,51,84,51),(95,51,99,51),
               (79,30,84,30),(83,70,87,70),(61,62,62,63),(65,55,68,55),(101,31,104,31))
    mosaic(p,73,48,radius=31)
    basin(p,91,48)
    p.square("promenade",(76,23,79,27),(88,23,96,27))
    p.square("pavers",(88,24,94,28))
    p.box("meadow",(74,24,75,24))
    rail(p,"hedge",(70,33,70,36),(84,34,87,34))
    p.bed("iris",(76,34,78,36),(70,32,70,35),(84,35,87,35),(108,42,109,43))
    patio(p,90,25)
    patio(p,95,27)
    patio(p,78,24)
    outdoor_fixtures(p,trees=[(71,21),(75,22),(80,21),(95,22),(98,26),(102,32),(86,33),(78,35),(80,55),
        (106,59),(88,64),(80,68),(53,69),(93,62),(83,30)],urns=[(89,27),(96,29),(81,25)])
    rail(p,"white",(73,24,75,24),(89,22,92,22),(99,27,101,27))
    p.bed("rose",(72,21,74,22),(77,21,79,21),(88,23,93,23),(97,25,101,26),(96,32,100,32))
    signs(p,(55,68,"百刻市　｜　前方是宝可梦中心和时装店。往北经日影咖啡馆去日晷。"),
          (69,64,"北　日晷与道馆　｜　东　老钟匠的家与１８号道路。"),
          (71,45,"向西经南栈道到日晷，向东直走到钟面道馆。"),
          (71,26,"西　日晷北栈道　｜　东　咖啡馆，楼上是阅览室。"),
          (89,43,"向北上阶梯，到咖啡馆和旅行作家的家。向南回到商店街。"),
          (101,41,"百刻道馆　｜　星空下的迷阵。记住你来时星星的颜色。"),
          (98,71,"向南离开百刻市，可以到１８号道路和终结洞窟。"))
    seat(p,58,69,"路边的花一到黄昏就慢慢地合起来。")
    seat(p,77,57,"石凳背面有一串刻度。这里从前也是一座小日晷。")
    seat(p,78,26,"咖啡馆的窗户里传出了钟摆的声音。")
    seat(p,104,46,"钟声沿着坡道传到了海边。")
    resident(p,61,65,"woman","晨练的阿姨","我每天走南栈道过去，从北栈道回来，顺道在咖啡馆喝点热的。","right")
    resident(p,81,65,"beauty","模特","门口招牌上有件衣服的那一间，就是我常去的时装店。","up")
    resident(p,84,46,"scientist","天文爱好者","观星者就住在这栋房子里。山里阴天，他也来海边看星星。","up")
    resident(p,82,27,"clerk","咖啡馆店员","靠海的座位能看到整个日晷。楼上还收着好多旅行笔记。","left")
    resident(p,103,43,"schoolkid","挑战者","从钟面下的门进去，第一个平台就在正前方。","left")
    resident(p,71,34,"gentleman","看海的老人","每天晚上八点，水面上会泛起粉红色的光。","left")
    p.linking([(48,67),(64,62),(73,67),(83,62),(99,62),(100,75),(91,67),(90,50),(99,40),
             (108,43),(108,29),(105,26),(91,28),(85,26),(64,28),(73,37),(73,48),(64,48),
             (83,43),(89,48),(73,48),(73,65)])



def heliotrope(p,x,y):
    """Fan of hour lines, a brass meridian surrounding the rose prism.
    Only the raised pedestal is solid. The shadow moves on the apron."""
    support(p,cells(x-3,y-1,x+3,y)|cells(x-2,y-2,x+2,y-2))
    p.art["hour_fan"]=[x*16+8,(y+1)*16-1]
    def draw(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+15
        ink="#373551";wine="#723c68";rose="#c85a84";honey="#efaa5e";pearl="#fff4cf"
        def ellipse(a,b,w,h,c):
            d.ellipse((u+a-w,v+b-h,u+a+w,v+b+h),fill=c)
        def points(coords):return [(u+i,v+j) for i,j in coords]
        def slab(c,*q):d.polygon(points(q),fill=c,outline=ink)
        def stripe(c,*q,w=1):d.line(points(q),fill=c,width=w)
        # A recessed fan is walkable, level with the apron.
        for w,h,c in [(110,64,"#82627a"),(108,62,"#ffe39e"),(105,60,"#7a6782"),
                      (98,55,"#f9cb85"),(96,53,"#896f85"),(93,51,"#efcfaa")]:
            d.pieslice((u-w,v-h,u+w,v+h),0,180,fill=c)
        for n in range(25):
            ang=math.pi*n/24
            def polar(r):return round(math.cos(ang)*r),round(math.sin(ang)*r*.568)
            if n%2==0:
                stripe("#ca957f",polar(23),polar(92))
                stripe("#944f5e",polar(76),polar(92),w=2)
            stripe("#ffe5a2",polar(94),polar(104 if n%2==0 else 98),w=2)
            if n%4==0:
                a,b=polar(100)
                ellipse(a,b,4,3,ink)
                ellipse(a,b,2,2,"#88e5eb")
        for w,h,c in [(62,8,"#7f6d87"),(56,6,"#50405b")]:ellipse(0,-4,w,h,c)
        for z,k in [(1,ink),(4,"#807187"),(8,"#ab8794"),(13,"#795979"),(15,honey),
                (17,pearl),(19,ink),(23,"#66577b"),(26,"#96869b"),(31,"#b99b97"),(34,ink),(36,honey)]:
            w=55 if z<20 else 42
            d.rectangle((u-w,v-z-4,u+w,v-z),fill=k,outline=None)
        for a in range(-48,49,12):
            stripe("#efcf98",(a,-5),(a,-11),w=2)
        for a in [-40,-23,23,40]:
            slab(ink,(a-4,-18),(a-1,-38),(a+2,-38),(a+4,-18))
            stripe("#ffd183",(a,-20),(a,-33),w=3)
        # The broken outside ring allows the tips to read against the sky.
        for i in (-1,1):
            for r,c,w in [(63,ink,10),(61,"#a55849",7),(60,honey,5),(58,pearl,2)]:
                d.arc((u-r,v-78-r+6,u+r,v-78+r-6),283 if i>0 else 124,416 if i>0 else 257,fill=c,width=w)
            for j in range(-3,4):
                a=round(57*i*math.cos(j*.329));b=-78+round(50*math.sin(j*.329))
                ellipse(a,b,5,5,ink);ellipse(a,b,4,4,honey);ellipse(a,b,2,2,pearl)
        # Back facets, then refracted highlights on the upper-left plane.
        slab("#f499ad",(0,-164),(26,-125),(33,-82),(0,-28),(-31,-82),(-28,-122))
        slab(wine,(-31,-82),(0,-63),(33,-82),(0,-28))
        slab(rose,(26,-125),(33,-82),(0,-63),(11,-103))
        slab("#ffcecf",(0,-164),(11,-103),(-13,-85),(-28,-122))
        slab("#ffeff2",(0,-164),(-10,-112),(-28,-122))
        slab("#f981a0",(0,-164),(26,-125),(11,-103))
        slab("#df6494",(0,-63),(33,-82),(0,-28))
        stripe(pearl,(0,-160),(-8,-113),(-13,-87),w=3)
        stripe("#ffcece",(4,-66),(27,-81),(23,-101),w=2)
        for i in [-1,1]:
            slab("#bb5683",(i*13,-22),(i*46,-53),(i*40,-82),(i*20,-64))
            slab("#f78ea9",(i*13,-22),(i*46,-53),(i*29,-57))
            stripe("#ffe3d9",(i*39,-77),(i*23,-63),(i*16,-31),w=2)
        for r,c in [(14,ink),(12,honey),(10,wine),(8,"#ea5488"),(6,"#ffd4ac"),(3,pearl)]:
            ellipse(0,-29,r,r,c)
        for a,b in [(-16,-109),(21,-82),(-37,-69)]:
            stripe("#fffeef",(a-5,b),(a+5,b));stripe("#fffeef",(a,b-6),(a,b+6))
            ellipse(a,b,2,2,pearl)
    p.depth.append(draw)


@quarter("anistar_sundial",path="quay")
def noon(p):
    pin(p,spawn=(97,111),side1=(95,106))
    landing=oval(p,(81,97,113,116),(77,104,87,114),(106,105,117,115))
    landing|=patch(p,(87,99,107,110),(82,110,86,126),(108,110,112,126),
         (90,98,104,104),(81,107,114,111))
    landing&=~patch(p,(80,89,115,100),(89,101,105,101),(90,113,104,117),(82,126,82,126),
        (86,126,86,126),(108,126,108,126),(112,126,112,126),(86,116,89,122),(105,116,108,122))
    landing|=patch(p,(94,102,100,104),(82,115,86,125),(108,115,112,125))
    water=~landing
    layout(p,landing,water=water,liquid="sea")
    p.decorative=water
    p.land[landing]="quay"
    p.border=(8,12,8,5)
    p.scenic=[[97,107,12,8,79]]
    p.scenic_zoom=1.22
    p.square("pavers",(88,103,106,110),(83,109,111,111))
    p.plaza("promenade",(89,102,105,111))
    p.square("promenade",(90,103,104,109))
    for x in (84,110):
        walkways(p,(x-1,113,x+1,126))
        for dx in [-1,0,1]:
            marker(p,x+dx,126,"down","anistar")
            if dx:p.arrows.pop()
        runout(p,x,126,"down",3,True,10)
    for w in p.warps:
        w["kalos_label"]="南栈道・中心" if w["at"][0]<100 else "北栈道・咖啡馆"
    # Moorings and the low rail mark the actual limits of the causeway.
    rail(p,"piling",(82,113,82,113),(86,113,86,113),(108,113,108,113),(112,113,112,113),
         (87,113,89,113),(105,113,107,113),(90,112,104,112))
    rail(p,"iron",(82,103,82,106),(112,103,112,106),
        (89,102,92,102),(102,102,105,102),(84,101,88,101),(106,101,110,101))
    p.square("teak",(79,107,83,111),(111,107,115,111))
    outdoor_fixtures(p,lamps=[(82,112),(86,112),(87,103),(107,103),(108,112),(112,112),
        (80,108),(114,108)],urns=[(85,102),(109,102),(89,111),(105,111)])
    seat(p,81,110,"日晷的影子随着时间缓缓转动。")
    seat(p,113,110,"水天交界处闪过一阵红光。")
    resident(p,86,106,"gentleman","日晷看守","往左走回南栈道，离宝可梦中心更近。靠右边的北栈道通往日影咖啡馆。","right")
    resident(p,108,107,"beauty","摄影师","晚上八点到九点，日晷正中的晶石会发出光芒。","left")
    signs(p,(85,111,"西侧出口　｜　南栈道，通向宝可梦中心。"),(109,111,"东侧出口　｜　北栈道，通向日影咖啡馆。"),
         (105,106,"日晷　｜　正前方的扇形刻度给出当地的时刻。"))
    heliotrope(p,97,104)
    p.linking([(84,125),(84,110),(86,105),(94,106),(97,108),(104,108),(110,111),(110,125)])
