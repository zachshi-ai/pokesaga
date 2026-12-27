"""Five walkable League floors. Engraving is ground, not a new obstacle."""
from math import cos, sin, tau
from PIL import ImageColor, ImageDraw
from .tiles import speckle

U,V=232,152


def circle(d,x,y,r,col,w=1):
    d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=w)


def point(r,t):
    return U+round(r*cos(t)),V+round(r*sin(t))


def fighting(d,theme,machinery):
    ink,mid,light,high,fill=theme
    for left in (60,328):
        # Parallel strips of the training mat extend between the gongs.
        d.rounded_rectangle((left,82,left+76,265),8,fill=(*ImageColor.getrgb(fill),62),
                            outline=mid,width=2)
        for u in (left+6,left+70):
            d.line((u,89,u,257),fill=high)
        for v in range(136,224,10):
            d.line((left+12,v,left+64,v),fill=(66,56,72,45))
    for x in (120,344):
        for y in (105,249):
            circle(d,x,y,31,mid,3)
            circle(d,x,y,27,high)
            for shift in (-1,1):
                d.line((x+shift*19,y,x+shift*8,y-7,x+shift*8,y+7,x+shift*19,y),
                       fill=mid,width=2)
    for w,c in [(10,mid),(7,light),(3,fill)]:
        d.line((120,135,120,175,165,175),fill=c,width=w)
        d.line((344,135,344,175,299,175),fill=c,width=w)
    circle(d,U,V,87,mid,3)
    circle(d,U,V,83,high)
    for i in range(20 if machinery else 12):
        a=tau*i/(20 if machinery else 12)
        if machinery:
            d.line([point(79,a),point(95,a)],fill=mid,width=11)
            d.line([point(82,a),point(91,a)],fill=light,width=6)
        else:
            d.polygon([point(74,a-.06),point(94,a),point(74,a+.06)],fill=fill,outline=ink)


def flying(d):
    # Layers of broad flight feathers; the outer tips follow the runners.
    for side in (-1,1):
        def pair(x,y):
            return U+side*x,V+y
        for i in range(4,-1,-1):
            x=172-i*19
            y=-20+i*20
            pts=[pair(39,6+i*10),pair(x-43,y-1),pair(x+13,y-18),
                 pair(x-2,y+2),pair(x-20,y+10),pair(x-14,y+13),
                 pair(x-37,y+20),pair(max(32,x-68),y+19)]
            d.polygon(pts,fill=(225,248,252,211),outline="#77a0bd")
            d.line((pair(48,12+i*10),pair(x-22,y+8),pair(x,y-5)),fill="#90b8cb",width=2)
        for j in (0,6):
            d.arc((U+side*114-48-j,248-j,U+side*114+48+j,308+j),
                  16 if side>0 else 30,145 if side>0 else 164,fill="#82aaca",width=2)
    circle(d,U,V,76,"#7a9fbc",3)
    circle(d,U,V,72,"#ffffff")


def ghost(d):
    d.rectangle((16,48,447,367),fill=(36,22,58,108))
    for side in (-1,1):
        pts=[(U+side*x,y) for x,y in [(112,104),(144,148),(96,216),(126,264),(64,312)]]
        d.line(pts,fill="#8972a0",width=2)
        for j,(u,v) in enumerate(pts):
            if j%2==0:
                for r,col in ((34,(232,122,129,24)),(25,(255,163,112,37)),(15,(252,200,146,63))):
                    d.ellipse((u-r,v-r,u+r,v+r),fill=col)
            else:
                d.polygon(((u-5,v),(u,v-7),(u+5,v),(u,v+7)),fill="#e8c0d2",outline="#4f4667")
        for i in range(27):
            h=speckle(i,7)
            u=U+side*(61+h%130);v=67+h//37%228
            d.line((u-1,v,u+1,v),fill="#be98c2")
            if i%4==0:d.line((u,v-2,u,v+2),fill="#ffe8bc")
    for r in (73,85):
        circle(d,U,V,r,"#b48dbc",2)
    for i in range(16):
        if i==4:continue
        x,y=point(85,tau*i/16)
        d.ellipse((x-4,y-4,x+4,y+4),fill="#f3cbae",outline="#4a355b")
        if i%4:
            k=-1 if i%4==1 else 2 if i%4==2 else 4
            d.ellipse((x+k-3,y-3,x+k+3,y+3),fill="#673f72")


def rock(p,d):
    # Keep the southern lip of each outcrop on the last impassable row.
    # Expose its face and chips rather than a strip of flat sand.
    for y in range(3,22):
        for x in (*range(1,5),*range(23,28)):
            if p.terrain((x,y))!="bluff":continue
            a=x*16;v=y*16
            for dx in (-1,1):
                if p.terrain((x+dx,y))!="bluff":
                    u=a+14 if dx>0 else a
                    d.line((u,v,u,v+15),fill="#986751",width=2)
            if p.terrain((x,y+1))=="bluff":continue
            d.rectangle((a,v+2,a+15,v+15),fill="#875744")
            d.rectangle((a+1,v+5,a+13,v+12),fill="#b67d59")
            d.line((a,v+2,a+7,v,a+15,v+3),fill="#f6cb92",width=3)
            d.line((a+7,v+7,a+10,v+10,a+11,v+13),fill="#7e5048",width=2)
    for i in range(8):
        t=tau*i/8
        d.polygon((point(67,t-.23),point(98,t),point(67,t+.23)),
                  fill="#c49a68",outline="#996049")
        d.polygon((point(70,t-.18),point(93,t),point(69,t)),fill="#f2d38e")
    for x,y in [(136,120),(328,120),(136,264),(328,264)]:
        for r,col in ((29,"#90634e"),(26,"#d7b381"),(23,"#826c61")):
            d.polygon([(x+round(r*cos(tau*i/6)),y+round(r*sin(tau*i/6))) for i in range(6)],outline=col,width=2)


def championship(d):
    for i in range(16):
        a=tau*i/16
        size=99 if i%2 else 118
        if i in (11,12,13):size=88
        d.polygon([point(68,a-.14),point(size,a),point(68,a+.14)],
                  fill="#426878",outline="#2e465d")
        d.polygon([point(68,a-.13),point(size-4,a),point(72,a)],fill="#83b9b1")
    for r,c in [(91,"#383f5a"),(89,"#e5bf79"),(85,"#fce1a0")]:
        circle(d,U,V,r,c,2)
    for side in (-1,1):
        a=U+side*41
        d.line([(U+side*147,146),(U+side*144,215),(a,286),(a,350)],fill="#374e5e",width=6)
        d.line([(U+side*147,146),(U+side*144,215),(a,286),(a,350)],fill="#f0cf8b",width=2)
        for i in range(6):
            x=U+side*(138-i*16);v=218+i*11
            for j in (-1,1):
                d.polygon([(x,v),(x+side*(-3+6*j),v+7*j),(x+side*(1+12*j),v+15*j),
                           (x+side*(4+7*j),v+3*j)],fill="#86c8ba",outline="#334d60")


def prepare(p,theme):
    def draw(im):
        d=ImageDraw.Draw(im,"RGBA")
        if p.id=="alola_e4_fighting":fighting(d,theme,p.ultra)
        elif p.id=="alola_e4_flying":flying(d)
        elif p.id=="alola_e4_ghost":ghost(d)
        elif p.id=="alola_e4_rock":rock(p,d)
        else:championship(d)
    # Paint before floor furniture as well as the doorway and district crest.
    p.custom.insert(0,draw)
