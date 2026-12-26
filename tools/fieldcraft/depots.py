"""Measured public frontages in the two Unova periods.

The centres of the DS models include roof margins, rear wings and stair
aprons. Place the public entrance on the movement trigger instead. Keep
the full width of every native alley, without changing destination IDs.
"""
from math import sin,cos,pi,sqrt
from PIL import Image,ImageDraw
from .tiles import ROOT,sprite,surface,speckle
from .bungalows import (ROOFS,EDGE,POST,IVORY,SILL,GOLD,window,hip,gable,
                        brickwork,chimney)
from .civic import portal,glass,sliding
from .frontage import lamp

TARGET=ROOT/"assets/unova/elevations"
BASE="res://assets/unova/elevations/"
LOTS={
    "6":[("819bea99",20,9,"river_cabin")],
    "opelucid":[("c6081c79",21,16,"twin_peaks")],
    "mistralton":[("29a3135f",14,12,"hangar"),("775ed94a",28,39,"terminal"),
                  ("6f6500b3",40,39,"aviator"),("6f6500b3",54,51,"school"),
                  ("08f78139",44,48,"care")],
    "nimbasa":[("",9,17,"tennis"),("6e6ea4db",27,17,"stadium"),("5ac0bf41",49,17,"theatre"),
               ("ebe2601f",38,42,"subway"),("08f78139",22,51,"care")],
    "icirrus":[("08f78139",24,35,"marsh")],
    "b2_lentimas":[("08f78139",26,16,"mesa")],
    "driftveil":[("0e46788d",52,16,"headframe")],
    "bw_driftveil":[("d62a84ee",13,27,"port_office"),("08f78139",27,28,"care"),
                    ("819bea99",27,36,"inn"),("d62a84ee",34,36,"merchant"),
                    ("d62a84ee",27,45,"tutor"),("819bea99",35,45,"dock_house")],
    "b2_driftveil":[("08f78139",28,28,"care"),
                    ("2ecaae15",41,29,"exchange"),("2ecaae15",11,53,"lodge")],
}


def cornice(d,l,r,y,k):
    ink,low,mid,light,hi=k
    d.rectangle((l,y,r,y+5),fill=mid,outline=ink)
    d.line((l+1,y+1,r-1,y+1),fill=hi)
    d.line((l+1,y+4,r-1,y+4),fill=low)
    for a in range(l+5,r-3,9):
        d.line((a,y+2,a,y+4),fill=ink)
        d.line((a+1,y+2,a+1,y+3),fill=light)


def column(d,x,y,b,k,w=7):
    ink,low,mid,light,hi=k
    d.rectangle((x-w//2,y,x+w//2,b),fill=mid,outline=ink)
    d.line((x-w//2+1,y,x-w//2+1,b-2),fill=hi)
    d.line((x+w//2-1,y,x+w//2-1,b-2),fill=low)
    for t in (y-2,b-5):cornice(d,x-w//2-2,x+w//2+2,t,k)


def clock(d,x,y,r,k):
    for m,c in [(r,k[0]),(r-1,k[3]),(r-3,k[1]),(r-4,IVORY)]:
        d.ellipse((x-m,y-m,x+m,y+m),fill=c)
    for j in range(12):
        u,v=sin(pi*j/6),cos(pi*j/6)
        d.line((x+round((r-5)*u),y+round((r-5)*v),
                x+round((r-6)*u),y+round((r-6)*v)),fill=k[0])
    d.line((x-r//3,y-r//5,x,y,x+r//3,y-r//2),fill=EDGE,width=2)
    d.point((x,y),fill=GOLD)


def centre(style):
    w,h={"marsh":(80,104),"mesa":(104,114),"care":(108,108)}[style]
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    x=w//2
    k=("#68354a","#9f3844","#d54d40","#f47547","#ffc079")
    facade=ROOFS["blue"] if style!="mesa" else ROOFS["teal"]
    # Projecting front clinic, set-back side windows and curved cornice.
    brickwork(p,(2,34,w-3,h-17),"#f0d8ad")
    if style!="marsh":
        for a in (5,w-18):glass(d,a,h-40,13,15)
    d.rounded_rectangle((x-39,31,x+38,h-1),radius=6,fill="#fff0ce",outline=EDGE)
    cornice(d,x-38,x+37,h-8,facade)
    hip(p,0,5,w-1,40,k,metal=True)
    cornice(d,1,w-2,41,k)
    for a in range(5,w-7,13):glass(d,a,47,min(12,w-4-a),11)
    cornice(d,3,w-4,58,facade)
    for a in (x-32,x+19):
        glass(d,a,h-33,13,18)
        d.line((a,h-23,a+12,h-23),fill=facade[0])
        d.line((a+2,h-36,a+10,h-36),fill=k[3],width=2)
    portal(p,x,h-1,r=11,h=23,style="blue",open_gate=False,door=True,cover=False)
    # A heart above the entrance matches the small-town service halls.
    hip(p,x-25,53,x+24,h-27,k,metal=True)
    d.rounded_rectangle((x-15,39,x+14,64),radius=10,fill=k[2],outline=k[0])
    d.ellipse((x-12,40,x+11,63),fill=IVORY,outline=k[0])
    for i in (-4,3):
        d.ellipse((x+i-4,46,x+i+3,54),fill=k[2])
    d.polygon([(x-8,51),(x+6,51),(x,59)],fill=k[2])
    d.line((x-6,49,x-4,48),fill=k[4])
    for offset in (1,-1):
        a=x+offset*(w//4)
        d.rectangle((a-6,9,a+6,20),fill=facade[0],outline=k[0])
        glass(d,a-5,10,11,9)
        d.line((a-6,8,a+6,8),fill=k[4],width=2)
    return p


HOMES={
    "river_cabin":(80,76,40,"rye",True),"inn":(80,88,40,"rust",True),
    "merchant":(100,94,48,"rust",False),"tutor":(98,90,41,"aqua",True),
    "dock_house":(80,78,40,"rye",False),"port_office":(98,104,46,"slate",False),
    "aviator":(64,105,40,"rose",False),"school":(82,104,40,"rust",True)}


def home(style):
    w,h,x,roof,flowers=HOMES[style]
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS[roof]
    eave=h-54 if h>=87 else h-34
    brickwork(p,(3,eave-3,w-4,h-1),"#eccea1" if roof in ("rye","rust") else "#efdcb5")
    for u in (6,w-8):
        d.line((u,eave,u,h-5),fill=POST,width=3)
        d.line((u-1,eave,u-1,h-5),fill=IVORY)
    for sign in (-1,1):
        a=x+sign*24-5
        if 9<=a<w-18:window(p,a,h-24,11,13,flowers=flowers)
    if eave==h-54:
        cornice(d,2,w-3,h-32,k)
        count=max(2,w//24)
        for i in range(count):
            u=round(15+i*(w-30)/(count-1))
            window(p,u-5,h-47,10,12,shutter=style=="tutor",flowers=style=="inn")
    hip(p,0,7,w-1,eave-4,k,metal=style in ("port_office","aviator"))
    chimney(p,w-18 if style not in ("tutor","merchant") else 8,4)
    if style=="school":
        gable(p,x,eave-2,19,k,height=21)
        clock(d,x,eave-11,8,ROOFS["rye"])
    elif style in ("river_cabin","dock_house","tutor"):
        gable(p,x,eave-1,15,k,height=14)
    else:
        for i in range(13,w-11,22):
            d.rectangle((i-5,eave-16,i+5,eave-8),fill=k[0])
            glass(d,i-4,eave-15,9,7)
            d.line((i-6,eave-17,i+6,eave-17),fill=k[4],width=2)
    portal(p,x,h-1,r=8,h=19,style=roof,open_gate=False,door=True)
    if style not in ("port_office","school","merchant"):
        d.rectangle((x-7,h-19,x+6,h-3),fill="#75454a",outline=EDGE)
        for i in (-6,0):
            d.rectangle((x+i,h-18,x+i+5,h-5),fill=POST,outline="#bd7454")
            glass(d,x+i,h-17,6,7,lit=style in ("inn","aviator"))
            d.line((x+i+2,h-7,x+i+3,h-7),fill=SILL)
        d.point((x+2,h-8),fill=GOLD)
    if style=="port_office":
        for u in [x-29,x+28]:
            d.line((u-7,h-46,u+7,h-32),fill=SILL,width=3)
            d.line((u-5,h-45,u+6,h-34),fill=IVORY)
    if style=="tutor":
        d.ellipse((w-23,h-22,w-10,h-9),fill=IVORY,outline=POST)
        for n in (-2,2):
            d.polygon([(w-17,h-13),(w-16+n,h-19),(w-13+n,h-16)],fill="#638659")
    if style=="merchant":
        for i in range(-22,22,5):
            d.rectangle((x+i,h-28,x+i+4,h-21),fill=IVORY if i%2 else "#dc6856")
            d.line((x+i,h-20,x+i+4,h-20),fill=POST)
    return p


def exchange(lodge):
    w,h=96,132
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS["rye"]
    trim=ROOFS["teal" if not lodge else "slate"]
    # A deep facade with two recessed stair towers. Ground level remains
    # just five cells wide at the kerb on the late-period harbour road.
    brickwork(p,(2,34,w-3,h-17),"#ebdab8")
    for x in (4,68):
        for y in (50,77,99):glass(d,x,y,24,13)
        for y in (43,68,91,109):cornice(d,x-2,x+26,y,trim)
    hip(p,0,19,w-1,37,k,metal=True)
    for x in (9,86):column(d,x,44,113,k)
    brickwork(p,(21,25,74,h-1),"#ecd6ae")
    hip(p,17,7,78,29,trim,metal=True)
    for y in (34,56,78):
        for x in (27,50):glass(d,x,y,19,14,lit=lodge and y==56)
        cornice(d,22,73,y+14,k)
    for x in (24,71):column(d,x,33,128,k)
    if lodge:clock(d,48,18,13,k)
    else:
        d.polygon([(48,7),(61,19),(48,31),(35,19)],fill=GOLD,outline=EDGE)
        d.polygon([(48,12),(55,19),(48,26),(41,19)],fill=trim[1])
    portal(p,48,h-1,r=11,h=21,style="rye",open_gate=False,door=True)
    return p



def propeller(d,x,y,r):
    for i in range(3):
        a=2*pi*i/3
        def blade(t,u):
            return (round(x+t*sin(a)+u*cos(a)),round(y-t*cos(a)+u*sin(a)))
        d.polygon([blade(2,1),blade(r-5,3),blade(r,1),blade(r-1,-2),blade(6,-2),blade(3,-1)],
                  fill="#d8ede6",outline="#37475f")
        d.line((blade(r-3,-1),blade(r-3,1)),fill="#e66344",width=2)
        d.line((blade(r-6,-1),blade(4,-1)),fill="#90afbd")
    d.ellipse((x-4,y-4,x+4,y+4),fill="#db7642",outline=EDGE)
    d.line((x-2,y-1,x,y-3),fill=GOLD,width=2)


def terminal():
    w,h=112,139
    x=56
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS["aqua"];top=ROOFS["blue"]
    brickwork(p,(3,69,w-4,h-17),"#ebe4bf")
    for u in (7,75):glass(d,u,91,30,19)
    cornice(d,3,w-4,112,k)
    hip(p,0,46,w-1,83,top,metal=True)
    # The flat roof and observation deck project over the terminal wings.
    d.rectangle((38,32,73,109),fill="#c4c8b9",outline=EDGE)
    for a in (41,67):column(d,a,34,110,k,5)
    for y in (55,72,89):glass(d,46,y,20,11)
    for j,s in [(0,top[0]),(2,k[2]),(4,top[4])]:
        d.polygon([(20+j,25),(91-j,25),(82-j,50-j),(29+j,50-j)],fill=s,outline=EDGE)
    for a in range(28,88,10):glass(d,a,30,9,11)
    hip(p,21,17,90,25,top,metal=True)
    cornice(d,20,91,24,top)
    cornice(d,27,84,44,k)
    d.line((47,2,47,20),fill=EDGE,width=2)
    for i in range(5):
        d.polygon([(48+i*5,2+i),(53+i*5,3+i),(53+i*5,11),(48+i*5,11)],fill=IVORY if i%2 else "#da6245",outline="#9e5145")
    d.line((64,8,64,19),fill=EDGE,width=2)
    d.arc((56,2,73,13),15,167,fill=IVORY,width=4)
    brickwork(p,(33,101,78,h-1),"#e6dabd")
    hip(p,29,89,82,107,top,metal=True)
    portal(p,x,h-1,r=12,h=22,style="blue",open_gate=False,door=True)
    d.ellipse((x-15,81,x+15,111),fill=top[1],outline=EDGE)
    d.ellipse((x-13,83,x+13,109),outline=top[4])
    propeller(d,x,96,12)
    for a in (6,104):lamp(d,a,93)
    return p


def hangar():
    """Ribbed barrel roof, large side shutters and one passenger door."""
    w,h=176,172
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS["blue"];a=ROOFS["aqua"]
    d.rectangle((3,50,172,169),fill="#8a9bad",outline=EDGE)
    for i in (10,111):
        d.rectangle((i,109,i+54,165),fill=a[1],outline=k[0])
        for j in range(4):
            u=i+j*13+2
            d.rectangle((u,114,u+11,163),fill=k[2],outline=k[0])
            glass(d,u+1,126,10,12)
            d.line((u+3,141,u+3,159),fill=k[3])
    for u in (6,67,108,169):column(d,u,111,170,a)
    # One side of the arch catches the light, the right slopes into shade.
    for u in range(w):
        t=(u-88)/88
        c=round(43*(1-sqrt(max(0,1-t*t))))
        color="#4e72a6" if t<-.69 else "#7299c3" if t<-.17 else "#527db1" if t<.23 else "#456799" if t<.69 else "#395684"
        d.line((u,3+c,u,72+c),fill=color)
        d.line((u,72+c,u,124),fill=a[2])
        for j in (0,22,61):
            d.line((u,2+c+j,u,4+c+j),fill=k[0])
            d.line((u,5+c+j,u,6+c+j),fill=a[4])
        d.line((u,70+c,u,75+c),fill=a[0])
        d.line((u,72+c,u,73+c),fill=IVORY)
        if u%11 in (0,1):d.line((u,7+c,u,69+c),fill=k[0] if u%11==0 else k[4])
    for u in (16,129):
        for j in range(3):glass(d,u+j*10,105,9,13)
    cornice(d,4,171,121,k)
    cornice(d,4,171,164,a)
    d.rectangle((64,122,111,171),fill="#dad6bb",outline=EDGE)
    for u in (67,108):column(d,u,122,170,k)
    portal(p,88,h-1,r=13,h=24,style="slate",open_gate=False,door=True)
    d.ellipse((62,78,114,130),fill=k[0],outline=EDGE)
    d.ellipse((65,81,111,127),fill=a[1],outline=a[4],width=2)
    for side in (1,-1):
        for i in range(3):
            u=88+side*(24-i*3)
            v=93+i*8
            d.polygon([(u,v),(u+side*(31-6*i),v-4),(u+side*(25-6*i),v+3),(u,v+6)],
                      fill=GOLD if i==0 else IVORY,outline=POST)
    propeller(d,88,105,20)
    return p



def art(style):
    if style in ("care","marsh","mesa"):return centre(style)
    if style in HOMES:return home(style)
    if style in ("lodge","exchange"):return exchange(style=="lodge")
    return {"tennis":tennis,"headframe":headframe,"stadium":stadium,
            "twin_peaks":twin_peaks,"theatre":theatre,"subway":subway,
            "hangar":hangar,"terminal":terminal}[style]()


def file(style):
    return BASE+"walk_"+style+".png"


def create():
    from .bungalows import FOLDER
    flowerpot().save(FOLDER/"gate_pot.png",optimize=True)
    from .urban import block
    for style in ("site","pier","coffee","farm","lodge","winter","balcony"):
        narrow(style).save(FOLDER/("town_lane_"+style+".png"),optimize=True)
    compact_gate().save(FOLDER/"town_lane_gateway.png",optimize=True)
    block(80,149,"grey",shop=True,hotel=True).save(FOLDER/"town_lane_offices.png",optimize=True)
    for style in sorted(set(row[3]for rows in LOTS.values()for row in rows)):
        art(style).save(ROOT/file(style)[6:],optimize=True)
    for i in range(1,4):
        theatre(i).save(ROOT/file("theatre_"+str(i))[6:],optimize=True)
    for sport in (81,82,87):
        pic=tennis(sport) if sport==87 else stadium(sport)
        pic.save(ROOT/file("pitch_"+str(sport))[6:],optimize=True)


def fit(p):
    key=p.id.split("_",1)[1]
    lots=LOTS.get(key,[])+LOTS.get(p.id,[])
    if not lots:return
    views=[]
    for old,x,y,style in lots:
        path=file(style)
        if (x,y)not in p.ports:raise ValueError((p.id,style,"no door",x,y))
        im=sprite(path)
        dx=HOMES[style][2] if style in HOMES else im.width//2
        # The visible sill shares a row with the trigger. A person on
        # the stair is in front of the wall in either walking direction.
        for group in (p.art["p"],p.props):
            matches=[i for i,(n,a,b,*_) in enumerate(group)
                     if abs(a-x)<=1 and abs(b-y)<=3 and ((old and n.startswith(BASE+old)) or n==path)]
            if not old and not matches:
                group.append([path,x,y,[dx,im.height]])
                continue
            if len(matches)!=1:raise ValueError((p.id,"ambiguous entrance",style,matches))
            group[matches[0]]=[path,x,y,[dx,im.height]]
        views.append([x,y+2,max(6,im.width//16+2),9,max(15,min(75,im.height-83))])
    for x,y,*_ in views:
        y-=2
        if not p.dry[y+1,x] or not p.road[y+1,x]:continue
        for i,(u,v,kind) in enumerate(p.mats):
            if (x,y)==(u,v):p.mats[i]=(u,v+1,kind)
    if key=="mistralton":
        p.substrate=apron
        from .bungalows import uri
        for rows in p.props,p.additions:
            for i,(n,x,y,_) in enumerate(rows):
                if n=="planter_compact":
                    rows[i]=[uri("gate_pot"),x,y,[9,20]]
    if key=="nimbasa":
        p.depth.append(lambda pic:forecourt(p,pic))
        schedule(p)
        frames=[file("theatre" if i==0 else "theatre_"+str(i)) for i in range(4) for _ in range(2)]
        p.art.setdefault("prop_cycles",{})[frames[0]]=frames
    if views and key!="6":
        p.art["field_framing"]={"zoom":1.32 if key=="nimbasa" else 1.55 if key in ("opelucid","mistralton") else 1.65,
                                 "views":views}


def flowerpot():
    p=Image.new("RGBA",(18,20))
    d=ImageDraw.Draw(p)
    d.polygon([(1,8),(16,8),(14,18),(3,18)],fill="#ae594a",outline="#79454a")
    d.line((3,13,13,13),fill="#fbc582",width=2)
    d.line((5,14,5,16),fill="#f48155",width=2)
    d.rounded_rectangle((1,8,16,12),radius=1,fill="#e48d59",outline="#79454a")
    for x,y in ((3,6),(7,4),(11,4),(15,7),(8,8)):
        d.ellipse((x-3,y-3,x+2,y+2),fill="#42924e",outline="#296244")
        d.line((x-1,y-2,x-2,y),fill="#a2ce53")
    for x,y,col in ((4,6,"#ffe097"),(10,3,"#fff1be"),(13,7,"#ffe097"),(8,8,"#fff1be")):
        d.line((x-2,y,x+2,y),fill=col,width=2)
        d.line((x,y-2,x,y+2),fill=col,width=2)
        d.point((x,y),fill="#e57449")
    return p


def apron(p,im):
    # Two baked reflections occupied 34 *land* cells south of the airport.
    # Continue the old road at its actual width, without square discontinuities.
    import numpy as np
    from scipy import ndimage
    from .boulevard import color_codes,texture
    from .kalos import patch
    repair=patch(p,(46,50,50,54),(53,53,55,55))&p.dry
    def full(mask):
        return mask.repeat(16,axis=0).repeat(16,axis=1)
    ground=full(p.dry&~p.step)
    name,ox,oy=p.art["scene"]
    assert not ox and not oy
    codes=color_codes(sprite(name))
    clean=full(repair)
    yy,xx=np.ogrid[:im.height,:im.width]
    # The faint lateral strip in the grass is a shadow of a retired model.
    clean|=(yy>=38*16+7)&(yy<39*16+9)&(xx>=35*16+5)&(xx<37*16+8)
    clean|=(yy>=45*16)&(yy<47*16)&(xx>=47*16)&(xx<51*16+6)
    cut=np.isin(codes,[0x73cda4,0xa4c3c9,0x43a982,0x89d57c,0xb4ff83])
    brush=Image.new("L",im.size)
    d=ImageDraw.Draw(brush)
    for line in ([(42,50),(46,50),(48,52),(54,52),(54,51)],
                 [(49,52),(49,41)],[(44,50),(44,48)],[(28,39),(28,41)],
                 [(40,39),(40,41)],[(39,53),(39,55)]):
        d.line([(x*16+8,y*16+8) for x,y in line],255,width=3)
    radius=ndimage.distance_transform_edt(np.asarray(brush)==0)
    extent=15+np.minimum(abs((xx+yy)%9-4),abs((xx-yy)%9-4))
    through=ground&(clean|cut)&(radius<=extent)
    verge=through&(radius>=extent-1)&(xx>45*16)
    verge&=radius<18
    for k,mask in (("lawn",clean),("trail",through)):
        backdrop=texture(k,im.width,im.height,p.salt)
        im.paste(Image.fromarray(backdrop),(0,0),Image.fromarray(mask))
    # Use the local green and sand swatches at their shared edge.
    im.paste("#aba974",(0,0,im.width,im.height),Image.fromarray(verge))
    d=ImageDraw.Draw(im)
    for y,x in zip(*np.nonzero(repair)):
        x=int(x);y=int(y)
        v=speckle(x,y,p.salt)
        if (x,y)not in p.reserved and radius[16*y+8,16*x+8]>24 and v%3:
            u=x*16+4+v%7;b=y*16+6+v%4
            for i in (-2,2):
                d.line((u,b,u+i,b-3),fill="#368951",width=2)
                d.point((u+i,b-4),fill="#d4eb7c")
            if v%4==1:d.line((u+1,b-4,u+3,b-4),fill="#fff1c1")
    for x in range(11,18):
        for y in (13,14):im.paste(surface("pavers",speckle(x,y,p.salt)%8),(16*x,16*y))
    for x in (11,17):
        d.line((x*16+8,13*16+3,x*16+8,15*16-2),fill="#edd187",width=3)

    return im

BRASS=("#634336","#975c39","#cb8946","#eca94c","#ffe99e")
STONE=("#474d67","#6b7286","#989dac","#bfc0bd","#ebe1ca")


def facets(d,x,y,base,r,k,width=0):
    """Folded standing-seam cap with a sunlit panel on the west."""
    pts=(-r,-r*3//5,-r//5,r//4,r*2//3,r)
    for i,col in enumerate([k[2],k[3],k[2],k[1],k[0]]):
        a,b=pts[i:i+2]
        d.polygon([(x+round(width*a/r),y),(x+round(width*b/r),y),
                   (x+b,base),(x+a,base)],fill=col,outline=k[0])
        d.line((x+round(width*a/r)+1,y+2,x+a+1,base-1),fill=k[4 if i<3 else 2])
    for v in range(base-6,y+5,-10):
        w=round(width+(r-width)*(v-y)/(base-y))
        d.line((x-w,v,x+w,v),fill=k[0])
        d.line((x-w+1,v-1,x+w-1,v-1),fill=k[3])
    cornice(d,x-r,x+r,base,k)


def pulley(d,x,y,r,phase=0):
    for i in range(12):
        v=i*pi/6+phase
        c,s=cos(v),sin(v)
        for z,b in ((r-5,EDGE),(r-6,BRASS[2])):
            d.line((x,y,x+round(z*c),y+round(z*s)),fill=b,width=4 if b==EDGE else 2)
    for i,j in enumerate([EDGE,BRASS[3],BRASS[4],BRASS[2],BRASS[1],EDGE]):
        e=r-i
        d.ellipse((x-e,y-e,x+e,y+e),outline=j)
    d.ellipse((x-6,y-6,x+6,y+6),fill=BRASS[3],outline=EDGE)
    d.ellipse((x-3,y-3,x+3,y+3),fill=BRASS[1],outline=EDGE)
    d.point((x-1,y-2),fill=IVORY)


def headframe():
    p=Image.new("RGBA",(160,154))
    d=ImageDraw.Draw(p)
    k=BRASS
    s=ROOFS["slate"]
    a=ROOFS["aqua"]
    # Hoisting tower rises behind the entrance. Paired wheel cables,
    # side lanterns and shorter flanking bays leave the east alley open.
    for x in (46,114):
        d.polygon([(x-12,78),(x-5,6),(x+4,6),(x+12,78)],fill=s[1],outline=s[0])
        for y in range(12,64,10):
            r=4+y//14
            d.line((x-r,y+10,x+r,y,x-r,y,x+r,y+10),fill=s[3],width=2)
        cornice(d,x-8,x+8,6,k)
    for i in (12,29):
        cornice(d,42,118,i,s)
    for x in (0,1):
        d.line((80,5+x*3,21,38+x*3),fill=EDGE)
        d.line((80,5+x*3,139,38+x*3),fill=EDGE)
    pulley(d,80,30,28)
    brickwork(p,(5,79,154,135),"#efd8a1")
    hip(p,2,57,157,82,k,metal=True)
    for x in (5,113):
        glass(d,x+1,87,39,41)
        for i in (-1,1):
            a0,a1=(x+1,x+40) if i<0 else (x+40,x+1)
            d.line((a0,88,a1,126),fill=k[0],width=5)
            d.line((a0,88,a1,126),fill=k[3],width=3)
        cornice(d,x,x+41,128,k)
    for x in (21,138):
        column(d,x,78,134,k,11)
        d.rectangle((x-16,56,x+16,86),fill=k[2],outline=EDGE)
        for u in (-12,-3,6):glass(d,x+u,61,8,18)
        facets(d,x,23,55,20,a,2)
        cornice(d,x-16,x+16,81,k)
        d.ellipse((x-4,19,x+4,27),fill=GOLD,outline=k[0])
    brickwork(p,(46,77,113,153),"#ebc889")
    for x in (49,110):column(d,x,90,152,k,7)
    hip(p,37,51,122,87,k,metal=True)
    gable(p,80,94,38,k,wall="#d9b579",height=27)
    cornice(d,39,121,94,k)
    for x in (55,91):glass(d,x,102,15,11,lit=True)
    d.polygon([(80,68),(101,86),(80,109),(59,86)],fill=s[1],outline=k[0])
    d.polygon([(80,72),(96,86),(80,104),(64,86)],outline=GOLD,width=2)
    d.line((70,80,90,80,78,94,70,80),fill=IVORY,width=2)
    d.line((81,79,77,90),fill=a[3],width=3)
    portal(p,80,153,r=12,h=26,style="rye",open_gate=False,door=True)
    return p


def lancet(d,x,y,w,h,k,lit=False):
    y0=y+w
    d.polygon([(x-w-2,y0),(x,y-3),(x+w+2,y0),(x+w+2,y+h),(x-w-2,y+h)],
              fill=k[0],outline=k[4])
    d.polygon([(x-w,y0),(x,y),(x+w,y0)],fill="#f5c477" if lit else "#7ec0ca")
    glass(d,x-w,y0,w*2+1,h-w-1,lit)
    d.line((x,y+2,x,y+h-2),fill=k[0])
    d.line((x-w-2,y+h,x+w+2,y+h),fill=IVORY,width=2)


def twin_peaks():
    p=Image.new("RGBA",(160,212))
    d=ImageDraw.Draw(p)
    k=ROOFS["teal"]
    a=("#313552","#435775","#546c8a","#7c95b3","#b2cdd8")
    b=("#325360","#508188","#7fa3a4","#aacab8","#e2edd2")
    center=80
    # Two distinct ridge lines, passing from deep slate to patinated
    # copper. The taller middle tower marks the one playable entrance.
    brickwork(p,(10,89,149,182),"#e0cfa5")
    hip(p,1,57,158,100,a)
    d.rectangle((44,59,115,162),fill=STONE[2],outline=EDGE)
    for i,trim in enumerate([a,k]):
        x=56+i*47
        column(d,x,61,173,trim,12)
        lancet(d,x+15-i*31,79,7,36,trim,True)
    facets(d,80,6,60,39,k,7)
    d.line((80,0,80,13),fill=BRASS[0],width=3)
    d.ellipse((77,1,83,7),fill=GOLD,outline=BRASS[0])
    for i,trim in enumerate([b,a]):
        x=24+i*110
        d.rectangle((x-19,103,x+19,195),fill=trim[2],outline=EDGE)
        for v in range(107,189,6):
            d.line((x-17,v,x+18,v),fill=trim[1])
            for u in range(x-14+(v%4)*2,x+17,10):
                d.line((u,v+1,u,v+5),fill=trim[1])
        for u in (-16,16):column(d,x+u,99,194,trim,6)
        for v in (136,187):cornice(d,x-21,x+21,v,trim)
        lancet(d,x,106,7,26,trim)
        lancet(d,x,146,7,33,trim,True)
        facets(d,x,32,94,23,trim,3)
        d.line((x,26,x,35),fill=EDGE,width=3)
        d.ellipse((x-3,26,x+3,32),fill=GOLD,outline=EDGE)
        for u in (-14,14):
            d.polygon([(x+u-4,101),(x+u,87),(x+u+4,101)],fill=trim[3],outline=trim[0])
    d.rectangle((41,129,118,211),fill="#c6c6b6",outline=EDGE)
    for x,trim in ((47,b),(112,a)):
        column(d,x,139,209,trim,w=11)
        d.polygon([(x-8,157),(x,149),(x+8,157),(x,173)],fill=trim[2],outline=trim[0])
        d.line((x,152,x,168),fill=GOLD,width=2)
    for i in range(32):
        r=40-i
        y=146-i//4
        d.line((80-r,y,80,91+i,80+r,y),fill=k[(i//6)%4])
    for side,trim in ((-1,b),(1,a)):
        d.polygon([(80,88),(80+side*42,143),(80,148)],fill=trim[2],outline=trim[0])
        for u in range(2,12):
            d.line((80+side*(42-u),143,80,88+u),fill=trim[(u//2)%5],width=2)
        for u in (12,20,27):
            v=100+u
            d.polygon([(80+side*u,v+5),(80+side*(u+8),v-9),(80+side*(u+3),v+11)],
                      fill=BRASS[3],outline=BRASS[0])
    d.polygon([(80,106),(98,134),(80,155),(62,134)],fill=EDGE,outline=IVORY)
    d.polygon([(80,111),(93,133),(80,150),(67,133)],fill=k[3],outline=GOLD)
    d.polygon([(80,115),(88,132),(80,145),(72,132)],fill=k[0],outline=k[4])
    d.line((80,118,80,141),fill=GOLD,width=2)
    for u in range(8):
        r=26-u
        d.line((80-r,210,80-r,176,80,146+u,80+r,176,80+r,210),fill=STONE[(u//2+1)%5],width=2)
    d.polygon([(62,209),(62,176),(80,154),(98,176),(98,209)],fill="#344152",outline=EDGE)
    portal(p,80,211,r=11,h=30,style="teal",open_gate=False,door=True,cover=False)
    d.polygon([(80,158),(90,173),(70,173)],fill="#8bd5cf",outline="#487981")
    d.line((80,159,80,174),fill=EDGE)
    return p


VERDIGRIS=("#253f50","#26535c","#387976","#529c87","#91c5a7")


def vault(d,x,y,r,arc,h,k,glazed=True):
    """Segmented station roof with arched eaves and raised copper ribs."""
    for i in range(-r,r+1):
        u=x+i
        t=y+round(arc*(1-sqrt(max(0,1-(i/r)**2))))
        section=abs(i)*12//r
        c=k[3 if section<7 and i<0 else 2 if section<10 else 1]
        d.line((u,t,u,t+h),fill=c)
        for offset,paint in ((0,k[0]),(1,k[4]),(2,k[3]),(4,k[1]),(h-4,k[0]),(h-3,k[4]),
                             (h-2,k[3]),(h-1,k[1]),(h,k[0])):
            d.point((u,t+offset),fill=paint)
        if glazed and abs(i)<r*.84:
            for a,b in ((8,h//2-3),(h//2+1,h-9)):
                d.line((u,t+a,u,t+b),fill="#4a6a84" if i>0 else "#568698")
                d.point((u,t+a),fill=k[0])
                d.point((u,t+b),fill=k[4])
                for n in range(a+2,b):
                    if (n+i)%31 in (0,1,6,7,8):d.point((u,t+n),fill="#96c4cb")
    for j in range(-10,11):
        theta=j*pi/20
        u=x+round(r*sin(theta))
        t=y+round(arc*(1-cos(theta)))
        d.line((u,t+1,u,t+h-3),fill=k[0],width=3 if abs(j)<10 else 2)
        if abs(j)<9:d.line((u,t+1,u,t+h-3),fill=k[4 if j<=0 else 3])


def subway():
    p=Image.new("RGBA",(192,208))
    d=ImageDraw.Draw(p)
    k=VERDIGRIS
    s=STONE
    # Sunken glass arcade with a deep central clock porch. The station
    # stairs are on the map under the player, outside this building.
    brickwork(p,(6,64,185,190),"#e8cf9e")
    d.ellipse((3,46,188,147),fill=k[1],outline=k[0])
    for x in range(16,185,20):
        t=71+round((abs(x-95)/18)**2)
        glass(d,x-7,t,14,127-t)
    vault(d,96,4,94,53,66,k)
    for x in (5,139):
        brickwork(p,(x,125,x+48,186),"#e0bc90")
        for u in (x+13,x+34):
            lancet(d,u,134,8,41,k,True)
        for u in (x+2,x+47):column(d,u,122,187,k)
        cornice(d,x-1,x+48,180,k)
        hip(p,x-3,103,x+52,125,k,metal=True)
        cornice(d,x+2,x+46,128,BRASS)
    brickwork(p,(57,106,134,207),"#efe3bf")
    for x in (60,131):column(d,x,116,206,s,w=10)
    for x in (70,121):column(d,x,129,205,k)
    for u in (49,127):
        d.rectangle((u,86,u+16,134),fill=k[1],outline=EDGE)
        glass(d,u+3,94,11,20)
        cornice(d,u-2,u+18,117,k)
        facets(d,u+8,65,88,13,k)
    # A toothed dial above a fanlight, with the minute ticks large
    # enough to read when the camera pulls out in the square.
    for j in range(16):
        c,sn=cos(pi*j/8),sin(pi*j/8)
        for r,w,col in ((39,12,EDGE),(37,9,BRASS[3])):
            d.line((96+round(28*c),100+round(28*sn),96+round(r*c),100+round(r*sn)),fill=col,width=w)
    clock(d,96,100,35,BRASS)
    d.rounded_rectangle((76,139,116,172),radius=15,fill=k[2],outline=k[0])
    for j in range(7):
        d.line((96,162,96+round(17*cos(j*pi/6)),162-round(17*sin(j*pi/6))),fill=k[4],width=2)
    cornice(d,60,132,159,k)
    portal(p,96,207,r=15,h=28,style="teal",open_gate=False,door=True)
    for x in (65,126):lamp(d,x,177)
    return p


def pennant(d,x,y,k,left=False):
    s=-1 if left else 1
    d.line((x,y,x,y+32),fill=EDGE,width=3)
    d.line((x-1,y,x-1,y+30),fill=STONE[4])
    d.ellipse((x-2,y-2,x+2,y+2),fill=GOLD,outline=POST)
    d.polygon([(x+s,y+2),(x+s*8,y+1),(x+s*22,y+6),(x+s*13,y+13),(x+s*8,y+11),(x+s,y+12)],
              fill=k[2],outline=k[0])
    d.line((x+s*2,y+4,x+s*8,y+3,x+s*17,y+6),fill=k[4])
    d.line((x+s*8,y+3,x+s*9,y+10),fill=k[4],width=2)


def floodlights(d,x,y,low):
    k=ROOFS["slate"]
    for i in range(y+15,low-5,10):
        d.line((x-5,i,x+5,i+10,x-5,i+10,x+5,i),fill=k[1],width=2)
    for a in (-6,6):
        d.line((x+a,y+18,x+a,low),fill=k[0],width=3)
        d.line((x+a,y+18,x+a,low),fill=k[3])
    d.rounded_rectangle((x-18,y,x+18,y+20),radius=3,fill=k[1],outline=EDGE)
    for i in range(5):
        for j in range(2):
            u=x-16+i*7;v=y+3+j*8
            d.ellipse((u,v,u+4,v+5),fill="#fff6c7",outline="#e1c478")
            d.line((u+1,v+1,u+3,v+1),fill=IVORY)


def ball(d,x,y,r):
    k=("#383747","#504b5c","#837781","#c1bcc1","#fff4e0")
    d.ellipse((x-r,y-r,x+r,y+r),fill=k[3],outline=k[0],width=2)
    d.ellipse((x-r+2,y-r+2,x+r-6,y+r-7),fill=k[4])
    for j in range(6):
        c,s=cos((j-.5)*pi*.4),sin((j-.5)*pi*.4)
        f=r*.74 if j else 0
        if j:
            d.line((x,y,x+round(c*f),y+round(s*f)),fill=k[1],width=2)
        d.polygon([(x+round(c*f+r*.32*cos((t-.5)*pi*.4)),
                    y+round(s*f+r*.32*sin((t-.5)*pi*.4))) for t in range(5)],fill=k[1],outline=k[0])


def stadium(sport=83):
    w,h=312,224
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS["blue"]
    s=STONE
    for x in (42,270):
        floodlights(d,x,9,81)
    for x in (86,120,192,226):
        pennant(d,x,4 if x in (120,192) else 12,ROOFS["rust" if x<150 else "teal"],left=x>150)
    # Perimeter seating, media box and the infield seen through the
    # opening in the centre of the canopy.
    for r,t,b,c in ((151,31,173,k[0]),(149,33,171,s[3]),(146,37,166,s[4]),
                    (130,47,160,k[1]),(125,50,154,k[4]),(122,53,151,k[0]),
                    (117,56,146,k[2]),(110,64,142,k[1]),(97,72,140,"#428260")):
        d.ellipse((156-r,t,156+r,b),fill=c)
    for i in range(-120,121):
        v=sqrt(1-(i/120)**2)
        x=156+i
        for row in range(4):
            y=102-round(v*(49-row*6))
            if i%6 in (0,1,5):continue
            d.line((x,y,x,y+3),fill=k[3 if row%2 else 4])
            d.point((x,y+3),fill=k[0])
    d.rounded_rectangle((104,82,208,131),radius=3,outline="#d7e6b1",width=2)
    d.line((156,82,156,124),fill="#d7e6b1",width=2)
    d.ellipse((144,96,168,112),outline="#d7e6b1",width=2)
    for x in (104,208):
        sgn=1 if x<156 else -1
        d.rectangle((min(x,x+13*sgn),94,max(x,x+13*sgn),115),outline="#d7e6b1")
        d.line((x,106,x,90,x+sgn*5,89,x+sgn*5,105),fill="#fff4ce",width=2)
        for y in range(92,105,4):d.line((x,y,x+sgn*4,y),fill="#afceb8")
    if sport!=83:
        d.rectangle((95,79,217,115),fill="#43825f")
        if sport==81:
            for u in range(111,211,11):
                d.line((u,82,u,110),fill="#d8eab1")
                d.line((u-3,87,u+3,87),fill="#d8eab1")
            d.line((103,95,103,79,209,79,209,95),fill=IVORY,width=2)
        else:
            d.polygon([(156,79),(194,98),(156,116),(118,98)],fill="#d5a46f",outline="#f3dfad",width=2)
            d.polygon([(156,86),(180,98),(156,110),(132,98)],fill="#608c56",outline=IVORY)
            for x,y in ((132,98),(156,86),(180,98),(156,110)):
                d.rectangle((x-2,y-1,x+2,y+1),fill=IVORY)
    for i in (-1,1):
        x=156+i*137
        d.polygon([(x-i*24,100),(x,57),(x+i*17,77),(x+i*11,152),(x-i*21,169)],
                  fill=k[2],outline=k[0])
        for j in range(5):
            d.line((x-i*(18-j*6),118,x+i*(j*5-5),67+j*5),fill=k[4],width=2)
    for i in range(-148,149):
        x=156+i
        down=round(49*sqrt(max(0,1-(i/148)**2)))
        y=91+down
        for pad,col in ((65,EDGE),(63,k[1]),(58,s[3]),(52,k[4]),(40,k[0]),(34,k[2])):
            d.line((x,y,x,y+pad),fill=col)
        for j,c in ((-9,k[0]),(-8,k[3]),(-5,k[4]),(1,s[1]),(5,s[4]),(14,k[0]),(20,s[3])):
            d.line((x,y+j,x,y+j+5),fill=c)
        d.point((x,y+22),fill=IVORY)
        d.point((x,y+62),fill=s[4])
    for i in range(-8,9):
        x=156+round(145*sin(i*pi/18))
        y=91+round(49*cos(i*pi/18))
        r=round(14*cos(i*pi/18))
        if r>6:
            glass(d,x+6,y+27,max(7,round(r*.97)),23,lit=(i%5==0))
        if abs(i)>=2:
            column(d,x,y+17,y+63,s,7 if r<9 else 11)
        d.line((x,y-7,x,y+12),fill=k[0],width=3)
        d.line((x-1,y-7,x-1,y+12),fill=k[3])
    for x in (64,248):
        d.rectangle((x-13,71,x+13,181),fill=s[3],outline=s[0])
        hip(p,x-16,65,x+16,91,k,metal=True)
        for y in (97,119,141):glass(d,x-8,y,17,16)
        cornice(d,x-15,x+15,161,k)
        d.rectangle((x-11,167,x+11,185),fill=s[2],outline=s[0])
        for u in (-6,0,6):d.line((x+u,169,x+u,183),fill=s[3],width=3)
    for x in (102,210):pennant(d,x,98,ROOFS["rust"],left=x>150)
    brickwork(p,(121,141,190,207),"#f0dec1")
    for x in (123,189):column(d,x,152,205,k,w=9)
    for x in (130,177):
        glass(d,x,164,6,30)
    hip(p,110,132,201,155,k,metal=True)
    cornice(d,109,202,156,s)
    brickwork(p,(133,179,178,223),"#e2cfaf")
    portal(p,156,223,r=13,h=26,style="blue",open_gate=False,door=True)
    vault(d,156,146,34,13,23,k,False)
    d.ellipse((126,111,186,170),fill=s[4],outline=k[0],width=3)
    if sport==83:ball(d,156,141,24)
    else:
        badge(p,156,141,sport,2)
    return p


def tennis(sport=86):
    p=Image.new("RGBA",(220,184))
    d=ImageDraw.Draw(p)
    k=ROOFS["blue"]
    a=ROOFS["aqua"]
    b=BRASS
    for x in (33,187):pennant(d,x,7,ROOFS["teal"],left=x>110)
    brickwork(p,(9,95,210,164),"#f3dfbb")
    for x in (6,158):
        glass(d,x,102,54,49)
        for u in range(x+9,x+54,10):
            d.line((u,103,u,151),fill=a[0],width=3)
            d.line((u-1,103,u-1,151),fill=a[4])
        cornice(d,x,x+54,153,k)
    vault(d,110,8,108,56,59,a,False)
    for dx in range(-66,67):
        t=8+round(56*(1-sqrt(1-(dx/108)**2)))
        for i,col in ((0,k[0]),(5,k[2]),(22,b[2]),(26,b[3]),(31,b[4]),(35,b[3]),
                      (40,k[0]),(44,k[2]),(48,k[3]),(54,k[4])):
            d.line((110+dx,t+i,110+dx,t+i+4),fill=col)
        if abs(dx)%21==0:
            d.line((110+dx,t+1,110+dx,t+56),fill=k[0])
            d.line((111+dx,t+2,111+dx,t+55),fill=k[4])
    for x in (11,208):
        column(d,x,112,162,a,12)
    for x in (51,169):
        d.rectangle((x-8,74,x+8,166),fill=k[2],outline=k[0])
        for y in range(84,159,12):
            d.rectangle((x-4,y,x+4,y+7),fill=k[3] if (y//12)%2 else b[3],outline=k[0])
    d.ellipse((39,65,181,145),fill=k[1],outline=k[0])
    brickwork(p,(63,86,156,166),"#e9d3ae")
    for x in (67,153):column(d,x,98,165,b,8)
    for x in (75,129):glass(d,x,111,16,43)
    vault(d,110,68,63,29,23,k)
    brickwork(p,(85,120,134,183),"#ede1c8")
    portal(p,110,183,r=12,h=23,style="blue",open_gate=False,door=True)
    hip(p,75,119,144,145,a,metal=True)
    cornice(d,78,142,146,k)
    # Crossed wooden racquets on a court-blue enamel shield.
    d.ellipse((75,69,145,139),fill="#28536b",outline=EDGE)
    d.ellipse((78,72,142,136),outline=IVORY,width=2)
    for side in (1,-1):
        x=110+12*side
        for j,c in enumerate([EDGE,b[2],IVORY]):
            d.line((110-side*13,125,x,94),fill=c,width=7-j*2)
        d.ellipse((x-9,84,x+9,106),fill=k[0],outline=IVORY,width=2)
        for v in range(-4,6,4):
            d.line((x+v,88,x+v,102),fill=k[4])
            d.line((x-5,95+v,x+5,95+v),fill=k[4])
    d.ellipse((105,116,115,126),fill="#def564",outline=EDGE)
    d.arc((106,117,111,124),270,95,fill=IVORY)
    if sport==87:badge(p,110,104,sport,2)
    return p


def marquee(d,x,y,r,n):
    a=("#773747","#984544","#c43548","#ec5358","#f69565")
    for j in range(126):
        # A double arch with bulbs along the lower eave.
        u=x+j-63
        v=y+round(r*(1-sqrt(1-((j-63)/64)**2)))
        c=IVORY if (j//9)%2==0 else a[3]
        d.line((u,v,u,v+22),fill=c)
        for t,col in ((0,a[0]),(1,a[4]),(2,GOLD),(4,a[0]),(18,a[1]),(20,a[0]),(26,EDGE)):
            d.line((u,v+t,u,v+t+1),fill=col)
        d.line((u,v+20,u,v+25),fill=a[0])
    for j in range(20):
        u=x+j*6-57
        v=y+round(r*(1-sqrt(1-((u-x)/64)**2)))+22
        c=("#fffbc5","#ffd363","#ffa154","#c47852")[(j-n)%4]
        d.ellipse((u-1,v-1,u+2,v+2),fill=c)


def sparkle(d,x,y,r):
    outline=[(x+round(sin(pi*n/5)*r*(.49 if n%2 else 1)),
              y-round(cos(pi*n/5)*r*(.49 if n%2 else 1))) for n in range(10)]
    for n in range(10):
        d.polygon([(x,y),outline[n-1],outline[n]],fill=BRASS[4 if n%2 else 3])
    d.polygon(outline,outline="#824e41",width=2)


def theatre(frame=0):
    w,h=256,228
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=("#5c3059","#923c61","#bc4861","#e56371","#f6a784")
    s=("#2d4169","#315882","#467fa3","#65b3bf","#bdede0")
    a=BRASS
    brickwork(p,(22,113,234,204),"#ffe1b4")
    vault(d,128,20,111,50,74,k,False)
    hip(p,58,38,197,96,k)
    for u in (79,177):
        pennant(d,u,10,s,left=u>128)
    for x in (40,216):
        d.rounded_rectangle((x-30,91,x+30,206),radius=7,fill=k[2],outline=k[0])
        for u in (-17,0,17):
            lancet(d,x+u,116,6,32,a,True)
            lancet(d,x+u,164,6,29,k)
        for y in (97,151,198):cornice(d,x-31,x+31,y,a)
        for u in (-27,27):column(d,x+u,103,200,k)
        facets(d,x,29,99,38,s,3)
        d.ellipse((x-4,20,x+4,29),fill=a[3],outline=a[0])
        for u in (-1,1):
            for j in range(3):
                v=38+j*13
                d.line((x+u*(j*6+2),v,x+u*(j*6+5),v+8),fill=IVORY,width=2)
    # Red and gold curtains gather towards gilded stage boxes.
    brickwork(p,(68,111,187,208),"#f4d6aa")
    for u in (77,179):
        column(d,u,126,202,a,w=12)
        d.rounded_rectangle((u-7,160,u+7,185),radius=3,fill=k[0],outline=a[4])
        sparkle(d,u,172,7)
    brickwork(p,(93,144,162,227),"#f1ca9f")
    for u in (96,159):
        column(d,u,150,225,k)
        for v in range(163,217,7):
            d.ellipse((u-1,v,u+1,v+2),fill=a[4] if (v//7+frame)%4 else a[2])
    portal(p,128,227,r=14,h=29,style="rose",open_gate=False,door=True)
    for u in (107,149):
        d.polygon([(u-7,157),(u+7,157),(u+3,184),(u-3,184)],fill=k[1],outline=k[0])
        d.line((u,160,u,182),fill=k[3],width=4)
        d.rectangle((u-4,181,u+4,185),fill=a[3],outline=a[0])
    marquee(d,128,130,25,frame)
    d.ellipse((76,44,180,148),fill=k[1],outline=k[0],width=2)
    d.ellipse((79,47,177,145),fill=s[0],outline=a[3],width=4)
    for n in range(32):
        u=128+round(42*sin(pi*n/16));v=96+round(42*cos(pi*n/16))
        d.ellipse((u-2,v-2,u+1,v+1),fill=(a[4],IVORY,a[3],a[2])[(n-frame)%4])
    sparkle(d,128,96,39)
    for x in (67,189):
        sparkle(d,x,101,21)
        sparkle(d,x,69,9)
    return p


def forecourt(p,im):
    from .tiles import rail
    d=ImageDraw.Draw(im)
    # Retire a ground-painted sports roof. Rebuild its paving as a
    # single square right up to the hedge, without erasing the outer rail.
    from .nursery import crown,hedge,pollard
    for y in range(2,18):
        for x in range(2,62):
            im.paste(surface("garden",speckle(x,y,p.salt)%8),(x*16,y*16))
    for lo,hi in ((2,16),(17,37),(38,61)):
        u=lo*16;end=(hi+1)*16-1
        d.rectangle((u,45,end,276),outline="#928989",width=2)
        d.rectangle((u+2,47,end-2,273),outline="#f9e9c4")
        d.rectangle((u+5,50,end-5,270),outline="#98aab0",width=2)
        for x in range(lo+1,hi,2):
            im.alpha_composite(hedge("bay",x%4==1),(x*16,51))
    for u,v in ((3,6),(5,6),(13,6),(15,6),(18,6),(35,6),(38,6),(40,7),
                (57,6),(59,6),(38,9),(40,10),(59,9),(57,9),(59,12),(38,12)):
        im.alpha_composite(crown("juniper" if (v+u)%3 else "lime"),(u*16,v*16-32))
    for u in (38,40,57,59):
        for v in (14,16):
            im.alpha_composite(pollard("beech" if v==16 else "bay",True),(u*16,v*16-16))
    for x in range(2,62):
        for y in (18,19):
            im.paste(surface("pavers",speckle(x,y,p.salt)%8),(x*16,y*16))
        if x not in (9,27,29,49):
            im.paste(surface("lawn",speckle(x,17,17)%7),(16*x,17*16))
            im.alpha_composite(rail("hedge",10,speckle(x,17,19)%5),(16*x,17*16))
    for x in (2,60,61):
        for y in (18,19):
            im.paste(surface("lawn",4),(16*x,16*y))
            im.alpha_composite(rail("hedge",5,2),(16*x,16*y))
    # Anchor the west and east corners of the barrier to the new walk.
    for x in (0,1,62,63):
        for y in (18,19):
            im.paste(surface("garden",4),(16*x,16*y))
            if y==19:im.alpha_composite(rail("white",10,2),(16*x,16*y))
    for x in (3,13,23,32,36,42,54,57):
        im.alpha_composite(hedge("beech",True),(16*x,16*17))
    for x in (3,4,5,58,59):
        # The older street widens at the outer ends of the concourse.
        im.paste(surface("pavers",x%5),(16*x,20*16))
        d.line((16*x,336,16*x+15,336),fill=STONE[1],width=2)
    for x in (9,27,49):
        u=x*16+8
        k=ROOFS["blue" if x==27 else "teal" if x==9 else "rose"]
        for y in (18,19,20):
            for a in range(x-1,x+2):
                im.paste(surface("quay",speckle(a,y,p.salt)%8),(16*a,16*y))
        d.rectangle((u-14,287,u+13,324),fill=k[1],outline=k[0])
        d.rectangle((u-12,289,u+11,323),fill=k[2],outline=k[4])
        for v in (300,305):
            d.line((u-6,v,u,v-4,u+6,v),fill="#fff1bf",width=2)
        for a in (-1,1):
            u0=u+a*24
            d.line((u0,289,u0,323),fill=k[2],width=3)
            d.line((u0-a,290,u0-a,323),fill=k[4])
    # Keep the resting lane separate from the old front wall and link
    # it back into each of the two parallel boulevards at the bridge.
    for x in range(11,55):
        if any(abs(x-a)<=1 for a in (9,27,49)):continue
        is_post=x in (16,22,33,38,43)
        u=x*16;v=20*16
        if not p.fixed[20,x]:continue
        if not is_post:
            im.paste(surface("lawn",4),(u,v))
            im.alpha_composite(rail("hedge",10,speckle(x,20,11)%5),(u,v))
        else:
            im.paste(surface("pavers",2),(u,v))
            im.alpha_composite(sprite("streetlamp"),(u,v-16))
    for x in (31,45):
        for v in (33,35,39,42):
            im.alpha_composite(flowerpot(),(16*x-1,v*16-5))
    # Six shallow stone treads and twin balustrades. These four piers
    # are real walls. A traveler can step on and off the lower tread.
    x=38*16+8
    t=43*16
    for i in range(6):
        v=t+i*5
        d.rectangle((x-17,v,x+17,v+4),fill=STONE[3],outline=STONE[1])
        d.line((x-16,v+1,x+16,v+1),fill=STONE[4])
    for a in (-1,1):
        u=x+a*21
        d.rectangle((u-3,t-2,u+3,t+31),fill=STONE[2],outline=STONE[0])
        d.line((u-1,t,u-1,t+29),fill=STONE[4],width=2)
        for v in (t-2,t+25):
            d.rectangle((u-5,v,u+5,v+7),fill=STONE[3],outline=STONE[0])
            d.line((u-3,v+1,u+3,v+1),fill=STONE[4])


def badge(pic,x,y,sport,scale):
    from .grandstand import stadium_badge
    emblem=Image.new("RGBA",(29,29))
    stadium_badge(ImageDraw.Draw(emblem),14,14,sport)
    pic.alpha_composite(emblem.resize((29*scale,29*scale),Image.Resampling.NEAREST),
                        (x-29*scale//2,y-29*scale//2))


def schedule(p):
    from .avenues import room
    from .grandstand import SPORTS,HALLS
    p.data["unova_dynamic_exits"]=True
    programs={}
    for style,key in (("stadium",79),("tennis",84)):
        lobby=room(p.region,p.region+"_zone_"+str(key))
        days=next(w for w in lobby["warps"] if w["at"]==[11,8])["to"]["unova_stadium_days"]
        sports=[int(row["map"].split("_")[-1]) for row in days]
        assert len(days)==7 and set(sports)==set(HALLS[key][0])
        programs[file(style)]=[
            [file(style if n in (83,86) else "pitch_"+str(n)),HALLS[key][1]+" · 今天练习"+SPORTS[n]+"。"]
            for n in sports]
    p.data["unova_programs"]=programs


def narrow(style):
    """Three-cell shop fronts. Roof overhang, deeply recessed sidelights,
    different signs, one clearly visible entrance per store."""
    roof,h={"site":("rye",88),"pier":("blue",88),"coffee":("rust",84),"farm":("rust",82),
            "lodge":("slate",98),"winter":("aqua",94),"balcony":("rye",104)}[style]
    k=ROOFS[roof]
    w=64
    x=w//2
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    brickwork(p,(3,36,60,h-17),"#eed5a9")
    column(d,8,39,h-17,k,w=5)
    column(d,55,39,h-17,k,w=5)
    brickwork(p,(9,42,54,h-1),"#e9cfac")
    cornice(d,9,54,h-7,k)
    eave=37 if h>80 else 32
    for u in (13,39):
        window(p,u,eave+2,12,11,flowers=style=="lodge")
    hip(p,0,6,63,eave-4,k,metal=style in ("site","pier"))
    chimney(p,48,3)
    if style in ("farm","lodge"):gable(p,x,eave-3,16,k,height=17)
    if style=="coffee":
        for i in range(9):
            u=10+i*5
            d.rectangle((u,51,u+4,60),fill=IVORY if i%2 else k[3])
            d.line((u,60,u+4,60),fill=POST)
        d.line((10,51,54,51),fill=POST,width=2)
        d.rounded_rectangle((20,12,43,33),radius=5,fill="#693d42",outline=IVORY)
        d.ellipse((35,23,39,28),outline=IVORY,width=2)
        d.rounded_rectangle((25,22,36,29),radius=2,fill=IVORY)
        for a in (29,33):d.line((a,21,a+1,19,a-1,17,a,15),fill="#ffd584")
    elif style in ("site","pier","winter","balcony"):
        d.ellipse((18,10,46,38),fill=k[0],outline=IVORY)
        if style=="site":
            # Crossing tool handles distinguish the contractor's hut
            # from the fisherman's cabin farther down the coast.
            d.line((24,31,38,16),fill=GOLD,width=3)
            d.line((24,16,38,31),fill="#e5b16c",width=3)
            d.line((32,14,41,22),fill=IVORY,width=3)
            d.line((22,21,29,14),fill=IVORY,width=4)
        elif style=="pier":
            d.ellipse((21,19,36,28),fill="#9ee4dc",outline="#ccf4be")
            d.polygon([(34,24),(40,19),(40,29)],fill="#e3eeac")
            d.point((25,22),fill="#36364b")
            d.line((26,29,30,31,37,29),fill=IVORY)
        elif style=="winter":
            for j in range(6):
                cs,sn=cos(pi*j/3),sin(pi*j/3)
                u=32+round(cs*10);v=24+round(sn*10)
                d.line((32,24,u,v),fill=IVORY,width=2)
                d.line((u-round(cs*3)-round(sn*2),v-round(sn*3)+round(cs*2),
                        u-round(cs*3)+round(sn*2),v-round(sn*3)-round(cs*2)),fill=IVORY)
        else:
            d.ellipse((24,16,40,31),fill="#f39754",outline=GOLD)
            for j in range(3):
                d.line((21+j*2,25+3*j,42-j*2,25+3*j),fill=k[4],width=2)
            for a in range(14,52,6):d.line((a,55,a,61),fill=POST,width=2)
            d.line((12,54,52,54),fill=IVORY,width=2)
    if style!="coffee":
        hip(p,6,h-37,57,h-28,k)
    portal(p,x,h-1,r=8,h=19,style=roof,open_gate=False,door=True,cover=False)
    return p


def compact_gate():
    from .urban import block
    p=block(80,95,"teal",shop=False,vents=False)
    d=ImageDraw.Draw(p)
    k=VERDIGRIS
    brickwork(p,(4,38,75,94),"#ddcda2")
    for a in (9,59):
        glass(d,a,51,12,24)
        d.line((a,75,a+12,75),fill=k[2],width=3)
    d.rounded_rectangle((17,25,62,85),radius=9,fill="#9bbdb1",outline=k[0])
    for j,c in ((0,k[0]),(3,k[4]),(5,k[1]),(7,"#25334a")):
        d.rounded_rectangle((18+j,36+j,61-j,116),radius=20-j,fill=c)
    for i in range(4):
        d.line((26,81+i*4,53,81+i*4),fill=STONE[i+1],width=3)
        d.line((26,83+i*4,53,83+i*4),fill=EDGE)
    d.line((32,35,40,29,48,35),fill=k[0],width=2)
    return p
