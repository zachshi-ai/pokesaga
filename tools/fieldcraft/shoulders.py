"""Round worn paths over local soil. The nearest four pixels to the
centre of a cell always keep their material. Rails, structures, grass
encounters, stone steps and water do not participate in the blend.
"""
import numpy as np
from scipy import ndimage
from PIL import Image
from .tiles import surface,GRASS,speckle


def rolling(p,im):
    if getattr(p,"interior",False):return None
    if hasattr(p,"region") and p.region not in ("kalos","alola","galar","armor","crown"):return None
    if hasattr(p,"region") and p.region=="kalos" and not p.rebuilt:return None
    # Respect the artist's hand-painted saturation in tunnels, peat,
    # the high snow pass and the overlaid maps of the first two regions.
    if p.id=="kalos_17":return None
    from_the_way=np.isin(p.road,["trail","dirt","snowpath","shell","claypath","mist"])
    if p.id in ("alola_haina","alola_haina_100"):
        from_the_way|=p.road=="dunes"
    if not from_the_way.any():return None
    ground=np.isin(p.land,sorted(GRASS|{"sand","dust","shingle","dunes","snow","drift","garden","yard","loam"}))
    if hasattr(p,"dry"):ground &= p.dry & (~p.step | getattr(p,"scree",False))
    else:ground &= p.tiles==0
    lane=ground&from_the_way
    # A roadway may cover a different bank. Only shape where two
    # participating materials actually touch on this level.
    turf=ground&(p.road=="")
    if not turf.any() or not lane.any():return None
    rim=(lane&ndimage.maximum_filter(turf,3))|(turf&ndimage.maximum_filter(lane,3))
    j,i=np.where(rim)
    if not len(j):return None
    near=ndimage.distance_transform_edt(~lane,return_distances=False,return_indices=True)
    # Resolve each tile jointly with its neighbours but reflect at hard
    # edges. Use integer pixels on the final contours, including bends.
    def blur(mask):
        return ndimage.gaussian_filter(mask.repeat(4,0).repeat(4,1).astype("float32"),2.2,mode="nearest")
    w=blur(lane)/np.maximum(.001,blur(lane|turf))
    # Use a texture per material and keep crumbs out of the step centre.
    ry,rx=np.mgrid[:16,:16]
    for y,x in zip(j,i):
        x=int(x);y=int(y)
        route=p.road[tuple(near[:,y,x])]
        base=p.land[y,x]
        if base==route:continue
        seed=speckle(x,y,p.salt)
        u=x*16;v=y*16
        a=rx+u;b=ry+v
        s=ndimage.map_coordinates(w,[(b-1.5)/4.,(a-1.5)/4.],order=1,mode="nearest")
        grit=((a//2*17+b//2*11+a*b//9)%19-9)*.0023
        s+=.047*np.sin((a+2*b)/29.)+.026*np.sin((2*a-b)/9.)+grit
        mid=(rx>=4)&(rx<12)&(ry>=4)&(ry<12)
        s[mid]=1 if lane[y,x] else 0
        tile=np.array(surface(base,seed%8))
        loose=np.asarray(surface(route,seed%8))
        tile[s>.46]=loose[s>.46]
        border=(s>.419)&(s<=.485)
        if route=="mist":
            tile[border]=[77,78,84]
            tile[(s>.49)&(s<.58)&(grit<-.005)]=[157,133,154]
        elif route in ("shell","dunes") or base in ("sand","dunes","drift","snow"):
            tile[border]=((tile[border].astype(np.uint16)+loose[border])//2).astype(np.uint8)
        else:
            tile[border]=np.array([187,162,99]) if route=="trail" else [164,132,89]
            # A bright fringe on the inside, in little flecks of gravel.
            tile[(s>.49)&(s<.56)&(grit<-.009)]=[245,219,148]
        im.paste(Image.fromarray(tile),(u,v))
    return rim
