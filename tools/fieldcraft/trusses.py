"""The raised rails and foundations of a six-tile-wide observation deck."""
import math
from PIL import Image, ImageDraw
from .tiles import speckle

INK="#273858"
STEEL="#566e91"
RIM="#8eb6cf"
SNOW="#e1f2ee"
LIGHT="#ffdb85"
JADE="#298293"
SEAL="#345677"
PIERS=(312,1039,1776,2503)
T,B=31*16,37*16


def delta(d):
    # Quiet water. Leave room in the surface for reflections of the ribs.
    d.rectangle((0,0,3071,1023),fill="#3779aa")
    for y in range(10,1000,11):
        for x in range(0,3010,71):
            r=speckle(x,y,92)
            u=x+r%67;v=y+(r>>8)%8
            if r%11==0:continue
            w=13+(r>>3)%40
            d.line((u,v,u+w//2,v,u+w//2+3,v+2,u+w,v+2),
                   fill=("#3d85b5","#3981b2","#3d85b5","#346fa4")[r%4],width=3)
            if r%3==0:
                d.line((u+3,v+1,u+10,v+1),fill="#73afcb")
                d.line((u+12,v,u+16,v),fill="#589cbe")
            if r%29==0:
                d.line((u+5,v-2,u+5,v+2),fill=SNOW)
                d.line((u+3,v,u+7,v),fill=SNOW)
    for u in PIERS:
        for y in range(280,496,3):
            w=10+int((y-280)*.97)
            i=speckle(u,y,18)%23
            for s in (-1,1):
                d.line((u+s*(w+i),y,u+s*(w+i+27),y),fill="#30699a",width=2)


def bank(pic,east):
    from .groves import foliage
    # Near bank has a wooded shelf. The eastern bank cuts directly
    # into a dry ochre ridge. Terraces continue past the viewport.
    side=-1 if east else 1
    shore=16*176 if east else 0
    d=ImageDraw.Draw(pic)
    def edge(y):
        return int(229+32*math.sin((y+12)*.013)+47*math.cos(y*.007)+11*math.sin(y*.041)+
                   3*math.sin(y*.091)+2*math.sin(y*.14))
    def span(y,w1,w2,c):d.line((shore+side*w1,y,shore+side*w2,y),fill=c)
    earth=("#734e4d","#ae724f","#d79a62","#e4b474","#f4cf89") if east else (
           "#565c55","#826958","#b5865c","#d6ac72","#f1cf8a")
    leaf=("#cf965d","#dda96c","#e5bb7c","#f2cb8b") if east else (
          "#59874d","#6da455","#80b758","#9ec965")
    for y in range(1024):
        w=edge(y)
        # Foam and a cast shadow trace the rock rather than a tile grid.
        a=0 if y%21>9 else 3
        for i,c in [(40,"#418fba"),(31,"#5eafc6"),(20+a,"#91d5da"),(16+a,"#cfefe2"),
                    (13,"#2e6f8d"),(9,earth[0]),(6,earth[1]),(1,earth[2]),(-4,earth[3])]:
            span(y,-256,w+i,c)
        # Jagged rock faces and ledges with independently lit facets.
        for i in range(2):
            b=edge(y+4*i)-16*i
            j=(y+i*5)//19
            k=(y+i*5)%19
            t=speckle(i,j,27)
            face=min(6,k,18-k)
            width=10+face+(t%5)
            shade=0 if face<=1 else (1 if k>12 else 2+t%2)
            span(y,b-width+2,b+face,earth[shade])
            if k in (4,5,6):span(y,b-width+5,b+2,earth[4])
            if k>4:span(y,b+face-3,b+face,earth[1])
        a=min(edge(y+19)-37,w-19)+int(3*math.cos(y*.3))
        for t,c in [(3,earth[1]),(1,earth[4]),(-2,leaf[0]),(-6,leaf[1]),(-9,leaf[2])]:
            span(y,-239,a+t,c)
        if y%5==1:span(y,a-12-speckle(3,y,21)%18,a-10,leaf[1])
    for j in range(790):
        h=speckle(j,int(east),101)
        y=h%1018
        x=(h>>12)%382-120
        if x>edge(y+27)-64:continue
        u=shore+side*x
        d.line((u-2,y,u+2,y),fill=leaf[1],width=2)
        d.line((u,y-1,u+4,y-1),fill=leaf[3])
        if j%8==0:
            d.ellipse((u-7,y-5,u+7,y+5),fill=earth[1],outline=earth[0])
            d.polygon([(u-6,y),(u-2,y-7),(u+5,y-4),(u+6,y)],fill=earth[3])
            d.line((u-4,y-4,u,y-6,u+4,y-5),fill=earth[4])
    for y in range(0,1070,23):
        for x in range(-32 if not east else -252,edge(y+25)-84,26):
            n=speckle(x,y,20)
            if n%11<1 or (east and n%7>1):continue
            tree=foliage(("alder","linden","beech","cedar")[n%4])
            pic.alpha_composite(tree,(shore+side*x-16+n%8,y-37+n%7))


def footings(d):
    # The crown is broad enough to support the glass footway above
    # the three arches. A clear gap marks the water under the span.
    for x in PIERS:
        d.ellipse((x-77,741,x+89,786),fill="#316c98")
        for r,c in [(67,"#549dc1"),(57,"#bde8e9"),(53,"#346b95")]:
            d.ellipse((x-r,754-r//3,x+r,754+r//3),fill=c)
        d.rectangle((x-38,728,x+38,762),fill=INK)
        d.rectangle((x-36,730,x+36,758),fill=STEEL)
        d.rectangle((x-36,730,x+22,758),fill=RIM)
        d.line((x-38,732,x+38,732),fill=SNOW,width=3)
        for j,c in [(23,INK),(20,STEEL),(15,RIM),(9,STEEL),(5,SEAL)]:
            d.rectangle((x-j,544,x+j,729),fill=c)
    for a,b in zip(PIERS,PIERS[1:]):
        arch=[(u,724-round(178*math.sqrt(max(0,1-((2*u-a-b)/(b-a))**2))))
              for u in range(a,b+1)]
        for u,v in arch[32::32]:
            if v<B+14:continue
            d.line((u,B,u,v),fill=INK,width=6)
            d.line((u,B,u,v),fill=RIM,width=3)
        for t,c,w in [(8,INK,29),(8,STEEL,24),(1,RIM,14),(-4,SNOW,3)]:
            d.line([(u,v+t) for u,v in arch],fill=c,width=w,joint="curve")
    for x in PIERS:
        for u in (x-18,x+18):
            d.line((u,555,u,692),fill=INK,width=5)
            d.line((u,555,u,692),fill=RIM,width=2)
        for v in (617,673,718):
            d.rectangle((x-25,v-6,x+25,v+6),fill=INK)
            d.rectangle((x-24,v-4,x+24,v+4),fill=RIM)
            for q in (-20,20):d.ellipse((x+q-2,v-2,x+q+2,v+2),fill=STEEL)


def far_rail(d):
    # The high rail and its suspension wires stay behind both lamp
    # posts and spectators, even at the north edge of the footway.
    for a,b in zip(PIERS,PIERS[1:]):
        wire=[(u,T-27-int(74*((2*u-a-b)/(b-a))**2)) for u in range(a,b+1)]
        for u,v in wire[3::29]:
            d.line((u,v,u,T),fill=STEEL,width=4)
            d.line((u,v,u,T),fill=SNOW,width=2)
        for q,c,w in [(0,INK,12),(0,RIM,9),(3,STEEL,3),(-3,SNOW,2)]:
            d.line([(u,v+q) for u,v in wire],fill=c,width=w)
    for x in PIERS:
        d.rectangle((x-12,T-117,x+12,T),fill=STEEL,outline=INK,width=2)
        for u in (x-7,x+5):
            d.rectangle((u-2,T-111,u+2,T-10),fill=RIM)
            d.line((u-1,T-111,u-1,T-11),fill=SNOW)
        for v in (T-115,T-101,T-43,T-25):
            d.rectangle((x-14,v-2,x+14,v+2),fill=RIM,outline=INK)
        d.ellipse((x-4,T-124,x+4,T-115),fill=LIGHT,outline=INK,width=2)
        d.rectangle((x-9,T-85,x+9,T-62),fill=JADE,outline=INK)
        d.line((x-5,T-75,x,T-81,x+5,T-75,x,T-68,x-5,T-75),fill=SNOW,width=2)


def abutment(d,u):
    for v,c in ((21,INK),(16,STEEL),(11,RIM),(6,INK),(3,SNOW),(0,STEEL)):
        d.rounded_rectangle((u-80,T-26+v,u+80,B+8+v),12,fill=c)
    for i in range(-76,76,10):
        d.rectangle((u+i,T-20,u+i+7,T-11),fill=INK)
        d.line((u+i+1,T-17,u+i+6,T-17),fill=RIM,width=2)
    for i in range(-72,73,24):
        d.line((u+i,B+14,u+i,B+20),fill=INK,width=3)


def lift(d,u,t,east):
    # A copper barrel roof follows the octagonal cabin. The sliding
    # door is centred on the real step trigger, not on the foundation.
    trim="#995245" if east else "#356a72"
    tile="#ce824f" if east else "#388885"
    glint="#edaf69" if east else "#61beb3"
    d.rounded_rectangle((u-48,t-29,u+48,t+1),6,fill=INK)
    d.rectangle((u-43,t-64,u+43,t-5),fill=STEEL,outline=INK,width=2)
    for x in (u-40,u-24,u+21,u+37):
        d.rectangle((x-2,t-57,x+2,t-5),fill=RIM,outline=INK)
        d.line((x-1,t-55,x-1,t-7),fill=SNOW)
    for x in (u-36,u-19,u-6,u+7,u+24):
        y=t-51
        d.rectangle((x,y,x+11,y+16),fill=INK)
        d.rectangle((x+1,y+1,x+10,y+13),fill="#57a4bd")
        d.line((x+2,y+10,x+9,y+3),fill="#bbe6df",width=2)
        d.line((x+1,y+3,x+10,y+3),fill=SEAL,width=2)
        d.line((x,y+15,x+11,y+15),fill=SNOW)
    for y in (t-59,t-32,t-10):
        d.rectangle((u-45,y-3,u+45,y+2),fill=RIM,outline=INK)
        d.line((u-44,y-1,u+44,y-1),fill=SNOW)
    for x in (u-36,u+23):
        d.rectangle((x,t-25,x+12,t-15),fill=trim,outline=INK)
        for j in (-21,-18):d.line((x+2,t+j,x+10,t+j),fill=LIGHT)
    for k in range(5):
        i=23+k*6;y=t-87+k*6
        d.polygon([(u-i+7,y-6),(u+i-7,y-6),(u+i,y+2),(u-i,y+2)],fill=trim,outline=INK)
        d.line((u-i+3,y,u+i-4,y),fill=tile,width=3)
        d.line((u-i+5,y-2,u+i-5,y-2),fill=glint)
        for q in (-1,0,1):
            x=u+(i*3//5)*q
            d.line((x-4*q,y-5,x,y),fill=trim,width=3)
            d.line((x-4*q-1,y-6,x-1,y),fill=glint)
    d.rectangle((u-17,t-96,u+17,t-91),fill=RIM,outline=INK)
    for x in (u-8,u+8):d.line((x,t-102,x,t-96),fill=INK,width=2)
    d.line((u-11,t-103,u+11,t-103),fill=INK,width=4)
    d.line((u-10,t-104,u+10,t-104),fill=LIGHT)
    d.rectangle((u-17,t-27,u+17,t+1),fill=SEAL,outline=INK)
    d.line((u-17,t-25,u+17,t-25),fill=SNOW,width=2)


def skyline(pic):
    d=ImageDraw.Draw(pic)
    delta(d)
    bank(pic,False)
    bank(pic,True)
    footings(d)
    far_rail(d)
    d.rectangle((160,T-7,2655,B+24),fill=INK)
    d.rectangle((160,T-5,2655,B+20),fill=STEEL)
    d.line((160,B+17,2655,B+17),fill=RIM,width=2)
    d.line((160,T-10,2655,T-10),fill=SNOW,width=2)
    for u in (240,2576):abutment(d,u)
