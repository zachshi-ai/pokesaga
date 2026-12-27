"""A continuous five-way plaza around a tiered municipal fountain."""
from math import pi, sin, cos
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from scipy import ndimage

from .tiles import speckle,surface
from .canopies import token, THEMES
from .quays import distant
from .windbreaks import scatter
from .sidewalks import blossom

DARK="#494759"
BRASS="#cc9761"
IVORY="#f6e8be"
STONE="#b8b2a4"
SHADE="#737280"
SEA="#33839b"
FOAM="#deffef"
ORIGIN=(336,199)


def radial(i,r,t=24):
    return (round(ORIGIN[0]+r*sin(2*pi*i/t)),round(ORIGIN[1]-r*cos(2*pi*i/t)))


def rosette(d):
    for r,c in ((132,DARK),(130,BRASS),(128,IVORY),(125,SHADE),(122,STONE),
                (114,"#848395"),(111,"#dfd6b9"),(91,"#a99580"),(87,IVORY),(85,"#84889a")):
        x,y=ORIGIN
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    for i in range(48):
        d.line([radial(i/2,113),radial(i/2,122)],fill="#817c7d")
    for i in range(24):
        # Alternate shallow and tall rays. Keep the lights flush with the paving.
        a=radial(i-.51,88);b=radial(i+.51,88)
        c=radial(i,111 if i%2 else 106);z=radial(i,70)
        d.polygon([a,c,b,z],fill="#c3b5a2" if i%2 else "#d5c8a9",outline=SHADE)
        d.line([a,c],fill=IVORY,width=2)
        d.line([a,z],fill="#9e9594")
        d.line([radial(i-.5,87),radial(i-.5,63)],fill="#b0aeb0")
        if i%2==0:
            u,v=radial(i,117)
            for r,ink in ((6,SHADE),(5,DARK),(4,BRASS),(3,IVORY),(2,"#fff9dc")):
                d.ellipse((u-r,v-r,u+r,v+r),fill=ink)
    for r,c in ((76,"#646676"),(74,IVORY),(71,SHADE),(68,"#586177")):
        d.polygon([radial(i+1,r) for i in range(0,24,2)],fill=c)
    for i in range(0,24,2):
        d.line([radial(i+1,67),radial(i+1,73)],fill=SHADE)


def fountain(d):
    x,y=ORIGIN
    def basin(w,h,z):
        def bowl(r,b,v,t):
            d.ellipse((x-r,y-b-z+v,x+r,y+b-z+v),fill=t)
        for v,k in ((7,DARK),(5,"#95755f"),(2,"#bd9362"),(0,DARK),(-1,IVORY)):
            bowl(w,h,v,k)
        for t,c in ((3,BRASS),(5,DARK),(7,SEA),(11,"#4bafbf"),(15,"#69cfd1")):
            bowl(w-t,h-t,-1,c)
        for q in (-66,42,155,221):
            d.arc((x-w+10,y-h-z+8,x+w-10,y+h-z-11),q,q+42,fill="#b8ece1",width=2)
    basin(60,53,3)
    for i in range(0,24,3):
        a,b=radial(i,41)
        # Jet curves cross the narrow gold lip and land inside the water.
        curve=[(round(x+(a-x)*j/21),round(y-25+(b-y+16)*j/21-16*sin(j*pi/21))) for j in range(22)]
        for w,c in ((4,"#5cacc8"),(2,FOAM)):d.line(curve,fill=c,width=w)
        for j in range(3):
            u,v=curve[-1]
            d.arc((u-7+j,v-4+j,u+7-j,v+4-j),-15,181,fill=FOAM)
    for half,c in ((10,DARK),(8,"#75a8b0"),(4,"#cde2de")):
        d.rectangle((x-half,y-30,x+half,y+1),fill=c)
    basin(28,19,24)
    for i in range(6):
        a=x+(i-3)*6
        d.arc((a-3,y-35,a+7,y-20),41,128,fill="#bfffee",width=2)
    d.ellipse((x-6,y-32,x+6,y-22),fill=BRASS,outline=DARK)
    for s in (-1,1):
        for w,t in ((4,"#579ebf"),(2,FOAM)):
            d.line((x,y-28,x,y-46,x+s*5,y-52,x+s*12,y-51,x+s*15,y-43),width=w,fill=t)
        d.ellipse((x+s*15-1,y-41,x+s*15+1,y-39),fill=FOAM)
        d.point((x+s*8,y-38),fill=FOAM)
    for h in (54,58,62):d.line((x,y-h,x,y-h+2),fill=FOAM,width=2)


def badge(d,x,y,n):
    _,_,_,ground,deep,light=THEMES[n]
    for i,c in ((16,DARK),(15,BRASS),(14,IVORY),(13,ground),(11,deep)):
        d.ellipse((x-i,y-i,x+i,y+i),fill=c)
    token(d,x,y,n,8)
    for q in (-1,1):
        d.point((x+q*13,y),fill=light)


def paving(pic):
    d=ImageDraw.Draw(pic)
    # Footways splay out gradually. Each branch carries the same emblem
    # that is visible above the corresponding gate on the opposite map.
    for n,route,end in (
        (31,[(234,266),(185,344),(181,380),(160,431),(152,512)],(171,405)),
        (35,[(277,292),(261,351),(267,410),(263,477),(264,565)],(266,430)),
        (33,[(397,293),(428,343),(414,403),(418,444),(468,538)],(422,452)),
        (34,[(432,269),(521,327),(542,382),(552,430),(604,452),(664,457),(664,485)],(604,452)),
        (32,[(313,88),(313,38),(296,11)],(313,36))):
        _,_,_,dark,body,light=THEMES[n]
        for w,c in ((9,SHADE),(7,IVORY),(5,body),(1,light)):
            d.line(route,fill=c,width=w,joint="curve")
        for x,y in route[1:-1]:
            d.polygon([(x,y-4),(x+4,y),(x,y+4),(x-4,y)],fill=light,outline=dark)
        badge(d,*end,n)
    rosette(d)
    fountain(d)


def lawn(pic,spots,n):
    # Only round the outside of the verge. Every playable tile retains
    # its centre and no planter becomes a new collision or a way through.
    if not spots:return
    mask=Image.new("L",pic.size)
    md=ImageDraw.Draw(mask)
    for x,y in spots:
        u,v=16*x,16*y
        md.rectangle((u,v,u+15,v+15),fill=255)
    inside=mask.filter(ImageFilter.GaussianBlur(5)).point(lambda x:255 if x>=118 else 0)
    for radius,c in ((7,"#748484"),(5,"#e8deb4"),(3,"#afbc9c")):
        pic.paste(c,(0,0,*pic.size),inside.filter(ImageFilter.MaxFilter(radius)))
    d=ImageDraw.Draw(pic)
    for x,y in sorted(spots):
        u,v=16*x,16*y
        k=speckle(x,y,n)
        patch=surface("meadow",k%6)
        pic.paste(patch,(u,v),inside.crop((u,v,u+16,v+16)))
        if k%7<4:
            cx=u+4+(k%8);cy=v+6+(k//47)%6
            for tx,ty in ((-2,-3),(0,0),(2,-3)):
                d.line((cx+tx,cy+ty,cx,cy+1),fill="#68a464")
                d.point((cx+tx,cy+ty),fill="#b3d486")
    return inside


def park(p,pic):
    bank=p.fixed.copy()
    for x,y in p.support:bank[y,x]=False
    yy,xx=np.indices(bank.shape)
    bank&=((xx-20.5)**2+(yy-12)**2>65)
    road=~bank
    # Define the open verges before drawing the denser canopy.
    dist=ndimage.distance_transform_edt(bank)
    edge=bank & (dist<2.25)
    for y,x in zip(*bank.nonzero()):
        x=int(x);y=int(y)
        pic.paste(surface("fern",speckle(x,y,37)%8),(16*x,16*y))
    grove=bank & (dist>=1.8)
    # Only short specimens on the corner, leaving sight of the exits.
    scatter(p,pic,grove)
    d=ImageDraw.Draw(pic)
    for y,x in zip(*edge.nonzero()):
        x=int(x);y=int(y)
        u=x*16;v=y*16
        seed=speckle(x,y,123)
        if dist[y,x]>1.7:continue
        for i in (0,1,2):
            a=u+3+i*5
            b=v+5+(seed//(11+i))%7
            d.ellipse((a-4,b-4,a+4,b+4),fill="#4d8653",outline="#386347")
            d.arc((a-3,b-3,a+3,b+2),193,300,fill="#9bc85a",width=2)
            if seed%4==0:blossom(d,a,b,1 if y<22 else (x//3)%5)
        for dx,dy in ((0,-1),(0,1),(-1,0),(1,0)):
            a,b=x+dx,y+dy
            if p.inside((a,b)) and road[b,a]:
                i,j=u+15*(dx==1),v+15*(dy==1)
                for q,c in ((0,"#516363"),(1,"#f3e6b8"),(2,"#ace076")):
                    k,h=i-dx*q,j-dy*q
                    d.line((k,h,k+abs(dy)*15,h+abs(dx)*15),fill=c)
    # Apartments facing the park have a horizontal base and a planted
    # strip below. None of their doors imply a false address.
    for x,y,key in [(0,11,"red"),(9,4,"teal"),(33,4,"red"),(41,12,"sand"),(2,41,"ice"),
                    (12,43,"grey"),(21,38,"indigo"),(32,42,"teal"),(41,41,"grey")]:
        w,h=(78,109) if y<=12 else (90,114) if x==21 else (105,114)
        l=x*16-w//2;v=y*16
        d.rectangle((l-3,v-3,l+w+4,v+10),fill="#5a6772",outline="#45515a")
        d.rectangle((l-3,v+7,l+w+4,v+10),fill="#b4b6ae")
        pic.alpha_composite(distant(w,h,key),(l,v-h))
        for k in range(l+7,l+w-4,19):
            d.rectangle((k-6,v+4,k+6,v+9),fill="#a9614f",outline=DARK)
            for j in (-4,0,4):blossom(d,k+j,v+2,4 if key in ("red","sand") else 1)
    paving(pic)


def avenue(pic,p,n):
    """Set the tree islands into the sidewalk, preserving the cut-through
    on both sides of a crossing. Keep the actors' feet on bare paving."""
    if n not in (31,34):return
    occupied={tuple(a["at"]) for a in [*p.npcs,*p.data.get("unova_cast",[])] if len(a.get("at",[]))==2}
    grass={(x,y) for y in range(18,62) for x in range(8,24)
           if p.land[y,x]=="lawn" and (x,y) not in occupied and p.dry[y,x]
           and not p.road[y,x]}
    for x,y in occupied:
        if (x,y) in p.ports or not p.inside((x,y)) or p.land[y,x]!="lawn":continue
        group={(x,y)}
        if all((x+dx,y+dy) in grass for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
            group.add((x+(1 if x<16 else -1),y))
        grass-=group
        for i,j in group:pic.paste(surface("pavers",speckle(i,j,n)%6),(i*16,j*16))
    lawn(pic,grass,n)
    d=ImageDraw.Draw(pic)
    for x,y in sorted(soil for soil in grass if soil in p.accents):
        k=speckle(x,y,n)
        for a,b in ((5,6),(10,10),(6,12))[:2+k%2]:
            blossom(d,x*16+a,y*16+b,(x//10+y//9+n+int(a==10))%5)
