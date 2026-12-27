"""Stair cores, treatment stations, the communications lounges and the
two adjacent tills of Sinnoh. Entrances keep their native x/y and facing.
"""
from PIL import Image,ImageDraw

from .interiors import hall,aisle,indoor,layout,box_pc,light,open_book
from .habitation import INK,PALE,GOLD,DARK,trim_room,doormat,sofa,carpet,leaf,console,clock,casement
from .centers import monitor,reception
from .tiles import speckle,surface
from .habitation import table


TOWNS="""canalave_city celestic_town eterna_city fight_area floaroma_town hearthome_city
         jubilife_city oreburgh_city pastoria_city pokemon_league_north pokemon_league_south
         resort_area sandgem_town snowpoint_city solaceon_town sunyshore_city survival_area veilstone_city""".split()
CENTERS=" ".join(t+"_pokecenter_"+floor for t in TOWNS for floor in ("1f","2f","b1f"))
STORES=" ".join(t+"_mart" for t in TOWNS if t not in ("celestic_town","pokemon_league_north",
                 "pokemon_league_south","resort_area","veilstone_city"))
RED=("#ffeab9","#873f42","#d95346","#ffad71","promenade")
BLUE=("#def3f1","#3f526b","#487fa6","#85c9dd","quay")
MINT=("#e5edd1","#3e6264","#448b82","#acd9ba","frost")
OCHRE=("#fae8be","#6a4c4d","#bb8247","#f9d182","promenade")


def desk_layout(key,doc):
    city,floor=key[7:].split("_pokecenter_")
    if floor=="1f" and city=="pokemon_league_north":
        league_layout(doc)
        return
    if floor=="1f":
        # An unoccupied chair and the entire front strip of each
        # escalator are outside the daily trainer's standing area.
        # Keep the two pre-badge guards on the only approach to B1.
        places={"resort_area":{"RESORT_AREA_DAILY_TRAINER_1":(6,6)},
                "jubilife_city":{"JUBILIFE_TEALA":(13,10)},
                "sandgem_town":{"SANDGEM_TEALA":(13,10)},
                "oreburgh_city":{"OREBURGH_GENTLEMAN":(12,11)}}
        box_pc(doc,12,3)
        layout(doc,[(1,4,15,12)],
               [(1,4,4,4),(13,4,15,4),(1,9,1,12),(2,9),(2,11),(2,12),
                (3,12,5,12),(11,12,13,12),(14,9),(14,11),(14,12),(15,9,15,12),
                (6,4,7,4),(5,4)],
               [(5,5,11,5)],move=places.get(city))
    elif floor=="2f":
        box_pc(doc,1,5)
        layout(doc,[(1,4,15,12),(2,3,14,3)]+([(8,2)] if city=="sandgem_town" else []),
               [(1,4),(1,5),(1,9,1,12),(2,9),(2,11),(2,12),(5,12,13,12),
                (15,4),(14,4),(15,9,15,12),(14,9,14,12)],
               [(2,5,4,5),(6,5,14,5)])
    else:
        box_pc(doc,15,5)
        layout(doc,[(1,4,15,12),(2,3,14,3)],
               [(1,4),(15,4),(15,5),(15,9,15,12),(14,9),(14,11),(14,12),
                (4,12,12,12),(1,8,2,12),(1,5)],
               [(2,5,5,5),(7,5,14,5)])


@hall(CENTERS,survey=desk_layout)
def health(p):
    town,floor=p.id[7:].split("_pokecenter_")
    if floor=="1f" and town=="pokemon_league_north":return summit(p)
    indoor(p,box=(0,26,272,220))
    p.data["sinnoh_center"]=floor
    if floor=="1f":
        aisle(p,[(8,12),(8,6),(8,9),(3,10),(13,10),(12,4)],
                [(8,7),(2,8),(4,10),(10,11),(13,9)])
    elif floor=="2f":
        aisle(p,[(3,10),(1,6),(3,6),(7,6),(12,6),(12,11),(6,10),(3,10)])
    else:
        aisle(p,[(13,10),(15,6),(12,6),(8,6),(4,6),(3,10),(10,11),(13,10)])
    p.depth.append(lambda pic:ward(p,pic,town,floor))


def league_layout(doc):
    box_pc(doc,8,1)
    layout(doc,[(1,3,20,11),(11,2),(1,1,7,1),(14,1,20,1),
                (8,2),(1,2),(20,2),(3,12,5,15),(2,12),(6,14)],
           [(1,7,5,7),(1,11,2,11),(9,3),(13,3),(9,9),(13,9),(16,9,19,10)],
           [(2,2,7,2),(14,2,19,2)],spawn=(10,11))


def summit(p):
    indoor(p,box=(1,0,351,266))
    p.data["sinnoh_center"]="league"
    aisle(p,[(10,11),(4,3),(8,2),(10,4),(12,4),(16,3),(17,3),(19,7)],
            [(10,10),(3,12),(5,14),(3,14)])
    p.depth.append(lambda pic:concourse(p,pic))


def shops(key,doc):
    layout(doc,[(1,4,10,11),(6,3,9,3),(4,3,5,3)],[(7,5,8,6),(7,9,8,10),(1,11),(10,11),(1,5)],
           [(1,6,4,6),(4,5)])


@hall(STORES,survey=shops)
def mart(p):
    indoor(p,box=(0,11,192,204))
    p.data["sinnoh_mart"]=True
    aisle(p,[(3,11),(3,7),(2,7),(5,7),(5,4),(9,4),(10,8),(9,11),(5,10)])
    p.depth.append(lambda pic:goods(p,pic))



def bank(d,left,right,y,theme,*,screens=(),slim=False):
    paper,edge,face,top,_=theme
    a=left*16;z=(right+1)*16-1;t=y*16
    d.rounded_rectangle((a,t-1,z,t+15),2,fill=edge,outline=INK)
    d.rectangle((a+2,t+7,z-2,t+13),fill=face)
    for p in range(a+2,z-3,16):
        d.line((p,t+11,p+10,t+11),fill=top,width=2)
        d.line((p+12,t+8,p+12,t+12),fill=edge)
    d.rounded_rectangle((a,t-2,z,t+7),2,fill=paper,outline=INK)
    d.line((a+3,t,z-3,t),fill="#fffedf",width=2)
    for x in screens:
        u=16*x+7
        d.rectangle((u-7,t-7,u+6,t+1),fill="#728497",outline=INK)
        d.rectangle((u-5,t-5,u+4,t-2),fill="#7cc4c0")
        d.line((u-4,t-3,u+1,t-3),fill=PALE)
        d.rectangle((u-6,t+2,u+4,t+3),fill="#627784")
        d.point((u+5,t),fill=GOLD)


def threshold(d,x,y,right,up,theme):
    """Escalator exit lies at the base. Both rails stand in the wall,
    outside the arrival cell. An inset chevron indicates the entry side.
    """
    side=1 if right else -1
    u=x*16+8;v=y*16+8
    a=u+(7 if right else -29)
    b=v-23 if up else v-9
    if y==10:
        # The guardrail runs along the edge of the stairwell, leaving
        # only its actual landing exposed to the public floor.
        l,r=(224,255) if right else (16,47)
        d.rectangle((l,v-24,r,v+23),fill="#7f7477",outline=INK)
        for t in (v-24,v+17):
            d.rectangle((l,t,r,t+6),fill=theme[1],outline=INK)
            d.line((l+1,t+1,r-1,t+1),fill=theme[3])
            for z in range(l+3,r,8):d.line((z,t+2,z,t+5),fill=theme[2])
    d.rectangle((a,b,a+22,b+26),fill=INK,outline=INK)
    for i in range(7):
        yy=v-9+(-2 if up else 2)*i
        xx=u+side*(8+3*i)
        l=xx if right else xx-2
        d.rectangle((l,yy,l+2,yy+16),fill="#9a9fa6")
        d.line((l+2,yy,l+2,yy+15),fill="#5f606c")
        d.line((l,yy+1,l,yy+13),fill="#ebe1c4")
    for dy in (-9,7):
        rise=-13 if up else 13
        line=(u+7*side,v+dy,u+28*side,v+dy+rise)
        d.line(line,fill=INK,width=5)
        d.line(line,fill=theme[1],width=3)
        d.line(line,fill=theme[3])
    d.rectangle((u-8,v-8,u+7,v+7),fill=theme[2],outline=theme[1])
    for a in (-4,1):
        d.line((u+a*side,v-4,u+(a+3)*side,v,u+a*side,v+4),fill=PALE,width=2)


def medical(d,u,v,size,paint):
    d.ellipse((u-size,v-size,u+size,v+size),fill=paint[0],outline=paint[1],width=2)
    d.pieslice((u-size+2,v-size+2,u+size-2,v+size-2),180,360,fill=paint[2])
    d.line((u-size+1,v,u+size-1,v),fill=paint[1],width=2)
    r=max(2,size//3)
    d.ellipse((u-r,v-r,u+r,v+r),fill=paint[0],outline=paint[1],width=2)


def village(d,x,y,w,town):
    """A small view of the landscape behind the local waiting seats."""
    u=x*16;t=y*16+5;r=(x+w)*16-1
    d.rectangle((u,t,r,t+17),fill="#84634e",outline=INK)
    d.rectangle((u+1,t+1,r-1,t+15),fill="#8dd4dc",outline="#f0d997")
    d.line((u+2,t+3,r-2,t+3),fill="#c9eae4",width=2)
    if town in ("oreburgh_city","snowpoint_city","survival_area","celestic_town"):
        for j in range(u+2,r-3,8):
            peak=4+speckle(j,t)%4
            white=town=="snowpoint_city"
            d.polygon([(j,t+12),(j+5,t+peak),(min(r-2,j+9),t+12)],fill="#628293")
            d.line((j+3,t+peak+2,j+5,t+peak),fill=PALE if white else "#b5c9ba")
        d.rectangle((u+2,t+12,r-2,t+14),fill="#e5f3e3" if white else "#7d8e63")
    elif town in ("jubilife_city","hearthome_city","veilstone_city","sunyshore_city"):
        for j in range(u+2,r-4,5):
            top=t+5+speckle(j,t)%5
            d.rectangle((j,top,min(r-2,j+4),t+14),fill="#7189a4",outline="#506380")
            d.line((j+1,top+1,j+3,top+1),fill="#dfddc0")
            d.point((j+2,top+3),fill=GOLD)
    elif town in ("canalave_city","resort_area","fight_area","sandgem_town","pokemon_league_south"):
        d.rectangle((u+2,t+10,r-2,t+14),fill="#5496b3")
        for j in range(u+4,r-5,7):d.line((j,t+12,j+2,t+12),fill="#baf4e6")
        d.polygon([(u+7,t+8),(u+11,t+4),(u+11,t+8)],fill="#fff7df")
        d.line((u+7,t+10,u+13,t+10),fill="#864d42")
    else:
        for j in range(u+2,r-3,5):
            d.ellipse((j,t+6+speckle(j,t)%5,min(r-2,j+6),t+14),fill="#6d9e68",outline="#47816b")
            d.point((j+2,t+11),fill=GOLD if j%3 else "#fd8e8c")


def shelf(d,x,y,w,seed):
    u=x*16;t=y*16;z=(x+w)*16-1
    d.rectangle((u,t-6,z,t+15),fill="#495877",outline=INK)
    d.rectangle((u+1,t-5,z-2,t+12),fill="#879fac",outline="#c0d9d7")
    for j in range(2):
        a=t-4+j*8
        d.line((u+2,a+6,z-3,a+6),fill="#d8e7d4",width=2)
        for i in range(u+3,z-5,5):
            c=("#f26e57","#6cc0ab","#f6cf64","#729fe7","#bc91bb")[speckle(i,j,seed)%5]
            d.rectangle((i,a+1,i+3,a+5),fill=c,outline="#46596a")
            d.line((i+1,a,i+2,a),fill=PALE)
            d.line((i+1,a+2,i+2,a+2),fill=PALE)


def ward(p,pic,town,floor):
    first=floor=="1f";upper=floor=="2f"
    theme=RED if first else OCHRE if upper else BLUE
    d=trim_room(pic,1,4,15,12,theme,windows=())
    if first:
        # No reception emblem in the middle of the walking floor.
        # Its flags, treatment console and counter share one frontage.
        carpet(d,(7,6,9,11),RED)
        d.rectangle((5*16,60,7*16+15,83),fill="#98514f",outline=INK)
        d.rectangle((5*16+1,61,7*16+14,80),fill="#e3876b")
        for x in (5,):
            d.rectangle((x*16+2,53,x*16+12,78),fill="#f6ac68",outline="#733947")
            for y in [56,62,68]:d.line((x*16+4,y,x*16+10,y),fill=PALE)
        d.rectangle((16,58,79,79),fill="#c1845d",outline="#67474a")
        d.line((18,60,77,60),fill="#ffca7a",width=2)
        open_book(d,57,64)
        light(d,70,70)
        village(d,1,2,3,town)
        clock(d,74,46)
        casement(d,210,37,38,theme)
        sofa(d,13,4,3,BLUE)
        leaf(d,1,4)
        bank(d,5,11,5,RED)
        reception(d,8,4)
        monitor(d,12,3)
        sofa(d,3,12,3,MINT)
        sofa(d,11,12,3,MINT)
        threshold(d,2,10,False,True,RED)
        threshold(d,14,10,True,False,BLUE)
        doormat(d,8,12,1,theme)
        leaf(d,2,12);leaf(d,14,12)
    else:
        xs=(3,7,12) if upper else (4,8,12)
        for i,x in enumerate(xs):
            u=x*16+8
            d.rectangle((u-19,36,u+19,56),fill=theme[1],outline=INK)
            d.rectangle((u-17,38,u+17,54),fill=("#55989b","#546ea2","#af6456")[i],outline=theme[3])
            for a in (-1,1):
                d.line((u+12*a,44,u+12*a,49),fill=PALE)
                d.point((u+14*a,47),fill=GOLD)
            if i==0:
                for dy in range(0,7,3):d.line((u-6+dy,43+dy,u+6-dy,43+dy),fill="#fffac8")
                d.point((u,51),fill=PALE)
            if i==1:medical(d,u,46,6,RED)
            if i==2:
                d.rectangle((u-7,42,u+7,50),fill=PALE,outline=INK)
                d.rectangle((u-5,44,u-2,48),fill=theme[2])
                d.line((u,45,u+4,45),fill=INK)
                d.line((u,47,u+2,47),fill=INK)
            carpet(d,(x-1,6,x+1,7),theme)
        if upper:
            if town=="sandgem_town":
                # The legacy Union Room has a single return here.
                d.rectangle((127,32,145,64),fill=INK,outline=theme[1])
                d.rectangle((129,35,143,63),fill="#9b8264",outline=theme[3])
                for v in (41,48,55):d.line((130,v,142,v),fill=PALE)
            bank(d,2,4,5,theme,screens=(4,))
            bank(d,6,14,5,theme,screens=(9,13))
            monitor(d,1,5)
            sofa(d,6,12,3,MINT);sofa(d,10,12,3,MINT)
            for x in (5,9,13):leaf(d,x,12)
            console(d,14,10,2,"tv")
            sofa(d,14,12,2,BLUE)
            threshold(d,2,10,False,False,RED)
            leaf(d,2,12)
            table(d,14,11,15,11,1)
        else:
            bank(d,2,5,5,theme,screens=(3,))
            bank(d,7,14,5,theme,screens=(10,13))
            monitor(d,15,5)
            sofa(d,5,12,3,BLUE);sofa(d,9,12,3,BLUE)
            for x in (4,8,12):leaf(d,x,12)
            console(d,1,9,2,"tank")
            table(d,1,11,2,11,0)
            sofa(d,1,12,2,MINT)
            threshold(d,14,10,True,True,BLUE)
            leaf(d,14,12)
            leaf(d,1,5)



def goods(p,pic):
    town=p.id[7:-5]
    d=trim_room(pic,1,3,10,11,BLUE,windows=())
    # Storefront cutaway. See the two clerks and the stock aisle in a
    # single camera frame. The right end of each shelf is a bypass.
    village(d,6,1,3,town)
    d.rectangle((16,44,63,66),fill="#4d6991",outline=INK)
    d.line((18,46,61,46),fill="#8fbcd7",width=2)
    shelf(d,1,3,3,p.salt)
    d.rectangle((64,80,79,98),fill="#537b9e",outline=INK)
    for j in (81,):d.rectangle((66,j,77,j+13),fill="#a5cecd",outline=BLUE[1])
    leaf(d,1,5)
    bank(d,1,4,6,BLUE,screens=(1,4))
    for y in (5,9):
        d.rectangle((112,y*16,143,y*16+29),fill=BLUE[1])
        shelf(d,7,y,2,p.salt+y)
        shelf(d,7,y+1,2,p.salt+y+1)
    carpet(d,(2,7,4,10),BLUE)
    clock(d,158,31)
    leaf(d,1,11);leaf(d,10,11)
    doormat(d,3,11,1,BLUE)


def concourse(p,pic):
    d=trim_room(pic,1,2,20,11,RED)
    # Gate at the very top of the native matrix. There is no extra
    # row above either counter to use for scenery.
    d.rectangle((15,0,336,26),fill="#67455b",outline=INK)
    for x in range(17,333,10):
        d.rectangle((x,0,x+6,22),fill="#8d5a5c")
        d.line((x+1,0,x+1,21),fill="#bd8664")
    d.line((16,20,335,20),fill=GOLD,width=2)
    d.rectangle((160,0,207,47),fill="#352942",outline=INK)
    d.rectangle((161,1,206,45),outline=GOLD,width=2)
    for x in (166,194):d.line((x,6,x,39),fill="#8e6b65",width=3)
    for i in range(4):
        d.rectangle((168,22+i*6,199,26+i*6),fill=("#d3bb8f","#b89979")[i%2],outline="#785a57")
    for x in (9,13):
        d.rectangle((16*x,0,16*x+15,61),fill="#835761",outline=INK)
        d.rectangle((16*x+4,2,16*x+11,54),fill="#ffc557",outline="#d48048")
        for i in range(4):d.ellipse((16*x+4,6+12*i,16*x+11,13+12*i),fill=PALE,outline=INK)
        leaf(d,x,9)
    bank(d,2,7,2,RED,screens=(2,6))
    medical(d,72,10,10,RED)
    monitor(d,8,1)
    bank(d,14,19,2,BLUE,screens=(15,19))
    shelf(d,15,0,4,0)
    carpet(d,(10,3,12,10),RED)
    doormat(d,11,11,1,RED)
    for x in (16,18):
        sofa(d,x,9,2,OCHRE)
        sofa(d,x,10,2,OCHRE)
    sofa(d,2,7,3,MINT)
    leaf(d,1,7);leaf(d,5,7)
    # Continue the hall's paving downstairs. The left recess receives
    # the upper flight and the right one sits two tiles farther south.
    d.rectangle((20,193,109,264),fill=DARK)
    d.rectangle((36,192,107,262),fill=RED[1],outline=INK,width=2)
    for y in range(12,16):
        for x in range(3,6):pic.paste(surface(RED[4],speckle(x,y,42)%8),(16*x,16*y))
    for x in (38,96):
        y=208 if x==38 else 192
        d.rectangle((x,y,x+9,256),fill="#8d5a5c",outline=INK)
        d.line((x+4,y+1,x+4,254),fill=GOLD,width=2)
        for v in range(y,256,16):
            d.rectangle((x-1,v,x+10,v+5),fill="#c1876a",outline=INK)
            d.line((x+1,v+1,x+8,v+1),fill=PALE)
    d.line((40,257,103,257),fill=GOLD,width=2)
    d.rectangle((16,176,47,191),fill=RED[1],outline=INK)
    d.line((18,178,45,178),fill=GOLD)
    d.rectangle((31,190,47,211),fill=INK)
    d.rectangle((96,220,120,243),fill=INK)
    # End caps and the enclosed pit below both flights. The stair must
    # continue into a visible landing instead of ending in the void.
    for a,b,scheme in ((5,161,RED),(110,218,BLUE)):
        d.rounded_rectangle((a,b,a+28,b+44),3,fill="#493d50",outline=INK,width=2)
        d.line((a+2,b+3,a+25,b+3),fill=scheme[1],width=3)
        for j in range(2,25,5):
            d.line((a+j,b+6,a+j,b+40),fill="#716076",width=2)
        d.rectangle((a,b+39,a+28,b+43),fill=scheme[1],outline=INK)
        d.line((a+2,b+40,a+26,b+40),fill=GOLD)
        x=a+2 if a<36 else a+22
        d.rectangle((x,b+5,x+4,b+37),fill=scheme[2],outline=INK)
        d.line((x+2,b+8,x+2,b+34),fill=PALE)
    threshold(d,2,12,False,True,RED)
    threshold(d,6,14,True,False,BLUE)
    for x in (10,13,16,19):
        d.line((16*x,188,16*x+10,188),fill=GOLD)
