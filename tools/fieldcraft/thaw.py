"""Last patches of snow on the moor and the two quest garden beds."""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .tiles import speckle,surface


def snowline(p,im):
    # Only phases of the same walkable surface participate. In particular
    # this is never applied to cliff tops, deep water, steps or paving.
    grid=np.where(p.road!="",p.road,p.land)
    green=np.isin(grid,("meadow","fern","moss","garden","lawn","heath","pasture"))
    if p.id in ("galar_8","galar_9"):
        green|=np.isin(grid,("marl","sand","dunes"))
    snow=np.isin(grid,("snow","drift","ice"))
    if not snow.any() or not green.any():return
    outer=green & ndimage.maximum_filter(snow,3)
    inner=snow & ndimage.maximum_filter(green,3)
    def levels(mask):
        return ndimage.gaussian_filter(mask.astype(np.float32).repeat(4,0).repeat(4,1),2.55)
    mask=levels(snow)/np.maximum(.001,levels(snow|green))
    turf=ndimage.distance_transform_edt(~green,return_distances=False,return_indices=True)
    base=ndimage.distance_transform_edt(~snow,return_distances=False,return_indices=True)
    ry,rx=np.mgrid[:16,:16]
    for j,i in zip(*(outer|inner).nonzero()):
        y=int(j);x=int(i)
        a=x*16+rx;b=y*16+ry
        s=ndimage.map_coordinates(mask,[(b-1.5)/4.,(a-1.5)/4.],order=1,mode="nearest")
        s+=.133*np.sin((a+2*b)/11.)+.044*np.sin((a-3*b)/6.)+(((a//2*13+b*11+a*b//3)%31)-15)*.004
        # Keep the centre material, even at the tip of a spur.
        centre=(rx>=5)&(rx<=10)&(ry>=5)&(ry<=10)
        s[centre]=float(snow[y,x])
        seed=speckle(x,y,p.salt)%8
        grass=np.array(surface(grid[tuple(turf[:,y,x])],seed))
        ice=np.array(surface(grid[tuple(base[:,y,x])],seed))
        grass[s>=.505]=ice[s>=.505]
        grass[(s>=.461)&(s<.505)]=[139,175,160]
        grass[(s>=.505)&(s<.544)]=[241,248,248]
        im.paste(Image.fromarray(grass),(x*16,y*16))


def snowshoe(p,im):
    """Use a darker wind-packed bank around a pale, travelled route."""
    road=p.road=="snowpath"
    if not road.any() or p.indoor:return
    if p.id=="galar_pass_crown_freezington":frostline(p,im)
    d=ImageDraw.Draw(im,"RGBA")
    core=ndimage.gaussian_filter(road.astype(np.float32).repeat(4,0).repeat(4,1),2.6)
    ry,rx=np.mgrid[:16,:16]
    for j,i in zip(*road.nonzero()):
        x=int(i);y=int(j)
        u=x*16;v=y*16
        z=speckle(x,y,p.salt)
        tile=np.array(im.crop((u,v,u+16,v+16)),np.int16)
        field=core[4*y:4*y+4,4*x:4*x+4]
        value=field[ry//4,rx//4]+.027*np.sin((u+rx-v-ry)/5.)
        grain=(((ry//2+z)*31+rx*29+rx*ry)%41-20)//9
        shade=np.clip((value-.55)*9.,0,3.5).astype(np.int16)
        tint=(shade-2)[:,:,None]*[6,5,4]+grain[:,:,None]+[-5,-2,0]
        tile+=tint.astype(np.int16)
        im.paste(Image.fromarray(np.clip(tile,0,255).astype(np.uint8)),(u,v))
        if z%7 or (x,y) in p.reserved or (x,y) in p.cover:continue
        a=u+z//217%7+2;b=v+z//23%10+3
        d.line((a,b,a+4,b,a+6,b-2),fill=(95,132,155,96))
        d.line((a+2,b+1,a+5,b+1),fill=(249,253,255,180))


def frostline(p,im):
    # A tongue of wind-packed snow in the tunnel. Sample each surface on
    # its own side of the crossing, preserving the glow of the ceiling.
    a=np.array(im)
    y,x=np.mgrid[:a.shape[0],:a.shape[1]]
    k=np.where(p.road!="",p.road,p.land).repeat(16,0).repeat(16,1)
    near=(x>=18*16)&(x<24*16)&(y>=10*16)&(y<13*16)&np.isin(k,["quartz","snowpath"])
    if not near.any():return
    waves=(x-21*16)+9*np.sin(y/6)+3*np.sin(y/3)
    mask=np.clip(np.floor((waves+24)/8.),0,6)[:,:,None]/6
    lo=a[y,np.minimum(x,19*16+x%16)]
    hi=a[y,np.maximum(x,22*16+x%16)]
    a[near]=((1-mask)*lo+mask*hi)[near].astype(np.uint8)
    im.paste(Image.fromarray(a),(0,0))


def field(p,l,t,r,b,frozen):
    # The brown square used by the story is open ground, not a planter
    # object. Sticks, clods, furrows and straw are part of the ground.
    def paint(im):
        d=ImageDraw.Draw(im)
        x0=l*16;y0=t*16;x1=r*16+15;y1=b*16+15
        edge="#88aabf" if frozen else "#64714d"
        lip="#f4fbfa" if frozen else "#b9c273"
        d.rounded_rectangle((x0-2,y0-2,x1+2,y1+2),6,"#775645",edge,2)
        d.rounded_rectangle((x0+1,y0+1,x1-1,y1-1),4,"#594338","#bb9060")
        for y in range(y0+4,y1-4,8):
            d.rounded_rectangle((x0+3,y,x1-3,y+5),3,"#906448")
            d.line((x0+5,y,x1-5,y),"#d89e63")
            d.line((x0+4,y+1,x1-4,y+1),"#bd8052")
            for x in range(x0+8,x1-6,10):
                i=speckle(x,y,1)
                d.line((x-1,y+2,x+2,y+3),"#654233")
                d.point((x+3,y+1+i%3),"#e5ae77")
                if i%4==2:d.line((x-2,y+3,x-4,y+2),"#dcc182")
        # Bare furrows with windblown straw and grass tufts around the
        # edge. No sprouts on the plot until the sowing event.
        for x,y in ((x0+4,y0+4),(x1-5,y1-5),(x1-3,y0+10),(x0+7,y1-4)):
            for dx,dy in ((-3,-4),(2,-7),(5,-4)):
                d.line((x,y,x+dx,y+dy),fill="#465442",width=2)
                d.line((x,y-1,x+dx,y+dy-1),fill="#c9cc75")
        for a in (x0+1,x1-1):
            for c in (y0+1,y1-1):
                d.rectangle((a-2,c-4,a+2,c+1),"#85523a","#593d35")
                d.line((a-2,c-4,a+2,c-4),lip,2)
        d.line((x0+1,y0-2,x0+10,y0-2,x0+11,y0-1),lip,2)
        d.line((x1-14,y1+1,x1-8,y1+1),lip,2)
    p.feature(paint)
