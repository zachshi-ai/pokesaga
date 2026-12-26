"""Mountain water, living canyon details and timber suspension decks."""

from math import cos,sin,tau
from PIL import Image,ImageDraw

from .plan import cells
from .tiles import WET,speckle
from .springs import frames,PERIOD,SIZES,curtain


def effect(p,frames,x,y,anchor,phase):
    sequence=frames[phase:]+frames[:phase]
    p.data["hoenn_art"].setdefault("prop_cycles",{})[sequence[0]]=sequence
    p.props.append([sequence[0],x,y,anchor])


def waterfall(p,x,y,w=4,h=4,rock="crag"):
    """The splash line sits on the pool, one cell below the blocked fall."""
    p.box(rock,(x-1,y,x+w,y+h-1))
    p.box("water",(x,y-1,x+w-1,y-1),(x,y+h,x+w-1,y+h))
    area=cells(x,y,x+w-1,y+h-1)
    p.hard.update(area)
    p.cover.update(area)
    if (w,h) not in SIZES:
        for i,key in enumerate(frames(w,h)):
            if key not in p.sheets:p.sheets[key]=curtain(w,h,i)
    effect(p,frames(w,h),x,y+h-1,[8,(h+1)*16],speckle(x,y,p.salt)%PERIOD)
    def spray(im):
        d=ImageDraw.Draw(im,"RGBA")
        for side in [0,1]:
            a=(x+w*side)*16
            for n in range(3):
                u=a+(2*side-1)*(n+1)
                d.line((u,y*16,u,(y+h)*16-1),fill=(46,43,80,110-n*30))
        for i in range(9):
            z=(y+h+1)*16+i*2
            a=x*16+speckle(x,y,i)%(16*w)
            d.line((a-5,z,a+3,z),fill=(158,235,255,135-i*10))
    p.feature(spray)


def gulls(phase):
    im=Image.new("RGBA",(116,54))
    d=ImageDraw.Draw(im)
    # Three birds facing upstream at different heights. Their shadows
    # drift far below them over the water. No encounter sprites.
    for i,(x,y) in enumerate(((13,27),(39,14),(87,21))):
        a=tau*(phase+4*i)/12
        x+=round((3+i)*cos(a))
        y+=round((2+i)*sin(a))
        z0=y+19-2*i
        d.ellipse((x+6,z0,x+20,z0+2),fill=(28,63,106,95))
        d.line((x-1,y-2,x-1,y+2),fill="#445275",width=3)
        d.line((x-1,y-2,x-1,y+2),fill="#fffbdf")
        d.point((x-1,y-3),fill="#ffc771")
        for s in (-1,1):
            t=round(4*sin(a*2))
            wing=[(x,y),(x+s*4,y-2-t//2),(x+s*8,y+1-t),(x+s*10,y+1-t//2)]
            d.line(wing,fill="#324c71",width=3)
            d.line([(u,v-1) for u,v in wing[:-1]],fill="#fafffb",width=2)
            d.point((x+s,y+2),fill="#d1f4ef")
    return im


def flock(p,x,y,angle=0):
    urls=[]
    for t in range(PERIOD):
        key=f"res://assets/street_layers/nature/gulls_{t}.png"
        urls.append(key)
        p.sheets[key]=gulls(t)
    effect(p,urls,x,y,[58,54],angle)


def whitewater(p,region):
    """Group foam into eddies on the dark side of the stones."""
    def paint(im):
        l,t,r,b=region
        d=ImageDraw.Draw(im,"RGBA")
        for y in range(t,b+1):
            for x in range(l,r+1):
                k=p.terrain((x,y))
                if k not in WET:continue
                n=speckle(x,y,p.salt)
                near=any(p.terrain(q) not in WET for q in ((x-1,y),(x+1,y),(x,y-1)))
                if near:
                    a=x*16+8
                    v=y*16+5
                    d.arc((a-14,v-14,a+14,v+5),25,154,fill=(56,132,193,120),width=2)
                    if n%3:
                        d.arc((a-13,v-12,a+12,v+4),38,143,fill=(185,242,249,147))
                        d.line((a-5,v+7,a+1,v+7),fill=(153,234,243,160))
                elif n%5==2:
                    a=x*16+n%12
                    v=y*16+(n>>5)%12
                    for i in range(3):
                        d.line((a+i*3,v+i*4,a+8+i*2,v+i*4),fill=(143,226,242,90-i*17))
    p.feature(paint)


def shade_bridge(p,x,y,r):
    def paint(im):
        d=ImageDraw.Draw(im,"RGBA")
        for i in range(x,r+1):
            if p.terrain((i,y+4)) not in WET:continue
            u=i*16
            top=(y+3)*16
            # Receding cast shadow broken by the braces and rope posts.
            d.rectangle((u,top,u+15,top+21),fill=(22,38,79,113))
            d.rectangle((u,top+21,u+15,top+32),fill=(22,38,79,77))
            d.line((u,top+36,u+15,top+36),fill=(22,38,79,88),width=2)
            d.line((u+8,top+34,u+8,top+40),fill=(30,46,80,85),width=3)
    p.feature(paint)
