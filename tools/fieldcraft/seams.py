"""Rock strata for island courts, wet galleries, and volcanic paths."""
from functools import lru_cache
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw
from .tiles import WET,speckle
from .karst import BEDROCK,shingle,block,vein


@lru_cache(None)
def mineral(theme,value,z):
    # One palette, even where a side path runs into a larger chamber.
    tile=shingle(theme,z%39,False)
    pal=BEDROCK[theme]
    target=Image.new("RGB",(16,16),pal[7] if value<0 else "#ffe8b5")
    return Image.blend(tile,target,(-value*.22 if value<0 else value*.076))


def rock_faces(p,im,theme):
    grid=np.where(p.road!="",p.road,p.land)
    wall=grid=="crag"
    wet=np.isin(grid,sorted(WET))
    trail=np.isin(grid,["ash","dirt"])
    if p.id.startswith("crown_") or p.id=="galar_pass_crown_freezington":
        wall|=np.isin(grid,["icewall","bluff"])
        trail|=np.isin(grid,["mist","quartz","dust","claypath"])
    rocks=np.isin(grid,["cave","marl"])|trail
    if theme=="glacier":rocks|=grid=="limestone"
    deep=ndimage.distance_transform_cdt(wall,metric="chessboard")
    pal=BEDROCK[theme]
    dark=Image.new("RGB",(16,16),pal[0])
    pen=ImageDraw.Draw(im)
    for j,i in zip(*wall.nonzero()):
        y=int(j);x=int(i)
        if deep[y,x]>=5:im.paste(dark,(x*16,y*16));continue
        v=speckle(x,y,p.salt)
        front=y+1<p.h and not wall[y+1,x]
        im.paste(block(theme,v%23,front,int(deep[y,x])),(x*16,y*16))
        if front and v%13==4 and not wet[y+1,x]:vein(pen,x,y,theme,2+v%3)
    # The broad, well trodden areas are a few steps lighter. No second
    # run of edging at an artificial meeting point between two paths.
    active=rocks & (p.road!="") & trail
    bias=(active*4.9-(grid=="cave")*1.45-wall*2.5-wet*3.3).astype(np.float32)
    tone=ndimage.gaussian_filter(bias,.87)
    # Quarter-cell samples keep the shoulder round on a diagonal.
    shade=ndimage.zoom(tone,4,order=1,mode="nearest",grid_mode=True)
    yy,xx=np.mgrid[:16,:16]
    for j,i in zip(*rocks.nonzero()):
        x=int(i);y=int(j);z=speckle(x,y,p.salt+53)
        q=shade[y*4:y*4+4,x*4:x*4+4]
        u=x*16;b=y*16
        if y and wall[y-1,x]:q=q.copy();q[0,:]-=1.15
        grain=(((xx//2+x)*337+(yy//2-y)*263+(xx*yy+z//16)*7)%103-51)/218
        mask=np.clip(np.floor(q[yy//4,xx//4]+grain+.5),-4,5).astype(np.int8)
        result=np.empty((16,16,3),dtype=np.uint8)
        for v in range(int(mask.min()),int(mask.max())+1):
            sel=mask==v
            result[sel]=np.asarray(mineral(theme,v,z%39))[sel]
        im.paste(Image.fromarray(result),(u,b))
        if y and wall[y-1,x]:
            pen.line((u,b,u+15,b),fill=pal[2],width=2)
            pen.line((u,b+2,u+3+z%7,b+2,u+11,b+1,u+15,b+1),fill=pal[4])
        if z%10==1 and not active[y,x] and (x,y) not in p.reserved:
            a=u+3+z%5;c=b+5+z%6
            pen.line((a,c,a+3,c-2,a+6,c-1,a+8,c-3),fill=pal[7])
            pen.line((a+4,c-1,a+6,c),fill=pal[6])
        if x and wall[y,x-1]:pen.line((u,b,u,b+15),fill=pal[2])
        if x+1<p.w and wall[y,x+1]:pen.line((u+15,b,u+15,b+15),fill=pal[3])
        if y+1<p.h and wall[y+1,x]:pen.line((u,b+15,u+15,b+15),fill=pal[4])
    soften(p,im,grid,rocks,theme)


def soften(p,im,grid,stone,theme):
    """Interleave plants and scree along a dry edge, never across a wall."""
    from .tiles import surface
    apron=np.isin(grid,["sand","moss","fern","lawn","meadow"])
    if not apron.any():return
    rim=stone&ndimage.binary_dilation(apron) | apron&ndimage.binary_dilation(stone)
    d4=lambda a:ndimage.gaussian_filter(np.repeat(np.repeat(a,4,0),4,1).astype(np.float32),2.05)
    mix=d4(stone)/np.maximum(.001,d4(stone|apron))
    closest=ndimage.distance_transform_edt(~apron,return_distances=False,return_indices=True)
    ry,rx=np.mgrid[:16,:16]
    for j,i in zip(*rim.nonzero()):
        y=int(j);x=int(i)
        a=16*x;b=16*y;v=speckle(x,y,p.salt)
        z=mix[4*y:4*y+4,4*x:4*x+4]
        X=a+rx;Y=b+ry
        s=z[ry//4,rx//4]+.077*np.sin((X+Y*.7)/6)+.04*np.cos((Y*2-X)/6)+(((X//2*73+Y//2*179+X*Y)%53)-26)*.0017
        centre=(rx>=4)&(rx<12)&(ry>=4)&(ry<12)
        s[centre]=int(stone[y,x])
        loc=tuple(closest[:,y,x])
        tile=np.array(im.crop((a,b,a+16,b+16)))
        if stone[y,x]:
            base=np.asarray(surface(grid[loc],v%8))
            tile[s<.5]=base[s<.5]
        else:
            part=np.asarray(mineral(theme,1,v%39))
            tile[s>.5]=part[s>.5]
        boundary=(s>.438)&(s<.526)
        tile[boundary]=(211,173,111) if grid[loc]=="sand" else (148,144,87)
        im.paste(Image.fromarray(tile),(a,b))
