"""The bell tower: five shrinking floors and a double returning stair.
The middle floors have a ring of treads on the outside of the nave.
The two mouths of a stair always face in the direction of approach.
"""
import math
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .plan import ROOT
from .native import coords
from .tiles import speckle
from .habitation import each,exhibit,doormat
from .karst import snug
from .east_unova import neighbors
from .relic import start,trails

DEEP,INK,BLUE,GREY,STONE,EDGE,FOAM=(
    "#1c1d34","#35304b","#515372","#747a97","#999fb5","#c7c8ca","#f6ebcf")
OAK,GOLD,HONEY,WHITE="#7e5141","#cf843f","#f7c757","#fff7cd"
TIDE,SEA,GLOW="#3b5991","#448bb2","#93dee3"
FLOORS=("一层","二层","三层","四层","钟台")


def create():
    # Pivot at the hanger, not at the centre of the floor cell.
    im=Image.new("RGBA",(34,42))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((14,1,19,9),2,fill=GOLD,outline=INK)
    d.ellipse((13,26,20,33),fill=GOLD,outline=INK)
    d.arc((14,27,19,31),80,175,fill=WHITE)
    d.polygon([(0,27),(4,23),(6,19),(7,9),(10,6),(13,5),(20,5),(23,6),(26,9),(27,19),
               (29,23),(33,27),(33,29),(0,29)],fill=OAK,outline=INK)
    for y,r in [(6,3),(7,6),(8,7),(9,8),(10,9)]+[(i,9+(i-12)//6)for i in range(11,23)]+[(23,11),(24,12),(25,13),(26,14),(27,15)]:
        d.line((17-r,y,16+r,y),fill=GOLD)
        d.line((17-r,y,16+r//3,y),fill=HONEY)
        if y not in [10,12,19,20,23]:
            d.line((20-r,y,21-r,y),fill=WHITE)
        if y in [10,19,23]:d.line((17-r,y,16+r,y),fill=OAK)
        if y in [11,20,24]:d.line((17-r,y,16+r,y),fill=HONEY)
    d.line((2,27,20,27),fill=WHITE)
    d.polygon([(16,12),(20,15),(16,18),(13,15)],fill=OAK)
    d.polygon([(16,13),(18,15),(16,17),(14,15)],fill=GLOW)
    im.save(ROOT/"assets/emerald/field/sky_bell.png")


def stone(d,x,y,seed,roof):
    u=x*16;v=y*16
    a,b,c=("#a2a5b3","#cfcfce","#f6f0df") if roof else ("#817f99","#a5a7b9","#c9caca")
    tint=(b,b,b,("#c4c9c9" if roof else "#a7acba"),("#d6d3cb" if roof else "#afadba"))[seed%5]
    d.rectangle((u,v,u+15,v+15),fill=tint)
    d.line((u+15,v,u+15,v+15,u,v+15),fill=a)
    d.line((u,v+13,u,v,u+13,v),fill=c)
    if seed%4==0:
        d.line((u+4,v+11,u+6,v+11),fill=c)
        d.point((u+8,v+10),fill=a)
    d.polygon([(u-2,v),(u,v-2),(u+2,v),(u,v+2)],fill=a)


def arch(d,u,v,glass,top=False,level=0):
    _,pane,beam,_=PANES[level]
    d.rounded_rectangle((u-14,v-39,u+14,v),12,fill=EDGE,outline=INK,width=2)
    d.rectangle((u-14,v-21,u+14,v+1),fill=EDGE,outline=INK)
    for r,c in [(11,BLUE),(9,GREY),(8,DEEP)]:
        d.rounded_rectangle((u-r,v-18-r,u+r,v),r,fill=c)
        d.rectangle((u-r,v-11,u+r,v-1),fill=c)
    d.rectangle((u-2,v-33,u+2,v-25),fill=FOAM,outline=BLUE)
    if glass:
        for x in range(-6,7):
            h=round((36-x*x)**.5)
            d.line((u+x,v-17-h,u+x,v-4),fill=pane)
            d.line((u+x,v-16-h,u+x,v-12),fill=beam)
            d.line((u+x,v-8,u+x,v-5),fill=WHITE)
        d.line((u,v-23,u,v-3),fill=BLUE,width=2)
        for y in [-17,-8]:d.line((u-7,v+y,u+7,v+y),fill=BLUE,width=2)
        d.polygon([(u,v-17),(u+4,v-13),(u,v-9),(u-4,v-13)],fill=HONEY,outline=OAK)
        d.line((u,v-14,u,v-13),fill=WHITE,width=2)
    for x in [u-14,u+9]:
        d.rectangle((x,v-18,x+5,v-2),fill=STONE,outline=BLUE)
        d.line((x+1,v-17,x+1,v-2),fill=FOAM)
        for t in [-23,-5]:
            d.rectangle((x-2,v+t,x+7,v+t+5),fill=GREY,outline=INK)
            d.line((x-1,v+t+1,x+6,v+t+1),fill=EDGE)
    d.rectangle((u-16,v-2,u+16,v+3),fill=BLUE,outline=INK)
    d.line((u-15,v-1,u+15,v-1),fill=STONE)


def lamp(d,u,v):
    d.ellipse((u-5,v-4,u+5,v+2),fill=INK)
    d.line((u-1,v-13,u-1,v-2),fill=BLUE,width=3)
    d.rectangle((u-4,v-18,u+4,v-8),fill=HONEY,outline=INK,width=2)
    d.line((u-2,v-15,u+2,v-15),fill=WHITE,width=3)
    d.line((u-4,v-18,u,v-22,u+4,v-18),fill=INK,width=2)
    d.line((u-1,v-22,u+1,v-22),fill=HONEY)


def memory(d,u,v,flowers):
    d.ellipse((u-7,v-5,u+8,v+3),fill=BLUE)
    d.rounded_rectangle((u-6,v-19,u+6,v-3),4,fill=STONE,outline=INK)
    d.line((u-5,v-13,u-5,v-6),fill=EDGE)
    d.arc((u-5,v-18,u+5,v-10),180,320,fill=FOAM)
    d.rectangle((u-3,v-14,u+3,v-7),fill=BLUE)
    d.line((u-1,v-13,u+1,v-13),fill=HONEY)
    for y in [v-11,v-9]:d.line((u-2,y,u+2,y),fill=EDGE)
    d.rectangle((u-7,v-5,u+7,v),fill=GREY,outline=INK)
    d.line((u-6,v-4,u+6,v-4),fill=FOAM)
    if flowers:
        for i,j in [(-6,0),(-3,-2),(-1,0)]:
            x=u+i;y=v+j
            d.ellipse((x-3,y-2,x+3,y+2),fill="#398262",outline=INK)
            d.rectangle((x-1,y-2,x+1,y),fill=flowers)
            d.point((x,y-1),fill=HONEY)


# Boundaries of the two staircases. Turn each flight along the outside
# curve of the room. One apron leads to the rear staircase, the other
# delivers the player to a different end of the next floor.
def rows(*parts):
    return [(x,y) for a,b,*ys in parts for y in ys for x in range(a,b+1)]


APSE=[
    ((16,16,11.5,12),[(10,8),(12,7),(14,6),(16,6),(18,6),(20,7),(22,8)],
     rows((11,13,12,15,18,21),(19,21,12,15,18,21))),
    ((16,16,10.5,10.5),[(12,8),(14,7),(16,7),(18,7),(20,8)],
     rows((11,15,11,14,17,20),(19,21,11,14,17),(13,14,9))),
    ((16,16,9.5,9.5),[(12,9),(14,8),(16,8),(18,8),(20,9)],
     rows((12,14,15),(16,19,12,15),(13,18,19),(21,22,15))),
    ((16,16,8.5,8.8),[(12,10),(14,9),(16,9),(18,9),(20,10)],
     rows((12,15,13),(17,20,13),(12,16,18),(12,13,11),(19,20,11))),
]
NOTES=[(14,27),(18,21),(15,9),(17,19),(20,14)]


BALUSTERS=[set(),{(18,y) for y in range(13,26)},{(15,y) for y in range(9,17)},
           {(17,y) for y in range(15,20)}|{(16,y)for y in range(21,25)}]
SLOTS={1:[(16,14),(16,13),(17,14),(12,19),(19,16),(17,17)],
       3:[(18,16),(16,17),(20,16),(18,18),(21,18),(18,19)]}


def sweep(p,n):
    # The old perspective projection cut out dead ends around the steps.
    # Keep the original event bank, lift the stair apron to the aisle
    # and run one continuous handrail around the outside.
    from .riverways import survey
    (_,_,rx,ry),_,monuments=APSE[n]
    y,x=np.indices(p.dry.shape)
    floor=((x-16)/(rx-.65))**2+((y-16)/(ry-.75))**2<=1.
    floor|=p.dry
    floor=ndimage.binary_fill_holes(floor)
    for a,b in BALUSTERS[n]:floor[b,a]=False
    for a,b in NOTES[n:n+1]:
        if n==0:floor[27:,14]=floor[27:,18]=False
        floor[b,a]=False
    for a,b in monuments:
        if (a,b) not in p.arrivals|p.reserved:floor[b,a]=False
    clear=np.zeros_like(floor)
    survey(p,~floor,clear,floor if n else clear,clear)
    # These are dry interiors, never permit dust-cloud spawns on the stairs.
    for k in ("water","dark_grass","phenomena"):p.data["physics"].pop(k,None)
    if not n:p.data["physics"].pop("grass",None)


def inscription(d,x,y):
    u=x*16+8;v=y*16+8
    d.rectangle((u-7,v-5,u+7,v+5),fill=INK,outline=OAK)
    d.rectangle((u-6,v-4,u+6,v+4),fill=HONEY)
    for dy in [-2,0,2]:d.line((u-4,v+dy,u+4-int(dy==2)*3,v+dy),fill=OAK)

STAIRS=[[(14,8,1)],[(17,22,-1),(19,22,1)],[(15,8,-1),(13,10,1)],[(16,20,-1),(17,21,1)],[(21,14,-1)]]


def steps(d,x,y,up):
    u=x*16;v=y*16
    d.rectangle((u-1,v-1,u+16,v+16),fill=INK)
    for j in range(4):
        a=(j if up>0 else 3-j)
        c=[FOAM,"#dca769","#ae704b","#805051"][a]
        d.line((u,v+j*4+1,u+15,v+j*4+1),fill=c,width=3)
    for a in [u-1,u+15]:d.rectangle((a-1,v-1,a+1,v+16),fill=HONEY,outline=OAK)
    for k in [v+4,v+9]:
        h=k+up*3
        d.line((u+4,h,u+8,k,u+12,h),fill=INK,width=3)
        d.line((u+4,h,u+8,k,u+12,h),fill=WHITE)


def frieze(pic,p,n,rx,ry):
    # A line of inset brass follows the *curve*, not the stair-step
    # of the matrix. Only the outer band uses radial treads.
    v,u=np.indices((512,512))
    a=(u-264)/(rx*16)
    b=(v-264)/(ry*16)
    angle=np.arctan2(a,b)
    r=np.rint(np.hypot(a,b)*rx*16)
    seam=np.rint(angle*24/np.pi).astype(int)
    tread=np.rint(angle*400/np.pi).astype(int)%10
    band=(r-int(rx*16-52))
    mask=p.dry[v//16,u//16]
    if not n:mask &= (v<354)|(np.abs(u-264)>40)
    # Narrow inlaid compass points tie the outside aisle to the nave.
    colors=np.zeros_like(u,dtype=np.uint8)
    colors[band>=0]=3
    colors[tread==0]=1
    colors[(tread==1)|(tread==2)]=4
    colors[(np.abs(band-4)<=3)]=2
    colors[np.abs(band-4)==3]=1
    colors[band==2]=4
    colors[(np.abs(band-4)+np.abs(np.remainder(angle*24/np.pi+.5,1)-.5)*32<5)&(seam%2==0)]=5
    colors[(~mask)|(band<0)]=0
    layer=Image.fromarray(colors)
    d=ImageDraw.Draw(pic)
    for k,c in enumerate([None,BLUE,PANES[n][0],"#9297ad","#cac7cc",HONEY]):
        if k:pic.paste(c,(0,0,512,512),layer.point([255 if i==k else 0 for i in range(256)]))


def divider(d,n):
    if not n:return
    for x,y in sorted(BALUSTERS[n]):
        u=x*16;v=y*16
        d.rectangle((u,v-2,u+15,v+17),fill=BLUE)
        d.rectangle((u+2,v-1,u+13,v+16),fill=STONE)
        for dx in [4,10]:d.line((u+dx,v-1,u+dx,v+16),fill=EDGE,width=2)
        d.line((u+8,v,u+8,v+16),fill=TIDE,width=3)
        if (x,y-1) not in BALUSTERS[n] or (x,y+1) not in BALUSTERS[n]:
            d.rectangle((u+1,v+2,u+14,v+15),fill=EDGE,outline=INK)
            lamp(d,u+8,v+11)

# The windows, the aisle and the numerals change together as the
# rotunda becomes narrower. All of these details sit under the player.
PANES=[
    ("#385687","#5d9dd3","#a2e0f1","#e1f8f4"),
    ("#276871","#5aac9d","#97deae","#effbc2"),
    ("#655286","#9b78b9","#d7a9da","#ffeadc"),
    ("#944f45","#c38458","#ffd181","#fff1c9"),
]


def daylight(pic,p,n,windows):
    deep,blue,lit,pearl=PANES[n]
    # Light falls across the same stone joints on either side of the strip.
    overlay=Image.new("RGBA",pic.size)
    d=ImageDraw.Draw(overlay)
    for x,_ in windows:
        if (x+n)%4==0:continue
        u=x*16+8;v=int(np.nonzero(p.dry[:,x-1:x+2])[0].min())*16
        for k in range(4):
            a=16*k
            v0=v+a
            x0=u+a//3
            for i in [-1,1]:
                poly=[(x0+i,v0),(x0+i*7,v0),(x0+5+i*9,v0+14),(x0+5+i,v0+14)]
                d.polygon(poly,fill=(lit if (i+k)%3 else pearl)+("%02x"%(94-k*19)))
    mask=np.asarray(overlay.getchannel("A"))*p.dry.repeat(16,0).repeat(16,1)
    pic.paste(overlay,(0,0),Image.fromarray(mask))


def rose(d,u,v,n):
    deep,blue,lit,pearl=PANES[n]
    for w,c in [(20,BLUE),(19,EDGE),(17,deep),(16,blue),(12,deep)]:
        h=w*4//5
        d.ellipse((u-w,v-h,u+w,v+h),fill=c)
    for s in (-1,1):
        for t in (-1,1):
            x=u+s*12;y=v+t*9
            d.polygon([(x-3,y),(x,y-3),(x+3,y),(x,y+3)],fill=HONEY,outline=OAK)
    if n==3:
        d.line((u,v-5,u+4,v+5,u+8,v-5),fill=lit,width=3)
        d.line((u-1,v-5,u+3,v+4),fill=pearl,width=2)
        d.line((u-2,v-5,u+2,v-5),fill=pearl)
        d.line((u+6,v-5,u+9,v-5),fill=lit)
    for dx in ([-6] if n==3 else range(-n*3,n*3+1,6)):
        x=u+dx
        d.line((x-2,v-5,x+2,v-5),fill=lit)
        d.line((x-2,v+5,x+2,v+5),fill=lit)
        d.line((x-1,v-4,x-1,v+5),fill=blue,width=3)
        d.line((x-1,v-5,x-1,v+4),fill=pearl,width=2)


def votives(pic,n,rx,ry):
    d=ImageDraw.Draw(pic)
    deep,blue,lit,pearl=PANES[n]
    # Place level marks on the side aisles, away from the stairs,
    # memorials, rails, and all story positions.
    for sign in [-1,1]:
        rose(d,264+sign*(118-14*n),264,n)
        for phi in (.86,1.23,1.91,2.28):
            u=264+round(sign*(rx*16+8)*np.sin(phi))
            v=264+round((ry*16+6)*np.cos(phi))
            d.polygon([(u-6,v),(u+6,v),(u+6,v+8),(u,v+13),(u-6,v+8)],fill=GREY,outline=INK)
            d.line((u,v+4,u,v+10),fill=EDGE,width=2)
            d.polygon([(u-12,v-9),(u+12,v-9),(u+8,v+5),(u-8,v+5)],fill=deep,outline=INK)
            d.rectangle((u-12,v-10,u+12,v-7),fill=STONE,outline=BLUE)
            d.line((u-8,v+2,u+7,v+2),fill=HONEY)
            for k in (-7,7):
                x=u+k
                d.ellipse((x-6,v-15,x+6,v-9),fill="#4d736e",outline=INK)
                d.line((x-4,v-13,x+2,v-11),fill="#7eaf85",width=2)
            for k in (-1,1,0):
                x=u+k*7;y=v-17+abs(k)*4
                for i,j in [(-3,0),(0,-3),(3,0),(0,3)]:
                    d.ellipse((x+i-2,y+j-2,x+i+2,y+j+2),fill=pearl if k else lit,outline=blue)
                d.ellipse((x-2,y-2,x+2,y+2),fill=HONEY,outline=OAK)


def gallery(pic,p,n):
    (cx,cy,rx,ry),windows,memorial=APSE[n]
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,*pic.size),fill=DEEP)
    # Use the solid border as a cutaway. The front wall remains lower
    # than the player. A second ring continues under the column bases.
    u=cx*16+8;v=cy*16+8
    for a,color in [(1.3,INK),(.98,BLUE),(.85,GREY),(.65,EDGE),(.56,INK),(.47,GREY),(.26,BLUE),(.15,INK),(-.1,BLUE)]:
        w=round((rx+a)*16);h=round((ry+a)*16)
        d.ellipse((u-w,v-h,u+w,v+h),fill=color)
    for x,y in windows:
        level=int(np.nonzero(p.dry[:,x-1:x+2])[0].min())
        arch(d,x*16+8,level*16-6,(x+n)%4!=0,level=n)
    for x,y in sorted(coords(p.dry|p.step),key=lambda q:q[::-1]):
        stone(d,x,y,speckle(x,y,n),False)
    frieze(pic,p,n,rx,ry)
    daylight(pic,p,n,windows)
    # Line each railing against the walk grid, including the concave
    # turns around the inscriptions. Never put a post in a landing.
    for x,y in sorted(coords(p.dry|p.step)):
        u=x*16;v=y*16
        for a,b in [(-1,0),(1,0),(0,-1),(0,1)]:
            if p.dry[y+b,x+a] or p.step[y+b,x+a]:continue
            if (x+a,y+b) in memorial:continue
            if a:
                t=u+(16 if a==1 else -2)
                d.rectangle((t-1,v-1,t+2,v+16),fill=GREY,outline=INK)
                d.line((t,v,t,v+15),fill=EDGE)
            else:
                t=v+(16 if b==1 else -6)
                d.rectangle((u-1,t-1,u+16,t+5),fill=GREY,outline=INK)
                d.line((u,t,u+15,t),fill=FOAM)
                d.line((u,t+4,u+15,t+4),fill=BLUE)
    votives(pic,n,rx,ry)
    for k,(x,y) in enumerate(sorted(memorial,key=lambda q:q[::-1])):
        if p.dry[y,x] or p.step[y,x]:continue
        memory(d,x*16+8,y*16+13,[None,WHITE,"#f99494",None,PANES[n][2]][(k+2*n)%5])
    if n==0:
        d.rectangle((15*16,22*16,18*16-1,28*16+2),fill=TIDE,outline=INK)
        for a in [243,284]:
            d.line((a,354,a,450),fill=HONEY,width=2)
            for b in range(360,444,16):d.polygon([(a,b-4),(a+3,b),(a,b+4),(a-3,b)],fill=FOAM,outline=OAK)
        doormat(d,15,28,3,(INK,BLUE,TIDE,HONEY))
        for i in [14,18]:lamp(d,i*16+8,28*16+12)
    divider(d,n)
    for x,y,k in STAIRS[n]:steps(d,x,y,k)


def canopy(d,u,v):
    # Two solid piers, a gold ridge tile and a dark, stepped hip roof.
    for a in [u-32,u+32]:
        d.rounded_rectangle((a-9,v-6,a+9,v+3),3,fill=BLUE,outline=INK)
        d.rectangle((a-7,v-47,a+7,v-3),fill=STONE,outline=INK)
        d.line((a-6,v-42,a-6,v-4),fill=FOAM,width=2)
        d.line((a+4,v-42,a+4,v-4),fill=GREY,width=2)
        for dy in [-43,-10,-4]:
            d.rectangle((a-8,v+dy,a+8,v+dy+5),fill=GREY,outline=INK)
            d.line((a-7,v+dy+1,a+7,v+dy+1),fill=EDGE)
    d.rectangle((u-39,v-54,u+39,v-38),fill=OAK,outline=INK,width=2)
    d.line((u-36,v-41,u+36,v-41),fill=GOLD,width=2)
    for i in range(6):
        h=v-75+i*5
        w=27+i*4
        d.rounded_rectangle((u-w,h,u+w,h+6),2,fill=TIDE,outline=INK)
        d.line((u-w+2,h+1,u+w-2,h+1),fill=SEA)
        for j in range(u-w+3,u+w-3,7):d.line((j,h+1,j,h+3),fill=GLOW)
    d.rounded_rectangle((u-31,v-78,u+31,v-72),2,fill=GOLD,outline=INK)
    d.line((u-30,v-76,u+30,v-76),fill=HONEY)
    for a in [u-29,u,u+29]:
        d.ellipse((a-4,v-82,a+4,v-73),fill=GOLD,outline=INK)
        d.line((a-2,v-79,a,v-80),fill=WHITE,width=2)
    d.rectangle((u-5,v-40,u+5,v-31),fill=GOLD,outline=INK)
    d.line((u-4,v-38,u+2,v-38),fill=HONEY)


def parapet(d,u,v):
    d.rectangle((u-8,v-4,u+8,v+7),fill=GREY,outline=INK)
    d.line((u-8,v-1,u+8,v-1),fill=EDGE,width=2)
    for a in [u-6,u-2,u+2,u+6]:d.line((a,v+2,a,v+6),fill=BLUE,width=2)
    d.rectangle((u-5,v-9,u+5,v+2),fill=STONE,outline=BLUE)
    d.line((u-4,v-7,u-4,v),fill=FOAM)
    d.polygon([(u-6,v-9),(u-4,v-12),(u+4,v-12),(u+6,v-9),(u+6,v-6),(u-6,v-6)],fill=EDGE,outline=BLUE)
    d.line((u-4,v-10,u+4,v-10),fill=WHITE)


def roof(pic,p):
    d=ImageDraw.Draw(pic)
    # Beyond the wall, repeated horizontal cloud banks replace the
    # square roof texture. The front face has no extra "door" shapes.
    for h,tint in enumerate(["#73b2df","#83c1e7","#8fc8e9","#9dd1ee","#aadcef","#bee5f0","#cceef6","#e2f4f7"]):
        d.rectangle((0,h*64,511,h*64+63),fill=tint)
    for u,v,r in [(28,115,49),(91,150,22),(64,238,31),(154,58,15),(423,94,26),(492,170,56),
                  (399,290,29),(489,374,39),(139,390,37),(32,342,53),(353,401,26),(274,444,43)]:
        for dy,tint in [(6,"#afdef2"),(2,"#e0f5ff"),(0,"#fbfeff")]:
            for k in range(7):
                x=u+(k-3)*r//2
                a=r*(4-abs(k-3))//5
                z=v+dy-a//3
                d.ellipse((x-a,z-a,x+a,z+a//2),fill=tint)
            d.line((u-r*2,v+dy-1,u+2*r,v+dy-1),fill=tint,width=2)
    d.rectangle((131,247,397,511),fill=STONE,outline=BLUE,width=2)
    for i in range(12):
        y=304+i*20
        d.line((133,y,394,y),fill=GREY)
        for x in range(144+16*(i%2),396,32):
            d.line((x,y+1,x,y+19),fill=GREY)
    for x,delta in [(132,0),(383,-1)]:
        d.rectangle((x,254,x+12,511),fill=GREY)
        d.line((x+8+delta,301,x+8+delta,500),fill=EDGE,width=2)
    for x in [158,192,238,291,336,370]:
        a=round(251+125*(1-((x-264)/135)**2)**.5)
        d.rectangle((x-4,a+24,x+4,501),fill=GREY,outline=BLUE)
        d.line((x-3,a+25,x-3,503),fill=FOAM,width=2)
    for h,tint in [(60,BLUE),(56,GREY),(50,STONE),(47,EDGE),(42,STONE),(34,GREY),(11,BLUE),(8,STONE),(3,EDGE),(0,BLUE)]:
        d.ellipse((129,124+h,399,375+h),fill=tint,outline=INK if h in [0,60] else None)
    for x in [160,195,240,288,333,368]:
        a=round(250+125*(1-((x-264)/135)**2)**.5)
        d.rounded_rectangle((x-9,a+11,x+9,a+51),8,fill=EDGE,outline=BLUE)
        d.rounded_rectangle((x-6,a+14,x+6,a+46),6,fill=INK)
        for j in range(3):
            b=a+20+j*7
            d.rectangle((x-4,b,x+4,b+5),fill=SEA if j else TIDE)
            d.line((x-3,b+1,x-3,b+4),fill=GLOW)
        d.line((x-8,a+43,x+9,a+43),fill=GOLD,width=3)
        d.line((x-8,a+42,x+9,a+42),fill=HONEY)
    for x in range(131,395,26):
        h=(x%11)*2
        d.ellipse((x-23,425+h,x+45,486+h),fill="#e0f5ff")
        d.ellipse((x-23,435+h,x+45,496+h),fill="#fbfeff")
    d.rectangle((117,462,410,512),fill="#fbfeff")
    ring=p.dry|p.step
    for x,y in sorted(coords(ring),key=lambda q:q[::-1]):
        stone(d,x,y,speckle(x,y,5),True)
    for x,y in sorted(coords(ndimage.binary_dilation(ring)&~ring),key=lambda q:q[::-1]):
        parapet(d,x*16+8,y*16+9)
    u=16*16+8
    d.rectangle((u-24,181,u+23,267),fill=TIDE,outline=INK,width=2)
    for dx in [-19,18]:
        d.line((u+dx,184,u+dx,265),fill=GOLD,width=3)
        d.line((u+dx,184,u+dx,265),fill=HONEY)
    for i in range(5):
        for j in [-8,8]:
            y=196+i*14;x=u+j
            d.line((x-6,y-4,x,y,x+6,y-4),fill=SEA,width=2)
    for i in range(12):
        y=267+i*5
        d.rectangle((256,y,271,y+4),fill=GREY,outline=BLUE)
        d.line((257,y,270,y),fill=FOAM,width=2)
    for x in [13,19]:lamp(d,x*16+8,16*16+10)
    canopy(d,u,183)
    steps(d,*STAIRS[4][0])


@each(["celestial",339,340,341,342])
def rotunda(p):
    n=0 if p.data["id"]=="unova_celestial" else int(p.id.split("_")[-1])-338
    p.data["name"]="天堂之塔·"+FLOORS[n]
    start(p,[(16,27),(17,21),(16,8),(16,19),(21,13)][n],SLOTS.get(n))
    if n!=4:sweep(p,n)
    elif p.region=="bw":
        for native in p.data["unova_cast"]:
            if native["model"]==90:native["facing"]="down"
    snug(p,pad=(4,5 if n!=4 else 7,4,4))
    p.art["field_framing"]={"zoom":1.12 if n==0 else 1.2}
    if n==0:
        trails(p,[(16,27),(16,23),(11,19),(24,19),(24,11),(14,9)])
        exhibit(p,14,27,"一层 · 献花处。沿中央长廊向北，登上西边的旋梯。")
        neighbors(p,{(16,13):("守塔人","越往上，风越大。进了二层，绕过长栏杆，从另一侧上楼。"),
                     (18,22):("送花的孩子","我给它带了它最喜欢的白花。"),
                     (16,8):("守塔人","风把钟声送到了每一层。塔顶有两道回廊，沿着栏杆往南就能找到钟台。"),
                     (19,22):("访客","我在三层遇见了一位护士。她在回廊的东南角。")})
    elif n==1:
        trails(p,[(17,21),(8,16),(16,12),(23,16),(19,21)])
        exhibit(p,18,21,"二层 · 西梯下到献花处，东梯上到三层。")
    elif n==2:
        trails(p,[(16,8),(20,13),(22,17),(18,20),(11,16),(13,11)])
        exhibit(p,15,9,"三层 · 向南走可找到护士。绕过中间的长栏杆，从西北角上四层。")
    elif n==3:
        trails(p,[(16,19),(10,16),(11,11),(19,16),(21,16),(17,20)])
        exhibit(p,17,19,"四层 · 从东边的楼梯上钟台，沿回廊南端的白石阶走到钟下。")
    else:
        p.art["field_framing"].update(views=[[16,14,6,5,42]])
        trails(p,[(21,13),(23,15),(17,20),(10,14),(16,17),(16,12)])
        p.npcs.append({"at":[16,11],"name":"祈愿之钟","street_resident":True,
                       "field_prop":"sky_bell","road_service":"bell","role":"belfry"})
        exhibit(p,20,14,"绕到回廊南端，沿白色石阶上钟台。面向钟，按 A 轻轻敲响它。")
    p.depth.append(lambda pic:roof(pic,p) if n==4 else gallery(pic,p,n))
    p.depth.append(lambda pic:inscription(ImageDraw.Draw(pic),*NOTES[n]))


def approach(p):
    """A recessed porch and a two-wide lane for the cache behind it."""
    from .districts import support,reopen
    from .tiles import surface,sprite
    support(p,{(13,y)for y in range(2,9)}|{(8,8)})
    reopen(p,(14,3,14,7))
    p.lane(2,(14,2),(14,9))
    p.linking([(11,9),(14,9),(14,2)])
    p.art["field_framing"]={"views":[[11,9,7,7,34]]}
    def rotunda_face(pic):
        # The old projected cone extends across the eastern cache lane.
        # Its replacement ends at x=13, before the walkable shoulder.
        for y in range(2,9):
            for x in range(8,15):
                pic.paste(surface("lawn" if x<14 else "trail",speckle(x,y,7)%5),(x*16,y*16))
        d=ImageDraw.Draw(pic)
        for j in [3,5,7]:
            pic.alpha_composite(sprite("tree_compact"),(115,j*16-9))
        for y in range(2,9):
            for x in [14,15]:
                pic.paste(surface("trail",speckle(x,y,7)%5),(x*16,y*16))
        for x in range(8,14):
            if x not in [10,11]:
                pic.paste(surface("fern",3),(16*x,128))
        u=184
        d.ellipse((130,110,223,143),fill="#42735b")
        # Slightly projecting cornices, cylindrical shading and three
        # rows of narrow lights give the silhouette its height.
        for level in range(3):
            v=131-level*31
            w=39-level*3
            d.rounded_rectangle((u-w-1,v-37,u+w+1,v+4),6,fill=INK)
            for dx in range(-w,w+1):
                dy=round(5*(dx/w)**2)
                col=BLUE if dx>w-6 else GREY if dx>w-12 or dx<4-w else STONE if dx>w-18 or dx<10-w else EDGE
                d.line((u+dx,v-dy-39,u+dx,v-dy),fill=col)
                for j in range(3):
                    d.point((u+dx,v-dy-7-j*8),fill=GREY if col in [BLUE,GREY] else STONE)
            for dx in [-w,-w//2,0,w//2,w]:
                x=u+dx
                for dy in [0,11]:
                    d.line((x,v-22+dy,x,v-19+dy),fill=GREY)
            for dx in ([-w+10,w-10] if not level else [-w+8,-9,9,w-8]):
                if level==0 and abs(dx)<=13:continue
                x=u+dx
                h=v-round(5*(dx/w)**2)
                d.rounded_rectangle((x-5,h-22,x+5,h-5),5,fill=GREY,outline=FOAM)
                d.rounded_rectangle((x-3,h-20,x+3,h-7),3,fill=INK)
                d.rectangle((x-2,h-16,x+2,h-9),fill=SEA)
                d.line((x-2,h-15,x+1,h-15),fill=GLOW,width=2)
                d.line((x-2,h-13,x+1,h-13),fill=BLUE)
                d.line((x-4,h-5,x+5,h-5),fill=INK,width=2)
            for dx in range(-w-3,w+4):
                x=u+dx;y=v-round(5*(dx/w)**2)
                d.line((x,y-2,x,y+5),fill=INK)
                d.line((x,y-1,x,y+2),fill=BLUE)
                d.point((x,y-1),fill=EDGE)
                d.point((x,y+3),fill=GREY)
        # Copper bell visible in the lantern above the cornice.
        for dx in range(-34,35):
            y=29+abs(dx)//5
            d.line((u+dx,y,u+dx,y+10),fill=TIDE)
            d.point((u+dx,y+1),fill=GLOW)
        for dx in [-20,20]:
            d.rounded_rectangle((u+dx-4,14,u+dx+4,34),2,fill=STONE,outline=INK)
            d.line((u+dx-2,15,u+dx-2,32),fill=FOAM,width=2)
        d.rectangle((u-15,14,u+15,33),fill=INK)
        d.ellipse((u-6,17,u+6,28),fill=HONEY)
        d.polygon([(u-6,21),(u-8,29),(u+8,29),(u+6,21)],fill=GOLD)
        d.line((u-8,28,u+8,28),fill=HONEY,width=2)
        d.line((u-4,20,u-4,25),fill=WHITE,width=2)
        d.point((u,31),fill=HONEY)
        for i in range(4):
            w=12+5*i;y=4+4*i
            d.rectangle((u-w,y,u+w,y+4),fill=TIDE,outline=INK)
            d.line((u-w+2,y+1,u+w-2,y+1),fill=SEA)
            for j in range(u-w+3,u+w-1,5):d.line((j,y+1,j,y+2),fill=GLOW)
        d.rounded_rectangle((u-15,1,u+15,6),2,fill=GOLD,outline=INK)
        d.line((u-13,2,u+13,2),fill=HONEY,width=2)
        arch(d,184,137,False)
        for j in range(3):
            d.line((174,138+j*2,194,138+j*2),fill=FOAM)
            d.line((174,139+j*2,194,139+j*2),fill=GREY)
        for dx in [151,214]:lamp(d,dx,141)
    p.depth.append(rotunda_face)
