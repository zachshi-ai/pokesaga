"""A rim road, a sandstone basin and the buried halls underneath.

The wind-scoured sand, deep sand and rock face follow the three native
movement masks. The dig has two entrances before the west tower silts up.
"""
from functools import lru_cache
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np

from .districts import district,notice,retire,support,pickups
from .east_unova import neighbors
from .habitation import each,exhibit
from .karst import snug
from .native import coords
from .plan import ROOT,cells,VECTORS
from .relic import start
from .tiles import speckle,surface

DARK,INK,SLATE,BROWN,SHADE,STONE,LIGHT,PALE=(
    "#242038","#4a3440","#675060","#8c5548","#b07650","#da9b58","#f7c273","#ffe69c")
CYAN,BLUE,TEAL="#93e0c8","#336776","#42978b"


def create():
    # A weathered, solitary votive. The bases remain after the encounters.
    im=Image.new("RGBA",(22,24))
    d=ImageDraw.Draw(im)
    d.ellipse((1,18,21,23),fill="#89543988")
    for t,base,highlight in [(21,SLATE,SHADE),(18,BROWN,LIGHT)]:
        d.rounded_rectangle((3,t-3,18,t+1),radius=1,fill=base,outline=INK)
        d.line((4,t-2,16,t-2),fill=highlight)
    d.ellipse((2,1,19,18),fill=BROWN,outline=INK)
    d.ellipse((3,2,17,15),fill=SHADE)
    d.arc((3,2,17,17),165,277,fill=LIGHT,width=2)
    d.arc((4,4,16,14),50,148,fill=INK)
    d.line((8,15,13,15),fill=LIGHT)
    for x,h in [(6,1),(15,-1)]:
        d.line((x-h*3,6,x,7,x+h*3,9),fill=INK,width=2)
        d.line((x-h,11,x+h,11),fill=INK)
        d.point((x,12),fill=LIGHT)
    d.polygon([(10,3),(8,5),(10,7),(12,5)],fill=LIGHT,outline=BROWN)
    out=ROOT/"assets/emerald/field"
    im.save(out/"sand_votive.png")
    im=Image.new("RGBA",(22,29));d=ImageDraw.Draw(im)
    d.rectangle((2,4,19,27),fill=SHADE,outline=INK)
    d.rectangle((5,6,16,27),fill=DARK,outline=BROWN)
    cornice(d,0,1,22)
    for j in (9,16):d.line((5,j,16,j),fill=SLATE)
    glyph(d,10,14,6)
    for j in range(3):
        d.line((5-j,22+2*j,16+j,22+2*j),fill=LIGHT)
    im.save(out/"ruin_seal.png")
    im=Image.new("RGBA",(16,16));d=ImageDraw.Draw(im)
    d.ellipse((0,11,15,15),fill="#42294272")
    d.polygon([(1,11),(3,5),(10,1),(14,6),(12,12),(7,14)],fill="#8f3b44",outline=INK)
    d.polygon([(3,8),(4,5),(10,2),(10,6),(7,10),(4,11)],fill="#ec6043")
    d.line((4,5,9,3,7,7,5,8),fill=PALE)
    d.line((12,7,10,10),fill=STONE)
    im.save(out/"magma_core.png")
    im=Image.new("RGBA",(18,15));d=ImageDraw.Draw(im)
    d.ellipse((0,10,17,14),fill="#42294267")
    for k in [-1,1]:
        u=8+k*5
        d.line((u,12,8,8,8-k*3,2),fill=INK,width=5)
        d.line((u,12,8,8,8-k*3,2),fill=CYAN if k==1 else LIGHT,width=2)
        d.ellipse((u-2,9,u+3,14),fill=TEAL if k==1 else SHADE,outline=INK)
    d.rectangle((7,6,10,9),fill=PALE,outline=INK)
    im.save(out/"twin_clasp.png")


@lru_cache(None)
def grit(kind,variant):
    tint,cut,glow,amount=[
        ("#f6d286","#dcac69","#ffe79c",.41),("#eda75b","#c17d43","#ffd677",.69),
        ("#ffe198","#eabb71","#fff3bd",.49),("#dc9856","#be764a","#f7bd6e",.72)
    ][kind]
    tile=Image.blend(surface("dust",variant%8).convert("RGB"),Image.new("RGB",(16,16),tint),amount)
    d=ImageDraw.Draw(tile)
    if kind==1:
        for j in [0,8]:
            a=j+variant%3+3;b=(variant%5)+4
            for s,c in [(1,glow),(0,cut)]:
                d.line((b-3,a+s,b,a+s,b+1,a+s-1,b+6,a+s-1),fill=c)
    for i in range(variant%5):
        x=(variant*7+i*13)%15;y=(i*4+variant//2)%14
        d.line((x,y,x+(i%2),y),fill=cut)
        d.point((x,y+1),fill=glow)
    return tile


def bluff(d,u,v,z,front):
    a=4+z%6
    if front:
        d.rectangle((u,v,u+15,v+15),fill=BROWN)
        d.line((u,v+12,u+3,v+13,u+7,v+11,u+15,v+12),fill=SHADE,width=3)
        d.line((u+a,v+2,u+a+2,v+8,u+a+1,v+13),fill=INK)
        d.line((u+a+2,v+3,u+a+4,v+8),fill=LIGHT,width=2)
        d.line((u,v+15,u+15,v+15),fill=INK)
    h=4 if front else 12
    d.polygon([(u,v),(u+15,v),(u+15,v+h),(u+a+2,v+h+1),(u+a-1,v+h-1),(u,v+h)],fill=STONE)
    d.line((u,v+h,u+a-1,v+h-1,u+a+2,v+h+1,u+15,v+h),fill=SHADE,width=2)
    d.line((u,v+1,u+4,v+2,u+10,v,u+15,v+1),fill=LIGHT,width=2)
    d.line((u+a+1,v,u+a,v+2,u+a+2,v+h),fill=SHADE)
    if not front:d.line((u,v+h+2,u+a,v+h+1,u+15,v+h+2),fill=BROWN,width=2)


def agave(d,u,v,z):
    d.ellipse((u-7,v-3,u+6,v),fill=BROWN)
    for dx,dy in [(-7,8),(7,7),(-4,11),(4,12),(0,14),(6,4),(-6,5)]:
        d.polygon([(u-2,v-2),(u+dx,v-dy),(u+2,v-2)],fill="#508260",outline="#395b54")
        d.line((u,v-3,u+dx,v-dy),fill="#9cba60")
    if z%3==0:
        d.line((u,v-2,u+2,v-16),fill=BLUE)
        d.rectangle((u+1,v-17,u+3,v-14),fill="#c85249")
        d.point((u+1,v-17),fill=PALE)


def boulder(d,u,v,z):
    for a,b,h in [(2,-2,6),(-3,0,4)]:
        x=u+a;y=v+b
        d.ellipse((x-h-1,y-3,x+h+1,y),fill=BROWN)
        d.polygon([(x-h,y-3),(x-h+1,y-h-2),(x+2,y-h-4),(x+h,y-h),(x+h-1,y-2),(x-1,y)],
                  outline=INK,fill=SHADE)
        d.line((x-h+1,y-h-2,x+1,y-h-3,x+h-3,y-h),fill=LIGHT,width=2)
        d.line((x-1,y-3,x+2,y-h+1),fill=BROWN)


def fold(pic,p,is_gate):
    d=ImageDraw.Draw(pic)
    distance=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    road=p.road!=""
    sand=np.where(p.fixed,3,np.where(p.encounters,1,np.where(road,2,0)))
    for y in range(p.h):
        for x in range(p.w):
            i=int(sand[y,x]);u=x*16;v=y*16
            z=speckle(x,y,43)
            pic.paste(grit(i,z%37),(u,v))
            if i==3:
                # The edge of a raised shelf is a cliff. The rear becomes
                # smooth wind-carved rock instead of another row of walls.
                if distance[y,x]==1:
                    bluff(d,u,v,z,y+1<p.h and p.dry[y+1,x])
                    if z%9==0 and (x+y)%2:(agave if z%2==0 else boulder)(d,u+8,v+13,z)
                elif distance[y,x]==2 and z%8==0 and (x+y)%2:boulder(d,u+7,v+11,z)
                continue
            if i==0 and z%10==0:
                d.line((u+2,v+8,u+6,v+8,u+8,v+7,u+14,v+7),fill="#e8b66c")
                d.line((u+6,v+9,u+8,v+8,u+11,v+8),fill="#ffefac")
            for dx,dy in VECTORS:
                if not p.inside((x+dx,y+dy)):continue
                j=int(sand[y+dy,x+dx])
                if i==j or (j!=3 and (i==0 or j==1)):continue
                edge="#ba7f4c" if j==3 else "#c88046" if i==1 else "#e6bd72"
                glow="#da9e5e" if j==3 else "#ffda80" if i==1 else "#fff0b2"
                for a in range(16):
                    w=(z+(a//4)*7)%3
                    ox=u+(15 if dx>0 else 0) if dx else u+a
                    oy=v+(15 if dy>0 else 0) if dy else v+a
                    d.line((ox,oy,ox-dx*w,oy-dy*w),fill=edge)
                    d.point((ox-dx*(w+1),oy-dy*(w+1)),fill=glow)
    sandbanks(p,pic,sand,distance)
    if not is_gate:
        # Low, mostly buried paving stays passable. Colonnade stands on
        # either side of the old road, never on the quicksand or the gates.
        for x,y in [(58,33),(59,35),(56,31),(63,34),(66,31)]:
            u,v=x*16+8,y*16+12
            d.ellipse((u-10,v-5,u+10,v+2),fill=BROWN)
            d.ellipse((u-9,v-6,u+9,v),fill=STONE,outline=SHADE)
            d.arc((u-8,v-6,u+8,v),180,325,fill=PALE)
    return pic


def cornice(d,x,y,w,accent=TEAL):
    d.rectangle((x,y,x+w-1,y+7),fill=BROWN,outline=INK)
    d.rectangle((x+1,y+1,x+w-2,y+4),fill=accent)
    d.line((x+2,y+1,x+w-3,y+1),fill=LIGHT)
    for i in range(x+3,x+w-5,7):
        d.line((i,y+2,i+2,y+4,i+4,y+2),fill=PALE)


def glyph(d,x,y,r):
    for j,ink in enumerate([INK,STONE,BLUE,CYAN,BLUE]):
        s=r-j
        if s<0:break
        d.polygon([(x,y-s),(x-s,y),(x,y+s),(x+s,y)],fill=ink)
    d.rectangle((x-1,y-1,x+1,y+1),fill=LIGHT)


def post(d,x,y,h,whole=True):
    u=x*16+8;v=y*16+14
    d.ellipse((u-9,v-6,u+10,v+1),fill=BROWN)
    for off,k,ht in [(0,8,7),(-6,6,h)]:
        y=v+off-ht
        d.rectangle((u-k,y,u+k,y+ht),fill=SHADE,outline=INK)
        d.rectangle((u-k+1,y+1,u+2,y+ht-1),fill=STONE)
        d.line((u-k+2,y+1,u-k+2,y+ht-1),fill=PALE)
        d.line((u+4,y+2,u+4,y+ht-1),fill=BROWN)
        d.line((u-k+1,y+2,u+k-1,y+2),fill=LIGHT)
    if whole:
        cornice(d,u-9,y-3,19)
        glyph(d,u,y+10,5)
    else:
        d.polygon([(u-6,y),(u-3,y-3),(u+4,y-2),(u+6,y+2),(u+3,y+4),(u-5,y+4)],fill=LIGHT,outline=BROWN)
        d.line((u+1,y,u-1,y+3,u+1,y+5,u,y+9),fill=BROWN)


def portal(d,x,y,west=False,lost=False,gate=False):
    u=x*16+8;v=y*16
    # All dimensions are measured from the actual sill. The high central
    # arch sits between shorter stepped buttresses recessed into the dune.
    for z in range(3):
        a=37-7*z;h=22+11*z+(10 if west else 0)
        d.rectangle((u-a,v-h,u+a,v-2),fill=SHADE,outline=INK)
        for j in range(v-h+1,v-3,7):
            d.line((u-a+1,j+5,u+a-1,j+5),fill=BROWN)
            for k in range(u-a+2+(j%2)*5,u+a-7,11):
                d.line((k,j,k,j+4),fill=BROWN)
                d.line((k+1,j,k+8,j),fill=STONE)
        cornice(d,u-a-1,v-h-2,a*2+3,BLUE if z!=2 else TEAL)
    for i in [-1,1]:
        post(d,x+i,y-1,27 if gate else 23)
        if not gate:post(d,x+i*2,y-1,9 if lost and i==1 else 13,not lost)
    if west:
        d.rectangle((u-14,v-68,u+14,v-54),outline=INK,fill=STONE)
        cornice(d,u-17,v-73,35)
        for j in [-1,0,1]:d.rectangle((u+j*8-1,v-64,u+j*8+1,v-57),fill=BROWN)
    for a,h,c in [(10,32,INK),(9,31,LIGHT),(8,28,BROWN),(7,26,DARK)]:
        d.rectangle((u-a,v-h,u+a,v-1),fill=c)
    glyph(d,u,v-33,7)
    if lost:
        for h in (6,12,18):
            d.rectangle((u-8,v-h-4,u+7,v-h+1),fill=BROWN,outline=INK)
            d.line((u-7,v-h-3,u+5,v-h-3),fill=STONE)
        for a in [-12,-3,6,14]:boulder(d,u+a,v+1+abs(a)%4,23)
        d.polygon([(u-32,v+9),(u-1,v-8),(u+32,v-4),(u+38,v+9),(u+20,v+15),(u-27,v+16)],fill=STONE)
        for a in [-18,-4,11]:boulder(d,u+a,v+13,29)
        return
    for j in range(4):
        tint=[BROWN,SHADE,STONE,LIGHT][j]
        d.rectangle((u-j-6,v-6+3*j,u+j+6,v-4+3*j),outline=INK,fill=tint)
    if gate:
        d.rounded_rectangle((u-41,v-58,u+41,v-32),radius=4,fill=BLUE,outline=INK)
        for j in range(6):
            d.rectangle((u-39+j*13,v-56,u-28+j*13,v-41),fill=TEAL,outline=BLUE)
            d.line((u-39+j*13,v-54,u-28+j*13,v-54),fill=CYAN)
        d.rectangle((u-42,v-39,u+42,v-32),fill=LIGHT,outline=INK)
        glyph(d,u,v-37,9)


def awning(d,x,y,rescue=False):
    u=x*16+8;v=y*16+14
    ink,main,lit=(("#964747","#d65d48","#ffb779") if rescue else (BLUE,TEAL,CYAN))
    for i in [-21,21]:
        d.rectangle((u+i-2,v-30,u+i+2,v),fill=SHADE,outline=INK)
        d.line((u+i-1,v-28,u+i-1,v-1),fill=LIGHT)
    d.rectangle((u-20,v-25,u+20,v-1),fill=BROWN,outline=INK)
    for i in [-14,-2,11]:
        d.rectangle((u+i-5,v-10,u+i+6,v-1),fill=STONE,outline=INK)
        d.line((u+i-4,v-9,u+i+5,v-9),fill=PALE)
        d.line((u+i-4,v-3,u+i+5,v-8),fill=SHADE,width=2)
    d.polygon([(u-25,v-17),(u-17,v-35),(u+17,v-35),(u+25,v-17)],fill=main,outline=INK)
    for j in range(5):
        a=(j-2)*10
        b=(j-2)*7
        c=PALE if j%2 else main
        d.polygon([(u+a-5,v-18),(u+b-3,v-34),(u+b+3,v-34),(u+a+5,v-18)],fill=c)
        d.rounded_rectangle((u+a-5,v-19,u+a+5,v-13),radius=2,fill=c,outline=ink)
    d.line((u-17,v-32,u+17,v-32),fill=lit,width=2)
    if rescue:
        d.ellipse((u-8,v-32,u+8,v-16),fill="#fff4ce",outline=INK)
        for a,b in [(5,2),(2,5)]:d.rectangle((u-a,v-24-b,u+a,v-24+b),fill=main)


def rope(d,x,r,y,flag=False):
    u=x*16+8;v=y*16+12
    for k in range(x,r+1):
        u=k*16+8
        if k<r:
            d.line((u,v-9,u+8,v-6,u+16,v-9),fill=INK,width=2)
            d.line((u,v-10,u+8,v-7,u+16,v-10),fill=LIGHT)
        if (k-x)%2 and k!=r:continue
        d.ellipse((u-4,v-2,u+4,v+1),fill=SHADE)
        h=23 if flag and k==x else 13
        d.rectangle((u-2,v-h,u+2,v),fill=BROWN,outline=INK)
        d.line((u-1,v-h+1,u-1,v-2),fill=LIGHT)
        if h==23:
            d.polygon([(u+1,v-23),(u+12,v-19),(u+1,v-15)],fill=TEAL,outline=BLUE)
            d.line((u+2,v-21,u+6,v-20),fill=CYAN)


@district("bw b2","desert",base="dust",path="dunes")
def rimroad(p):
    start(p,(49,27),[(32,12),(30,12),(34,12),(36,11),(38,11),(31,10)])
    retire(p,"6d3b663c")
    p.data["name"]="沙漠地带·东关"
    p.substrate=lambda _,pic:fold(pic,p,True)
    p.art["field_framing"]={"zoom":1.5,"views":[[18,10,9,8,24]]}
    p.lane(3,(49,31),(49,12),(18,12),(18,8))
    p.square("dunes",(47,29,51,31))
    p.lane(2,(18,12),(18,17),(20,17))
    p.linking([(49,31),(49,21),(34,12),(18,9),(19,17)])
    notice(p,46,14,"往西是沙漠关口。浅色沙面走得稳，深色波纹里可能藏着野生宝可梦。")
    notice(p,22,11,"北面穿过关口就是古代城所在的盆地。回4号道路请往东，再向南。")
    neighbors(p,{(34,10):("旅人","风从西边吹。我的帽子一直滚，滚到了4号道路。")})
    def detail(pic):
        d=ImageDraw.Draw(pic)
        portal(d,18,8,gate=True)
        for a,b,y in [(26,31,14),(36,41,14),(44,46,8),(47,48,8)]:rope(d,a,b,y,a==26)
        awning(d,34,9)
        for y in (17,23,28):
            post(d,46,y,11,False)
            post(d,52,y,10,False)
    p.depth.append(detail)
    snug(p,pad=(6,7,5,4))


def ruins(p):
    # Keep these on firm, level ground and account for the columns even
    # when the save was made on the earlier open plateau.
    dryposts=[(21,25,10),(21,28,20),(21,31,16),(21,34,11),(33,25,22),
              (33,28,12),(33,31,10),(33,34,27),(37,20,25),(41,20,14),(45,20,28),
              (40,25,13),(40,31,24),(46,25,23),(46,31,15),(52,25,21),(52,31,10),
              (55,23,10),(58,23,13),(64,23,10),(67,23,13),(55,29,23),(67,29,20),
              (59,31,16),(63,31,16),(54,35,13),(68,35,14),(45,41,27),(41,41,11)]
    ropes=[(18,20,24),(25,29,23),(35,39,39),(46,48,39),(61,66,20),(67,69,38),
           (78,82,43),(44,47,47),(82,84,77)]
    # A broken western wall, an isolated column beyond the north hollow
    # and the two fragments flanking the southeast rest stop. All lie off
    # the deep-sand mask and clear the trainers and hidden objects.
    dryposts.extend([(33,56,11),(39,56,15),(38,59,10),(72,55,19),(73,57,8),
                     (44,78,10),(47,78,19),(62,79,13),(53,60,15),(74,67,13)])
    ropes.extend([(34,36,56),(59,62,42),(71,72,57),(48,50,78)])
    reserved=[]
    for x,y,h in dryposts:reserved.append((x,y,x,y))
    for x,r,y in ropes:reserved.append((x,y,r,y))
    for l,t,r,b in [(58,26,64,28),(59,29,60,29),(62,29,63,29),
                    (80,73,82,73),(74,46,76,46),(40,39,42,39)]:
        reserved.append((l,t,r,b))
    for rect in reserved:support(p,cells(*rect))
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y,h in dryposts:post(d,x,y,h,h>17)
        for x,r,y in ropes:rope(d,x,r,y,True)
        portal(d,61,29)
        portal(d,27,31,west=True,lost=p.region=="b2")
        awning(d,81,73,True)
        awning(d,75,46)
        awning(d,41,39)
        # The back of the gate is below the return tile. No opposing
        # facade or door is drawn in front of a traveller arriving here.
        cornice(d,79*16+2,84*16-6,108)
        for x in [80,84]:post(d,x,83,22)
        for j in range(4):
            v=83*16+j*4
            d.rectangle((82*16-j,v,83*16+j-1,v+3),fill=SHADE,outline=BROWN)
            d.line((82*16-j,v+1,83*16+j-1,v+1),fill=PALE)
        glyph(d,82*16+8,84*16+3,6)
        for x,y in [(18,27),(23,54),(54,80),(70,67),(32,63),(49,37),(77,28),(38,29)]:
            # A scattered trail of wind-furrows. No solid-looking sprite
            # or railing is ever placed on a traversable square.
            for i in range(6):
                u=x*16+speckle(x,i,23)%54-26;v=y*16+6*i-21
                if not p.dry[v//16,u//16] or p.encounters[v//16,u//16]:continue
                d.line((u-4,v,u+2,v,u+8,v-2,u+16,v-2),fill="#ddad67")
                d.line((u+1,v+1,u+8,v-1,u+17,v-1),fill="#ffeca1")
    p.depth.append(draw)


@each([158])
def basin(p):
    retire(p,"6d3b663c")
    p.data["name"]="沙漠地带·古城盆地"
    p.path="dunes";p.land[:]="dust";p.rural=True
    start(p,(82,80),[(61,32),(60,33),(62,33),(58,33),(63,34),(66,31)])
    p.substrate=lambda _,pic:fold(pic,p,False)
    p.art["field_framing"]={"zoom":1.35,"views":[[61,31,16,13,32],[27,33,11,10,42]]}
    # Main trail to the ruin. The stake line bends west at the lookout.
    p.lane(3,(82,83),(82,77),(80,77),(80,73),(77,70),(77,65),(75,62),(75,48),
           (72,45),(72,40),(63,40),(61,38),(61,29))
    p.lane(2,(72,40),(76,40),(76,36),(69,36),(69,29),(79,29))
    p.lane(2,(75,48),(64,48),(60,52),(44,52),(44,46),(34,46),(34,41),(31,38),
           (27,38),(27,32))
    p.lane(2,(27,36),(34,36),(39,37),(49,37),(53,36),(61,36))
    p.lane(2,(37,37),(37,28),(55,28),(55,31),(55,32),(61,32))
    p.lane(2,(69,30),(69,25),(66,22),(61,22),(58,21),(47,21),(45,23),(32,23),
           (28,21),(21,21),(19,23),(19,33),(27,33))
    p.lane(2,(40,38),(40,42),(43,42),(43,46))
    p.lane(2,(82,78),(74,78),(71,75),(58,75),(56,73),(43,73),(39,77),(32,77),(32,71),
           (37,66),(37,62),(28,62),(28,48),(33,48),(33,46))
    p.lane(2,(60,52),(60,63),(64,67),(68,67),(71,64),(76,64))
    p.lane(2,(28,50),(16,50),(16,60),(16,63),(19,63),(19,69),(20,71),(20,78),(11,78),(11,82))
    p.lane(2,(55,74),(55,66),(51,62),(51,53))
    p.linking([(82,82),(80,74),(76,61),(75,49),(62,39),(61,30),(27,32),(19,23),
               (69,30),(37,29),(34,46),(32,77),(37,66),(43,46),(11,82)])
    if p.region=="bw":p.lane(1,(27,31),(27,32))
    ruins(p)
    notice(p,78,80,"关口在南边。北面有救护棚，沿蓝旗走，过了歇脚处就能看到古代城。")
    notice(p,73,47,"往北到古代城，往西是旧塔。深色沙地上要小心脚下。")
    notice(p,53,37,"往东是古代城正门，往西到旧塔。石柱之间的路通向北边的发掘场。")
    notice(p,24,32,"旧塔下方有落差。要去地底，请从东面的古代城正门进入。" if p.region=="bw" else
           "旧塔的门已被黄沙掩埋。古代城东门仍能进去，深处的遗址得从帆巴市南边绕行。")
    notice(p,32,46,"西南角有条低地小径。绕过一整片岩壁才到尽头，别走到一半就折返了。")
    neighbors(p,{(79,79):("背包客","救护棚那位医生很有一套！赢过他以后，我的队伍就能在那里疗伤。"),
        (77,79):("背包客","先和救护棚的护士过过招，赢了她就愿意帮你治疗。"),
        (75,48):("勘探员","往北出了这片深沙，要向左拐。沿着两排断掉的柱子走，就能看见拱门。"),
        (46,65):("寻宝人","站在沙丘间的小块平地上，探宝器有时会有反应。"),
        (33,47):("徒步客","我从西南的狭道出来，一路向东，终于找到有人烟的地方了。"),
        (37,28):("测绘员","石柱上的青色菱形是我认路的办法。能走通的石门上也有。")})
    if p.region=="bw":
        sites=[r["at"] for r in p.data["unova_cast"] if int(r["model"])==186]
        assert len(sites)==5 and len(set(map(tuple,sites)))==5
        assert all(p.dry[y,x] and (x,y) not in p.ports|p.arrivals for x,y in sites)
        p.data["votive_sites"]=sites
        p.data["street_actors"]=sorted(p.guests|set(map(tuple,sites))|{(60,33)})
        for n in p.npcs:
            if n["at"]==[75,48]:n["road_service"]="dig"
    snug(p,pad=(5,7,5,5))


def sandbanks(p,pic,sand,distance):
    """Apply wind ripples to the sandy plots. A deep tile always keeps
    its centre stripe. At the rim, shade changes within three pixels
    of the step test, even at the inside corners of a safe island."""
    arr=np.array(pic)
    def zoom(s):return s.repeat(16,0).repeat(16,1)
    kind=zoom(sand)
    deep=kind==1
    loose=kind==0
    clear=loose|(kind==2)
    y,x=np.ogrid[:pic.height,:pic.width]
    wind=(x*.043+y*.031+1.6*np.sin(.008*x-.013*y))
    ridges=(np.sin(wind*1.6)+np.cos(wind*.52)-.45*np.sin(wind*3.1))
    phase=y+np.int16(5*np.sin(wind*.6)+1.85*np.sin(wind*1.25)+4*np.sin(x*.01+y*.017))
    grit=((x*31+y*53+x*y)%43)
    light=(grit<4).astype(np.int16)*7-(grit>36).astype(np.int16)*5
    def tint(where,colors,delta):
        base=delta[where].astype(np.int16)
        for j,c in enumerate(colors):arr[:,:,j][where]=np.uint8(np.clip(c+base,0,255))
    k=ndimage.uniform_filter(deep.astype(np.float32),size=15)
    lip=(k>.52+.19*np.sin(wind*2.1)+((grit%5)-2)*.026)&(deep|clear)
    ground=(deep|clear)&~lip
    # Several different windward slopes in the large fields. Short,
    # thin ripples form the encounter cue, none on the safe route.
    warp=light+np.rint(ridges*5)
    dusk=np.where((phase%9==1)&(grit<40),-13,np.where((phase%9==2)&(grit>4),16,0))
    dusk=np.where((ridges<-.44)&(phase%18<7),dusk*.2,dusk)
    tint(lip,(228,163,90),warp+dusk)
    paths=ndimage.uniform_filter((kind==2).astype(np.float32),size=17)
    tint(ground,(241,202,126),warp*.69+paths*13)
    inner=lip&~ndimage.binary_erosion(lip,iterations=2)
    outside=(~lip)&ground&ndimage.binary_dilation(lip,iterations=2)
    tint(inner,(198,128,72),warp*.81)
    tint(outside,(255,221,143),warp*.8)
    cliff=zoom(distance>1)
    waves=6*np.sin(wind*.9)+4*np.sin(wind*.43)
    tint(cliff,(210,145,83),light+waves)
    # Long banks beyond the playable area point in the same prevailing
    # direction as the ripples, with a brighter crest and a lee shadow.
    for a in (0,39):
        size=np.int32(y+9*np.sin(.02*x+.011*y)+.033*x+a)%113
        wave=cliff&(size<15)
        if a:wave&=ridges>.5
        tint(wave,(210,145,83),light+waves+np.where(size<3,20,1.15*(size-15)))
    pic.paste(Image.fromarray(arr))
    d=ImageDraw.Draw(pic)
    # Diagonal toe and heel prints link the tents. Only every fourth
    # pace survives a gust. Never stamp a print on a hazard or a wall.
    for u,v in sorted(coords((sand==2)&p.dry)):
        if not (0<u<p.w-1 and 0<v<p.h-1) or (u+v*3)%4 or not ((u+v)%9):continue
        if sand[v-1,u]==sand[v+1,u]==2:i,j=1,0
        elif sand[v,u-1]==sand[v,u+1]==2:i,j=0,1
        else:continue
        if speckle(u,v,9)%2:continue
        x=u*16+8;y=v*16+8
        for a,b in ((-2,-4),(2,3)):
            s=x+a*i+j*b;t=y+a*j+i*b
            d.line((s-j,t-i,s+j,t+i),fill="#edbc6c",width=2)
            d.point((s-3*j,t-3*i),fill="#edbc6c")
    # Small broken ridges and desert plants on *blocked* sand only.
    for x,y in sorted(coords(distance>1)):
        z=speckle(x,y,14)
        if z%21==3 and (x+y)%2:
            (agave if z%5<2 else boulder)(d,x*16+8,y*16+13,z)
            if distance[y,x]>=3 and z%3==0:boulder(d,x*16-9,y*16+8,z)
    for x,y in sorted(coords((sand==0)|(sand==2))):
        n=speckle(x,y)
        if n%25>0:continue
        u=x*16;v=y*16+6
        d.line((u+1,v+3,u+6,v+3,u+8,v+2,u+14,v+2),fill="#d5a264")
        d.line((u+7,v+4,u+9,v+3,u+13,v+3),fill="#ffdf97")
