"""Silk, stone and suspended treetop walks in Kalos."""
import numpy as np
from PIL import Image
from scipy import ndimage
from .tiles import speckle


def weave(p,pic,walk):
    # The full width remains traversable. Two sets of crossing threads
    # darken towards the edge, with a pale strand marking the centre.
    mask=walk.repeat(16,0).repeat(16,1)
    dist=ndimage.distance_transform_edt(mask)
    y,x=np.mgrid[:mask.shape[0],:mask.shape[1]]
    fiber=(x+y)%13
    cross=(x-y)%13
    data=np.array(pic)
    for sub,c in [
        (dist>=1,(51,93,98)),(dist>=2,(69,120,130)),(dist>=4,(82,144,149)),
        ((fiber==1)|(cross==1),(66,113,131)),((fiber==0)|(cross==0),(150,209,193)),
        ((fiber==0)&(cross<3),(246,254,219)),((dist>1)&(dist<=3),(201,232,205))]:
        data[sub&mask]=c
    pic.paste(Image.fromarray(data))


def face(p,pic,d,decks):
    """Horizontal strata overlap below each shelf. The dark foot of a
    cliff tapers as it descends. Climbing holds are painted last."""
    w,h=pic.size
    for y in range(0,h,10):
        for x in range(0,w,7):
            k=speckle(x,y,p.salt)
            if k%9>1:continue
            a=x+k//4%7;b=y+k//17%10
            d.line((a,b,a+3,b-1,a+8,b),("#49313c","#412f3a")[k%2],width=2)
    from .minerals import cliff
    for x,y,r,b in sorted(decks,key=lambda rect:rect[3]):
        l=x*16;a=(r+1)*16;v=(b+1)*16
        d.rectangle((l,v,a-1,v+28),"#513744")
        for j in range(6,-1,-1):
            t=v+12*j
            u=l+(max(0,j-3))*4
            end=a-(max(0,j-4))*5
            pal=["#42303d","#583844","#75484a","#966052","#b87b5e"] if j<3 else (
                ["#3a2d3c","#47323e","#60404a","#74484c","#89595a"] if j<5 else
                ["#382839","#3b2d3c","#47323f","#4d3643","#5e414a"])
            while u<end-4:
                k=speckle(u,t,p.salt)
                size=min(end-u,15+k%23)
                cliff(d,u,t+16+k//9%5,size,18+k//13%7,pal,k%2)
                u+=size-1
        d.rectangle((l,v,a-1,v+11),"#49303d")


def canopy(p,pic):
    from .groves import foliage
    parts=[]
    for spec in ("cedar","beech","alder","linden"):
        leaf=foliage(spec)
        base=Image.new("RGB",leaf.size,"#153a36")
        parts.append((Image.blend(leaf.convert("RGB"),base,.55),leaf))
    for y in range(-33,p.h*16,26):
        for x in range(-18,p.w*16,28):
            k=speckle(x,y,p.salt)
            tile,alpha=parts[(x//87+y//78+k%2)%4]
            pic.paste(tile,(x+k%7+y//26%2*11-6,y+k//7%8),alpha)


def ropes(p,d,walk,branch):
    for j,i in zip(*np.nonzero(walk&~branch)):
        x=int(i);y=int(j)
        for dx,dy in [(1,0),(-1,0),(0,-1),(0,1)]:
            if walk[y+dy,x+dx] or y>=46:continue
            u=x*16+(14 if dx==1 else 1)
            v=y*16+(14 if dy==1 else 1)
            def pos(t,h):
                return (u+abs(dy)*(t-1)-dx*h,v+abs(dx)*(t-1)-dy*h)
            line=[pos(0,1),pos(7,2),pos(15,1)]
            d.line(line,"#553632",width=4)
            d.line(line,"#f9d789",width=2)
            if (x+y)%2:continue
            a,b=pos(2,1)
            d.rectangle((a-2,b-2,a+2,b+2),"#e5b06e","#603e2b")
            d.point((a-1,b-1),"#fff9af")
