"""Match the colour and the direction of wave crests across outdoor joins.

In each catchment, positions are in *cells* in the shared map matrix. Only
water pixels change. Terrain, the legs of piers and the submerged bases of
reefs must keep their silhouettes, even inside a swimmable cell.
"""
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy import ndimage
from .boulevard import color_codes
from .tiles import sprite
from .plan import read

SHORES=(
    {"fuego_ironworks_outside":(-32,0),"205":(0,0),"windworks":(32,64)},
    {"213":(0,0),"pastoria":(-64,0)},
    {"219":(0,0),"220":(0,32),"221":(64,32)},
    {"sunyshore":(0,0),"222":(-96,32),"valor_lakefront":(-160,0),
     "223":(0,-128),"league":(0,-192),"224":(32,-256),
     "seabreak_path":(64,-512),"flower_paradise":(64,-544)},
    {"208":(0,0)},{"211":(0,0)},{"route_210_north":(0,0)})
BASINS={name:n for n,group in enumerate(SHORES) for name in group}
RIVER=("3f789e","4385ab","4995b0","53a7b6","6ebdc0","91d8ca")
SEA=("366eaf","3b7cb9","438cc3","4c9fca","60b7cd","81d3d2")
# Wet pixels in the original scene, generated quay, and plunge pool.
SURF="""4a7bde 3e73b7 62acee 478cd6 407bb0 4c8cc0 569fc8 65b0ce
        69b4d0 98d0dd 5e9cde 79b8ef 9edfee"""
WATER=[int(k,16) for k in SURF.split()]
PAD=12


def coastal(p):
    return p.data["id"][7:] in BASINS


@lru_cache(None)
def plane(name,bloom):
    doc=read("platinum_native/maps/sinnoh_"+name)
    if bloom and doc.get("platinum_flower")=="closed":
        doc=read("platinum_native/flower/sinnoh_"+name)
    return np.asarray(doc["physics"]["water"],bool)


def channel(p,name,group):
    """A reef on one map can cast its shadow on the opposite side."""
    a,b=group[name]
    wet=np.pad(p.wet,PAD,mode="edge")
    for key,_,ox,oy,*_ in p.art.get("neighbours",[]):
        if key[7:] in group:
            assert group[key[7:]]==(a+ox,b+oy),(name,key,ox,oy)
    for other,(x,y) in group.items():
        if other==name:continue
        if x>=a+p.w+PAD or y>=b+p.h+PAD:continue
        mask=plane(other,p.data.get("platinum_flower")=="open")
        u,v=PAD+x-a,PAD+y-b
        r=min(wet.shape[1],u+mask.shape[1])
        t=min(wet.shape[0],v+mask.shape[0])
        i=max(u,0);j=max(v,0)
        if i<r and j<t:wet[j:t,i:r]=mask[j-v:t-v,i-u:r-u]
    for edge in p.art.get("neighbours",[]):
        if len(edge)<8:continue
        name0,x,y,_=edge[7]
        if not name0.split("/")[-1].startswith(("horizon_tide","horizon_shelf","horizon_west_reef")):continue
        from .corners import SPAN
        u,v=PAD+x,PAD+y
        wet[max(0,v):v+SPAN,max(0,u):u+SPAN]=False
    for x,y in p.art.get("overpass",{}).get("channel_cells",[]):
        wet[y+PAD,x+PAD]=True
    return soundings(p,wet)


def soundings(p,wet):
    """Expand cell depths to pixels with a margin on every side."""
    depth=np.minimum(ndimage.distance_transform_edt(wet),8.).astype("float32")
    # Smooth the influence of isolated rocks. Never expand a water mask.
    depth=.68*depth+.32*ndimage.gaussian_filter(depth,.9)
    box=(PAD,PAD,PAD+p.w,PAD+p.h)
    return np.asarray(Image.fromarray(depth).resize((p.w*16,p.h*16),Image.Resampling.BILINEAR,box))


def coast(p,im):
    name=p.data["id"][7:]
    if name not in BASINS:return
    n=BASINS[name];group=SHORES[n]
    a,b=group[name]
    layer=Image.new("RGBA",im.size)
    scene,l,t=p.art["scene"]
    layer.alpha_composite(sprite(scene),(l,t))
    layer.alpha_composite(im)
    code=color_codes(layer)
    mask=np.repeat(np.repeat(p.wet,16,axis=0),16,axis=1)
    area=np.isin(code,WATER)&mask
    # The bed continues under the cycle rail and around the bases of
    # fixed reefs. Keep the original rocks and their foam outlines. The
    # old four blue wave colours are confined to the river corridor.
    channel_tiles=p.wet.copy()
    for x,y in p.art.get("overpass",{}).get("channel_cells",[]):
        channel_tiles[y,x]=True
    corridor=ndimage.binary_dilation(channel_tiles,iterations=2)
    corners=(corridor.repeat(16,0).repeat(16,1)&~mask&np.isin(code,WATER[:4]))
    area|=corners
    if name=="league":area=mask
    if not area.any():raise ValueError(("no open water",name))
    levels=channel(p,name,group)
    # Give these fragments the colour of shallow water, not of a large
    # breaking wave. Their movement cells are unchanged.
    if corners.any():
        levels=levels.copy()
        levels[corners]=np.maximum(levels[corners],1.38)
    paint(im,area,levels,a,b,n==0 or n>=4)


def paint(im,area,levels,a,b,river=False,drift=None):
    yy,xx=np.nonzero(area)
    x,y=(xx+a*16).astype("float32"),(yy+b*16).astype("float32")
    palette=RIVER if river else SEA
    ink=np.array([list(bytes.fromhex(c)) for c in palette],dtype=np.uint8)
    level=levels[area]
    slow=.26*np.sin(x/33+y/22)+.17*np.sin(y/19-x/12)+.08*np.sin(x/7+y/3)
    depth=level+slow
    c=np.digitize(depth,[.88,1.43,2.24,3.8,6.5])
    rgb=ink[5-c]
    # Small groups of ripples with a quiet distance between two crests.
    # World coordinates, not map seed, determine the phase on both sides.
    offset=np.sin(x/9+y/26)+np.cos(x/22+y/11)
    wave=(y+np.rint(offset*1.4)+np.floor(x/49))%17
    echo=(x+y*3+np.floor(y/29)*11)%47
    glints=(wave==0)&(echo<15)
    sparkle=(wave==3)&(echo>=18)&(echo<23)
    if drift is not None:
        surface=drift[area]
        exposed=(level<3.8)|(surface+slow>.13)
        glints&=exposed
        sparkle&=exposed
        lift=np.where(surface>.85,-4,np.where(surface<-.7,3,0))
        rgb[:]=np.clip(rgb.astype(np.int16)+lift[:,None],0,255)
    rgb[glints]=(104,182,204) if river else (110,186,222)
    rgb[sparkle]=(118,205,219)
    rgb[glints&(echo>=10)&(level<2.6)]=(186,230,231)
    # A hairline of foam at the actual high water mark.
    rgb[(level<.64)&(slow<.08)]=(198,239,224)
    image=np.array(im)
    image[area,:3]=rgb
    image[area,3]=255
    im.paste(Image.fromarray(image))
