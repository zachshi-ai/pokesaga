"""Allow footprints only on soft ground that is actually visible.

The base terrain may extend underneath a plank bridge, a dune staircase
or a cut scene. Check the painted surface as well as the walking grid.
"""
import numpy as np
from .plan import pack

SURFACES={"sand_path":("sand","dunes","shell"), "snow_path":("snow","drift","snowpath")}


def record(p,image):
    art=p.data["hoenn_art"]
    # The northern ski trail derives its mask from the snow underneath
    # the preserved trees and stone cliffs, not the generic ground paint.
    if getattr(p,"ski_field",False):return
    for name in SURFACES:art.pop(name,None)
    if p.indoor or getattr(p,"interior",False):return
    if hasattr(p,"dry"):
        floor=p.dry & ~p.step
    else:
        floor=p.tiles==0
    if not floor.any():return
    for row in p.warps:
        x,y=row["at"]
        if p.inside((x,y)):floor[y,x]=False
    for key in ("ice","slide","bridge","ledge","waterfall","climb","grass","water"):
        col=p.data.get("physics",{}).get(key) if hasattr(p,"dry") else None
        if col is not None and np.shape(col)==floor.shape:floor &= ~np.asarray(col,bool)
    for x,y,*_ in getattr(p,"mats",[]):floor[y,x]=False
    # Kalos uses encounter cells for deep snow as well as tall grass.
    # Only the ridden powder accepts hoof marks, never the rocky pass.
    if p.data.get("kalos_ride")==473:
        floor |= p.dry & np.asarray(p.data["physics"]["saddle"],bool)
    material=np.where(p.road!="",p.road,p.land)
    pixels=None
    for name,family in SURFACES.items():
        use=np.isin(material,family)&floor
        if not use.any():continue
        if pixels is None:pixels=np.asarray(image.convert("RGBA")).reshape(p.h,16,p.w,16,4)
        j,i=np.nonzero(use)
        # Ignore the soft perimeter of adjoining tiles. This especially
        # matters inside the white basin, where the outer path thaws.
        r,g,b,a=pixels[j,3:13,i,3:13].mean((1,2)).T
        if name=="sand_path":visible=(r>167)&(r>=g-4)&(r-b>34)&(g>128)
        else:visible=(b>=187)&(g>=162)&(r>=142)&(b>=r-3)&(b>=g-5)
        use[j,i]=visible&(a>216)
        if use.any():
            art[name]=pack(np.packbits(use,bitorder="little").tobytes())
