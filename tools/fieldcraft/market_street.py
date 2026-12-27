"""Railway and market streets. Doors are fixed on to the measured bays."""
from PIL import Image,ImageDraw
from .boroughs import (EDGE,IVORY,GOLD,ROOFS,FACINGS,WHITE,NIGHT,PEACOCK,SCARLET,VIOLET,
                       wall,glass,lintel,sidepost,powder,hip,gable,window,badge,
                       blind,chimney,portal,trough,balustrade,dome,annex)


def clock(d,x,y,r):
    d.ellipse((x-r-1,y-r,x+r+1,y+r+2),fill=EDGE)
    d.ellipse((x-r,y-r,x+r,y+r),fill="#f7d893",outline="#855a57")
    s=r-2
    d.ellipse((x-s,y-s,x+s,y+s),fill=WHITE,outline=EDGE)
    for dx,dy in [(0,1),(0,-1),(-1,0),(1,0)]:
        d.point((x+dx*(s-1),y+dy*(s-1)),fill=EDGE)
    d.line((x,y-s+3,x,y,x+3,y+1),fill=EDGE)
    d.point((x,y),fill=SCARLET[2])


def iron_arch(d,l,t,r,b,paint,lit):
    ink,lo,mid,hi,tip=paint
    d.rounded_rectangle((l,t,r,b),radius=(r-l)//2,fill=lo,outline=NIGHT)
    d.rounded_rectangle((l+2,t+2,r-2,b-2),radius=(r-l)//2-2,
                        fill="#f3c771" if lit else "#79baca",outline=tip)
    d.line((l+2,b-4,r-2,b-4),fill=lo)
    for u in range(l+4,r-3,4):d.line((u,t+4,u,b-4),fill=ink)
    for v in range(t+8,b-3,6):d.line((l+1,v,r-1,v),fill=ink)
    d.line((l-1,b-2,r+1,b-2),fill=IVORY,width=2)


def terminal(style):
    """An iron and glass train hall, with a clock over the station doors."""
    paint={"hill":ROOFS["teal"],"river":PEACOCK,"steel":ROOFS["slate"],
           "heath":ROOFS["moss"],"city":ROOFS["blue"]}[style]
    colors=FACINGS["copper" if style in ("hill","steel") else "limestone"]
    ink,lo,mid,hi,tip=paint
    w,h,x=80,83,40
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    wall(d,(1,29,78,81),colors,stone=True)
    for u in (5,55):
        iron_arch(d,u,50,u+19,77,paint,style in ("hill","city"))
    # Two ridges behind a shallow elliptical glass vault.
    for u in (2,41):
        hip(p,u,19,u+36,41,paint,metal=True)
    for u in (3,26,54,76):sidepost(d,u,45,78,paint)
    d.rectangle((0,41,79,48),fill=ink,outline=NIGHT)
    d.line((1,42,78,42),fill=tip,width=2)
    d.line((1,44,78,44),fill=mid)
    for u in range(3,80,6):d.point((u,46),fill=GOLD)
    d.chord((7,9,73,49),180,360,fill=ink,outline=EDGE)
    d.chord((9,11,71,47),180,360,fill="#79bdc6",outline=tip)
    for i in range(-5,6):
        y=12+int(10*(i/5)**2)
        a=x+i*5
        d.line((a,y,a+1,28),fill=lo)
        d.line((a+2,y,a+3,25),fill="#bfdfce")
    for v in (10,13,21):d.arc((7,v,73,56-v+9),180,360,fill=ink,width=2)
    for j,c in enumerate((ink,tip,lo,ink)):d.line((6,29+j,74,29+j),fill=c)
    wall(d,(26,27,54,81),colors,stone=True)
    gable(p,x,31,17,paint,wall=colors[0],height=19)
    for side in (-1,1):
        sidepost(d,x+side*13,30,79,paint)
        for i in (1,2,3):
            d.line((x+side*7,30+3*i,x+side*10,30+3*i),fill=ink)
    d.line((x,7,x,0),fill=EDGE)
    d.polygon([(x+1,1),(x+10,3),(x+1,5)],fill=SCARLET[2],outline=SCARLET[0])
    clock(d,x,26,10)
    portal(d,x,h,paint,True)
    for dy,c in enumerate([ink,tip,hi,mid,lo,ink,EDGE]):
        gap=3-max(0,min(3,dy))
        d.line((19+gap,47+dy,61-gap,47+dy),fill=c)
    for u in (23,57):
        d.rectangle((u-2,53,u+2,60),fill=GOLD,outline=EDGE)
        d.line((u-3,54,u+3,54),fill=ink)
        d.line((u,55,u,58),fill=WHITE)
    # Enamel rectangle below the round clock, facing the square.
    d.rounded_rectangle((31,38,49,51),radius=3,fill=ink,outline=GOLD)
    d.rectangle((36,40,44,48),fill=SCARLET[2],outline=IVORY)
    d.rectangle((37,41,43,44),fill="#95d0db")
    d.line((40,41,40,44),fill=ink)
    for u in (37,43):
        d.point((u,46),fill=GOLD)
        d.line((u,48,u-1 if u<40 else u+1,49),fill=IVORY)
    return p


DRESSES={"galar_hammerlocke":("teal","limestone"),"galar_wedgehurst":("moss","milk"),
         "galar_motostoke":("rust","copper"),"galar_wyndon":("blue","ice"),
         "galar_circhester":("slate","lavender")}


def tailor(style,salon):
    color,stone=DRESSES[style]
    paint=ROOFS[color]
    stripe=VIOLET if salon else SCARLET if color!="rust" else PEACOCK
    w,h=48,75
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    wall(d,(1,24,w-2,h-2),FACINGS[stone],stone=True)
    for u in (5,31):
        glass(d,u,29,12,11,bars=6)
    hip(p,0,4,w-1,22,paint,metal=salon)
    if not salon:chimney(p,32,3)
    for u in (3,44):sidepost(d,u,45,73,paint)
    for u in (6,34):
        glass(d,u,51,8,16,bars=9)
        if salon:
            d.rectangle((u+1,59,u+6,65),fill=stripe[0])
            for i in range(2):d.line((u+2,60+3*i,u+5,60+3*i),fill=stripe[4])
        else:
            d.polygon([(u+2,56),(u+5,56),(u+4,59),(u+6,64),(u+1,64),(u+3,59)],fill=stripe[2])
            d.line((u+2,59,u+5,59),fill=GOLD)
    lintel(d,24,h-1,paint,span=8)
    for a,b in [(1,14),(33,46)]:blind(d,a,b,41,stripe)
    d.rectangle((13,39,34,46),fill=paint[1],outline=paint[0])
    d.line((14,40,33,40),fill=paint[4])
    badge(d,24,33,"boutique")
    if salon:
        d.ellipse((18,27,30,39),fill="#4d4360")
        for i in (-1,1):
            d.line((24+i*4,29,24-i*2,35),fill=WHITE,width=2)
            d.ellipse((24-i*3-2,34,24-i*3+2,38),outline=GOLD)
        d.point((24,33),fill=GOLD)
        for i in range(9):
            d.line((2,52+i*2,4,50+i*2),fill=("#eb645f",WHITE,"#4886b8",WHITE)[i%4],width=2)
    if style=="galar_circhester":
        powder(d,9,36,6)
        powder(d,0,15,22)
        powder(d,29,47,22)
    return p


def rows(style):
    """The full-width bay is a shop window or an enclosed cafe terrace."""
    cafe=style in ("espresso","cocoa","latte")
    flats=style=="terrace"
    cold=style.startswith("night")
    w,h,x=80,89 if not cold else 78,40
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    accent,plaster={
        "espresso":("rust","limestone"),"cocoa":("teal","copper"),"latte":("slate","milk"),
        "forge":("slate","copper"),"night":("blue","ink"),"night_film":("teal","lavender"),
        "night_vinyl":("rose","ink"),"terrace":("teal","limestone")
    }[style]
    colors=FACINGS[plaster]
    paint=ROOFS[accent]
    stripe=SCARLET if cafe else paint
    wall(d,(2,h-60,w-3,h-2),colors,stone=True)
    for u in (5,26,54,74):sidepost(d,u,h-57,h-4,paint)
    for u in (15,40,64):
        window(p,u-5,h-53,11,13,flowers=flats)
        if cafe or flats:balustrade(d,u-8,h-38,16)
    hip(p,0,7 if not cold else 2,w-1,h-64,paint,metal=style=="night")
    if not cold:
        chimney(p,60 if cafe else 14,3)
        if flats:
            gable(p,39,h-56,14,paint,wall=colors[0],height=14)
    for j,c in enumerate((paint[0],colors[4],paint[2],paint[1],paint[0])):
        d.line((1,h-35+j,78,h-35+j),fill=c)
    for u in (7,55):
        if flats:
            iron_arch(d,u,h-27,u+17,h-7,paint,True)
            trough(d,u+1,h-7,16,"#e97071")
        else:
            glass(d,u,h-25,18,17,bars=6,lit=cafe)
            awning=stripe
            if cold:
                d.rectangle((u-2,h-32,u+19,h-25),fill=NIGHT,outline=paint[4])
                for i in range(0,18,5):d.line((u+1+i,h-29,u+2+i,h-28),fill=GOLD)
            else:blind(d,u-3,u+20,h-33,awning)
            if cafe:
                for v in (u+4,u+12):
                    d.rectangle((v-2,h-14,v+1,h-11),fill=IVORY,outline=EDGE)
                    d.point((v,h-16),fill=WHITE)
                trough(d,u+2,h-7,14,"#f48768")
            elif style=="night_vinyl":
                d.ellipse((u+3,h-21,u+14,h-10),fill=EDGE,outline=NIGHT)
                d.ellipse((u+7,h-17,u+10,h-14),fill="#fa9d71")
                d.arc((u+5,h-19,u+12,h-12),192,270,fill=WHITE)
            else:
                d.rectangle((u+1,h-16,u+16,h-10),fill="#bc8257",outline=EDGE)
                for i in range(4):
                    col=(GOLD,"#e5645e",PEACOCK[2],IVORY)[i]
                    d.rectangle((u+2+4*i,h-16-i%3,u+4+4*i,h-14),fill=col)
    if flats:
        portal(d,x,h,paint)
        blind(d,28,51,h-33,paint)
    else:
        lintel(d,x,h-1,paint)
        badge(d,x,h-36,"bean" if cafe else "goods")
        if not cafe:
            pole="#7be3db" if style=="night_film" else "#ec88ad" if cold else GOLD
            for v in (-1,1):
                q=x+v*12
                d.line((q,h-25,q,h-8),fill=EDGE,width=4)
                d.line((q,h-25,q,h-8),fill=pole,width=2)
            d.rectangle((35,h-41,45,h-31),fill=EDGE)
            d.rectangle((36,h-37,44,h-32),fill=pole)
            d.arc((38,h-40,42,h-34),180,360,fill=IVORY)
    return p


def farmyard(style):
    barn=style in ("hay","loft")
    h,w,x=(78,80,40) if barn else (61,64,24)
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    paint=ROOFS[{"hay":"rust","loft":"rye","pond":"teal","brook":"moss"}[style]]
    board=FACINGS["milk"]
    wall(d,(2,25,w-3,h-2),board,wood=True)
    if barn:
        hip(p,0,4,w-1,h-44,paint)
        gable(p,x,h-38,23,paint,wall=board[0],height=21)
        for u in (5,22,58,74):sidepost(d,u,h-39,h-4,paint)
        for u in (9,61):
            window(p,u,h-28,10,14)
            for i in range(0,11,4):d.line((u+i,h-28,u+i,h-15),fill=paint[0])
        d.rectangle((x-14,h-34,x+14,h-2),fill="#693f3c",outline=NIGHT)
        for i in range(9):
            u=x-13+3*i
            d.line((u,h-30,u,h-4),fill="#aa6948",width=2)
        for u in (x-13,x+1):
            d.rectangle((u,h-29,u+12,h-4),outline="#e4b26a",width=2)
            for q,b in ((h-4,h-29),(h-29,h-4)):d.line((u,q,u+12,b),fill=IVORY)
        d.rectangle((x-2,h-18,x+2,h-15),fill=NIGHT,outline=GOLD)
        for i,c in enumerate((NIGHT,IVORY,paint[3],paint[0])):d.line((x-17,h-36+i,x+17,h-36+i),fill=c)
        d.line((x-15,h-2,x+15,h-2),fill=IVORY,width=2)
    else:
        # Nursery greenhouse extends past the pink cottage, under a
        # translucent roof. A second door would imply a false exit.
        hip(p,0,3,44,h-36,ROOFS["rose"])
        gable(p,x,h-28,13,ROOFS["rose"],wall=board[0],height=15)
        dome(d,51,h-28,11,paint)
        glass(d,41,h-24,21,17,bars=5)
        for u in range(44,61,4):
            d.line((u,h-9,u,h-15-(u%3)),fill=paint[0])
            d.ellipse((u-2,h-16,u+1,h-13),fill="#86ba59")
            d.point((u,h-16),fill=GOLD)
        lintel(d,x,h-1,paint,span=8,glassdoor=False)
        d.ellipse((x-5,h-41,x+5,h-29),fill=IVORY,outline=EDGE)
        for i in range(3):d.ellipse((x-3+3*i,h-35+i%2,x-1+3*i,h-33+i%2),fill=paint[2])
        d.line((6,h-25,6,h-8),fill=paint[1],width=2)
        d.polygon([(7,h-24),(14,h-21),(7,h-18)],fill=SCARLET[3],outline=SCARLET[0])
        trough(d,3,h-8,9)
    return p


def spire(style):
    """Layered terracotta and frosted glass above the three lift bays."""
    w,h,x=80,143,40
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    paint=PEACOCK if style=="battle" else VIOLET
    def step(l,t,r):
        wall(d,(l,t,r,h-2),FACINGS["shell"])
        for v in range(t+10,h-12,11):
            glass(d,l+5,v,r-l-9,8,bars=5)
        for u in (l+1,r-4):
            d.rectangle((u,t,u+3,h-7),fill="#cb726a",outline=paint[0])
            d.line((u+1,t+1,u+1,h-8),fill="#ffc58e")
        d.rectangle((l-1,t-2,r+1,t+5),fill=paint[1],outline=EDGE)
        d.line((l,t-1,r,t-1),fill=GOLD,width=2)
        d.line((l+1,t+4,r-1,t+4),fill=paint[3])
    for u in (34,40,46):
        d.rectangle((u-1,3+abs(u-40),u+1,29),fill=GOLD,outline=EDGE)
        d.point((u,2+abs(u-40)),fill="#f86058")
    for l,t,r in [(2,68,77),(10,42,69),(18,31,61),(25,17,54)]:
        step(l,t,r)
    for u in (21,55):
        d.line((u,32,u,h-4),fill=paint[2],width=4)
        d.line((u,34,u,h-6),fill=paint[4])
    d.rectangle((16,h-34,63,h-1),fill=paint[1],outline=EDGE)
    for u in (20,52):glass(d,u,h-25,8,19,lit=True)
    for i,c in enumerate((EDGE,GOLD,paint[3],paint[1],EDGE)):
        d.line((13,h-37+i,66,h-37+i),fill=c)
    lintel(d,x,h-1,paint)
    badge(d,x,h-40,"hotel")
    if style=="battle":
        d.ellipse((32,h-48,48,h-32),fill=EDGE,outline=GOLD)
        d.line((x,h-40,x,h-35),fill=GOLD,width=3)
        d.line((x-3,h-35,x+3,h-35),fill=GOLD)
        for u in (x-5,x+3):d.rectangle((u,h-43,u+2,h-40),outline=GOLD)
        d.pieslice((x-3,h-47,x+3,h-38),0,180,fill=GOLD)
        d.line((x-3,h-44,x+3,h-44),fill=WHITE)
        return p
    d.ellipse((34,h-46,46,h-34),fill="#593956")
    for a,b in ((-3,0),(0,-3),(3,0),(0,3)):
        d.ellipse((x+a-2,h-42+b,x+a+2,h-38+b),fill="#f68a90")
    d.ellipse((x-2,h-42,x+2,h-38),fill=GOLD,outline="#a5475a")
    return p


def lodge(style):
    snow=style in ("east","west")
    paint=PEACOCK if style=="east" else ROOFS["slate"] if snow else VIOLET if style=="capital" else ROOFS["moss"]
    stone=FACINGS["limestone" if snow else "shell" if style=="capital" else "milk"]
    p=Image.new("RGBA",(96,117))
    d=ImageDraw.Draw(p)
    wall(d,(2,36,93,115),stone,stone=True)
    for v in [62,85,107]:
        for i,c in enumerate((stone[3],stone[4],stone[2],stone[3])):
            d.line((1,v+i,94,v+i),fill=c)
    for j,v in enumerate((46,69,92)):
        for u in ((10,29,47,66,85) if j==0 else (10,24,56,71,86) if j==1 else (11,65,84)):
            if u==24 and style=="east":continue
            iron_arch(d,u-6,v-2,u+6,v+13,paint,(u+j)%3==0)
    hip(p,0,13,95,36,paint)
    for u in (10,32,62,85):
        if u==(10 if style=="east" else 85):continue
        window(p,u-4,27,9,10,False)
        gable(p,u,26,8,paint,wall=stone[0],height=7)
    # A set-back lantern on the street corner. East and west wings
    # face one another across a square, and share the same cornices.
    u=12 if style=="east" else 83
    wall(d,(u-10,12,u+10,115),stone,stone=True)
    dome(d,u,14,10,paint)
    for v in range(23,105,23):
        window(p,u-5,v,11,12,flowers=not snow)
        if snow:balustrade(d,u-7,v+14,14)
    if snow:
        powder(d,15,79,13)
        powder(d,0,94,39)
    for u in (18,55):
        balustrade(d,u,59,22)
        if not snow:trough(d,u+3,61,16)
    for u in (25,55):
        sidepost(d,u,88,114,paint)
        d.rectangle((u-3,92,u+3,99),fill=GOLD,outline=EDGE)
        d.line((u-1,94,u-1,97),fill=IVORY)
    portal(d,40,117,paint,True)
    blind(d,22,58,79,SCARLET if style=="west" else paint)
    badge(d,40,75,"hotel")
    if snow:
        d.ellipse((34,69,46,81),fill="#405672")
        if style=="west":
            badge(d,84,95,"bistro")
            d.line((37,72,43,72,40,72,40,78,43,78,37,78),fill=GOLD)
        else:
            for dx in (-2,2):d.line((40+dx,72,40+dx,78),fill=GOLD,width=2)
    return p
