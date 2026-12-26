"""Relief for the slopes of Coronet and the northern volcanic range.

Raw orthographic projections stack up a new vertical cliff every metre.
Reserve the edge along each path, expose the actual climbing notches, then
draw a single broken rim around the continuous mass behind that edge.
"""
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .tiles import speckle,sprite
from .boulevard import color_codes
from .porches import FIR

# shadow to sunlight. Last three hues belong to the plateau, not the face.
EARTH=("453447","68464a","87574c","a97052","c08b62","d7a978","f3c994",
       "b38865","c89970","d8ae7e")
ICE=("324966","4f6787","6681a6","7898ba","8daccc","a6c9e0","bdd9ed",
     "c9e0ed","e0eef5","fafdff")
ASH=("272534","383445","504450","65555c","786461","947b6a","b59c81",
     "584d53","6b5d5c","897261")
COLOURS={
    EARTH:"615949 8b605d cc9a9c bc948b 59343e 958b67 757376 daac75",
    ICE:"ffffff 615949 8b605d 59343e cdcdc5 e6def6 958b67 b08298 f6f6fa 949494",
    ASH:"393939 525252 313939 414139 676658 615949 413931 393918"}
FIELDS={
    ICE:"216 217".split(),
    EARTH:"205 207 208 210 route_210_north 211 route_211_east 214 215 224".split(),
    ASH:"225 226 227 stark".split()}
TONES={k:p for p,areas in FIELDS.items() for k in areas}


def prepare(p):
    number=p.data["id"][7:]
    if number in TONES:
        p.depth.append(lambda pic:relief(p,pic,number,TONES[number]))
        p.depth.append(lambda pic:flights(p,pic,number))
    if number in ("226","survival"):
        p.depth.append(lambda pic:terrace_join(p,pic))


@lru_cache(None)
def fracture(theme):
    # Courses of different thickness. The strike of a crack follows the
    # neighbouring facets for a few pixels, but not for a whole tile row.
    sheet=Image.new("L",(384,288),2)
    d=ImageDraw.Draw(sheet)
    for j in range(-1,18):
        x=-(speckle(j,7)%20)-24
        while x<384:
            seed=speckle(x,j,34)
            w=13+seed%17
            h=11+seed//77%9
            y=j*16+seed//21%6-2
            c=2+int(seed%5<3)
            if theme==ICE:c+=1
            # Split strata into sunlit and shaded faces.
            a=seed//53%(w//3)+3
            b=(j+x//3)%3
            p0=x+w//2
            p1=x+w
            d.polygon([(x-2,y+4),(x+2,y),(p0,y-b),(p1-3,y+1),
                       (p1+2,y+7),(p1-1,y+h-2),(p1-8,y+h+3),(x+1,y+h-1)],fill=c-1)
            d.polygon([(x,y+4),(x+3,y+1),(p0,y-b),(p1-4,y+2),(p1-3,y+5),
                       (p1-a,y+h-3),(x+6,y+h-2),(x+2,y+h-5)],fill=c)
            d.polygon([(x+1,y+5),(x+5,y+1),(p0,y-b),(p1-5,y+2),(x+a,y+3),
                       (x+4,y+h//2)],fill=c+1)
            if seed%4!=0:
                d.line((x+1,y+6,x+4,y+2,p0-2,y+1-b),fill=c+2,width=1+b%2)
            if seed%2:
                d.line((p0+1,y+h-1,p0+3,y+h-5,p0+a//2,y+h-8),fill=c-1)
                d.point((p0+4,y+h-4),fill=c+1)
            if seed%7==0:
                d.line((p1-2,y+h-5,p1,y+7,p1-3,y+4),fill=1,width=2)
            x+=w
    return np.array(sheet)


def strata(m,x,y,tx,ty,theme):
    # Compute the profile on half-resolution samples, with mirrored
    # context for the side walls at the edge of the rendering.
    large=m.repeat(8,0).repeat(8,1)
    plane=np.pad(large,18,mode="edge")
    field=ndimage.distance_transform_edt(plane).astype("float32")*2
    v=(y//2)+18;u=(x//2)+18
    depth=field[v,u]
    side=field[v,u+1]-field[v,u-1]
    front=field[v-1,u]-field[v+1,u]
    # A steep south face exposes more strata than the edge seen from
    # the back. The projecting snowy cornice is continuous over cracks.
    i=x+tx;j=y+ty
    grit=(i//5*7+j//4*13+i//8*j//7)%11
    noise=np.sin(i/11+j/13)+np.sin(i/24-j/8)+np.cos(j/25)
    rise=depth-1.45*noise+(grit-5)*.21-front*1.9
    q=fracture(theme)[(j+np.rint(2*np.cos(i/21)+np.sin(i/5)).astype(int))%288,i%384].astype(int)
    q[(side<=-2)&(q>1)]-=1
    q=np.maximum(1,q)
    q[(depth<4.2)&(q>1)]-=1
    q[depth<=2]=0
    q[(depth==4)&(grit<3)]=1
    # A continuous irregular cap, with small steps of light on the rim.
    cap=15 if theme!=ICE else 17
    q[rise>=cap-4]=4
    q[rise>=cap-2]=5
    q[rise>=cap]=6
    q[rise>=cap+2]=1
    q[rise>=cap+4]=7
    q[rise>=cap+5]=8
    if theme==ICE:
        q[rise>=cap-2]=5
        q[rise>=cap]=7
        q[rise>=cap+2]=9
        q[rise>=cap+6]=8
    flat=rise>cap+7
    light=flat&(grit==3)&((2*i+j)%7==2)
    q[light]=9
    colors=np.array([list(bytes.fromhex(c)) for c in theme],dtype=np.uint8)
    return colors[q],rise


def clusters(pic,inside,theme,top):
    """Place small stones, low conifers and grouped crags only where the
    whole silhouette fits. No tree or prop touches a route, pickup or ramp."""
    from .relief import ledge
    d=ImageDraw.Draw(pic)
    w,h=pic.size
    fir=sprite(FIR)
    for v in range(18,h-3,21):
        for u in range(7,w-7,29):
            k=speckle(u,v,top)
            x=u+k%19-9;y=v+k//17%13-5
            if not (8<=x<w-9 and 16<=y<h-5 and inside[y,x]):continue
            def clear(l,t,r,b):
                return l>=0 and t>=0 and r<w and b<h and inside[t:b+1,l:r+1].all()
            if theme==ICE and k%3==0 and clear(x-13,y-41,x+13,y+3):
                pic.alpha_composite(fir,(x-fir.width//2,y-fir.height))
            elif k%5<=1 and clear(x-19,y-23,x+25,y+4) and theme!=ASH:
                ledge(d,x-18,y,"snowbank" if theme==ICE else "bank",k%255)
            elif k%4:
                if not clear(x-8,y-6,x+8,y+3):continue
                c=["#"+s for s in theme]
                for i,j in [(x-6,y-1),(x,y-4),(x+4,y+1)]:
                    d.line((i,j,i+2,j),fill=c[7])
                    d.line((i+1,j+1,i+3,j+1),fill=c[9])
                if k%6==2:
                    d.polygon([(x-5,y),(x-3,y-3),(x+1,y-5),(x+6,y-2),(x+4,y+1)],fill=c[4],outline=c[2])
                    d.line((x-3,y-3,x+1,y-5,x+4,y-3),fill=c[6],width=2)


def relief(p,pic,name,theme):
    raw=Image.new("RGBA",pic.size)
    path,u,v=p.art["scene"]
    raw.alpha_composite(sprite(path),(u,v))
    codes=color_codes(raw)
    blocks=np.isin(codes,[int(k,16) for k in COLOURS[theme].split()])
    refill=scour(p,pic,name,codes,footprint(p,name))
    coverage=blocks.reshape(p.h,16,p.w,16).mean((1,3))
    tiles=(coverage>.54)&p.fixed&~p.wet&~p.step
    if name=="217":
        tiles[:116]=False
        tiles[127,20:28]=True
    if name=="216":tiles[:,0:18]=False
    if name=="214":tiles[:14]=False
    # Thin lips, interior stones and the masonry around a stair already
    # have a unique silhouette. Keep the engine's own rendering for those.
    tiles|=refill
    segments,n=ndimage.label(tiles)
    tiles&=np.bincount(segments.ravel())[segments]>=5
    tiles|=refill
    if not tiles.any():return
    crop=tiles.repeat(16,0).repeat(16,1)&blocks
    crop|=refill.repeat(16,0).repeat(16,1)
    if name=="217":crop[127*16:,20*16:28*16]=True
    y,x=np.nonzero(crop)
    stone,rise=strata(tiles,x,y,0,-128*16 if name=="217" else 0,theme)
    out=np.array(pic)
    out[y,x,:3]=stone
    out[y,x,3]=255
    pic.paste(Image.fromarray(out))
    high=np.zeros_like(crop)
    high[y,x]=rise>=18
    clusters(pic,high,theme,p.salt)

# These positions use the actual openings in the wall. Model origins for
# switchbacks are frequently offset a half tile down and to the right.
STEPS={
 "205":[(24,23,26,23,0),(25,27,25,28,1),(20,53,21,53,0),
        (14,54,16,55,0),(19,58,19,60,1),(14,65,16,65,0)],
 "207":[(52,13,52,15,1),(35,15,35,16,1),(41,19,43,19,0),(16,21,16,21,1)],
 "208":[(14,10,15,12,0),(34,10,34,10,1),(42,11,43,14,0)],
 "210":[(12,69,14,69,0),(17,77,19,77,0)],
 "route_210_north":[(84,10,85,10,0),(58,11,59,14,0),(13,12,14,14,0),(10,18,12,19,1),
                 (62,19,63,19,0),(36,25,37,27,0)],
 "211":[(21,12,22,13,1),(25,12,26,13,1)],
 "214":[(13,38,14,38,0),(13,53,14,53,0),(13,57,14,57,0),(10,75,11,75,0)],
 "215":[(13,10,14,11,1),(48,10,49,10,0),(83,12,83,13,1),
        (46,13,47,13,1),(83,21,83,23,1),(13,22,14,23,1),(32,23,32,23,1)],
 "216":[(38,6,39,6,0),(43,12,44,16,0),(81,22,82,24,0)]+[(x,17,x,21,1) for x in (20,37,49,65,77)],
 "224":[(41,22,42,22,1),(44,22,44,22,1),(38,26,39,27,0),(17,75,18,75,0)]}


def footprint(p,name):
    from .ridgeways import BOARDS
    touch=np.zeros_like(p.dry)
    for l,t,r,b in BOARDS.get(name,[]):
        if r-l>b-t:
            touch[t-1:b+2,l:r+1]=True
        else:
            touch[t:b+1,l-1:r+2]=True
    for l,t,r,b,east in STEPS.get(name,[]):
        assert p.dry[t:b+1,l:r+1].all(),(name,l,t)
        touch[t-1:b+2,l-1:r+2]=True
    return touch


def flights(p,pic,name):
    from .hillsides import staircase
    d=ImageDraw.Draw(pic)
    for l,t,r,b,east in STEPS.get(name,[]):
        x,y,u,v=l*16,t*16,r*16+15,b*16+15
        if name!="216":
            staircase(d,x,y,u,v,east)
            continue
        # In the snow these are shallow, icy switchbacks. The highest
        # near lip never covers the next step or a climber's handhold.
        d.rectangle((x,y,u,v),fill="#618498")
        if east:
            x-=2
            u+=2
            # These cross the slope E-W. Stagger the joints across
            # neighbouring treads, like the long cut steps further north.
            d.rectangle((x,y,u,v),fill="#59728f")
            for i,a in enumerate(range(x+1,u,5)):
                d.rectangle((a,y+1,a+2,v-1),fill="#92b8c9")
                d.line((a,y+1,a,v-1),fill="#d4e7ee")
                d.line((a+3,y+1,a+3,v-1),fill="#7995ab")
                for j in range(y+5+(i%2)*6,v-2,13):
                    d.line((a,j,a+3,j),fill="#59728f")
                    d.line((a,j+1,a+2,j+1),fill="#e7f9fa")
            for j in (y,v-1):
                d.line((x,j,u,j),fill="#44586e",width=2)
                d.line((x+2,j,u-2,j),fill="#ce9b66")
        else:
            for j in range(y+1,v,5):
                d.line((x+3,j,u-3,j),fill="#f1fdff",width=2)
                d.line((x+3,j+2,u-3,j+2),fill="#91b0c7")
            for a in (x+1,u-1):d.line((a,y,a,v),fill="#485877",width=3)
        for i in (x+1,u-1):
            for j in (y+1,v-1):
                d.rectangle((i-1,j-1,i+1,j+1),fill="#c4804d")
                d.point((i,j-1),fill="#ffeda8")


def scour(p,pic,name,codes,dirty):
    # Re-expose the ground below misplaced railings. Never colour a cell
    # just because it is close to a bridge. Preserve grass, ledges and piers.
    from .tiles import surface
    dints=np.isin(codes,[0x946880,0xd5b46a,0xde9c62,0x9295b2,0x5e7769,0x8eab9c,0xd4e0cc,0xc55a29])
    samples=dints.reshape(p.h,16,p.w,16).sum((1,3))
    cells=dirty&(samples>=6)&~p.step
    for y,x in zip(*np.nonzero(cells&~p.fixed)):
        u,v=int(x)*16,int(y)*16
        kind="water" if p.wet[y,x] else ("snowpath" if name=="216" else p.road[y,x] or p.base)
        if name=="215" and y==5:kind="lawn"
        pic.paste(surface(kind,speckle(u,v,p.salt)%8),(u,v))
    return cells&p.fixed

def terrace_join(p,pic):
    """Expose the same volcanic face on each side of the high road.

    The lower town entrance is 14 cells further south. Keep its grove
    and the real climb wall between the two paths clear of scree.
    """
    west=p.id=="sinnoh_survival"
    left=20 if west else 0
    cols=12 if west else 8
    ridge=np.zeros((16,20),bool)
    for row,start in enumerate((0,2,4,16,16,3,5,7,8,9,10,10,16,16,16,16)):
        if start!=16:ridge[row,start:]=True
    # The east end of this shelf dips behind the trees. Stop short
    # of both the real climb column and its walkable landing above.
    ridge[9:,11:]=False
    ridge[5:,16:]=False
    bits=slice(0,12) if west else slice(12,20)
    tile=ridge[:,bits]
    assert np.all(p.fixed[:16,left:left+cols][tile])
    assert not np.any(p.step[:16,left:left+cols][tile])
    y,x=np.nonzero(tile.repeat(16,0).repeat(16,1))
    u=x+(0 if west else 12*16)
    ash,rise=strata(ridge,u,y,-12*16,0,ASH)
    ochre,_=strata(ridge,u,y,-12*16,0,EARTH)
    c=np.clip((u-12)/135.,0.,1.)[:,None]
    tone=np.rint(ash*c+ochre*(1-c)).astype(np.uint8)
    a=left*16
    box=(a,0,a+16*cols,256)
    layer=np.array(pic.crop(box))
    layer[y,x,:3]=tone
    layer[y,x,3]=255
    pic.paste(Image.fromarray(layer),box[:2])
