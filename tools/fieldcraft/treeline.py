"""Short walks from trailhead to cave and the junctions in the woods."""
from PIL import ImageDraw
import numpy as np
from scipy import ndimage
from .tiles import speckle
from .relic import start
from .ascent import cairn,shrub
from .pastures import bale

VIEWS={
    "chargestone":(None,1.56,[[11,23,12,13,33,1.33],[12,29,14,9,35,1.42]]),
    "dragonspiral":((19,20),1.56,[[19,21,12,12,54,1.24],[18,29,11,10,18,1.31]]),
    "giant":(None,1.54,[[14,25,12,11,29,1.23],[18,15,9,9,8,1.39]]),
    "giant_chamber":(None,1.4,[[16,8,10,11,14,1.26],[16,19,10,8,41,1.26]]),
    "ranch":((13,25),1.6,[[13,25,13,13,24,1.29],[21,26,10,9,12,1.42]]),
    "pinwheel":((16,25),1.55,[[16,25,12,11,40,1.25],[23,11,16,10,18,1.22],
                                   [26,40,18,12,37,1.23],[47,50,13,12,18,1.29]]),
    "dreamyard":(None,1.55,[[15,26,12,11,23,1.27],[35,42,21,13,40,1.21],[36,16,18,12,42,1.24]]),
    "twist":((15,24),1.65,[[16,23,10,10,36,1.51],[18,15,11,11,14,1.52]]),
    "reverse":((9,19),1.55,[[11,16,14,13,43,1.3],[18,9,14,10,31,1.21],
                                  [43,17,11,9,51,1.33],[27,21,11,8,39,1.28]]),
    "seaside_cave":((8,18),1.51,[[9,18,12,15,32,1.33],[22,12,12,12,26,1.28],
                                  [14,34,13,11,17,1.28],[16,47,18,12,4,1.15]])}

def prepare(p):
    key=p.id[3:]
    if key not in VIEWS:return
    spot,zoom,views=VIEWS[key]
    if spot:start(p,spot)
    p.art["field_framing"]={"zoom":zoom,"views":views}
    if key=="ranch":
        p.depth.append(lambda pic:landing(pic,p))
    elif key=="giant_chamber":
        p.depth.append(lambda pic:frost(p,pic))
    elif key=="seaside_cave":
        p.depth.append(lambda pic:flotsam(p,pic))
    elif key=="dragonspiral":
        p.bed("iris",(9,23,10,23),(11,24,12,25),(24,22,25,23),(14,15,15,16))
        p.depth.append(lambda pic:markers(p,pic,[(19,16),(18,29),(20,29)]))
    elif key=="dreamyard":
        p.depth.append(lambda pic:remains(p,pic))
    elif key=="pinwheel":
        p.bed("mix",(14,11,17,12),(22,14,23,15),(9,23,12,24),(15,35,19,36),(34,44,37,46))
        p.depth.append(lambda pic:markers(p,pic,[(12,9),(17,23),(20,39),(19,54),(24,13)]))
    elif key in ("twist","chargestone","reverse","giant"):
        p.depth.insert(0,lambda pic:bluff(p,pic,key))
        if key=="twist":
            from .districts import notice
            notice(p,21,20,"矿场守则　沿山壁往北，到右侧的木梯上楼，再沿石壁往西找洞口。")
            p.linking([(15,24),(21,21)])
            p.bed("mix",(18,25,21,25),(12,23,12,23),(19,16,21,17))
            p.depth.append(lambda pic:markers(p,pic,[(15,24),(14,16),(21,11)],True))
        if key=="chargestone":
            p.depth.append(lambda pic:markers(p,pic,[(11,26),(7,28),(17,28)]))
        if key=="giant":
            p.bed("mix",(14,25,16,27),(11,29,13,30),(23,19,23,20),(20,18,22,19))
        if key=="reverse":
            p.depth.append(lambda pic:markers(p,pic,[(9,20),(18,20),(25,22),(38,18)],True))


def landing(pic,p):
    # These are two boarding platforms. The landing edges are kept
    # low enough to see the character when leaving the water.
    d=ImageDraw.Draw(pic)
    for side,x in ((1,17),(-1,24)):
        u=x*16;v=400
        d.rectangle((u,v,u+31,v+31),fill="#9a6046",outline="#633f3f")
        for j in range(1,31,5):
            d.rectangle((u+1,v+j,u+30,v+j+3),fill="#bb7952")
            d.line((u+1,v+j,u+30,v+j),fill="#e6af73")
            d.point((u+3,v+j+2),fill="#5e4646")
            d.point((u+28,v+j+2),fill="#5e4646")
        edge=u+(28 if side==1 else 3)
        for y in (401,429):
            d.rectangle((edge-3,y-7,edge+3,y+2),fill="#935947",outline="#563843")
            d.ellipse((edge-3,y-9,edge+3,y-5),fill="#ffd78f",outline="#6e4040")
            d.line((edge-2,y-2,edge+2,y-2),fill="#f1de98",width=2)
        for j in (11,17,23):
            b=v+j
            d.line((edge-3*side,b-1,edge,b+1,edge+3*side,b-1),fill="#e9ebbd")
            d.line((edge+5*side,b,edge+9*side,b+1,edge+12*side,b-1),fill="#b7f8e4")
        # Stylised surf mark over the planks.
        a=u+15
        d.ellipse((a-7,405,a+7,419),fill="#397095",outline="#fee6b1")
        for h in (411,414):
            d.line((a-4,h+1,a-2,h,a,h+1,a+2,h,a+4,h+1),fill="#cbffff",width=2)
    # Supplies rest behind the ends of the actual rail.
    for x,y in ((10,20),(25,21)):
        assert p.fixed[y,x] and not p.wet[y,x]
        bale(d,x,y)
    for x,y in [(13,23),(13,26),(13,29),(14,27)]:
        a=x*16+8;b=y*16+11
        d.ellipse((a-2,b-1,a+2,b+2),fill="#bd9054")
        for j in (-2,0,2):d.point((a+j,b-3),fill="#b88053")
    for x,y in [(11,29),(18,22),(26,29)]:
        assert p.fixed[y,x] and not p.wet[y,x]
        shrub(d,x,y)


def markers(p,pic,spots,rust=False):
    # Flat, worn field stones at forks. No prop over a person or stair.
    d=ImageDraw.Draw(pic)
    for x,y in spots:
        if (x,y) in p.reserved or not p.dry[y,x] or p.encounters[y,x]:continue
        u=x*16+8;v=y*16+8
        for j in (0,1,2):
            a=u+(-6,2,3)[j];b=v+(2,4,-3)[j]
            d.line((a-3,b+1,a+2,b+1),fill="#b08a60")
            d.line((a-2,b-1,a+2,b-1),fill="#f9e6b0")
            d.rectangle((a-3,b,a+3,b),fill="#d9a972" if rust else "#efd097")


def bluff(p,pic,key):
    d=ImageDraw.Draw(pic)
    depth=ndimage.distance_transform_edt(p.fixed)
    # Offset strata stop before the edge of the dry mask. Keep the lips
    # of the cliff exposed for the carved wall frieze drawn afterwards.
    for j,i in zip(*(p.fixed&(depth>2.9)&(p.land=="bluff")).nonzero()):
        x=int(i);y=int(j)
        n=speckle(x,y,84)
        u=x*16;v=y*16
        if n%5==2:
            d.line((u+2,v+7,u+8,v+7,u+12,v+4),fill="#ce865a",width=2)
            d.line((u+2,v+5,u+7,v+5),fill="#f6c386")
        elif n%5==0:
            for k in (1,2,3):
                a=u+n//(5+k)%12;b=v+(n*k)%11+2
                d.line((a,b,a+k,b),fill="#b97b50")
                d.line((a,b-1,a+k,b-1),fill="#edb678")
    ledges={"twist":[(6,7,11),(18,8,30),(26,12,30),(1,29,8)],
            "chargestone":[(9,15,15)],"giant":[(19,12,22)],
            "reverse":[(2,6,11),(21,8,30),(24,4,36),(42,6,52)]}
    for x0,y,x1 in ledges[key]:
        for x in range(x0,x1+1):
            if not p.fixed[y,x] or depth[y,x]<3:continue
            u=x*16;v=y*16+min(11,3*abs(x-(x0+x1)//2))
            d.line((u,v,u+15,v),fill="#f1b875",width=2)
            d.line((u,v+2,u+15,v+2),fill="#a15d44",width=3)
            d.line((u+1,v+4,u+4,v+6,u+14,v+6),fill="#c0784e")
        if p.fixed[y,x0]:shrub(d,x0,y)
    piles={"twist":[(11,16),(15,9),(24,14),(19,22)],"chargestone":[(7,21),(15,18)],
           "giant":[(9,24),(16,18),(21,14)],"reverse":[(13,11),(22,15),(27,9),(34,19)]}
    for x,y in piles[key]:
        if p.fixed[y,x] and p.fixed[y-1,x]:cairn(d,x*16+8,y*16+15)


def frost(p,pic):
    from .crater import crystal
    d=ImageDraw.Draw(pic)
    for x,y in [(10,2),(7,10),(12,12),(26,5),(25,16),(21,20),(14,22),(19,24),(9,25)]:
        if p.fixed[y,x] and not p.wet[y,x] and p.fixed[y-1,x] and not p.wet[y-1,x]:
            crystal(d,x*16+8,y*16+13,23,x%3)
    for j,i in zip(*p.wet.nonzero()):
        x=int(i);y=int(j)
        if (x,y) in p.reserved:continue
        n=speckle(x,y,35)
        if n%8:continue
        a=x*16+6+n%4;b=y*16+6+n%6
        # Snow-bright reflections rather than freestanding barriers.
        d.line((a-5,b+1,a-2,b,a+4,b),fill="#83ddef")
        d.line((a-3,b+2,a+2,b+2),fill="#659dc1")
        if n%3==0:
            d.line((a-1,b-2,a-1,b+1),fill="#e6ffff")


def flotsam(p,pic):
    d=ImageDraw.Draw(pic)
    for j,i in zip(*(p.dry&ndimage.binary_dilation(p.wet)).nonzero()):
        x=int(i);y=int(j)
        if (x,y) in p.ports|p.reserved or speckle(x,y,30)%4:continue
        u=x*16+8;v=y*16+9
        for k in (0,1):
            a=u+k*4;b=v-4*k
            d.ellipse((a-2,b-1,a+2,b+1),fill="#918d78",outline="#5b6f75")
            d.line((a-1,b-2,a+1,b-2),fill="#ddbe98")
    for x,y in [(5,16),(9,17),(9,21),(6,25),(15,23),(20,29),(16,40),(13,48)]:
        if not p.dry[y,x] or (x,y) in p.reserved:continue
        u=x*16+8;v=y*16+8
        for a,b in [(u-6,v+1),(u+1,v-3),(u+3,v+3)]:
            d.line((a-2,b,a+2,b),fill="#6b7777",width=2)
            d.line((a-1,b-1,a+1,b-1),fill="#adb3a8")


def remains(p,pic):
    d=ImageDraw.Draw(pic)
    for x,y in [(16,28),(24,28),(24,14),(36,13),(43,16),(31,26),
                (21,25),(27,12),(38,24),(47,12),(51,11),(32,16)]:
        if not p.dry[y,x] or p.step[y,x] or (x,y)in p.reserved or p.road[y,x]!="quay":continue
        u=x*16;v=y*16+5
        d.line((u,v-2,u+4,v+2,u+6,v+2,u+8,v+6,u+13,v+6),fill="#74766b")
        d.line((u+1,v-2,u+4,v+1,u+6,v+1),fill="#ded5bc")
        d.line((u+5,v+3,u+4,v+5,u+1,v+5),fill="#858354")
        d.line((u+11,v+5,u+14,v+3),fill="#5e8154",width=2)
    # The second yard follows old pipe foundations across open grass.
    for x,y in [(16,39),(22,45),(29,47),(33,40),(44,44),(45,46),(47,50),(43,47)]:
        if p.dry[y,x] and not p.step[y,x] and not p.road[y,x] and (x,y) not in p.reserved:
            u=x*16;v=y*16
            d.rounded_rectangle((u+1,v+4,u+14,v+12),2,fill="#918677",outline="#646257")
            d.line((u+3,v+5,u+11,v+5),fill="#cbb49c",width=2)
            for a in (u+4,u+10):d.point((a,v+9),fill="#573d3b")
            d.line((u+2,v+11,u-1,v+8),fill="#47815d",width=2)
