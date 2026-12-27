#!/usr/bin/env python3
"""Streamable artwork for the six disjoint mining areas in the supplied field."""
import base64
import json
from pathlib import Path
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from fieldcraft.tiles import speckle

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/"assets/visits"
MAP=ROOT/"content/platinum_native/maps/sinnoh_underground.json"
SWATCHES=[
    # outline / shadow / planes / highlight / earth / floor / dust
    "262337 393449 504157 6f5363 956976 bc9682 e9c4a1 725458 986f5e b68e72 dca479",
    "212536 303449 39465c 516377 678797 90b6bb c2ebe0 525668 7d7a7a a49588 ccb397",
    "242333 373248 483d50 604d5a 906553 b58065 e5aa78 745051 936556 b78363 e4ae74",
    "20283c 2e3748 444f59 5b6966 738974 9cb58a d9da9c 4f5754 70745f 8e8f6c b9ba8d",
    "242238 403552 5d4458 7b5563 9b706b ca9069 edbb7e 784f4d a06853 cc9163 ebbb84",
    "272238 363350 4a4563 665a77 8d6d87 b793a1 e1bbc1 705664 946962 b68c80 dfb092"]
DISTRICTS=["北岭矿脉","东部矿脉","中央矿脉","回音矿脉","西南矿脉","东南矿脉"]


def wall(d,side,seed,c):
    def brush(points,tone,ink=-1):
        d.polygon(points,fill=c[tone],outline=c[ink] if ink>=0 else None)
    d.rectangle((0,0,15,15),fill=c[1])
    k=seed%3
    brush([(0,0),(9,0),(12,4+k),(8,9),(0,7)],3,1)
    brush([(10,0),(15,0),(15,6),(9,9),(11,4)],2)
    brush([(1,1),(8,1),(9,3),(6,3),(4,5),(1,5)],4 if side else 2)
    brush([(0,9),(7,10),(11,8),(15,8),(15,15),(0,15)],2,1)
    brush([(3,10),(6,9),(9,11),(7,14),(1,14)],3)
    if side&1:
        d.line((0,0,15,0),fill=c[0])
        d.line((0,1,15,1),fill=c[5])
        d.line((0,2,15,2),fill=c[3])
    for sign in (1,-1):
        if side&(8 if sign==1 else 2):
            x=0 if sign==1 else 15
            a=x+sign
            d.line((x,0,x,15),fill=c[0])
            d.line((a,0,a,15),fill=c[5 if sign==1 else 2])
            d.line((a+sign,0,a+sign,15),fill=c[3 if sign==1 else 1])
    if side&4:
        d.rectangle((0,5,15,15),fill=c[0])
        for a,b,q in ((0,6+k,1),(7+k,15,-1)):
            brush([(a,5),(a+2,4),(b-2,4),(b,6),(b-1,13),(a+2,14),(a,12)],4,0)
            brush([(a+1,7),(a+3,7),(b,6),(b-1,11),(a+2,13)],3)
            d.line((a+1,5,a+4,4,b-1,5),fill=c[6])
            d.line((a+1,6,b-1,6),fill=c[5])
            d.line((a+1,10,a+3,12,b-1,9),fill=c[2])
            if (seed+q)%4==0:d.point((b-2,7),fill=c[6])
    if side==0:
        d.line((0,0,15,0),fill=c[1])
        d.line((0,1,0,15),fill=c[1])
        if seed%2:
            d.line((1,6,4,4,7,5),fill=c[2])
            d.line((10,12,14,10),fill=c[3])


def sand(d,edge,seed,c):
    d.rectangle((0,0,15,15),fill=c[9])
    if edge&1:
        d.rectangle((0,0,15,2),fill=c[7])
        d.line((0,3,15,3),fill=c[8])
        for x in range(0,16,4):
            d.line((x,4,x+2,4),fill=c[8])
    if edge&4:d.line((0,15,15,15),fill=c[8])
    if edge&2:d.line((15,0,15,15),fill=c[8])
    if edge&8:d.line((0,0,0,15),fill=c[8])
    for k in range(3+seed%3):
        q=speckle(k,seed,14)
        u,v=q%15,5+(q//23)%10
        d.line((u,v,u+q%2,v),fill=c[8 if q%5 else 10])
    if seed%4==1:
        px=2+seed%5
        d.line((px,10,px+2,8,px+5,9,px+6,11),fill=c[7])
        d.line((px+1,9,px+4,9),fill=c[10])
        d.line((px+2,10,px+5,10),fill=c[8])
        d.line((px-1,12,px+6,12),fill=c[8])


def tileset():
    atlas=Image.new("RGB",(256,16*(len(SWATCHES)*4+4)),"#110f23")
    for zone,swatch in enumerate(SWATCHES):
        c=["#"+v for v in swatch.split()]
        for i in range(64):
            n=zone*64+i
            pic=Image.new("RGB",(16,16))
            (wall if i<32 else sand)(ImageDraw.Draw(pic),i%16,n,c)
            atlas.paste(pic,(i%16*16,n//16*16))
    # Avoid stamping the same small pebble across the whole face.
    for zone,swatch in enumerate(SWATCHES):
        c=["#"+v for v in swatch.split()]
        for i in range(8):
            pic=Image.new("RGB",(16,16))
            sand(ImageDraw.Draw(pic),0,zone*13+i,c)
            n=len(SWATCHES)*64+1+zone*8+i
            atlas.paste(pic,(n%16*16,n//16*16))
    atlas.save(ART/"excavation.png",optimize=True)


def layout(src):
    """Find the largest six caverns independently of room numbering.
    Old wireless secret-base slots remain separate. Do not tunnel through
    them or invent a teleport to another area in the player's save.
    """
    floor=np.asarray(src["physics"]["collision"])==0
    zones,count=ndimage.label(floor)
    caves=np.flatnonzero(np.bincount(zones.ravel())>500)
    caves=caves[caves!=0]
    assert len(caves)==len(DISTRICTS)
    distance,nearest=ndimage.distance_transform_edt(~floor,return_indices=True)
    y,x=np.indices(floor.shape)
    choice=((x*10007)^(y*1013)^((x+97)*y*59))%23
    walk_edge=np.zeros_like(zones)
    face=np.zeros_like(zones)
    for i,(dy,dx) in enumerate(((1,0),(0,-1),(-1,0),(0,1))):
        around=np.roll(floor,(dy,dx),(0,1))
        walk_edge|=(~around&floor).astype(int)<<i
        face|=(around&~floor).astype(int)<<i
    theme=np.zeros_like(zones)
    entries=[]
    for j,cave in enumerate(caves):
        space=zones==cave
        theme[zones[tuple(nearest)]==cave]=j
        y0,x0=np.nonzero(space)
        # In every area put the hoist next to a long wall. Stand a step
        # away from the first dig. Leave the whole south aisle passable.
        inside=ndimage.minimum_filter(space.astype(np.uint8),size=(3,11))
        possible=inside.astype(bool)&np.roll(~floor,2,0)&np.roll(~floor,(2,-2),(0,1))
        ya,xa=np.nonzero(possible)
        near=(245,240) if j==2 else (float(x0.mean()),float(y0.mean()))
        best=np.argmin((xa-near[0])**2+(ya-near[1])**2)
        a,b=int(xa[best]),int(ya[best])
        # Ore shows on actual vertical faces, never a square of the path.
        vein=(np.roll(space,-1,axis=0)&~floor)&(face==4)
        veins=[(a,b-2)]
        ys,xs=np.nonzero(vein)
        for k in np.argsort((xs*887+ys*2827)%11041,kind="stable"):
            i,h=int(xs[k]),int(ys[k])
            if abs(i-a)+abs(h-b)<15:continue
            if all(abs(i-u)+abs(h-v)>27 for u,v in veins):
                veins.append((i,h))
        # The minimap shows the actual tunnel shape including 4-cell turns.
        hue=SWATCHES[j].split()
        mini=Image.new("RGBA",(480,480))
        mini.paste("#"+hue[3],mask=Image.fromarray((ndimage.binary_dilation(space,iterations=2)*255).astype(np.uint8)))
        mini.paste("#"+hue[10],mask=Image.fromarray((space*255).astype(np.uint8)))
        name="diagram_%d.png"%j
        bbox=(int(x0.min())-3,int(y0.min())-3,int(x0.max())+4,int(y0.max())+4)
        mini.crop(bbox).save(ART/name,optimize=True)
        entries.append(dict(name=DISTRICTS[j],spawn=[a,b],guide=[a-3,b],sites=veins,origin=bbox[:2],
                            diagram="res://assets/visits/"+name))
    # Each cell is streamed independently using one 256-pixel-wide atlas.
    ids=theme*64+np.where(floor,32+walk_edge,face)+(choice%2)*16
    ids[(distance>4.5)]=len(SWATCHES)*64
    ids[~floor&(distance>2)&(distance<=4.5)&(choice%4!=0)]=len(SWATCHES)*64
    inner=floor&(walk_edge==0)
    ids[inner]=len(SWATCHES)*64+1+theme[inner]*8+choice[inner]%8
    return entries,ids.astype("<u2")


def equipment():
    # Four frames per hardness, exposed holes through uncut rock.
    sheet=Image.new("RGBA",(4*48,4*26))
    ramps=["18212b 29333b 354148 39474b 536061 8f9991",
           "6a4630 92603d b57c45 d29e5a e7b864 ffe3a3",
           "4b3440 74463c 985944 b97751 d39560 edc382",
           "31273c 493949 594957 785a61 96766d c59e83"]
    for grade,ramp in enumerate(ramps):
        c=["#"+v for v in ramp.split()]
        for variant in range(4):
            block=Image.new("RGBA",(48,26),c[0])
            d=ImageDraw.Draw(block)
            q=grade*7+variant*3
            d.rounded_rectangle((1,1,46,24),2,fill=c[1])
            if grade==0:
                for j in range(6):
                    u=4+speckle(j,q)%41
                    v=16+speckle(q,j)%6
                    d.polygon([(u-2,v),(u,v-3),(u+2,v),(u,v+1)],fill=c[2],outline=c[0])
                d.line((3,1,44,1),fill=c[2])
                sheet.alpha_composite(block,(48*variant,0))
                continue
            # Broken courses, crisply bevelled top faces, rough fractures.
            for j in range(0,23,9):
                a=-int(speckle(j,q)%11)
                while a<45:
                    k=speckle(j,a,q)
                    b=a+10+k%12
                    v=j+k//17%4
                    w=v+9+k//43%3
                    edges=[(a,v+2),(a+3,v),(b-3,v),(b,v+3),
                           (b-1,w-2),(b-4,w),(a+2,w),(a,w-4)]
                    d.polygon(edges,fill=c[3],outline=c[1])
                    d.polygon([(a+2,w-3),(b-2,w-5),(b-2,w-2),(b-4,w-1),(a+2,w-1)],fill=c[2])
                    d.line((a+1,v+3,a+3,v+1,b-3,v+1),fill=c[4])
                    d.line((a+3,v+2,a+6,v+1),fill=c[5])
                    if k%3:
                        u=a+3+k%5
                        d.line((u+3,v+1,u,v+4,u+2,v+5,u+1,w-2),fill=c[2])
                    a=b
            for j in range(12):
                u,v=3+speckle(q,j)%42,4+speckle(j,q)%17
                d.point((u,v),fill=c[5 if j%3==1 else 1])
            d.rounded_rectangle((0,0,47,25),3,outline=c[0],width=2)
            d.line((3,2,44,2),fill=c[4])
            d.line((2,23,45,23),fill=c[1])
            for k in range(grade):
                x=34+4*k
                d.line((x,21,x+1,18),fill=c[0],width=3)
                d.line((x,20,x+1,18),fill="#ffebaa",width=1)
            sheet.alpha_composite(block,(48*variant,26*grade))
    sheet.save(ART/"rock_face.png",optimize=True)
    # An entrance lamp on a timber prop. This lives on the wall, never on
    # an occupied cell. It makes a freshly descended ladder easy to find.
    light=Image.new("RGBA",(16,32))
    d=ImageDraw.Draw(light)
    d.rectangle((4,5,11,31),fill="#895036",outline="#382433")
    for x in (5,9):
        d.line((x,6,x,30),fill="#cc8143")
    for y in (6,24):
        d.rectangle((3,y,12,y+3),fill="#737080",outline="#3e354c")
        d.line((4,y+1,9,y+1),fill="#cba784")
    d.rectangle((0,3,15,7),fill="#82503a",outline="#412b32")
    d.line((2,4,13,4),fill="#dda05b")
    d.line((8,7,8,12),fill="#e4bb6d",width=2)
    d.ellipse((1,8,15,24),fill="#fcb34948")
    d.rectangle((4,12,11,21),fill="#ff9b42",outline="#503335")
    d.rectangle((5,14,10,19),fill="#ffdf6c")
    d.rectangle((6,15,9,18),fill="#ffffcf")
    d.line((5,11,10,11),fill="#453440")
    light.save(ART/"brace.png",optimize=True)


def main():
    ART.mkdir(exist_ok=True)
    data=json.loads(MAP.read_bytes())
    entries,ids=layout(data)
    tileset()
    equipment()
    data["excavation_zones"]=entries
    data["spawn"]=entries[2]["spawn"]
    props=[]
    for area in entries:
        a,b=area["spawn"]
        assert data["physics"]["collision"][b-2][a+2]
        props.append(["res://assets/visits/brace.png",a+2,b-2,[8,32]])
    data["hoenn_art"]={"s":data["size"],"p":props,
        "biome":"cave","site_atlas":"res://assets/visits/excavation.png",
        "t":base64.b64encode(zlib.compress(ids.tobytes(),9)).decode()}
    MAP.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n")
    for z in entries:print(z["name"],z["spawn"],len(z["sites"]),"sites")


if __name__=="__main__":main()
