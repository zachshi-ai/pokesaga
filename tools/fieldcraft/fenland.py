"""The Icirrus outskirts.

Deep pools, soft mud and grass have different traversal and encounter
rules. Draw each from its own movement mask. Existing actors, the push
puzzle and the ledge are deliberately excluded from new bank plantings.
"""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage

from .native import coords
from .tiles import sprite,speckle,surface
from .plan import cells
from .meadows import verge,sign
from .districts import district,rail,fixture,notice,local
from .riverways import checkpoint
from .east_unova import neighbors
from .habitation import each
from .trailers import streams
from .quays import medallion

INK="#3f3b4e"
BARK="#84604b"
BROWN="#b68256"
GOLD="#f6ce85"
PALE="#fff4cf"


def shoal(p):
    # Distinct from the Icirrus snow ramps. The banks frost over in
    # winter, but open water and dark footprints retain their meaning.
    p.data["unova_drifts"]={"steps":[],"landings":[],
        "layers":[["res://assets/street_layers/"+p.id+"-snow.png",0,0]]}
    wading(p)


def wading(p):
    # The grasses of Route 8 and Icirrus are knee-deep. Keep their
    # encounter flag, leave clear blue to pools that actually need Surf.
    shallow=p.encounters & p.dry
    ponds=p.wet
    banks=~(shallow|ponds)
    streams(p,open_banks=[])
    def paint(pic):
        for x,y in sorted(coords(shallow)):
            i=x*16
            j=y*16
            k=speckle(x,y,p.salt)
            d=ImageDraw.Draw(pic)
            d.rectangle((i,j,i+15,j+15),fill="#67b39f")
            # Low current and partly submerged vegetation. The bank of
            # a deep pond is picked up by the seam in streams().
            for m in range(2):
                a=i+1+speckle(x,y,m)%6
                b=j+3+7*m+k%3
                d.line((a,b,a+3,b,a+5,b-1,a+8,b-1),fill="#9dd6b9" if (k+m)%3 else "#4b9a88")
            for v,u in [(0,-1),(0,1),(-1,0),(1,0)]:
                if not (0<=x+v<p.w and 0<=y+u<p.h and banks[y+u,x+v]):continue
                def at(offset,inset):
                    if v:return (i+inset if v<0 else i+15-inset,j+offset)
                    return (i+offset,j+inset if u<0 else j+15-inset)
                for r,c in enumerate(["#81bf70","#629957","#bddc91"]):
                    d.line([at(0,r),at(15,r)],fill=c)
                d.line([at(6,3),at(11,3)],fill="#d7e7af")
            if k%4==2:
                for a,b,w in [(7,10,4),(11,7,2)]:
                    d.ellipse((i+a-w,j+b-2,i+a+w,j+b+2),fill="#80c25e",outline="#44895d")
                    d.line((i+a-1,j+b-1,i+a+1,j+b-1),fill="#d5e982")
            if k%5 in (0,1):
                a=i+5+k%4
                v=j+13
                d.ellipse((a-5,v-2,a+5,v+1),fill="#478e79")
                for x1,y1 in [(-5,-7),(-2,-4),(0,-9),(3,-6),(4,-8)]:
                    d.line((a,v,a+x1,v+y1),fill="#397e59",width=2)
                    d.line((a,v-2,a+x1,v+y1-1),fill="#99ce68")
                if k%3==0:d.line((a,v-11,a,v-8),fill="#9d5b38",width=2)
        for x,y in sorted(coords(ponds)):
            if speckle(x,y,p.salt)%7:continue
            a=x*16+7
            b=y*16+8
            d=ImageDraw.Draw(pic)
            d.line((a-3,b+2,a+1,b+3,a+5,b+1),fill="#8cbcd0")
            d.line((a-5,b-1,a-1,b-2,a+3,b-2),fill="#bfdce1")
    p.depth.append(paint)


def arch(p,x,y,face):
    if (x,y) not in p.ports:raise ValueError((p.id,"missing arch"))
    # A gap in the canopy with a two-post frame, lit lanterns and a
    # visible exit on the centre line of the actual warp.
    def paint(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+12
        for l in range(-1,2):
            pic.paste(surface("lawn",2),((x+l)*16,y*16))
            if face=='up':pic.paste(surface('trail'),((x+l)*16,(y+1)*16))
        if face=="up":
            # Both corner tiles below the frame were part of the old
            # black tunnel shadow. Resurface the path and its grass bank.
            u2=(x+2)*16
            v2=(y+1)*16
            raw=sprite(p.art["scene"][0]).crop((u2,v2,u2+16,v2+16))
            mask=Image.new("L",(16,16))
            mask.putdata([255 if c[:3]==(65,65,57) else 0 for c in raw.getdata()])
            pic.paste(surface("lawn"),(u2,v2),mask)
            pic.paste(surface("lawn"),((x-1)*16,(y+1)*16))
        d.rounded_rectangle((u-12,v-27,u+11,v+2),6,fill="#224746",outline=INK)
        d.rectangle((u-8,v-14,u+7,v+1),fill="#223849")
        for sign in (-1,1):
            a=u+sign*15
            d.rectangle((a-3,v-24,a+3,v+2),fill=BARK,outline=INK)
            d.line((a-1,v-21,a-1,v),fill=BROWN,width=2)
            d.rectangle((a-4,v-3,a+4,v+2),fill="#9c9da2",outline=INK)
            d.rectangle((a-3,v-18,a+3,v-11),fill="#f9c168",outline=INK)
            d.line((a-1,v-16,a-1,v-13),fill=PALE,width=2)
        for dy in (-28,-23):
            d.rectangle((u-21,v+dy,u+21,v+dy+4),fill=BARK,outline=INK)
            d.line((u-19,v+dy+1,u+20,v+dy+1),fill=GOLD)
        d.rectangle((u-6,v-28,u+6,v-18),fill="#8daa4d",outline=INK)
        d.line([(u-3,v-21),(u,v-25),(u+3,v-21)],fill=PALE,width=2)
    p.depth.append(paint)
    medallion(p,x,y,face)


@district("bw b2","8")
def approach(p):
    verge(p,wood=False)
    # Remove the old giant terminal roof on the right. Its blank floor
    # formerly covered two thirds of the map height. The actual gate is
    # a single step at the end of the promenade.
    def grove(pic):
        uri,x,y=p.art["scene"]
        raw=sprite(uri)
        for t in range(10,32,2):
            for a in range(46,64,2):
                if not p.fixed[t:t+2,a:a+2].all():continue
                pic.paste(raw.crop((0,0,32,32)),(a*16,t*16))
        for x,y in sorted(cells(46,15,51,25)|cells(44,15,45,17)):
            if p.dry[y,x]:pic.paste(surface("lawn",speckle(x,y,7)%8),(16*x,16*y))
        for x,y in sorted(cells(46,19,52,21)|cells(47,18,50,22)):
            pic.paste(surface("promenade",speckle(x,y,7)%8),(16*x,16*y))
    p.depth.append(grove)
    shoal(p)
    checkpoint(p,52,20,"right",1)
    arch(p,41,5,"up")
    p.lane(3,(17,31),(17,29),(12,25),(12,20),(19,19),(25,19),(25,22),(33,20),(52,20))
    p.lane(2,(25,19),(25,16),(29,15),(29,10),(41,10),(41,6))
    p.lane(2,(41,7),(49,7))
    p.lane(2,(32,10),(32,6))
    p.lane(2,(37,20),(35,27))
    p.lane(2,(13,24),(11,23),(4,28))
    p.lane(2,(12,20),(6,20),(5,18),(5,16),(3,14),(3,8))
    p.lane(2,(12,13),(12,8),(14,8))
    p.lane(2,(12,12),(6,12),(6,15))
    p.lane(2,(41,20),(42,24))
    p.square("promenade",(46,19,52,21),(47,18,50,22))
    p.bed("iris",(14,26,16,27),(22,21,23,22),(44,24,46,25),(37,9,38,9))
    p.bed("mix",(26,23,27,24),(2,11,3,12),(4,29,5,29),(42,10,44,10))
    rail(p,"fence",(47,17,50,17),(47,23,50,23))
    fixture(p,"tree_compact",50,24)
    fixture(p,"tree_compact",47,24)
    fixture(p,"tree_compact",48,16)
    notice(p,15,30,"八号道路　浅绿色湿地可以步行，会遇到野生伙伴。深蓝色的水潭需要冲浪。")
    notice(p,26,18,"北边是雪花湿地。往东过两片浅滩，可以走到圆筒桥。")
    notice(p,39,8,"雪花湿地入口　西边有水鸟，东边有一座小岛。请把岸上的脚印留给观察员。")
    neighbors(p,{(32,25):("观察员","水面上冒出一圈小波纹，就知道它又潜到水底去了。"),
        (45,16):("巡护员","离开草滩先到栅栏边把鞋底的泥蹭掉。桥上的铁板很滑。")})
    if p.region=="bw":p.data.setdefault("unova_staging",{})["u1_bianca_8"]={"story":[48,21]}
    p.linking([(17,31),(12,25),(12,20),(21,19),(25,19),(29,14),(32,8),(41,6),
               (45,7),(25,18),(25,22),(33,20),(45,20),(51,20)])
    p.lane(2,(5,18),(5,15),(3,15),(3,11))
    p.lane(2,(12,12),(12,16),(12,20))
    p.lane(2,(20,13),(20,17),(19,19))
    p.lane(2,(30,21),(31,26),(34,25))
    p.lane(2,(18,14),(17,15))
    p.linking([(11,23),(4,28),(12,20),(3,15),(3,8),(6,13),(14,8)])
    p.sail((25,19),(20,13),(21,10),(17,14),(14,13),(11,16))
    p.sail((46,20),(37,21),(37,24),(35,26),(31,26))


@each([346])
def basin(p):
    from .relic import start
    start(p,(29,46))
    if p.region=="bw":
        p.data["unova_anchors"]["side1"]=[25,36]
        p.lane(1,(25,37),(27,37),k="trail")
    p.path="trail"
    p.base="lawn"
    p.land.fill("lawn")
    verge(p)
    shoal(p)
    # Keep the four-cell pit, the movable stone and a pushing lane
    # intact. The southern tip of the west pool still needs Strength
    # or a crossing on the water.
    p.existing((14,36,16,37))
    p.preserve((14,36,15,37))
    p.lane(3,(29,48),(27,46),(27,42),(27,32),(25,27),(17,26),(17,18),(20,14))
    p.lane(2,(29,48),(32,47),(43,47),(45,44),(45,41))
    p.lane(2,(30,46),(33,46),(39,42))
    p.lane(2,(41,47),(41,54),(44,55))
    p.lane(2,(27,44),(23,43),(22,41),(22,37),(16,37))
    p.lane(2,(22,36),(21,30),(26,30))
    p.lane(2,(26,31),(31,31))
    p.lane(2,(17,18),(12,17))
    p.lane(2,(20,14),(21,12),(24,10),(29,10),(29,17),(31,16))
    p.lane(2,(17,25),(29,26),(35,26),(38,27))
    p.lane(2,(38,27),(38,28))
    p.lane(2,(32,26),(32,20),(36,18),(36,13),(42,12))
    p.lane(2,(37,30),(42,30))
    p.lane(2,(38,28),(41,29),(41,31),(53,31),(53,34),(55,34),(55,36),(55,44),(48,46),(38,46),(31,47))
    p.lane(2,(17,47),(19,50),(15,53))
    p.lane(2,(8,46),(6,44))
    p.lane(2,(32,21),(32,19),(36,18))
    p.lane(2,(55,42),(54,42),(54,39),(55,39))
    p.lane(2,(22,17),(23,15))
    p.lane(2,(14,39),(14,41))
    p.lane(2,(7,43),(6,44),(6,47),(15,47),(15,53))
    p.lane(2,(16,44),(16,47))
    p.lane(2,(40,35),(44,35))
    p.lane(2,(49,37),(50,40),(54,40))
    p.lane(2,(28,16),(31,16),(30,17))
    p.lane(2,(42,49),(43,50))
    p.lane(2,(42,49),(42,46))
    p.linking([(29,48),(27,42),(22,41),(17,37),(22,36),(26,30),(17,26),(17,18),
               (20,13),(29,10),(31,16),(29,26),(32,25),(36,14),(41,12),(38,27)])
    p.linking([(29,48),(35,47),(45,44),(45,41),(48,46),(55,40),(47,31),(38,30)])
    p.sail((22,17),(24,15),(26,14),(29,15),(30,17))
    p.sail((14,39),(10,41),(7,43),(6,44),(12,44),(16,44),(15,50),(15,53))
    p.sail((32,46),(38,42),(40,36),(46,35),(50,35),(54,40),(50,46),(43,52))
    p.bed("iris",(23,32,24,32),(29,33,30,34),(22,46,24,47),(40,15,41,16),(25,39,25,42))
    p.bed("mix",(24,35,25,35),(23,42,24,42),(17,17,18,18),(36,23,38,24))
    rail(p,"fence",(29,43,30,43),(26,34,27,34),(36,26,37,26))
    fixture(p,"tree_compact",21,39)
    fixture(p,"tree_compact",28,35)
    fixture(p,"tree_compact",20,40)
    fixture(p,"carebench",24,41)
    notice(p,28,47,"雪花湿地　沿西岸小径去北面水潭。东面的土坡只能从上往下跳。")
    notice(p,19,38,"西边有块松动的岩石。站在东侧朝西推动，正好能填上岸边的坑。")
    notice(p,21,27,"从北面的小路上山，向东绕一圈就能看见山脚的水潭。")
    local(p,29,41,"湿地巡护员","东岸那小块林地要从南面的浅滩绕过去。沿水潭边走，找两棵树之间的缺口。",22)
    # The bottom exit is a gap through trees, not another headed gate.
    arch(p,29,49,"down")
