"""The forest approach, two concourses, two towers and the turning span."""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .districts import district,fixture,notice,local,retire,rail
from .habitation import (each,init,exhibit,trim_room,furnish,footprints,clock,wood,
                         PALETTES,INK,PALE,GOLD)
from .east_unova import neighbors
from .foothills import uplands
from .plan import cells,footprint
from .pastures import patch
from .quays import medallion
from .riverways import checkpoint,mark
from .tiles import surface,speckle,sprite
from .promenades import opaque
from .karst import snug
from .native import coords


@each([250])
def bridgehead(p):
    from .pinwheel import opening
    p.data["name"]="天箭桥·林边广场"
    land=patch(p,(11,22,18,28),(12,21,17,28),(10,24,20,25),(18,25,19,26),
        (12,28,17,29),(15,30,15,30),(11,19,15,22),(9,22,12,25))
    mark(land,False,(20,24,20,24),(17,22,18,23))
    blank=np.zeros_like(land)
    apron=patch(p,(20,21,24,25),(18,22,19,23),(20,26,24,26),(14,31,16,31))
    uplands(p,land,blank,blank,blank,blank,~apron)
    p.land[apron]="lawn"
    p.land[21:27,20:25]="fern"
    p.land[22:27,18:20]="lawn"
    p.land[31,15]="trail"
    p.hedge("white",(20,26,24,26))
    snug(p,p.dry,(3,4,6,1))
    p.lane(2,(15,29),(15,25),(20,25),k="sandstone")
    p.square("trail",(15,30,15,30))
    p.lane(2,(15,25),(12,25),(12,21),k="sandstone")
    p.lane(1,(11,24),(13,24),k="sandstone")
    p.plaza("sandstone",(13,23,17,27))
    opening(p,15,30,"down")
    checkpoint(p,20,25,"right",1)
    rail(p,"white",(11,28,13,28),(17,28,18,28),(11,19,15,19))
    fixture(p,"bench",12,20)
    fixture(p,"lantern",17,27)
    p.bed("iris",(11,21,11,22),(14,20,15,21),(10,22,11,25))
    p.bed("rose",(12,27,14,27),(16,22,17,23))
    notice(p,15,22,"天箭桥　右边关口通往桥面。沿南边的小路，可以回到矢车森林。")
    local(p,10,24,"写生员","坐在花丛旁边，抬头就能看见横跨河面的桥塔了。",28,"right")
    p.linking([(15,29),(15,25),(19,25),(13,21),(11,24),(15,24)])


def concourse(pic,north,theme):
    """One carpet turns towards the other door. Closed sides have
    continuous borders. Only step lanes lead through a wall."""
    x=9 if north else 13
    y=4 if north else 5
    d=ImageDraw.Draw(pic)
    a=16;b=x*16+8;v=y*16+8;z=183 if north else 0
    sign=1 if north else -1
    paper,rim,fabric,shine,_=theme
    path=[(a,v),(b,v),(b,z)]
    for width,color in ((47,rim),(43,shine),(39,fabric)):
        d.line(path,fill=color,width=width)
        rad=width//2
        d.rectangle((b-rad,v-rad,b+rad,v+rad),fill=color)
    for j in (19,27):
        d.line((j+5,v-6,j,v,j+5,v+6),fill=PALE,width=2)
    for j in (z-sign*5,z-sign*12):
        d.line((b-6,j-4*sign,b,j,b+6,j-4*sign),fill=PALE,width=2)
    for i,c in [(20,rim),(18,shine),(16,fabric)]:
        d.ellipse((b-i,v-i,b+i,v+i),fill=c)
    d.polygon([(b-10,v+5),(b,v-11),(b+11,v+5),(b,v-1)],fill=PALE)
    d.line((b-9,v+9,b,v+4,b+9,v+9),fill=shine,width=2)
    for u in (a+10,b-25,b+25):
        for t in ((v-23,v+23) if u==a+10 else (z-8*sign,)):
            d.rounded_rectangle((u-4,t-7,u+4,t+5),2,fill=paper,outline=INK)
            d.rectangle((u-3,t-6,u+3,t-1),fill=GOLD,outline=rim)


@each([251,252])
def lobbies(p):
    north=p.id.endswith("252")
    theme=PALETTES[2 if north else 1]
    p.data["name"]="天箭桥·飞云关口" if north else "天箭桥·森林关口"
    if north:
        room=cells(2,2,13,10)|cells(1,3,1,5)|cells(8,11,10,11)
        art=[("leaf",2,2),("leaf",13,10),("leaf",13,2),("sofa",3,9,3),("chart",6,2,2)]
        fixed=cells(11,7,13,7)
        init(p,(5,4),(0,0,15,12),room,wall=footprints(art)|fixed)
        exhibit(p,7,2,"出西门就是飞云市港区，南边的长廊通往天箭桥。")
        # Stage only the ambient staff. The event archive and any guest
        # visiting the marked exits retain their own source coordinates.
        for actor in p.npcs:
            index=actor.get("unova_local_id",-1)
            if index==0:actor.update(at=[12,6],facing="down")
            if index==2 and p.region=="b2":actor.update(at=[6,7],facing="left")
            if index==4:actor.update(at=[10,2],facing="down")
        neighbors(p,{(6,7):("邮递员","从港口顺着海岸走，看到第一个路口就能进城。"),
            (11,3):("桥梁技师","抬头是飞云的高楼，回头是矢车森林。这中间，我来回走了上千次。"),
            (12,6):("值班员","西面通往飞云市。往南上桥，一直走到林边的关口。"),
            (4,3):("职员","骑车过桥的话，当心迎面的大风。"),(10,2):("旅人","从桥上能望见一船船的货物进港。")})
        p.guests={tuple(n["at"])for n in p.npcs}|{tuple(a) for a in p.data["unova_anchors"].values()}
        p.linking([(2,3),(2,5),(8,5),(8,10),(9,10),(10,10),(10,7),(7,3),(5,8)])
    else:
        room=cells(2,2,17,8)|cells(1,4,1,6)|cells(12,0,14,1)
        art=[("leaf",2,2),("leaf",2,8),("sofa",5,8,3),("leaf",17,8),("chart",7,2,2)]
        fixed=cells(15,6,17,6)
        init(p,(5,4),(0,0,19,10),room,wall=footprints(art)|fixed)
        exhibit(p,7,2,"沿指示线向北上桥，再到桥北的飞云关口往左走。")
        for n in p.npcs:
            if n["at"]==[16,5]:n.update(name="值班员",unova_gfx=76,facing="down",
                lines=["往北上桥。南桥头有一段环形路，沿着桥面一直向北，就能到飞云市。"])
        neighbors(p,{(3,2):("小学生","天箭桥有多长？跑得快也要好一阵子呢。"),
                     (9,7):("旅人","在桥上听见喇叭响，是下面的车子在赶路呢。")})
        p.linking([(2,4),(2,5),(2,6),(6,5),(12,5),(12,1),(13,1),(14,1),(14,6),(7,3),(6,7)])
    def design(pic):
        r,b,desk=(13,10,7) if north else (17,8,6)
        d=trim_room(pic,2,2,r,b,theme,floor="promenade",windows=[(3,2),(r-2,2)])
        furnish(d,theme,art)
        clock(d,88,16)
        concourse(pic,north,theme)
        u=(r-2)*16
        v=desk*16
        wood(d,u,v-2,u+47,v+15)
        d.rectangle((u+32,v-7,u+44,v+4),fill="#4a5b7b",outline=INK)
        d.rectangle((u+34,v-5,u+42,v+1),fill="#8fcec8")
        d.rectangle((u+5,v,u+16,v+7),fill=PALE,outline="#955746")
        d.line((u+7,v+2,u+13,v+2),fill=theme[2])
    p.depth.append(design)


# A walking level and a separated carriageway. Cables, 2 abutments,
# the observation bays and the road share the same surveyed centreline.
NIGHT="#2e425c"
IRON="#59758b"
METAL="#88afbb"
BRIGHT="#d3e1db"
ARCH="#bc5947"
SUN="#f3965d"


def seat(p,x,y,line):
    l,_,r,_=footprint(fixture(p,"bench",x,y))
    for a in range(l,r+1):
        exhibit(p,a,y,line)
        p.objects[-1]["bridge_seat"]=True


def bracing(d,l,r,v,n):
    for i in range(l,r,16):
        x1=min(i+15,r)
        d.rectangle((i,v,x1,v+10),fill=IRON,outline=NIGHT)
        d.line((i+1,v+1,x1-1,v+9),fill=NIGHT,width=2)
        d.line((i+1,v+9,x1-1,v+1),fill=METAL,width=2)
        if (i-l)//16%3==0:
            d.rectangle((i-2,v-4,i+3,v+11),fill=BRIGHT,outline=NIGHT)
            d.point((i,v+4),fill=ARCH)
    d.line((l,v-1,r,v-1),fill=NIGHT,width=3)
    d.line((l,v-1,r,v-1),fill=PALE if n else BRIGHT)
    d.line((l,v+10,r,v+10),fill=NIGHT)


def lantern(d,u,v,amber=True):
    d.ellipse((u-6,v-1,u+5,v+3),fill=NIGHT)
    d.rectangle((u-3,v-8,u+3,v+1),fill=IRON,outline=NIGHT)
    d.line((u-1,v-20,u-1,v-5),fill=NIGHT,width=4)
    d.line((u,v-20,u,v-5),fill=METAL)
    d.rectangle((u-4,v-27,u+4,v-17),fill=SUN if amber else "#70aadd",outline=NIGHT)
    d.rectangle((u-2,v-25,u+2,v-19),fill=PALE if amber else "#dcffff")
    d.rectangle((u-5,v-28,u+5,v-25),fill=IRON,outline=NIGHT)
    d.line((u-2,v-29,u+2,v-29),fill=NIGHT)


def parapet(d,u,t,b,light=True):
    d.rectangle((u-5,t,u+5,b),fill=NIGHT,outline=NIGHT)
    d.rectangle((u-4,t,u+4,b),fill=IRON)
    for i in range(t-6,b,12):
        d.line((u-3,max(i,t),u+3,min(i+8,b)),fill=NIGHT,width=2)
        d.line((u+3,max(i,t),u-3,min(i+8,b)),fill=METAL,width=2)
    for j,c in [(-4,BRIGHT),(-3,METAL),(4,METAL),(3,NIGHT)]:d.line((u+j,t,u+j,b),fill=c)
    for v in range(t,b,32):
        d.rectangle((u-6,v,u+6,v+6),fill=IRON,outline=NIGHT)
        d.line((u-5,v+1,u+5,v+1),fill=BRIGHT)
        if light and v%64<32:d.line((u-3,v+3,u+3,v+3),fill=GOLD,width=2)


def superstructure(d,x,y):
    # A tower straddles both decks. The crossbeam is high above the
    # player and its shadow falls several paces to the north.
    for side in (-1,1):
        u=x+side*104
        d.polygon([(u-20,y+17),(u+20,y+17),(u+44,y+48),(u-2,y+48)],fill="#405d83")
        for i in range(4):
            v=y+45+5*i
            d.line((u+4+i*3,v,u+21+i*3,v),fill="#7cb1cb")
        d.rounded_rectangle((u-22,y-17,u+22,y+18),4,fill=NIGHT)
        d.rectangle((u-20,y-15,u+20,y+12),fill=IRON,outline=BRIGHT,width=2)
        d.rectangle((u-16,y+4,u+16,y+15),fill="#455970",outline=NIGHT)
        d.line((u-13,y+6,u+13,y+6),fill=METAL)
        for a in (u-8,u+8):
            d.rectangle((a-6,y-99,a+6,y+5),fill="#993f3a",outline="#663b3d")
            d.line((a-4,y-97,a-4,y+2),fill="#fbd089",width=2)
            d.line((a-1,y-97,a-1,y+2),fill=ARCH,width=4)
        for v in (y-25,y-59,y-95):
            d.rectangle((u-16,v,u+16,v+8),fill=ARCH,outline=NIGHT,width=2)
            d.line((u-13,v+2,u+13,v+2),fill=SUN)
        for h in (y-46,y-81):
            d.polygon([(u-14,h-5),(u+14,h-5),(u+18,h+4),(u-18,h+4)],
                      fill=METAL,outline=NIGHT)
            d.rectangle((u-18,h+3,u+18,h+7),fill=IRON,outline=NIGHT)
        d.rectangle((u-16,y-108,u+16,y-99),fill=IRON,outline=NIGHT,width=2)
        d.line((u-13,y-106,u+13,y-106),fill=BRIGHT)
        d.rounded_rectangle((u-4,y-115,u+4,y-108),2,fill="#ce3e37",outline=NIGHT)
        d.line((u-2,y-113,u+2,y-113),fill="#fff2c5",width=2)


def cables(d,base,towers):
    for side in (-1,1):
        attach=base+side*87
        for index,(t,b) in enumerate(zip(towers,towers[1:])):
            t-=84;b-=84
            def anchor(v):
                r=(v-t)/(b-t)
                h=32 if index in (0,2) else 48
                return attach+round(side*(17+4*r*(1-r)*h))
            for y in range(t+32,b-16,48):
                a=anchor(y)
                d.line((a,y,attach,y+14),fill=NIGHT,width=3)
                d.line((a,y-1,attach,y+13),fill=METAL)
                d.line((attach,y+11,attach,y+16),fill=BRIGHT,width=3)
                d.rectangle((a-2,y-4,a+2,y+4),fill=NIGHT)
            points=[(anchor(v),v) for v in range(t,b+1,4)]
            d.line(points,fill=NIGHT,width=6)
            d.line(points,fill=ARCH,width=4)
            d.line([(a-1,v)for a,v in points],fill="#ffc67c",width=1)
            for v in range(t+32,b-16,96):
                a=anchor(v)
                d.rectangle((a-4,v-3,a+4,v+3),fill=IRON,outline=NIGHT)
                d.line((a-2,v-2,a+2,v-2),fill=BRIGHT)


def carriageway(d):
    l=106*16-10;r=l+62;t=4*16;b=310*16-1
    d.rectangle((l-10,t-12,r+13,b+12),fill="#67707d",outline=NIGHT)
    d.rectangle((l,t,r,b),fill="#535769",outline=NIGHT)
    for x in (l+3,r-3):d.line((x,t,x,b),fill="#e2d8b3")
    for y in range(t,b-4,16):
        z=speckle(4,y,97)
        d.line((l+31,y,l+31,y+6),fill="#c3bfae",width=2)
        d.line((l+7+z%50,y+5,l+7+z%50,y+7),fill="#646577")
        if y%128==0:
            for x in (l+4,r-8):d.rectangle((x,y,x+3,y+5),fill="#86899a")
    for y in range(t+64,b,528):
        for a,heading in [(l+16,1),(l+46,-1)]:
            d.line((a,y-7,a,y+7),fill="#b2b3ac",width=2)
            d.line([(a-4,y+3*heading),(a,y+8*heading),(a+4,y+3*heading)],fill="#b2b3ac",width=2)
    for a in (l-6,r+6):parapet(d,a,t,b)
    for y in (21*16,270*16):
        d.rounded_rectangle((l-11,y-21,r+9,y+9),4,fill=NIGHT,outline=IRON,width=2)
        d.polygon([(l-11,y-10),(l+7,y-25),(r-5,y-25),(r+9,y-10)],fill=ARCH,outline=NIGHT)
        d.line((l-9,y-10,r+10,y-10),fill=SUN,width=3)
        for i in [l-5,l+32,r+6]:d.rectangle((i-3,y-10,i+3,y+8),fill=BRIGHT,outline=NIGHT)


def beyond(p,pic):
    # The northern skyline is a view across water, separated from the
    # footbridge by the rail and a strip of open channel.
    d=ImageDraw.Draw(pic)
    for y in range(3,307):
        bend=speckle(y//8,33,5)%9
        for x in range(70,148):
            a=x*16;b=y*16
            z=speckle(x,y,87)
            q=(2*x+(y//4)+bend)%19
            if q<11 and z%5==1:
                for j in range(2):
                    u=a-j*3;v=b+z%7+5*j
                    d.line((u-3,v+2,u,v,u+7,v,u+10,v-1),fill="#8dc8df" if j else "#acdbdf")
            if q>15 and z%4==1:
                d.line((a-6,b+3,a+3,b+3,a+9,b),fill="#426e9c",width=2)
    for a,b,end in [(84,104,31),(119,145,32)]:
        # Both groups meet the same shoreline. Their bases stand above
        # the embankment, with bollards, stairs and reflected windows.
        l=a*16-20;r=b*16+27;v=end*16
        d.rectangle((l,55,r,v),fill="#a4bbc1",outline=NIGHT)
        d.rectangle((l,61,r,289),fill="#6c8ea2")
        for u in (l+6,l+24):
            d.line((u,61,u,v-18),fill="#68889c",width=3)
            d.line((u+1,61,u+1,v-18),fill="#abcdcd")
            for j in range(100,v-24,16):d.line((u+3,j,u+4,j+7),fill="#dae5cf",width=2)
        d.rectangle((l,v-12,r,v+7),fill="#638095",outline=NIGHT)
        d.rectangle((l,v-16,r,v-10),fill="#d2c897",outline="#486679")
        for i in range(l+3,r,18):
            d.rectangle((i,v-10,i+10,v+7),fill="#4e677f")
            d.line((i,v-5,i+4,v-8,i+8,v-6),fill="#7595a3",width=2)
            d.line((i-5,v+10,i+1,v+10,i+11,v+8),fill="#bbd9cf")
            if i%36<18:
                d.rectangle((i-3,v-21,i+2,v-16),fill=NIGHT)
                d.line((i-4,v-23,i+3,v-23),fill="#c05e47",width=2)
            for j in range(4):
                q=speckle(i,j,12)%14
                d.line((i+q-5,v+13+5*j,i+q+5,v+13+5*j),fill="#739eb4")
    for a,b in [(89,103),(120,137)]:
        for x in range(a*16,b*16,24):
            z=speckle(x,5,9)
            base=24*16+z%28
            w=24+z%12
            trim="#4e718f"
            d.rectangle((x,140,x+w,base),fill="#7399b0",outline=trim)
            d.rectangle((x,base-6,x+w,base),fill=trim)
            d.line((x+3,base-3,x+w-3,base-3),fill="#99c3c9")
            for y in range(base-16,128,-12):
                d.rectangle((x+3,y,x+w-4,y+6),fill=trim)
                for i in range(x+6,x+w-8,6):
                    d.line((i,y+1,i,y+4),fill="#cee4cf" if (i+y)%5 else "#ffd779",width=3)

        for x in range(a*16-18,b*16,53):
            z=speckle(x,6,7)
            y=base=16*27+z%36
            t=base-55-z%48
            d.rectangle((x,t,x+42,y),fill="#8caab5",outline="#3f5d79")
            d.rectangle((x+30,t,x+41,y-3),fill="#5d7f9b")
            for v in range(t+7,y-7,11):
                for u in range(x+4,x+36,8):
                    d.rectangle((u,v,u+5,v+7),fill="#48688a")
                    d.line((u+1,v+1,u+4,v+1),fill="#e8d3a2" if (u+v)%3 else "#91c3cd")
            d.rectangle((x-3,t-5,x+44,t+3),fill="#d3dacc",outline=NIGHT)
            d.rectangle((x+4,t-10,x+24,t-6),fill=IRON,outline=NIGHT)
            d.line((x,y-4,x+39,y-4),fill="#aac9bc",width=2)
    # Distant tree islands, below the approach. Two distinct canopy
    # depths, with narrow shelves of rock and foam along the bank.
    tree=Image.blend(sprite("tree"),Image.new("RGBA",sprite("tree").size,"#417592"),0.32)
    tree.putalpha(sprite("tree").getchannel("A"))
    for x0,y0,rx,ry in [(90,257,10,19),(95,291,14,26),(128,267,11,9),(129,239,5,6),
                        (105,302,9,11),(99,226,4,5),(97,174,3,4),(128,64,4,5)]:
        u=x0*16;v=y0*16;w=rx*16;h=ry*16
        for i,c in [(8,"#a4d3d9"),(5,"#67999d"),(2,NIGHT),(0,"#9b816b"),(-3,"#59a76a")]:
            d.ellipse((u-w-i,v-h-i,u+w+i,v+h+i),fill=c)
        for y in range(-h+11,h-5,21):
            for xx in range(-w,w,24):
                x=xx+(y//21%2)*12
                if (x/w)**2+(y/h)**2>.95:continue
                if x0==90 and y0==257 and y>ry*16-20:continue
                pic.paste(tree,(u+x-16,v+y-29),tree)


def lay_footbridge(pic,deck):
    d=ImageDraw.Draw(pic)
    # The structure extends beyond the dry mask, never into it.
    for x,y in sorted(coords(deck),key=lambda a:a[::-1]):
        u=x*16;v=y*16
        d.rectangle((u-8,v-6,u+25,v+30),fill=NIGHT)
    for x,y in sorted(coords(deck)):
        u=x*16;v=y*16
        d.rectangle((u-5,v-5,u+20,v+24),fill=IRON)
    for x,y in sorted(coords(deck)):
        u=x*16;v=y*16
        if not deck[y+1,x]:
            d.rectangle((u,v+16,u+15,v+24),fill=IRON,outline=NIGHT)
            d.line((u,v+16,u+15,v+16),fill=BRIGHT)
            d.line((u+1,v+18,u+12,v+23),fill=METAL,width=2)
        if not deck[y-1,x]:bracing(d,u,u+15,v-11,0)
        if not deck[y,x-1]:parapet(d,u-6,v,v+16,False)
        if not deck[y,x+1]:parapet(d,u+21,v,v+16,False)
    for x,y in sorted(coords(deck)):
        u=x*16;v=y*16;z=speckle(x,y,8)
        if y>=269 or y<=21 or x>114:
            pic.paste(surface("quay",z%8),(u,v))
        else:
            d.rectangle((u,v,u+15,v+15),fill="#bbbbb1")
            if y%2==0:d.line((u,v,u+15,v),fill="#a0a19d")
            d.line((u+6,v+z%12+1,u+8,v+z%12+1),fill="#cfcdb9")
            if x in (112,114):
                s=1 if x==112 else -1
                a=u+1 if s==1 else u+14
                d.rectangle((min(a,a+s*3),v,max(a,a+s*3),v+15),fill="#d6b174")
                d.line((a+4*s,v,a+4*s,v+15),fill="#ffdc92")
                d.line((a,v,a,v+15),fill="#786759")
                d.line((a+s,v+14,a+s*2,v+14),fill="#967552")
        if not deck[y+1,x]:d.line((u,v+14,u+15,v+14),fill="#597386",width=2)
    for y in range(24,269,12):
        v=y*16
        for x in (112,114):
            u=x*16+(8 if x==112 else 5)
            d.rectangle((u,v-1,u+4,v+5),fill="#727676",outline="#868781")
            d.rectangle((u+1,v,u+3,v+3),fill="#f9c86e")
    for y in (32,74,127,178,222,251):
        v=y*16
        for i in range(3):
            u=113*16+8;v+=8
            d.line((u-8,v,u,v-4,u+8,v),fill="#9c9e98",width=3)
            d.line((u-8,v-1,u,v-5,u+8,v-1),fill="#e4e4c9",width=2)
    for y in (88,191):
        u=114*16;v=y*16
        d.rectangle((u+9,v-23,u+15,v+39),fill="#bbbbb1")
        for i in (0,5,10):
            d.line(((u+i+6,v),(u+i+10,v+6),(u+i+6,v+12)),fill=PALE,width=2)
        for j in (y-2,y+3):lantern(d,120*16+6,j*16+8,False)
    for y in range(30,265,13):
        if min(abs(y-i)for i in (88,191,57,233))<7:continue
        lantern(d,115*16+6,y*16+9)
    for x,y in [(92,270),(101,273),(109,273),(117,273),(125,273)]:
        lantern(d,x*16+8,y*16+11)
    for x in (112,114):
        x*=16
        for start in (23,263):
            for y in range(start*16,start*16+42,8):
                d.line((x+2,y,x+13,y),fill="#627580",width=2)
                d.line((x+2,y-2,x+13,y-2),fill="#fbf7d4")
    # Bay markings and a directional rose just before the fork.
    for x,y in [(113,275),(113,20),(140,290)]:
        u=x*16+8;v=y*16+8
        for r,c in [(20,NIGHT),(18,PALE),(16,"#467483")]:
            d.ellipse((u-r,v-r,u+r,v+r),fill=c)
        d.polygon([(u,v-13),(u-9,v+7),(u,v+2),(u+9,v+7)],fill=PALE)
        d.line((u-7,v+10,u,v+6,u+7,v+10),fill=SUN,width=2)



def terminal(pic,front,sy):
    d=ImageDraw.Draw(pic)
    u=111*16+8 if front else 89*16+8
    v=16*(16 if front else sy)+10
    if front:
        d.rectangle((u-23,v-126,u+102,v-51),fill=METAL,outline=NIGHT)
        for x in [u-17,u+93]:parapet(d,x,v-126,v-51)
        d.rectangle((u-22,v-52,u+101,v+3),fill="#63849c",outline=NIGHT,width=2)
        d.rectangle((u-15,v-25,u+14,v+3),fill="#263d52",outline=NIGHT)
        for i in (-16,16,96):
            d.rectangle((u+i-3,v-26,u+i+3,v+3),fill=BRIGHT,outline=NIGHT)
        for x in (24,41,58,75):
            d.rectangle((u+x,v-24,u+x+13,v-7),fill="#39536a",outline=NIGHT)
            d.rectangle((u+x+2,v-22,u+x+11,v-15),fill="#8bc6c5")
            d.line((u+x+3,v-19,u+x+8,v-23),fill="#ecffd8",width=2)
        d.polygon([(u-30,v-30),(u-19,v-53),(u+91,v-53),(u+108,v-30)],fill=IRON,outline=NIGHT)
        for z in range(4):
            d.line((u-18-2*z,v-50+z*5,u+89+z*3,v-50+z*5),fill=METAL,width=2)
        d.rectangle((u-30,v-31,u+108,v-25),fill=ARCH,outline=NIGHT)
        d.line((u-26,v-30,u+103,v-30),fill=SUN)
        d.rounded_rectangle((u-12,v-44,u+12,v-23),3,fill=GOLD,outline=NIGHT,width=2)
        d.polygon([(u,v-41),(u-7,v-30),(u,v-33),(u+7,v-30)],fill=NIGHT)


@district("bw b2","skyarrow_bridge","canal","quay")
def skyarrow(p):
    from .pinwheel import around
    late=p.region=="b2"
    sy=273 if late else 272
    retire(p,"skyarrow","rail_w","rail_e","tree")
    p.data["street_plan"]=1
    p.data["spawn"]=[113,18]
    p.spawn=(113,18)
    # Preserve both versions of the south landing. The sweeping ramp
    # rejoins the through route at the first tower.
    land=patch(p,(110,17,116,21),(111,16,111,16),(112,22,114,278),
        (89,sy,93,sy),(90,271,94,278),(94,274,126,277),
        (91,273,95,275),(111,271,115,280),(114,85,118,92),(118,86,119,91),
        (114,188,118,195),(118,189,119,194),(139,288,142,293),
        (121,300,128,304),(116,296,119,299))
    land|=around(p,4,(124,275),(129,278),(140,289),(140,291),
                    (129,302),(124,302),(116,294),(113,288),(113,278))
    assert all(land[y,x] for x,y in p.arrivals|p.reserved)
    p.fixed=~land
    p.dry=land.copy()
    p.hard=coords(p.fixed)
    p.data["physics"]["collision"]=p.fixed.astype(int).tolist()
    p.road[p.dry]="quay"
    p.art["camera_bounds"]=[16*75,16*11,148*16,309*16]
    p.art["skyway"]=True
    p.underlay[:,66:]=True
    # No water encounter is possible here. The estuary is far below
    # the walking deck. Draw it independently of the solid edge.
    seat(p,117,86,"汽笛从港区传来，桥下的小船拖出一道细细的白线。")
    seat(p,117,189,"风穿过桥索，像是在低低地哼歌。")
    seat(p,124,300,"站在南环道上，能望见森林入口的灯。")
    notice(p,94,272,"天箭桥南端　走到圆形路标向北直行，可到飞云市。继续向东是观景环道。")
    notice(p,116,18,"天箭桥北端　左上方的门通往飞云市。沿黄线向南可到观景台。")
    notice(p,119,90,"北观景台　朝北望，楼房背后就是港口。")
    notice(p,119,193,"南观景台　水面上有时会驶过一艘小船。")
    neighbors(p,{(138,292):("跑者","从桥头绕南环道一圈，再顺着黄线跑到对岸！"),
        (112,166):("旅人","车道和步道是分开的。向北走能看到飞云的高楼。"),
        (112,76):("画师","我跑了三趟才找到了能把桥和整片天空一起画下来的角度。"),
        (112,144):("旅行者","走到这里，就差不多过了一半了。"),
        (140,291):("跑者","以前我走这段路要歇三次。现在已经能一口气跑完了。"),
        (112,90):("摄影师","站在右边的观景台，等一会儿就能看到船。"),
        (114,194):("观光客","北边的观景台也有长椅。朝北骑，过了中点就能看见。")})
    p.linking([(90,sy),(92,275),(113,275),(113,255),(113,191),(117,190),
           (113,146),(113,89),(117,87),(113,56),(113,18),(111,17)])
    p.linking([(113,275),(125,275),(139,289),(140,292),(128,302),(124,301),(113,287),(113,275)])
    p.data["street_actors"]=sorted(p.guests)
    def span(pic):
        d=ImageDraw.Draw(pic)
        beyond(p,pic)
        axis=110*16+5
        cables(d,axis,[31*16,57*16,233*16,274*16])
        for x in [axis-104,axis+104]:
            for y in (31*16-84,274*16-84):
                d.rounded_rectangle((x-10,y-12,x+11,y+13),3,fill=IRON,outline=NIGHT,width=2)
                d.rectangle((x-6,y-9,x+7,y+10),fill=METAL,outline=BRIGHT)
                d.rectangle((x-3,y-5,x+4,y+7),fill=ARCH,outline=IRON)
                d.line((x-8,y+15,x+13,y+15),fill="#b3edf7")
        carriageway(d)
        lay_footbridge(pic,land)
        for y in [57,233]:superstructure(d,axis,y*16)
        terminal(pic,True,sy)
        pic.paste(surface("quay"),(89*16,sy*16))
    p.depth.append(span)
    checkpoint(p,89,sy,"left",1)
    medallion(p,111,16,"up")


def create():
    """Overhead traffic. Never rotate a side elevation into the top view."""
    from .bungalows import FOLDER
    atlas=Image.new("RGBA",(24*6,104))
    for i,(body,shade,lit) in enumerate([("#b5534c","#7b3f4b","#fa9a6a"),
        ("#dda23b","#966043","#fff19a"),("#5685aa","#355373","#8cd7e6"),
        ("#cedbc7","#758998","#fffee3"),("#758e74","#446056","#abe391")]):
        car=Image.new("RGBA",(24,52))
        d=ImageDraw.Draw(car)
        top=2 if i>=3 else 10
        b=49-top
        d.rounded_rectangle((4,top+3,23,b+2),4,fill=(15,27,55,131))
        d.rounded_rectangle((2,top+1,20,b+1),4,fill=shade,outline=INK)
        d.rounded_rectangle((2,top,20,b-2),4,fill=body,outline=INK)
        for x in (2,20):
            for y in (top+6,b-6):d.line((x,y-2,x,y+2),fill=INK,width=2)
        d.line((4,top+4,4,b-5),fill=lit)
        d.line((18,top+3,18,b-4),fill=shade)
        d.line((6,top+2,16,top+2),fill=lit)
        d.rounded_rectangle((4,top+5,18,b-7),3,fill="#34425e",outline=shade)
        d.line((7,top+6,15,top+6),fill="#7d9fae")
        d.line((5,top+10,10,top+5),fill="#a6d0d4",width=2)
        d.rounded_rectangle((6,top+11,16,b-11),2,fill=body,outline=shade)
        d.line((7,top+12,15,top+12),fill=lit)
        for x in (5,15):
            d.rectangle((x,top+2,x+2,top+3),fill=PALE)
            d.rectangle((x,b-5,x+2,b-4),fill="#ff644e")
            d.rectangle((x-4 if x==5 else x+5,top+11,x-2 if x==5 else x+7,top+12),fill=body)
        if i==3:
            for y in [17,27]:
                d.rectangle((7,y,15,y+6),fill=lit,outline=shade)
                d.line((9,y+3,13,y+3),fill=shade)
        if i==4:
            d.rectangle((2,18,20,45),fill=shade,outline=INK)
            for y in range(19,44,4):
                d.rectangle((4,y,18,y+2),fill=body)
                d.line((4,y,17,y),fill=lit)
        if i==1:d.rectangle((8,23,14,25),outline="#fff6b4",fill="#966040")
        atlas.paste(car,(24*i,0))
        atlas.paste(car.transpose(Image.Transpose.ROTATE_180),(24*i,52))
    ship=Image.new("RGBA",(24,52))
    d=ImageDraw.Draw(ship)
    d.polygon([(12,0),(21,10),(21,38),(2,38),(2,10)],fill="#e0f1e8",outline=NIGHT)
    d.polygon([(12,3),(19,11),(19,35),(4,35),(4,11)],fill="#cc9560",outline=IRON)
    d.rectangle((4,12,19,20),fill=BRIGHT,outline=NIGHT)
    d.rectangle((6,14,17,16),fill="#46869c",outline=NIGHT)
    for j,col in enumerate([ARCH,IRON,SUN]):
        d.rectangle((5,22+j*4,18,25+j*4),fill=col,outline=NIGHT)
    for j in range(4):
        for x in (6-j,16+j):d.line((x,38+j*3,x+1,41+j*3),fill="#b9eeed")
    atlas.paste(ship,(24*5,0))
    atlas.paste(ship.transpose(Image.Transpose.ROTATE_180),(24*5,52))
    atlas.save(FOLDER/"span_traffic.png")
