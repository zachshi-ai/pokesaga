"""Cinema marquee, harbour club and civic wings. Drawn on a 16-pixel grid."""
from PIL import Image,ImageDraw
from .tiles import ROOT
from .urban import block,EDGE,IVORY,GOLD,FOLDER


def star(d,x,y,r,fill,edge):
    path=[(0,-10),(3,-3),(10,-3),(4,1),(6,9),(0,4),(-6,9),(-4,1),(-10,-3),(-3,-3)]
    d.polygon([(x+round(a*r/10),y+round(b*r/10)) for a,b in path],fill=fill,outline=edge)


def premiere():
    im=Image.new("RGBA",(184,163))
    im.alpha_composite(block(184,117,"red",hotel=False,vents=False),(0,46))
    d=ImageDraw.Draw(im)
    for n in range(2):
        x=36 if n==0 else 147
        d.rectangle((x-17,85,x+17,123),fill="#7c4652",outline=EDGE)
        d.rectangle((x-15,87,x+15,120),fill="#293957",outline=GOLD)
        for u in [x-12,x+11]:
            for y in range(90,119,5):d.rectangle((u,y,u+1,y+1),fill="#abcee1")
        star(d,x,104,10,GOLD if n==0 else "#8bd7dc",IVORY)
        for v in (92,114):d.line((x-8,v,x+8,v),fill="#6f92c1")
    for x in (14,44,118,148):
        d.polygon([(x,80),(x+5,44),(x+16,44),(x+20,80)],fill="#e1ab70",outline=EDGE)
        d.line((x+2,79,x+6,46),fill=IVORY,width=2)
        d.rounded_rectangle((x+2,37,x+19,46),2,fill=GOLD,outline=EDGE)
        for v in (50,55,60,65,70):d.line((x+8,v,x+13,v),fill="#ae6659",width=2)
    # concentric silver film reel
    d.ellipse((55,9,128,82),fill="#7b8695",outline=EDGE)
    d.ellipse((55,4,128,77),fill="#ccdcdb",outline=EDGE)
    d.arc((58,7,125,74),186,324,fill=IVORY,width=3)
    d.ellipse((60,9,123,72),fill="#9fabbf",outline="#465070")
    d.ellipse((69,18,114,63),fill="#627495",outline=IVORY)
    for x,y in ((92,21),(111,35),(103,56),(81,56),(73,35)):
        d.ellipse((x-8,y-8,x+8,y+8),fill="#364369",outline=IVORY)
        d.arc((x-7,y-7,x+7,y+7),180,344,fill="#242d45",width=3)
    d.ellipse((86,35,98,47),fill="#dda344",outline=EDGE)
    d.ellipse((89,38,95,44),fill=IVORY,outline=EDGE)
    for left in (63,111):
        d.rectangle((left,83,left+8,147),fill="#cb5863",outline=EDGE)
        for y in range(87,145,6):d.rectangle((left+3,y,left+5,y+2),fill=GOLD)
    d.polygon([(44,131),(50,122),(133,122),(139,131),(139,138),(44,138)],fill="#813847",outline=EDGE)
    d.rectangle((44,128,139,135),fill="#dc5456",outline=EDGE)
    for a in range(47,138,6):d.rectangle((a,130,a+2,132),fill="#fff7bd")
    d.rectangle((65,96,118,126),fill="#883641",outline=EDGE)
    d.rectangle((68,98,115,124),fill="#443853",outline=GOLD)
    star(d,92,111,12,"#ffd557","#ae6447")
    for a in (76,107):star(d,a,111,5,IVORY,"#c17050")
    return im


def port_club():
    im=Image.new("RGBA",(52,106))
    im.alpha_composite(block(52,91,"indigo",vents=False),(0,15))
    d=ImageDraw.Draw(im)
    for l,r in ((4,12),(39,47)):
        d.rectangle((l,3,r,51),fill="#70637e",outline=EDGE)
        d.rectangle((l-2,2,r+2,8),fill="#b3cbd5",outline=EDGE)
        d.line((l+2,10,l+2,48),fill="#ecb674")
        for v in (12,16,20):d.line((l+3,v,r-1,v),fill=EDGE,width=2)
    d.rectangle((1,45,50,77),fill="#583953",outline=EDGE)
    d.rectangle((4,47,47,74),fill="#31324f",outline="#c49cc0")
    # Equalizer motif and two rows of lights distinguish the basement entrance.
    for j,h in enumerate([5,10,7,14,20,16,12,15,9,6]):
        x=7+j*4
        for k in range(0,h,3):
            d.rectangle((x,70-k,x+1,71-k),fill="#d397c1" if k>10 else "#78ced2")
    for x in (5,45):
        for v in (82,88,94):d.rectangle((x,v,x+1,v+2),fill="#f0a48f")
    return im


def create():
    folder=ROOT/"assets/unova/facades"
    tollhouse().save(FOLDER/"town_tollhouse.png")
    premiere().save(FOLDER/"town_premiere.png")
    port_club().save(folder/"street_club.png")
    block(48,70,"teal").save(folder/"street_loft.png")
    for key,w,h,col in (("workshop",56,75,"grey"),("school_wing",71,72,"teal"),
                        ("farmhouse",62,68,"sand"),("workroom",62,68,"cream"),
                        ("port_wing",60,74,"indigo"),("storehouse",61,60,"red")):
        block(w,h,col,shop=False,vents=key not in ("farmhouse","workroom")).save(folder/("street_"+key+".png"))


def tollhouse():
    """A deep aperture and lintel distinguish a route exit from a home."""
    im=block(96,93,"teal",shop=False,vents=False)
    d=ImageDraw.Draw(im)
    d.rectangle((4,35,91,91),fill="#b8c7be",outline=EDGE)
    for x in (7,71):
        d.rectangle((x,39,x+17,87),fill="#79999a",outline=EDGE)
        for y in range(43,86,7):
            d.line((x+1,y,x+16,y),fill=IVORY)
        d.rectangle((x+3,51,x+14,66),fill="#426688",outline=EDGE)
        d.line((x+4,58,x+9,53),fill="#acebde",width=2)
        d.line((x+9,51,x+9,66),fill=EDGE)
    for i,c in ((0,EDGE),(2,"#e6c376"),(5,"#64788c"),(7,"#202e4b")):
        d.rounded_rectangle((26+i,43+i,69-i,112),radius=19-i,fill=c)
    for j in range(5):
        d.rectangle((35,77+j*3,60,79+j*3),fill=["#374660","#50627b","#717890","#8399a0","#abada9"][j])
        d.line((35,77+j*3,60,77+j*3),fill="#b2c8be")
    for y in (39,44):
        d.line((43,y,48,y-3,53,y),fill="#375672",width=2)
    return im

def forecourt(p):
    """The northern stop is a motion-picture set. The real return
    door of the cinema is the middle of the red carpet, on the east."""
    from .districts import reopen
    from .habitation import exhibit
    from .verandas import pockets
    from .tiles import surface
    from .quays import medallion
    reopen(p,(38,19,43,20),(47,19,52,20),(37,20,37,21),(53,20,53,21))
    pockets(p,"bush",(36,16,37,19),(53,16,54,19),(36,20,36,22),(54,20,54,22))
    for x in range(30,33):
        exhibit(p,x,8,"北面的列车是拍片用的布景。沿着星星往南走，左转去摄影棚，右转看电影。")
    for x in (42,43,47,48):
        exhibit(p,x,22,"首映散场后，从红毯走回放映厅，可以在厅内翻阅上映记录。")
    def court(pic):
        d=ImageDraw.Draw(pic)
        # Close the end of the disused elevated track with a clapperboard.
        x=31*16+8;y=8*16+8
        for u in (x-18,x+18):
            d.rectangle((u-3,y-10,u+3,y+5),fill="#77644c",outline=EDGE)
            d.ellipse((u-5,y+2,u+5,y+6),fill=EDGE)
        d.rounded_rectangle((x-22,y-19,x+22,y+1),radius=2,fill="#29374d",outline=EDGE)
        d.rectangle((x-21,y-18,x+21,y-15),fill=IVORY)
        for i in range(5):
            a=x-18+i*8
            d.polygon(((a,y-18),(a+4,y-18),(a+1,y-15),(a-3,y-15)),fill=EDGE)
        for a in (x-14,x+14):star(d,a,y-7,4,GOLD,IVORY)
        star(d,x,y-7,6,IVORY,GOLD)
        for a in range(38,53):
            for b in range(19,23):
                if 44<=a<=46:continue
                pic.paste(surface("pavers",a*b%5),(16*a,16*b))
        # A single door serving a broad, accessible apron. Each wing of
        # the foyer ends on the same row as its collision mask.
        centre=44*16+8;floor=19*16
        for l,r in ((38*16,centre-8),(centre+8,53*16-1)):
            d.rectangle((l,floor-35,r,floor-1),fill="#bc864c",outline=EDGE)
            d.rectangle((l+1,floor-33,r-1,floor-8),fill="#f4d595")
            d.line((l,floor-6,r,floor-6),fill=IVORY,width=3)
            for i in range(l+4,r-10,16):
                d.rectangle((i,floor-30,i+10,floor-10),fill="#39536b",outline=EDGE)
                d.line((i+1,floor-21,i+8,floor-28),fill="#98ccd2",width=2)
                d.line((i+5,floor-29,i+5,floor-11),fill="#d7af73")
                d.line((i,floor-19,i+10,floor-19),fill=EDGE)
            d.line((l,floor-34,r,floor-34),fill=IVORY,width=2)
        for col in (38,42,46,52):
            a=16*col+8
            d.rectangle((a-6,floor-32,a+6,floor-2),fill="#dab374",outline="#8a594b")
            d.line((a-4,floor-30,a-4,floor-3),fill=IVORY,width=3)
            for b in (floor-33,floor-7):
                d.rectangle((a-8,b,a+8,b+5),fill=GOLD,outline=EDGE)
                d.line((a-6,b+1,a+6,b+1),fill=IVORY)
        d.rectangle((centre-11,floor-31,centre+11,floor-1),fill="#33253d",outline=EDGE)
        for a in (centre-10,centre+4):
            d.rectangle((a,floor-26,a+6,floor-1),fill="#4b6487",outline="#a56757")
            d.line((a+1,floor-14,a+5,floor-18),fill=IVORY)
        d.rounded_rectangle((centre-30,floor-39,centre+30,floor-23),radius=4,fill="#96364d",outline=EDGE)
        for i in range(5):
            star(d,centre+11*(i-2),floor-31,6 if i==2 else 4,GOLD,IVORY)
        for i in range(19,23):
            l=(44 if i==19 else 43)*16;r=(47 if i==19 else 48)*16-1;t=i*16
            d.rectangle((l,t,r,t+15),fill="#b7354e")
            for a in (l+1,r-1):d.line((a,t,a,t+15),fill=GOLD,width=3)
        # Velvet ropes frame the three-tile aisle without narrowing it.
        for a in (42,47):
            x=a*16+3;y=22*16+4
            d.line((x,y-5,x+13,y,x+25,y-5),fill="#8a243e",width=4)
            d.line((x,y-6,x+13,y-1,x+25,y-6),fill="#f2786a")
            for u in (x+1,x+24):
                d.ellipse((u-4,y+4,u+4,y+9),fill=GOLD,outline=EDGE)
                d.rectangle((u-2,y-7,u+2,y+6),fill=GOLD,outline=EDGE)
                d.ellipse((u-4,y-11,u+4,y-4),fill=GOLD,outline=EDGE)
                d.point((u-1,y-9),fill=IVORY)
    p.depth.append(court)
    medallion(p,44,18,"up",hotel=True)
