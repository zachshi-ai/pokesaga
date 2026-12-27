"""Freight corridor. The red span, tidal yard, chilling hall and truck."""
from PIL import Image,ImageDraw
import numpy as np
from .districts import district,fixture,rail,notice,local,retire,shop
from .habitation import each,init,exhibit,INK,PALE,GOLD
from .east_unova import neighbors
from .pastures import patch
from .riverways import mark,checkpoint
from .quays import medallion
from .plan import cells,footprint
from .tiles import surface,speckle
from .skyway import seat,lantern,IRON,METAL,BRIGHT,ARCH,SUN,NIGHT


@district("bw b2","driftveil_bridge",path="pavers",yards=False)
def drawbridge(p):
    # The red arms and trusses come from the existing side elevation.
    # Their central bars crossed the deck. The usable band is 7 cells
    # wide, including its two former guardrails.
    retire(p,"08f78139")
    late=p.region=="b2"
    p.art["camera_bounds"]=[16*37,16*32,16*219,16*64]
    p.existing((0,0,255,95))
    p.square("pavers",(43,44,212,50))
    p.linking([(44,44),(44,48),(57,46),(88,47),(115,47),(127,47),
               (162,47),(185,47),(211,48),(211,44)])
    p.linking([(44,44),(82,45),(110,49),(128,50),(151,45),(194,45),(211,44)])
    for x in [55,74,100,117,139,154,181,202]:
        fixture(p,"lantern",x,44)
        fixture(p,"lantern",x,50)
    seat(p,97,44,"桥面微微振动，铁索发出一阵低鸣。")
    seat(p,158,44,"一片羽毛打着旋，从钢梁下吹过。")
    notice(p,49,44,"帆巴吊桥　左边是帆巴市，右边是五号道路。请靠两侧赏景。")
    notice(p,207,44,"看见落在桥上的影子了吗？靠近它，有时能捡到漂亮的羽毛。")
    notice(p,132,44,"吊桥接缝　跨过中间的两道钢板便是西半桥。")
    neighbors(p,{(121,48):("测量员","桥身能从中间抬起来。等大船通过后，才会重新放下。"),
        (201,49):("跑者","沿着白线走到尽头，朝北拐几步就可以进城。"),
        (200,46):("跑者","眼睛盯着远处时，脚下忽地掠过一团影子。是鸟？还是羽毛？"),
        (184,45):("观光客","迎风走到红色钢梁下，记得看看脚边。")})
    if late:local(p,77,49,"维修员","这两年的风真大，桥面上的导向灯都换过一回了。",67,"up")
    else:local(p,83,45,"桥梁技师","桥头两侧的岗亭就是出口。往西穿过岗亭便是帆巴市。",67)
    # A shadow cannot land inside a bench, a sign or an access post.
    shadows=p.dry.copy()
    for x,y in p.ports|p.guests|p.arrivals:shadows[y,x]=False
    p.data["physics"]["phenomena"]=["".join(row) for row in np.where(shadows,"3","0")]
    def overlay(pic):
        d=ImageDraw.Draw(pic)
        t=44*16;b=51*16-1
        for x in range(43,213):
            u=x*16
            for y in range(44,51):
                v=y*16
                if x in (43,212) and y!=44:continue
                edge=y in (44,50)
                if edge:
                    d.rectangle((u,v,u+15,v+15),fill="#9e6960",outline="#713f44")
                    d.line((u+1,v+1,u+14,v+1),fill="#f8bb83")
                    d.line((u+2,v+11,u+14,v+11),fill="#815151")
                    for j in (2,12):d.point((u+j,v+4),fill="#ffda93")
                elif x in (44,45,46,209,210,211):
                    pic.paste(surface("quay",speckle(x,y)%8),(u,v))
                else:
                    d.rectangle((u,v,u+15,v+15),fill="#d9c8ad")
                    for j in [0,8]:
                        d.line((u+j,v,u+j,v+15),fill="#b6a78e")
                        d.line((u+j+1,v,u+j+1,v+15),fill="#e3d4bc")
                    if y==47 and x%2==0:d.rectangle((u+1,v+7,u+12,v+8),fill="#fff3cc")
            if x in (43,212):continue
            for v in (t+16,b-19):
                for j,c in enumerate(("#7d5f56",PALE,"#f7e6c2","#977865")):
                    d.line((u,v+j,u+15,v+j),fill=c)
            for v in (t-2,b+2):
                d.line((u,v,u+15,v),fill="#72383b",width=4)
                d.line((u,v-1,u+15,v-1),fill="#e88755")
            if x%11==0:
                for v in (t+17,b-19):
                    d.rectangle((u+3,v-1,u+13,v+3),fill=IRON,outline=NIGHT)
                    d.line((u+5,v+1,u+11,v+1),fill="#91f8da" if late else "#f7df63")
        # The external approaches fill the entire visible ramp. Steel
        # railings return to the arch at both ends of the travel band.
        for x in (44,212):
            u=x*16
            for y in range(45,51):
                v=y*16
                d.rectangle((u-4,v,u+3,v+15),fill="#843b37",outline=INK)
                d.line((u-2,v+2,u-2,v+13),fill=SUN)
                d.rectangle((u-5,v+3,u+5,v+7),fill=ARCH,outline=INK)
            lantern(d,u,b-2)
        for x in (59,87,110,145,169,196):
            u=x*16
            for v,direction in ((46*16+6,-1),(48*16+8,1)):
                for offset in (-6,0,6):
                    a=u+offset
                    d.line([(a,v-5),(a+direction*4,v),(a,v+5)],fill="#ad8369",width=3)
                    d.line([(a-1,v-5),(a+direction*4-1,v),(a-1,v+5)],fill=PALE,width=2)
        for x in [56,76,100,126,129,155,179,199]:
            u=x*16+6
            d.rectangle((u,t,u+6,b),fill="#827b74",outline=NIGHT)
            for j in range(t+3,b-2,7):
                d.line((u+1,j,u+4,j),fill="#d9dccb")
        for v in (t+16,b-14):
            for a in range(126*16,130*16,7):
                d.line((a,v,a+5,v+8),fill=NIGHT,width=5)
                d.line((a-2,v,a+3,v+8),fill=GOLD,width=3)
        u=128*16
        for i in range(-5,6):
            d.line((u+i,t,u+i,b),fill=(NIGHT,IRON,BRIGHT,IRON)[(i+5)%4])
        if not late:
            d.rounded_rectangle((u-15,t-3,u+15,t+13),3,fill=ARCH,outline=INK,width=2)
            d.line((u-12,t+1,u+12,t+1),fill=SUN,width=2)
            for x in (u-8,u+8):
                d.ellipse((x-4,t+4,x+4,t+11),fill=GOLD,outline=INK)
    p.depth.append(overlay)
    checkpoint(p,43,44,"left")
    checkpoint(p,212,44,"right")


# Container doors face the service aisles. No black, door-sized gap
# on the sealed ones. Yellow lock bars mark stationary stacks.
BINS=[("#5c525e","#8c6871","#c97a67","#ecae81"),
      ("#31485c","#4a6a83","#708e9c","#bcd2cd"),
      ("#5b624a","#767b53","#a39e62","#d8be74"),
      ("#3d5360","#57757d","#6b9996","#a6ccc0"),
      ("#4a5971","#7e91a7","#bac7cc","#e1eee6")]


def freight(pic,x,y,w,h,c,opened=False):
    d=ImageDraw.Draw(pic)
    a=x*16+1;b=y*16+1;r=a+w*16-3;z=b+h*16-3
    ink,wall,body,glint=BINS[c]
    v=z-min(21,11+3*(h-1))
    d.rounded_rectangle((a+1,b+1,r+1,z+1),2,fill=ink,outline=INK)
    d.rectangle((a,b,r,z-1),fill=wall,outline=INK)
    d.rectangle((a,b,r,v),fill=body,outline=INK)
    for u in range(a+4,r-3,5):
        d.line((u,b+3,u,v-2),fill=glint)
        d.line((u+1,b+3,u+1,v-2),fill=wall)
    for u in range(a+3,r-3,6):
        d.line((u,v+2,u,z-3),fill=ink,width=2)
        d.line((u+1,v+2,u+1,z-3),fill=body,width=2)
    d.line((a+1,b+1,r-1,b+1),fill=glint)
    d.line((a+2,v+2,r-1,v+2),fill=body)
    d.line((a+1,z-2,r-1,z-2),fill=ink,width=2)
    for u in (a+2,r-3):
        d.rectangle((u-1,b,u+1,z-2),fill=wall,outline=ink)
        d.line((u,b+3,u,z-3),fill=glint)
        for j in [b+3,z-4]:d.rectangle((u-1,j-2,u+2,j+1),fill=body,outline=ink)
    if opened:
        u=a+(w//2)*16+7
        d.rectangle((u-12,v-5,u+12,z+1),fill=NIGHT,outline=INK,width=2)
        d.rectangle((u-9,v+1,u+9,z+1),fill="#243143")
        for j in (-13,13):
            d.rectangle((u+j-3,v-4,u+j+3,z+1),fill=glint,outline=INK)
            d.line((u+j,v,u+j,z-5),fill=body)
        d.rectangle((u-14,v-9,u+14,v-3),fill=wall,outline=INK)
        d.rectangle((u-6,v-7,u+6,v-5),fill=GOLD)
        d.line((u-12,z,u+12,z),fill=glint,width=2)
    else:
        for u in (a+6,r-9):
            d.rectangle((u,v+4,u+3,v+8),fill=GOLD,outline=ink)
        if w>=4:
            d.rectangle((r-23,v+6,r-13,v+12),fill="#e8dcb9",outline=ink)
            d.line((r-21,v+8,r-16,v+8),fill=wall)


def condenser(d,u,v):
    d.rectangle((u-13,v-13,u+13,v+13),fill=IRON,outline=NIGHT)
    for r,c in [(12,BRIGHT),(11,NIGHT),(9,IRON)]:d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)]:
        d.polygon([(u+a*dx+b*dy,v+a*dy-b*dx)for a,b in [(0,0),(4,-3),(9,0),(8,5),(2,3)]],
                  fill=METAL,outline="#405469")
    d.ellipse((u-2,v-2,u+2,v+2),fill="#8295a4",outline=NIGHT)


def create():
    from .urban import block
    from .bungalows import FOLDER
    depot=block(112,87,"ice",shop=False,vents=False)
    d=ImageDraw.Draw(depot)
    for x in [22,90]:condenser(d,x,21)
    d.rectangle((33,52,78,84),fill="#a0b6b8",outline=NIGHT,width=2)
    d.rectangle((39,57,72,84),fill="#20334a",outline=IRON)
    for u in (35,73):
        for v in range(56,80,6):d.line((u,v,u+3,v+4),fill=GOLD,width=3)
    d.rectangle((29,42,82,54),fill="#5084a7",outline=NIGHT,width=2)
    for v in (46,49):d.line((34,v,78,v),fill="#b3dbdf",width=2)
    d.rounded_rectangle((45,31,66,52),4,fill=BRIGHT,outline=IRON,width=2)
    for dx,dy in [(0,7),(6,4),(-6,4)]:
        d.line((55-dx,41-dy,55+dx,41+dy),fill="#4072a2",width=2)
    for u in (13,84):
        d.rectangle((u,64,u+15,76),fill=IRON,outline=NIGHT)
        for v in [65,68,71]:d.line((u+1,v,u+14,v),fill=BRIGHT)
    d.rectangle((39,82,72,85),fill=METAL,outline=NIGHT)
    depot.save(FOLDER/"town_coldstore.png")


def bin_mask(p,stacks):
    band=np.zeros_like(p.fixed)
    for x,y,w,h,_ in stacks:
        assert not band[y:y+h,x:x+w].any() and w>=2 and h>=2
        band[y:y+h,x:x+w]=True
    return band


def stow(p,stacks):
    def coat(pic):
        for x,y,w,h,c in stacks:freight(pic,x,y,w,h,c)
    p.depth.append(coat)


@each([191],[])
def depot(p):
    from .foothills import uplands
    from .trailers import streams
    from .tidepools import breakers
    p.data["name"]="冷冻仓库·码头"
    stocks=[(7,5,5,4,1),(3,6,4,3,0),(11,10,3,3,2),(8,10,3,3,1),
        (20,10,4,4,3),(20,14,4,3,1),(25,11,6,4,0),(27,15,5,4,2),
        (36,10,4,4,3),(36,14,4,2,4),(49,6,5,4,2),(49,10,5,3,1),
        (10,24,5,3,3),(32,21,6,3,4)]
    stacks=bin_mask(p,stocks)
    lot=patch(p,(2,4,48,11),(12,3,22,6),(14,0,20,5),(1,12,15,18),
        (3,17,18,18),(2,19,18,28),(1,19,7,26),(8,28,14,29),
        (12,11,39,15),(10,14,31,20),(18,19,36,22),(28,6,46,22),
        (40,8,52,16),(39,14,47,21),(32,19,42,23),(47,5,54,12),
        (15,0,19,5))
    mark(lot,False,(14,0,14,2),(20,0,20,2),(17,24,20,28),(53,5,54,5),
        (49,13,52,16),(44,10,45,13))
    mark(lot,True,(19,23,24,23),(32,24,36,24),(1,27,6,27))
    grass=patch(p,(1,13,6,15),(2,14,5,17),(15,15,17,21),(15,19,18,24),
        (13,21,15,22),(16,21,26,22),(33,19,34,19),(40,15,42,16),
        (40,16,44,17),(40,19,43,21),(47,8,48,12))
    shade=patch(p,(42,14,47,18),(40,15,43,18),(43,17,46,21),(45,9,46,11),
        (16,18,17,20),(15,21,17,23))
    land=lot&~stacks
    wet=~(lot|stacks)
    mark(wet,False,(9,0,28,2),(0,0,25,3),(2,19,7,23),(44,10,45,13),(0,31,63,31),
         (0,0,0,31),(59,0,63,31),(54,20,58,31),(28,0,63,1))
    # Moorings face the eastern and southern edges. Access to the
    # north-west corner is deliberately by land, not across a dark void.
    from scipy import ndimage
    labels,n=ndimage.label(wet)
    wet=labels==labels[16,55]
    uplands(p,land,wet,grass,shade,stacks|~patch(p,(0,0,25,4),(44,10,45,13)))
    p.land[p.dry]="pavers"
    p.land[patch(p,(1,13,7,17),(15,15,17,24),(16,20,27,22),(39,13,49,23),
        (43,8,48,15),(2,27,7,28))&p.dry]="lawn"
    p.land[0:4,15:20]="lawn"
    streams(p)
    breakers(p,~(lot|stacks|patch(p,(0,0,25,4),(44,10,45,13))))
    p.path="quay"
    p.lane(3,(17,0),(17,7),(34,7),(34,17),(37,18),(43,18),(46,16))
    p.lane(3,(17,7),(14,7),(14,13),(10,14),(10,21),(9,23),(9,25),(4,25))
    p.lane(2,(14,14),(14,16),(4,16),(4,13))
    p.lane(2,(10,20),(22,20),(22,21))
    p.lane(2,(17,7),(17,16),(24,17),(25,20),(34,20),(34,17))
    p.lane(2,(34,7),(47,7),(42,7),(42,10),(47,10),(47,6))
    p.lane(2,(42,18),(42,21))
    p.lane(2,(7,25),(7,27),(3,27),(3,24))
    p.lane(2,(11,22),(14,22),(14,27),(9,27))
    p.lane(2,(15,16),(16,15),(17,15))
    p.lane(2,(39,17),(39,13),(41,13),(41,7))
    p.lane(2,(4,15),(4,10),(8,10))
    p.road[p.road!=""]="pavers"
    p.lane(3,(17,0),(17,7),(14,7),(14,13),(10,14),(10,22),(9,22),(9,25),(4,25),k="promenade")
    p.square("promenade",(4,24,5,25))
    p.land[23:26,2:8]="pavers"
    def safety(pic):
        d=ImageDraw.Draw(pic)
        for l,r,y in [(20,26,9),(29,31,9),(36,39,9),(3,6,24),(26,29,15),(33,36,20)]:
            for a in range(l*16+4,(r+1)*16-3,10):
                d.line((a,y*16+9,a+5,y*16+14),fill="#485570",width=5)
                d.line((a+4,y*16+9,a+9,y*16+14),fill=GOLD,width=5)
        for l,r,y in [(21,31,6),(35,42,6),(19,23,18),(32,35,19)]:
            for a in range(l*16,r*16,24):
                d.line((a,16*y+8,a+10,16*y+8),fill="#fff2cc",width=2)
        # Wheel tracks and two loading berths parallel to the river.
        for y in (5,8):
            for x in range(20,44):
                if not p.dry[y,x] or p.encounters[y,x] or (x,y) in p.ports:continue
                u=x*16;v=y*16+(13 if y==5 else 4)
                d.line((u,v,u+15,v),fill="#919293",width=3)
                d.line((u,v-1,u+15,v-1),fill=PALE)
                if x in (20,29,34,43):
                    d.line((u+7,v-6,u+7,v+6),fill=GOLD,width=3)
        for a,k in ((22,1),(37,2)):
            x=a*16+8;v=7*16+9
            d.rounded_rectangle((x-11,v-7,x+11,v+7),3,fill=IRON,outline=PALE)
            for j in range(k):d.line((x-(k-1)*3+j*6,v-4,x-(k-1)*3+j*6,v+4),fill=GOLD,width=3)
        for x,y in [(7,25),(17,3),(11,16)]:
            a=x*16+8;v=y*16+8
            for i in (-3,3):
                if x==7:vertices=[(a+3+i,v-6),(a+i-2,v),(a+3+i,v+6)]
                else:vertices=[(a-6,v-3+i),(a,v+i+2),(a+6,v-3+i)]
                d.line(vertices,fill="#ac906b",width=4)
                d.line(vertices,fill=PALE,width=2)
    p.depth.append(safety)
    shop(p,"coldstore",4,24,depth=5,width=7)
    stow(p,stocks)
    rail(p,"piling",(19,23,24,23),(32,24,36,24),(1,27,6,27),
         (13,3,14,3),(20,3,23,3))
    for x,y in [(15,4),(19,4),(8,23),(9,19),(31,10),(43,5)]:
        fixture(p,"lantern",x,y,width=1)
    p.bed("mix",(3,9,5,9),(3,10,4,10),(5,13,7,15),(14,25,16,27),(41,12,43,13))
    notice(p,15,9,"冷冻仓库　朝西南走，越过货柜之间的空地，找有雪花标志的门。")
    notice(p,8,26,"冷藏间作业中　蓝色地面有薄冰。站到防滑条上再换方向。")
    local(p,8,19,"装卸工","大门在左手边。仓库里的风机一刻不停，进去可别在冰面上摔跤。",67,"right")
    neighbors(p,{(14,11):("工人","沿着这排货柜往南走。看到蓝底白色的雪花，就到仓库门前了。"),
        (45,5):("钓客","别被货柜的阴影骗了。要钓鱼，得沿着右边走到泊位。"),
        (24,15):("理货员","这边两堆货，左边是树果，右边是制冰的材料。")})
    p.sail((46,16),(47,16),(49,16),(55,16),(55,10),(52,15),(52,23),(50,27),(39,27),(27,27),(19,29))
    p.linking([(17,0),(17,7),(14,13),(4,13),(10,19),(9,25),(4,25),
        (16,15),(22,21),(34,19),(42,21),(46,16),(42,8),(47,6)])


def slick(pic,ice):
    d=ImageDraw.Draw(pic)
    for y,x in zip(*np.nonzero(ice)):
        x=int(x);y=int(y)
        u=x*16;v=y*16
        z=speckle(x,y,85)
        d.rectangle((u,v,u+15,v+15),fill="#9cdaec")
        for i in range(3):
            k=speckle(x,y,i)
            j=k%11
            q=k%9
            d.line((u+j,v+q+5,u+j+4,v+q+1),fill=("#d0f9ff","#86cbdf","#e0fbff")[z%3],width=k%2+1)
        for a,b in [(0,1),(1,0),(0,-1),(-1,0)]:
            if ice[y+b,x+a]:continue
            for j,c in [(0,"#526f8d"),(1,"#d8faf4"),(2,"#fffdfa"),(3,"#7ec7db")]:
                t=15-j if a+b==1 else j
                if a:d.line((u+t,v,u+t,v+15),fill=c)
                else:d.line((u,v+t,u+15,v+t),fill=c)


def deck_floor(pic,l,t,r,b,*,open_dock=False):
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width-1,pic.height-1),fill="#182234")
    u=l*16;v=t*16;r0=r*16+15;b0=b*16+15
    d.rectangle((u-10,v-32,r0+10,b0+9),fill="#52697c",outline=NIGHT,width=2)
    d.rectangle((u-6,v-29,r0+6,v-3),fill="#97afc2",outline=NIGHT)
    for i in range(u-5,r0,9):
        d.line((i,v-26,i,v-7),fill="#7993a9",width=2)
        d.line((i+2,v-26,i+2,v-7),fill="#c2d8d3")
    for j in (v-29,v-8):
        d.line((u-6,j,r0+6,j),fill=NIGHT,width=4)
        d.line((u-4,j-1,r0+5,j-1),fill=BRIGHT)
    for i in range(u+5,r0-4,53):
        d.rectangle((i,v-24,i+18,v-17),fill=NIGHT,outline=IRON)
        d.rectangle((i+2,v-23,i+16,v-20),fill="#ddfffc")
        d.line((i+2,v-18,i+16,v-18),fill="#76cfde")
    for j in range(v,b0,16):
        for i in (u-9,r0+2):
            d.rectangle((i,j,i+7,j+16),fill=METAL,outline=NIGHT)
            d.line((i+1,j+3,i+6,j+3),fill=BRIGHT)
        for i in range(u,r0,16):
            pic.paste(surface("quay",speckle(i,j,76)%8),(i,j))
    if open_dock:
        for y in (t+4,t+13,b-1):
            d.line((u,y*16,r0,y*16),fill="#7a959e",width=2)
            d.line((u,y*16+3,r0,y*16+3),fill=BRIGHT)
    return d


def strip(d,x,y,w,side=False):
    a=x*16;v=y*16
    color=PALE
    for j in range(0,w*16,8):
        if side:
            d.rectangle((a+4,v+j,a+10,v+j+7),fill="#5c6170")
            d.line((a+5,v+j+1,a+9,v+j+6),fill=color,width=3)
        else:
            d.rectangle((a+j,v+4,a+j+7,v+10),fill="#5c6170")
            d.line((a+j+1,v+9,a+j+6,v+5),fill=color,width=3)


@each([192],[])
def cold_aisles(p):
    from .habitation import doormat,PALETTES
    p.data["name"]="冷冻仓库·冷藏间"
    # The four patches lie between braking strips and crates. Even if
    # the oncoming trainers turn to face the player, the stopping squares
    # on both sides of the narrow passages remain usable.
    stocks=[(1,2,2,5,1),(3,2,5,5,3),(8,2,4,5,1),(23,2,6,4,3),
        (1,10,5,4,4),(6,11,5,3,1),(10,15,3,4,2),(1,15,2,3,0),
        (10,23,3,4,1),(14,21,3,5,2),(15,27,2,3,2),
        (1,23,2,3,4),(24,14,5,3,3),(24,17,5,3,1),(25,23,4,3,0),
        (17,15,4,4,4),(22,26,3,4,3),(8,7,2,2,1)]
    solid=bin_mask(p,stocks)
    from .native import coords
    wall=coords(solid)
    vents=[(13,7),(13,28),(26,7),(26,27),(3,27)]
    for x,y in vents:
        assert not wall&cells(x,y,x+1,y+1)
        wall|=cells(x,y,x+1,y+1)
    wall|={(2,29),(25,11),(13,20)}
    room=cells(1,2,28,30)|cells(7,31,9,31)
    # Return from the container now faces the ice aisle. Correct both
    # halves here to make a direct build from an older checkout safe.
    p.arrivals=p.arrivals-{(5,6)}|{(5,8)}
    init(p,(7,29),(0,0,30,32),room,wall=wall,
         anchors=[(14,16),(13,16),(15,16),(13,18),(16,18),(13,19)])
    ice=patch(p,(4,17,8,24),(15,9,20,14),(21,10,23,13),(17,23,19,26),(12,3,16,4))
    assert not (ice&p.fixed).any()
    for x,y in p.ports|p.arrivals|p.guests:assert not ice[y,x]
    p.data["physics"]["slide"]=np.where(ice,255,0).tolist()
    p.data["unova_cold_floor"]=True
    # In storage, the floor itself is a clue. No decorative blue fields
    # on normal tiles, and no thin sliver of bare floor across the ice.
    def inlay(pic):
        d=deck_floor(pic,1,2,28,30,open_dock=True)
        for spec in stocks:freight(pic,*spec,opened=spec[0]==3 and spec[1]==2)
        for x,y in vents:
            u=x*16+16;v=y*16+16
            d.rectangle((u-16,v-16,u+15,v+15),fill=BRIGHT,outline=IRON)
            condenser(d,u,v)
        slick(pic,ice)
        for x,y,w in [(4,16,5),(4,25,5),(15,8,5),(18,22,2),(3,7,2),(6,7,2)]:
            strip(d,x,y,w)
        for a,b in [(2,29),(25,11),(13,20)]:
            u=a*16;v=b*16
            d.rectangle((u,v-4,u+15,v+15),fill=METAL,outline=NIGHT)
            d.rectangle((u+2,v-2,u+13,v+7),fill="#315188",outline=IRON)
            d.line((u+4,v+2,u+11,v+2),fill="#9de7cd",width=2)
            for i in (3,9):d.line((u+i,v+11,u+i+2,v+11),fill=GOLD)
        for i in (5,10):
            u=i*16+7
            for k in range(3):
                v=16*28+k*13
                d.line((u-4,v+3,u,v,u+4,v+3),fill=IRON,width=4)
                d.line((u-4,v+3,u,v,u+4,v+3),fill=PALE,width=2)
        doormat(d,7,31,3,PALETTES[2])
    p.depth.append(inlay)
    medallion(p,5,7,"up")
    neighbors(p,{(1,28):("仓库管理员","朝蓝色冰面踏一步，就会一直滑到对面。想找藏人的货柜，从西侧绕到上面去。")})
    exhibit(p,2,29,"安全须知　冰面上不能转弯。对准黑黄相间的防滑条，就能滑到另一侧。")
    exhibit(p,25,11,"值班记录　右边一排都是冻鱼。左上角的货柜刚刚又多报了几个箱子。")
    exhibit(p,13,20,"温度记录　压缩机正常运转。有人把货柜的门从里面锁上了。")
    p.linking([(7,30),(8,25),(8,16),(3,20),(12,21),(17,29),(23,21),(22,8),
        (20,4),(13,9),(5,8),(9,30)])


@each(["cold_storage"],[])
def locker(p):
    from .habitation import PALETTES,doormat
    p.data["name"]="冷冻仓库·货柜"
    room=cells(1,6,8,16)|cells(3,17,5,17)
    stacks=[(6,6,3,3,2),(1,9,2,2,1),(7,14,2,3,1)]
    barriers=set().union(*(cells(x,y,x+w-1,y+h-1) for x,y,w,h,c in stacks))
    init(p,(4,14),(0,3,10,18),room,wall=barriers,
        anchors=[(4,12),(5,12),(6,12),(2,14),(7,13),(4,15)])
    # The original exit-scene party assembled on the three trigger tiles.
    # Use the actual meeting positions only while the story is active.
    p.art["field_framing"]={"zoom":1.5,"views":[[4,13,9,9,48,1.34]]}
    p.data["unova_staging"]={"u1_freezer":{"story":[4,12],"guest1":[4,8],"guest2":[6,13]}}
    for w in p.warps:
        w["to"].update(at=[5,8],facing="down")
    def decor(pic):
        d=deck_floor(pic,1,6,8,16)
        # A pair of freezer fans and two inset runners. A scratched
        # yellow outline shows where the last pallet was removed.
        for u in (56,75):
            d.ellipse((u-9,67,u+9,85),fill=IRON,outline=NIGHT)
            for dx,dy in [(0,7),(0,-7),(-7,0),(7,0)]:
                d.polygon([(u,76),(u+dx,76+dy),(u+dx//2+dy//2,76+dy//2-dx//2)],fill=BRIGHT)
            d.ellipse((u-2,74,u+2,78),fill=NIGHT)
        for x in (57,87):
            d.line((x,102,x,255),fill="#7196a5",width=2)
            d.line((x+1,102,x+1,255),fill=BRIGHT)
        for v in range(162,204,7):
            for x in (99,127):
                d.line((x,v,x,v+3),fill="#d5a753",width=2)
        for v in (161,205):d.line((98,v,128,v),fill="#d5a753",width=2)
        for spec in stacks:
            freight(pic,*spec)
            x,y,w,h,c=spec
            u=(x+w)*16-10;v=(y+h)*16-10
            d.rectangle((u-4,v-9,u+3,v+3),fill=PALE,outline=NIGHT)
            for i in (1,4,7):d.line((u-2,v-9+i,u+1,v-9+i),fill=IRON)
        for u in (1,8):
            for v in (6,11):
                if (u,v)==(8,6):continue
                a=(u+1)*16-1 if u==8 else 16
                d.line((a,(v-1)*16,a,(v+3)*16),fill="#e3f7f5",width=2)
        strip(d,3,16,3)
        doormat(d,3,17,3,PALETTES[2])
    p.depth.append(decor)
    p.linking([(3,16),(2,7),(4,6),(5,9),(4,13),(5,16)])
