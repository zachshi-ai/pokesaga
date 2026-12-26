"""Paint small commercial buildings to the lot, keeping the door on its travel cell.

A roof can project behind the building, but the footprint saved in the
street must stay exactly as deep as the original lot. The anchor is not
generally the image centre. In particular, the front door of a four-tile
house sits in one of the two middle cells.
"""
from PIL import Image, ImageDraw
import math

from .bungalows import EDGE, IVORY, GOLD, POST, ROOFS, hip, gable, window, chimney
from .mansard import FACINGS, portal, badge, blind, balustrade

PREFIX="res://assets/street_layers/architecture/boroughs/"
SCARLET=("#743745","#ad4150","#dc5352","#f6815d","#ffbe81")
PEACOCK=("#294b66","#30637b","#468c9c","#6db6b7","#aae3d0")
VIOLET=("#463857","#784b77","#9c648f","#c284a1","#ffbeaa")
WHITE="#fff6de"
NIGHT="#34384d"


def wall(d,box,colors,*,stone=False,wood=False):
    """Sun on NW corner. Deep string course and return on the east side."""
    l,t,r,b=box
    stucco,shade,deep,ink,sun=colors
    d.rectangle(box,fill=stucco,outline=EDGE)
    for i,y in enumerate(range(t+4,b-5,5)):
        d.line((l+1,y,r-1,y),fill=shade)
        if stone:
            for x in range(l+3+6*(i%2),r-2,12):
                d.line((x,y+1,x,y+4),fill=shade)
                d.line((x+1,y+1,min(x+4,r-1),y+1),fill=sun)
        if wood:d.line((l+2,y+1,r-1,y+1),fill=sun)
    d.line((l+1,t+2,l+1,b-4),fill=sun,width=2)
    d.rectangle((r-5,t+1,r-1,b-2),fill=deep)
    d.line((r-6,t+1,r-6,b-2),fill=shade)
    for i,c in enumerate([deep,shade,shade]):d.line((l+1,t+i+1,r-1,t+i+1),fill=c)
    d.rectangle((l,b-5,r,b),fill=deep,outline=EDGE)
    d.line((l+1,b-5,r-1,b-5),fill=sun)
    for x in range(l+5,r,11):
        d.line((x,b-4,x,b-1),fill=ink)
        d.point((x+1,b-4),fill=shade)


def glass(d,x,y,w,h,*,lit=False,bars=7):
    fill,gleam,dark=("#f3c569","#fff4b6","#c77c52") if lit else ("#6fabc1","#b8e2d9","#486a8a")
    d.rectangle((x,y,x+w-1,y+h-1),fill=fill,outline=NIGHT)
    for j in range(2,h-1):
        for i in range(1,w-1):
            if (i+j)%13 in (2,3,5):d.point((x+i,y+j),fill=gleam)
    d.line((x+1,y+1,x+w-2,y+1),fill=dark,width=2)
    for i in range(x+bars,x+w-3,bars):
        d.line((i,y+1,i,y+h-2),fill=dark)
    if h>=12:d.line((x+1,y+5,x+w-2,y+5),fill=dark)
    d.line((x-1,y+h,x+w,y+h),fill=WHITE)
    d.line((x-1,y+h+1,x+w,y+h+1),fill=EDGE)


def trough(d,x,y,n,accent="#ef745b"):
    d.rectangle((x-1,y,x+n,y+4),fill="#bb6852",outline="#754c48")
    d.line((x,y+1,x+n-1,y+1),fill="#f4bf7a")
    for i in range(x,x+n-1,3):
        t=y-2-(i%5)//2
        d.ellipse((i-1,t,i+2,y+1),fill="#3a7561")
        d.line((i,t,i+1,t),fill="#90c051")
        d.rectangle((i,t+1,i+1,t+2),fill=accent if i%2 else GOLD)
        d.point((i,t+1),fill=IVORY)


def powder(d,l,r,y):
    for u in range(l,r,9):
        b=min(u+10,r)
        d.ellipse((u,y-1,b,y+3),fill="#b7cde0")
        d.ellipse((u,y-3,b,y+1),fill="#f9fdff")
    d.line((l+1,y,r-1,y),fill="#e3f5ff",width=2)
    for x in range(l+3,r-1,11):d.line((x,y+1,x,y+3+(x%4)),fill="#deecf5")


def lintel(d,x,base,paint,*,span=9,glassdoor=True):
    """The clear opening is 14 x 20, always centred at the step."""
    ink,lo,mid,hi,tip=paint
    d.rectangle((x-span-2,base-28,x+span+1,base-2),fill=lo,outline=NIGHT)
    d.rectangle((x-span,base-26,x+span-1,base-2),fill=NIGHT,outline=tip)
    d.line((x-5,base-24,x+4,base-24),fill=GOLD)
    if glassdoor:
        glass(d,x-7,base-22,14,18)
        d.line((x-1,base-21,x-1,base-5),fill=ink,width=2)
        for u in (x-3,x+2):d.line((u,base-13,u,base-9),fill=IVORY)
    else:
        d.rectangle((x-6,base-21,x+5,base-4),fill=mid)
        for u in range(x-5,x+6,4):d.line((u,base-20,u,base-5),fill=lo)
        glass(d,x-5,base-20,10,8,bars=5)
        d.rectangle((x+2,base-10,x+4,base-7),fill=GOLD,outline=ink)
    for i,c in enumerate([EDGE,WHITE,"#bba48a","#69647a"]):
        d.line((x-span-2,base-3+i,x+span+1,base-3+i),fill=c)


def sidepost(d,x,y,b,paint):
    ink,lo,mid,hi,tip=paint
    d.rectangle((x-2,y,x+2,b),fill=mid,outline=ink)
    d.line((x-1,y,x-1,b-1),fill=tip)
    for j in (y+1,b-5):
        d.rectangle((x-3,j,x+3,j+4),fill=lo,outline=ink)
        d.line((x-2,j+1,x+2,j+1),fill=hi)


def surgery(style):
    """A high red roof and an illuminated circular crest are visible from a junction."""
    hot=style in ("coral","port","reed")
    snow=style=="snow"
    colors=FACINGS[{"coral":"milk","port":"ice","reed":"shell","snow":"ice",
        "mill":"copper","moor":"limestone","castle":"limestone","neon":"lavender"}[style]]
    paint=PEACOCK if hot else ROOFS["slate"]
    h=74 if hot else 76
    x=24
    p=Image.new("RGBA",(64,h))
    d=ImageDraw.Draw(p)
    wall(d,(2,h-39,61,h-2),colors,stone=not hot,wood=hot)
    for u,w in [(5,10),(36,21)]:
        glass(d,u,h-25,w,14,lit=style in ("mill","neon","snow"),bars=5 if w==10 else 7)
    d.line((3,h-31,60,h-31),fill=SCARLET[1],width=3)
    d.line((3,h-29,60,h-29),fill=IVORY)
    if hot:
        hip(p,0,7,63,h-42,SCARLET,metal=style=="port")
        # Ridge cap and a deep veranda, with a solar collector at the port.
        for u in (8,53):
            d.line((u,6,u+1,5,u+2,6),fill=SCARLET[0],width=2)
        if style=="port":
            for i in range(3):
                u=35+i*6
                d.rectangle((u,14,u+5,22),fill="#467486",outline=EDGE)
                d.line((u+1,15,u+4,15),fill="#bdd8c8")
                d.line((u+1,19,u+4,19),fill="#769bad")
        if style=="reed":
            for i in range(13,30,5):
                d.line((10,i,52,i),fill="#ffaf65")
    else:
        hip(p,0,8,63,h-42,SCARLET,metal=style=="mill")
        if style in ("mill","castle","snow"):chimney(p,45,3)
        else:
            for u in (40,49):
                d.rectangle((u,14,u+6,24),fill=SCARLET[1],outline=SCARLET[0])
                d.line((u+1,16,u+5,16),fill=SCARLET[4])
                for j in (18,20,22):d.line((u+1,j,u+5,j),fill=SCARLET[0])
    # The roof projects in front of both corners. Two stepped bands
    # separate the deck, fascia, glazed wall and masonry water table.
    for i,c in enumerate([SCARLET[0],SCARLET[4],SCARLET[3],SCARLET[2],SCARLET[1],SCARLET[0],EDGE]):
        d.line((0,h-41+i,63,h-41+i),fill=c)
    for u in (3,60):sidepost(d,u,h-35,h-5,paint)
    d.rectangle((11,h-39,37,h-4),fill=colors[2],outline=colors[3])
    d.rectangle((13,h-39,34,h-4),fill=WHITE)
    lintel(d,x,h-1,paint)
    # Recessed circular window with a sunlit bevel, centred on the same
    # bay as the sliding door. The glass does not touch the step.
    for j,c in enumerate([EDGE,SCARLET[0],SCARLET[1],SCARLET[2],SCARLET[3],SCARLET[4]]):
        d.line((10,h-27-j,10,h-39-j,x,h-48-j,37,h-39-j,37,h-27-j),fill=c)
    d.polygon([(10,h-29),(10,h-40),(x,h-50),(37,h-40),(37,h-29)],fill=SCARLET[1],outline=SCARLET[0])
    d.line((9,h-40,x,h-51,38,h-40),fill=SCARLET[4])
    d.line((9,h-38,x,h-49,38,h-38),fill=SCARLET[2])
    d.rectangle((9,h-31,38,h-27),fill=SCARLET[3],outline=SCARLET[0])
    d.line((10,h-30,37,h-30),fill=WHITE)
    for u in (12,34):d.line((u,h-28,u+1,h-28),fill=GOLD)
    badge(d,x,h-39,"ball")
    if hot or style=="moor":
        trough(d,40,h-8,14,"#f16869")
        blind(d,37,56,h-32,SCARLET)
    else:
        for i in (40,47,54):d.point((i,h-8),fill=GOLD)
    if snow:
        powder(d,11,51,8)
        powder(d,0,11,h-41)
        powder(d,37,63,h-41)
    return p


COUNTRY={
    "hop":("rust","milk"),"sport":("moss","shell"),"alder":("rye","limestone"),
    "ivy":("moss","limestone"),"honey":("rust","milk"),"moor":("slate","shell"),
    "slate":("slate","copper"),"quay":("teal","limestone"),"bank":("teal","milk"),
    "fossil":("rye","milk"),"rust":("rust","limestone"),"fir":("teal","copper"),
    "hare":("slate","milk"),"briar":("rose","lavender"),"fey":("teal","lavender"),
    "elder":("blue","lavender"),"snow":("blue","ice"),"miner":("slate","copper")
}


def cottage(style,w,x):
    snow=style in ("snow","fir","hare")
    twilight=style in ("elder","briar","fey")
    waterside=style in ("quay","bank")
    dormer=style in ("moor","honey","ivy","fossil","sport","hop","miner")
    color,material=COUNTRY[style]
    roof=ROOFS[color]
    lumber=ROOFS["rust" if style in ("honey","fossil","rust","alder","sport","ivy") else "slate"]
    h=94 if w>80 else 81 if w==80 else 63 if style in ("bank","fir") else 72
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    family=style in ("sport","hop")
    wall(d,(2,h-(45 if family else 36),w-3,h-2),FACINGS[material],wood=waterside,stone=not waterside and not family)
    if family:
        for u in [6,w-7,x-11,x+11]:
            d.line((u,h-47,u,h-6),fill=POST,width=2)
            sign=1 if u<w//2 else -1
            d.line((u,h-41,u+sign*7,h-34),fill=POST,width=2)
    d.rectangle((2,h-33,w-3,h-29),fill=FACINGS[material][2])
    for u in (4,w-5):sidepost(d,u,h-33,h-5,lumber)
    for a,b in [(7,x-11),(x+11,w-8)]:
        n=2 if b-a>=26 else 1
        for i in range(n):
            if b-a<6:continue
            u=a+(2*i+1)*(b-a+1)//(2*n)
            ww=min(11,(b-a+1)//n-3)
            if ww<7:
                d.line((u,h-22,u,h-13),fill=POST,width=3)
                d.line((u,h-21,u,h-16),fill=GOLD)
                continue
            if style in ("elder","fey","alder","fir"):
                d.ellipse((u-8,h-25,u+8,h-9),fill=IVORY,outline=POST)
                d.ellipse((u-6,h-23,u+6,h-11),fill=GOLD if twilight or snow else "#87bec6",outline=EDGE)
                d.line((u-5,h-17,u+5,h-17),fill=POST)
                d.line((u,h-22,u,h-12),fill=POST)
                d.line((u-3,h-20,u-2,h-21),fill=WHITE)
                if style=="elder":trough(d,u-6,h-8,13,"#c08ff0")
            elif twilight or snow:
                glass(d,u-ww//2,h-23,ww,13,lit=True,bars=ww//2)
            elif waterside:
                window(p,u-5,h-23,10,10,shutter=True)
            else:
                window(p,u-ww//2,h-23,ww,12,flowers=not waterside)
    if dormer:
        for u in (7,w-8):d.line((u,h-32,u,h-6),fill=lumber[0],width=2)
    hip(p,0,7,w-1,h-(46 if family else 37),roof,metal=waterside)
    if family:
        d.line((3,h-38,w-4,h-38),fill=POST,width=2)
        d.line((4,h-37,w-5,h-37),fill=IVORY)
        # The two farms share a half-timbered porch. One faces the
        # fenced paddock, the other has a taller, projecting oriel.
        gable(p,x,h-36,19,roof,wall=FACINGS[material][0],height=25)
        d.rectangle((x-5,h-47,x+5,h-38),fill=FACINGS[material][0])
        d.line((x,h-58,x,h-39),fill=POST,width=2)
        d.line((x-10,h-46,x+10,h-46),fill=POST,width=2)
        d.line((x-18,h-35,x+18,h-35),fill=POST,width=3)
        d.line((x-18,h-36,x+18,h-36),fill=IVORY)
        for i in (-1,1):
            d.line((x+i*12,h-35,x+i*12,h-6),fill=POST,width=2)
            d.line((x+i*12,h-26,x+i*5,h-33),fill=POST,width=2)
        if style=="hop":
            gable(p,22,h-48,11,roof,wall=FACINGS[material][0],height=15)
            window(p,18,h-58,9,8)
        else:
            window(p,w-25,h-54,12,9,shutter=True)
            blind(d,w-31,w-8,h-60,roof)
    if twilight:
        for u,v in [(12,18),(w-16,15),(w-21,28),(w//2,10)]:
            d.line((u-1,v,u+1,v),fill=GOLD)
            d.line((u,v-2,u,v+1),fill=IVORY)
        for u in range(4,w-3,6):
            d.line((u,h-32,u,h-29),fill=EDGE)
            d.ellipse((u-2,h-30,u+2,h-26),fill="#f8ce78" if u%4 else "#f88ec5",outline=POST)
    elif not waterside:
        chimney(p,11 if x>w//2 else w-20,3)
    if snow:
        powder(d,12,w-13,8)
        powder(d,1,w-2,h-37)
    if not family and (dormer or twilight or snow):
        gable(p,x,h-29,15,roof,wall=FACINGS[material][0],height=15 if not twilight else 19)
        if snow:
            d.line((x-16,h-34,x,h-49,x+16,h-34),fill="#eefbff",width=2)
    if style in ("bank","quay","alder","rust"):
        blind(d,x-13,x+12,h-36,roof)
    lintel(d,x,h-1,lumber,span=8,glassdoor=False)
    if waterside:
        d.ellipse((w-24,h-44,w-13,h-33),outline=EDGE,width=4)
        d.ellipse((w-23,h-43,w-14,h-34),outline=SCARLET[2],width=2)
        for i in range(2):
            d.line((w-19,h-43+8*i,w-18,h-42+8*i),fill=IVORY,width=2)
    if style in ("ivy","sport","fey","bank"):
        for i in range(12 if style!="bank" else 7):
            y=h-33+i*2
            u=(w-4 if style=="ivy" else 4)+round(1.5*math.sin(i*1.2))
            d.ellipse((u-2,y-1,u+2,y+3),fill="#467258")
            d.line((u-1,y,u+1,y+1),fill="#87b344")
            if i%3==0:d.line((u,y+1,u+1,y+1),fill=GOLD if style=="sport" else "#f39ac4")
    return p


def dome(d,x,b,r,roof,slit=False):
    ink,lo,mid,hi,tip=roof
    d.pieslice((x-r,b-r,x+r,b+r),180,360,fill=lo,outline=EDGE)
    d.pieslice((x-r+1,b-r+1,x+r-5,b+r-1),180,360,fill=mid)
    d.arc((x-r+2,b-r+2,x+r-2,b+r-2),192,285,fill=hi,width=3)
    for s in (r*2//3,r//3):
        d.arc((x-s,b-r+1,x+s,b+r-1),180,360,fill=lo)
        d.arc((x-s+1,b-r+1,x+s-1,b+r-1),180,273,fill=tip)
    d.arc((x-r+2,b-r+2,x+r-2,b+r-2),195,266,fill=tip)
    d.line((x-r+3,b-r//3,x+r-3,b-r//3),fill=lo)
    if slit:
        d.polygon([(x-1,b-r+2),(x+3,b-r+1),(x+13,b-3),(x+5,b-1)],fill=NIGHT,outline=tip)
        d.line((x+6,b-5,x+14,b-17),fill=EDGE,width=7)
        d.line((x+5,b-5,x+13,b-17),fill=hi,width=3)
        d.line((x+11,b-20,x+18,b-15),fill=ink,width=4)
        d.line((x+10,b-20,x+17,b-15),fill=tip,width=2)
    for j,c in enumerate([ink,tip,mid,lo,ink]):d.line((x-r-1,b-1+j,x+r+1,b-1+j),fill=c)


def annex(d,l,t,r,b,roof,pattern):
    """An insulated roof with railings and an optional panel array."""
    ink,lo,mid,hi,tip=roof
    d.rectangle((l,t,r,b),fill=hi,outline=ink)
    for u in range(l+5,r-1,7):d.line((u,t+1,u,b-1),fill=mid)
    for v in range(t+6,b-2,6):d.line((l+1,v,r-1,v),fill=mid)
    for dy,c in [(0,ink),(1,WHITE),(5,ink),(6,tip)]:
        d.line((l,t+dy,r,t+dy),fill=c)
    for u in range(l+2,r,6):d.line((u,t+1,u,t+5),fill=ink)
    if pattern=="solar":
        for u in range(l+4,r-9,9):
            d.rectangle((u,t+10,u+8,b-5),fill="#496989",outline=EDGE)
            d.line((u+1,t+11,u+7,t+11),fill=WHITE)
            for v in range(t+15,b-5,4):d.line((u+1,v,u+7,v),fill="#7ea0bd")
            d.line((u+4,t+12,u+4,b-6),fill="#7b9eb7")
    for j,c in enumerate([ink,tip,mid,lo,ink]):d.line((l,b-1+j,r,b-1+j),fill=c)


def research(style):
    farm=style=="county"
    h=78 if farm else 96
    w=80 if farm else 112
    x=40 if farm else 72
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    paint={"county":ROOFS["teal"],"orbit":ROOFS["blue"],"wildlife":PEACOCK,"cell":ROOFS["moss"]}[style]
    colors=FACINGS["milk" if farm else "ice" if style!="cell" else "limestone"]
    wall(d,(2,h-36,w-3,h-2),colors,stone=farm)
    if farm:
        hip(p,0,11,w-1,h-37,paint)
        chimney(p,58,4)
        for u in (9,55):
            window(p,u,h-23,15,13,flowers=True)
            window(p,u+2,h-48,11,9)
            gable(p,u+7,h-50,9,paint,height=6)
        gable(p,x,h-32,15,paint,wall=colors[0],height=17)
        d.line((2,h-35,77,h-35),fill=paint[0],width=2)
        for u in (4,27,53,w-5):sidepost(d,u,h-31,h-4,paint)
    else:
        # The conservation and laboratory buildings share the banded
        # cladding. Their working equipment identifies the entrance.
        annex(d,0,h-63,w-1,h-40,paint,"solar")
        d.rectangle((2,h-36,w-3,h-31),fill=paint[0])
        d.line((2,h-35,w-3,h-35),fill=paint[3])
        d.line((2,h-30,w-3,h-30),fill=IVORY)
        glass(d,9,h-25,44,16,bars=11)
        glass(d,89,h-25,14,16,bars=7)
        for u in (5,32,57,86,106):sidepost(d,u,h-31,h-3,paint)
        if style=="orbit":
            wall(d,(6,25,50,h-32),FACINGS["ink"])
            glass(d,10,30,37,16,bars=7)
            d.rectangle((6,49,50,55),fill=paint[2],outline=paint[0])
            dome(d,28,25,22,paint,True)
        elif style=="cell":
            wall(d,(7,24,51,h-33),FACINGS["jade"])
            for i in range(3):
                u=11+13*i
                d.rounded_rectangle((u,30,u+9,53),radius=4,fill="#389e8c",outline=EDGE)
                d.rectangle((u+1,37-i*3,u+8,49),fill="#90ce65")
                d.line((u+2,33,u+2,49),fill="#daedb2")
                d.line((u+4,31,u+6,31),fill=WHITE)
                d.point((u+6,43),fill=WHITE)
                d.line((u,54,u+9,54),fill=EDGE,width=2)
            dome(d,29,24,21,paint)
        else:
            # Greenhouse vestibule beside the ranger station.
            for i in range(4):
                u=9+11*i
                d.line((u,27,u,15+(i%2)*4),fill=EDGE,width=2)
            wall(d,(7,27,50,h-35),FACINGS["jade"])
            glass(d,10,31,38,21,bars=6)
            for i in range(6):
                u=13+6*i
                d.line((u,50,u,47-i%3*2),fill="#338678")
                d.ellipse((u-2,45-i%3*2,u+2,48-i%3*2),fill="#6fa85b",outline="#498767")
                d.point((u-1,46-i%3*2),fill="#b6dd67")
            hip_dummy=Image.new("RGBA",(52,25))
            hip(hip_dummy,0,1,51,19,paint,True)
            p.alpha_composite(hip_dummy,(3,6))
        # Vent mast and an unobstructed receiving light.
        d.line((w-12,37,w-12,12),fill=EDGE,width=3)
        for v in (16,21,26):d.line((w-18,v,w-6,v),fill=EDGE,width=2)
        d.ellipse((w-14,9,w-10,13),fill=SCARLET[3],outline=SCARLET[0])
        wall(d,(x-14,h-55,x+14,h-3),colors)
        annex(d,x-16,h-60,x+16,h-51,paint,"")
        for j in range(4):
            d.line((x-14,h-29+j,x+14,h-29+j),fill=paint[4-j])
    lintel(d,x,h-1,paint)
    badge(d,x,h-39,"leaf" if style in ("cell","wildlife") else "beaker")
    return p


CLINICS={"galar_ballonlea":"neon","galar_spikemuth":"neon","galar_circhester":"snow",
         "galar_motostoke":"mill","galar_hammerlocke":"castle","galar_wyndon":"castle",
         "galar_hulbury":"port","alola_seafolk":"port","alola_heahea":"port",
         "alola_paniola":"reed","alola_tapu":"reed","alola_malie":"reed"}
HOMES={
    "player_home":"sport", "hop_home":"hop",
    "wedgehurst_cottage_room":"ivy","wedgehurst_cottage3_room":"honey",
    "turffield_cottage_room":"alder","turffield_cottage3_room":"ivy",
    "hammerlocke_cottage_room":"moor","hammerlocke_cottage3_room":"slate",
    "motostoke_cottage_room":"miner",
    "hulbury_cottage_room":"quay","hulbury_cottage3_room":"bank",
    "stow_cottage_room":"fossil","stow_cottage2_room":"rust",
    "ballonlea_cottage_room":"briar","ballonlea_cottage2_room":"fey","ballonlea_cottage3_room":"elder",
    "circhester_cottage_room":"snow","freezington_peony":"fir","freezington_mayor":"hare",
    "2_lakeside_room":"bank",
}
LABS={"alola_heahea":"orbit","alola_16":"cell","alola_8":"wildlife","galar_wedgehurst":"county"}


def depth(key):
    # Surveyed depth of the plot, independent of snow caps, chimneys and aerials.
    name=key.split("/")[-1].split(".")[0]
    return {"hop_cottage":5,"lakeside":3,"nursery":3,"hotel":6,"pitch":5,
            "stadiumgate":5,"works":5,"rosehead":5,"lighthouse":5,"castle":5,
            "master_dojo":5,"tower_dark":7,"tower_water":7,"ruin":2}.get(name,4)


def design(mid,name,room,width,anchor):
    from . import market_street as street
    from .landmarks import SITES,SEALS,chamber
    if mid.startswith("alola_"):
        from .island_porches import facade
        island=facade(mid,name,anchor)
        if island:return mid[6:],island
    if name in SITES and not mid.startswith("alola_"):return "district",SITES[name]()
    if name=="ruin" and room.split("_")[0] in SEALS:
        kind=room.split("_")[0]
        return kind,chamber(kind)
    if name in ("pitch","stadiumgate","entry_2","entry_4","entry_6"):
        from .stadia import stadium
        style={"pitch":"pitch","stadiumgate":"forge" if mid=="galar_motostoke" else "final",
               "entry_2":"harbour","entry_4":"fighting","entry_6":"rock"}[name]
        return style,stadium(style)
    if name=="rosehead":return "city",street.spire("rose")
    if name=="hotel":
        style={"circhester_hotel_room":"west","circhester_hotel1_room":"east",
               "motostoke_inn":"bud","wyndon_hotel_room":"capital"}[room]
        return style,street.lodge(style)
    if name in ("barn","nursery"):
        style={"galar_turffield":"hay","galar_4":"loft","galar_bridge_field":"pond","galar_5":"brook"}[mid]
        return style,street.farmyard(style)
    if name in ("shutter","cafe","terrace"):
        style={"spikemuth_shutter_room":"night","spikemuth_shutter2_room":"night_film",
               "spikemuth_shutter3_room":"night_vinyl","motostoke_shutter_room":"forge",
               "hammerlocke_cafe_room":"espresso","motostoke_cafe_room":"cocoa",
               "wyndon_cafe_room":"latte","wyndon_terrace_room":"terrace"}[room]
        return style,street.rows(style)
    if name=="station":
        style={"galar_wedgehurst":"hill","galar_hammerlocke":"river","galar_meetup":"heath",
               "galar_wyndon":"city","galar_motostoke":"steel"}[mid]
        return style,street.terminal(style)
    if name.endswith(("boutique_front","salon_front")):
        return "garment",street.tailor(mid,"salon" in name)
    if name=="center":
        style=CLINICS.get(mid,"coral" if mid.startswith("alola_") else "moor")
        return style,surgery(style)
    if name=="lab":
        style=LABS[mid]
        return style,research(style)
    if room in HOMES:
        style=HOMES[room]
        return style,cottage(style,width,anchor)
    return None


def build(p,site,x,lot):
    l,t,r,b=lot
    for row in p.props:
        if row[1:3]!=[x,b]:continue
        name=row[0].split("/")[-1].split(".")[0]
        anchor=16*(x-l)+8
        form=design(p.id,name,site,(r-l+1)*16,anchor)
        if not form:continue
        style,im=form
        key=PREFIX+style+"/"+name+".png"
        if not p.id.startswith("alola_") and depth(key)!=b-t+1:
            raise ValueError((p.id,site,"different plot",depth(key),lot))
        if im.width!=16*(r-l+1) or im.height<16*(b-t):
            raise ValueError((p.id,site,"incomplete wall",im.size,lot))
        p.sheets[key]=im
        from .landmarks import motion
        motion(p,name,key)
        if name=="rosehead":
            from .market_street import spire
            alternate=PREFIX+"battle/"+name+".png"
            p.sheets[alternate]=spire("battle")
            p.data["hoenn_art"]["champion_front"]=[key,alternate]
        if name in ("entry_4","entry_6"):
            from .stadia import stadium
            version="ghost" if name=="entry_4" else "ice"
            alternate=PREFIX+version+"/"+name+".png"
            p.sheets[alternate]=stadium(version)
            p.data["hoenn_art"]["shield_front"]=[key,alternate]
        row[0],row[3]=key,[anchor,im.height]
