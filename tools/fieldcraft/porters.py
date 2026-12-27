"""A street of duplexes and four harbour hotels. Props and their bases
are specified together, leaving the lift tiles and the aisle accessible."""
from .habitation import PALE,INK,WOOD,GOLD
from .hearthpieces import papers
from .workbench import lamp,mugs,blueprint
from .galar_inns import baggage
from .calling_cards import card,plaque
from .keepsakes import cup,SKY,FIR,CHALK,SLATE,WINE,ORANGE
from .concourse import panel,line_map
from .shops import cut_gem

SUITCASES={519:(2,8,2),521:(12,7,2),523:(12,5,2),525:(1,9,2),
           543:(4,11,2),544:(10,10,2),545:(2,11,2),546:(3,10,2),
           548:(4,10,2),549:(10,10,2),550:(3,9,2)}
COUNTERS={520:(2,5,2),522:(4,4,2),524:(9,6,3),547:(9,5,2)}


def floorplan(parts,n):
    if n in SUITCASES:return parts+[("exhibit",*SUITCASES[n])]
    if n in COUNTERS:return parts+[("exhibit",*COUNTERS[n])]
    return parts


def gazette(d,u,v,w):
    d.rectangle((u,v,u+w-1,v+12),fill=CHALK,outline=WOOD)
    d.line((u+3,v+2,u+w-4,v+2),fill=WINE,width=2)
    d.rectangle((u+3,v+5,u+10,v+9),fill=SKY)
    for j in (5,7,9):
        for i in range(u+13,u+w-5,10):
            d.line((i,v+j,min(i+6,u+w-4),v+j),fill="#867062")


def tabletop(d,x,y,w):
    u=x*16;v=y*16
    d.rectangle((u,v,u+w*16-1,v+15),fill=WOOD,outline=INK)
    d.rectangle((u,v-4,u+w*16-1,v+7),fill="#c78c60",outline=INK)
    d.line((u+2,v-3,u+w*16-4,v-3),fill=PALE)
    for a in range(u+2,u+w*16-1,16):
        d.rectangle((a,v+9,a+11,v+13),outline=INK)
        d.line((a+4,v+10,a+7,v+10),fill=GOLD)


def bricks(d,x,y,w,h):
    d.rectangle((x,y,x+w-1,y+h-1),fill="#965245",outline=WOOD)
    for i,dy in enumerate(range(2,h-4,5)):
        for dx in range(2-(i%2)*5,w-2,10):
            u=x+max(2,dx);r=x+min(w-3,dx+8)
            d.rectangle((u,y+dy,r,y+dy+3),fill="#c27355" if (dx+i)%3 else "#bc654d")
            d.line((u,y+dy,r,y+dy),fill="#edac78")


def bridge(d,x,y):
    d.rectangle((x,y,x+40,y+13),fill=SKY,outline=INK)
    d.rectangle((x+1,y+9,x+39,y+12),fill="#39719a")
    d.line((x+1,y+9,x+39,y+9),fill=WOOD,width=2)
    for u in (x+8,x+31):
        d.line((u,y+2,u,y+12),fill=WINE,width=3)
        d.line((u,y+2,u,y+8),fill="#eb9063")
    d.arc((x+8,y-3,x+31,y+7),2,178,fill=PALE)
    d.line((x+1,y+8,x+7,y+3),fill=PALE)
    d.line((x+32,y+3,x+39,y+8),fill=PALE)


def copies(d,u,v):
    d.rectangle((u,v-16,u+24,v),fill=SLATE,outline=INK)
    d.rectangle((u+4,v-19,u+20,v-12),fill=CHALK,outline=WOOD)
    d.line((u+7,v-17,u+18,v-17),fill=WINE)
    d.line((u+1,v-10,u+23,v-10),fill=GOLD)
    for x in range(u+3,u+22,3):
        d.line((x,v-7,x,v-5),fill=CHALK)
        d.point((x+1,v-3),fill=SKY)


def detail(d,n):
    if n in SUITCASES:baggage(d,*SUITCASES[n])
    if n in COUNTERS:tabletop(d,*COUNTERS[n])
    if n>=543:plaque(d,50,2 if n%2 else 3)
    if n==519:
        line_map(d,51,20,42)
        for i in range(3):
            x=58+i*13
            d.polygon([(x-3,28),(x,22),(x+3,28)],outline=CHALK)
        blueprint(d,32,92);papers(d,119,83,FIR,True)
    elif n==520:
        d.rectangle((163,20,204,34),fill=SLATE,outline=INK)
        for x,c in ((173,WINE),(194,FIR)):papers(d,x,27,c,True)
        card(d,39,80,FIR);card(d,55,80,WINE)
        lamp(d,174,99)
    elif n==521:
        for a in (55,71):
            d.ellipse((a-3,34,a+3,38),fill=WOOD)
            for i in (-3,0,3):d.line((a+i,30,a+i,32),fill=PALE)
        cup(d,160,83)
    elif n==522:
        panel(d,19,20,42)
        lamp(d,198,39)
        d.rectangle((67,52,78,66),fill="#5f97b1",outline=INK)
        d.line((69,55,76,55),fill=CHALK,width=2)
        for dx in (82,89):
            d.rounded_rectangle((dx,57,dx+4,64),1,fill="#ce9254",outline=WOOD)
            d.line((dx,64,dx+4,64),fill=PALE)
    elif n==523:
        panel(d,83,20,42,True)
        d.ellipse((93,19,108,34),fill=PALE,outline=INK)
        d.line((101,21,101,27,105,27),fill=INK,width=2)
        d.line((99,18,102,18),fill=WOOD,width=2)
        cup(d,79,115)
    elif n==524:
        gazette(d,34,21,44);gazette(d,59,92,26)
        copies(d,148,99)
        papers(d,182,98,WINE,True)
        blueprint(d,192,28)
    elif n==525:
        d.rectangle((51,20,92,34),fill=CHALK,outline=WOOD)
        for i in range(4):
            u=56+8*i
            d.rectangle((u,28-2*i,u+6,32),fill="#93a6a4",outline=INK)
            d.point((u+3,30-2*i),fill=PALE)
        d.rectangle((82,29,89,37),fill=SLATE,outline=INK)
        d.line((86,30,92,21),fill=WINE,width=2)
        gazette(d,40,92,29)
    elif n in (543,544):
        bricks(d,67,1,74,16)
        if n==543:
            d.rectangle((163,20,204,34),fill=SLATE,outline=INK)
            for u in (171,184,197):cut_gem(d,u,27,"#e55659")
            lamp(d,118,131)
        else:
            bricks(d,163,20,41,14)
            papers(d,111,115,WINE,True)
    elif n==545:
        bridge(d,115,20);blueprint(d,120,113)
    elif n==546:
        bridge(d,163,20);panel(d,67,20,42)
        lamp(d,144,83)
    elif n==547:
        for u,c in ((151,GOLD),(161,SKY),(170,WINE)):cut_gem(d,u,79,c)
        blueprint(d,88,91);papers(d,168,114,ORANGE,True)
    elif n==548:
        d.rectangle((83,20,140,34),fill=SLATE,outline=INK)
        for j,c in enumerate((GOLD,ORANGE,SKY)):
            d.line((86,23+j*3,106,26+j*3,113,22+j*3,137,25+j*3),fill=c,width=2)
        for x,c in ((170,GOLD),(183,FIR),(196,SKY)):cut_gem(d,x,27,c)
    elif n==549:
        line_map(d,99,20,42);papers(d,161,98,SKY,True);cup(d,181,99)
    elif n==550:
        bridge(d,147,20);panel(d,83,20,26)
        papers(d,114,113,WINE,True);mugs(d,130,116)
