"""The lowland woods of Unova, including the fields with baked vegetation.

Separate the trunks from decoration by matching each tile against the
collision grid. Long grass and a tree crown share several greens. The
register of each rail, on the other hand, is a 2 px white dash and post.
"""
from functools import lru_cache
from math import cos, sin
import numpy as np
from scipy import ndimage
from PIL import Image
from . import estuaries, groves
from .boulevard import color_codes
from .tiles import rail, speckle, sprite, surface
from .plan import adjacent

# Painted background, visible at the same place on the two journeys.
OLD_WOODS={"1","2","3","5","6","7","8","11","12","14","accumula","aspertia","bw_zone_346","b2_zone_346"}
TOWNS={"nacrene","striaton","floccesy","nuvema","virbank","film","pwt","driftveil","nimbasa","opelucid","lacunosa","mistralton","icirrus","undella"}
OLD_WOODS.update(TOWNS)
INLAND={"virbank","b2_zone_587","b2_zone_594","b2_zone_573","b2_zone_588","b2_zone_589","b2_zone_592","b2_zone_595","b2_zone_584","b2_zone_614","b2_zone_445","1","3","6","11","19","bw_zone_155","b2_zone_155","bw_zone_206","b2_zone_206","bw_zone_357","bw_zone_346","b2_zone_346","bw_zone_376","b2_zone_376","bw_zone_385","b2_zone_385"}
PINES=(("cedar","beech"),("beech","alder"),("cedar","alder"),("alder","beech"))
GREEN=(("alder","beech"),("beech","alder"),("beech","linden"),("linden","beech"))
SNOW=(("frost","birch"),("birch","frost"),("birch","spruce"),("frost","spruce"))


@lru_cache(None)
def shape(kind,variant,w,h):
    leaf=groves.foliage(kind)
    if variant:leaf=leaf.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return leaf.resize((w,h),Image.Resampling.NEAREST)


def tree(p,x,y,small,snow=False,height=48):
    # Irregular stands follow the same contour in the two eras. Short
    # trees nearest a playable lane never reach across an open cell.
    name=p.id[3:]
    salt=112+sum(ord(c) for c in name)
    u=int((x+2.5*sin(y*.3)+2.1*cos(.6*x+.3*y))/8)
    v=int((y+2.9*sin(.35*x+.22*y)+1.2*cos(.25*y))/7)
    group=speckle(u,v,salt)
    k=speckle(x,y,salt+3)
    if snow:sets=SNOW
    elif name in ("1","2","3","5","11","12","14","23","dragonspiral","village"):sets=PINES
    else:sets=GREEN
    kind=sets[group%len(sets)][int(k%4==0)]
    h=min(height,22 if small else 48-k//41%4*2)
    return shape(kind,(k//7)%2,16 if small else 32,h)


def scatter(p,im,border,snow=False,baked=False):
    """Follow the actual cell contour in order of depth, bottom-up for
    roots and top-down for painting. Short shrubs close single-cell gaps."""
    hills=p.id[3:] in TOWNS or p.id[3:] in ("chargestone","dragonspiral","dreamyard","ranch","pinwheel","giant","twist","reverse")
    if (hills or p.id.endswith(("_zone_232","_zone_250","_zone_376","_zone_385","_zone_418","_zone_445","_zone_573","_zone_588","_zone_589","_zone_592","_zone_595","_zone_584","_zone_614","_zone_64"))) and not baked:
        y,x=np.indices(border.shape)
        clear=border&(ndimage.distance_transform_edt(border)>3.)
        clear&=(np.sin(x/4.+y*.18)+np.cos(y/2.7-x*.13)+np.sin(x*.42-y*.25)*.63)>1.86
        border=border&~clear
        for b,a in zip(*clear.nonzero()):
            i,j=int(a),int(b);n=speckle(i,j,502)
            im.paste(surface("fern",n%8),(i*16,j*16))
            if n%4==0:
                art=groves.floret(0,n%4)
                im.paste(art,(i*16,j*16),art)
    mask=border.copy()
    plants=[]
    for y in range(p.h-1,0,-1):
        for x in range(p.w-1):
            if hills and speckle(x,y,67)%13==0:continue
            if not mask[y,x] or not mask[y,x+1] or not mask[y-1,x] or not mask[y-1,x+1]:continue
            mask[y-1:y+1,x:x+2]=False
            plants.append((y,x,False))
    plants.extend((int(y),int(x),True) for y,x in zip(*mask.nonzero()))
    if baked:
        # The flat DS scene must lose the entire previous crown first.
        for y,x in zip(*border.nonzero()):
            k=speckle(int(x),int(y),201)%8
            im.paste(surface("snow" if snow else "fern",k),(int(x)*16,int(y)*16))
    room=ndimage.distance_transform_edt(border) if hills else None
    for y,x,small in sorted(plants):
        head=y if small else y-1
        blocked=head>0 and not border[head-1,x:x+(1 if small else 2)].all()
        cap=(17 if small else 34) if blocked else 48
        leaf=tree(p,x,y,small,snow,cap)
        dx=dy=0
        if hills and room[y,x]>3.1:
            m=speckle(x,y,8)
            dx,dy=m%7-3,m//9%7-3
        im.paste(leaf,(x*16+dx,(y+1)*16-leaf.height+dy),leaf)


def each_tile(p,pixels):
    return pixels.reshape(p.h,16,p.w,16).sum((1,3))


def pickets(p,pic,source):
    # Replace the faint dashed lines with interlocking wooden sections.
    # Keep gaps, hill steps, swimming ramps, posts and the school yard.
    key=p.id[3:]
    dash=source==0xdeeef0
    horiz=dash.reshape(p.h,16,p.w,16)[:,2:4,:,:].sum((1,3))>=10
    vert=dash.reshape(p.h,16,p.w,16)[:,:,:,7:9].sum((1,3))>=10
    flagged=(horiz|vert)&(each_tile(p,source==0xffffff)>=8)&(each_tile(p,source==0x73cda4)>35)
    cells={(int(x),int(y)) for y,x in zip(*np.where(flagged&p.fixed&~p.wet&~p.step))}
    cells-=p.reserved|p.cover|p.fences.keys()
    skin="white" if key in ("3","6","12","aspertia","aspertia_lookout") else "fence"
    for x,y in sorted(cells):
        links=sum(1<<i for i,q in enumerate(adjacent((x,y))) if q in cells)
        if not links:continue
        # Include the white projection just above the 16x16 base cell.
        u=x*16;v=y*16
        old=source[max(0,v-6):v+16,u:u+16]
        ink=np.isin(old,[0xdeeef0,0xffffff,0xb8ded7,0x96a4b4,0x6ca797])
        if y and (x,y-1) in cells:ink[:6]=False
        if y and vert[y,x] and not horiz[y,x]:ink[:6,:5]=False;ink[:6,11:]=False
        k=speckle(x,y,57)%8
        prior=surface("lawn",k)
        if y:
            two=Image.new("RGB",(16,22))
            two.paste(prior,(0,-10));two.paste(prior,(0,6))
        else:two=prior
        pic.paste(two,(u,max(0,v-6)),Image.fromarray(ink))
        pic.alpha_composite(rail(skin,links,k),(u,v))


def older(p,pic,background,codes):
    key=p.id[3:]
    # Winter trees are the same height as the summer ones. Their snow
    # belongs in the calendar overlay, never the base image.
    tones=(0x397e54,0x18a46a,0x3a9744)
    strokes=each_tile(p,np.isin(codes,tones))
    soil=(
        0x313939,0x73cda4,0x43a982,0x3e572e,0x5dd02e,0xa4c3c9,0x69c56c,0x73c5a4,0xa4d5c5,0x41b483)
    leaves=each_tile(p,np.isin(codes,soil))+strokes
    canopy=(strokes>=34)&(leaves>=229)&~(p.step|p.wet)
    group=canopy&p.fixed
    if key=="floccesy":
        group[:16,:]=False
        for a,b in ((6,16),(19,30)):
            group[31:33,a:b]=p.fixed[31:33,a:b]
    if key=="1":
        # These solid lavender strips were copied across entire chunks,
        # including steep banks. Re-open pockets of flowers in the woods.
        lilac=(each_tile(p,codes==0xb3a95e)>24)&(each_tile(p,codes==0xe6def6)>20)&p.fixed
        group|=lilac
    # The entrances through the canopy must retain the old dark arch.
    # Avoid touching any warp artwork and its projecting top.
    for x,y in p.ports:
        group[max(0,y-2):y+1,max(0,x-1):x+2]=False
    if key=="accumula":
        # The old pavers sliced through a row of firs behind both
        # northern houses. Keep the actual strip of stone in front.
        for a,b,c,d in ((0,0,7,5),(14,0,15,5),(2,11,6,14),(26,30,31,31)):
            group[b:d+1,a:c+1]=p.fixed[b:d+1,a:c+1]
    if group.any():
        # Some old crowns were projected up onto an open shoulder. Erase
        # only that projection and leave cliff edges and long grass alone.
        walk=p.dry&~p.step&ndimage.binary_dilation(group)
        rim=canopy&walk
        for j,i in zip(*rim.nonzero()):
            x=int(i);y=int(j)
            pic.paste(surface(p.road[y,x] or "lawn",speckle(x,y,p.salt)%8),(x*16,y*16))
        # A crown above the corner of a path also contains ochre. Remove
        # only the projecting foliage pixels, retaining the rounded path.
        ragged=walk&~rim&(strokes>=26)&(each_tile(p,codes==0x313939)>=9)
        fen=key.endswith("_zone_346")
        if fen:
            # Shallow wedges on old northern paths retain the top half
            # of a tree. Here its outline has already been worn away.
            ragged|=walk&(strokes>=12)&(p.road=="trail")
        for j,i in zip(*ragged.nonzero()):
            x=int(i);y=int(j)
            if (x,y) in p.cover or (x,y) in p.reserved and not fen:continue
            sample=codes[y*16:y*16+16,x*16:x*16+16]
            tip=np.isin(sample,(*tones,0x313939,0x3e572e,0x5dd02e,0x69c56c))
            pic.paste(surface(p.road[y,x] or "lawn",speckle(x,y,p.salt)%8),(x*16,y*16),Image.fromarray(tip))
        scatter(p,pic,group,baked=True)
        if key=="1":
            for j,i in zip(*lilac.nonzero()):
                x=int(i);y=int(j)
                n=speckle(x,y,p.salt)
                if n%9<4 or not group[y,x]:continue
                pic.alpha_composite(groves.floret(1,n%5),(x*16,y*16))
    pickets(p,pic,color_codes(background))


def water(p,pic,codes):
    from .tideways import SURFACE
    live=p.wet.copy()
    for x,y in p.art.get("overpass",{}).get("channel_cells",[]):live[y,x]=True
    tones=SURFACE+[0x62acee,0x73bdf6,0xa4d5e6]
    if p.id.endswith("_zone_206"):tones+=[0x5e9cde,0x79b8ef,0x9edfee,0x478ace]
    if p.id.endswith(("_zone_584","_zone_614")):
        if p.id.endswith("_zone_584"):
            live[32,16:23]=True
            live[31:35,18:21]=True
            live[30,19]=True
        for k in range(8):
            tones.extend(int(col) for col in np.unique(color_codes(surface("pool",k))))
    if p.id.endswith(("_zone_587","_zone_594","_zone_589","_zone_595")):
        for x0,x1,y0,y1,_ in p.art["overpass"]["arches"]:live[y0:y1+1,x0:x1+1]=True
        for k in range(8):tones.extend(int(col) for col in np.unique(color_codes(surface("canal",k))))
    area=live.repeat(16,0).repeat(16,1)&np.isin(codes,tones)
    if not area.any():return
    if p.id.endswith("_zone_206"):
        # Roofs block boats, but the water behind an upper storey
        # continues to deepen beyond the north edge of the foundation.
        live[11:32,15:29]=True
    levels=estuaries.soundings(p,np.pad(live,estuaries.PAD,mode="edge"))
    estuaries.paint(pic,area,levels,0,0,river=p.id[3:]!="1")


def finish(p,pic):
    key=p.id[3:]
    if key in ("13","14","17","18","21"):dunes(p,pic,key)
    if key not in OLD_WOODS|INLAND:return
    background=Image.new("RGBA",pic.size)
    if "scene" in p.art:
        uri,x,y=p.art["scene"]
        background.alpha_composite(sprite(uri),(x,y))
    codes=color_codes(Image.alpha_composite(background,pic))
    if key in OLD_WOODS:older(p,pic,background,codes)
    wild_flowers(p,pic,codes)
    if key in INLAND:water(p,pic,codes)
    if key=="3":
        from .shallows import timber
        timber(p,pic,[(24,49,38,51)])



def season(code,out,when):
    from .woodland_routes import COLOUR
    for source,target in (("alder","frost"),("beech","spruce"),("linden","birch"),("cedar","spruce")):
        if when=="snow":colours=groves.COLOR[target].split()
        else:colours=COLOUR["hazel" if source in ("cedar","linden") else "rowan"]
        for old,new in zip(groves.COLOR[source].split(),colours):
            out[code==int(old,16)]=[*bytes.fromhex(new),255]



def wild_flowers(p,pic,codes):
    from .wayside import spring
    lawn=(0x73cda4,0x73c5a4,0xa4c3c9,0x43a982,0xa4d5c5,0x41b483,0x4fa574,0xb0e39a)
    clear=(each_tile(p,np.isin(codes,lawn))>232)&p.dry&~p.step&(p.road=="")
    avoid=p.reserved|p.cover|set(p.accents)|p.arrivals
    clear&=ndimage.binary_dilation(p.fixed|p.wet,iterations=3)
    for y,x in zip(*clear.nonzero()):
        x=int(x);y=int(y)
        if (x,y) in avoid:continue
        k=speckle(x,y,p.salt)
        clump=speckle((x+y//3)//4,(y+x//5)//3,p.salt)
        if clump%7<3 and k%7<4:art=spring(k%16)
        elif k%27==1:art=groves.floret(2 if clump%3 else 3,k%4+1)
        else:continue
        pic.alpha_composite(art,(x*16,y*16))


def dunes(p,pic,key):
    # Sand paths running along the tide line have been stamped with two
    # different shades of yellow. Blend across the full beach on the dry
    # side, leaving the bright foam inland of the reef intact.
    colors=color_codes(pic)
    if key=="14":
        uri,ox,oy=p.art["scene"]
        source=Image.new("RGBA",pic.size)
        source.alpha_composite(sprite(uri),(ox,oy))
        source.alpha_composite(pic)
        colors=color_codes(source)
        sands=np.isin(colors,[0xfaf7d2,0xfaeebf,0xf5e4b2,0xf7f7d6,0xfff6ce])
        sands[8*16:]=False
    else:
        border=ndimage.binary_dilation(p.wet,iterations=9)
        sands=border.repeat(16,0).repeat(16,1)&np.isin(colors,
            [0xede0a8,0xeee6a4,0xdecd83,0xd5b46a,0xf5e4b2,0xebd294,0xe7d79b,0xe4cf89])
        sands&=(p.dry&~p.step).repeat(16,0).repeat(16,1)
    if not sands.any():return
    dst=np.array(pic)
    near=ndimage.distance_transform_edt(~p.wet)
    j,i=np.nonzero(sands)
    ripple=np.sin(i/37+j/24)+np.sin(j/12-i/26)*.6+.4*np.cos(i/7+j/6)
    grain=(i*37+j*13+(i^j)*11+(i*j)%59)%237
    t=ndimage.map_coordinates(near,((j-7.5)/16,(i-7.5)/16),order=1,mode="nearest")
    level=t+ripple
    cream=np.array([[249,237,192],[246,231,179],[241,223,167],[237,217,157]])
    shades=cream[np.digitize(level,[1.6,3.5,6.8])]
    flecks=(grain<3).astype(int)*7-(grain>233).astype(int)*12
    dst[j,i,:3]=np.clip(shades+flecks[:,None],0,255)
    dst[j,i,3]=255
    pic.paste(Image.fromarray(dst))



def highland(p,pic,field,winter):
    """An irregular treeline, outside the two openings in the crater rim.
    No tree or shadow can reach the path, the cave lip or a return spot.
    """
    distance=ndimage.distance_transform_edt(~field)
    y,x=np.indices(field.shape)
    line=2.5+1.2*np.sin(.32*x-.17*y)+.83*np.cos(.44*y+.13*x)
    shoulder=(distance>=np.maximum(line,1.7))
    edge=((x-48)/32.)**2+((y-49)/31.)**2
    shoulder&=edge>.82
    shoulder[17:23,59:66]=False
    shoulder[76:82,24:29]=False
    # The western shoulder has more firs. Leave small rocky glades.
    opening=np.sin(x/4.2+y/5.1)+np.cos(x/6.4-y/3.5)+.21*np.cos(y)
    shore=shoulder & (opening<1.48)
    scatter(p,pic,shore,snow=winter,baked=True)
    if not winter:
        group=(distance>1.7)&(edge>.82)&(opening>=1.48)
        for y,x in zip(*group.nonzero()):
            x=int(x);y=int(y)
            n=speckle(x,y,337)
            if n%5:continue
            flower=groves.floret(1,n%4)
            pic.alpha_composite(flower,(x*16,y*16))
