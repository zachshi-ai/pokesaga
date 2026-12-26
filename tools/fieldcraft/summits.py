"""Mountain interiors and the two sides of the same rock face."""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage

from .native import street,coords
from .tiles import speckle
from .neighbours import station
from .karst import chamber,daylight,steps,vein,lip,tooth,BEDROCK
from .vaults import side_arch,lintel,WALLS
from .caverns import tracks,exclude_void,drops


def escarpment(d,p,theme):
    # The path of pale handholds is obtained directly from the HM span.
    # Neither the bottom nor the top bank is part of the vertical wall.
    grid=np.array(p.data["physics"].get("climb",np.zeros_like(p.dry)))
    ink,night,shade,mid,rock,light,*_,vein=BEDROCK[theme]
    for x,y in sorted(coords(grid>0)):
        flag=int(grid[y,x])
        u=x*16;v=y*16
        def point(i,j):return (u+i,v+j) if flag==75 else (u+j,v+i)
        d.rectangle((u,v,u+15,v+15),fill=night)
        for j in (0,8):
            d.rectangle((u,v+j,u+15,v+j+6),fill=shade)
            d.line((u,v+j,u+15,v+j),fill=mid)
            for a in (1,11):
                d.line([point(a,j+6),point(a+3,j+6)],fill=rock,width=2)
            a=3 if j else 8
            d.line([point(a-1,j+5),point(a+5,j+5)],fill=ink,width=4)
            d.line([point(a,j+4),point(a+4,j+4)],fill=light,width=3)
            d.line([point(a,j+3),point(a+4,j+3)],fill=vein)


def setting(k,d):
    if k.endswith("_2"):
        d["spawn"]=[42,85]
        exclude_void(d,exclude=[(0,89)])
    else:
        if k.endswith("_3"):
            d["spawn"]=[7,16]
        exclude_void(d,single=True)


def fault(d,x,y,w,seed):
    """A cooling fissure with warm sections confined to bedrock."""
    pts=[]
    for j in range(0,w*16+1,4):
        z=speckle(seed,j//4,345)
        pts.append((x*16+j,16*y+z%7+(z//13)%4+j//15))
    if len(pts)<2:return
    for width,c in ((8,"#351f33"),(5,"#702e38"),(3,"#dd513b"),(1,"#ffd76b")):
        d.line(pts,fill=c,width=width,joint="curve")
    for i in range(3,len(pts)-1,4):
        u,v=pts[i];s=-1 if i%3 else 1
        d.line((u,v,u-5,v+5*s,u+1,v+7*s),fill="#bf4234",width=2)
        d.line((u,v,u-5,v+5*s),fill="#ff983d")


def crags(p,pic,theme):
    # Round the shoulders of thick walls. Don't spill a shadow into
    # narrow passages, climbing columns, water edges or cave openings.
    palette=BEDROCK[theme]
    d=ImageDraw.Draw(pic)
    depth=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    held=set(tuple(a["at"])for a in p.objects+p.warps)
    for x,y in sorted(coords((depth==2)|(depth==3))):
        if x<2 or x>=p.w-2 or y<2 or y>=p.h-2:continue
        seed=speckle(x//3,y//2,481)
        if seed%8>2:continue
        if any((x+i,y+j) in held for i,j in ((0,1),(0,-1),(0,0),(1,0),(-1,0))):continue
        z=speckle(x,y,842)
        u=16*x+7;v=16*y+8
        off=1 if depth[y,x]==3 else 0
        def render(points,c,line=None):
            d.polygon([(a+u,b+v)for a,b in points],fill=palette[max(0,c-off)],
                      outline=palette[max(0,line-off)] if line is not None else None)
        w=6+z%5;h=5+z//5%6;a=3-z//30%6
        render([(-w,3),(-w+3,-3),(a,-h),(w-1,-4),(w+2,2),(w,7),(-w+5,8)],2,1)
        render([(-w+1,2),(-w+4,-4),(a,-h+1),(a+3,-2),(w-3,0),(1,5),(-w+4,4)],3)
        render([(-w+2,1),(-w+4,-4),(a,-h+1),(-3,-2)],4)
        d.line((u+4,v+4,u+7,v+1),fill=palette[2-off])
        if z%7==3:d.line((u+1,v+1,u+3,v-2,u+6,v-3),fill=palette[5-off])
    for x,y in sorted(coords((depth==1)&~p.wet)):
        if x==0 or x>=p.w-1 or y==0 or y>=p.h-1:continue
        # Tiles with two adjacent open sides are rounded against the
        # floor colour, but the wall base stays inside the blocked cell.
        if (x,y)in held:continue
        for sx,sy in ((1,1),(-1,1),(1,-1),(-1,-1)):
            if not (p.dry[y+sy,x] and p.dry[y,x+sx] and p.dry[y+sy,x+sx]):continue
            u=16*x+(15 if sx==1 else 0);v=16*y+(15 if sy==1 else 0)
            d.polygon([(u,v),(u-4*sx,v),(u,v-4*sy)],fill=palette[7])
            d.line((u-5*sx,v,u,v-5*sy),fill=palette[2],width=2)


def basalt(p,pic):
    d=ImageDraw.Draw(pic)
    crags(p,pic,"lava")
    # Random texture is confined to hand picked pockets between paths,
    # never strewn across an open floor or a ledge.
    # Hot seams above the central switchback and the trainer ledge.
    for x,y,w in ((5,16,5),(13,18,13),(29,15,8),(60,17,6),(68,7,10),(74,20,9),(25,26,11),
                (7,26,7),(7,56,5),(17,51,6),(16,49,6),(24,37,8),(27,47,5),(57,35,7),
                (60,38,4),(71,46,6),(82,55,5),(77,32,4),(27,68,5),(33,79,6),
                (56,68,8),(69,72,11),(72,74,9),(19,82,7),(46,81,4)):
        if y+2<p.h and x+w<p.w and p.fixed[y-1:y+3,x-1:x+w+2].all():fault(d,x,y,w,p.salt)
    escarpment(d,p,"lava")
    for n in p.objects:
        x,y=n["at"]
        if p.fixed[y,x]:tooth(pic,p,"lava",x,y,100+x)
    for w in p.warps:
        x,y=w["at"]
        if w["trigger"]=="up":lintel(d,x,y,True,WALLS["rust"])
        else:daylight(d,x,y)


@street("sinnoh","stark_mountain_room_1 stark_mountain_room_2 stark_mountain_room_3","cave","cave",survey=setting)
def stark(p):
    tracks(p)
    if p.id.endswith("_1"):
        chamber(p,"lava",{},flights=[(8,18,8,21),(20,19,20,22),(32,18,32,21),(14,5,14,6)])
        def front(pic):
            basalt(p,pic)
            d=ImageDraw.Draw(pic)
            for x,y,w in ((2,19,4),(11,20,6),(23,21,6),(27,5,3)):
                if p.fixed[y-1:y+2,x-1:x+w+1].all():fault(d,x,y,w,p.salt)
        p.depth.append(front)
        for line in [[(20,29),(20,27),(17,24)],[(20,22),(20,17),(16,17),(25,16)],
                     [(27,16),(33,24),(28,13)],[(26,13),(6,7),(10,11)],[(12,11),(17,9)],[(19,9),(25,8),(17,2)]]:
            p.linking(line)
    elif p.id.endswith("_2"):
        chamber(p,"lava",{},flights=[(42,73,42,78),(42,81,42,83),(47,6,47,8)])
        p.depth.append(lambda pic:basalt(p,pic))
        for line in [[(42,86),(42,69),(21,65),(13,76),(51,76),(38,57),(49,48),(53,40),
                    (44,30),(42,15),(69,27),(74,15),(86,10),(55,3),(52,10)],
                    [(21,73),(19,73)],[(38,37),(38,43),(38,50)],[(69,36),(69,54)],
                    [(86,3),(91,3)],[(19,30),(11,43)],[(38,30),(42,30)],
                    [(40,15),(15,13),(28,12)],[(31,12),(52,3),(47,2)]]:
            p.linking(line)
    else:
        station(p,{"POLICEMAN_1":(5,12),"POLICEMAN_2":(9,12),"BUCK":(5,15)})
        chamber(p,"lava",{})
        def stone(pic):
            d=ImageDraw.Draw(pic)
            for x,y,w in ((3,4,2),(8,3,2),(1,8,2),(11,8,2)):fault(d,x,y,w,p.salt)
            for x,y in ((6,5),(8,5),(4,9),(10,9),(5,10),(9,10)):
                vein(d,x,y,"lava")
            u,v=7*16+8,8*16+8
            for i,c in ((20,"#8d483d"),(16,"#b65b3f"),(11,"#e28449"),(8,"#7f393b")):
                d.ellipse((u-i,v-i+2,u+i,v+i-2),outline=c,width=2)
            for x in (-16,16):d.ellipse((u+x-3,v-3,u+x+3,v+3),fill="#d8673d",outline="#f9bc6b")
            daylight(d,7,17)
        p.depth.append(stone)
        p.linking([(7,17),(7,14),(7,12),(7,9),(6,6)])
