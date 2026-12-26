"""Kalos falls. The climb starts below the lip and finishes above it.
Only the terraces beside each lane are opaque rock. A standing surfer
always draws over the spray, including the split second after a descent.
"""
from functools import lru_cache
from math import cos,pi,sin
from PIL import Image,ImageDraw
from .tiles import speckle
from .bungalows import FOLDER,uri

SIZES=[(4,4),(5,5),(6,7)]
PERIOD=12


def curtain(width,drop,t):
    w=width*16
    crest,foot=16,16*(1+drop)
    im=Image.new("RGBA",(w,foot+16))
    d=ImageDraw.Draw(im)
    sea=("#3576a7","#428fbc","#56aacc","#69bdde","#86d7e4","#a1eaf3","#cff7fa","#fbfff9")
    # Split the curtain into several currents. Bright ridges appear
    # under the crest and in the last quarter, over the plunge pool.
    for x in range(0,w,2):
        n=speckle(x//2,width,drop)
        lane=speckle(x//8,width,1)
        dark=min(x//3,(w-1-x)//3)
        tone=min(2+lane%2,dark)+(n%5==0)
        d.line((x,crest-4,x,foot+3),fill=sea[tone],width=2)
        d.line((x,crest-3,x,crest+8+n%9),fill=sea[min(5,tone+1)],width=2)
        d.line((x,foot-15-n%10,x,foot-1),fill=sea[min(4,tone+1)],width=2)
        for j in range(3):
            # Fine filaments fall faster towards the bottom. Offsets
            # use periodic time so that the final frame flows into zero.
            period=PERIOD if lane%4 else PERIOD//2
            q=(t/period+(lane%12)/12+j/3+(n%9)*.009)%1.
            y=crest+int((foot-crest)*(.42*q+.58*q*q))
            if n%6==2:continue
            k=min(foot-2,y+int((3+n%7)*(.7+q)))
            d.line((x,y,x,k),fill=sea[min(5,tone+2)],width=2)
            if n%3==1:d.line((x,y,x,min(y+2,k)),fill=sea[6])
    for i in range(-2,w+4,6):
        n=speckle(i,width,17)
        wave=t*(pi/6)+n%9
        y=crest-2+int(1.8*sin(wave))
        d.ellipse((i-4,y-3,i+5,y+2),fill=sea[5])
        d.arc((i-4,y-3,i+5,y+3),177,350,fill=sea[7],width=2)
        if n%3==1:d.line((i+2,y+1,i+2,y+6),fill=sea[6],width=2)
        if n%2:
            y=crest-10+(n+t)%6
            d.line((i,y,i+5,y),fill=sea[5])
        # Near foam and the lower two ripples move in opposite phase.
        v=foot-1+int(2.3*cos(wave))
        d.ellipse((i-7,v-4,i+7,v+7),fill=sea[4])
        d.ellipse((i-5,v-6,i+5,v+4),fill=sea[6])
        d.arc((i-4,v-6,i+6,v+6),165,340,fill=sea[7],width=2)
        d.line((i-4,v+3,i+2,v+3),fill=sea[5])
        if n%4!=1:
            q=((n+t)%6)/6
            u=i+int((1 if n%2 else -1)*q*4)
            z=v-4-int(7*sin(pi*q))
            d.line((u,z,u+1,z+1),fill=sea[7],width=2)
        z=foot+6+(n+t)%8
        if n%3!=1:d.line((i-3,z,i+4,z),fill=sea[6-(z>foot+11)])
    return im


@lru_cache(None)
def frames(w,h):
    return [uri(f"rapids_{w}x{h}_{j}")for j in range(PERIOD)]


def create():
    for w,h in SIZES:
        for i,file in enumerate(frames(w,h)):
            curtain(w,h,i).save(FOLDER/file.split("/")[-1],optimize=True)
    for i in range(6):flame(i).save(FOLDER/("beacon_%d.png"%i),optimize=True)


def cycle(p,paths,x,y,anchor,phase):
    cf=paths[phase:]+paths[:phase]
    p.art.setdefault("prop_cycles",{})[cf[0]]=cf
    row=[cf[0],x,y,anchor]
    p.props.append(row)
    p.additions.append(row)


def cascade(p,x,y,r,b):
    w,h=r-x+1,b-y+1
    assert (w,h) in SIZES
    cycle(p,frames(w,h),x,y-2,[8,0],p.salt%PERIOD)
    def shadow(pic):
        d=ImageDraw.Draw(pic)
        for j,sign in ((x*16-1,-1),((r+1)*16,1)):
            for a in range(y*16,(b+1)*16):
                depth=2+speckle(a//4,j,w)%3
                d.line((j,a,j+sign*depth,a),fill="#2d5267")
                d.point((j+sign*(depth+1),a),fill="#58798a")
    p.depth.append(shadow)


def flame(phase):
    im=Image.new("RGBA",(18,25))
    d=ImageDraw.Draw(im)
    u,v=9,23
    lean=(0,1,2,1,-1,-2)[phase]
    a,b=phase%3,(phase+2)%3
    d.polygon([(u-9,v-7),(u+8,v-7),(u+5,v),(u-5,v)],fill="#c5864b",outline="#564454")
    d.polygon([(u-7,v-7),(u-6+a,v-16-a),(u-2,v-13),(u+lean,v-22+b),
               (u+6-a,v-16+b),(u+6,v-7)],fill="#e75545",outline="#8d3e3d")
    d.polygon([(u-4,v-7),(u-3,v-13+a),(u,v-11),(u+lean,v-16-a),(u+4,v-7)],fill="#ffb44c")
    d.line((u-1,v-7,u+1,v-10-b),fill="#fff89f",width=2)
    if phase%3<2:d.point((u-4+phase,v-21+phase%3),fill="#ffc153")
    return im


def brazier(p,x,y):
    cycle(p,[uri(f"beacon_{i}")for i in range(6)],x,y-2,[9,8],speckle(x,y,p.salt)%6)
