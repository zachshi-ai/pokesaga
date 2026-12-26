"""Sky and rift effects. The edge of each ledge follows the collision grid."""
from math import pi, sin, cos
from PIL import Image, ImageDraw
import numpy as np

from .tiles import speckle
from .plan import VECTORS

VIOLET=("#231f3e","#39315d","#4d477c","#74679a","#a092c0","#e2d5ef")
GOLD=("#4f334e","#713f4a","#b96a53","#efaa63","#ffe392","#ffffd6")
JADE=("#253958","#294869","#357d93","#54bec6","#9ef6e4","#e5fff3")
DAY=("#424662","#645674","#955779","#d59477","#ecc676","#fff5bd")


def clouds(im,seed):
    w,h=im.size
    d=ImageDraw.Draw(im)
    for y in range(0,h,6):
        t=y/h
        d.rectangle((0,y,w,y+5),(86+int(107*t),149+int(68*t),222+int(14*t)))
    for j,y0 in enumerate((65,149,256,330,433)):
        for i in range(-1,w//92+2):
            k=speckle(i,j,seed)
            x=i*92+k%63
            y=y0+(k>>4)%30
            for n in range(-4,5):
                u=x+16*n
                r=14+speckle(n,x,36)%17
                v=y+abs(n)*5
                colors=(("#8cbae3","#a9d7f2","#c4e3ff","#dbf4ff") if j%2==0 else
                        ("#a3bfe7","#c9e1f6","#ebf7ff","#fffffb"))
                for z,c in zip((7,4,1,0),colors):
                    d.ellipse((u-r,v-r+z,u+r,v+z),c)
                d.ellipse((u-r+1,v-r+4,u+r-1,v-1),colors[2])
                d.rectangle((u-r,v-6,u+r,v),colors[1])
                d.line((u-r-6,v+8,u+r-4,v+8),colors[1])
                d.line((u-r-3,v+11,u+r-12,v+11),colors[2])
    # The hills below the clouds have a desaturated blue silhouette.
    for i in range(7):
        u=int(speckle(i,11,seed)%w)
        v=int(speckle(i,17,seed)%h)
        for dx,dy,z in [(-16,4,10),(15,8,15),(0,0,19)]:
            x,y=u+dx,v+dy
            c=["#799bc9","#96bedc","#c0dfec","#e8fbfb"]
            d.polygon([(x-z,y),(x-10,y+19),(x+4,y+31),(x+z,y)],c[1])
            d.polygon([(x-z,y),(x-10,y+19),(x+4,y+31),(x,y)],c[0])
            d.ellipse((x-z,y-4,x+z,y+4),c[2])
            d.arc((x-z,y-3,x+z,y+4),164,339,c[3],2)
            for h1 in (7,11,4):
                t=x-6+h1
                d.polygon([(t-3,y),(t,y-h1),(t+3,y)],c[1])
    for i in range(104):
        k=speckle(i,1,seed)
        u=k%w;v=(k>>12)%h
        r=5+k%30
        d.line((u-r,v,u+r,v),"#deeff6")
        if i%3==1:d.line((u-5,v+3,u+5,v+3),"#e6fffe")


def cosmos(im,seed,cx,cy):
    w,h=im.size
    d=ImageDraw.Draw(im,"RGBA")
    for y in range(0,h,6):
        t=round(10*sin(y/71+seed%10))
        d.rectangle((0,y,w,y+5),(42+t,33+t//2,77+t))
    # Fragmented aurora bands converge at the vanishing point.
    for i in range(3):
        color=((98,79,190),(179,64,172),(38,161,180))[i]
        for s in range(7,0,-1):
            path=[]
            for x in range(-4,w+6,5):
                a=(x-cx)/99.+i*2*pi/3
                y=cy+round((x-cx)*sin(a)*.77)
                path.append((x,y))
            d.line(path,(*color,13 if s>1 else 37),s*s*2)
    for i in range(w*h//154):
        k=speckle(i,39,seed)
        x=k%w;y=(k>>12)%h
        c=(VIOLET[3],JADE[3],VIOLET[4],VIOLET[2])[k%4]
        d.point((x,y),c)
        if k%32==3:
            d.line((x-1,y,x+1,y),c)
            d.line((x,y-2,x,y+2),c)
            d.point((x,y),"#ffeec7")
    # Distant chunks of masonry recede into the dark.
    for i in range(w*h//3150):
        k=speckle(i,71,seed)
        x=k%w;y=(k>>14)%h
        r=2+(k>>8)%9
        h1=r*(1+k%3)
        if i%4==0:h1=-h1
        d.polygon([(x-r,y),(x+r,y-1),(x+r//2,y+h1),(x,y+h1+1),(x-r,y+h1//2)],VIOLET[1],VIOLET[0])
        d.polygon([(x,y+2),(x+r,y-1),(x+r//2,y+h1),(x,y+h1+1)],VIOLET[2])
        d.polygon([(x-r,y),(x,y-r//2),(x+r,y),(x,y+r//3+1)],VIOLET[3],VIOLET[1])
        d.line((x-r,y,x,y-r//2),VIOLET[4])
    for n in (47,35,33,31,28):
        color=(219,87,168,30) if n>33 else GOLD[3] if n==33 else VIOLET[0]
        d.ellipse((cx-n,cy-n,cx+n,cy+n),color)
    d.arc((cx-32,cy-32,cx+32,cy+32),190,305,GOLD[5],3)
    d.arc((cx-50,cy-8,cx+50,cy+8),348,195,GOLD[4])
    d.arc((cx-44,cy-6,cx+44,cy+6),26,184,GOLD[2])


def serration(d,u,v,seed,light):
    """Underside of a solid 16px slab. Clipped where a lower path crosses it."""
    c=DAY if light else VIOLET
    for i in range(4):
        k=speckle(u//4+i,v,seed)
        x=u+i*4
        h=k%21+9
        d.rectangle((x,v,x+3,v+h-3),c[1])
        d.line((x+1,v+4,x+1,v+h-1),c[2],2)
        d.line((x+2,v+5,x+2,v+h//2),c[3])
        d.line((x+3,v+4,x+3,v+h-1),c[0])
        d.point((x+1,v+h),c[0])
    d.rectangle((u,v,u+15,v+5),c[1])
    d.line((u,v+1,u+15,v+1),c[4])
    d.line((u+1,v+2,u+14,v+2),c[2])
    d.line((u,v+4,u+15,v+4),c[0])


def horizon(p, day=False, sun=(89,62)):
    p.sheltered=True
    def render(pic):
        backdrop=Image.new("RGB",pic.size)
        if day:clouds(backdrop,p.salt)
        else:cosmos(backdrop,p.salt,*sun)
        rock=ImageDraw.Draw(backdrop)
        mask=(p.land=="crag") & (p.road=="")
        ink=ImageDraw.Draw(pic)
        for y,x in np.ndindex(mask.shape):
            if mask[y,x]:continue
            tint=DAY if day else VIOLET
            if p.base_at((x,y))=="crag":tint=JADE if not day else GOLD
            for i,j in VECTORS:
                q=x+i,y+j
                if not p.inside(q) or not mask[q[1],q[0]]:continue
                if j==1:
                    if p.base_at((x,y))!="crag":
                        serration(rock,x*16,y*16+16,p.salt,day)
                    else:
                        rock.rectangle((x*16,y*16+16,x*16+15,y*16+18),tint[1])
                for offset,c in enumerate((tint[0],tint[4],tint[2])):
                    a=x*16+(15-offset if i==1 else offset if i else 0)
                    b=y*16+(15-offset if j==1 else offset if j else 0)
                    ink.line((a,b,a+(0 if i else 15),b+(0 if j else 15)),c)
                if (x+y)%3:continue
                u=x*16+8+i*5;v=y*16+8+j*5
                ink.ellipse((u-2,v-2,u+2,v+2),tint[3],tint[1])
                ink.point((u,v),tint[5])
        matte=Image.fromarray(np.repeat(np.repeat(mask,16,axis=0),16,axis=1).astype("uint8")*255)
        pic.paste(backdrop,(0,0),matte)
    p.feature(render)


def span(p,x,y,stop,vertical,day=False):
    """A separately edged glass bridge. Move across any of the three files."""
    if vertical:p.square("frost",(x-1,y,x+1,stop))
    else:p.square("frost",(x,y-1,stop,y+1))
    def trim(pic):
        d=ImageDraw.Draw(pic)
        t=GOLD if day else JADE
        tile=("#d8d5df","#ebe4dd","#fdf4df") if day else ("#518495","#689fae","#81babc")
        start=y if vertical else x
        for n in range(start*16,stop*16+16):
            def line(l,r,color):
                a=(x*16+l,n,x*16+r,n) if vertical else (n,y*16+l,n,y*16+r)
                d.line(a,color)
            line(-16,31,t[0])
            line(-15,30,t[2])
            line(-14,29,t[4])
            line(-13,28,t[1])
            line(-11,26,tile[0] if n%8==0 else tile[2] if n%8==1 else tile[1])
            if n%16 in (0,1,2):continue
            for a in (-13,27):line(a,a+1,t[5] if n%16==8 else t[3])
        for n in range(start,stop+1,2):
            u=x*16+8 if vertical else n*16+8
            v=n*16+8 if vertical else y*16+8
            d.polygon([(u-4,v),(u,v-4),(u+4,v),(u,v+4)],t[3],t[2])
            d.point((u,v),t[5])
    p.feature(trim)



def windsock(t):
    im=Image.new("RGBA",(68,71))
    d=ImageDraw.Draw(im)
    ink=VIOLET[0]
    d.ellipse((11,62,49,70),(18,38,65,69))
    d.rounded_rectangle((8,56,32,66),3,JADE[2],ink)
    d.rectangle((10,55,30,62),JADE[4],ink)
    d.rectangle((14,49,26,60),JADE[1],ink)
    d.rectangle((18,8,22,56),DAY[2],ink)
    d.line((19,9,19,54),DAY[5])
    d.ellipse((16,4,24,12),GOLD[3],ink)
    d.point((19,6),GOLD[5])
    d.polygon([(5,20),(11,15),(11,25)],JADE[3],ink)
    d.line((8,20,31,20),ink,2)
    d.line((20,20,31,11),ink)
    d.line((20,20,31,29),ink)
    for x in range(29,65):
        a=pi*(t-x/6)/6
        y=20+round((x-29)*(sin(a)+.3)/7)
        h=9-(x-29)//6
        base=("#762d51","#ae4254","#e85859","#ff8260","#ffdd7c") if x//6%2 else VIOLET
        d.line((x,y-h,x,y+h),ink)
        d.line((x,y-h+1,x,y+h-1),base[1] if base!=VIOLET else base[3])
        d.line((x,y-h+1,x,y+h-3),base[2] if base!=VIOLET else base[5])
        d.point((x,y-h+2),base[4])
    d.ellipse((26,11,32,29),VIOLET[2],ink)
    d.ellipse((27,13,30,27),VIOLET[0])
    return im



def shard(d,x,y,r,tint,turn=1):
    top=y-(r*2)*turn
    bottom=y+(r*2)*turn
    d.polygon([(x-r,y),(x,top),(x+r,y),(x,bottom)],tint[1],VIOLET[0])
    d.polygon([(x-r+1,y),(x,top+turn*2),(x+r-1,y),(x,bottom-turn*3)],tint[3])
    d.polygon([(x-r+1,y),(x,top+turn*2),(x,y)],tint[4])
    d.polygon([(x+1,y),(x+r-1,y),(x,bottom-turn*3)],tint[2])
    d.line((x-r+1,y,x,y-turn*2,x+r-2,y),tint[5])
    if r>3:d.line((x-1,top+turn*4,x-2,top+turn*6),tint[5])


def needle(gold, size=28, inverse=False):
    im=Image.new("RGBA",(27,size+25))
    d=ImageDraw.Draw(im)
    c=GOLD if gold else JADE
    for dx,k in enumerate((0,3,4,3,2,2,3,3,2,1,0)):
        d.line((dx+8,20,dx+8,size+16),VIOLET[k])
    for y,w in ((size+14,10),(size+18,12),(21,8),(18,10)):
        d.rectangle((13-w,y,13+w,y+4),VIOLET[2],VIOLET[0])
        d.line((14-w,y+1,12+w,y+1),VIOLET[4])
        d.line((17-w,y+2,9+w,y+2),c[3])
    for i in range(30,size+11,13):
        d.polygon([(10,i),(13,i-4),(16,i),(13,i+4)],VIOLET[1],VIOLET[0])
        d.line((13,i-1,13,i+1),c[4])
    shard(d,13,8,4,c)
    return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if inverse else im


def orrery(t):
    im=Image.new("RGBA",(118,122))
    d=ImageDraw.Draw(im)
    cx=59
    for y,r,k in ((107,45,1),(102,39,3),(96,31,2),(91,26,0)):
        d.ellipse((cx-r,y-9,cx+r,y+10),VIOLET[k],VIOLET[0])
        d.arc((cx-r+2,y-11,cx+r-2,y+7),0,180,GOLD[3],2)
        d.arc((cx-r+2,y-11,cx+r-2,y+7),16,96,GOLD[4])
    for i in range(7):
        u=cx+round(33*cos(i*pi/6))
        v=100+round(9*sin(i*pi/6))
        d.line((u,v,u,v+3),JADE[4] if (t//2+i)%3==0 else JADE[2])
    d.polygon([(42,95),(56,61),(63,61),(76,95)],VIOLET[2],VIOLET[0])
    d.line((58,70,55,94),GOLD[3],2)
    a=t*pi/6
    # Three inclined concentric rings, with the crystal at the common focus.
    def ring(rx,ry,angle,front,tint):
        points=[]
        for i in range(37):
            t=i*pi/36+pi*front
            x,y=rx*cos(t),ry*sin(t)
            points.append((cx+round(x*cos(angle)-y*sin(angle)),51+round(x*sin(angle)+y*cos(angle))))
        d.line(points,tint[0],5)
        d.line(points,tint[2],3)
        d.line([(u,v-1) for u,v in points],tint[4])
        u,v=points[17]
        d.ellipse((u-3,v-3,u+3,v+3),tint[3],tint[0])
        d.point((u-1,v-1),tint[5])
    for n in (1,0):
        ring(46,37,-.37,n,GOLD)
        ring(31,int(17*sin(a)),.88,n,JADE)
        if n:shard(d,59,51+round(3*cos(a)),12,JADE)
        ring(53,10,-.29,n,GOLD)
    return im


def roundel(p,x,y,r=30,tint=GOLD):
    def paint(pic):
        u=x*16+8;v=y*16+8
        d=ImageDraw.Draw(pic)
        for n,c in ((r,tint[0]),(r-2,tint[3]),(r-3,tint[1]),(r-7,tint[4]),(r-8,VIOLET[3])):
            d.ellipse((u-n,v-n,u+n,v+n),c)
        for i in range(12):
            a=pi*i/6
            m=u+round((r-5)*cos(a));k=v+round((r-5)*sin(a))
            d.ellipse((m-1,k-1,m+1,k+1),tint[4])
        for i,j in VECTORS:
            d.polygon([(u-5*i-5*j,v-5*j-5*i),(u+i*(r-10),v+j*(r-10)),
                       (u+5*i+5*j,v+5*j+5*i)],tint[3],tint[2])
        d.ellipse((u-6,v-6,u+6,v+6),tint[2],tint[0])
        d.ellipse((u-3,v-3,u+3,v+3),tint[4])
    p.feature(paint)



def vault(p,*columns):
    """Inverted spires fixed to distant slabs, entirely over the void."""
    def paint(pic):
        above=Image.new("RGBA",pic.size)
        d=ImageDraw.Draw(above)
        for x,y,height,amber in columns:
            u,v=x*16+8,y*16
            a,b=u-23,v+8
            d.polygon([(a,v),(u-16,v-6),(u+12,v-8),(u+23,v-3),(u+23,b),(u+13,b+5),(u-19,b+4)],VIOLET[2],VIOLET[0])
            d.polygon([(a,v),(u-16,v-6),(u+12,v-8),(u+23,v-3),(u+12,v+3),(u-19,v+3)],VIOLET[3],VIOLET[0])
            d.line((a+1,v,u-16,v-5,u+12,v-7),VIOLET[4])
            col=needle(amber,height,True)
            above.alpha_composite(col,(u-13,b+3))
        # Cells of a closer path, even a single stone, must remain visible.
        gap=(p.land=="crag") & (p.road=="")
        alpha=np.asarray(above.getchannel("A"))*np.repeat(np.repeat(gap,16,axis=0),16,axis=1)
        pic.paste(above,(0,0),Image.fromarray(alpha))
    p.feature(paint)



def counterflow(w,h,t,phase=0,under=None):
    """Rising volleys of droplets pass beneath a clear three-file crossing."""
    im=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(im)
    u=w//2
    for v in (13,h-13):
        d.ellipse((1,v-11,w-2,v+11),VIOLET[0])
        for r,c in enumerate((VIOLET[3],VIOLET[2],VIOLET[0],JADE[2],JADE[3])):
            d.ellipse((2+r*2,v-11+r,w-3-2*r,v+6-r),c)
        d.arc((12,v-5,w-13,v+1),182,356,JADE[4],2)
    t=(phase+t)%12
    for row in range(12,h-12):
        u0=u+round(2*sin((row+3*t)*pi/18))
        span=w//3+int(abs(row-h/2)/h*9)
        d.line((u0-span,row,u0+span,row),JADE[5])
        d.line((u0-span+2,row,u0+span-2,row),JADE[3])
        d.line((u0-span+6,row,u0+span-6,row),JADE[2])
        d.line((u0+6,row,u0+span-11,row),JADE[3])
    for j in range(w//2):
        n=speckle(j,31,phase)
        x=u+n%(w*2//3)-w//3
        speed=2+n%2
        for y in range(12+n%24-((t*speed)%(12*speed)),h+35,12*speed):
            top=max(12,y)
            b=min(h-13,y+6+n%17)
            if b<top:continue
            tint=JADE[3+(n>>6)%3]
            d.line((x,top,x,b),tint,1+n%2)
            if n%4==0:d.point((x-1,top),JADE[5])
        if j%3:continue
        for s in (-1,1):
            v=13+(n-4*t)%(12*((h-27)//12))
            q=round(w*.5+s*(w//3+5+n%7))
            d.ellipse((q-1,v-1,q+1,v+1),JADE[4])
            d.line((q,v+2,q,v+4),JADE[2])
    for j in range(24):
        n=speckle(j,15,phase)
        v=10 if j%2 else h-17
        x=12+n%(w-24)
        v-=int(3*cos(pi*(t+j)/6))
        r=n%5+2
        d.ellipse((x-r,v-r,x+r,v+r),JADE[3])
        d.ellipse((x-r,v-r,x+r,v+r-2),JADE[4] if n%3 else JADE[5])
    if under:
        top,end=under
        d.rectangle((0,top-5,w-1,end+4),(37,43,77,106))
        d.rectangle((0,top,w-1,end),(0,0,0,0))
    return im



def altar(t):
    im=Image.new("RGBA",(136,128))
    d=ImageDraw.Draw(im)
    h=65+round(3*cos(t*pi/6))
    for i in range(5):
        x=3+i*8;y=122-6*i
        d.polygon([(x,y-6),(x+9,y-12),(126-x,y-12),(135-x,y-6),
                   (135-x,y),(126-x,y+4),(x+9,y+4),(x,y)],VIOLET[2],VIOLET[0])
        d.line((x+2,y-5,x+9,y-1,126-x,y-1,133-x,y-5),GOLD[3] if i in (0,4) else VIOLET[4],2)
        d.line((x+2,y-8,133-x,y-8),VIOLET[3],3)
    for dx in (1,-1):
        x=68+dx*54
        d.polygon([(x-9,101),(x-7,52),(x,30),(x+7,52),(x+9,101)],VIOLET[2],VIOLET[0])
        d.line((x-6,92,x,39,x+4,77),GOLD[3],2)
        d.line((x-2,85,x-2,59),VIOLET[4])
        for y in (62,89):
            d.rectangle((x-9,y,x+9,y+5),GOLD[3],VIOLET[0])
            d.line((x-7,y+1,x+7,y+1),GOLD[4])
        shard(d,x,h-48,6,JADE)
    for i,c in enumerate((VIOLET[0],GOLD[1],GOLD[3],GOLD[4],GOLD[2],GOLD[0],VIOLET[3],VIOLET[2])):
        r=44-i
        d.ellipse((68-r,53-r,68+r,53+r),c)
    for i in range(24):
        a=i*pi/12
        x=68+round(40*cos(a));y=53+round(40*sin(a))
        if i%3==0:
            d.ellipse((x-4,y-4,x+4,y+4),GOLD[2],GOLD[0])
            d.ellipse((x-2,y-2,x+2,y+2),JADE[4] if (i+t)%12<5 else JADE[2])
        else:d.point((x,y),GOLD[5])
    for i in range(7):
        a=i*360//7-t*30
        d.arc((37+i*3,22+i*3,99-i*3,84-i*3),a,a+218,JADE[i%3+2],2)
    shard(d,68,h-12,10,GOLD)
    for i in range(6):
        a=(t+i*2)*pi/6
        x=68+round(23*sin(a));y=53+round(23*cos(a))
        d.line((x-1,y,x+1,y),GOLD[4])
        d.line((x,y-1,x,y+1),GOLD[5])
    return im
