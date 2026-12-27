"""Contents of the display cases, work surfaces and mats on Castelia's
office streets. Each object uses the furniture's own footprint. The old
vacant building and its later tenants keep the same lift and door."""
from PIL import Image
from .habitation import INK, GOLD, PALE, WOOD
from .hearthpieces import papers
from .keepsakes import tickets, cup, SKY, WINE, FIR, SLATE, CHALK, ORANGE
from .concourse import panel, line_map
from .workbench import lamp, mugs
from .galleria import print_art


def plaque(d,x,floor):
    d.rounded_rectangle((x,10,x+11,22),1,fill="#425772",outline=WOOD)
    d.line((x+1,11,x+10,11),fill="#7d9bab")
    for j in range(floor):
        a=x+6-2*floor+4*j
        d.line((a,14,a,18),fill=GOLD,width=2)


def badges(d,x,y,width,glass=True):
    """A gold-rimmed cabinet or a velvet-lined medal tray."""
    base=y+12 if glass else y+9
    d.rectangle((x,y,x+width-1,base),fill=SLATE,outline=INK)
    d.line((x+1,base-1,x+width-2,base-1),fill=GOLD)
    for i in range(width//10):
        u=x+5+10*i
        c=(ORANGE,SKY,"#c785bb",FIR)[i%4]
        if glass:
            d.polygon([(u-3,y+1),(u+3,y+1),(u,y+7)],fill=c)
        v=base-5
        d.ellipse((u-3,v-3,u+3,v+3),fill=GOLD,outline=WOOD)
        d.line((u-1,v-1,u,v-1),fill=CHALK)
        d.point((u,v+1),fill=c)
    if glass:
        d.line((x+2,y+4,x+4,y+2),fill=CHALK)
        d.line((x+width-9,y+6,x+width-5,y+2),fill=CHALK)


def card(d,u,v,c):
    d.rectangle((u-6,v-4,u+6,v+4),fill=PALE,outline=WOOD)
    d.rectangle((u-4,v-2,u-1,v+1),fill=c)
    d.line((u+1,v-2,u+4,v-2),fill=INK)
    d.line((u+1,v,u+3,v),fill=FIR)
    d.line((u-4,v+2,u+5,v+2),fill=c)


def match(d,x,y,w,split=False):
    d.rectangle((x,y,x+w-1,y+12),fill=SLATE,outline=INK)
    for j,c in enumerate([ORANGE,SKY]):
        u=x+6+j*(w-14)
        v=y+7
        d.ellipse((u-3,v-3,u+3,v+2),fill=c,outline=INK)
        d.point((u-1,v-2),fill=CHALK)
        a=x+12+(j*((w-24)//2))
        k=max(4,(w-26)//2)
        d.rectangle((a,v-3,a+k,v+1),fill="#373444")
        d.line((a,v-1,a+(k-(3 if split==bool(j) else 1)),v-1),fill=c,width=2)
    d.line((x+w//2+1,y+1,x+w//2-1,y+11),fill=GOLD)


def company(d,u,v):
    for j,s in enumerate((-1,1)):
        x=u+s*10
        d.polygon([(x-s*1,v-s*13),(x+s*8,v-s*2),(x-s*4,v+s*10),
            (x-s*5,v+s*2),(x,v-s*2),(x-s*5,v-s*8)],fill=(SKY,ORANGE)[j],outline=PALE)
    d.polygon([(u-4,v),(u,v-5),(u+4,v),(u,v+5)],fill=GOLD,outline=INK)


def anchor(d,u,v):
    d.ellipse((u-4,v-14,u+4,v-6),outline=GOLD,width=2)
    d.line((u,v-7,u,v+12),fill=PALE,width=3)
    d.line((u-7,v-4,u+7,v-4),fill=GOLD,width=2)
    for s in (-1,1):
        d.line((u,v+12,u+s*10,v+6,u+s*11,v+1),fill=PALE,width=2)
        d.line((u+7*s,v+4,u+s*11,v+1,u+13*s,v+5),fill=PALE,width=2)


def cargo(d,u,v):
    d.rectangle((u-8,v-10,u+8,v+4),fill="#bd875c",outline=INK)
    d.rectangle((u-8,v-10,u+8,v-4),fill="#e2b87a",outline=WOOD)
    d.line((u,v-10,u,v+3),fill=WOOD,width=2)
    d.rectangle((u+3,v-2,u+6,v+1),fill=PALE)


def company_floor(d,n):
    if n==44:
        panel(d,147,20,42)
        papers(d,173,130,SKY,True)
        lamp(d,185,133)
        company(d,112,107)
        for x in (92,130):d.line((x,84,x,130),fill="#7696bf",width=2)
    elif n==45:
        match(d,147,20,42,True)
        papers(d,52,99,ORANGE,True)
        lamp(d,70,103,SKY)
        panel(d,51,148,26,True)
        papers(d,159,178,SKY)
        mugs(d,168,181)
        for u in (151,168,185):
            d.rectangle((u-4,105,u+3,113),fill="#8e6249",outline=INK)
            d.line((u-3,106,u+2,106),fill=GOLD)
    elif n==46:
        match(d,131,20,42)
        papers(d,136,99,ORANGE,True)
        lamp(d,119,102,SKY)
        panel(d,179,148,42)
        for i,c in enumerate((ORANGE,FIR,SKY)):
            a=181+14*i
            d.rectangle((a,162,a+8,165),fill=c,outline=INK)


def floor(pic,d,theme,n,late):
    if 44<=n<=46:
        company_floor(d,n)
    elif n==47:
        pic.paste(print_art(0,late).resize((42,15),Image.Resampling.NEAREST),(19,20))
        anchor(d,64,96)
        mugs(d,184,101)
        papers(d,173,99,SKY)
    elif n==48:
        d.rectangle((134,19,162,35),fill=INK)
        pic.paste(print_art(0,not late).resize((26,13),Image.Resampling.NEAREST),(135,20))
        papers(d,168,99,FIR,True)
        card(d,48,147,SKY)
        mugs(d,55,148)
    elif n in (49,50):
        pic.paste(print_art(0,True).resize((42,15),Image.Resampling.NEAREST),(147 if n==49 else 19,20))
        if n==49:
            lamp(d,201,148)
            mugs(d,189,149)
        else:
            card(d,65,116,WINE)
            mugs(d,72,115)
            lamp(d,197,164)
    elif n==54:
        line_map(d,19,20,42,True)
        papers(d,63,116,FIR,True)
        cup(d,72,116)
        for x,c in ((151,FIR),(168,ORANGE),(185,SKY)):
            card(d,x,131,c)
    elif n==55:
        line_map(d,163,20,42)
        mugs(d,88,133)
        papers(d,76,132,FIR)
        for u in (25,199):
            d.line((u-3,198,u+3,195),fill=FIR,width=2)
            d.line((u,197,u+3,199),fill=FIR)
    elif n in (56,57,494):
        if not late:
            # Dust outlines on shelves before the medal association moves in.
            if n==56:
                d.rectangle((19,20,60,33),fill="#ae8b65",outline=WOOD)
                for u in (22,39):d.rectangle((u,22,u+13,31),outline="#e3b783")
            else:
                cargo(d,112,114);cargo(d,129,114)
                pic.paste(print_art(0,False).convert("L").convert("RGB").resize((42,15),Image.Resampling.NEAREST),(19,20))
        elif n==56:
            badges(d,19,20,42)
            # Embroidered ribbon on the reception mat.
            u,v=120,116
            for s,c in ((-1,SKY),(1,"#d57270")):
                d.polygon([(u,v),(u+s*9,v),(u+s*16,v+19),(u+s*9,v+16),(u+s*5,v+20)],fill=c,outline=PALE)
            d.ellipse((u-15,v-19,u+15,v+11),fill="#97623a",outline=PALE)
            d.ellipse((u-12,v-16,u+12,v+8),fill=GOLD,outline=PALE,width=2)
            d.polygon([(u,v-12),(u+4,v-5),(u,v+3),(u-4,v-5)],fill=WINE,outline="#fff2b4")
        elif n==57:
            badges(d,19,20,42);panel(d,179,20,42)
            badges(d,98,111,23,False)
            papers(d,131,115,WINE,True)
        else:
            badges(d,35,84,42);badges(d,163,84,42)
            papers(d,117,163,SKY,True);lamp(d,135,165)
    elif n==58:
        tickets(d,163,20,41)
        card(d,154,99,SKY);card(d,167,100,FIR)
    elif n==59:
        tickets(d,147,20,41)
        for i,c in enumerate((SKY,FIR,WINE)):
            card(d,74+14*i,115+i%2,c)
    elif n in (60,61):
        match(d,163 if n==60 else 35,21,42,n==61)
        x,y=(136,100) if n==60 else (104,132)
        papers(d,x,y,WINE,True)
        if n==60:
            panel(d,19,20,26,True)
            mugs(d,x+16,y+2)
        else:
            card(d,x-14,y,SKY)
            mugs(d,x+16,y+2)
