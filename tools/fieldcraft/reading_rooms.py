"""Malie archive. The public floor has the circulation counter and
reference maps. The quieter floor has the shrine texts and a photo book.
"""
from .shops import Room,JADE,PEARL
from .island_halls import portal,WINE,JADE as OCEAN
from .habitation import INK,WOOD,PALE,GOLD,wood,clock,sofa
from .interiors import light,book,open_book
from .tiles import speckle


def carrel(d,x,y,width,tone):
    a=x*16+1
    b=y*16+15
    c=a+width*16-3
    wood(d,a,b-23,c,b-2)
    d.rectangle((a+3,b-19,c-3,b-8),fill=tone[1],outline=INK)
    d.rectangle((a+5,b-18,c-5,b-10),fill=tone[2])
    for u in range(a+10,c-4,27):
        open_book(d,u,b-17)
    for u in (a+4,c-4):light(d,u,b-19,tone[1])
    book(d,a+17,b-17,"#cc7661")


def study(r,cx,y,tone):
    r.block(cx-2,y-1,cx+2,y)
    r.paint(carrel,cx-2,y,5,tone)
    for x in (cx-1,cx+1):
        r.block(x,y+1,x,y+1)
        r.paint(sofa,x,y+1,1,tone)


def double_stack(d,x,y,n,tone,marker):
    a=x*16
    b=y*16+15
    c=a+n*16-1
    # A deep top, three rims and the spines in two glazed bays.
    wood(d,a,b-32,c,b-2)
    d.rectangle((a+2,b-30,c-2,b-26),fill=tone[1],outline=WOOD)
    d.line((a+4,b-29,c-4,b-29),fill=tone[3])
    for j in range(2):
        v=b-24+10*j
        d.rectangle((a+2,v,c-2,v+8),fill="#463040")
        for i,u in enumerate(range(a+4,c-5,4)):
            seed=speckle(x+i,y+j*12)
            col=("#61aa94","#be5952","#cb9560","#5693b3","#ac7097","#c7b763")[seed%6]
            d.rectangle((u,v+seed//7%3,u+2,v+8),fill=col)
            d.line((u,v+5,u+1,v+5),fill=PALE)
            d.line((u+2,v+1,u+2,v+6),fill=tone[1])
        for u in (a+20,c-20):
            d.rectangle((u,v-1,u+2,v+8),fill="#a36245",outline=WOOD)
    u=(a+c+1)//2
    if marker:
        d.rectangle((u-7,b-15,u+7,b-5),fill=INK,outline=GOLD)
        d.rectangle((u-5,b-14,u+5,b-7),fill="#4371aa")
        d.rectangle((u-3,b-12,u+3,b-10),fill=PALE)
        d.line((u-3,b-8,u+1,b-8),fill=GOLD)
    else:book(d,u-2,b-33,"#a24451",True)


def register(r,upstairs):
    p=r.p
    tone=r.theme
    if upstairs:
        portal(p,"malie_library",3,4,"up",WINE,"steps")
        p.visitor(24,15,"古籍研究员","scientist","找守护神的故事，翻左边的蓝签书柜。右边那柜讲的是太阳和月亮。","left")
        r.library(4,19,5)
        r.library(20,19,5)
        r.plants((3,19),(25,19))
        p.data["alola_anchors"].setdefault("side1",[8,5])
        p.roster((16,11),side=[(8,5)])
    else:
        portal(p,"malie_library_2f",3,4,"up",OCEAN,"steps")
        r.exit("malie",14,20)
        p.people((11,18,"down"))
        r.desk(8,19,5,1)
        r.paint(light,141,303,tone[1])
        r.paint(book,188,304,"#975678")
        r.plants((7,19),(16,19),(25,19))
        r.block(19,19,23,19)
        r.paint(sofa,19,19,5,tone)
        p.visitor(18,13,"抄写员","woman","二楼西边的书架里常有客人落下的东西。上次是张旧车票。","left")
        p.roster((16,11),side=[(24,10),(18,15)])


def display(d,x,y):
    a=x*16+1
    b=y*16+13
    wood(d,a,b-14,a+45,b)
    u=a+23
    d.ellipse((u-12,b-24,u+12,b-7),fill="#536089",outline=INK)
    for dx,dy in [(-7,-15),(-3,-21),(5,-17),(6,-11),(0,-14),(-3,-10)]:
        d.point((u+dx,b+dy),fill=PALE)
    d.ellipse((u-9,b-22,u-1,b-14),fill=GOLD,outline=INK)
    d.ellipse((u+1,b-17,u+9,b-9),fill=PALE)
    d.ellipse((u+4,b-18,u+8,b-12),fill="#536089")
    d.line((u-15,b-18,u-9,b-8,u+9,b-8,u+15,b-18),fill=GOLD,width=2)
    book(d,a+2,b-15,"#d76f49")
    book(d,a+35,b-13,"#5c998a",True)


def gilt_pages(d,x,y):
    for i in (-1,1):
        d.polygon([(x,y-7),(x+i*5,y-11),(x+i*14,y-11),(x+i*14,y+6),
                   (x+i*6,y+6),(x,y+11)],fill="#b16368",outline=GOLD)
        for v in (-6,-3,0,3):
            d.line((x+i*3,y+v+1,x+i*8,y+v,x+i*11,y+v),fill="#f7c088")
        d.line((x-8,y+i*26,x,y+i*18,x+8,y+i*26),fill=GOLD,width=2)


def library(p,upstairs=False):
    tone=PEARL if upstairs else JADE
    r=Room(p,(1,4,27,20),tone,[(6,3),(11,2),(16,2),(20,3),(25,2)],floor="teak")
    r.mat((13,5,15,19),1)
    if upstairs:
        r.mat((5,5,10,6),1)
        r.paint(gilt_pages,232,198)
    for x in (8,21):
        r.mat((x-3,12,x+3,17),1)
        r.library(x-2,4,5)
        r.block(x-2,8,x+2,9)
        r.paint(double_stack,x-2,9,5,tone,upstairs)
        if upstairs and x==8:
            r.block(6,12,10,12)
            r.paint(sofa,6,12,5,tone)
            r.block(7,15,9,15)
            r.paint(display,7,15)
            r.plants((5,12),(11,12),kind=0)
        else:study(r,x,14,tone)
    r.library(12,4,5)
    r.paint(clock,232,46)
    r.plants((11,4),(17,4),(26,4),(2,18),(26,18),kind=2)
    for x in (1,26):
        for y in (8,10,12,14):
            r.block(x,y-1,x+1,y)
            r.paint(double_stack,x,y,2,tone,False)
    if upstairs:
        lore=[o for o in p.data["objects"] if o.get("kind")=="sign"]
        if len(lore)!=2:raise ValueError("both shrine readings must survive")
        for o,x in zip(lore,(8,21)):p.objects.append({**o,"at":[x,9],"reading":True})
    register(r,upstairs)
