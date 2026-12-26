"""Native town ground treatments.

Paint only identified source *materials* at the road edge: no full squares
over kerbs, bridge spans, signposts, water, stair noses or relief. Each street
still has its own measured corners, junctions and stops in the town plans.
"""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .tiles import sprite,surface,BOND,speckle


def color_codes(src):
    rgb=np.asarray(src.convert("RGB"),dtype=np.uint32)
    return (rgb[:,:,0]<<16)+(rgb[:,:,1]<<8)+rgb[:,:,2]


def texture(k,w,h,salt):
    im=Image.new("RGB",(w,h))
    for y in range(0,h,16):
        for x in range(0,w,16):
            im.paste(surface(k,speckle(x//16,y//16,salt)%8),(x,y))
    return np.array(im)


def finish(p,materials,*,cover="",finish_walk=True):
    """Re-surface named ground colours. Other scene pixels, including trim
    and decorative objects in the background pass, stay at full contrast."""
    def tint(plan,pic):
        uri,l,t=p.art["scene"]
        width,height=pic.size
        base=Image.new("RGBA",pic.size)
        bg=sprite(uri)
        if p.region=="kalos":
            bg=bg.resize(pic.size,Image.Resampling.NEAREST)
        base.alpha_composite(bg,(l,t))
        codes=color_codes(base)
        art=np.zeros((height,width,4),np.uint8)
        dry=np.repeat(np.repeat(p.dry&~(p.step|p.expose|p.keep),16,0),16,1)
        def select(palette):
            return np.isin(codes,[int(v,16) for v in palette.split()])&dry
        for colors,paint in materials.items():
            mask=select(colors)
            if not np.any(mask):raise ValueError((p.id,"empty swatch",colors))
            if callable(paint):paint(art,mask)
            else:
                art[mask,:3]=texture(paint,width,height,p.salt)[mask]
                art[mask,3]=255
        if finish_walk:
            mask=(np.asarray(pic)[:,:,3]>0)&dry
            if cover:mask&=select(cover)
            art[mask]=np.asarray(pic)[mask]
        # Flowering blocks are laid over grass where their colour is intact.
        # Ignore a neighbouring kerb or a doorstep when growing the beds.
        return Image.fromarray(art)
    p.substrate=tint


def street(art,mask,base=(99,104,124)):
    """Broad tarred streets: restrained grain, inset gutters and drain covers."""
    y,x=np.indices(mask.shape)
    grain=(x*7+y*3+x*y*3+x*x+y*y)%29
    ramp=np.full(mask.shape,0,dtype=np.int16)
    ramp[grain<3]=4
    ramp[grain>26]=-4
    inset=ndimage.binary_erosion(mask,iterations=2)
    outer=mask&~inset
    ramp[outer]=-14
    ramp[inset&~ndimage.binary_erosion(inset)]=12
    # A seam or patch is deliberately less visible than an interactive object.
    ramp[((x+y//43*16)%57==0)&(grain<18)&inset]=-3
    art[mask,:3]=ramp[mask,None]+np.array(base)
    art[mask,3]=255


def zebra(p,*strips):
    """Place a painted crossing only across an existing street."""
    def draw(im):
        pen=ImageDraw.Draw(im)
        for x,y,span,along_x in strips:
            w,h=(16*span,23) if along_x else (23,16*span)
            u,v=x*16,y*16
            for s in range(5,span*16-5,9):
                a,b=(u+s,v) if along_x else (u,v+s)
                ex,ey=(a+4,b+h) if along_x else (a+w,b+4)
                pen.rectangle((a,b,ex,ey),fill="#b9bfbe")
                pen.line((a,b,ex,b),fill="#d1d3ca")
    p.depth.append(draw)


def drain(p,*feet):
    def draw(im):
        pen=ImageDraw.Draw(im)
        for x,y in feet:
            a,b=x*16+2,y*16+9
            pen.rectangle((a,b,a+11,b+5),fill="#858895",outline="#4c5260")
            for i in (2,4,6,8):
                pen.line((a+i,b+1,a+i,b+3),fill="#575867")
                pen.point((a+i+1,b+4),fill="#abaeb4")
    p.depth.append(draw)


def disc(p,x,y,radius=20,colors=("#92836e","#d6be8c","#f2dfad","#699498")):
    def draw(im):
        d=ImageDraw.Draw(im)
        u,v=16*x+8,16*y+8
        b,m,l,t=colors
        for i,c in enumerate([b,l,b,m]):
            a=radius-i
            d.ellipse((u-a,v-a,u+a,v+a),fill=c)
        for dx,dy in [(0,1),(1,0),(0,-1),(-1,0)]:
            def pt(s,j):return u+dx*s+dy*j,v+dy*s-dx*j
            d.polygon([pt(radius-4,0),pt(6,-5),pt(0,0),pt(6,5)],fill=t,outline=b)
            d.line([pt(0,0),pt(6,-4),pt(radius-6,0)],fill=l)
        d.ellipse((u-4,v-4,u+4,v+4),fill=l,outline=b)
        d.rectangle((u-1,v-1,u+1,v+1),fill=t)
    p.depth.append(draw)
