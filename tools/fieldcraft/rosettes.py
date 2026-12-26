"""Pavement inlays on Kalos streets.

Reserve the extent once on the field grid. Cut the stones to a curve
at pixel scale so a one-cell border never breaks up into stray tiles.
Paint only the paving, before arrows, fountains, actors and railings.
"""
from math import tau,cos,sin
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .tiles import BOND,surface,speckle


def court(p,rect,stone="quay",*,band=11,center=0):
    p.plaza("promenade",rect)
    if not hasattr(p,"rosettes"):p.rosettes=[]
    p.rosettes.append((rect,stone,band,center))


def joints(tile,box,stone,band):
    """Radial mortar joints with flush, two-colour corner stones."""
    l,t,r,b=box
    cx,cy=(l+r)/2,(t+b)/2
    a,c=(r-l)/2,(b-t)/2
    edge,mid,light,deep=BOND[stone]
    pen=ImageDraw.Draw(tile)
    for i,tone in enumerate([edge,light,"#f4e6c9"]+[mid]*(band-6)+[deep,light,edge]):
        pen.ellipse((l+i,t+i,r-i,b-i),outline=tone)
    n=max(16,8*round((a+c)*.5*tau/128))
    for i in range(n):
        tx,ty=cos(i*tau/n),sin(i*tau/n)
        def point(s,side=0):
            return round(cx+(a-s)*tx-side*ty),round(cy+(c-s)*ty+side*tx)
        pen.line((point(3),point(band-3)),fill=edge)
        pen.line((point(3,1),point(band-3,1)),fill=light)
        if i%(n//8)==0:
            def diamond(m,tip,tone,line):
                pen.polygon([point(m-tip),point(m,-tip-1),point(m+tip),point(m,tip+1)],
                            fill=tone,outline=line)
            diamond(band//2,band//2+2,"#f6e5ba",edge)
            diamond(band//2,band//2-1,edge,mid)
            pen.point(point(band//2),fill="#ffe6ae")


def collar(tile,box,stone,style):
    """Two straight styles. A stepped brass line at the station, or
    eight slabs laid diagonally around an entrance court."""
    l,t,r,b=box
    cx,cy=(l+r+1)//2,(t+b+1)//2
    a,c=(r-l+1)//2,(b-t+1)//2
    pen=ImageDraw.Draw(tile)
    edge,mid,light,deep=BOND[stone]
    for i,color in enumerate([edge,light,light,mid,mid,mid,mid,deep,light,edge]):
        w=a-i;h=c-i
        if style=="station":
            v=9-i//3
            outline=[(-w,-h+v),(-w+v,-h+v),(-w+v,-h),(w-v,-h),
                     (w-v,-h+v),(w,-h+v),(w,h-v),(w-v,h-v),
                     (w-v,h),(-w+v,h),(-w+v,h-v),(-w,h-v)]
        else:
            q=max(5,round(.57*min(w,h)))
            outline=[(-w,q-h),(q-w,-h),(w-q,-h),(w,q-h),
                     (w,h-q),(w-q,h),(q-w,h),(-w,h-q)]
        pen.line([(cx+x,cy+y) for x,y in outline+[outline[0]]],fill=color,width=2)
    for dx,dy in ((0,-1),(1,0),(0,1),(-1,0)):
        x=cx+dx*(a-5);y=cy+dy*(c-5)
        for k in range(-2,3):
            i=x-dy*k*13;j=y+dx*k*13
            if k==0:
                pen.polygon(((i-7,j),(i,j-7),(i+7,j),(i,j+7)),fill=edge,outline=light)
                pen.line((i-1,j,i+1,j),fill=light,width=3)
            else:
                pen.line((i-2*dx,j-2*dy,i+2*dx,j+2*dy),fill=deep)


def flower(tile,cx,cy,r,stone):
    """A flush wind rose under the two open-air terraces."""
    edge,mid,lit,deep=BOND[stone]
    d=ImageDraw.Draw(tile)
    for i in range(8):
        a=i*tau/8
        def ray(radius,off):
            return round(cx+radius*cos(a)-off*sin(a)),round(cy+radius*sin(a)+off*cos(a))
        n=r-i%2*7
        d.polygon((ray(4,0),ray(n//2,-6),ray(n,0),ray(n//2,6)),fill=mid,outline=edge)
        d.line((ray(6,0),ray(n//2,-4),ray(n-4,0)),fill=lit,width=2)
        d.line((ray(7,0),ray(n-6,0)),fill=deep)
        x,y=ray(n+5,0)
        d.rectangle((x-1,y-1,x+1,y+1),fill=edge)
    d.ellipse((cx-7,cy-7,cx+7,cy+7),fill=lit,outline=edge,width=2)
    d.ellipse((cx-3,cy-3,cx+3,cy+3),fill="#e5ad62",outline="#ab7557")


# A plaza footprint reserves all the streets which meet there. Place
# the smaller central pattern by its landmark, not by the approach road.
PLACES={
    "lumiose":{
        (109,132): (109,130,45,"sun","rose"),
        (90,146):  (90,146,66,"sun","sandstone"),
        (138,139): (138,139,72,"round","rose")},
    "lumiose_central":{
        (37,52): (34,52,57,"round","quay"),
        (83,52): (86,52,57,"round","quay"),
        (60,67): (60,67,88,"octagon","sandstone")},
    "lumiose_north":{
        (27,108): (27,108,69,"octagon","sandstone"),
        (61,65): (61,65,86,"octagon","quay"),
        (88,44): (88,44,69,"octagon","sandstone"),
        (127,45): (127,45,68,"octagon","sandstone"),
        (157,56): (157,56,73,"octagon","quay")},
    "lumiose_north_east":{
        (50,40): (50,40,52,"station","quay"),
        (73,82): (73,82,65,"station","quay"),
        (89,106): (89,106,62,"station","quay"),
        (82,126): (82,126,52,"station","quay"),
        (84,152): (84,152,55,"station","quay")},
    "lumiose_plazas_north":{
        (97,96): (94,96,62,"round","rose"),
        (134,91): (134,91,61,"round","quay"),
        (185,96): (185,94,54,"octagon","rose")},
    "lumiose_plazas_south":{
        (145,25): (145,25,62,"octagon","rose"),
        (101,33): (101,33,80,"octagon","sandstone"),
        (190,54): (190,54,75,"octagon","sandstone")},
    "lumiose_south_west":{
        (22,88): (22,88,65,"round","sandstone"),
        (32,172): (32,172,86,"octagon","sandstone"),
        (68,202): (68,202,61,"round","rose")}
}


def lay(p,pic):
    ground=np.where(p.road!="",p.road,p.land)
    for (x,y,r,b),stone,band,center in p.rosettes:
        key=((x+r)//2,(y+b)//2)
        offset=PLACES.get(p.id[6:],{}).get(key)
        if offset:
            # At two fountains, the fountain is three blocks closer to
            # the water than the centre line of the outer boulevard.
            i,j,radius,style,stone=offset
            pad=radius//16+1
            x,y,r,b=i-pad,j-pad,i+pad,j+pad
            center=0
        else:style="round"
        w,h=(r-x+1)*16,(b-y+1)*16
        slot=(x*16,y*16,(r+1)*16,(b+1)*16)
        tile=pic.crop(slot)
        cx,cy=w//2,h//2
        box=(cx-radius,cy-radius,cx+radius-1,cy+radius-1) if offset else (9,9,w-10,h-10)
        if style in ("octagon","station"):
            collar(tile,box,stone,style)
        else:
            joints(tile,box,stone,band)
            if style=="sun":flower(tile,cx,cy,radius-band-9,stone)
        if center:
            pocket=Image.new("RGB",(w,h))
            for v in range(h//16):
                for u in range(w//16):
                    pocket.paste(surface("pavers",speckle(x+u,y+v,p.salt)%8),(u*16,v*16))
            clip=Image.new("L",tile.size)
            rect=(cx-center,cy-center,cx+center-1,cy+center-1)
            ImageDraw.Draw(clip).ellipse(rect,fill=255)
            tile.paste(pocket,(0,0),clip)
            joints(tile,rect,stone,8)
        allow=np.isin(ground[y:b+1,x:r+1],["promenade","pavers","quay","rose","sandstone"])
        allow&=~p.wet[y:b+1,x:r+1]
        mask=Image.fromarray(allow.astype(np.uint8)*255).resize((w,h),Image.Resampling.NEAREST)
        pic.paste(tile,slot,mask)


def finish(p):
    if hasattr(p,"rosettes"):
        p.custom.insert(0,lambda pic:lay(p,pic))
    if not p.id.startswith("kalos_lumiose") or p.interior:return
    # Continue a sidewalk around a door instead of leaving a single lawn
    # square on an otherwise paved corner. Preserve deliberate planters.
    hard=np.isin(p.road,["pavers","promenade","quay"])
    yard=(p.land=="lawn")&(p.road=="")&p.dry&~p.step
    labels,n=ndimage.label(yard)
    areas=np.bincount(labels.ravel())
    for y,x in zip(*np.nonzero(yard&(areas[labels]<4))):
        if (x,y)in p.accents:continue
        around=np.s_[max(0,y-1):y+2,max(0,x-1):x+2]
        if hard[around].sum()<4:continue
        p.land[y,x]="pavers" if (p.road[around]=="pavers").sum()>=3 else "promenade"
