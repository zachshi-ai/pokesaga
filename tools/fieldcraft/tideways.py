"""Open water across Unova's connected coasts, aligned in field coordinates."""
from functools import lru_cache
import json
from scipy import ndimage

import numpy as np
from PIL import Image,ImageDraw

from . import estuaries
from .tiles import sprite,speckle
from .boulevard import color_codes
from .native import local


def charts(era):
    return (
        {"17":(0,0),"18":(-64,0),era+"_zone_238":(32,0)},
        {"undella":(0,0),"14":(-32,32),era+"_zone_240":(64,-32),
         "13":(-64,-128)},
        {"21":(0,64),"22":(-64,0),"humilau":(0,0)},
        {"pwt":(0,64),"driftveil":(0,0)},
        {"20":(0,32),"ranch":(0,0)}
    )


# Swatches of open water only. An anchor, tower, reed or deep dive
# site still keeps its own texture even inside a Surf cell.
SURFACE=[int(ink,16) for ink in """
    55a9d3 4d97ca 437fba 4a8bc2 3c74b3 68c0d4 396bae 7fd6d7
    527da8 68a2c5 a2dcef 3160aa 3f7bb9 478cd6 64a4e1 6abdc5
    95cdd8 5998d2 81bfb8 82addb 488aca 4db2d4 469ed0 3d8aac 468eca 5bc9d1
    356e97 76d8d1 66b7dd 7abdde 669fe1 5074b2 63a4e1 3e73b7 5d8bc2
""".split()]


def mask(m):
    from .berths import hulls
    water=np.array(m["physics"]["water"],bool)
    for i,j in hulls(m.get("unova_era","")+"_"+m["id"][6:]):water[j,i]=False
    # The fast-current cell is crossed in a single jump, so the
    # collision field deliberately leaves a gap inside each loop.
    for x,y,_,_ in m["hoenn_art"].get("tidal_lanes",[]):water[y,x]=True
    return water


@lru_cache(None)
def sound(era,n):
    group=charts(era)[n]
    fields=[]
    for name,(x,y) in group.items():
        m=json.loads(local(era,name).read_bytes())
        fields.append((x,y,mask(m)))
    left=min(x for x,y,g in fields)
    top=min(y for x,y,g in fields)
    right=max(x+g.shape[1] for x,y,g in fields)
    bottom=max(y+g.shape[0] for x,y,g in fields)
    wet=np.zeros((bottom-top,right-left),bool)
    # The laboratory sits *inside* the empty northeast quadrant of
    # Route 17. Fill that quadrant exactly once, irrespective of order.
    for x,y,g in fields:
        v=y-top;u=x-left
        wet[v:v+g.shape[0],u:u+g.shape[1]]|=g
    return np.pad(wet,estuaries.PAD,mode="edge"),left,top


def shore(p,im):
    name=p.data["id"][6:]
    if p.region=="bw" and name=="driftveil":return
    for n,group in enumerate(charts(p.region)):
        if name in group:break
    else:return
    a,b=group[name]
    water=mask(p.data)
    pad=estuaries.PAD
    grid,l,t=sound(p.region,n)
    x=a-l;y=b-t
    wet=grid[y:y+p.h+2*pad,x:x+p.w+2*pad].copy()
    # When re-baking a coast, the new surf topology takes precedence.
    wet[pad:pad+p.h,pad:pad+p.w]|=water
    layer=Image.new("RGBA",im.size)
    # Some beaches use the underlying tile atlas for large stretches
    # of open water. A transparent scenery pixel still has a material.
    from .native import atlas_indices
    indices=atlas_indices(p.art)
    bank=sprite("res://assets/unova/tiles.png")
    for j,i in zip(*np.nonzero(indices)):
        tile=int(indices[j,i])
        u,v=tile%16*16,tile//16*16
        layer.alpha_composite(bank.crop((u,v,u+16,v+16)),(int(i)*16,int(j)*16))
    if "scene" in p.art:
        key,u,v=p.art["scene"]
        layer.alpha_composite(sprite(key),(u,v))
    layer.alpha_composite(im)
    if name=="14":water[2:,:]=False  # the green river feeds three separate falls
    colors=color_codes(layer)
    ink=np.isin(colors,SURFACE)
    if n==1:
        ink|=np.isin(colors,[0x7598c3,0x9ad5ea,0x446993,0x89cfed])
    expand=lambda g:np.repeat(np.repeat(g,16,0),16,1)
    live=expand(water)
    levels=estuaries.soundings(p,wet)
    if name=="14":
        # Old north edge had two pixels of turf all along the Surf lane.
        ink[:4]|=live[:4]
    if n in (1,2,3):
        # Paint sea beyond the outer reefs with the same palette. Deep
        # water is scenic, never a route around the visible rock line.
        ocean=ink.reshape(p.h,16,p.w,16).sum((1,3))>80
        if name=="14":ocean[2:,:]=False
        if name in ("pwt","driftveil"):
            # The blue water between the buoys, under a bowsprit and
            # beyond the harbour limit belongs to this same inlet.
            # Only recolour the three old wave inks off the Surf grid.
            outside=~live
            if name=="driftveil":outside[46*16:]=False
            else:outside[:21*16]=False
            waves=np.isin(colors,[0x3160aa,0x3f7bb9,0x478cd6])
            ink[outside]=waves[outside]
            ocean|=waves.reshape(p.h,16,p.w,16).any((1,3))
        shelf=expand(ocean&~water)
        if name=="14":ink[:4]|=shelf[:4]
        if name=="undella":
            # Leave the white edge of the seawall, replace the old
            # rectangular patches of shallow water below it.
            wet_ink=np.isin(colors,[0x6abdc5,0x95cdd8,0x64a4e1,0xb6d0ca,0x96a4b4])
            ink[17*16:]|=wet_ink[17*16:]
        # Distance increases again on the seaward side of the rocks.
        # Both depths meet at the same strip of foam.
        relief=estuaries.soundings(p,~wet)
        levels=np.where(shelf,relief,levels)
        live|=shelf
    from .berths import edge_water
    area=live&ink
    if name in ("pwt","driftveil"):
        # Keep a boat cleat or a mooring post intact on the scenic side.
        edge_water(name,p.region,ink)
        area|=expand(water)&ink
    assert area.any(),p.id
    estuaries.paint(im,area,levels,a,b,river=n==4)
    if name.endswith("_zone_240"):sandbar(p,im)


def sandbar(p,pic):
    """The sandbar is dry. Trace a strand around its actual walkable
    contour, including the one-tile tongue between two southern rocks."""
    l,t,r,b=13,43,25,57
    dry=p.dry[t:b,l:r]
    assert dry.sum()==62 and dry[1,1] and dry[12,6]
    alpha=np.repeat(np.repeat(dry,16,0),16,1)
    distance=ndimage.distance_transform_edt(alpha)
    outside=ndimage.distance_transform_edt(~alpha)
    # Round the corners by up to five pixels, keeping all cell centres.
    y,x=np.mgrid[:alpha.shape[0],:alpha.shape[1]]
    score=ndimage.gaussian_filter(distance-outside,3.2)
    rim=score+1.1*np.sin(x/6+y/9)+.8*np.sin(y/4+x/11)
    band=np.digitize(rim,[-3,-2,0,1,3,5,7,12])
    swatch=["#72c9d6","#89d5db","#c7f7ea","#fffde2","#d8b981","#eed09b","#f6dea0","#fff0bb","#fff3c4"]
    colors=np.array([list(bytes.fromhex(c[1:]))+[255] for c in swatch],np.uint8)
    patch=colors[band]
    patch[rim<-3,3]=0
    pic.alpha_composite(Image.fromarray(patch),(16*l,16*t))
    d=ImageDraw.Draw(pic)
    for x,y in zip(*np.where(dry.T)):
        u=int((x+l)*16);v=int((y+t)*16)
        seed=speckle(x+l,y+t,62)
        for i in range((seed%3)+1):
            a=u+4+speckle(x,i,seed)%8;w=v+4+speckle(i,y,seed)%9
            d.line((a,w,a+1,w),fill="#eada9b")
            d.line((a,w-1,a+1,w-1),fill="#fffbde")
    for x,y in [(14,45),(17,44),(16,48),(18,50),(22,52)]:
        if not p.dry[y,x]:continue
        a=x*16+6;v=y*16+9
        d.polygon([(a-4,v-1),(a-2,v-3),(a+2,v-3),(a+4,v-1),(a+2,v+2),(a-2,v+2)],
                  fill="#fff7df",outline="#c77e6a")
        d.line((a-2,v-1,a,v+1,a+2,v-1),fill="#e8b69d")
    for x,y in ((15,46),(19,48),(21,51)):
        a=x*16+9;v=y*16+7
        for dx,dy in ((0,-5),(5,-1),(3,4),(-3,4),(-5,-1)):
            d.line((a,v,a+dx,v+dy),fill="#cf8453",width=3)
            d.line((a,v,a+dx,v+dy),fill="#fda65a")
        d.point((a,v),fill="#ffe776")
    # A tide staff and driftwood support the direction board on solid
    # ground. They do not consume any of the 62 walkable cells.
    x=20*16;y=54*16
    for a,v in [(x+8,y+6),(x+19,y+5),(x+12,y+11),(x+4,y+9),(x+23,y+10)]:
        d.ellipse((a-7,v-5,a+6,v+5),fill="#946952",outline="#663e38")
        d.line((a-4,v-2,a-1,v-4,a+4,v-3),fill="#ceab77",width=2)
    d.rectangle((x+20,y-8,x+23,y+7),fill="#9b5949",outline="#634152")
    for i in range(-7,6,5):d.line((x+21,y+i,x+22,y+i),fill="#fff49d",width=2)


def swimmers(p):
    """No trainer may occupy a landing in the current or any take-off.
    Restore swimmers missing a projected point to their source water cell
    unless another arrival depends on it. Dialogue IDs and teams persist.
    """
    occupied=set(p.ports)|p.arrivals|{p.spawn}
    for r in p.warps:
        if r.get("water_current"):occupied.add(tuple(r["to"]["at"]))
    adjacent={("bw_17",0):(10,53),("bw_17",4):(13,25),("b2_17",5):(14,24)}
    for row in p.data["unova_cast"]:
        if row["model"] not in (40,41):continue
        i=row["local_id"]
        nominal=tuple(a-b for a,b in zip(row["source_at"],p.data["unova_origin"]))
        x,y=adjacent.get((p.id,i),nominal)
        if (x,y)!=nominal:assert nominal in occupied,nominal
        assert p.wet[y,x] and (x,y) not in occupied and not p.fixed[y,x],(p.id,i,x,y)
        occupied.add((x,y))
        row["at"]=[x,y]
        p.reserved.add((x,y))


def outer_sea(im,p):
    a,b=charts(p.region)[2]["humilau"]
    water,left,top=sound(p.region,2)
    x=a-left;y=b-top
    grid=np.pad(water,((3,0),(0,0)),mode="edge")
    # Project the shallows of the piers into the first three rows.
    wet=grid[y:y+3+2*estuaries.PAD,x:x+p.w+2*estuaries.PAD]
    from types import SimpleNamespace
    depth=estuaries.soundings(SimpleNamespace(h=3,w=p.w),wet)
    estuaries.paint(im,np.ones((48,p.w*16),bool),depth,a,b-3)
    d=ImageDraw.Draw(im)
    for x in range(p.w):
        k=speckle(x,11,22)
        u=x*16+7;v=26+k%10
        r=5+k%3
        d.ellipse((u-8,v-3,u+8,v+6),fill="#bbf3e4")
        d.ellipse((u-7,v-4,u+7,v+4),fill="#3d90ac")
        d.polygon([(u-r,v),(u-4,v-r),(u+1,v-r-2),(u+5,v-4),(u+r,v+1),(u+1,v+3)],
                  fill="#687894",outline="#314d68")
        d.line((u-r+3,v-1,u-2,v-r,u+2,v-r),fill="#b6bcbe",width=2)
        d.line((u-2,v,u+3,v-1),fill="#445571")
