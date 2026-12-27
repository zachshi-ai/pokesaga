"""Rock cuts and chambers. Work outward from the true navigable rim.
Never remodel a stone board or replace steps with generic paving."""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from .native import coords
from .tiles import speckle, surface
from .plan import FACES,VECTORS

# Deep rock, fracture, shade, mid, light, glint, earth, wet earth, mineral seam
BEDROCK={
 "iron": ("201d30","322839","483340","714644","996153","bf8661","b48167","966451","f9ce74"),
 "slate": ("1a1c2d","272840","373749","4c5062","687183","8d9d9e","9c8b83","82726d","b9cad1"),
 "copper": ("1c1e2c","26293e","38354a","554757","805b5c","ad7e67","b88468","896351","84e2c3"),
 "limestone": ("1a1b2b","292535","433746","5e4c50","896c5d","b9a085","c39676","ac7f63","ffd599"),
 "shale": ("1c1c2b","292538","413246","5a3e54","825e61","a77a79","af8676","976c61","f6aa71"),
 "sea": ("141f36","223047","273950","36516b","517887","7eabb4","9da8a6","778b90","7affd6"),
 "glacier": ("14233b","213453","374869","526e94","709db4","9dcadb","bad7e6","8db5cb","a4f8f6"),
 "lava": ("251e2a","382435","4a2b35","663642","8d483d","af6458","a57261","845452","ff9841"),
 "jade": ("191e2a","202f3a","324049","46545b","577974","82a193","a79878","7b785c","bbef87"),
}
BEDROCK={key:tuple("#"+c for c in colors) for key,colors in BEDROCK.items()}


def snug(p,room=None,pad=(3,4,3,3)):
    """Camera ends are exclusive. Keep headroom for the character and
    all approaches, even for a double door with two arrival cells."""
    if room is None:room=p.dry|p.wet
    ys,xs=np.nonzero(room)
    l=max(0,int(xs.min())-pad[0])
    t=max(0,int(ys.min())-pad[1])
    r=min(p.w,int(xs.max())+1+pad[2])
    b=min(p.h,int(ys.max())+1+pad[3])
    p.art["camera_bounds"]=[i*16 for i in (l,t,r,b)]


@lru_cache(None)
def shingle(theme,z,damp):
    palette=BEDROCK[theme]
    tile=Image.new("RGB",(16,16),palette[7 if damp else 6])
    soil=Image.blend(tile,surface("ash",z%7),0.19)
    ink=Image.blend(tile,Image.new("RGB",(16,16),palette[3]),0.39).getpixel((0,0))
    glow=Image.blend(tile,Image.new("RGB",(16,16),"#ffedcc"),0.29).getpixel((0,0))
    d=ImageDraw.Draw(soil)
    for a in range(z%5+1):
        u=1+speckle(z,a,93)%12;v=2+speckle(a,z,74)%12
        d.line((u,v,u+a%3,v),fill=ink)
        if a%3==0:d.line((u,v+1,u+1,v+1),fill=glow)
    if z%19==3:
        d.line((3,7,5,5,9,5,12,8),fill=ink)
        d.line((4,8,10,8,13,7),fill=glow)
    return soil


@lru_cache(None)
def block(theme,v,face,depth):
    """A split basalt column. Its cap forms the lip. Short pieces
    interlock, with a long seam every two or three fissures."""
    colors=BEDROCK[theme]
    night,line,shade,mid,base,lit=colors[:6]
    tile=Image.new("RGB",(16,16),line)
    d=ImageDraw.Draw(tile)
    a,b=v%6+3,v//3%5+7
    if face:
        d.rectangle((0,0,15,15),fill=mid)
        d.polygon([(0,13),(a-2,10),(b,12),(15,10),(15,15),(0,15)],fill=shade)
        d.line((a-1,3,a-2,8,a,9,a-1,13),fill=line,width=2)
        d.line((b,4,b,6,b-1,8,b+1,10,b,13),fill=shade)
        d.line((a+1,5,a,7,a+2,10),fill=base,width=2)
        if v%3:d.line((b+2,6,b+1,9,b+3,10),fill=base)
        d.line((0,15,a,15,a+2,14,b,14,b+2,15,15,15),fill=line)
        d.line((0,5,a,7,a+3,6,b+2,6,15,5),fill=shade,width=2)
    else:
        d.rectangle((0,0,15,15),fill=shade)
        d.line((0,14,4,12,7,15,12,11,15,12),fill=line,width=2)
        if v%2:d.line((b,6,b-1,11,b,13),fill=line,width=2)
        d.line((2,7,5,10,9,9),fill=mid,width=2)
    h=4 if face else 9
    d.polygon([(0,0),(15,0),(15,h),(b+1,h+1),(b-1,h-1),(a,h+1),(0,h)],fill=base if face else mid)
    d.line((0,1,a,0,a+3,2,b+2,1,15,1),fill=lit if face else base,width=2)
    d.line((0,h,a,h+1,b-1,h-2,b+1,h+1,15,h),fill=shade if face else line)
    d.line((a,0,a+1,h-1,a,h),fill=mid if face else shade)
    if not face and v%3:
        d.line((b-2,4,b,6,b+2,5),fill=base)
    if depth>1:
        tile=Image.blend(tile,Image.new("RGB",tile.size,night),min(.94,.28*(depth-1)))
    return tile


def vein(d,x,y,theme,length=3):
    colors=BEDROCK[theme]
    hue=colors[8]
    for j in range(length):
        a=16*x+3+j*4;b=16*y+14-(j%2)*3
        h=3+speckle(x,y,j)%6
        d.polygon([(a-1,b+1),(a-3,b-h+2),(a,b-h-2),(a+3,b-h),(a+2,b)],fill=colors[4],outline=colors[1])
        d.line((a-1,b-h+2,a,b-h,a+1,b-h+2,a+1,b-2),fill=hue)
        d.point((a,b-h+1),fill="#ffeecb")


def rim(pic,p,theme,dark=0):
    palette=BEDROCK[theme]
    # Props standing on a cave floor occupy their own footprints. They
    # must not grow small rock pillars underneath them.
    field=getattr(p,"substrate_floor",p.dry)|p.wet
    height=ndimage.distance_transform_cdt(~field,metric="chessboard")
    damp=ndimage.binary_dilation(p.wet,iterations=2)&p.dry
    if p.region in ("bw","b2","sinnoh") and p.wet.any():
        from .mine_trim import moisture
        seep=moisture(p)
    else:seep=None
    pic.paste(palette[0],(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords((height>0)&(height<5))):
        on_face=(y<p.h-1 and field[y+1,x])
        z=speckle(x,y,937)
        depth=int(height[y,x])
        pic.paste(block(theme,z%23,on_face,depth),(x*16,y*16))
        if on_face and z%11==0:vein(d,x,y,theme,2+z%2)
    for x,y in sorted(coords(field)):
        u=x*16;v=y*16;z=speckle(x,y,183)
        if p.wet[y,x]:
            pic.paste(surface("canal" if theme in ("slate","glacier") else "pool",z%8),(u,v))
        else:
            if seep is not None and damp[y,x]:
                pic.paste(shingle(theme,z%40,False),(u,v))
                pic.paste(shingle(theme,z%40,True),(u,v),seep.crop((u,v,u+16,v+16)))
            else:pic.paste(shingle(theme,z%40,bool(damp[y,x])),(u,v))
        for i,(dx,dy) in enumerate(VECTORS):
            a=x+dx;b=y+dy
            wall=not p.inside((a,b)) or not field[b,a]
            water=not wall and p.wet[b,a]
            if not wall and (not p.wet[y,x] or water):continue
            if p.wet[y,x]:
                ink,lite=("#334460","#407e93") if wall else ("#654f49","#99e3dd")
            else:ink,lite=palette[3],palette[7]
            if i==0:
                d.rectangle((u,v,u+15,v+2),fill=ink)
                d.line((u,v+3,u+4,v+3,u+5,v+2,u+15,v+2),fill=lite,width=2)
            if i==1:
                d.line((u+15,v,u+15,v+15),fill=ink,width=2)
                d.line((u+14,v,u+14,v+15),fill=lite)
            if i==2:
                d.line((u,v+15,u+15,v+15),fill=ink)
                if p.wet[y,x]:d.line((u,v+14,u+15,v+14),fill=lite)
            if i==3:
                d.line((u,v,u,v+15),fill=ink,width=2)
                d.line((u+2,v,u+2,v+15),fill=lite)
    # A 1x1 column still needs its own rock silhouette. This also
    # makes hidden-item stones readable without giving away the item.
    cardinal=np.array([[0,1,0],[1,0,1],[0,1,0]])
    single=(~field)&(ndimage.convolve(field.astype(int),cardinal,mode="constant")==4)
    for x,y in sorted(coords(single)):tooth(pic,p,theme,x,y,speckle(x,y,219))
    if p.region in ("bw","b2","sinnoh"):
        from . import mine_trim
        mine_trim.finish(pic,p,theme,field)
    if dark:
        pic.paste(Image.blend(pic,Image.new("RGBA",pic.size,palette[0]),dark))


def stair(d,x,y,up=True):
    a=x*16;b=y*16
    rim="#502f36"
    shade="#372f41"
    if up:
        d.rounded_rectangle((a-2,b-5,a+17,b+16),3,fill=shade,outline=rim)
        for j in range(4):
            h=b+1+j*4
            d.rectangle((a+2-j,h,a+13+j,h+2),fill="#c58c56")
            d.line((a+2-j,h,a+13+j,h),fill="#ffdeb1")
        for j in (-2,16):
            d.rectangle((a+j,b-3,a+j+1,b+12),fill="#795037",outline=rim)
            d.rectangle((a+j-1,b-4,a+j+2,b),fill="#fbca69",outline=rim)
        d.line((a+4,b-2,a+8,b-6,a+12,b-2),fill=shade,width=4)
        d.line((a+4,b-2,a+8,b-6,a+12,b-2),fill="#ffeb9d",width=2)
    else:
        d.rounded_rectangle((a-1,b,a+16,b+16),3,fill="#352939",outline="#dbac72")
        for j in range(3):
            h=b+2+j*3
            d.line((a+2+j,h,a+13-j,h),fill=("#f1cb9a","#ae8564","#7b6365")[j],width=2)
        d.line((a+4,b+11,a+8,b+14,a+12,b+11),fill="#8dd9dd",width=2)


def daylight(d,x,y):
    a=x*16;b=y*16
    d.rectangle((a-1,b+1,a+16,b+15),fill="#906948")
    for i in (2,6,10,14):
        d.line((a-1,b+i,a+16,b+i),fill="#ffc673",width=3)
        d.line((a,b+i,a+15,b+i),fill="#fff4c5")
    for i in (-2,16):
        d.rectangle((a+i-1,b-3,a+i+1,b+16),fill="#815544",outline="#4d3842")
        d.rectangle((a+i-2,b-4,a+i+2,b+1),fill="#ffce6a",outline="#4d3842")
    for i in (8,13):
        d.line((a+3,b+i-4,a+8,b+i,a+13,b+i-4),fill="#774a40",width=3)
        d.line((a+3,b+i-4,a+8,b+i,a+13,b+i-4),fill="#fffad1",width=2)


def lip(d,x,y,facing):
    i=FACES.index(facing)
    dx,dy=VECTORS[i]
    u=16*x+8;v=16*y+8
    def point(j,k):return u+dy*j+dx*k,v-dx*j+dy*k
    for j,c in ((8,"#382738"),(7,"#efc67b"),(6,"#ab6443")):
        d.line([point(-8,j),point(7,j)],fill=c)
    d.line([point(-4,-1),point(0,3),point(4,-1)],fill="#704238",width=4)
    d.line([point(-4,-1),point(0,3),point(4,-1)],fill="#f3df9b",width=2)


def steps(d,l,t,r,b):
    a=l*16;u=r*16+15
    for i in range(t*16,b*16+15,5):
        d.line((a,i,u,i),fill="#654345",width=4)
        d.line((a,i-1,u,i-1),fill="#c4a072",width=3)
        d.line((a,i-2,u,i-2),fill="#ebcda0")
    for i in (a,u):
        d.line((i,t*16-1,i,b*16+15),fill="#583744",width=2)


def chamber(p,theme,interior_links,*,flights=(),glints=(),callback=None):
    snug(p)
    p.land.fill("cave")
    p.base=p.path="cave"
    p.habitat={}
    def paint(pic):
        rim(pic,p,theme)
        if p.region=="kalos":
            from .underfoot import gallery
            gallery(pic,p,theme)
        d=ImageDraw.Draw(pic)
        for region in flights:
            l,t,r,b=region
            if not p.dry[t:b+1,l:r+1].all():raise ValueError(("no step",p.id,region))
            steps(d,*region)
        for x,y in glints:
            if not p.fixed[y,x] or p.wet[y,x]:raise ValueError((p.id,"floating crystal",x,y))
            vein(d,x,y,theme)
        for w in p.warps:
            x,y=w["at"]
            if str(w.get("source_warp","")).startswith("ledge_"):
                lip(d,x,y,w["trigger"])
            elif (x,y) in interior_links:stair(d,x,y,interior_links[x,y])
            elif w["trigger"]=="step":daylight(d,x,y)
        if callback:callback(pic)
    p.depth.append(paint)

def tooth(pic,p,theme,x,y,seed):
    """Single outcrops on a gravel floor have neither an adjoining wall
    nor a straight tile edge. Use a narrower chipped silhouette than the
    round, movable Strength boulders and keep the original solid cell."""
    u=x*16;v=y*16
    near=sum(p.wet[b,a] for a,b in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)] if p.inside((a,b)))
    if near>=2:tile=surface("canal" if theme in ("slate","glacier") else "pool",seed%8)
    else:tile=shingle(theme,seed%40,bool(near))
    if near==2:
        # Diagonal lake bank. Blend into the two dry neighbours.
        dx=int(p.wet[y,x+1])-int(p.wet[y,x-1])
        dy=int(p.wet[y+1,x])-int(p.wet[y-1,x])
        if dx and dy:
            tile=tile.copy()
            bank=Image.new("L",(16,16))
            pt=lambda a,b:(a if dx>0 else 15-a,b if dy>0 else 15-b)
            ImageDraw.Draw(bank).polygon([pt(0,0),pt(0,15),pt(15,0)],fill=255)
            tile.paste(shingle(theme,seed%40,True),(0,0),bank)
            ImageDraw.Draw(tile).line([pt(0,15),pt(15,0)],fill="#99e3dd",width=2)
    pic.paste(tile,(u,v))
    d=ImageDraw.Draw(pic)
    night,line,shade,mid,base,lit=BEDROCK[theme][:6]
    peak=6+seed%5
    d.ellipse((u+1,v+9,u+15,v+14),fill=shade if not near else "#366984")
    def shape(points,c,edge=None):
        d.polygon([(u+a,v+b) for a,b in points],fill=c,outline=edge)
    shape([(0,11),(3,4),(peak,0),(12,3),(15,10),(12,13),(4,13)],mid,line)
    shape([(peak,2),(11,4),(14,10),(12,12),(7,11)],shade)
    shape([(2,9),(4,5),(peak,2),(7,7)],base)
    d.line((u+4,v+5,u+peak,v+1,u+10,v+3),fill=lit,width=2)
    shape([(9,11),(11,8),(14,9),(15,13),(10,14)],base,line)
    d.point((u+12,v+10),fill=lit)
    if near:
        d.line((u+2,v+13,u+6,v+14,u+8,v+14),fill="#c6eeda")
    elif seed%3==1:
        d.line((u+6,v+10,u+7,v+6,u+10,v+5),fill=BEDROCK[theme][8])
