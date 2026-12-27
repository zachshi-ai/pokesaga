"""Worn ground follows the actual surveyed bends, under steps and tracks.
Floor markings are clipped back to dry ground. A turning, doorway, current,
push area, ledge or puzzle is never constructed from a painted line.
"""
from math import sin,cos,pi
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .tiles import speckle


def hue(s):
    return np.frombuffer(bytes.fromhex(s.removeprefix("#")),np.uint8).astype("int16")


def field(grid,w,h):
    return np.asarray(Image.fromarray(grid.astype("float32")).resize((w,h),Image.Resampling.BILINEAR))


def tracks(p):
    """An unbroken tread on straight stretches, easing into its bends.
    A narrower footpath branches away from the haulage route."""
    sheet=Image.new("L",(p.w*4,p.h*4))
    for index,line in reversed(list(enumerate(getattr(p,"treads",())))):
        if len(line)<2:continue
        xy=[(x*4+2,y*4+2) for x,y in line]
        radius=4 if index==0 else 3
        d=ImageDraw.Draw(sheet)
        depth=237 if not index else 189
        d.line(xy,fill=depth,width=radius*2+1,joint="curve")
        for u,v in xy:d.ellipse((u-radius,v-radius,u+radius,v+radius),fill=depth)
    return np.array(sheet)


def gallery(im,p,theme):
    from .karst import BEDROCK
    base=BEDROCK[theme]
    ground=p.substrate_floor & ~p.wet
    if not ground.any():return
    # Keep texture outside the wall entirely. Within the chamber,
    # ledges shade the foot of the wall. A broad centre catches light.
    a=np.array(im)
    yy,xx=np.nonzero(ground)
    l=max(0,int(xx.min())-1)
    r=min(p.w,int(xx.max())+2)
    t=max(0,int(yy.min())-1)
    b=min(p.h,int(yy.max())+2)
    w,h=(r-l)*16,(b-t)*16
    zone=np.s_[t:b,l:r]
    view=a[t*16:b*16,l*16:r*16,:3]
    dy,dx=np.nonzero(np.repeat(np.repeat(ground[zone],16,0),16,1))
    depth=field(ndimage.distance_transform_edt(ground)[zone],w,h)[dy,dx]
    wear=ndimage.gaussian_filter(tracks(p).astype("float32"),1.38)
    wear=field(wear[t*4:b*4,l*4:r*4],w,h)[dy,dx]
    x=dx.astype("float32")+l*16
    y=dy.astype("float32")+t*16
    # Short connected horizontal strata, not per-cell colour changes.
    k=p.salt%145
    curl=np.sin(x*.023+y*.018+k)+.64*np.sin(x*.078-y*.061+k)
    fleck=np.sin(x*.42+y*.11)*np.cos(y*.39-x*.14)
    relief=depth+.16*curl+.04*fleck
    shade=np.digitize(relief,[.6,.84,1.12,1.56,2.05,2.62])
    ink=np.asarray([-28,-23,-18,-12,-7,-3,0])[shade]
    # A pale sand and rock mix where the explorers pass most often.
    # A faint outline of compacted material wraps the worn part only.
    stride=wear+21*curl+17*fleck
    walk=wear>28
    band=np.digitize(stride,[65,86,111,149,194,228])
    burnish=np.array([-1,-6,5,11,17,21,25])[band]*walk
    seam=np.sin(y*.067+x*.025+curl)+.27*np.sin(x*.09-y*.042)
    ink=ink+np.where((~walk)&(seam>1.07),-7,0)+np.where((~walk)&(seam<-.98),5,0)
    bias=np.array([.72,1.,1.13] if theme in ("sea","glacier") else [1.,.93,.70])
    view[dy,dx]=np.clip(view[dy,dx].astype("int16")+ink[:,None]+np.rint(burnish[:,None]*bias),0,255)
    im.paste(Image.fromarray(a))
    d=ImageDraw.Draw(im)
    away=ground&~p.encounters
    # Naturally cut galleries don't have the structural posts of built rooms.
    for x,y in p.reserved|getattr(p,"support",set())|p.cover:
        if p.inside((x,y)):away[y,x]=False
    room=ndimage.distance_transform_edt(away)
    material=tracks(p)[2::4,2::4]
    for j,i in zip(*np.nonzero(away)):
        i,j=int(i),int(j)
        n=speckle(i,j,p.salt)
        u=i*16+8;v=j*16+8
        if material[j,i] and n%12==2 and theme not in ("sea","glacier"):
            # Paired worn boot indentations point along the gallery.
            vertical=material[min(p.h-1,j+1),i] and material[max(0,j-1),i]
            for tx,ty in ((-4,-1),(2,3)):
                x,y=(u+tx,v+ty) if vertical else (u+ty,v+tx)
                for size,col in [(0,base[7]),(1,base[6])]:
                    d.line((x,y+size,x+(1 if vertical else 3),y+size+(3 if vertical else 1)),fill=col,width=2)
        elif not material[j,i] and n%19<2 and room[j,i]>=2:
            stones(d,u,v,n,base)
    if p.id in ("kalos_chamber_emptiness","kalos_unknown_dungeon"):
        hollow(im,p,ground)


def stones(d,u,v,seed,base):
    """Two or three flat chips, much smaller than a mineable boulder."""
    for k in range(2+seed%3):
        n=speckle(u,v,k+seed)
        x=u-10+n%20
        y=v-6+n//20%12
        w=2+n//200%4
        d.polygon([(x-w,y+1),(x-w+1,y-1),(x+1,y-2),(x+w,y),(x+w-2,y+2)],
                  fill=base[7],outline=base[4])
        d.line((x-w+1,y-1,x+1,y-2,x+w-2,y-1),fill=base[5])
        d.line((x-w+1,y-2,x+1,y-3),fill=base[8] if k==0 and n%7==0 else base[6])


def hollow(im,p,dry):
    """Faint concentric mineral bands around the two solitary encounters."""
    pink=p.id=="kalos_chamber_emptiness"
    x,y=(17,15) if pink else (16,15)
    a=x*16+8;b=y*16+8
    buf=Image.new("RGBA",im.size)
    d=ImageDraw.Draw(buf)
    warm="#bdaacf" if pink else "#9cd1ce"
    color=tuple(hue(warm).tolist())
    d.ellipse((a-83,b-64,a+83,b+64),fill=(62,57,89,50))
    d.ellipse((a-69,b-49,a+69,b+49),fill=(*color,74))
    d.ellipse((a-59,b-43,a+59,b+43),fill=(93,81,101,48))
    for i in range(15):
        n=speckle(i,8,p.salt)
        rx=68+n%33;ry=rx*3//4
        for off,c in ((2,(62,55,79,185)),(0,(*color,186))):
            d.arc((a-rx,b-ry+off,a+rx,b+ry+off),24*i,24*i+13+n%17,fill=c,width=2)
        if i%2:
            angle=2*pi*i/15
            u=a+int(cos(angle)*rx);v=b+int(sin(angle)*ry)
            d.polygon([(u-4,v),(u,v-7),(u+4,v),(u,v+5)],fill=(*color,210),outline=(67,56,91,179))
            d.line((u-2,v,u,v-5),fill=(230,235,244,200))
    alpha=np.asarray(buf.getchannel("A"))*np.repeat(np.repeat(dry,16,0),16,1)
    buf.putalpha(Image.fromarray(alpha))
    im.alpha_composite(buf)
