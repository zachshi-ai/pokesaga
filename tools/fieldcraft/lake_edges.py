"""Lakeside terraces and wooded backdrops, in field-cell coordinates."""
import numpy as np
from scipy import ndimage
from PIL import Image

from .tiles import sprite, surface, speckle
from .boulevard import color_codes
from .groves import SPECIES, floret

# These 8x8 holes in the projected background have neither an entrance
# nor a way to the rest of the field. Keep their data for older saves.
GLADES={"verity_lakefront":(28,28),"valor_lakefront":(26,28),
        "acuity_lakefront":(18,20)}


def glade(p,im,key):
    ox,oy=GLADES[key]
    winter=key=="acuity_lakefront"
    mask=np.zeros_like(p.fixed)
    mask[oy:oy+8,ox:ox+8]=True
    perimeter=ndimage.binary_dilation(mask)&~mask
    assert not ((p.wet|p.dry)&perimeter).any()
    assert not any(mask[y,x]for x,y in p.ports|p.guests|{p.spawn} if p.inside((x,y)))
    kinds=("frost","birch","spruce") if winter else ("alder","linden","beech")
    for y in range(8):
        for x in range(8):
            q=speckle(x,y,p.salt)
            a,b=(ox+x)*16,(oy+y)*16
            edge=min(x,y,7-x,7-y)
            im.paste(surface(("snow" if edge>=2 else "drift") if winter else (
                         "fern" if edge<2 else "meadow"),q%8),(a,b))
            if not winter and (q%3==0 or y==4):
                im.alpha_composite(floret(q%3,2+q%3),(a,b))
    # Cluster trees in two lobes, leaving an irregular light well in the
    # middle. Nothing here displaces a travel or a quest marker.
    for x,y in [(1,1),(3,1),(5,1),(7,1),(1,3),(3,3),(7,3),(1,5),
                (6,5),(7,6),(1,7),(3,7),(5,7),(7,7)]:
        q=speckle(x,y,p.salt)
        img=sprite(SPECIES[kinds[q%3]])
        im.alpha_composite(img,((x+ox-1)*16,(y+oy+1)*16-48-q%5))


# Ground, sunlit paving, pink mortar, shadow joints. The pale vertical
# stair stripes, flowerpots and the handholds use separate swatches.
PAVING="""b6d0ca aec2b3 abacac d5d3d9 dee6e6 deeef0 cdcfda acbdc5
          96a4b4 dfccaa bdab8a f0dfbc d9c4a0 d5d3ae a9afc9 a19789 777888"""
GRASS="""73c5a4 a4d5c5 73cda4 41b483 57bdae 18a46a 6ca797 b0e39a 4fa574 decd83 e9d39b f6edba ede0a8"""


def terraces(p,im,key):
    south=key=="213"
    # The two halves are offset by exactly one 32-cell block.
    ox,oy=(0,64) if south else (32,0)
    scene,x,y=p.art["scene"]
    frame=Image.new("RGBA",im.size)
    frame.alpha_composite(sprite(scene),(x,y))
    frame.alpha_composite(im)
    code=color_codes(frame)
    stone=np.isin(code,[int(v,16) for v in PAVING.split()])
    turf=np.isin(code,[int(v,16) for v in GRASS.split()])
    yy,xx=np.indices((p.h,p.w))
    court=((xx>=54)&(xx<85)&(yy<=21) if south else
           (xx>=10)&(yy>=41)&(xx<=59)&((xx<55)|(yy>=49)))
    green=stone.reshape(p.h,16,p.w,16).mean((1,3))>.13
    paved=ndimage.binary_closing(green,np.ones((3,3)),border_value=0)
    land=court&(p.dry|p.fixed)&~p.step&~p.wet
    axis=land&((p.road=="promenade")|((p.road=="trail")&green))
    # Two connecting terraces in front of the upper suites.
    if south:
        axis|=land&(xx>=65)&(xx<=67)&((yy<=14)|(yy>=18))
    else:
        axis|=land&(xx>=49)&(xx<=50)&(yy>=43)&(yy<=55)
        axis|=land&(yy>=54)&(yy<=55)&(xx>=35)&(xx<=59)
    def big(m):return m.repeat(16,0).repeat(16,1)
    floor=big(land)&(stone|(turf&big(green|paved|axis)))
    if not south:
        floor|=big(axis)&np.isin(code,[0xe2e0cd,0xd4c49e,0xd7c593,0xefdc9c])
    # A continuous two-colour paving bond. Its joints continue over the
    # north/south map boundary. Keep the beds in the courtyard intact.
    v,u=np.nonzero(floor)
    x=u+ox*16;y=v+oy*16
    path=axis[v//16,u//16]
    tone=np.empty((len(x),3),dtype=np.uint8)
    q=(x+8*((y//8)%2))
    r=(q//16*17+y//8*31+x//163)%7
    shadow=(y%8==7)|(q%16==15)
    light=(y%8==0)|(q%16==0)
    for band,colors in [(~path,("9ca9a0","c5c6b8","d1d0bf","dedccd")),
                         (path,("b49b80","ddc397","e3cc9f","f3ddb4"))]:
        ink=np.uint8([list(bytes.fromhex(c)) for c in colors])
        sel=np.where(shadow,0,np.where(light,3,1+(r!=0)))
        tone[band]=ink[sel[band]]
    # A brass line runs inside each long edge of the middle walk.
    paved_lane=big(axis)
    edge=(ndimage.distance_transform_cdt(paved_lane)[v,u]==2)
    tone[edge]=[184,147,101]
    out=np.asarray(im).copy()
    out[v,u,:3]=tone
    out[v,u,3]=255
    im.paste(Image.fromarray(out))
