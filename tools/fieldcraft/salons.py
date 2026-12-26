"""Individual stages in the summit hall. Only the visible floor is walkable."""
from math import sin,cos,pi
from PIL import Image,ImageDraw
from .tiles import speckle
from .colonnade import HUES,INK,DEEP,MID,IVORY,GOLD,METAL,LIGHT,pennant,pillar,cornice


def glass_lamp(d,x,y,gem):
    d.line((x,y-27,x,y),fill=METAL,width=2)
    for r,c in [(12,"#433960"),(9,"#705884"),(7,INK),(6,LIGHT),(5,gem)]:
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    d.line((x-2,y-4,x-3,y-1),fill=IVORY)
    d.line((x-6,y+3,x+6,y+3),fill=METAL)
    d.polygon([(x-3,y+6),(x+3,y+6),(x,y+11)],fill=LIGHT)


def stacks(d,late):
    # Shelves and tall lancets of the reading room. Keep the height of
    # the book spines and their gilt lines on an integer pixel grid.
    for side in (-1,1):
        for j in range(3):
            x=248+side*(122+j*57)
            top=8+(16 if j%2 else 0)
            for t in range(top,515,114):
                d.rectangle((x-28,t,x+28,t+110),fill="#3d3049",outline=METAL)
                for yy in range(t+5,t+105,20):
                    i=x-24
                    while i<x+22:
                        v=speckle(i,yy,88)
                        w=3+v%4
                        a=yy+2+v%8
                        c=["#864963","#67898f","#674b7b","#845c54","#805698","#887965"][v%6]
                        d.rectangle((i,a,i+w-1,yy+15),fill=c)
                        d.line((i+1,a+2,i+w-2,a+2),fill="#c8a97a")
                        if v%4==1:d.line((i+1,a+3,i+1,yy+13),fill="#bc9c81")
                        i+=w+1
                    d.line((x-26,yy+16,x+26,yy+16),fill="#b1876c")
                    d.line((x-26,yy+18,x+26,yy+18),fill=INK,width=2)
                cornice(d,x-28,x+28,t+105)
            if j==0:
                for y in (62,203,340,459):
                    glass_lamp(d,x+side*18,y,"#d195fa")
        for i in range(16):
            a=248+side*(34+speckle(i,20,9)%53)
            b=24*i+69
            if late and b<149:continue
            d.polygon([(a-6,b),(a+3,b-4),(a+7,b+2),(a-3,b+7)],fill="#918298",outline=DEEP)
            d.line((a-3,b+1,a+2,b-1),fill="#605780")


def clockwork(d,late):
    # Full bronze wheels and their radial inlays sit behind the bridges.
    for cx,y,r in [(90,80,48),(385,89,50),(170,276,39),(324,278,52),
                   (248,130,164),(248,436,102)]:
        for thickness,c in [(15,"#38243d"),(11,METAL),(9,"#754249"),(2,"#bc8959")]:
            d.ellipse((cx-r,y-r,cx+r,y+r),outline=c,width=thickness)
        for j in range(24):
            t=j*pi/12
            def pt(v):return cx+round(v*cos(t)),y+round(v*sin(t))
            d.line([pt(r-12),pt(r-4)],fill="#d9ac6d",width=2)
            if j%3==0:d.line([pt(10),pt(r-14)],fill="#633f50",width=3)
            if r>80:
                u,v=pt(r-21)
                d.polygon([(u-4,v),(u,v-6),(u+4,v),(u,v+6)],fill="#ad4f57" if j%2 else LIGHT)
    for x in (130,366):
        for y in range(0,512,9):
            d.ellipse((x-2,y,x+2,y+12),outline=GOLD,width=2)
        for y in ((49,196,381) if late else (48,217,446)):
            glass_lamp(d,x,y,"#e9685d")


def stars(d,late):
    # Layered cloud banks and a crescent frame the floating room.
    for x,y,r in [(248,115,133),(248,418,108),(248,262,159)]:
        for off,c in [(0,"#c7b694"),(-3,"#667394")]:
            a=r+off
            d.ellipse((x-a,y-a,x+a,y+a),outline=c)
    for j in range(780):
        x=speckle(j,20,5)%512
        y=speckle(31,j,92)%512
        d.point((x,y),fill=["#7a7d9f","#4e6786","#697094","#b4d5df"][j%4])
        if j%29==0:
            d.line((x-2,y,x+2,y),fill="#89ace4")
            d.line((x,y-3,x,y+3),fill="#b8e4ff")
    for j in range(14):
        a=[84,405,180,322][j%4]
        b=39*j+17
        for i in range(10):
            x=a-52+i*10
            y=b+speckle(x,j,33)%13
            r=12+speckle(38,x,37)%10
            for n,c in [(6,"#4f557d"),(2,"#6e76a2"),(0,"#a19ec0")]:
                d.ellipse((x-r,y-r//2+n,x+r,y+r//2+n),fill=c)
    for x in (124,372):
        pillar(d,x,39,123)
        glass_lamp(d,x,80,"#82e5e6")
        if late:pillar(d,x,341,111)


def furnace(d,late):
    for x in range(20,512,64):
        d.rectangle((x,8,x+51,505),fill="#433548",outline="#713e41")
        for y in range(13,493,16):
            d.rectangle((x+6,y,x+45,y+6),fill="#2d2a3c",outline="#784a48")
            if (y//16+x)%3:d.line((x+9,y+4,x+42,y+4),fill="#ac5843")
    for y in (19,96,171,230,342,462):
        d.rectangle((0,y-7,511,y+7),fill=DEEP,outline="#191f39")
        for u in range(0,512,16):
            d.line((u,y-4,u+7,y+4,u+15,y-4),fill="#9c6857",width=2)
            d.point((u+7,y+5),fill=LIGHT)
    for x in (117,378):
        d.line((x,0,x,511),fill=INK,width=12)
        for y in range(0,512,16):
            d.rounded_rectangle((x-4,y,x+4,y+18),radius=4,outline="#a59ba2",width=2)
            d.line((x-4,y+3,x-4,y+11),fill=GOLD)
        for y in (58,198,400):glass_lamp(d,x,y,"#ff874a")


def hall(p,pic,name):
    late=p.region=="b2"
    dark,mid,gem=HUES[name]
    background,light,body,shade,render={
        "shauntal":("#29233f","#b79c85","#8d6d65","#59465a",stacks),
        "grimsley":("#2c1930","#dbb06e","#96604f","#663c48",clockwork),
        "caitlin":("#29335c","#f6e1b7","#cdb5af","#9788a3",stars),
        "marshal":("#2a2536","#afb1b0","#8e8392","#585067",furnace)
    }[name]
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,511,511),fill=background)
    render(d,late)
    for x in (144,352):
        pennant(d,x,29,45,name)
    # The apron and the balcony retain the exact floor silhouette of
    # each era, including the narrow walkway and the earlier lift.
    for x,y in sorted(p.walk):
        a,b=x*16,y*16
        if (x,y+1) in p.walk:continue
        for j,c in enumerate((shade,DEEP,INK)):
            d.rectangle((a,b+16+j*6,a+15,b+21+j*6),fill=c)
            d.line((a+1,b+16+j*6,a+1,b+21+j*6),fill=dark)
        d.line((a,b+17,a+15,b+17),fill=GOLD)
    for x,y in sorted(p.walk):
        a,b=x*16,y*16
        v=speckle(x,y,15)
        d.rectangle((a,b,a+15,b+15),fill=body,outline=shade)
        if name=="shauntal":
            for off in range(0,16,4):
                d.line((a,b+off,a+15,b+off),fill=shade)
                if off==8 or (v+off)%3==0:d.line((a+2,b+off+1,a+14,b+off+1),fill=light)
        elif name=="grimsley":
            d.polygon([(a,b+8),(a+8,b),(a+15,b+8),(a+8,b+15)],fill=light if (x+y)%2 else shade)
        elif name=="caitlin":
            d.rectangle((a+1,b+1,a+14,b+14),outline=light)
            if v%4==0:d.line((a+3,b+8,a+8,b+3),fill=IVORY)
        else:
            d.line((a+1,b+1,a+14,b+1),fill=light)
            d.line((a+1,b+2,a+1,b+14),fill=light)
            for i in (2,13):
                for j in (2,13):d.point((a+i,b+j),fill=INK)
        for i,j in [(0,-1),(1,0),(-1,0),(0,1)]:
            if (x+i,y+j) in p.walk:continue
            for n,color in enumerate((INK,GOLD,LIGHT,dark)):
                u=a+(15 if i==1 else 0)-n*i
                t=b+(15 if j==1 else 0)-n*j
                d.line((u,t,u+abs(j)*15,t+abs(i)*15),fill=color)
    # A themed inlaid carpet surrounds the opponent. Clip the border to
    # floor cells, including the two different upper balconies.
    upper=(8 if late else 9) if name!="marshal" else (8 if late else 10)
    rug=Image.new("RGBA",pic.size)
    pen=ImageDraw.Draw(rug)
    u,v=248,16*upper+8
    for radius,c in [(56,INK),(54,LIGHT),(52,dark),(47,mid),(44,dark),(40,mid),(27,gem),(24,dark)]:
        if name in ("shauntal","marshal"):
            pen.rounded_rectangle((u-radius,v-radius,u+radius,v+radius),radius=7,fill=c)
        else:pen.ellipse((u-radius,v-radius,u+radius,v+radius),fill=c)
    for j in range(8):
        a,b=u+round(34*sin(j*pi/4)),v+round(34*cos(j*pi/4))
        pen.polygon([(a-3,b),(a,b-5),(a+3,b),(a,b+5)],fill=gem,outline=dark)
    for i in range(12):
        a,b=u+round(16*sin(i*pi/6)),v+round(16*cos(i*pi/6))
        pen.point((a,b),fill=IVORY)
    for x,y in p.walk:
        if abs(x-15)>4 or abs(y-upper)>4:continue
        a,b=16*x,16*y
        pic.alpha_composite(rug.crop((a,b,a+16,b+16)),(a,b))
    # Footboards on the suspended gallery are flush with the painted rail.
    if late:
        for y in range(13,25):
            if (15,y) not in p.walk:continue
            t=16*y
            for j in range(0,16,4):
                d.rectangle((243,t+j,252,t+j+3),fill=dark)
                d.line((244,t+j,251,t+j),fill=mid)
            for x in (242,253):
                d.line((x,t,x,t+15),fill=LIGHT)
                if y%3==1:glass_lamp(d,x+(-28 if x==242 else 28),t+12,gem)
    for x in (216,280):
        if (x//16,27) not in p.walk:continue
        d.polygon([(x-6,441),(x,432),(x+6,441),(x,450)],fill=gem,outline=dark)
