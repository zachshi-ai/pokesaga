"""Render a continuous tide strip from the surf collision grid.

The wet/dry boundary remains within the outside quarter of a walking
cell. Piers cast a short shadow instead of growing a sandy beach.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .tiles import speckle


def ocean(p,im):
    grid=np.where(p.road!="",p.road,p.land)
    sea=grid=="sea"
    if not sea.any():return
    beach=np.isin(grid,["sand","dunes","shell","trail","dust","limestone","shingle"])
    quay=np.isin(grid,["plank","teak","quay","slate","pavers","sandstone","wall","brickwall"])
    def plate(mask):
        return Image.fromarray(mask.astype(np.uint8)*255).resize(im.size,Image.Resampling.NEAREST)
    # A colour change below the surface isn't a second coastline.
    deep=grid=="deep"
    wet=plate(sea|deep)
    depth=np.asarray(plate(deep).filter(ImageFilter.GaussianBlur(16))) if deep.any() else None
    beach_mask=np.asarray(plate(beach))
    water_mask=np.asarray(wet)
    edge=np.asarray(wet.filter(ImageFilter.GaussianBlur(4)))
    shallows=np.asarray(wet.filter(ImageFilter.GaussianBlur(12)))
    sand=np.asarray(plate(beach).filter(ImageFilter.GaussianBlur(7)))
    shade=np.asarray(plate(quay).filter(ImageFilter.GaussianBlur(5)))
    pix=np.array(im)
    # Quantise the wave displacement to single pixels before applying the
    # palette. A quarter-cell mask protects the middle of every landing.
    width,height=im.size
    x=np.arange(width,dtype=np.float32)[None,:]
    offset=p.salt%83
    u=(np.sin((x+offset)/5)*10+np.sin((x-offset)/13)*12)
    for i in range(0,height,96):
        block=slice(i,min(i+96,height))
        if not np.any(water_mask[block]) and not np.any(edge[block]):continue
        y=np.arange(block.start,block.stop,dtype=np.float32)[:,None]
        wave=u+np.sin(y/4)*10+np.sin((x+y)/8)*8+np.sin((x-y)/3)*5
        tide=edge[block]+wave
        surf=shallows[block]+wave*.27
        sea_pixels=water_mask[block]>0
        along=sea_pixels & (sand[block]>4)
        hard=sea_pixels & (shade[block]>20)
        # The old line of foam is straight at every cell edge. Paint the
        # whole border from one mask so the water rounds both kinds of turn.
        buf=pix[block]
        if depth is not None:
            layer=depth[block]
            tone=layer+wave*1.35
            mix=sea_pixels & (layer>3) & (layer<252)
            for cutoff,colour in ((-60,(72,138,202)),(52,(72,131,201)),(108,(72,124,199)),
                                  (164,(72,117,197)),(223,(72,110,193))):
                buf[mix & (tone>cutoff)]=colour
        buf[sea_pixels & (shallows[block]<251)]=[70,142,202]
        buf[sea_pixels & (shallows[block]<255) & (surf<247)]=[70,158,208]
        buf[sea_pixels & (surf<226)]=[77,178,212]
        buf[along & (surf<200)]=[91,201,209]
        buf[along & (tide<223)]=[118,216,209]
        buf[sea_pixels & (tide<171)]=[154,231,223]
        buf[sea_pixels & (tide<146)]=[214,251,231]
        # Leave a bright lip and a broken returning wave on exposed sand.
        beach_pixels=(beach_mask[block]>0) | along
        buf[beach_pixels & (tide>52) & (tide<157)]=[237,208,139]
        buf[beach_pixels & (tide>88) & (tide<159)]=[252,232,162]
        buf[beach_pixels & (tide>112) & (tide<171)]=[255,255,222]
        buf[along & (tide>179) & (tide<195) & (wave<6)]=[193,249,228]
        buf[hard]=[61,138,172]
        buf[hard & (shade[block]>69)]=[53,110,151]
        buf[hard & (shade[block]>100)]=[47,86,128]
    im.paste(Image.fromarray(pix))
    if (grid=="shell").any():strandline(p,im,grid,sea)
    draw=ImageDraw.Draw(im)
    # Shallows have short reflected highlights, in irregular groups.
    for y,x in zip(*sea.nonzero()):
        x,y=int(x),int(y)
        h=speckle(x,y,p.salt)
        a=x*16+3+h%7
        b=y*16+3+(h//32)%10
        if shade[b,a]>25 or shallows[b,a]>=251 or h%7>2:continue
        high="#baf6df" if sand[b,a]>8 else "#88deea"
        draw.line((a-3,b,a,b,a+1,b-1,a+5,b-1),fill=high)
        if h%3==0:draw.line((a,b+2,a+3,b+2),fill=high)


def strandline(p,im,grid,sea):
    """Sandpiper prints follow a wet edge. Low cockles and little tussocks
    sit on the dry shoulder, leaving the walk and pickup cells unmarked."""
    from scipy.ndimage import distance_transform_edt
    gap=distance_transform_edt(~sea)
    turf=np.isin(grid,["lawn","fern","bank","meadow"])
    grove=distance_transform_edt(~turf) if turf.any() else None
    skipped=p.cover|p.hard|p.reserved|p.habitat.keys()|p.accents.keys()
    pen=ImageDraw.Draw(im)
    occupied=set()
    for yy,xx in zip(*(grid=="sand").nonzero()):
        x,y=int(xx),int(yy)
        if (x,y) in skipped or (x,y) in occupied or gap[y,x]<1.3:continue
        h=speckle(x,y,p.salt+101)
        a=x*16+6+h%4;b=y*16+6+(h//32)%5
        if grove is not None and grove[y,x]<2.7 and h%6<2:
            for u,v in [(0,0),(4,1),(-4,-2)]:
                i=a+u;j=b+v
                pen.line((i-2,j+1,i+2,j+1),fill="#d6ad68")
                pen.line((i-2,j-4,i,j,i+2,j-6),fill="#7e9948",width=2)
                pen.line((i,j-2,i,j-6),fill="#aab94b")
                pen.line((i+2,j-3,i+3,j-5),fill="#d7cd5d")
        elif h%11==0 and gap[y,x]<5:
            pen.line((a-3,b+1,a-1,b+2,a+2,b+2,a+3,b),fill="#c18e59")
            pen.polygon([(a-3,b-2),(a-1,b-3),(a+3,b-2),(a+2,b+1),(a-1,b+1)],
                        fill="#e99c75" if h%3 else "#b598ac")
            pen.line((a-3,b-1,a-2,b-3,a+2,b-3,a+3,b-1),fill="#fff6c9")
            pen.line((a,b-2,a,b),fill="#ffdec1")
            pen.point((a-2,b-1),fill="#ffdec1")
            pen.line((a+4,b+4,a+6,b+3),fill="#d29f66")
        elif h%41==0 and gap[y,x]<4:
            down=gap[y,x+1 if x+1<p.w else x]-gap[y,x-1 if x else x]
            across=gap[y-1 if y else y,x]-gap[y+1 if y+1<p.h else y,x]
            dx,dy=(int(np.sign(across)),int(np.sign(down)))
            if not (dx or dy):continue
            for i in range(9):
                u=a+dx*5*i+dy*(2 if i%2 else -2)
                v=b+dy*5*i-dx*(2 if i%2 else -2)
                t=(u//16,v//16)
                if (not p.inside(t) or t in skipped or grid[t[1],t[0]]!="sand"
                        or gap[t[1],t[0]]<=1.2 or gap[t[1],t[0]]>5):break
                occupied.add(t)
                for limb in [-1,0,1]:
                    pen.line((u,v,u+dx*(2-abs(limb))+dy*limb*2,v+dy*(2-abs(limb))-dx*limb*2),fill="#cdab71")
                pen.point((u-dx,v-dy),fill="#fff0ac")
