"""Port fittings and infrastructure. Bollards, bases and platforms span
their surveyed supports. Cargo doors are visibly locked. A ticket window
looks different from a door that leads to another scene.
"""
from math import cos,sin,tau
from .street_details import (board,catalog,FLINT,BRASS,IRON,SEA,REED,BERRY,SHADOW,SHADE,
                              LIGHT,STRIPE,SPRING,post,plinth,box,pansy)
from .waymarks import band,loop,glint,ICE,NIGHT,SAND,VERDIGRIS,IRONWORK
from .boroughs import wall,hip,glass,SCARLET,PEACOCK,FACINGS,ROOFS,trough,WHITE

OCHRE=("#603645","#96523c","#d5783f","#eeb848","#fff9a2")
WATER=("#233959","#3d6c94","#4999b8","#79d6ce","#ecffdd")
PINK=("#403255","#804278","#c064a4","#fe99c4","#ffe1d6")


def apron(d,l,b,r,h,c=FLINT):
    d.ellipse((l,b-h+2,r,b),fill=SHADOW)
    d.rounded_rectangle((l,b-h,r,b-2),radius=3,fill=c[1],outline=c[0])
    d.rounded_rectangle((l,b-h,r,b-5),radius=3,fill=c[2],outline=c[0])
    d.line((l+2,b-7,l+2,b-h+2,r-3,b-h+2),fill=c[3])
    for u in range(l+5,r-4,9):
        d.line((u,b-h+2,u,b-6),fill=c[1])
        d.line((u+1,b-h+3,u+1,b-6),fill=c[3])


def caution(d,l,t,r,c=OCHRE):
    d.rectangle((l,t,r,t+4),fill=IRON)
    for x in range(l+2,r-2,5):
        d.line((x,t+3,x+2,t+1),fill=c[3],width=2)


@catalog("freight_green","freight_red")
def container(name,style,f):
    c=SCARLET if name.endswith("red") else SEA
    im,d=board(48,32)
    d.rounded_rectangle((1,9,47,31),radius=3,fill=SHADOW)
    band(d,1,2,46,29,c)
    d.rectangle((3,3,44,12),fill=c[3])
    for x in range(4,45,4):
        d.line((x,4,x,11),fill=c[2])
        d.line((x+1,4,x+1,10),fill=c[4])
        d.line((x,15,x,27),fill=c[1],width=2)
        d.line((x+1,15,x+1,25),fill=c[3])
    for y in (12,27):band(d,1,y,46,y+3,c)
    for x in (1,42):
        for y in (2,12,27):
            d.rectangle((x,y,x+4,y+3),fill=FLINT[2],outline=IRON)
            d.point((x+2,y+1),fill=WHITE)
    for x in (26,35):
        d.rectangle((x,15,x+2,27),fill=IRON,outline=IRON)
        d.line((x+1,16,x+1,26),fill=FLINT[4])
        d.line((x,22,x+3,22),fill=FLINT[2],width=2)
    d.rectangle((6,17,16,22),fill=LIGHT,outline=c[0])
    d.line((8,19,13,19),fill=c[1])
    d.point((14,20),fill=c[2])
    d.line((1,8,1,26),fill=c[0])
    return im


@catalog("dock_office","freight_shed")
def warehouse(name,style,f):
    hall=name=="dock_office"
    w=80 if hall else 64
    im,d=board(w,54)
    d.rectangle((5,32,w-2,53),fill=SHADOW)
    wall(d,(3,15,w-4,51),FACINGS["limestone" if hall else "ice"],wood=not hall)
    if hall:
        for x in (9,48):
            glass(d,x,27,21,11)
            band(d,x-2,38,x+22,41,SEA)
            for u in (x,x+18):d.rectangle((u,42,u+2,45),fill=SEA[1],outline=IRON)
        band(d,32,27,45,42,BRASS)
        d.rectangle((34,29,43,40),fill="#ffeabf")
        for y in (31,34,37):
            d.line((35,y,41,y),fill=SCARLET[1] if y==31 else FLINT[1])
            d.line((36,y+1,38,y+1),fill=BRASS[2])
        trough(d,25,46,25)
    else:
        band(d,7,23,39,50,PEACOCK)
        d.rectangle((10,26,36,47),fill=FLINT[3],outline=IRON)
        for y in range(27,45,3):
            d.line((11,y,35,y),fill=FLINT[1])
            d.line((11,y+1,35,y+1),fill=FLINT[4])
        caution(d,10,44,36)
        d.rectangle((20,39,26,46),fill=BRASS[3],outline=IRON)
        d.line((23,41,23,44),fill=IRON,width=2)
        glass(d,43,26,11,9,bars=5)
        box(d,42,38,55,51)
    roof=SEA if hall else FLINT
    hip(im,0,3,w-1,22,roof,metal=True)
    if hall:
        d.ellipse((29,5,48,24),fill=BRASS[3],outline=IRON)
        d.ellipse((31,7,46,22),fill=SEA[1],outline=WHITE)
        d.ellipse((37,9,40,12),outline=WHITE)
        d.line((38,12,38,19),fill=WHITE,width=2)
        d.line((35,13,42,13),fill=WHITE)
        d.arc((33,10,44,19),2,178,fill=WHITE,width=2)
    else:
        band(d,46,8,55,14)
        d.rectangle((47,10,54,11),fill=IRON)
    return im


@catalog("dock_crane",frames=12)
def davit(name,style,f):
    im,d=board(64,64)
    apron(d,1,63,62,24)
    for x in (6,43):
        band(d,x,49,x+11,57,OCHRE)
        caution(d,x,51,x+11)
    plinth(d,23,53,14)
    band(d,15,24,31,48,IRONWORK)
    for i in range(3):
        t=i*7+26
        d.line((17,t,29,t+6,17,t+6,29,t),fill=BRASS[0],width=2)
        d.line((17,t,29,t+6,17,t+6),fill=BRASS[3])
    for i in (14,29):band(d,i,26,i+4,48,BRASS)
    d.line((14,13,47,2,53,4),fill=IRON)
    d.polygon([(19,21),(46,2),(52,2),(55,7),(29,27)],fill=OCHRE[3],outline=IRON)
    for j in range(4):
        x=28+j*6;y=18-j*4
        d.polygon([(x,y),(x,y+5),(x+5,y)],fill=OCHRE[1])
        d.line((x-2,y-1,x+2,y-4),fill=WHITE)
    d.ellipse((47,1,56,10),fill=OCHRE[2],outline=IRON)
    d.ellipse((49,3,54,8),fill=FLINT[3],outline=IRON)
    y=25+round(4*sin(f*tau/12))
    for x in (50,54):d.line((x,9,x,y),fill=IRON)
    band(d,48,y,56,y+5,OCHRE)
    d.line((52,y+5,52,y+10,49,y+11,47,y+9),fill=IRON,width=3)
    d.line((52,y+6,52,y+9,50,y+10,48,y+9),fill=FLINT[3])
    band(d,5,13,25,30,OCHRE)
    glass(d,8,16,14,8)
    band(d,3,12,26,15,BRASS)
    caution(d,6,26,24)
    d.rectangle((11,8,15,12),fill=SCARLET[4] if f%6<2 else BERRY[2],outline=IRON)
    return im


@catalog("capsule","coil",frames=8)
def plant(name,style,f):
    coil=name=="coil"
    h=60 if coil else 50
    im,d=board(42,h)
    apron(d,0,h-1,41,11,ICE)
    c=SEA if style!="violet" else NIGHT
    band(d,8,h-15,33,h-6,c)
    d.rectangle((13,h-12,22,h-8),fill=IRON)
    for i in range(3):d.point((15+i*2,h-10),fill=c[3] if f%3==i else BRASS[3])
    band(d,17,3,24,h-15,c)
    if coil:
        for i in range(6):
            v=11+i*6
            d.ellipse((5,v-3,36,v+5),fill=c[1],outline=IRON)
            d.ellipse((5,v-3,36,v+2),fill=c[3],outline=c[0])
            d.line((10,v+1,30,v+1),fill=BRASS[4] if (f+i)%8==6 else c[4])
            d.line((7,v,10,v-1),fill=WHITE)
        band(d,14,3,27,9,BRASS)
        d.line((15,3,26,3),fill=WHITE)
        return im
    d.rectangle((10,7,31,h-16),fill=c[1],outline=c[0])
    for i in range(4):
        d.rectangle((12+i*2,7,26-i,34),fill=WATER[i])
    d.line((13,12,13,31),fill=LIGHT,width=2)
    d.line((26,13,26,26),fill=c[4])
    for x,phase in ((17,2),(25,4),(20,6),(22,0)):
        y=30-(phase+f)%8*2
        d.ellipse((x,y,x+2,y+2),outline=WATER[4])
    y=20+round(sin(f*tau/8))
    d.ellipse((16,y-5,24,y+5),fill="#c6e7b5",outline=SEA[0])
    d.arc((16,y-4,24,y+4),170,271,fill=LIGHT,width=2)
    d.polygon([(18,y+2),(22,y-2),(23,y+1),(21,y+3)],fill=SEA[2])
    for v in (5,34):
        band(d,8,v,33,v+4,ICE)
        d.line((15,v+2,26,v+2),fill=SEA[2])
    d.ellipse((8,1,33,9),fill=ICE[3],outline=IRON)
    d.ellipse((11,3,30,7),fill=c[2],outline=c[0])
    d.line((15,5,26,5),fill=LIGHT if f<4 else SEA[4])
    return im


@catalog("canoe",frames=8)
def sail(name,style,f):
    im,d=board(74,54)
    c=SCARLET if style=="sun" else OCHRE if style=="gold" else PEACOCK
    y=37+round(sin(tau*f/8))
    d.ellipse((5,37,69,51),fill=(27,72,121,200))
    for i in (2,14,45,58):
        x=i+round(2*sin((f+i)*tau/8))
        d.arc((x,40,x+13,50+i%3),10,150,fill=WATER[3])
    d.polygon([(1,y-5),(12,y),(56,y),(72,y-10),(68,y+2),(56,y+9),
               (15,y+9),(4,y+2)],fill=REED[1],outline=IRON)
    d.polygon([(5,y-1),(13,y+2),(58,y+2),(68,y-4),(65,y+1),(56,y+6),(16,y+6)],
              fill=c[2],outline=REED[0])
    for x in range(18,57,6):
        d.polygon([(x,y+3),(x+2,y+5),(x+4,y+3)],fill=c[4])
    d.ellipse((7,y-6,62,y+2),fill=REED[2],outline=REED[0])
    d.ellipse((10,y-5,59,y),fill=REED[1],outline=REED[4])
    for x in (17,24,46,53):
        d.line((x,y-4,x,y),fill=REED[3],width=2)
    d.line((34,y-33,34,y),fill=REED[0],width=3)
    d.line((34,y-34,34,y-1),fill=REED[3])
    d.line((10,y-2,34,y-32,61,y-3),fill=REED[0])
    for x,s,color in ((32,-1,BRASS),(37,1,c)):
        end=x+s*18
        d.polygon([(x,y-30),(end,y-10),(x+s*9,y-8),(x,y-9)],
                  fill=color[4] if s<0 else c[2],outline=REED[0])
        d.line((x+s*2,y-13,x+s*13,y-14),fill=color[2] if s<0 else c[4],width=2)
        d.line((x+s,y-12,x+s*6,y-11),fill=WHITE)
    d.polygon([(35,y-36),(44,y-35+f%2),(35,y-32)],fill=BERRY[3],outline=BERRY[0])
    d.line((65,y-5,72,y-10,69,y-11,67,y-10),fill=REED[4])
    return im


@catalog("pipes")
def culvert(name,style,f):
    im,d=board(44,25)
    c=IRONWORK if style=="slate" else SAND
    d.ellipse((1,10,43,24),fill=SHADOW)
    for i,x in enumerate((10,24,17)):
        y=17-(i==2)*9
        d.polygon([(x-2,y-5),(x+9,y-8),(x+13,y-7),(x+15,y+1),(x+2,y+5)],
                  outline=IRON,fill=c[1])
        d.line((x,y-4,x+11,y-6,x+13,y-5),fill=c[3],width=3)
        d.line((x+2,y-5,x+9,y-7),fill=c[4])
        d.line((x+10,y-7,x+12,y-4,x+12,y+1),fill=c[0],width=2)
        loop(d,x,y,6,c)
        d.ellipse((x-2,y-2,x+2,y+2),fill=IRON)
    for x in (2,30):
        d.polygon([(x,23),(x+5,17),(x+9,23)],fill=BRASS[2],outline=IRON)
    return im


@catalog("chimney",frames=12)
def stack(name,style,f):
    im,d=board(42,57)
    c=SAND
    apron(d,0,56,41,12,FLINT)
    d.polygon([(6,48),(14,12),(27,12),(35,48)],fill=c[1],outline=c[0])
    for i in range(8):
        l=7+i;r=34-i;t=44-i*4
        d.line((l,t+3,r,t+3),fill=c[0])
        d.line((l,t,r-4,t),fill=c[2],width=3)
        d.line((l+2,t,l+6,t),fill=c[3],width=2)
        for x in range(l+i%2*4+2,r-2,8):d.line((x,t-1,x,t+2),fill=c[1])
    for l,y in ((5,43),(10,25),(11,11)):band(d,l,y,41-l,y+4,IRONWORK)
    d.ellipse((11,9,30,14),fill=IRON,outline=FLINT[3])
    for h,i in ((0,0),(4,1),(8,2)):
        v=(f+h)%12
        x=18+v//2+round(sin((i+v)*tau/12))
        r=2+v//4
        d.ellipse((x-r,10-v,x+r,13-v),fill=(237,226,196,178-13*v))
    return im


@catalog("pump",frames=8)
def pump(name,style,f):
    im,d=board(45,39)
    apron(d,0,38,44,11)
    band(d,22,7,34,31,VERDIGRIS)
    band(d,18,28,38,33,IRONWORK)
    loop(d,28,13,7,BRASS)
    d.line((28,13,35,4,41,5),fill=IRON,width=4)
    d.line((28,13,35,4,41,5),fill=BERRY[2],width=2)
    band(d,8,10,23,16,SEA)
    band(d,7,11,14,21,SEA)
    band(d,6,20,15,22,PEACOCK)
    d.ellipse((2,26,19,35),fill=SEA[1],outline=IRON)
    d.ellipse((3,26,18,32),fill=WATER[2],outline=FLINT[4])
    d.arc((6,27,15,31),5,175,fill=WATER[4])
    y=min(29,23+f)
    d.line((10,y,10,y+1),fill=WATER[4],width=2)
    return im


@catalog("minecart")
def ore(name,style,f):
    im,d=board(43,31)
    for y in (22,29):band(d,0,y-1,42,y+1,FLINT)
    for x in (9,32):loop(d,x,24,5,FLINT)
    band(d,5,8,36,22,IRONWORK)
    for i in range(7):
        x=i*4+8
        c=(SEA,FLINT,ICE,BRASS)[(i+int(style=="slate"))%4]
        h=3+(i*7)%5
        d.polygon([(x-4,11),(x-1,10-h),(x+3,8-h),(x+4,10),(x,13)],fill=c[1],outline=IRON)
        d.line((x-2,10,x,10-h,x+2,9-h),fill=c[3],width=2)
    band(d,4,10,37,21,IRONWORK)
    for x in (7,30):
        d.rectangle((x,12,x+4,19),fill=FLINT[1],outline=IRON)
        for y in (13,17):d.point((x+2,y),fill=WHITE)
    caution(d,14,14,27)
    return im


@catalog("barrier")
def barrier(name,style,f):
    im,d=board(48,25)
    for x in (6,41):
        d.ellipse((x-6,18,x+6,24),fill=SHADOW)
        d.polygon([(x-5,22),(x-1,7),(x+2,7),(x+5,22)],fill=REED[2],outline=IRON)
        band(d,x-5,19,x+5,22,FLINT)
    c=BERRY if style=="salt" else OCHRE
    band(d,0,6,47,15,c)
    for i in range(5):
        x=3+9*i
        d.polygon([(x,13),(x+5,8),(x+8,8),(x+3,13)],fill=LIGHT)
    for x in (6,41):
        d.ellipse((x-3,0,x+3,6),fill=c[3],outline=IRON)
        d.point((x-1,2),fill=WHITE)
        d.rectangle((x-1,10,x+1,11),fill=FLINT[2],outline=IRON)
    return im


@catalog("trough")
def drink(name,style,f):
    im,d=board(72,20)
    c=REED if style=="plain" else VERDIGRIS
    d.rounded_rectangle((2,9,71,19),radius=4,fill=SHADOW)
    band(d,1,4,69,17,c)
    for i in range(1,10):
        x=i*7-2
        d.line((x,10,x,16),fill=c[1])
        d.line((x+1,11,x+1,16),fill=c[3])
    band(d,0,2,70,11,c)
    d.rectangle((4,4,65,9),fill=WATER[2],outline=SEA[0])
    d.line((5,5,64,5),fill=SEA[1])
    for x in (6,56):band(d,x,2,x+5,18,IRONWORK)
    for x in (13,25,41):d.line((x,7,x+3,7,x+4,6,x+7,6),fill=SEA[4])
    return im


@catalog("planter")
def flowerbed(name,style,f):
    im,d=board(48,21)
    band(d,1,8,46,19,VERDIGRIS)
    for x in range(1,46,15):band(d,x,9,x+15,18,SAND)
    trough(d,3,8,40,"#ff6781" if style=="rose" else "#94aaee")
    for x in range(7,48,11):
        pansy(d,x,5,BERRY if style=="rose" else NIGHT)
        d.ellipse((x-1,14,x+1,16),fill=BRASS[3],outline=REED[1])
    return im


@catalog("stage",frames=12)
def bandshell(name,style,f):
    im,d=board(80,47)
    apron(d,0,46,79,23,NIGHT)
    for x in (6,73):
        post(d,x,5,34,FLINT)
    band(d,3,2,76,8,IRONWORK)
    for i in range(8):
        x=i*9+8
        c=(BERRY,PEACOCK,BRASS,NIGHT)[i%4]
        d.ellipse((x-3,4,x+3,11),fill=c[1],outline=IRON)
        d.ellipse((x-2,6,x+2,10),fill=c[4] if (f+i*2)%12<6 else c[3])
        if (f+i*2)%12 in (1,2,3,4):
            d.polygon([(x-2,10),(x+2,10),(x+8,32),(x-8,32)],fill=(255,245,172,37))
    for l in (2,62):
        band(d,l,13,l+15,37,NIGHT)
        for i,y in enumerate((19,30)):
            r=4+i
            if i==0:
                d.ellipse((l+4,y-r,l+12,y+r),fill=ICE[1],outline=IRON)
                d.ellipse((l+6,y-2,l+10,y+2),fill=IRON)
            else:loop(d,l+8,y,5,FLINT)
            d.point((l+8,y),fill=LIGHT)
    d.line((34,34,45,34),fill=IRON,width=2)
    d.line((40,34,40,17,43,14),fill=IRON,width=3)
    d.line((40,32,40,17,43,14),fill=FLINT[4])
    d.ellipse((40,12,46,17),fill=FLINT[3],outline=IRON)
    d.line((41,33,47,36,53,31,61,31),fill=IRON)
    for x in (4,61):caution(d,x,39,x+14,PINK)
    for i in range(2):band(d,22-i,39+i*4,57+i,42+i*4,NIGHT)
    return im


@catalog("ring")
def dais(name,style,f):
    im,d=board(78,43)
    d.ellipse((0,19,77,42),fill=SHADOW)
    d.polygon([(2,11),(75,11),(75,39),(2,39)],fill=NIGHT[1],outline=IRON)
    for x in range(4,74,7):
        d.line((x,34,x+4,34,x+4,38),fill=PEACOCK[3])
    d.rectangle((6,12,71,31),fill="#f1cf99",outline=BRASS[0])
    d.rectangle((9,14,68,29),outline=WHITE)
    d.ellipse((25,17,52,28),fill="#fff3c4",outline=SCARLET[2])
    d.ellipse((33,19,44,26),outline=PEACOCK[2],width=2)
    for a,y in enumerate((3,21)):
        for i,c in enumerate((PEACOCK,BRASS,BERRY)):
            d.line((5,y+2+3*i,72,y+2+3*i),fill=c[2])
            d.line((5,y+3+3*i,72,y+3+3*i),fill=LIGHT)
        if not a:
            for x in (5,72):
                for i in (0,3,6):d.line((x,y+2+i,x,y+20+i),fill=LIGHT,width=2)
        for j,x in enumerate((5,72)):
            c=(SEA,SPRING,BRASS,BERRY)[a*2+j]
            post(d,x,y,y+14,c)
            band(d,x-4,y,x+4,y+8,c)
    glint(d,38,35,BRASS)
    return im


@catalog("viaduct")
def caisson(name,style,f):
    im,d=board(48,43)
    wall(d,(2,5,45,41),FACINGS["copper"],stone=True)
    for x in (13,34):
        d.rounded_rectangle((x-8,13,x+8,39),radius=8,fill=REED[2],outline=IRON)
        d.rounded_rectangle((x-6,16,x+6,43),radius=6,fill=IRON)
        d.rectangle((x-5,22,x+5,42),fill=SEA[1])
        for u in range(x-4,x+5,4):d.line((u,19,u,41),fill=IRON,width=2)
        d.line((x-6,39,x+6,39),fill=WATER[2],width=2)
        d.line((x-4,40,x+4,40),fill=SEA[4])
    for x in (4,23,42):
        post(d,x,12,41,SAND)
    band(d,0,7,47,13,IRONWORK)
    for x in range(2,48,5):
        d.line((x,0,x,7),fill=IRON,width=2)
    d.line((0,1,47,1),fill=IRON,width=2)
    d.line((0,0,47,0),fill=BRASS[2])
    return im
