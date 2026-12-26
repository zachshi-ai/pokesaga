"""Town public buildings. All coordinates are in the native prop's cropped image.

The door also has an anchor. In particular mart (24), reserve (56) and
league (88) are off centre, and the last has a bridge in front of it.
"""
from math import sqrt
from PIL import Image, ImageDraw
from .bungalows import (FOLDER, EDGE, IVORY, GOLD, POST, BEAM, SILL, ROOFS,
                        hip, gable, window, brickwork, draw as house)
from .frontage import watch, lamp
from .urban import clinic, block, STONE

ARENAS={
    # roof, wall, motif
    "oreburgh":("rye","sand","quarry"),
    "eterna":("moss","cream","leaf"),
    "hearthome":("lilac","indigo","moon"),
    "veilstone":("rust","red","belt"),
    "pastoria":("blue","teal","wave"),
    "canalave":("slate","grey","gear"),
    "snowpoint":("aqua","ice","ice"),
    "sunyshore":("copper","cream","bolt")
}
COLORS=dict(ROOFS,lilac=("#413658","#614a76","#856399","#a582b5","#cdadce"),
            copper=("#784346","#a36138","#dc953c","#f6ba4f","#ffe490"))
MODELS={
    "368a9afb":("memorial",48,174),
    "0dbbb293":("watches",147,177),
    "158a30c4":("studio",142,217),
    "f0537866":("school",142,112),
    "6b9f302f":("terminal",150,321),
    "63c5a0d5":("cylinder",76,213),
    "375d8b5f":("museum",204,239),
    "e2b77b32":("mill",108,118),
    "5238ecda":("contest",172,167),
    "70886add":("chapel",108,139),
    "fe4366d3":("reserve_view",103,156),
    "bc44bac6":("observatory",114,166),
    "8a1397d8":("command",240,204),
    "438874ab":("temple",176,190),
    "52cc80cf":("summit",184,264),
    "dffbcf9f":("lighthouse",104,211),
    "6e944736":("wind_station",112,168),
    "d818d53e":("furnace",256,259),
    "9f68d1bc":("tearoom",84,93),
    "395109d2":("florist",80,110),
    "a3074e15":("cycle",80,101),
    "bc2990cb":("condo",80,137),
    "9660d549":("elders",120,130),
    "d38ce001":("manor",176,115),
    "1314a3fc":("overgrown",176,115),
    "ba2c16ac":("slots",88,94),
    "10bc8a60":("market",105,137),
    "f9e477c1":("ribbon",156,165),
    "3e5b3597":("mall",80,151),
    "38db6cd5":("depot",90,97),
    "b2379a8d":("care",80,88),
    "0fe0b993":("goods",64,68),
    "1c3686a2":("arena",118,106),
    "37df6003":("sliding",28,30)
}
DOORS={"37df6003","d582d2ac","287b8d41","dff7314d","16774afe","06ade5c4"}


def select(key,city):
    name,w,h=MODELS[key]
    if name=="reserve_view" and city=="great_marsh_6":name+="_back"
    if name=="arena":
        assert city in ARENAS,city
        name+="_"+city
    if name in {"care","goods"} and city=="snowpoint":name+="_winter"
    return "civic_"+name,w,h


def glass(d,x,y,w,h,lit=False):
    base,sun,lo=("#de9c4e","#ffed9c","#ae6d3b") if lit else ("#659bb5","#ade0df","#49648a")
    d.rectangle((x,y,x+w-1,y+h-1),fill=base,outline=EDGE)
    d.rectangle((x+1,y+1,x+w-2,y+2),fill=lo)
    for i in range(1,w-1):
        for j in range(3,h-2):
            if (i+j)%10 in (7,8,0):d.point((x+i,y+j),fill=sun)
    for i in range(x+w//2,x+1,-7):d.line((i,y+1,i,y+h-2),fill=lo)
    for i in range(x+w//2+7,x+w-2,7):d.line((i,y+1,i,y+h-2),fill=lo)
    if h>=12:d.line((x+1,y+6,x+w-2,y+6),fill=lo)
    d.line((x,y+h,x+w-1,y+h),fill=IVORY)


def sliding(w,h):
    p=Image.new("RGBA",(w,h),EDGE)
    d=ImageDraw.Draw(p)
    d.rectangle((1,1,w-2,h-2),fill="#42648a")
    for a,b in ((1,w//2-2),(w//2+1,w-2)):
        d.rectangle((a,1,b,3),fill="#a1d5da",outline=EDGE)
        glass(d,a,4,b-a+1,h-12)
        d.line((a+1,5,a+1,h-5),fill="#75aab1")
        i=a+2 if a>1 else b-2
        d.line((i,h-14,i,h-9),fill=GOLD,width=2)
        d.line((a+2,h-6,b-2,h-6),fill="#355374")
    d.line((0,h-3,w-1,h-3),fill="#dce9d5")
    d.line((0,h-2,w-1,h-2),fill="#839898")
    return p


def frost(d,x0,y,x1):
    d.line((x0+1,y+3,x1-1,y+3),fill="#5681ad")
    d.line((x0+1,y+2,x1-1,y+2),fill="#bad6e8")
    d.rectangle((x0,y,x1,y+1),fill="#fffef5")
    for u in range(x0+2,x1-3,7):
        n=2+(u*11%5)
        d.line((u,y+1,u,y+n),fill="#93b9d9",width=3)
        d.line((u-1,y+1,u-1,y+n-1),fill="#f1fffe")
        d.line((u,y+1,u,y+n-2),fill="#d0e7ec")


def services(name,w,h):
    if name=="sliding":return sliding(w,h)
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    winter=name.endswith("winter")
    if name.startswith("care"):
        p.alpha_composite(clinic(w,77),(0,5))
        d.rectangle((29,58,50,79),fill="#364564",outline=EDGE)
        d.line((29,79,50,79),fill=IVORY)
        for x in (8,56):
            glass(d,x,59,16,13)
            d.line((x,75,x+15,75),fill="#647c96",width=2)
        if winter:
            frost(d,9,17,16)
            frost(d,60,18,71)
            frost(d,6,47,28)
            frost(d,52,47,73)
    else:
        # The wider right-hand window advertises goods. Door on x=24.
        colors=ROOFS["blue"]
        brickwork(p,(3,28,60,62),"#f1debc")
        hip(p,0,3,63,22,colors,metal=True)
        d.rectangle((3,26,60,35),fill="#6c9dce",outline=EDGE)
        for x in range(4,59,8):
            d.rectangle((x,27,x+3,33),fill="#f8f0d9")
            d.line((x,27,x+3,27),fill="#c5d9e1")
            d.line((x+4,33,x+7,33),fill="#36679a")
        glass(d,38,39,18,15)
        for x,c in [(40,"#ee7762"),(45,GOLD),(50,"#86b96a")]:
            d.rectangle((x,48,x+3,51),fill=c,outline=EDGE)
            d.point((x+1,47),fill=IVORY)
        d.rectangle((12,35,35,64),fill=colors[1],outline=EDGE)
        d.rectangle((13,43,34,64),fill=EDGE,outline=IVORY)
        d.line((14,40,33,40),fill=colors[4])
        d.ellipse((14,13,33,32),fill=colors[0],outline=EDGE)
        d.ellipse((16,15,31,30),fill=IVORY,outline=colors[3])
        d.arc((20,17,27,24),180,360,fill=colors[0],width=2)
        d.polygon([(18,21),(29,21),(27,26),(20,26)],fill=colors[2],outline=colors[0])
        d.line((21,23,26,23),fill="#bfe2db")
        lamp(d,8,44)
        if winter:
            frost(d,10,6,42)
            frost(d,38,26,61)
    return p


def symbol(d,x,y,kind,ink,shade,tile):
    """Directional emblems sized to stay legible in the 16-pixel view."""
    d.ellipse((x-13,y-13,x+13,y+13),fill=shade,outline=EDGE)
    d.ellipse((x-11,y-11,x+11,y+11),fill=ink,outline=GOLD)
    d.arc((x-10,y-10,x+10,y+10),190,316,fill=IVORY)
    def pts(*xy):return [(x+u,y+v)for u,v in xy]
    def line(c,*xy,w=1):d.line(pts(*xy),fill=c,width=w)
    if kind=="quarry":
        d.polygon(pts((-8,5),(-3,-5),(0,-2),(4,-7),(8,5)),fill=GOLD)
        line(IVORY,(-7,4),(-3,-5),(0,-2),(4,-7),(6,-2),w=2)
        line(shade,(-2,4),(1,-1),(2,4),w=2)
    elif kind=="leaf":
        d.polygon(pts((-6,4),(-6,0),(-2,-5),(6,-7),(5,1),(1,5),(-5,5)),fill="#9fd46e",outline=IVORY)
        line(ink,(-6,5),(4,-5))
        line(GOLD,(-7,7),(-3,3),w=2)
    elif kind=="moon":
        d.ellipse((x-7,y-7,x+6,y+6),fill=IVORY)
        d.ellipse((x-2,y-8,x+9,y+3),fill=ink)
        line(GOLD,(4,-6),(4,0))
        line(GOLD,(2,-3),(6,-3))
    elif kind=="belt":
        for s in (-1,1):
            d.polygon(pts((s*2,0),(s*7,2),(s*6,5),(0,2),(s*2,7),(s*5,6)),fill=GOLD)
        line(IVORY,(-7,1),(-3,-3),(2,-3),(7,1),w=3)
        d.rectangle((x-2,y-3,x+2,y+2),fill="#ce5148",outline=IVORY)
    elif kind=="wave":
        for i in (-3,3):
            line(IVORY,(-7,i+2),(-3,i-2),(3,i+2),(7,i-2),w=2)
    elif kind=="gear":
        for u,v in ((7,0),(0,7),(5,5),(5,-5)):
            line(IVORY,(-u,-v),(u,v),w=3)
        d.ellipse((x-6,y-6,x+6,y+6),fill=GOLD,outline=IVORY)
        d.ellipse((x-3,y-3,x+3,y+3),fill=ink,outline=shade)
    elif kind=="ice":
        for u,v in ((0,8),(7,4),(7,-4)):
            line(IVORY,(-u,-v),(u,v),w=2)
        for s in (1,-1):
            line(IVORY,(-3,s*7),(0,s*4),(3,s*7))
            line(IVORY,(s*6,3),(s*6,0))
            line(IVORY,(s*6,-3),(s*6,0))
        d.ellipse((x-2,y-2,x+2,y+2),fill="#bfe9ef")
    elif kind=="bolt":
        d.polygon(pts((-6,1),(0,-7),(5,-7),(0,-1),(6,-1),(-4,8),(-1,1)),fill=GOLD,outline=IVORY)


def arena(city,w,h):
    roof,stone,theme=ARENAS[city]
    ink,shade,tile,lit,ridge=colors=COLORS[roof]
    body,light,low,joint,accent=STONE[stone]
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    cx=w//2
    # Two side halls. The narrow central roof projects towards the pavement.
    # The sliding double door is a separate foreground layer at (45,67).
    d.rounded_rectangle((3,86,w-3,102),radius=6,fill=(33,39,62,88))
    for left in (3,74):
        right=left+40
        d.rectangle((left,44,right,94),fill=body,outline=joint)
        d.rectangle((left+1,47,right-1,60),fill=low)
        d.rectangle((left,85,right,94),fill=low,outline=joint)
        d.line((left+1,86,right-1,86),fill=light)
        for x in range(left+5,right-1,8):d.line((x,90,x,93),fill=joint)
        glass(d,left+6,63,29,15,theme in {"moon","ice","bolt"})
        for x in (left+1,right-5):
            d.rectangle((x,53,x+4,91),fill=low,outline=joint)
            d.line((x+1,55,x+1,89),fill=light)
        if theme in {"gear","quarry","belt"}:
            hip(p,left-2,11,right+2,50,colors,metal=theme!="belt")
            if theme=="gear":
                for x in (left+10,left+22):
                    d.rectangle((x,6,x+6,24),fill="#8090a0",outline=EDGE)
                    d.rectangle((x-1,5,x+7,10),fill=low,outline=EDGE)
                    d.line((x+1,6,x+5,6),fill=light)
                    d.line((x+1,11,x+1,22),fill=light)
            else:
                gable(p,left+20,51,16,colors)
        elif theme in {"ice","leaf","moon"}:
            hip(p,left-2,13,right+2,49,colors)
            gable(p,left+20,50,18,colors,height=20)
            if theme=="ice":frost(d,left,51,right)
            elif theme=="leaf":
                window(p,left+11,64,19,13,shutter=True,flowers=True)
            else:
                for x in (left+8,left+30):lamp(d,x,51)
        else:
            # Floodlit vaulted windows at the coast.
            d.rounded_rectangle((left-2,15,right+2,56),radius=12,fill=ink,outline=EDGE)
            d.rounded_rectangle((left,17,right,51),radius=10,fill=tile,outline=ridge,width=2)
            for x in range(left+6,right-4,7):
                d.line((x,21,x,48),fill=shade,width=2)
                d.line((x-1,21,x-1,48),fill=lit)
            if theme=="bolt":
                d.rectangle((left+6,23,right-6,41),fill="#253a66",outline=ink)
                for x in range(left+7,right-7,7):
                    for y in (24,32):
                        d.rectangle((x,y,x+5,y+6),fill="#395588")
                        d.line((x,y+5,x+5,y),fill="#568bb3",width=2)
            else:glass(d,left+11,24,19,15)
            d.line((left+3,50,right-3,50),fill=ridge)
            for x in range(left+6,right,8):d.point((x,54),fill=IVORY)
    d.rectangle((34,50,83,98),fill=body,outline=joint)
    d.rectangle((38,57,79,98),fill=low,outline=joint)
    d.rectangle((42,60,75,97),fill="#30354b",outline=joint)
    for x in (34,76):
        d.rectangle((x,58,x+7,96),fill=low,outline=joint)
        d.line((x+1,61,x+1,94),fill=light,width=2)
        d.rectangle((x-1,88,x+8,97),fill=body,outline=joint)
        d.line((x,89,x+7,89),fill=light)
        lamp(d,x+3,73)
    d.line((40,97,77,97),fill=IVORY)
    d.line((40,99,77,99),fill=EDGE)
    # A ribbed barrel roof. Light strikes the high left edge all the way
    # to the fanlight. The darker eaves sit above the actual door lintel.
    for i in range(-28,29):
        height=sqrt(max(0,1-(i/28)**2))
        top=22-round(20*height)
        base=59-round(20*height)
        u=cx+i
        color=shade if i>18 or i<-23 else lit if -15<=i<4 else tile
        d.line((u,top,u,59),fill=ink)
        d.line((u,top+1,u,base-1),fill=color if abs(i)<28 else ink)
        if abs(i)%7==0 and abs(i)<27:d.line((u,top+2,u,base-1),fill=shade)
        if i%7==1 and abs(i)<26:d.line((u,top+2,u,base-2),fill=ridge if i<5 else lit)
        d.point((u,top+1),fill=ridge)
        for y,c in enumerate((ink,ridge,lit,tile,shade,ink),base):d.point((u,y),fill=c)
    d.rectangle((31,59,87,63),fill=shade,outline=ink)
    d.line((32,60,86,60),fill=ridge)
    for x in (38,80):
        d.polygon([(x-5,47),(x+4,47),(x+4,58),(x-5,58)],fill=lit,outline=ink)
        d.line((x-3,57,x-3,51,x,48,x+2,51,x+2,57),fill=GOLD)
    if theme=="ice":
        frost(d,33,59,85)
        frost(d,9,15,32)
        frost(d,83,15,109)
        for y in range(2,12):
            span=round(28*sqrt(max(0,1-((22-y)/20)**2)))
            d.line((cx-span,y,cx+span,y),fill="#f6fbff" if y<11 else "#c5e2f2")
    if theme=="quarry":
        for x in (1,98):
            for y in (78,85,92):
                a=x+(2 if y==85 else 0)
                d.rectangle((a,y,a+16,y+7),fill="#a37960",outline=joint)
                d.line((a+2,y+1,a+13,y+1),fill="#ebc38e")
                d.line((a+1,y+6,a+14,y+6),fill="#785550")
                d.point((a+6,y+4),fill="#d29671")
    if theme=="belt":
        for x in (10,108):
            d.line((x,27,x,91),fill=joint,width=2)
            d.polygon([(x-5,36),(x+5,36),(x+5,84),(x,81),(x-5,84)],fill="#cd523c",outline=ink)
            for y in (45,55,65):
                d.polygon([(x-3,y+4),(x,y),(x+3,y+4),(x,y+8)],outline=IVORY)
            d.ellipse((x-2,25,x+2,29),fill=GOLD,outline=ink)
    if theme=="moon":
        for x in (10,107):
            d.rectangle((x-5,21,x+5,61),fill="#706689",outline=EDGE)
            d.polygon([(x-9,28),(x,6),(x+9,28)],fill=shade,outline=EDGE)
            d.line((x-7,26,x,9),fill=lit,width=2)
            d.ellipse((x-2,4,x+2,8),fill=GOLD,outline=ink)
            d.rectangle((x-3,31,x+3,42),fill=GOLD,outline=ink)
            d.line((x,32,x,41),fill=ink)
            lamp(d,x,52)
    symbol(d,cx,49,theme,ink,shade,tile)
    return p


def create():
    FOLDER.mkdir(parents=True,exist_ok=True)
    for name,w,h in MODELS.values():
        place=list(ARENAS) if name=="arena" else (["","snowpoint"] if name in ("goods","care") else [""])
        for city in place:
            if name=="arena":
                label=name+"_"+city
                p=arena(city,w,h)
            elif name in ("care","goods","sliding"):
                label=name+("_winter" if city=="snowpoint" else "")
                p=services(label,w,h)
            else:
                label=name
                p=landmark(name,w,h)
            assert p.size==(w,h),(label,p.size,w,h)
            p.save(FOLDER/("civic_"+label+".png"),optimize=True)
            if label=="reserve_view":
                landmark("reserve_view_back",w,h).save(FOLDER/"civic_reserve_view_back.png",optimize=True)


def portal(p,x,y,r=12,h=22,style="teal",*,open_gate=True,door=False,cover=True):
    """The same landing can have a walk-through, a field door or a locked shutter."""
    d=ImageDraw.Draw(p)
    ink,shade,tile,lit,ridge=COLORS[style]
    t=y-h
    d.rectangle((x-r-3,t-3,x+r+2,y),fill="#403849",outline=EDGE)
    if not open_gate:
        d.rectangle((x-r,t,x+r-1,y-2),fill="#455877",outline=ink)
        if door:p.alpha_composite(sliding(2*r,h),(x-r,t))
    else:
        for j,c in enumerate(("#333249","#474051","#565365","#776b6b")):
            d.line((x-r,y-11+j*3,x+r-1,y-11+j*3),fill=c,width=3)
    for a in (x-r-4,x+r):
        d.rectangle((a,t-2,a+3,y),fill=SILL,outline=POST)
        d.line((a+1,t,a+1,y-3),fill=IVORY)
    d.line((x-r-3,y-1,x+r+2,y-1),fill=IVORY)
    d.line((x-r-3,y,x+r+2,y),fill=POST)
    if cover:
        d.polygon([(x-r-7,t),(x-r-3,t-7),(x+r+2,t-7),(x+r+6,t),(x+r+6,t+2),(x-r-7,t+2)],
                  fill=tile,outline=ink)
        d.line((x-r-5,t,x+r+4,t),fill=ridge)
        d.line((x-r-3,t-5,x+r+2,t-5),fill=lit)
    for a in (x-r-6,x+r+5):
        lamp(d,a,t+9)


def cloth(d,x,y,r,style):
    ink,shade,tile,lit,ridge=COLORS[style]
    for i in range(-r,r,5):
        left=x+i
        c=tile if i//5%2 else IVORY
        d.rectangle((left,y,left+4,y+7),fill=c)
        d.line((left,y,left+4,y),fill=ink)
        d.line((left,y+1,left+4,y+1),fill=lit if c==tile else "#fff8dc")
        d.rectangle((left,y+8,left+4,y+9),fill=shade if c==tile else "#d9c6ad")
        d.line((left+1,y+10,left+3,y+10),fill=ink)


def panel(d,x,y,r,style):
    ink,shade,tile,lit,ridge=COLORS[style]
    d.rounded_rectangle((x-r,y-9,x+r,y+9),radius=5,fill=shade,outline=ink)
    d.rounded_rectangle((x-r+2,y-7,x+r-2,y+7),radius=4,fill=ink,outline=GOLD)


def bloom(d,x,y,c="#f39095"):
    for a,b in ((-1,-3),(2,-2),(2,2),(-2,2),(-3,-1)):
        d.ellipse((x+a-2,y+b-2,x+a+2,y+b+2),fill=c,outline="#983e60" if c!="#fffab7" else "#bd742e")
    d.ellipse((x-2,y-2,x+2,y+2),fill=GOLD,outline=POST)
    d.point((x-1,y-2),fill=IVORY)


def shops(name,w,h):
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    floor,cx,roof={
        "florist":(100,40,"rose"),
        "tearoom":(89,42,"rust"),
        "cycle":(97,40,"blue"),
        "slots":(79,40,"lilac"),
        "market":(122,48,"rye"),
        "depot":(80,42,"slate")
    }[name]
    colors=COLORS[roof]
    ink,shade,tile,lit,ridge=colors
    if name=="depot":
        # This entrance opens back onto the steep stairs.
        p=block(w,floor,"grey",shop=False)
        d=ImageDraw.Draw(p)
        hip(p,2,7,w-3,37,colors,metal=True)
        for x in (14,70):
            d.rectangle((x-6,45,x+7,57),fill=ink,outline=EDGE)
            for y in range(47,56,3):d.line((x-4,y,x+5,y),fill=lit)
        d.rectangle((24,47,60,79),fill="#353343",outline=ink)
        for i in range(4):
            d.line((25,47+i*3,59,47+i*3),fill=lit if i<3 else GOLD,width=2)
            d.line((25,48+i*3,59,48+i*3),fill=shade if i<3 else POST)
        d.line((25,77,59,77),fill="#cdc5af",width=2)
        for x in (21,63):
            for y in range(51,77,6):
                d.line((x-1,y,x+1,y),fill=GOLD,width=3)
                d.line((x-1,y+3,x+1,y+3),fill=ink,width=3)
        panel(d,cx,31,12,roof)
        star(d,cx,31)
        out=Image.new("RGBA",(w,h))
        out.alpha_composite(p)
        return out
    top=floor-(44 if name in ("florist","market") else 41)
    d.rounded_rectangle((1,floor-6,w-1,floor+3),radius=4,fill=(41,44,68,91))
    brickwork(p,(4,top,w-5,floor),"#ede0ba")
    hip(p,0,top-38,w-1,top,colors,metal=name in ("cycle","market"))
    for left,right in [(10,cx-19),(cx+18,w-11)]:
        if right-left<7:continue
        window(p,left,floor-25,right-left,13,flowers=name in ("florist","tearoom"))
    if name=="market":
        for j,u in enumerate((16,35,61,79)):
            d.line((u,13,u,41),fill=POST,width=2)
            d.polygon([(u,13),(u+10,17),(u,22)],fill=IVORY if j%2 else "#df7746",outline=POST)
        for x in (23,48,73):
            gable(p,x,top,12,colors,height=15)
        for x in (8,w-10):
            d.rectangle((x-2,top+7,x+2,floor-9),fill=SILL,outline=POST)
        portal(p,cx,floor,r=17,h=28,style="rust",cover=False)
        cloth(d,50,top+6,45,"teal")
        for x in (13,78):
            d.rectangle((x-2,floor-11,x+12,floor-1),fill=SILL,outline=POST)
            for i,c in enumerate(("#7da755","#e96854","#efb34f")):
                d.ellipse((x+4*i-1,floor-13-(i&1),x+4*i+3,floor-9-(i&1)),fill=c,outline=POST)
        return p
    if name=="florist":
        gable(p,cx,top,24,colors,height=18)
        portal(p,cx,floor,r=10,h=27,style=roof,cover=False)
        cloth(d,cx,top+7,35,"rose")
        for i in range(3):
            d.line((cx-12+i*12,top-5,cx+i-1,top+1),fill="#447856",width=2)
            bloom(d,cx-11+i*11,top-7+3*(i%2),"#ee7884" if i!=1 else "#fffab7")
        for a in [4,68]:
            for y in range(top+19,floor-2,7):
                d.ellipse((a-2,y,a+7,y+8),fill="#7eb258",outline="#437554")
                d.point((a+2,y+2),fill="#bfd36f")
            bloom(d,a+2,floor-13)
        return p
    if name=="tearoom":
        gable(p,cx,top,21,colors)
        portal(p,cx,floor,h=23,r=10,style="rye",open_gate=False,door=True,cover=False)
        cloth(d,cx,top+6,35,"rust")
        panel(d,cx,top-3,12,roof)
        d.arc((cx+1,top-5,cx+7,top),245,120,fill=IVORY,width=2)
        d.rectangle((cx-5,top-6,cx+3,top),fill=IVORY)
        d.line((cx-4,top-5,cx+2,top-5),fill=SILL)
        d.line((cx-6,top+1,cx+5,top+1),fill=GOLD)
    elif name=="cycle":
        portal(p,cx,floor,r=10,h=21,style=roof,open_gate=False)
        panel(d,cx,top,21,roof)
        for u in (cx-9,cx+8):
            d.ellipse((u-4,top-2,u+4,top+6),outline=IVORY)
        d.line((cx-9,top+2,cx-3,top-3,cx+5,top-3,cx-1,top+2,cx-4,top-5),fill=GOLD)
        d.line((cx-9,top+2,cx-1,top+2),fill=GOLD)
        d.line((cx+8,top+2,cx+4,top-5,cx+7,top-5),fill=IVORY)
    else:
        portal(p,cx,floor,h=24,style=roof)
        panel(d,cx,top-1,24,roof)
        for i in range(-1,2):
            u=cx+i*11
            d.rectangle((u-4,top-6,u+4,top+3),fill=IVORY)
            d.line((u-2,top-5,u+2,top-5,u-1,top+2),fill="#df4d61",width=2)
        for x in (6,78):
            d.rectangle((x-2,top+1,x+3,floor-3),fill=ink,outline=EDGE)
            for t in range(top+3,floor-4,5):d.rectangle((x,t,x+1,t+1),fill=GOLD if t%2 else ridge)
    return p


def star(d,x,y):
    d.polygon([(x,y-6),(x+2,y-2),(x+6,y),(x+2,y+1),(x,y+6),(x-2,y+1),(x-6,y),(x-2,y-2)],fill=GOLD)
    d.point((x-1,y-1),fill=IVORY)


def estate(name,w,h):
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    old=name=="overgrown"
    ribbon=name=="ribbon"
    foot=138 if ribbon else 110
    roof="slate" if old else "lilac" if ribbon else "rust"
    colors=COLORS[roof]
    cx=72 if ribbon else 88
    top=foot-(66 if ribbon else 62)
    # The recessed long galleries connect to three projecting pavilions.
    d.rounded_rectangle((1,foot-13,w-1,foot+3),radius=4,fill=(39,48,69,85))
    brickwork(p,(6,top,w-7,foot-10),"#edd5a5")
    hip(p,0,top-31,w-1,top,colors)
    for x in list(range(cx-41,9,-16))+list(range(cx+30,w-14,16)):
        window(p,x,top+11,10,12)
        window(p,x,foot-32,10,12)
    for i,x in enumerate((24,w-25,cx)):
        centre=i==2
        width=24 if centre else 21
        eave=top+(3 if centre else 8)
        level=foot if centre else foot-6
        l,r=x-width,x+width-1
        brickwork(p,(l+2,eave,r-2,level),"#e4c6a2" if old else "#f4e0b7")
        hip(p,l,eave-38,r,eave,colors)
        gable(p,x,eave,width-3,colors,height=21 if centre else 17)
        for a in [l+3,r-7]:
            d.rectangle((a,eave+4,a+4,level-1),fill=SILL,outline=POST)
            d.line((a+1,eave+5,a+1,level-2),fill=IVORY)
        if not centre:
            for a in (x-12,x+2):
                window(p,a,level-40,10,12)
                window(p,a,level-21,10,11,flowers=not old)
        else:
            for a in (x-13,x+2):window(p,a,level-49,11,11)
            portal(p,x,level,r=12 if ribbon else 10,h=26 if ribbon else 21,
                   style=roof,open_gate=ribbon)
    if ribbon:
        panel(d,cx,foot-46,16,roof)
        for i in (-1,1):
            d.polygon([(cx,foot-46),(cx+i*7,foot-37),(cx+i*4,foot-32)],
                      fill="#e06475",outline=POST)
        bloom(d,cx,foot-48)
        for y in range(foot,foot+15,3):
            d.rectangle((cx-16,y,cx+15,y+2),fill="#d49261",outline=POST)
            d.line((cx-10,y,cx+9,y),fill="#f2a466")
            d.line((cx-10,y+1,cx+9,y+1),fill="#aa4560",width=2)
        for x in (cx-18,cx+17):
            d.rectangle((x-2,foot-5,x+2,foot+15),fill=SILL,outline=POST)
            d.line((x-1,foot-4,x-1,foot+14),fill=IVORY)
            lamp(d,x,foot-4)
    if old:
        # The old house echoes the mansion's footprint. The blocked-up
        # windows, broken gutter and climbers stay clear of the active door.
        for x,y in [(11,84),(28,66),(139,83),(90,62),(151,65),(55,79)]:
            for s in (1,-1):
                for a,c in ((5,EDGE),(3,POST),(1,SILL)):
                    d.line((x-1,y-2*s,x+11,y+5*s),fill=c,width=a)
        for x,y,n in [(4,48,15),(20,38,4),(49,34,9),(69,51,10),(127,17,10),(158,43,18)]:
            for j in range(n):
                u=x+(j*13%9)
                v=y+j*3
                d.line((u,v,x+5,v-6),fill="#3d4d4a")
                d.ellipse((u-3,v-1,u+2,v+3),fill="#62804e",outline="#365650")
                d.point((u-1,v),fill="#adac6a")
        # Discolour woodwork without touching alpha, door or the field.
        for y in range(h):
            for x in range(w):
                r,g,b,a=p.getpixel((x,y))
                if a>=128:
                    p.putpixel((x,y),(r*63//100+7,g*71//100+4,b*71//100+22,a))
    return p


def apartments(name,w,h):
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    mall=name=="mall"
    colors=ROOFS["rose" if mall else "teal"]
    base=h-4
    brickwork(p,(4,36,w-5,base),"#e8d3ac")
    for x in (6,w-11):
        d.rectangle((x,36,x+4,base),fill=colors[1],outline=EDGE)
        d.line((x+1,39,x+1,base-2),fill=colors[4])
    for j in range(1,5 if mall else 4):
        y=base-24-j*21
        d.rectangle((3,y,w-4,y+3),fill=colors[2],outline=colors[0])
        d.line((4,y+1,w-5,y+1),fill=colors[4])
        for x in (15,34,53):
            if mall:
                glass(d,x-1,y+6,14,12,lit=(x+3*j)%5==0)
            else:
                window(p,x,y+7,12,10,flowers=(j+x)%3==1)
    hip(p,0,5,w-1,base-(108 if mall else 87),colors,metal=mall)
    if mall:
        panel(d,40,23,19,"rose")
        for x in (31,40,49):
            d.rectangle((x-3,21,x+3,27),fill=GOLD if x==40 else IVORY)
            d.arc((x-2,17,x+2,24),180,360,fill=GOLD)
        for x in (14,54):glass(d,x,base-18,12,12)
        portal(p,40,148,r=12,h=18,style="rose",open_gate=False,cover=False)
        cloth(d,40,base-28,35,"rose")
    else:
        gable(p,40,base-87,22,colors)
        portal(p,40,132,r=10,h=21,style="teal",open_gate=False)
        for x in (13,55):window(p,x,114,12,11)
    return p


def landmark(name,w,h):
    if name in ("tearoom","florist","cycle","slots","market","depot"):return shops(name,w,h)
    if name in ("manor","overgrown","ribbon"):return estate(name,w,h)
    if name in ("mall","condo"):return apartments(name,w,h)
    if name=="elders":return house("ranch",w,h,60,125,"rye")
    from .spires import shape
    return shape(name,w,h)
