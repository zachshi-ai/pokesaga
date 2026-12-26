"""The two colour gates, the blackout and the highest platform of the city."""
from math import cos,sin,tau
import numpy as np
from PIL import Image,ImageDraw
from .island import island
from .details import stairs
from .plan import cells
from .tiles import speckle
from .venues import Facade
from .island_halls import medallion,portal,AMBER,ICE,IRIS,STEEL
from .island_landmarks import rift

NIGHT=("#131c36","#2b3253","#415084","#666999","#919dc8","#c8dfec")
VIOLET=("#211f3d","#34305a","#554989","#826ebb","#c696de","#f4d2f3")
COLD=("#172840","#26395d","#2b5481","#4c91b7","#80c6ec","#d8ffff")
JETS=("#141a36","#344963","#57a1ae","#eaffe2","#254168")


def pinion(f,u,v,r,tint):
    for n,color in [(r,tint[0]),(r-2,tint[3]),(r-4,tint[1])]:
        f.poly([(u-n,v),(u,v-n-3),(u+n,v),(u,v+n+3)],color)
    f.poly([(u-2,v),(u,v-6),(u+2,v),(u,v+6)],tint[5])


def skyline(p,void=False):
    """Distant roofs, not floor. Parapets follow the collision edge exactly."""
    def paint(im):
        w,h=im.size
        sky=Image.new("RGB",im.size)
        d=ImageDraw.Draw(sky)
        for j in range(0,h,8):
            t=round(15*sin(j/h*4))+j*23//h
            d.rectangle((0,j,w,j+7),(21+t,24+t,53+t*2))
        for n in range(w*h//310):
            k=speckle(n,1,p.salt)
            u=k%w;v=speckle(n,2,p.salt)%h
            d.point((u,v),NIGHT[k%4+1])
            if k%21==2:
                d.line((u-1,v,u+1,v),VIOLET[4])
                d.line((u,v-1,u,v+1),COLD[3])
        for layer,spacing,base in [(0,17,h//5),(1,21,h//2),(2,32,h*2//3),(3,46,h-48)]:
            if void and layer<2:continue
            for n in range(w//spacing+2):
                k=speckle(n,layer,p.salt)
                c=(COLD,VIOLET,NIGHT,NIGHT)[k%4]
                width=spacing-k%7
                u=n*spacing-8
                v=base-k%(45+11*layer)
                if void:v+=46
                hi=v+121+layer*14
                d.rectangle((u,v,u+width,hi),c[1],c[0])
                d.rectangle((u+width//2,v+2,u+width-1,hi),c[0])
                if k%3:
                    d.rectangle((u+3,v-5,u+width-4,v),c[1],c[0])
                    d.line((u+width//2,v-7,u+width//2,v-11-layer*6),c[0],2)
                    d.point((u+width//2,v-12-layer*6),c[4])
                else:
                    d.polygon([(u,v),(u+width//3,v-10-layer*5),(u+width,v)],c[2],c[0])
                d.line((u+1,v,u+width-2,v),c[3])
                for i in range(u+2,u+width-2,5):
                    for j in range(v+4,hi-5,7):
                        q=speckle(i,j,3)
                        if q%7:d.rectangle((i,j,i+2,j+2),c[3 if q%4==0 else 2 if q%3 else 1])
        mask=(p.land=="wall")&(p.road=="")
        # A shadow and luminous rim put the paved islands above the distant city.
        for j,i in np.argwhere(mask):
            x=int(i);y=int(j);a=x*16;b=y*16
            if y and not mask[y-1,x]:
                d.rectangle((a,b,a+15,b+11),NIGHT[0])
                for h0,c in [(0,NIGHT[4]),(2,NIGHT[1]),(5,COLD[3]),(8,NIGHT[2])]:
                    d.line((a,b+h0,a+15,b+h0),c,2)
                d.line((a,b+2,a,b+10),NIGHT[0],2)
            if x and not mask[y,x-1]:d.rectangle((a,b,a+3,b+15),COLD[2],NIGHT[0])
            if x+1<p.w and not mask[y,x+1]:d.rectangle((a+12,b,a+15,b+15),COLD[2],NIGHT[0])
            if y+1<p.h and not mask[y+1,x]:d.rectangle((a,b+10,a+15,b+15),NIGHT[2],NIGHT[0])
        im.paste(sky,(0,0),Image.fromarray(mask.astype(np.uint8)*255).resize(im.size,Image.Resampling.NEAREST))
    p.feature(paint)


def observatory(im,x,y):
    """Glass fan vault supported by three ringed towers."""
    f=Facade(im,x,y)
    b=f.fill
    ink,shadow,mid,wall,cap,bright=NIGHT
    for u in (-56,56):
        f.poly([(u-22,-4),(u-18,-79),(u,-112),(u+18,-79),(u+22,-4)],mid,ink)
        f.poly([(u-15,-72),(u,-106),(u+6,-74)],COLD[3],ink)
        for i in range(-15,16,8):
            b(u+i-1,-72,u+i+6,-11,ink)
            b(u+i,-71,u+i+4,-13,COLD[2])
            b(u+i,-70,u+i+1,-15,COLD[3])
            for j in range(-69,-16,9):b(u+i,j,u+i+4,j+1,shadow)
        for j in (-79,-65,-28,-17,-12):
            b(u-21,j,u+21,j+4,wall,ink)
            b(u-20,j+1,u+20,j+1,cap)
        pinion(f,u,-55,9,COLD)
    for i in range(9):
        a=(i-4)*.249
        def ray(angle,r):return round(r*sin(angle)),-35-round(r*cos(angle))
        f.poly([ray(a-.126,82),ray(a,(96 if i%2 else 92)),ray(a+.126,82),(0,-29)],VIOLET[3] if i%2 else VIOLET[2],ink)
        f.poly([ray(a-.060,76),ray(a,85),ray(a+.060,76),(0,-32)],VIOLET[4],ink)
    for q in range(-2,3):
        u=q*15
        v=-111+abs(q)*20
        f.poly([(u-10,-14),(u-8,v),(u,v-30),(u+8,v),(u+10,-14)],wall,ink)
        f.poly([(u-5,v+1),(u,v-25),(u+2,v+1)],bright)
        b(u-7,v+1,u+7,-12,shadow,ink)
        b(u-6,v+2,u-5,-12,cap)
        for j in range(v+5,-22,11):
            b(u-3,j,u+4,j+6,COLD[2],ink)
            b(u-2,j+1,u+1,j+3,COLD[3])
        b(u-9,v-2,u+9,v+2,wall,ink)
    b(-42,-23,42,-5,mid,ink)
    b(-42,-22,42,-20,cap)
    b(-38,-14,38,-11,COLD[3],ink)
    b(-37,-5,37,-1,wall,ink)
    for r,c in [(31,ink),(29,wall),(25,shadow),(22,bright),(20,COLD[2]),(17,ink),(13,VIOLET[1]),(10,ink)]:
        f.poly([(-r,-3),(-r,-31),(0,-31-r),(r,-31),(r,-3)],c)
    for u in [-31,31]:
        b(u-3,-32,u+3,-2,NIGHT[4],ink)
        pinion(f,u,-35,8,VIOLET)
    b(-20,-5,20,-1,mid,ink)
    b(-18,-3,18,-2,COLD[4])
    pinion(f,0,-63,16,COLD)


def runway(p,centres,lights):
    p.data["hoenn_art"]["city_grid"]={"paths":centres,"eyes":lights}
    def track(im):
        d=ImageDraw.Draw(im)
        for line in centres:
            for width,c in [(7,"#353958"),(5,"#8497aa"),(3,"#2e425b")]:
                d.line([(x*16+8,y*16+8) for x,y in line],c,width)
            for x,y in line:
                f=Facade(im,x*16+8,y*16+8)
                f.oval(-5,-5,5,5,NIGHT[3],NIGHT[0])
                f.oval(-2,-2,2,2,COLD[4],COLD[2])
    p.feature(track)


@island("megalopolis",base="wall",path="slate",rim="frost",size=(59,53),spawn=(29,36))
def city(p):
    p.oval("basalt",(17,7,41,28),(24,24,34,34),(5,31,27,46),(31,31,53,46),
           (4,13,15,23),(43,13,54,23),(20,31,38,48),(17,21,41,33))
    p.box("basalt",(23,5,35,17),(6,17,19,20),(40,17,52,20),(27,22,31,45))
    for x in (9,49):
        p.lane(3,(x,18),(x,33),(x,41))
        p.lane(3,(x,18),(29,18))
        p.lane(3,(x,41),(29,41))
    p.lane(5,(29,14),(29,44))
    p.lane(3,(9,30),(16,30),(21,25),(37,25),(42,30),(49,30))
    p.lane(3,(14,40),(22,40),(29,33),(36,40),(44,40))
    p.plaza("quay",(20,14,38,22),(23,23,35,33),(24,37,34,45))
    p.square("quay",(26,15,32,24),(12,37,17,41),(41,37,46,41))
    skyline(p)
    p.venue("megalo_tower",29,15,5,9,observatory)
    rift(p,"altar",14,36,AMBER,"sun","金色的门　回到日轮祭坛。")
    rift(p,"moone",44,36,ICE,"moon","银色的门　回到月轮祭坛。")
    stairs(p,28,19,30,21)
    stairs(p,28,33,30,35)
    stairs(p,8,23,10,25)
    stairs(p,48,23,50,25)
    for l,r in [(4,7),(11,17),(41,48),(51,54)]:p.rail("iron",(l,20),(r,20))
    for x in (7,11,47,51):
        p.rail("frost",(x,22),(x,27))
    for l,r in [(12,21),(24,27),(31,34),(37,46)]:p.rail("iron",(l,43),(r,43))
    for x in (25,33):
        p.rail("frost",(x,18),(x,21))
        p.rail("frost",(x,34),(x,37))
    p.prop("streetlamp",(7,30),(51,30),(26,19),(32,19),(23,33),(35,33),(26,44),(32,44))
    p.prop("bench",(19,38),(39,38),(21,20),(37,20))
    p.object("amethyst",(9,16),(49,16),(22,14),(36,14))
    p.object("crystals",(21,28),(37,28),(8,38),(50,38))
    p.object("reactor",(24,27),(34,27))
    p.notice(26,38,"究极大都会　塔在北边。西侧是日轮祭坛的金门，东侧是月轮祭坛的银门。")
    p.visitor(12,17,"巡线员","scientist","站在西台看向下方，最细的一盏灯就是我家。","left")
    p.visitor(46,39,"观测员","expert_m","家乡的天空没有白昼。塔尖收集的光送进街道，然后才会分给每一扇窗。","up")
    medallion(p,29,28,3,JETS,"rock")
    medallion(p,29,41,3,IRIS)
    runway(p,[[(15,39),(21,39),(26,34)],[(43,39),(37,39),(32,34)],
           [(29,37),(29,36)],[(9,28),(9,30),(16,30),(21,25),(24,25)],
           [(49,28),(49,30),(42,30),(37,25),(34,25)],
           [(9,19),(9,18),(22,18),(24,16)],[(49,19),(49,18),(36,18),(34,16)],
           [(29,24),(29,22)],[(29,18),(29,16)]],
           [(29,15,0,-63),(29,15,-56,-55),(29,15,56,-55),(29,28,0,8),(29,41,0,8)])
    p.roster((29,28),guests=[(27,28)])
    p.stage(a_tower="story down",a_poipole="story up",a_poipole_return="story up")


@island("megalo_tower",base="wall",path="slate",rim="frost",size=(37,39),spawn=(18,30))
def crown(p):
    p.oval("basalt",(6,4,30,26),(3,14,11,21),(25,14,33,21),(10,24,26,35))
    p.oval("wall",(11,19,14,24),(22,19,25,24))
    p.box("basalt",(15,20,21,36))
    for side in [-1,1]:
        x=18+side*10
        p.lane(3,(18,32),(x,24),(x,13),(x-side*5,8),(18,8))
        p.lane(3,(x,16),(18,16))
    p.lane(3,(18,35),(18,9))
    p.plaza("quay",(11,8,25,22),(13,26,23,33))
    skyline(p,True)
    medallion(p,18,15,6,IRIS,"wing")
    def sundial(im):
        f=Facade(im,296,248)
        for n in range(24):
            a=n*tau/24
            def point(r,t=0):return round(r*sin(a+t)),round(r*cos(a+t))
            f.poly([point(80,-.065),point(62 if n%3 else 46),point(80,.065)],VIOLET[2],NIGHT[1])
            f.poly([point(78,-.027),point(72 if n%3 else 54),point(78,.027)],VIOLET[4] if n%3 else COLD[5])
        f.q.ellipse((252,204,340,292),outline=VIOLET[4],width=2)
    p.feature(sundial)
    medallion(p,18,29,3,STEEL,"lift")
    stairs(p,17,22,19,24)
    portal(p,"megalopolis",18,35,"down",STEEL,"steps")
    p.rail("frost",(16,25),(16,22))
    p.rail("frost",(20,25),(20,22))
    p.rail("iron",(12,32),(15,35))
    p.rail("iron",(21,35),(24,32))
    p.object("amethyst",(13,9),(23,9),(6,19),(30,19))
    p.object("crystals",(11,25),(25,25),(18,7))
    p.object("coil",(9,14),(27,14))
    p.notice(21,31,"塔顶　脚边刻着一排小字。光从中间燃起，分沿两翼，最后回到大地。")
    runway(p,[[(18,21),(18,20)],[(8,15),(8,23),(14,29)],[(28,15),(28,23),(22,29)],
             [(11,14),(11,11),(15,7)],[(25,14),(25,11),(21,7)]],
             [(18,15,0,8),(18,29,0,8)])
    p.roster((18,14))
    p.stage(a_ultra_necrozma="story down")
