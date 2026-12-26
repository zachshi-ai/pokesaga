"""The park oval and its four timing stripes share pixel and step coordinates."""
from math import hypot

import numpy as np
from PIL import ImageDraw, Image

from .tiles import surface,speckle

# Start on the south straight, run clockwise. Stripe direction is the run
# direction; a north/south gate spans the full width of the turn.
LINES=((29,29,-1,0),(16,23,0,-1),(27,18,1,0),(39,23,0,1))


def oval(p):
    # Centres of the semicircles. Keep corner width independent of
    # the direction of the underlying grid line.
    p.track_underlay=p.road.copy()
    for y in range(17,31):
        for x in range(15,41):
            r=hypot(x-max(21.5,min(33.5,x)),y-23.5)
            if 4<=r<=7.15:
                p.road[y,x]="claypath"
    p.data["running_lines"]=LINES
    rows=[]
    for y,line in enumerate(p.road=="claypath"):
        cells=np.flatnonzero(np.diff(np.r_[False,line,False])).reshape(-1,2)
        if len(cells):rows.append([y,*map(int,cells.flatten())])
    p.data["running_track"]=rows
    p.feature(chalk)


def dress(p,im):
    # Blend the rough clay shoulder into the *local* grass or feeder
    # path before putting reeds or flower heads over the edge.
    off=np.arange(16,dtype=np.float32)+.5
    for y in range(16,32):
        for x in range(14,42):
            u=x*16+off
            v=y*16+off
            dist=np.hypot(u-u.clip(22*16,34*16),v[:,None]-24*16)
            if dist.min()>115 or dist.max()<61:continue
            cover=(dist>=65)&(dist<111)
            if p.road[y,x]!="claypath" and not np.any(cover):continue
            if (x,y) in p.hard or (x,y) in p.fences:continue
            key=p.track_underlay[y,x] or p.land[y,x]
            variant=speckle(x,y,p.salt)%8
            clay=surface("claypath",variant)
            under=surface(key,variant) if p.road[y,x]=="claypath" else im.crop((x*16,y*16,x*16+16,y*16+16))
            tile=Image.composite(clay,under,Image.fromarray(cover))
            im.paste(tile,(x*16,y*16))


def chalk(im):
    d=ImageDraw.Draw(im,"RGBA")
    mid=24*16
    left,right=22*16,34*16
    for r in [68,108]:
        for x,start in ((left,90),(right,270)):
            d.arc((x-r,mid-r,x+r,mid+r),start,start+180,(126,71,45,115),3)
            d.arc((x-r,mid-r,x+r,mid+r),start,start+180,(255,237,199,230),2)
        for s in (-1,1):
            a=mid+r*s
            d.line((left,a,right,a),fill="#fae6bd",width=2)
            d.line((left,a+2,right,a+2),fill=(137,77,53,146))
            for j in range(left+4,right-1,16):
                d.line((j,a-s,j,a-s*4),fill="#ffe7be",width=2)
    for i,(x,y,dx,dy) in enumerate(LINES):
        # A white arrow at the exit points into the next bend. The line
        # is slightly shorter than the track at its narrowest point.
        u=x*16+8
        v=y*16+8+(8 if dy else 0)
        def at(a,b):return u+dx*a-dy*b,v+dy*a+dx*b
        dark=("#3e4359","#197f80","#4576a3","#b23e49")[i]
        for j in range(-5,5):
            for z in (-1,0):
                a,b=z*4,j*4
                d.polygon([at(a,b),at(a+4,b),at(a+4,b+4),at(a,b+4)],fill=dark if (z+j)%2 else "#fff9db")
        for a in [16,24]:
            d.line([at(a,-6),at(a+6,0),at(a,6)],fill="#fff5c6",width=3)
