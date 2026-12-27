"""The lake sanctuary. Original dressed stone, tide steps and stair ruins."""
from math import sin,cos,pi
from functools import lru_cache
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
from .plan import raster
from .tiles import sprite,speckle,surface
from .riverways import mark,survey
from .districts import district,notice,local,rail,fixture
from .habitation import each

# The top rim is warm in sunlight. Recesses are cooler, especially at the
# waterline. All small masonry uses the same five colours.
INK="#302f49"
SHADE="#485571"
GREY="#748695"
STONE="#abb8b0"
PALE="#e1dfb9"
LIT="#fff1c4"
JADE="#3c978d"
DEEP="#305565"
MINT="#89c99a"
GOLD="#f3c66b"


def arch(d,u,v,w,h):
    # Last line is the first walkable pixel under the arch.
    for a,color in [(7,INK),(6,GREY),(4,PALE),(2,STONE),(1,INK),(0,"#171f34")]:
        r=w//2+a
        y=v-h+r-a
        d.ellipse((u-r,y-r,u+r-1,y+r-1),fill=color)
        d.rectangle((u-r,y,u+r-1,v),fill=color)
    for side in (-1,1):
        l=u-1-w//2 if side<0 else u+w//2
        for y in range(v-h+w//2,v,10):
            d.line((l+side,y,l+side*6,y),fill=GREY)
        for y in (v-6,v-h+w//2):
            x=l+side*3
            d.rectangle((x-5,y-2,x+5,y+2),fill=GREY,outline=INK)
            d.line((x-4,y-1,x+4,y-1),fill=LIT)
    d.polygon([(u-5,v-h-7),(u+4,v-h-7),(u+2,v-h+1),(u-3,v-h+1)],fill=GOLD,outline=INK)
    d.line((u-4,v-h-6,u+3,v-h-6),fill=LIT)


def shoot(d,x,y,key,n):
    for t in range(n):
        s=speckle(x,y,key+t)
        d.rectangle((x-1,y,x,y+4),fill=DEEP)
        dx=4 if s%2 else -4
        d.line((x,y+1,x+dx,y-1),fill=DEEP,width=4)
        d.line((x,y,x+dx,y-2),fill=JADE if s%5 else "#5d9965",width=3)
        d.line((x+dx//2,y-1,x+dx,y-2),fill=MINT,width=1)
        x+=s%3-1;y+=3


def cornice(d,u,v,r,base,ring=0):
    # A low, stepped ellipse. Concentric bands follow the same arc at
    # all heights. Short columns below support the projecting coping.
    def y(dx):
        return v-int(base*(abs(dx)/r)**2)
    last=0
    for x in range(-r,r):
        h=y(x)
        d.line((u+x,h-1,u+x,h+11),fill=INK)
        d.line((u+x,h,u+x,h+8),fill=STONE if x<r*.6 else GREY)
        d.line((u+x,h+1,u+x,h+2),fill=PALE if x<r*.5 else STONE)
        d.line((u+x,h+4,u+x,h+5),fill=DEEP)
        d.point((u+x,h+6),fill=JADE)
        if (x+r+ring)%13==0 or x==r-1:d.line((u+x,h,u+x,h+3),fill=GREY)
        if x>-r and h!=last:d.point((u+x,h+9),fill=INK)
        last=h
    for dx in range(0,r-5,24):
        for x in set((u-dx,u+dx)):
            h=y(dx)
            d.polygon([(x-6,h),(x,h-3),(x+6,h),(x+3,h+8),(x-3,h+8)],fill=DEEP,outline=INK)
            d.polygon([(x-3,h+2),(x,h),(x+3,h+2),(x,h+6)],fill=GOLD)


def drum(d,u,v,r,height,key,doors=False):
    # Project horizontal courses onto a curved, tapering drum.
    for x in range(-r,r):
        off=int(15*(x/r)**2)
        i=u+x
        base=v-off
        sun=x/r
        tones=(INK,SHADE,GREY,STONE,PALE,LIT)
        level=1 if abs(sun)>.92 else (2 if sun>.62 or sun<-.77 else (4 if -.53<sun<.15 else 3))
        d.line((i,base-height-11,i,base+3),fill=INK)
        if x in (-r,r-1):continue
        for y in range(0,height+6,8):
            k=speckle((x+103+9*(y//8))//18,y,key)
            z=level-int(k%7==0 and level>=2)
            d.line((i,base-y-7,i,base-y),fill=tones[z])
            d.point((i,base-y-7),fill=tones[z+1])
            if (x+103+9*(y//8))%18==0:d.line((i,base-y-7,i,base-y-1),fill=tones[z-1])
            if k%6==1 and x%4==2:d.point((i,base-y-3),fill=tones[z-1])
        d.line((i,base-height-5,i,base-height+6),fill=SHADE)
        d.line((i,base-height+7,i,base-height+9),fill=GREY)
    for dx in ([-.81,-.48,.48,.81] if doors else [-.78,-.4,0,.4,.78]):
        x=u+round(r*dx)
        y=v-int(15*dx*dx)-16
        d.rounded_rectangle((x-6,y-25,x+5,y),5,fill=GREY,outline=INK)
        d.rectangle((x-6,y-8,x+5,y+2),fill=PALE,outline=GREY)
        d.rounded_rectangle((x-4,y-22,x+3,y-1),3,fill=DEEP,outline=INK)
        d.line((x-1,y-20,x-1,y-6),fill=JADE,width=2)
        d.line((x-3,y-15,x+2,y-15),fill=STONE)
        d.rectangle((x-6,y,x+5,y+3),fill=GREY,outline=INK)
        d.line((x-4,y+1,x+4,y+1),fill=PALE)
    cornice(d,u,v-8,r+4,16,key)
    if not doors:
        # A helical sun band, interrupted at every pier. The inlay
        # winds around the masonry instead of sitting on a flat wall.
        curve=[(u+x,v-11-int(15*(x/r)**2)-int((x+r)/(2*r)*(height-28))) for x in range(-r+2,r-1)]
        for add,w,color in [(1,11,INK),(0,9,GREY),(-1,7,PALE),(-1,3,DEEP),(-2,1,JADE)]:
            d.line([(x,y+add)for x,y in curve],fill=color,width=w)
        for x,y in curve[6::14]:d.line((x-1,y-4,x,y+2),fill=STONE,width=2)
    for a in [-.9,.67,.81]:
        x=u+round(r*a)
        h=v-height-round(15*a*a)+3
        shoot(d,x,h,key,5+speckle(x,h,key)%7)
        shoot(d,x+5,h,key+1,3)


def tower(pic,late):
    u=21*16+8 if late else 22*16
    v=34*16-1
    d=ImageDraw.Draw(pic)
    for i,(r,h) in enumerate([(105,78),(85,67),(66,58),(49,52)]):
        drum(d,u,v,r,h,i,i==0)
        v-=h
    cornice(d,u,v-4,56,14)
    for i in range(6):
        r=55-i*8
        d.ellipse((u-r,v-30-i*6,u+r,v-4-i*6),fill=DEEP,outline=INK)
        d.ellipse((u-r+2,v-31-i*6,u+r-2,v-8-i*6),fill=JADE,outline=MINT)
    d.polygon([(u-5,v-51),(u,v-74),(u+5,v-51)],fill=GOLD,outline=INK)
    v=34*16-1
    for dx in [-38,38]:
        x=u+dx
        for y,h,w,c in [(v-63,62,8,INK),(v-61,59,6,GREY),(v-58,52,4,STONE),(v-62,9,10,INK),
                        (v-60,5,9,PALE),(v-14,10,8,INK),(v-13,7,7,STONE)]:
            d.rectangle((x-w,y,x+w-1,y+h),fill=c)
        d.line((x-4,v-54,x-4,v-14),fill=LIT,width=2)
        d.polygon([(x-6,v-42),(x,v-52),(x+6,v-42),(x,v-32)],fill=DEEP,outline=INK)
        d.polygon([(x-3,v-42),(x,v-47),(x+3,v-42),(x,v-37)],fill=GOLD)
    arch(d,u,v,18 if late else 32,38)
    for n in range(4):
        y=v+n*4+1
        width=(12 if late else 18)+n*2
        d.rectangle((u-width,y,u+width-1,y+3),fill=GREY,outline=SHADE)
        d.line((u-width+1,y,u+width-2,y),fill=PALE)
        d.line((u-width+2,y+1,u+width-3,y+1),fill=STONE)



def cold(p):
    p.data["unova_drifts"]={"steps":[],"landings":[],
        "layers":[["res://assets/street_layers/"+p.id+"-snow.png",0,0]]}


def jamb(pic,x,y):
    u=x*16+8
    v=y*16-1
    d=ImageDraw.Draw(pic)
    for i in [-1,1]:
        a=u+i*24
        d.rectangle((a-11,v-29,a+11,v),fill=GREY,outline=INK)
        for n in range(4):
            l=v-27+7*n
            d.rectangle((a-9,l,a+9,l+4),fill=STONE)
            d.line((a-9,l,a+8,l),fill=PALE)
        d.rectangle((a-13,v-34,a+13,v-27),fill=SHADE,outline=INK)
        d.line((a-12,v-33,a+12,v-33),fill=JADE,width=3)
        d.rectangle((a-10,v-42,a+10,v-34),fill=DEEP,outline=INK)
        d.rectangle((a-8,v-41,a+8,v-36),fill=JADE)
    arch(d,u,v,16,29)
    for n in (-25,-21,-15,18,24,31):shoot(d,u+n,v-41,6+n,6+n%6)


@district("bw b2","dragonspiral")
def grove(p):
    cold(p)
    open_land=raster(p.w,p.h,"ellipse",(11,14,24,28))|raster(p.w,p.h,"ellipse",(16,21,26,30))
    mark(open_land,True,(17,13,22,31),(14,22,24,28),(12,18,22,25),(8,21,15,25),(7,22,8,24))
    # Set back the old west bank so the tall-grass clearing actually
    # leads somewhere. The sightline to the tunnel stays open.
    mark(open_land,False,(17,13,18,13),(20,13,22,13))
    wide=np.zeros_like(open_land)
    mark(wide,True,(12,18,16,20),(11,20,15,21),(10,21,13,22),(11,23,12,24),
         (15,24,17,26),(16,22,17,24),(16,25,17,27),(21,20,22,22),(22,21,23,24),(22,25,23,27))
    wide&=open_land
    survey(p,~open_land,np.zeros_like(wide),wide,np.zeros_like(wide))
    grove_edge(p,~open_land)
    p.lane(3,(19,31),(19,14))
    p.square("limestone",(18,14,20,15),(19,13,19,13))
    p.lane(2,(19,19),(18,19),(17,18))
    p.lane(2,(18,23),(13,23),(12,24),(8,24))
    p.lane(1,(20,26),(24,26),(24,24))
    p.bed("iris",(14,16,16,17),(8,22,9,22),(25,25,26,26))
    p.bed("mix",(15,27,15,28),(22,15,22,17))
    rail(p,"fence",(14,26,14,27),(23,28,24,28))
    notice(p,21,18,"北边是湖心塔。穿过林洞直走就到塔门，东岸另有一片野草地。")
    local(p,8,23,"采花人","我专挑林子里朝东的一面找花。那边照得到早上的太阳。",13,"right")
    p.depth.append(lambda pic:jamb(pic,19,13))
    p.linking([(19,31),(19,26),(8,24),(17,18),(19,14)])


def threshold(p,at):
    # Early visits used a virtual shortcut because the projected upper
    # part of the causeway had no floor. Anchor the doors to the new arch.
    if p.region=="bw":
        for w in p.warps:
            if w["to"]["map"].endswith("_207"):
                x,y=w["at"]
                assert y in (34,44)
                w["at"]=[x,at]
        p.ports={tuple(w["at"])for w in p.warps}
        p.reserved.update(p.ports)


def runway(p,late):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for x in (19,24):
            a=x*16+(11 if x==19 else 3)
            v=37*16
            z=44*16
            d.rectangle((a-5,v,a+5,z),fill=GREY,outline=INK)
            d.rectangle((a-4,v,a,z),fill=PALE if not late else "#a2684c")
            for y in range(v,z+1,16):
                d.line((a-4,y,a+4,y),fill=SHADE)
            for y in range(v,z+1,56):
                d.rectangle((a-8,y-23,a+7,y+5),fill=STONE,outline=INK)
                d.rectangle((a+3,y-19,a+6,y+3),fill=GREY)
                d.rectangle((a-10,y-24,a+9,y-17),fill=GREY,outline=INK)
                d.rectangle((a-8,y-25,a+7,y-20),fill=PALE,outline=SHADE)
                d.polygon([(a-6,y-26),(a,y-34),(a+5,y-26),(a,y-21)],fill=GOLD if late else JADE,outline=INK)
                d.line((a-4,y-26,a,y-31),fill=LIT)
                if not late and y!=v:shoot(d,a-6,y-17,x,4)
        for t in (36,44):
            y=t*16
            d.rectangle((320,y+3,383,y+11),fill=GREY,outline=SHADE)
            for i in range(322,383,8):d.line((i,y+5,i+4,y+5),fill=PALE,width=3)
    p.depth.append(paint)


@each([206])
def lake(p):
    late=p.region=="b2"
    p.data["name"]="龙螺旋之塔·镜湖"
    threshold(p,34)
    cold(p)
    p.base="lawn";p.land.fill(p.base);p.path="trail"
    # A low pier at the foot of the bridge in either period. The post
    # and tall grass sit beside the level landings, never on a warp.
    open_land=raster(p.w,p.h,"polygon",[(7,26),(12,19),(17,17),(20,20),(31,16),
        (35,19),(37,23),(43,22),(49,24),(51,30),(48,33),(47,40),(43,42),
        (38,44),(34,42),(28,46),(26,49),(23,50),(21,51),(18,49),(18,46),
        (12,45),(10,42),(7,39)]).copy()
    mark(open_land,True,(38,24,46,37),(36,34,44,41),(17,44,26,48),(19,48,24,50),(21,51,21,51))
    mark(open_land,False,(20,51,20,51),(22,51,22,51))
    mark(open_land,True,(10,12,32,22),(13,10,28,13),(8,17,20,20),(16,11,26,13))
    forest=~open_land
    water=open_land.copy()
    mark(water,False,(17,44,26,51),(15,45,26,48),(18,43,25,43),
         (20,35,23,43),(17,34,26,36),(15,32,28,35),(37,30,46,41),
         (39,23,47,40),(36,33,37,42),(34,38,40,42),(37,25,43,28),
         (35,35,35,37),(47,25,49,31),(31,23,34,25),(32,22,33,26))
    # Physical silhouette behind the tall tower. No boating behind
    # opaque walls or treating the north side as a second entrance.
    masonry=np.zeros_like(water)
    shell=Image.new("RGBA",(p.w*16,p.h*16))
    tower(shell,late)
    profile=np.asarray(shell.getchannel("A")).reshape(p.h,16,p.w,16)
    masonry=(profile>0).sum((1,3))>=60
    masonry[34:]=False
    mark(masonry,True,(15,32,28,33))
    # The treetops beyond the banks are solid. Tiny disconnected
    # slivers behind the far meadow cannot be entered from the lake.
    components,_=ndimage.label(water,structure=ndimage.generate_binary_structure(2,1))
    pools=(components!=components[42,28])&water
    forest[pools]=True
    water[pools]=False
    forest[masonry]=False
    water[masonry]=False
    solid=forest|masonry
    grass=np.zeros_like(water)
    dark=grass.copy()
    mark(grass,True,(38,25,42,27),(37,26,38,28),(39,28,40,28),(39,31,41,35),(40,30,41,31),
        (38,32,40,33),(41,37,45,40),(37,38,37,39))
    if late:
        mark(dark,True,(44,28,47,29),(45,30,46,31),(42,37,45,39))
    grass&=~(solid|water|dark)
    dark&=~(solid|water)
    if not late:
        for person in p.data["unova_cast"]:
            if person["model"] in (30,31,110):
                person["at"]=person["source_at"]
                p.reserved.add(tuple(person["at"]))
    p.reserved.difference_update([(22,45)] if late else [(23,46)])
    survey(p,solid,water,grass,dark)
    p.land[water]="water"
    p.land[masonry]="water"
    p.land[forest]="fern"
    grove_edge(p,forest)
    from .relic import start
    p.depth.append(lambda pic:footing(pic,p,late))
    p.depth.append(lambda pic:tower(pic,late))
    p.square("limestone",(15,34,28,36))
    p.square("quay",(20,35,23,44))
    if late:p.square("plank",(20,37,23,43))
    runway(p,late)
    p.lane(3,(21,51),(21,46),(22,45),(22,44))
    p.lane(2,(22,47),(26,47))
    p.square("plank",(26,45,26,47))
    p.square("plank",(26,47,26,48))
    p.lane(2,(34,40),(38,40),(38,36),(42,36),(42,32),(43,30),(43,25))
    p.lane(1,(33,26),(33,24),(34,24))
    p.lane(1,(38,25),(43,25))
    p.bed("mix",(46,26,48,26),(39,39,40,40))
    p.bed("iris",(17,46,18,47),(32,23,34,23),(45,34,46,35))
    notice(p,25,46,"镜湖　北行登塔。沿东侧木台下水，东岸尽头有座开花的小岛。")
    p.arrow(21,51,"down")
    if late:local(p,22,45,"修桥工","桥面换成了木板，桥墩还是老的。你看，水下的石头已经长满苔藓了。",155,"left")
    else:local(p,23,46,"调查员","塔基的石环一层压一层。靠近些，还能看见旋转的花纹。",98,"down")
    start(p,(21,49))
    p.art["field_framing"]={"zoom":1.33,"views":[[21,35,11,14,74]]}
    p.linking([(21,50),(21,45),(21,35),(22,35),(26,47)])
    p.linking([(35,40),(38,36),(42,36),(43,31),(43,25)])
    p.sail((26,47),(27,45),(30,42),(34,40),(35,40),(33,40),(33,30),(33,26),(33,24),(34,24),(36,24),(38,25))



def grove_edge(p,border):
    """Fit complete tree crowns to the walk mask; compact trees fill the
    irregular perimeter. No straight crop through the middle of a crown."""
    from .windbreaks import scatter
    p.feature(lambda pic:scatter(p,pic,border))


def ring(d,x,y,r,h,rim,body,detail):
    # Concentric mosaic set into the battle court, not a raised object.
    for z,color in ((r,rim),(r-2,body),(r-5,detail),(r-7,body),(r*2//3,rim),(r*2//3-2,body)):
        v=round(h*z/r)
        d.ellipse((x-z,y-v,x+z,y+v),fill=color)
    for i in range(12):
        a=i*pi/6
        u=x+round(cos(a)*(r-6));v=y+round(sin(a)*(h-5))
        d.polygon([(u,v-4),(u+4,v),(u,v+4),(u-4,v)],fill=detail,outline=rim)
    path=[]
    for i in range(69):
        a=i*.16
        path.append((x+round(cos(a)*r*i/118),y+round(sin(a)*h*i/118)))
    for width,c in ((5,rim),(2,detail)):d.line(path,fill=c,width=width)


def column(d,u,v,h=54,light=False):
    tones=(SHADE,GREY,STONE,PALE,LIT) if light else ("#21243b","#303b54","#4d5c72","#75878a","#9eab9f")
    for r in range(4):
        d.ellipse((u-15+r,v-7+r,u+15-r,v+5-r),fill=tones[min(r,2)],outline=tones[0])
    d.rectangle((u-11,v-h,u+11,v),fill=tones[1],outline=tones[0])
    d.rectangle((u-10,v-h,u+6,v-2),fill=tones[2])
    for x in (-8,-3,2):
        d.line((u+x,v-h,u+x,v-5),fill=tones[3],width=2)
        d.line((u+x+2,v-h,u+x+2,v-5),fill=tones[1])
    for y in (v-h,v-8):
        d.rectangle((u-13,y,u+13,y+5),fill=tones[2],outline=tones[0])
        d.line((u-12,y+1,u+11,y+1),fill=tones[3])
    for r in (15,13,10,7):
        d.ellipse((u-r,v-h-r//2,u+r,v-h+r//2),fill=tones[1 if r in (15,10) else 3],outline=tones[0])


def basin(pic,level):
    w,h=pic.size
    x=(18 if level==5 else 15)*16+8
    y=(18 if level==5 else 15)*16+8
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,w,h),fill="#191d32")
    if level==7:
        for j in range(0,h,32):
            d.rectangle((0,j,w,j+31),fill=["#5f91be","#679eca","#75a7cd","#7ab3d3","#87bfdf","#93c8e1","#9bcee5","#a6d9e7"][min(7,j//48)])
        for i in range(39):
            a=speckle(i,level)%w
            b=14+(speckle(i,23)%((h-14)//8))*8
            r=22+speckle(i,21)%40
            for l in range(3):
                d.ellipse((a-l*16,b+l*8,a+r+l*29,b+24+l*2),fill=["#e9f6f1","#d9f0ee","#c1e2ed"][l])
        # Retain a lower outer ring. It gives the broken pillars weight.
        for j in range(65,0,-8):
            d.ellipse((x-202,12+j,x+220,308+j),fill=SHADE if j%16==1 else GREY,outline=INK,width=2)
        d.ellipse((x-203,12,x+220,312),fill="#57617b",outline=INK,width=3)
        parapet(d,x+8,162)
        return
    radius=(238,262,240,245,253,266,255)[level-1]
    for i in range(8):
        b=y+i*12-62
        d.ellipse((x-radius-12,b-radius,x+radius+12,b+radius),fill="#273043",outline="#343c51",width=2)
    # The lower storey receives a little reflected light through the
    # windows. Fade the deeper levels to navy around the perimeter.
    for n,col in enumerate(["#1c2136","#222b41","#26344b","#27394f"]):
        r=radius-7*n
        d.ellipse((x-r,y-r,x+r,y+r),fill=col)
    for i in range(18):
        a=i*pi/9
        u=x+round((radius-33)*cos(a))
        v=y+round((radius-33)*sin(a))
        column(d,u,v,60)
        if i>9:
            for l,r,c in ((15,35,INK),(11,27,"#396077"),(6,19,"#5993a1"),(3,11,"#aecfbf")):
                d.ellipse((u-l,v-25-r,u+l,v-25+r),fill=c)
    if level==1:
        # Deep, enclosed cistern below the landing. A corbelled edge
        # separates it from actual navigable water outside.
        for i in range(520):
            a=speckle(i,2)%340+44;b=speckle(i,7)%310+64
            d.line((a,b,a+3,b-1,a+10,b-1),fill="#385570" if i%4 else "#325069")
        for u,v,h in [(140,266,60),(198,225,79),(255,190,65),(246,296,105),(161,159,103),(132,382,65)]:
            column(d,u,v,h)
    elif level==3:
        ring(d,x,y,115,104,"#24314a","#23304a","#34425b")
    elif level==5:
        for radius in (186,132,88):
            d.ellipse((x-radius,y-radius,x+radius,y+radius),outline="#303e58",width=10)
        for v in range(y+60,y-100,-8):
            d.ellipse((x-47,v-16,x+47,v+16),fill="#374863",outline="#243547",width=2)
        d.ellipse((x-50,y-110,x+50,y-72),fill="#55657b",outline=INK,width=2)
        ring(d,x,y-90,41,18,"#354961","#465e73","#609496")
    else:
        for u,v in [(126,193),(363,181),(211,391),(366,409),(106,352)]:
            column(d,u,v,81)
        if level==6:column(d,287,248,149)



@lru_cache(None)
def paving(level,palette,j):
    tones=[
        ("#568580","#76a796","#96c8ab","#386565"),
        ("#a0927c","#d8c7a2","#f0e2b7","#877c71"),
        ("#676c80","#a8a9a6","#c8cebc","#485368"),
        ("#995e42","#bb8561","#e4b573","#744756")]
    dark,color,highlight,edge=tones[palette]
    t=Image.new("RGB",(16,16),color)
    d=ImageDraw.Draw(t)
    d.line((0,0,15,0,15,15),fill=highlight)
    d.line((0,1,0,15,15,15),fill=dark)
    if palette==3:
        for i in range(4,16,4):
            d.line((0,i,15,i),fill=dark)
            d.line((1,i+1,14,i+1),fill=highlight)
        for a in (2,13):d.line((a,2,a,13),fill=edge)
    elif j%4==0:
        d.line((0,8,15,8),fill=dark)
        d.line((0,9,15,9),fill=highlight)
        d.line((9,8,9,15),fill=dark)
    if palette!=3 and j%5==0:
        for x,y in [(3,4),(5,7),(7,5),(10,5)]:d.line((x,y,x+1,y+1),fill=dark)
    if j%17==0:
        d.line((8,15,6,11,9,9,7,5,10,2),fill=dark)
        d.line((7,11,9,10,9,7),fill=edge)
    return t


def flight(d,pos,neighbor,up):
    x,y=pos
    dx=x-neighbor[0];dy=y-neighbor[1]
    # Ascending stairs are pale; the return stair is inset in shadow.
    def way(a,b):return ((x*16+8)+a*dy+b*dx,(y*16+8)-a*dx+b*dy)
    for step in range(-12,8):
        index=(step+12)%5
        col=([SHADE,GREY,STONE,PALE,LIT] if up else [INK,INK,SHADE,GREY,STONE])[index]
        d.line((way(-8,step),way(7,step)),fill=col)
    for side in (-1,1):
        for i,c in enumerate((INK,GOLD,INK)):
            d.line((way(side*(6+i),-14),way(side*(6+i),7)),fill=c)
    for r,c in [(1,INK),(-1,GOLD)]:
        d.line((way(-4,-4+r),way(0,0+r),way(4,-4+r)),fill=c,width=2)


def stairs(pic,p,level):
    d=ImageDraw.Draw(pic)
    rows=STEPS[level-1]
    for i,(pt,nextpt) in enumerate(rows):
        if pt not in p.ports:raise ValueError((p.id,"unknown stair",pt))
        flight(d,pt,nextpt,i==1)


def upper_walk(pic,p,level):
    basin(pic,level)
    d=ImageDraw.Draw(pic)
    # Preserve every winding stair, one-tile link and turning space of
    # the supplied board. Below-floor art never overlaps the playable path.
    grid=p.dry
    for y,x in zip(*np.nonzero(grid)):
        y=int(y);x=int(x)
        if y+1<p.h and grid[y+1,x]:continue
        a=x*16;b=(y+1)*16
        for i in range(1,4):
            if y+i<p.h and grid[y+i,x]:break
            low=b+(i-1)*16
            d.rectangle((a,low,a+15,low+15),fill=[SHADE,"#3c4d65","#2f3d57"][i-1])
            d.line((a,low+1,a+15,low+1),fill=INK,width=2)
            d.line((a,low+6,a+15,low+6),fill=GREY if i==1 else "#45536b")
            d.line((a+6*(i%2),low+7,a+6*(i%2),low+15),fill=INK)
            if i==1 and (x+y)%4==0 and level<7:shoot(d,a+4,b+7,y,4)
    for y,x in zip(*np.nonzero(grid)):
        x=int(x);y=int(y)
        u=x*16;v=y*16
        pal=0 if level<3 else 1
        if level==2:
            if 13<=x<=15 and y>=22:pal=2
        elif level==3:
            pal=3 if (x in (14,16) and 13<=y<=17) or (x==15 and y==17) or (x==18 and 13<=y<=18) or (x==20 and 13<=y<=18) or (14<=x<=18 and y==23) or (11<=x<=12 and y==13) else 1
        elif level==4 and (x<13 or y>18 or y<12):pal=2
        elif level==6 and x>=17 and y>=23:pal=2
        pic.paste(paving(level,pal,speckle(x,y,79)%41),(u,v))
    if level in (2,4,6,7):
        x,y,r,h={2:(12,5,29,19),4:(17,15,51,44),6:(10,14,52,44),7:(16,8,42,32)}[level]
        rx=x*16+8;ry=y*16+8
        seal=Image.new("RGBA",pic.size)
        ring(ImageDraw.Draw(seal),rx,ry,r,h,DEEP,"#7ca79a",GOLD)
        bitmap=np.repeat(np.repeat(grid,16,0),16,1)
        pixels=np.array(seal)
        pixels[~bitmap,3]=0
        pic.alpha_composite(Image.fromarray(pixels))
    for y,x in zip(*np.nonzero(grid)):
        x=int(x);y=int(y)
        u=x*16;v=y*16
        for dx,dy in [(0,-1),(1,0),(0,1),(-1,0)]:
            if p.inside((x+dx,y+dy)) and grid[y+dy,x+dx]:continue
            # The bright inner lip marks the actual walkable boundary,
            # even when the path loops over a lower ring.
            for i,c in enumerate((INK,PALE if dy!=-1 else STONE,JADE if level<3 else "#b6916c")):
                a=u+int(dx>0)*15-i*dx
                b=v+int(dy>0)*15-i*dy
                d.line((a,b,a+(15 if not dx else 0),b+(15 if not dy else 0)),fill=c)
    if level==2:
        # The broken columns on the second floor are real obstacles.
        # Keep the boulder, its socket and its standing cell uncovered.
        for x,y in [(7,8),(16,9),(17,16),(12,19),(9,17),(20,18)]:
            if not grid[y,x]:column(d,x*16+8,y*16+9,18,True)
    elif level==7:
        for t,b,l,r in [(5,6,13,14),(5,6,18,18),(8,10,11,12),(14,15,13,14),(14,15,18,18),
                        (10,12,20,21),(8,8,24,24)]:
            u=(l+r+1)*8;v=(b+1)*16-5
            if grid[t:b+1,l:r+1].any():continue
            if r==l:
                d.ellipse((u-7,v-11,u+7,v+3),fill=SHADE,outline=INK)
                d.ellipse((u-7,v-14,u+7,v-5),fill=GREY,outline=INK)
            else:column(d,u,v,14,True)
    inset(pic,p,level)
    stairs(pic,p,level)


# Each pair is the actual transfer cell and the first clear tile of the
# landing. Players approach and depart on that same side of the stair.
STEPS=[
    [((14,30),(14,29)),((25,0),(25,1))],
    [((15,26),(15,25)),((0,13),(1,13))],
    [((30,17),(29,17)),((1,14),(2,14))],
    [((31,15),(30,15)),((15,1),(15,2))],
    [((18,33),(18,32)),((15,6),(14,6))],
    [((17,28),(16,28)),((9,24),(8,24))],
    [((11,24),(12,24))],
]


@each(range(207,214))
def tower_rooms(p):
    level=p.data["unova_zone_id"]-206
    p.data["name"]="龙螺旋之塔·"+["水廊","残柱厅","断桥","祭厅","环梯","回廊","塔顶"][level-1]
    if level==1 and p.region=="bw":
        for w in p.warps:
            if w["to"]["map"].endswith("_206"):
                w["to"].update(at=[21,35],arrival_from=[21,34],facing="down")
                w["settled"]=True
    from .relic import start
    start(p,STEPS[level-1][0][1])
    p.art["field_framing"]={"zoom":[1.71,1.65,1.65,1.64,1.49,1.67,1.43][level-1]}
    if level==7:p.art["field_framing"]["views"]=[[16,14,11,12,52]]
    p.depth.append(lambda pic:upper_walk(pic,p,level))
    p.square("quay",(0,0,p.w-1,p.h-1))
    p.existing((0,0,p.w-1,p.h-1))
    checks=[
        [(14,29),(19,26),(19,21),(25,21),(25,1)],
        [(15,25),(7,19),(22,8),(1,13)],
        [(29,17),(16,19),(9,9),(2,14)],
        [(30,15),(15,15),(15,25),(5,20),(5,10),(23,7),(15,2)],
        [(18,32),(13,26),(18,26),(30,14),(14,6)],
        [(16,28),(23,7),(10,13),(8,24)],
        [(12,24),(16,16),(16,12),(22,8)]]
    p.linking(checks[level-1])


def footing(pic,p,late):
    """The entrance rises on a masonry apron, including a water-facing lip.
    Its side sections follow the landing. The lower pier is still open."""
    u=21*16+8 if late else 22*16
    d=ImageDraw.Draw(pic)
    for l,r,b in ((15,16,35),(17,19,36),(24,26,36),(27,28,35)):
        x=l*16;z=r*16+15;v=(b+1)*16
        for offset,c in enumerate([GREY,STONE,PALE,SHADE,DEEP]):
            d.line((x,v-5+offset,z,v-5+offset),fill=c)
        # Short reflection in the water. Keep the edge at the
        # actual end of the landing so boats can pull up beside it.
        for a in range(x+3,z-2,13):
            d.line((a,v+3,a+6,v+3),fill="#416896",width=2)
            d.line((a-2,v+6,a+2,v+6),fill="#8bb9da")
        for dx in range(l,r+1):
            for y in range(34,b+1):
                x0=dx*16
                if (dx+y)%2:
                    d.line((x0+3,y*16+7,x0+13,y*16+7),fill="#b8b59a")
                    d.line((x0+8,y*16+3,x0+8,y*16+7),fill=STONE)
    for x,s in ((15,1),(28,-1)):
        a=x*16+8
        for v in range(531,575,7):
            d.line((a-s*7,v,a-s*6,v+6),fill=SHADE,width=3)
        d.rectangle((a-7,533,a+6,553),fill=GREY,outline=INK)
        d.rectangle((a-5,535,a+2,551),fill=STONE)
        d.line((a+2,536,a+2,551),fill=PALE,width=2)
    for center in (u-47,u+47):
        d.ellipse((center-12,551,center+12,565),fill="#819599",outline=GREY)
        d.ellipse((center-10,552,center+10,563),outline=PALE)
        d.polygon([(center-6,558),(center,554),(center+6,558),(center,561)],fill=JADE)


def parapet(d,u,v):
    # The central surface is broken away. Give the far edge its own
    # courses so the player sees the brick ledge before the sky.
    for y,c in ((4,"#40516a"),(1,GREY),(0,"#8d94a0"),(-3,"#6c798a")):
        d.ellipse((u-202,v-143+y,u+202,v+143+y),fill=c,outline=INK)
    d.ellipse((u-197,v-140,u+197,v+133),fill="#4c556b",outline=STONE,width=2)
    for i in range(96):
        a=i*pi/48
        q=round(202*cos(a));r=round(143*sin(a))
        x=u+q;y=v+r-3
        if i%3!=1:
            d.line((x,y,u+int(q*.96),v+round(r*.96)-3),fill=SHADE,width=2)
        if 0<=i<=48:
            if i%2==0:
                d.line((x+1,y+6,x+1,y+55),fill="#414c66")
                for h in (17,33,49):d.line((x-2,y+h,x+2,y+h),fill=GREY,width=2)
        elif i%8==0:
            d.rectangle((x-10,y-9,x+11,y+6),fill=GREY,outline=INK)
            d.rectangle((x-9,y-11,x+9,y-3),fill=STONE,outline=INK)
            d.line((x-6,y-9,x+5,y-9),fill=PALE)
    for i in range(4):
        a=153+i*5
        d.ellipse((u-a,v-106-i*4,u+a,v+106+i*4),outline="#586078")


def inset(pic,p,level):
    # Traces are inlays in the walking surface. Leave mechanisms, exits
    # and collectibles fully visible. On the spiral mark only the forks.
    d=ImageDraw.Draw(pic)
    if level==5:
        grid=p.dry
        placed=[]
        for x,y in [(18,31),(13,26),(5,19),(7,13),(11,8),(21,7),(29,13),
                    (33,19),(28,25),(23,27),(18,26),(13,18),(18,13),(26,16),(14,6)]:
            if not grid[y,x] or (x,y) in p.ports|p.reserved:continue
            if any(abs(x-a)+abs(y-b)<5 for a,b in placed):continue
            placed.append((x,y))
            u=x*16+8;v=y*16+8
            tint=JADE if (x-18)**2+(y-18)**2>95 else "#96714e"
            d.polygon([(u-6,v),(u,v-6),(u+6,v),(u,v+6)],fill=tint,outline=SHADE)
            d.polygon([(u-3,v),(u,v-3),(u+3,v),(u,v+3)],fill=GOLD,outline=LIT)
    if level==1:
        for x,y in ((16,27),(19,23),(24,19),(24,10),(25,4)):
            if p.dry[y,x] and (x,y) not in p.ports|p.reserved:
                a=x*16+8;b=y*16+8
                d.ellipse((a-6,b-5,a+6,b+5),fill=JADE,outline=DEEP)
                d.arc((a-4,b-3,a+3,b+3),70,345,fill=GOLD)
                d.line((a+3,b+1,a,b+1),fill=GOLD)
    if level==7:
        for x in [12,21]:
            a=x*16+8
            for u,c in ((a-4,GREY),(a+4,GREY),(a,GOLD)):
                d.line((u,371,u,411),fill=c)
            d.polygon([(a-8,391),(a,380),(a+8,391),(a,402)],fill=DEEP,outline=INK)
            d.polygon([(a-4,391),(a,385),(a+4,391),(a,397)],fill=GOLD)
