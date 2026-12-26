"""Seasonal and coast plants drawn on a one-pixel grid.
A trunk lands on its collision foot. The canopy is free to overhang the verge.
"""
from math import sin,pi
from .street_details import (catalog,board,SEA,SPRING,BERRY,BRASS,STRIPE,
    SHADE,SHADOW,IRON,REED,CANE,LIGHT,pansy)
from .tiles import speckle

GROVE=("#234940","#26664c","#418b43","#7eb845","#d2df61")
WAX=("#224344","#276951","#459351","#8aca51","#d5f272")
WIND=("#22414d","#275c51","#39875c","#72bf64","#b3df71")
OLIVE=("#343d39","#535e35","#849342","#afb947","#ede072")
RIME=("#334863","#4d6f90","#87aac0","#c0dce0","#fffdf1")
PINE=("#26374d","#344f5c","#447367","#6f9b8d","#a3ceb1")
DUNE=("#48363d","#865043","#be754c","#deaa5c","#fce597")
ORCHID=("#43365c","#744671","#b75e92","#e892b1","#ffe0b9")
MIST=("#323450","#5b5186","#837db4","#c4addd","#f3deb9")


def quadratic(a,b,c,count):
    for j in range(count+1):
        t=j/count
        yield tuple(round(x+(y-x)*2*t+(x-2*y+z)*t*t) for x,y,z in zip(a,b,c))


def blade(d,a,b,c,p,tone=2,rad=2):
    # A lance-shaped leaf with a bright edge along just one side.
    pts=list(quadratic(a,b,c,11))
    dx=1 if abs(a[1]-c[1])>abs(a[0]-c[0]) else 0
    dy=1-dx
    sides=[]
    for s in (-1,1):
        sides.append([(x+dx*s*r,y+dy*s*r) for i,(x,y) in enumerate(pts)
                      for r in [round(rad*sin(pi*i/11))]])
    d.polygon(sides[0]+sides[1][::-1],fill=p[tone],outline=p[0])
    d.line(pts[2:9],fill=p[min(4,tone+1)])
    if rad>=3:d.line([(x-dx,y-dy) for x,y in pts[3:8]],fill=p[min(4,tone+2)])


def frond(d,x,y,dx,dy,bend,p,tone):
    # Scalloped leaflets along an arcing midrib. Sun catches the top half.
    s=1 if dx>=0 else -1
    q=list(quadratic((x,y),(x+dx*.57,y-bend),(x+dx,y+dy),18))
    rib=[]
    teeth=[]
    for j,(u,v) in enumerate(q):
        r=4*sin(pi*j/18)**.66
        rib.append((u,v-round(r*.8)))
        teeth.append((u-s*(j%3==1),v+round(r*.85)+(j%3==1)))
    d.polygon(rib+teeth[::-1],fill=p[1],outline=p[0])
    d.polygon(rib[1:-1]+q[1:-1][::-1],fill=p[tone])
    d.line(rib,fill=p[0])
    d.line(q[1:-2],fill=p[min(4,tone+1)])
    for j in (3,6,9,12,15):
        u,v=q[j]
        d.line((u,v+1,u-s,v+3),fill=p[tone])
    d.line([(u,v-1) for u,v in q[4:10]],fill=p[3])


@catalog("palm")
def fan(name,style,f):
    im,d=board(46,51)
    p={"wind":WIND,"nut":WAX,"new":GROVE,"breeze":WAX}[style]
    s=-1 if style in ("nut","breeze") else 1
    h={"wind":14,"nut":16,"new":18,"breeze":12}[style]
    x=23+s*2
    d.ellipse((13,43,35,50),fill=SHADOW)
    d.ellipse((16,45,30,49),fill=SHADE)
    trunk=list(quadratic((23,48),(23+8*s,31),(x,h+1),48-h))
    for j,(u,v) in enumerate(trunk[:-1]):
        r=4 if j<5 else 3 if j<20 else 2
        d.line((u-r,v,u+r,v),fill=DUNE[0])
        d.line((u-r+1,v,u+r-1,v),fill=DUNE[1] if j%4==0 else DUNE[2])
        if j%4:d.line((u-r+1,v,u,v),fill=DUNE[3])
        if j%4==3:
            d.line((u-r+1,v+1,u-1,v),fill=DUNE[4])
            d.point((u+r,v-1),fill=DUNE[1])
    for i in (-1,1):
        d.line((23+i,44,23+6*i,47),fill=REED[0],width=2)
        d.line((23+i,44,23+4*i,45),fill=REED[2])
    for dx,dy,bend,v in [(3,15,1,2),(-13,14,2,2),(16,11,5,2),(-22,6,8,2),(19,4,9,3),
                         (-20,-1,10,3),(13,-6,11,2),(-12,-9,11,3),(3,-11,9,3)]:
        frond(d,x,h,dx*s,dy+(2 if style=="wind" and dx>10 else 0),bend,p,v)
    if style in ("nut","new"):
        for i,j in [(-3,2),(2,4),(0,0)]:
            u=x+i;v=h+3+j
            d.ellipse((u-3,v-3,u+3,v+3),fill=REED[1],outline=REED[0])
            d.ellipse((u-2,v-2,u+1,v+1),fill=BRASS[2])
            d.line((u-2,v-1,u,v-2),fill=BRASS[4])
    frond(d,x,h,-7*s,16,2,p,2)
    return im


@catalog("snow_fir")
def evergreen(name,style,f):
    im,d=board(29,45)
    d.ellipse((2,37,26,44),fill=SHADOW)
    d.ellipse((7,39,22,43),fill=SHADE)
    d.rectangle((11,27,17,42),fill=REED[1],outline=IRON)
    d.line((12,32,12,40),fill=REED[3])
    green=style.startswith("upland")
    tone=GROVE if style=="upland_young" else PINE if style=="upland_deep" else WIND
    if style=="upland_young":style="young"
    for i,(y,r) in enumerate([(36,14),(29,12),(22,10),(16,8),(10,5)]):
        if style=="young" and i==0:continue
        if style=="young":y+=4
        a=14+(i//3 if style=="lean" else 0)
        d.polygon([(a,y-r-6),(a-r,y),(a-r//2,y-1),(a-r//3,y+1),(a-2,y),(a+2,y+2),
                   (a+4,y),(a+r,y+1)],fill=PINE[1],outline=PINE[0])
        for j,u in enumerate(range(-r+2,r-1,3)):
            b=y-(j%2)-abs(u)//5
            d.line((a+u,b,a+u//2,b-5),fill=PINE[2] if u>0 else PINE[3],width=2)
        if green:
            d.polygon([(a,y-r-5),(a-r+1,y-3),(a-4,y-5),(a+2,y-2),(a+r-1,y-3)],
                      fill=tone[2],outline=tone[1])
            for u in range(-r+2,r-1,3):
                b=y-4-(r-abs(u))//3
                d.line((a+u,b,a+u//2,b-3),fill=tone[3 if u<=0 else 1],width=2)
                if u<0:d.point((a+u,b-2),fill=tone[4])
            d.line((a-r+3,y-4,a,y-r-4),fill=tone[3],width=2)
            continue
        k=y-(4 if style=="thin" else 2)
        d.polygon([(a,k-r),(a-r+1,k),(a-r//2,k-1),(a,k+1),(a+r//2,k-1),(a+r-1,k)],
                  fill=RIME[2],outline=RIME[1])
        for j,u in enumerate(range(-r+3,r,4)):
            h=k-abs(u)//4+j%2
            d.ellipse((a+u-2,h-4,a+u+2,h+1),fill=RIME[2])
            d.ellipse((a+u-2,h-4,a+u+1,h-1),fill=RIME[4 if u<1 else 3])
        d.polygon([(a,k-r),(a-r+2,k-2),(a+1,k-3),(a+4,k-4)],fill=RIME[3])
        d.line((a-r+3,k-3,a,k-r+1),fill=RIME[4],width=2)
    return im


def spray(d,x,y,p=GROVE,r=7):
    for i,j,s in ((0,-3,1),(-4,-2,.78),(4,-1,.85),(0,1,1)):
        a=x+round(i*r/7);b=y+round(j*r/7);w=round((r-2)*s)
        d.ellipse((a-w,b-w,a+w,b+w),fill=p[1],outline=p[0])
        d.ellipse((a-w+1,b-w+1,a+w-1,b+1),fill=p[2])
        d.line((a-w+2,b-1,a-1,b-w+1,a+1,b-w+1),fill=p[3])
    for i,j in [(-3,4),(2,3),(5,2),(-1,-1)]:
        a=x+round(i*r/7);b=y+round(j*r/7)
        d.line((a-1,b,a,b+1,a+1,b-1),fill=p[2 if i>1 else 3])
        d.point((a,b),fill=p[3 if i>1 else 4])


@catalog("berry")
def hedge(name,style,f):
    # These are flowering hedges, distinct from collectable berry trees.
    im,d=board(32,32)
    d.ellipse((1,24,30,31),fill=SHADE)
    p,tone={"honey":(GROVE,BRASS),"fuchsia":(WIND,ORCHID),"bud":(WAX,BERRY),
            "rim":(PINE,RIME),"lilac":(WIND,MIST)}[style]
    d.rectangle((11,15,19,29),fill=REED[1],outline=IRON)
    d.line((13,24,13,28),fill=REED[3])
    for i in (-1,1):
        d.line((15,27,15+10*i,18),fill=IRON,width=4)
        d.line((15,26,15+9*i,18),fill=REED[2],width=2)
    for x,y,r in ((15,10,8),(7,17,6),(23,16,6),(15,19,7)):
        spray(d,x,y,p,r)
    for i,(x,y) in enumerate(((16,6),(24,13),(11,14),(18,20),(5,17))):
        if style=="bud" and i>=3:continue
        if style=="rim":
            d.ellipse((x-4,y-1,x+5,y+1),fill=RIME[2])
            d.ellipse((x-4,y-2,x+3,y),fill=RIME[4])
        else:pansy(d,x,y,tone)
    return im


@catalog("reed","bamboo")
def banks(name,style,f):
    cane=name=="bamboo"
    w,h=(30,43) if cane else (35,32)
    im,d=board(w,h)
    p=OLIVE if style in ("dusk","reed") else WIND if style=="pool" else GROVE
    if cane:
        d.ellipse((2,h-6,w-2,h-1),fill=SHADOW)
        for i,(u,v) in enumerate(((6,11),(21,8),(14,4))):
            v+=3 if style=="dusk" and i==1 else 0
            d.rectangle((u-2,v,u+2,h-3),fill=p[2],outline=p[0])
            d.line((u-1,v+1,u-1,h-4),fill=p[3])
            for j,y in enumerate(range(v,h-5,8)):
                d.rectangle((u-3,y,u+2,y+2),fill=p[0])
                d.line((u-2,y+1,u+1,y+1),fill=p[4])
                s=-1 if (i+j)%2 else 1
                if i!=2 and (j>1 or (2*i-1)*s<0):continue
                a=min(w-3,max(2,u+s*6))
                d.line((u,y+1,a,y-3),fill=p[0])
                blade(d,(a,y-3),(a+s*4,y-5),(min(w-1,max(0,a+6*s)),y),p,3)
                blade(d,(a,y-3),(a+s*2,y+2),(min(w-1,max(0,a+3*s)),y+4),p,2)
        for a in [6,15,21]:
            blade(d,(a,40),(a-3,36),(a-5,35),WAX)
            blade(d,(a,40),(a+5,35),(a+4,32),p,3)
    else:
        for i,(x,y,s) in enumerate([(8,26,-1),(25,25,1),(16,29,1)]):
            d.ellipse((x-8,y-3,x+7,y+1),fill=SEA[1])
            d.line((x-5,y+1,x+5,y+1),fill=SEA[4])
            for j in (-1,1):
                blade(d,(x,y-2),(x+j*3,y-16),(x+j*7,y-13),p)
            a=x+s*2;b=y-14-3*i
            d.line((a,b,x,y-1),fill=p[1],width=2)
            if style!="pool" or i==2:
                d.rounded_rectangle((a-2,b-8,a+1,b),radius=1,fill=DUNE[1],outline=DUNE[0])
                d.line((a-1,b-6,a-1,b-2),fill=CANE[3])
            blade(d,(x,y-1),(x-s*2,y-9),(x-s*6,y-10),p,3)
    return im


@catalog("sunflower")
def yellow(name,style,f):
    im,d=board(28,31)
    d.ellipse((1,24,27,30),fill=SHADOW)
    for x,y in [(12,6),(22,13),(6,16)]:
        d.line((x,27,x+1,y),fill=GROVE[0],width=3)
        d.line((x,27,x,y),fill=GROVE[3])
        for s in (-1,1):
            blade(d,(x,25),(x+s*6,23),(x+s*5,19 if x!=12 else 18),GROVE)
        for i in range(8):
            u=x+round(4*sin(i*pi/4));v=y+round(4*sin((i+2)*pi/4))
            d.ellipse((u-2,v-2,u+2,v+2),fill=BRASS[3],outline=BRASS[1])
            d.line((u,v-1,u,v),fill=BRASS[4])
        d.ellipse((x-3,y-3,x+3,y+3),fill=REED[1],outline=REED[0])
        d.line((x-2,y,x,y-2,x+1,y-2),fill=BRASS[2])
    return im


@catalog("bulb",frames=12)
def mushroom(name,style,f):
    im,d=board(31,35)
    d.ellipse((1,28,30,34),fill=SHADE)
    for x,y,r,p in ((11,15,11,MIST if style=="plum" else ORCHID),(22,24,8,SEA)):
        d.rectangle((x-3,y-2,x+3,31),fill="#dcbaa4",outline=IRON)
        d.line((x-2,y,x-2,30),fill=LIGHT,width=2)
        d.ellipse((x-r,y-5,x+r,y+3),fill=p[1],outline=p[0])
        for i in range(1-r,r,3):d.line((x+i,y,x+i//2,y+2),fill=p[3])
        d.chord((x-r,y-r,x+r,y+r),180,360,fill=p[2],outline=IRON)
        d.arc((x-r+1,y-r+1,x+r-1,y+r-1),190,303,fill=p[3],width=2)
        d.line((x-r+2,y-1,x+r-3,y-1),fill=p[3])
        brightness=(1+sin(pi*(f+(4 if style=="plum" else 1)+x)/6))/2
        lit=tuple(int(t+brightness*u) for t,u in ((150,105),(171,80),(187,36)))
        for u,v,s in [(-r//3,-r//2,2),(3,-4,1),(0,-r+3,1)]:
            d.ellipse((x+u-s,y+v-s,x+u+s,y+v+s),fill=lit)
        if brightness>.53:d.line((x-4,y+2,x+3,y+2),fill=lit)
        for i in range(3):
            a=(f+4*i+x)%12
            col=(217,255,200,55+min(a,12-a)*32)
            u=x+(-1 if i%2 else 1)*round(7+sin((a+i)*.5)*2)
            v=y+10-a*2
            d.rectangle((u,v,u+1,v+1),fill=col)
    return im


@catalog("cactus")
def dry(name,style,f):
    im,d=board(35,32)
    d.ellipse((1,23,33,31),fill=SHADOW)
    p=WIND
    for x,y,n in ((7,12,10),(26,9,11),(16,5,21)):
        if x!=16:
            d.line((x,y+n-2,16,y+n-2),fill=p[0],width=7)
            d.line((x,y+n-2,16,y+n-2),fill=p[2],width=5)
        d.rounded_rectangle((x-4,y,x+4,y+n),radius=4,fill=p[2],outline=p[0])
        d.line((x-2,y+2,x-2,y+n-2),fill=p[3],width=2)
        d.line((x+2,y+2,x+2,y+n-3),fill=p[1])
        for j in range(y+3,y+n,4):
            d.point((x,j),fill=LIGHT)
            d.line((x-5,j-1,x-4,j),fill=OLIVE[1])
    if style=="bloom":pansy(d,15,3,BERRY)
    for x,y,r in [(6,26,3),(23,26,4),(29,27,2)]:
        d.ellipse((x-r,y-r,x+r,y+2),fill=REED[2],outline=REED[0])
        d.line((x-r+1,y-1,x,y-r+1),fill=STRIPE[3])
    return im


@catalog("mangrove")
def lagoon(name,style,f):
    im,d=board(59,57)
    for x,y,sg in ((18,51,1),(39,53,-1)):
        d.ellipse((x-14,y-6,x+15,y+1),fill="#316d85")
        d.line((x-10,y+1,x-3,y+1),fill=SEA[4])
        d.line((x+3,y+2,x+9,y+2),fill=SEA[3])
        for j in (-2,1,-1,2):
            u=x+j*6
            path=[(x+sg*5,24),(x+sg,37),(u,44),(u-j,50+(j%3))]
            d.line(path,fill=REED[0],width=6)
            d.line(path,fill=REED[1],width=3)
            d.line([(a-1,b) for a,b in path],fill=REED[3])
            d.line((u-j-2,path[-1][1],u-j+4,path[-1][1]),fill=SEA[3])
        for j in (-1,1):
            d.line((x+sg,33,x+j*10,18),fill=REED[0],width=6)
            d.line((x+sg,33,x+j*10,18),fill=REED[2],width=3)
    for i,(a,b,r) in enumerate([(28,14,12),(13,19,11),(43,18,10),(17,26,9),(31,24,12),(47,28,10)]):
        spray(d,a,b,WIND if i in (0,3,5) else GROVE,r)
        if style=="bud" and i%2==1:pansy(d,a-2,b-3,BRASS)
    return im


def endgrain(d,x,y,r,k=REED):
    for i in range(r,0,-1):
        c=(k[0],k[2],k[3],k[4],k[2],k[3],k[2])[min(6,r-i)]
        d.ellipse((x-i,y-i,x+i,y+i),fill=c)
    d.line((x-r+2,y+2,x-r//2,y+1),fill=k[1])


@catalog("stump","driftwood","log")
def wood(name,style,f):
    w,h={"stump":(35,26),"log":(45,26),"driftwood":(45,25)}[name]
    im,d=board(w,h)
    d.ellipse((0,h-9,w-1,h-1),fill=SHADOW)
    if name=="stump":
        d.polygon([(8,9),(27,9),(29,17),(33,21),(26,23),(21,20),(15,24),(12,22),(2,23),(7,17)],
                  fill=REED[1],outline=REED[0])
        for x,i in ((10,-4),(15,0),(21,1),(26,3)):
            d.line((x,11,x+i,20),fill=REED[2],width=3)
            d.line((x,13,x+i,19),fill=REED[3])
        for i,c in enumerate([REED[0],REED[2],REED[4],REED[2],REED[3],REED[2],REED[4]]):
            d.ellipse((5+i*2,2+i,29-i*2,15-i),fill=c)
        d.line((9,6,16,8),fill=REED[1])
        if style=="moss":
            spray(d,6,17,WIND,5)
            blade(d,(25,9),(23,3),(21,1),GROVE)
            blade(d,(25,9),(27,4),(30,5),GROVE)
    else:
        y=h-9
        p=STRIPE if name=="driftwood" else REED
        x=w-8
        d.ellipse((0,h-9,w-1,h-1),fill=SHADOW)
        d.ellipse((x-5,5,x+6,18),fill=p[1],outline=REED[0])
        d.polygon([(4,y-5),(x-2,5),(x+4,17),(10,y+6)],fill=p[2],outline=REED[0])
        d.line((6,y-4,x-2,7),fill=p[3],width=2)
        d.line((9,y,x+2,11),fill=p[1])
        d.line((9,y+3,x+1,14),fill=p[1],width=2)
        if name=="driftwood":
            d.line((19,11,16,4,17,1),fill=REED[0],width=4)
            d.line((19,11,16,4,17,1),fill=p[3],width=2)
            d.line((19,10,22,4),fill=REED[1],width=2)
        else:
            for x,y0 in [(18,12),(30,8)]:spray(d,x,y0,WIND,4)
        endgrain(d,8,y,7)
    return im


@catalog("hay")
def bales(name,style,f):
    im,d=board(46,28)
    d.ellipse((1,16,45,27),fill=SHADE)
    for x,y in ((7,17),(29,18),(18,8)):
        d.ellipse((x+4,y-6,x+15,y+6),fill=BRASS[1],outline=REED[0])
        d.rectangle((x,y-6,x+10,y+6),fill=BRASS[2],outline=REED[0])
        d.rectangle((x+1,y-5,x+13,y+3),fill=BRASS[3])
        for j in (-3,0,3):d.line((x+3,y+j,x+13,y+j-1),fill=BRASS[4])
        for i in (6,10):d.line((x+i,y-5,x+i+1,y+1,x+i,y+5),fill=REED[1])
        endgrain(d,x,y,6,BRASS)
    return im


def season(p,name,x,y,v):
    if name=="palm":return ("wind","breeze","wind","new","nut","breeze")[v%6]
    if name=="mushwood":
        if p.id=="galar_stow" or v%6==1:return ("orchid","dusk","low")[(v>>6)%3]
        return ("bluewood","cyanwood","dawnwood","nightwood","bluewood")[(v>>5)%5]
    if name=="snowtree":return ("high","east","frost","twilight")[v%4]
    if name=="snow_fir":
        if p.id=="alola_hokulani":return ("upland","upland_deep","upland_young")[v%3]
        return ("lean","snow","young","thin","snow")[v%5]
    if name=="berry":
        if p.terrain((x,y)) in ("snow","snowbank","drift") or p.id.startswith("crown_"):return "rim"
        return ("honey","lilac","bud","fuchsia")[speckle(x//14,y//9,p.salt)%4]
    if name=="bamboo":return "dusk" if v%5==0 else "green"
    if name=="reed":return "pool" if v%3==0 else "reed"
    if name=="mangrove":return "bud" if v%3==0 else "green"
    if name=="bulb":return "plum" if v%2 else "rose"
    if name=="stump":return "moss" if v%3 else "plain"
    if name=="cactus":return "plain" if v%3 else "bloom"
    return "plain"


@catalog("snowtree")
def spruce(name,style,f):
    # Dense stands have a broader lower skirt than the street firs.
    im,d=board(34,44)
    lean=1 if style=="east" else -1 if style=="twilight" else 0
    lo=2 if style=="frost" else 0
    d.ellipse((1,33,32,43),fill=SHADOW)
    d.ellipse((7,34,26,42),fill=SHADE)
    d.rectangle((13,27,20,42),fill=REED[1],outline=IRON)
    d.line((14,32,14,40,17,40),fill=REED[3])
    for i,(r,b) in enumerate(((16,36),(15,28),(12,21),(9,14),(5,8))):
        x=16+round(lean*i/2)
        y=b+(lo if i<4 else lo//2)
        d.polygon([(x-r,y-1),(x-6,y-r),(x,y-r-4),(x+r,y-2),(x+r-4,y+1),
                   (x+5,y),(x+2,y+2),(x-4,y+1),(x-6,y-1),(x-r+3,y+1)],
                   fill=PINE[1],outline=PINE[0])
        for side in (-1,1):
            for j in range(r-2,0,-4):
                u=x+side*j
                h=y-abs(j-r//2)//3-((j+i)%3)
                d.line((u,h+1,u-side*3,h-4),fill=PINE[2 if side>0 else 3],width=2)
        edge=y-3-(style=="twilight")
        d.polygon([(x-r+2,edge-1),(x,edge-r-2),(x+r-1,edge)],fill=RIME[2])
        for j in range(r-3,-1,-4):
            for side in (1,-1):
                u=x+side*j
                h=edge-abs(j-r//2)//3-(j+i+side+1)%3
                d.ellipse((u-3,h-3,u+2,h+1),fill=RIME[1])
                d.ellipse((u-3,h-4,u+2,h),fill=RIME[2])
                d.ellipse((u-3,h-4,u+1,h-1),fill=RIME[4 if side<0 and i>0 else 3])
        d.polygon([(x,edge-r),(x-r+3,edge-3),(x-1,edge-2),(x+3,edge-3)],fill=RIME[3])
        d.line((x-r+3,edge-3,x,edge-r-1,x+1,edge-r),fill=RIME[4],width=2)
    return im


@catalog("mushwood")
def toadstool(name,style,f):
    """Three levels of shelves and spore lights along the twilight path."""
    if style.endswith("wood"):return gloaming(style)
    im,d=board(34,47)
    glow=("#392e4a","#603f75","#905597","#db88b1","#ffd5c3") if style=="orchid" else MIST
    lean=2 if style=="orchid" else -1
    d.ellipse((1,37,32,46),fill=SHADE)
    d.polygon([(6,42),(11,36),(14,18),(22,18),(22,35),(27,43),(18,42),(12,44)],
              fill=MIST[1],outline=MIST[0])
    d.polygon([(9,41),(13,36),(15,16),(20,16),(19,35),(21,40),(15,39)],fill=MIST[2])
    d.line((12,40,15,33,16,24),fill="#96d2d2",width=2)
    d.line((22,38,20,35,20,27),fill=MIST[0])
    def dome(x,y,r,h,ramp):
        d.ellipse((x-r,y-3,x+r,y+4),fill=ramp[1],outline=ramp[0])
        d.ellipse((x-r+2,y-2,x+r-2,y+2),fill=ramp[3])
        for i in range(-r+2,r-1,3):d.line((x+i,y-2,x+int(.7*i),y+1),fill=ramp[4])
        d.pieslice((x-r,y-h,x+r,y+h),180,360,fill=ramp[2],outline=ramp[0])
        d.arc((x-r+1,y-h+1,x+r-1,y+h-1),210,309,fill=ramp[3],width=2)
        d.line((x-r+1,y-1,x+r-1,y-1),fill=ramp[1],width=2)
        for i,u in enumerate(range(-r+3,r-1,6)):
            v=y-3-round((h-6)*(.25 if i%2==0 else .67))
            q=1+i%2
            d.ellipse((x+u-q,v-q,x+u+q,v+q),fill=ramp[4])
            d.point((x+u-1,v-1),fill="#ffffe3")
    dome(16+lean,16 if style!="low" else 21,14,14,glow)
    dome(9,26,9,8,glow)
    dome(24,32,8,8,SEA)
    for x,y in ((4,41),(10,43),(27,42),(30,40)):
        d.line((x,y,x+1,y-4),fill=SEA[2])
        d.rectangle((x,y-5,x+1,y-4),fill=SEA[4])
    return im


def gloaming(style):
    """Irregular cool crowns. Dark stems keep the violet fruiting bodies legible."""
    im,d=board(36,48)
    v=("bluewood","cyanwood","dawnwood","nightwood").index(style)
    tone=[("#1d2137","#283459","#365279","#417699","#7fc7c5"),
          ("#19263e","#253d59","#2d626e","#389183","#85d2a0"),
          ("#24203d","#353157","#4f4f83","#7670ae","#96b9d4"),
          ("#1e203c","#292e55","#39466c","#486285","#799bac")][v]
    d.ellipse((0,36,35,47),fill=SHADE)
    trunk=("#251e37","#3a2a4c","#5d4671","#846479")
    d.polygon([(13,26),(26,27),(22,37),(27,44),(18,43),(7,46),(14,39)],fill=trunk[1],outline=trunk[0])
    d.line((12,42,16,36,16,28),fill=trunk[2],width=2)
    d.line((18,37,23,31),fill=trunk[3])
    def tuft(x,y,r):
        h=r*4//5+1
        d.ellipse((x-r,y-h,x+r,y+h),fill=tone[1],outline=tone[0])
        d.ellipse((x-r+1,y-h+1,x+r-2,y+h-3),fill=tone[2])
        for i in range(r*2):
            u=(i*45+6*v)% (2*r-2)-r+1
            w=(i*17+y*39)% (h+2)-h+1
            if u*u+w*w>(r-1)**2:continue
            a,b=x+u,y+w
            d.line((a-1,b,a,b+1,a+2,b-1),fill=tone[1 if w>0 or i%3==0 else 3],width=2)
            if (i+v)%4==0:d.line((a-1,b-1,a,b),fill=tone[4 if w<0 else 3])
    for x,y,r in ((18,26,14),(8,28,8),(28,25,8),(12,18,11),(24,15,10),(16,10,9)):
        tuft(x+v%2,y+v%3-1,r)
    for x,y in ((6,29),(12,30),(27,27),(30,25)):
        k=4+(x*19+v*5)%8
        for j in range(k):
            u=x+int(sin(.64*j+x))
            d.line((u,y+j,u+1,y+j),fill=tone[1+j%3])
            if (j+v)%5==0:d.line((u-2,y+j,u+1,y+j),fill=tone[3])
        if (x+v)%3==0:
            d.rectangle((u-1,y+k,u+1,y+k+2),fill="#88e4c4")
            d.point((u,y+k+1),fill="#fff5a6")
    if v in (0,2):
        for x,y in ((5,39),(9,36),(29,41)):
            d.line((x,y,x,y+4),fill=tone[3])
            d.ellipse((x-3,y-2,x+3,y+1),fill=MIST[3] if v==0 else "#e27fba",outline=MIST[0])
    return im
