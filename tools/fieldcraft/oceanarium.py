"""The long, glazed sea crossing and its two station concourses."""
from math import sin,cos,tau
from functools import lru_cache

from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage

from .districts import district,retire,reopen,fixture,notice,row
from .east_unova import neighbors
from .quays import medallion
from .tiles import sprite,surface,speckle
from .bungalows import FOLDER
from .reef import frond

INK="#203451"
LIGHT="#d5f3e2"
GOLD="#f5d07b"
TEAL="#4895a2"
SOUTH="#e38765"
NORTH="#62c1c6"


def shoal(tone,pose):
    """A set of small aquarium silhouettes, with alternate tail strokes."""
    body,glint,fin=[
        ("#df754e","#ffcd6d","#b34d4d"),("#4b99c8","#c2e8ee","#376192"),
        ("#ddc169","#fff4b2","#be7553"),("#599997","#9ad5bf","#275f7d")
    ][tone]
    p=Image.new("RGBA",(28,18))
    d=ImageDraw.Draw(p)
    start=2+pose*2
    d.polygon([(start,4+pose),(8,8),(8,10),(start,14-pose),(start+1,9)],fill=fin,outline=INK)
    d.polygon([(9,7),(10,2),(15,1),(20,6),(15,16),(10,15)],
              fill=fin,outline=INK)
    d.polygon([(6,9),(12,5),(18,4),(23,6),(25,10),(21,13),(14,14),(9,11)],
              fill=body,outline=INK)
    d.line((9,9,14,6,20,6),fill=glint)
    d.line((15,13,20,12,23,10),fill=glint)
    d.ellipse((19,6,23,10),fill=LIGHT,outline=INK)
    d.rectangle((21,7,22,9),fill=INK)
    for j in (12,16) if tone in (0,2) else (13,):
        d.line((j,6,j-1,10,j+1,12),fill=glint,width=2)
    d.line((15,9,12+pose,11),fill=fin,width=2)
    return p


def ray(pose):
    im=Image.new("RGBA",(76,66))
    d=ImageDraw.Draw(im)
    d.line([(3,38),(14,37),(24,32),(42,32)],fill="#153150",width=3)
    d.line([(3,37),(14,36),(24,31),(42,31)],fill="#67999e")
    for i in (-1,1):
        def wing(x,y):return x,33+i*y
        tip=30-6*pose
        d.polygon([wing(24,0),wing(35,10),wing(32,tip),wing(47,tip-7),
                   wing(59,12),wing(68,6),wing(71,0)],fill="#4787a2",outline="#112e51",width=2)
        d.polygon([wing(27,1),wing(39,11),wing(35,tip-4),wing(47,tip-9),wing(53,9),wing(65,1)],
                   fill="#345c88")
        d.line([wing(33,tip-2),wing(46,tip-8),wing(57,11),wing(67,6)],fill="#7bc2c8",width=2)
        d.line([wing(58,8),wing(69,12),wing(72,10)],fill="#193655",width=3)
        d.line([wing(58,7),wing(69,11),wing(72,10)],fill="#b9e4d5")
        for x,y in ((42,9),(44,13),(47,11),(48,7),(51,8)):
            a,b=wing(x,y)
            d.line((a,b,a+1,b),fill="#7fb4bf")
        a,b=wing(61,5)
        d.ellipse((a-2,b-1,a+1,b+1),fill="#d5e8c6",outline=INK)
    d.line((26,33,61,33),fill="#346687",width=3)
    d.line((39,33,57,33),fill="#73a8b1")
    return im


def create():
    bank=Image.new("RGBA",(152,138))
    for q in range(2):
        for i in range(4):bank.alpha_composite(shoal(i,q),(q*76,i*18))
        bank.alpha_composite(ray(q),(q*76,72))
    bank.save(FOLDER/"ocean_schools.png")


def coral(d,x,y,r,tone):
    lo,hi=[("#963c5b","#f2987e"),("#5c537d","#af9aca"),
           ("#ad7750","#ffcf87"),("#424b7a","#759fc0")][tone]
    for side in (-1,1):
        for i in range(3):
            u=x+side*(i+1)*r//3
            v=y-r//2-(i%2)*r//4
            path=[(x,y),(x+side*i*r//4,y-r//5),(u,y-r//3),(u-2*side,v)]
            d.line(path,fill=INK,width=5)
            d.line(path,fill=lo,width=3)
            d.line((u-2*side,v,u+3*side,v-r//5),fill=hi,width=2)
            d.line((u,y-r//3,u+5*side,y-r//3-1,u+6*side,y-r//3-6),fill=hi,width=2)
    d.line((x,y,x+2,y-r+3),fill=lo,width=4)
    d.line((x-1,y-r+8,x,y-r),fill=hi,width=2)


def seabed(p):
    # A dark trench in the centre, lighter near each gate. Broken reefs
    # and shadowed sand bars take the place of flat, tiled blue squares.
    sea=Image.new("RGBA",(p.w*16,p.h*16))
    d=ImageDraw.Draw(sea)
    for y in range(sea.height):
        u=y/sea.height
        s=sin(tau*u*.5)
        c=(round(42-18*s),round(117-55*s),round(142-42*s))
        d.line((0,y,sea.width,y),fill=c)
    for k in range(293):
        n=speckle(k,194,7121)
        x=2+(n%500)
        y=(419*k+7)%sea.height
        size=6+(n//107)%33
        d.arc((x-size,y-size//3,x+size,y+size//3),0,120,fill="#387590")
        if n%3==0:d.line((x+1,y+2,x+5,y+2),fill="#52979f")
    for i in range(39):
        s=speckle(i,42,97)
        x=121+s%28 if i%2==0 else 357-s%28
        if i%5==1:x=245+s%47
        y=i*82+s%45
        r=22+int(s//6)%40
        for a,b,ink in ((1.,8,"#173653"),(.94,3,"#245070"),(.83,-2,"#386678"),(.69,-6,"#43788a")):
            d.polygon([(x+int(cos(j*tau/21)*(r+speckle(j,i,111)%11)*a),
                y+b+int(sin(j*tau/21)*(r*.52+speckle(i,j,54)%12)*a)) for j in range(21)],fill=ink)
        for j in range(9):
            n=speckle(i,j,182)
            u=x+n%(2*r)-r
            v=y+(n//19)%18-16
            if j%5==1:coral(d,u,v,9+n%15,(i+j)%4)
            elif j%2==0:frond(d,u,v,n)
            else:
                d.ellipse((u-6,v-3,u+6,v+4),fill="#1d4358",outline="#0d3651")
                d.arc((u-5,v-2,u+5,v+5),190,321,fill="#68989a",width=2)
    # A submerged colonnade at the halfway point.
    for x in (122,213,300,386):
        for y in (1470,1575,1690):
            h=38+speckle(x,y,12)%28
            d.ellipse((x-2,y-10,x+34,y+18),fill="#132c4b")
            d.rectangle((x-12,y-h,x+12,y+2),fill="#466a78",outline=INK)
            for v in range(y-h+5,y,9):
                d.line((x-11,v,x+11,v),fill="#325165")
            d.rectangle((x+6,y-h,x+11,y),fill="#1f485a")
            d.rectangle((x-15,y-6,x+15,y+2),fill="#436678",outline=INK)
            d.rectangle((x-16,y-h-5,x+16,y-h+4),fill="#669097",outline=INK)
            d.line((x-16,y-h-4,x+15,y-h-4),fill="#8eb3ac")
            if x<256:frond(d,x+7,y+1,h)
    return sea


def ribs(d,y,left,right):
    # Uprights on the two *blocked* tiles and a narrow upper glass rib.
    for x in (left-8,right+8):
        d.rectangle((x-7,y-18,x+7,y+15),fill="#36728a",outline=INK)
        d.rectangle((x-4,y-15,x+4,y+11),fill="#73b5bd",outline=INK)
        d.rectangle((x-3,y-8,x+3,y+2),fill="#ffe6a2",outline=INK)
        d.line((x-1,y-7,x-1,y),fill=LIGHT,width=2)
    for shift,c in ((3,"#274e71"),(1,"#578e9e"),(-1,"#9acece"),(-2,"#4d7593")):
        d.arc((left-8,y-31+shift,right+8,y+25+shift),180,360,fill=c,width=2)


def promenade(pic,p):
    d=ImageDraw.Draw(pic)
    for j in range(8,193):
        cols=np.flatnonzero(p.dry[j])
        if not len(cols):continue
        u=int(cols[0])*16
        v=(int(cols[-1])+1)*16-1
        y=j*16
        # Broad panes, a central non-slip tread, amber lamps and an
        # occasional wider lookout. Fish remain visible through the glass.
        for i in range(u,v+1,32):
            x2=min(i+31,v)
            d.rectangle((i,y,x2,y+15),fill=(128,207,211,66))
            if (j-1)%3==0:d.line((i,y,x2,y),fill=(188,241,227,132))
            d.line((i,y,i,y+15),fill=(52,103,134,172))
            if (j+i//32)%9==1 and x2-i>=10:
                d.line((i+3,y+9,i+8,y+4),fill=(204,251,238,163))
                d.line((i+4,y+11,i+10,y+5),fill=(224,255,249,198))
        for x in ((u-4,v-5) if j not in (8,192) else ()):
            d.rectangle((x,y,x+8,y+15),fill="#4d869b",outline=INK)
            d.line((x+2,y,x+2,y+15),fill="#a5dcd8",width=2)
            d.line((x+5,y,x+5,y+15),fill="#27657f")
            if j%4==0:d.rectangle((x+2,y+5,x+6,y+10),fill=GOLD,outline=INK)
        center=15*16+8
        def bend(py):
            # The two doors are offset from the spine. Make the rail
            # follow the curve without a stair-step at the grid line.
            t=max(0.,min(1.,(15-py)/6))
            t2=max(0.,min(1.,(py-186)/6))
            return round(center+64*t*t*(3-2*t)+32*t2*t2*(3-2*t2))
        for r in range(16):
            line=y+r
            axis=bend((line+0.5)/16)
            a,b=max(u,axis-23),min(v,axis+23)
            if a>=b:continue
            c="#6393a1" if r in (0,15) else "#a7c8bb" if r==1 else (140,187,186,229)
            d.line((a,line,b,line),fill=c)
            for side,step in ((a,1),(b,-1)):
                for t,c in enumerate(("#183e59","#73b0b5",LIGHT,"#537f8c")):
                    d.point((side+step*t,line),fill=c)
                if r in (4,11):d.point((side+step*6,line),fill="#628c94")
        if j%12==6:
            for dx,direction,c in [(-9,-1,LIGHT),(8,1,GOLD)]:
                for k in (-2,3):
                    d.line([(center+dx-4,y+8+k),(center+dx,y+8+k+3*direction),
                            (center+dx+4,y+8+k)],fill=c,width=2)
    # Tie the glass to the end walls. The northern vestibule has a
    # narrower footprint than the main tube, with two genuine shoulders.
    for x1,x2,y in ((140,181,208),(314,356,208),(172,293,144),(140,258,3072),(302,356,3072)):
        d.rectangle((x1,y-5,x2,y+3),fill="#376885",outline=INK)
        d.line((x1+1,y-3,x2-1,y-3),fill="#afdadd",width=2)
        for x in (x1+3,x2-4):
            d.rectangle((x-3,y-6,x+3,y+3),fill="#64a0ad",outline=INK)
            d.rectangle((x-1,y-4,x+1,y),fill=GOLD)
    for y in (17,38,61,83,115,137,160,184):
        ribs(d,16*y,9*16,22*16-1)
    for y in (28,75,99,126,173):
        for x in (10,20):
            a,b=x*16,y*16
            d.rounded_rectangle((a-5,b-18,a+22,b+17),5,fill="#31607b",outline=INK)
            d.rectangle((a-3,b-16,a+20,b+15),fill="#6e9eaa",outline="#bbe1d7")
            for t in (0,5,10,15,20):d.line((a+t,b-15,a+t,b+14),fill="#588698")
            d.ellipse((a-1,b-9,a+17,b+9),fill="#336581",outline="#244769")
            d.arc((a+2,b-6,a+14,b+6),12,308,fill=GOLD if y>99 else LIGHT,width=2)
            d.arc((a+6,b-2,a+11,b+3),180,480,fill=LIGHT)
    d.rectangle((17*16-11,192*16+12,17*16+27,192*16+15),fill=SOUTH)
    d.rectangle((19*16,8*16,19*16+15,8*16+4),fill=NORTH)



def glass(p):
    pic=Image.new("RGBA",(p.w*16,p.h*16))
    promenade(pic,p)
    # The actual openings are asymmetrical. Three steps lead to an
    # illuminated panel outside the clear acrylic roof at either end.
    d=ImageDraw.Draw(pic)
    for x,y,sign,colour in [(19,8,-1,NORTH),(17,192,1,SOUTH)]:
        u,v=x*16+8,y*16+8
        for j in range(6):
            r=14+j//2
            b=v+sign*(5+4*j)
            d.rectangle((u-r,b-1,u+r,b+2),fill="#51778b",outline=INK)
            d.line((u-r+1,b,u+r-1,b),fill="#b8d8d1")
        anchor=v+sign*32
        d.rounded_rectangle((u-21,anchor-9,u+21,anchor+9),4,fill=colour,outline=INK)
        for i in (-1,0,1):
            d.line([(u+i*11-3,anchor-2*sign),(u+i*11,anchor+2*sign),(u+i*11+3,anchor-2*sign)],
                  fill=LIGHT,width=2)
    return pic


@district("b2","marine_tube",path="quay",yards=False)
def gallery(p):
    retire(p,"tube_","glass_")
    p.art["ocean_glass"]="res://assets/street_layers/"+p.id+"_glass.png"
    p.lane(3,(19,8),(19,10),(15,14),(15,188),(17,192))
    for y in (28,75,99,126,173):
        p.lane(3,(10,y),(20,y))
    p.lane(2,(11,9),(19,9))
    p.linking([(17,191),(10,173),(20,126),(10,99),(20,75),(10,28),(19,9)])
    neighbors(p,{(19,177):("海洋学者","沿着白色箭头往北走，就到青海波市。金箭头指向涟漪镇。"),
        (18,138):("潜水员","玻璃下面闪了一下，原来是一群小鱼一起转身了。"),
        (11,89):("小游客","仔细往脚下看！我数过了，海底有三排断掉的石柱。"),
        (13,54):("观光客","刚才有一条大鱼从我的鞋底游过去。我下意识地抬了一下脚。"),
        (18,27):("工作人员","从一头步行走到另一头，两边的服务台就能安排接驳车了。")})
    for n in p.npcs:
        n["unova_gfx"]={177:73,138:30,89:21,54:35,27:76}[n["at"][1]]
    p.depth.append(lambda pic:pic.paste(seabed(p)))


def concourse(pic,p,south):
    """A corridor with recessed guide lights and a staffed waiting hall."""
    tint=SOUTH if south else NORTH
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width-1,pic.height-1),fill="#112233")
    floor=p.dry
    backing=ndimage.binary_dilation(floor,np.ones((3,3)))
    for y,x in zip(*np.nonzero(backing)):
        i,j=int(x),int(y)
        if floor[j,i]:
            mat="quay" if (south and (i>=10 or j>=15) or not south and i>=16) else "promenade"
            pic.paste(surface(mat,speckle(i,j,414)%8),(i*16,j*16))
            continue
        u,v=i*16,j*16
        if j<p.h-1 and floor[j+1,i]:
            d.rectangle((u,v,u+15,v+15),fill="#59849b",outline=INK)
            d.rectangle((u+1,v+1,u+14,v+10),fill="#90d5d2",outline="#426381")
            d.line((u+3,v+6,u+6,v+3),fill=LIGHT,width=2)
            d.line((u+2,v+12,u+13,v+12),fill=tint,width=2)
        else:
            d.rectangle((u,v,u+15,v+15),fill="#365276",outline=INK)
            d.line((u+2,v+2,u+13,v+2),fill="#749aaf",width=2)
            d.rectangle((u+3,v+5,u+12,v+10),fill="#2d4764",outline="#517590")
            if j%3==0:d.line((u+6,v+7,u+9,v+7),fill=GOLD,width=2)
    route=[(5,17),(5,8),(26,8),(26,0)] if south else [(1,5),(21,5),(21,20)]
    for width,color in ((19,INK),(17,tint),(13,"#447b87"),(11,"#518c99")):
        d.line([(x*16+8,y*16+8) for x,y in route],fill=color,width=width,joint="curve")
    for x,y in zip(*np.nonzero(floor.T)):
        if (int(x),int(y)) in p.ports:continue
        if x>=1 and not floor[y,x-1] or x<p.w-1 and not floor[y,x+1]:
            q=int(x*16)+(0 if not floor[y,x-1] else 15)
            d.line((q,int(y*16),q,int(y*16)+15),fill="#607989")
        if y and not floor[y-1,x]:
            d.rectangle((int(x*16),int(y*16),int(x*16)+15,int(y*16)+2),fill="#607889")
    turns=[(5,14,0),(5,10,0),(12,8,1),(20,8,1),(26,4,0)] if south else [
        (21,16,0),(21,11,0),(21,7,0),(17,5,3),(8,5,3)]
    for x,y,k in turns:
        a,b=x*16+8,y*16+8
        dx,dy=((0,-1),(1,0),(0,1),(-1,0))[k]
        pts=[(a+dx*m+dy*n,b+dy*m-dx*n) for m,n in [(-3,-3),(0,0),(-3,3)]]
        for step in (0,4):d.line([(i+dx*step,j+dy*step) for i,j in pts],fill=LIGHT,width=2)
    # A recessed desk under the ticket agent. Leave the contact cell free.
    x,y=(9,12) if south else (6,9)
    u,v=x*16+8,y*16+8
    d.rounded_rectangle((u-13,v-11,u+13,v+12),3,fill="#548b9d",outline=INK)
    d.rectangle((u-12,v+3,u+12,v+8),fill=tint,outline=INK)
    d.line((u-11,v+4,u+11,v+4),fill=LIGHT)


@district("b2","b2_zone_414 b2_zone_471",yards=False)
def station(p):
    south=p.id.endswith("414")
    p.data["name"]="海洋隧道·"+("涟漪站" if south else "青海波站")
    if south:
        reopen(p,(8,12,8,12))
        p.lane(3,(5,17),(5,8),(26,8),(26,0))
        p.lane(2,(5,12),(8,12))
        p.linking([(5,16),(8,12),(5,8),(26,1)])
        row(p,"bench",(7,5))
        row(p,"planter_compact",(4,5),(9,5),(9,14),width=1)
        neighbors(p,{(3,7):("游客","沿蓝色指引线往右拐。尽头的楼梯通向海底。")})
    else:
        reopen(p,(6,8,6,8))
        p.lane(3,(1,5),(21,5),(21,20))
        p.lane(2,(6,6),(6,8))
        p.linking([(2,5),(6,8),(21,6),(21,19)])
        row(p,"bench",(8,3))
        row(p,"planter_compact",(4,3),(13,3),(15,8),width=1)
        neighbors(p,{(11,4):("候车人","站外就是木栈道。坐车的人在左边的服务台排队。")})
    d=next(n for n in p.npcs if n.get("unova_gfx")==76)
    d.update(name="接驳员",marine_service=True,lines=["要去隧道的另一头吗？"])
    from .relic import start
    start(p,(5,10) if south else (4,5))
    p.art["field_framing"]={"zoom":1.74}
    p.depth.append(lambda pic:concourse(pic,p,south))
    for w in p.warps:
        if w["to"]["map"]=="unova_marine_tube":
            w["to"]["at"]=[17,191] if south else [19,9]
        x,y=w["at"]
        medallion(p,x,y,("up" if y==0 else "left" if x==1 else "down"))
