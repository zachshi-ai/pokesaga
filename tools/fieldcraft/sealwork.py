"""Low-relief pictures for the courts on Route 10.

Their borders follow the three actual widths of the processional path.
Neither wall graphics nor the generator housings cover a walking cell.
"""
from math import pi, sin, cos
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .tiles import speckle,surface
from .windbreaks import scatter
from .groves import floret
from .native import coords

INK="#3d3447"
OXIDE="#815045"
EARTH="#a46147"
COPPER="#c9864e"
SAND="#e7a966"
GOLD="#fadb80"
PALE="#fff0bd"
SHALE="#5c5474"
BLUE="#485576"
AQUA="#428d9f"
GLASS="#85d3cb"
WHITE="#eaf6dc"


def surrounds(p,border,n):
    y,x=np.indices(border.shape)
    snow=n==8
    p.land[border]="snow" if snow else "fern"
    distance=ndimage.distance_transform_edt(border)
    split=.75*np.sin(.38*y+.6*x+n)+np.cos(.31*x-.39*y+2*n)
    gap=(split>1.2)&(distance>2.)
    bank=border&~gap
    def fringe(pic):
        scatter(p,pic,bank,snow=snow)
        if snow:return
        for u,v in sorted(coords(border&gap)):
            k=speckle(u,v,n)
            if k%5>1:continue
            flower=floret(n%3,k%4)
            pic.paste(flower,(u*16,v*16),flower)
    p.feature(fringe)


def tapestry(d,x,y,a,b,rim,bg,cap):
    d.rounded_rectangle((x-a,y-b,x+a,y+b),min(10,a,b),fill=rim,outline=INK,width=2)
    d.rounded_rectangle((x-a+3,y-b+3,x+a-3,y+b-3),min(6,a-3,b-3),fill=bg,outline=cap)
    for i in (x-a+6,x+a-6):
        for j in (y-b+6,y+b-6):
            d.ellipse((i-2,j-2,i+2,j+2),fill=cap,outline=INK)


def stone(d,x,y,b,c):
    for offset,tone in [(0,INK),(2,c),(4,INK),(6,OXIDE)]:
        r=b-offset
        d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=tone)
    d.line((x-2,y,x,y-4,x+2,y),fill=PALE)


def causeway(d,x,y,w,h):
    d.rectangle((x,y,x+w-1,y+h-1),fill=INK)
    for b in range(y,y+h-5,8):
        d.rectangle((x+1,b+1,x+w-2,b+7),fill=EARTH)
        d.line((x+1,b+1,x+w-2,b+1),fill=GOLD,width=2)
        for a in (x+2,x+w-4):
            d.line((a,b+2,a,b+6),fill=SAND,width=2)
        if (b-y)%32==16:
            u=x+w//2
            d.line((u-4,b+5,u,b+2,u+4,b+5),fill=PALE,width=2)


def beetle(d):
    x=248
    tapestry(d,x,239,135,79,OXIDE,"#736159",SAND)
    for r,c in ((76,OXIDE),(73,COPPER),(71,INK),(69,"#655053")):
        d.ellipse((x-r-32,239-r,x+r+32,239+r),fill=c)
    for k in range(20):
        a=pi*k/10
        u=x+round(96*cos(a));v=239+round(67*sin(a))
        if abs(u-x)>20:d.ellipse((u-2,v-2,u+2,v+2),fill=GOLD,outline=INK)
    for s in (-1,1):
        def q(a,b):return x+s*a,b
        def path(*pts):return [q(*point) for point in pts]
        for j,leg in enumerate((
                [(43,218),(71,211),(88,181),(103,176)],
                [(41,240),(87,238),(105,227),(119,227)],
                [(35,259),(75,275),(89,297),(111,303)])):
            for w,c in ((18,INK),(14,OXIDE),(9,COPPER),(4,GOLD)):
                d.line(path(*leg),fill=c,width=w,joint="curve")
            for u,v in leg[1:3]:
                a=x+s*u
                d.ellipse((a-7,v-7,a+7,v+7),fill=COPPER,outline=INK,width=2)
                d.ellipse((a-3,v-4,a+3,v+1),fill=GOLD)
        # Broad enamel wing cases in a bevelled frame.
        d.polygon(path((8,180),(21,182),(39,191),(57,207),(62,227),(57,258),
                       (40,270),(18,268),(8,262)),fill="#255565",outline=INK,width=3)
        for j,c in enumerate((SAND,INK,"#57aaa5","#3c8e8b")):
            d.polygon(path((11+j,184+2*j),(31,192+j),(49-j,205+j),(57-j,222),
                           (52-j,253-j),(40,263-j),(27,265-j),(11+j,258-j)),fill=c)
        d.line(path((18,197),(35,203),(45,218),(48,239)),fill="#78cbc1",width=3)
        for a,b in ((27,221),(34,243)):
            stone(d,x+s*a,b,10,GOLD)
        d.line(path((9,269),(38,266),(47,278),(43,291),(34,302),(10,307)),fill=INK,width=9)
        d.polygon(path((9,269),(38,266),(47,278),(43,291),(34,302),(10,307)),fill=EARTH,outline=COPPER,width=3)
        d.polygon(path((23,282),(39,279),(34,289),(23,290)),fill=GOLD,outline=INK,width=2)
        d.line(path((26,284),(33,283)),fill=PALE)
        for a in (15,19):d.line(path((a,275),(a+8,271)),fill=SAND)
        for w,c in ((7,INK),(4,COPPER),(1,GOLD)):
            d.line(path((23,297),(50,304),(61,297)),fill=c,width=w)
    causeway(d,240,160,16,160)


def engines(d):
    d.rectangle((112,160,383,319),fill="#333957")
    for y in range(160,320,16):
        for x in range(112,382,16):
            d.rectangle((x,y,x+15,y+15),fill=BLUE,outline="#323e57")
            d.line((x+2,y+2,x+13,y+2),fill="#637790")
    for s in (-1,1):
        pipe=248+96*s
        for j,c in ((0,INK),(3,COPPER),(6,INK)):
            d.line((pipe+j,161,pipe+j,319),fill=c,width=4)
        for v in (189,239,289):
            for w,c in ((24,INK),(20,EARTH),(16,OXIDE)):
                d.line((pipe,v,248+s*26,v),fill=c,width=w)
            for i in range(35,70,7):
                a=248+s*i
                d.rounded_rectangle((a-3,v-13,a+3,v+13),3,fill=COPPER,outline=INK)
                d.line((a-1,v-10,a-1,v+7),fill=GOLD,width=2)
            for w,c in ((6,BLUE),(4,GLASS),(1,WHITE)):
                d.line((pipe,v,248+s*27,v),fill=c,width=w)
            u=248+s*83
            tapestry(d,u,v,27,23,BLUE,METAL,GLASS)
            for r,c in ((21,INK),(19,"#98a8af"),(17,BLUE),(15,INK),(13,AQUA)):
                d.ellipse((u-r,v-r,u+r,v+r),fill=c)
            for k in range(4):
                a=pi*k/2+(v-189)*.07
                pts=[(u+round(r*cos(a+b)),v+round(r*sin(a+b))) for r,b in ((3,.1),(11,0),(13,.8),(7,.58))]
                d.polygon(pts,fill="#8ce3db",outline="#25495d")
            d.ellipse((u-4,v-4,u+4,v+4),fill=WHITE,outline=INK)
            for i in (-1,1):
                a=248+s*28
                d.rectangle((a-3,v+9*i-3,a+3,v+9*i+3),fill=GOLD,outline=INK)
    for v in range(160,320,16):
        d.rectangle((224,v,271,v+15),fill="#616881",outline=INK)
        d.line((225,v+1,270,v+1),fill=PALE)
        for a in (227,266):
            d.line((a,v+2,a,v+13),fill=INK,width=4)
            d.line((a,v+3,a,v+12),fill=GLASS,width=2)
        for u in range(233,263,5):d.line((u,v+5,u-3,v+11),fill=BLUE,width=2)
        if v%32==0:d.line((242,v+9,248,v+5,254,v+9),fill=GLASS,width=2)


METAL="#78879d"


def escarpment(pic,d,p,lo,hi,dragon):
    # Fixed-width retaining walls over the twin reliefs, natural ledges
    # in the mine cut. Their edges follow the flared ends of the track.
    for side in (-1,1):
        slab=Image.new("RGBA",(512,512))
        paint=ImageDraw.Draw(slab)
        u=248+side*81;v=(lo+hi+1)*8
        if dragon:
            tapestry(paint,u,v,54,94,OXIDE,"#825446",SAND)
            for dx in (-1,1):
                x=u+dx*48
                for y in range(126,298,16):
                    paint.line((x,y,x,y+10),fill=COPPER,width=3)
                    paint.point((x,y+8),fill=GOLD)
            for r,c in ((44,INK),(41,COPPER),(38,EARTH),(35,OXIDE)):
                paint.ellipse((u-r,203-r,u+r,203+r),fill=c)
        else:
            paint.rectangle((72,132,428,340),fill=OXIDE)
            for j in range(7):
                y=157+j*26
                for i in range(5):
                    x=u-64+i*30+(j%2)*15
                    k=speckle(x,y,29)
                    y1=y+k%9-4
                    shape=[(-18,5),(-12,-6),(4,-11),(16,-5),(19,2),(15,18),(1,20),(-14,15)]
                    paint.polygon([(x+a,y1+b) for a,b in shape],fill=EARTH,outline=OXIDE)
                    paint.polygon([(x+a,y1+b) for a,b in shape[:5]]+[(x,y1+9)],
                                  fill=COPPER if k%3 else "#c08049",outline=OXIDE)
                    paint.line((x-16,y1+3,x-10,y1-5,x+3,y1-9,x+12,y1-5),fill=SAND,width=3)
                    for off in (-8,4,9):
                        paint.line((x+off,y1+9,x+off-1,y1+13+k%4),fill=OXIDE,width=2)
                    if k%5==0:
                        for a in (-6,0,6):
                            y2=y1-5+k%4
                            paint.polygon([(x+a-3,y2+3),(x+a,y2-5),(x+a+4,y2+1),(x+a+2,y2+5)],
                                          fill=GLASS if a else GOLD,outline=INK)
                            paint.point((x+a,y2-2),fill=WHITE)
        for j in range(lo,hi+1):
            path=np.flatnonzero(p.dry[j])
            left,right=int(path[0])*16,(int(path[-1])+1)*16
            a,b=(112,left) if side<0 else (right,384)
            span=(a,j*16,b,(j+1)*16)
            crop=slab.crop(span)
            if crop.getbbox():
                # The mobile walkway never inherits a bevel or an ore deposit.
                pic.alpha_composite(crop,(a,j*16))
            for i,c in enumerate((INK,OXIDE,COPPER,GOLD)):
                x=(b-1-i) if side<0 else a+i
                d.line((x,j*16,x,j*16+15),fill=c)
        for q in (lo*16,hi*16+14):
            a,b=(112,154) if side<0 else (340,383)
            d.line((a,q,b,q),fill=INK,width=3)
            d.line((a,q,b,q),fill=GOLD)


def dragons(d):
    # Twin stylised stone reliefs face a common central path. Leave
    # the west flare and both sets of stairs completely unobstructed.
    for s in (-1,1):
        def path(*pts):return [(248+s*a,v) for a,v in pts]
        rock="#4a4861" if s==1 else "#ab8767"
        base="#716d89" if s==1 else "#e5c087"
        hi="#9ca9bd" if s==1 else "#fff1b8"
        outline=[(47,205),(40,183),(64,166),(93,158),(118,126),(112,172),
                 (128,158),(117,195),(93,214),(99,236),(123,262),(88,253),(69,227),
                 (63,245),(49,233),(39,220)]
        d.polygon(path(*outline),fill=rock,outline=INK,width=3)
        d.polygon(path((45,184),(86,164),(99,161),(113,141),(105,182),(118,177),
                       (92,204),(90,222),(61,205),(48,214),(50,195)),fill=base,outline=rock)
        d.line(path((50,185),(92,165),(111,145)),fill=hi,width=3)
        for i in range(3):
            d.line(path((63+i*12,184-i*2),(80+i*11,182-i*3),(84+i*10,172-i*2)),fill=hi,width=2)
        d.polygon(path((52,191),(83,185),(70,197),(57,196)),fill=INK)
        d.line(path((58,193),(72,190)),fill=GOLD,width=2)
        d.line(path((43,205),(56,200),(85,214),(76,222),(64,217),(54,222),(43,215)),fill=INK,width=3)
        d.polygon(path((56,205),(66,209),(60,216)),fill=PALE,outline=rock)
        for i in range(3):
            d.line(path((83+i*3,220+i*7),(89+i*4,235+i*6),(97+i*7,239+i*5)),fill=base,width=2)
        stone(d,248+84*s,282,14,GOLD)


def relief(p,n):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        if n==4:beetle(d)
        elif n==5:engines(d)
        else:
            lo,hi=(7,18) if n==9 else (10,19)
            for j in range(lo,hi+1):
                for i in np.flatnonzero(p.dry[j]):
                    pic.paste(surface("dirt",speckle(int(i),j,n)%6),(int(i)*16,j*16))
            escarpment(pic,d,p,lo,hi,n==9)
            if n==9:dragons(d)
    p.depth.append(paint)


def maze(p,pic):
    # The player can enter tall grass but never the clipped lime hedges.
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(p.encounters & p.dry)):
        u=x*16;v=y*16
        d.rectangle((u,v,u+15,v+15),fill="#98c66b")
        for i,j in ((4,7),(12,6),(8,14),(2,14),(14,13)):
            a=u+i;b=v+j
            d.polygon([(a-2,b-5),(a,b-2),(a+2,b-6),(a+2,b),(a-1,b)],fill="#3c8650")
            d.line((a-1,b-2,a,b),fill="#7bb953")
            d.point((a+2,b-5),fill="#cee485")
