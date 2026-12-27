"""Street-specific first impressions in Unova's two starting districts.

The three addresses in Nuvema use distinct rooflines. The blind elevations
in the larger cities have display windows, never a false door. Corner shop
entrances remain on the surveyed side of the lot.
"""
from PIL import Image,ImageDraw
from .depots import (portal,glass,ROOFS,brickwork,hip,window,chimney,gable,
    clock,cornice,column,BRASS,STONE,narrow,compact_gate,lamp,facets)
from .bungalows import POST,IVORY,GOLD,EDGE
from .tiles import sprite,ROOT
from .civic import cloth
from .districts import reopen

PREFIX="res://assets/unova/facades/"
LOCATIONS={
    "nuvema":{(9,3):"lab",(14,11):"home",(8,20):"orchid",(19,20):"reader"},
    "accumula":{(9,5):"plaza",(17,5):"duet",(26,7):"hearth",(3,19):"cottage",(28,16):"care"},
    "striaton":{(38,9):"school",(52,9):"cuisine",(45,10):"care",(53,17):"research",
                (53,22):"class",(38,21):"pond",(47,23):"display"},
    "nacrene":{(36,4):"museum",(29,20):"care"},
    "castelia":{(63,62):"care"},
    "aspertia":{(20,5):"passage",(16,34):"care"},
    "floccesy":{(11,20):"master",(21,52):"library",(26,52):"garden",(9,52):"care"},
    "white_forest":{(50,8):"grove",(52,8):"grove"},
    "virbank":{(1,9):"jetty",(18,7):"care",(32,7):"harbor",(36,7):"depot",(9,27):"daycare",
               (33,27):"fan",(36,26):"cellar",(40,27):"garage",(50,27):"pier"},
}
SHOPS={
    # wall width, height, distance from left eave to entrance, roof, roof ornament
    "home":(80,90,40,"blue","attic"),"orchid":(80,89,24,"rose","gables"),
    "reader":(80,93,40,"teal","annex"),"plaza":(64,94,24,"rust","annex"),
    "duet":(64,102,24,"teal","pipes"),"hearth":(64,83,24,"rye","stove"),
    "cottage":(64,98,24,"moss","gables"),"master":(64,103,24,"rust","attic"),
    "library":(64,93,24,"blue","books"),"garden":(64,84,24,"moss","ivy"),
    "research":(64,83,12,"aqua","light"),"class":(64,78,12,"rust","shade"),
    "pond":(64,89,12,"teal","annex"),"harbor":(64,96,24,"slate","light"),
    "pier":(64,87,24,"blue","fish"),"fan":(53,93,21,"slate","pipes")}
BLIND={"display","depot","garage"}


def dormer(d,a,t,k):
    d.rectangle((a-7,t,a+7,t+12),fill=k[3],outline=k[0])
    glass(d,a-5,t+1,11,9)
    d.line((a-8,t-1,a+8,t-1),fill=k[0],width=3)
    d.line((a-8,t-2,a+8,t-2),fill=k[4])


def cottage(key):
    w,h,x,color,m=SHOPS[key]
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS[color]
    side=x<17
    body="#e5d8b5" if not side else "#dac394"
    t=h-(49 if h>=87 else 40)
    brickwork(p,(3,t-4,w-4,h-1),body)
    for u in (6,w-7):
        d.line((u,t,u,h-4),fill=POST,width=3)
        d.line((u-1,t+1,u-1,h-5),fill=IVORY)
    if h>=87:
        cornice(d,1,w-2,h-32,k)
        for u in range(9,w-13,19):
            window(p,u,t+1,11,11,shutter=True,flowers=m=="gables")
    elif not side:
        d.line((5,t+6,w-6,t+6),fill=k[1],width=3)
    for a in (x-25,x+15,x+31):
        if 7<=a<=w-17:
            window(p,a,h-22,11,11,flowers=m in ("ivy","gables","attic","annex","books"))
    hip(p,0,8,w-1,t-4,k,metal=m in ("pipes","books","light"))
    if m not in ("light","pipes"):
        chimney(p,w-18 if m!="stove" else 8,3)
    if m in ("attic","gables","ivy"):
        gable(p,x if not side else 30,t-1,16,k,height=15)
        if m=="attic":
            dormer(d,w-14,t-18,k)
            if key=="home":dormer(d,14,t-18,k)
            else:clock(d,x,t-8,8,BRASS)
    elif m=="annex":
        for a in (w//2-11,w//2+11):dormer(d,a,16,k)
        if key=="reader":
            d.rectangle((8,t+1,w-9,t+5),fill="#e3bd84",outline=POST)
    elif m=="stove":
        chimney(p,17,6)
        dormer(d,43,15,k)
    elif m=="pipes":
        for u in (13,24,35):
            v=12-abs(24-u)//2
            d.rectangle((u,v,u+6,t-8),fill=k[2],outline=k[0])
            d.line((u+1,v+1,u+1,t-9),fill=k[4],width=2)
            cornice(d,u-1,u+7,v,BRASS)
        d.ellipse((w-26,t-17,w-4,t+5),fill=k[0],outline=IVORY)
        d.line((w-17,t-4,w-17,t-12,w-10,t-13,w-10,t-5),fill=GOLD,width=2)
        for a in (w-19,w-12):d.ellipse((a-1,t-7,a+3,t-3),fill=GOLD)
    elif m=="light":
        for u in (9,28):glass(d,u,13,15,13)
        d.line((w-13,1,w-13,t-8),fill=k[0],width=2)
        d.line((w-19,8,w-6,4),fill=IVORY,width=2)
        d.ellipse((w-15,2,w-10,6),fill=GOLD,outline=EDGE)
    elif m in ("fish","books"):
        d.rounded_rectangle((10,14,44,32),radius=5,fill=k[0],outline=IVORY)
        if m=="books":
            for a,c in enumerate(("rust","teal","rye","rose")):
                d.rectangle((15+6*a,17+(a%2)*2,19+6*a,29),fill=ROOFS[c][3],outline=POST)
                d.line((16+6*a,25,18+6*a,25),fill=IVORY)
        else:
            d.ellipse((16,19,31,28),fill=k[4])
            d.point((19,22),fill=k[0])
            d.polygon([(30,24),(37,19),(37,28)],fill=k[4])
    if side:
        brickwork(p,(1,h-30,26,h-1),"#f5d19b")
    portal(p,x,h-1,r=6 if side else 7,h=18,style=color,open_gate=False,door=True)
    if key not in ("research","class","harbor"):
        d.rectangle((x-6,h-18,x+5,h-3),fill="#77493e",outline=EDGE)
        glass(d,x-5,h-17,10,7,lit=m=="stove")
        d.line((x+3,h-8,x+3,h-7),fill=GOLD,width=2)
    if m=='light' and side:
        for a in (32,40,48):
            d.ellipse((a-2,h-32,a+2,h-28),fill='#b8dbce',outline=k[0])
            d.line((a,h-35,a,h-33),fill=k[1])
    if m=="shade":cloth(d,44,h-32,15,"rust")
    if m=="ivy":
        for i in (0,5,11,16):
            u=38+i
            d.line((u,t-1,u,t+10-i%6),fill="#477949",width=3)
            d.ellipse((u-3,t-2,u+3,t+2),fill="#a8c35d",outline="#477949")
            d.line((u+1,t+3,u+2,t+4),fill="#e46861",width=2)
    return p


def care():
    p=Image.new("RGBA",(64,84))
    d=ImageDraw.Draw(p)
    k=("#6c3c4a","#a13842","#d64a3c","#ee6a42","#ffac6b")
    s=ROOFS["aqua"]
    d.rounded_rectangle((2,24,61,83),radius=3,fill="#f4e8c7",outline=EDGE)
    cornice(d,3,60,76,s)
    hip(p,0,5,63,32,k,metal=True)
    for x in (5,20,35,49):
        glass(d,x,38,13 if x!=49 else 9,11)
    cornice(d,3,60,49,k)
    for x in (42,51):glass(d,x,56,8,16)
    hip(p,2,40,44,56,k,metal=True)
    portal(p,24,83,r=9,h=20,style="blue",open_gate=False,door=True,cover=False)
    d.rounded_rectangle((8,14,40,44),radius=11,fill=k[3],outline=k[0])
    d.ellipse((11,16,37,42),fill=IVORY,outline=k[0])
    for a in (20,28):
        d.ellipse((a-5,22,a+4,31),fill=k[2])
        d.line((a-3,25,a-1,24),fill=k[4])
    d.polygon([(15,28),(32,28),(24,37)],fill=k[2])
    return p


def museum():
    # The old municipal facade had a second dark arch a few paces east
    # of the opening. A single high portico now leads to the galleries.
    p=Image.new("RGBA",(160,150))
    d=ImageDraw.Draw(p)
    bronze=BRASS
    pale=("#66524a","#977256","#cba779","#ebd3a5","#fff1c5")
    copper=ROOFS["teal"]
    blue=ROOFS["slate"]
    brickwork(p,(3,38,156,149),"#ead5ad")
    hip(p,0,10,159,52,copper,metal=True)
    for b in (56,92,138):
        cornice(d,2,157,b,pale)
    for q in (6,105):
        for i in range(3):
            u=q+i*16
            glass(d,u,65,13,20)
            glass(d,u,104,13,24)
            d.line((u-1,128,u+13,128),fill=POST,width=2)
            d.line((u+6,106,u+6,125),fill=pale[4])
    for x in (7,31,111,151):
        column(d,x,58,146,pale,7)
    hip(p,22,4,122,53,blue,metal=True)
    brickwork(p,(36,54,108,149),"#ddbe87")
    d.rounded_rectangle((48,64,96,149),radius=20,fill="#816555",outline=EDGE)
    for u in range(5):
        glass(d,52+8*u,80,8,30,lit=u in (1,3))
    for u in (41,53,91,103):
        column(d,u,71,148,pale,10)
    for i in range(5):
        d.line((28+i,68,72,20+i,116-i,68),fill=copper[i],width=3)
    d.polygon([(32,66),(72,28),(112,66)],fill=pale[2],outline=pale[0],width=2)
    for u in (27,112):
        glass(d,u,52,10,13)
    cornice(d,24,120,66,bronze)
    cornice(d,27,117,72,pale)
    d.ellipse((55,34,89,68),fill=copper[0],outline=bronze[4],width=2)
    # A spiral fossil visible above the threshold.
    d.arc((60,39,84,63),162,454,fill=IVORY,width=3)
    d.arc((61,45,79,62),254,608,fill=pale[3],width=3)
    d.ellipse((67,48,74,55),fill=GOLD)
    portal(p,72,149,r=10,h=26,style="rye",open_gate=False,door=True)
    for u in (41,103):lamp(d,u,111)
    return p


def civic(key):
    w=96 if key=="cuisine" else 112
    x=56 if key=="cuisine" else 72
    h={"lab":104,"school":110,"cuisine":107,"daycare":96}[key]
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    color={"lab":"teal","school":"blue","cuisine":"rust","daycare":"rose"}[key]
    k=ROOFS[color]
    eave=h-61
    brickwork(p,(3,eave-7,w-4,h-1),"#dfcfab" if key=="lab" else "#e9cca7")
    for u in range(8,w-16,16):
        glass(d,u,eave+5,12,15,lit=key=="daycare" and u%32>12)
        if abs(u+6-x)>21:
            window(p,u,h-25,12,14,shutter=key=="school",flowers=key in ("cuisine","daycare"))
    hip(p,0,8,w-1,eave,k,metal=key=="lab")
    cornice(d,2,w-3,eave+23,k)
    if key=="cuisine":
        for u in (9,19):chimney(p,u,1)
        for u,cloth_color in ((17,"moss"),(47,"blue"),(75,"rust")):
            cloth(d,u,eave+19,10,cloth_color)
        d.rounded_rectangle((32,12,80,42),radius=8,fill="#884447",outline=EDGE)
        for a,style in ((42,"moss"),(56,"blue"),(70,"rust")):
            d.ellipse((a-6,20,a+6,34),fill=ROOFS[style][3],outline=IVORY)
            d.line((a-1,23,a-3,25),fill=IVORY,width=2)
        d.line((35,18,76,18),fill=GOLD)
    elif key=="lab":
        for a in (14,36):
            glass(d,a,14,18,17)
            d.line((a+1,16,a+16,16),fill=IVORY)
            d.line((a+9,14,a+9,31),fill=EDGE)
        d.rectangle((54,13,91,42),fill="#e0e7d7",outline=EDGE)
        d.polygon([(56,37),(58,24),(64,15),(72,12),(81,15),(88,21),(90,37)],fill="#70a9bb",outline=EDGE)
        d.arc((61,14,84,57),190,295,fill="#b5e6d8",width=2)
        d.line((72,13,72,37),fill=k[1],width=2)
        d.line((57,26,87,26),fill=k[1])
        cornice(d,51,93,36,k)
        d.line((97,3,97,31),fill=EDGE,width=2)
        d.line((90,9,104,4),fill=IVORY,width=2)
        d.ellipse((95,1,99,5),fill=GOLD,outline=EDGE)
        d.rectangle((59,43,85,65),fill=k[0],outline=IVORY)
        d.line((67,47,77,47),fill=IVORY,width=2)
        d.line((69,47,69,54,64,61,80,61,75,54,75,47),fill=IVORY,width=2)
        d.line((68,58,76,58),fill="#5fdeb5",width=3)
    elif key=="school":
        gable(p,72,eave+9,25,k,height=27)
        clock(d,72,eave-5,11,BRASS)
        for a in (15,36):dormer(d,a,16,k)
    else:
        for a in (16,40,66,88):
            dormer(d,a,11,k)
        d.line((5,38,45,50,105,38),fill=EDGE)
        for a in range(10,101,10):
            t=50-abs(a-48)//4
            d.polygon([(a-4,t),(a+4,t),(a,t+8)],fill=ROOFS[["rye","teal","blue"][a//10%3]][3],outline=POST)
    portal(p,x,h-1,r=10,h=23,style=color,open_gate=False,door=True)
    return p


def annex(key):
    # A display case, a covered loading bay and a skylit workshop.
    from .urban import block
    if key in ("garage","depot"):return block(64,88 if key=="garage" else 106,
                                "teal" if key=="garage" else "grey",shop=False,vents=True)
    p=Image.new("RGBA",(64,71))
    d=ImageDraw.Draw(p)
    k=ROOFS["teal"]
    brickwork(p,(3,29,60,70),"#f1d1ab")
    hip(p,1,4,62,25,k)
    glass(d,9,35,46,22)
    cloth(d,32,29,25,"teal")
    for a,c in ((19,"rose"),(31,"rye"),(44,"aqua")):
        d.rectangle((a-4,52,a+4,55),fill=POST)
        d.ellipse((a-4,43,a+4,51),fill=ROOFS[c][3],outline=ROOFS[c][0])
        d.rectangle((a-1,41,a+1,44),fill=IVORY)
    cornice(d,3,60,58,k)
    return p


def gate(key):
    w,h={"cellar":(52,115),"grove":(64,86),"passage":(70,89),"jetty":(40,82)}[key]
    x=24 if key=="passage" else w//2 if key!="jetty" else 31
    col={"cellar":"slate","grove":"moss","passage":"teal","jetty":"blue"}[key]
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    k=ROOFS[col]
    brickwork(p,(1,31,w-2,h-1),"#d8c298")
    for u in range(5,w-11,12):glass(d,u,35,10,15)
    hip(p,0,6,w-1,33,k,metal=True)
    if key=="cellar":
        for a in (0,1,2):
            glass(d,5+14*a,54,13,17,lit=True)
        d.ellipse((8,10,44,46),fill=BRASS[0],outline=GOLD)
        for n,v in enumerate((3,6,9,12,8,14,9,5)):
            u=13+n*3
            d.line((u,36,u,36-v),fill=("#f8c34c","#ed666a","#92d8d4")[n//3],width=2)
        portal(p,x,h-1,r=11,h=24,style=col,open_gate=True)
    elif key=="jetty":
        d.rectangle((21,h-30,39,h-1),fill="#203041",outline=EDGE)
        d.line((24,h-16,32,h-16),fill=IVORY,width=2)
        d.line((29,h-20,25,h-16,29,h-12),fill=IVORY,width=2)
        d.line((22,h-29,38,h-29),fill=GOLD,width=2)
        lamp(d,14,h-21)
    else:
        gable(p,x,37,16,k,height=17)
        portal(p,x,h-1,r=9,h=23,style=col,open_gate=True)
        for a in ((5,49) if key=="grove" else (45,55)):glass(d,a,h-24,9,17)
    return p


def render(key):
    if key in SHOPS:return cottage(key)
    if key in BLIND:return annex(key)
    if key in ("cellar","grove","passage","jetty"):return gate(key)
    if key=="care":return care()
    if key=="museum":return museum()
    return civic(key)


def path(key):
    return PREFIX+"streetfront_"+key+".png"


def create():
    for key in sorted({n for slots in LOCATIONS.values() for n in slots.values()}):
        render(key).save(ROOT/path(key)[6:],optimize=True)


def set_fronts(p):
    key=p.id.split("_",1)[1]
    counterpart=key=="aspertia_lookout"
    lots=LOCATIONS.get("aspertia" if counterpart else key,{})
    if not lots:return
    views=[]
    for (x,y),style in lots.items():
        if key=="white_forest" and (x,y+1)not in p.ports:continue
        if style not in BLIND and not counterpart:
            assert (x,y+1) in p.ports,(p.id,style,x,y)
        im=sprite(path(style))
        ax={"museum":72,"lab":72,"school":72,"daycare":72,"cuisine":56,"care":24,
            "passage":24,"jetty":31,"display":40,"garage":24,"depot":24}.get(style,im.width//2)
        if style in SHOPS:ax=SHOPS[style][2]
        for group in (p.additions if style=="grove" else p.art["p"],p.props):
            indices=[i for i,row in enumerate(group) if row[1:3]==[x,y] and row[0].startswith(PREFIX)]
            assert len(indices)==1,(p.id,style,x,y,indices)
            group[indices[0]]=[path(style),x,y,[ax,im.height]]
        views.append([x,y+2,max(6,im.width//16+1),7,max(5,im.height-86)])
    if key in ("nacrene","nuvema","striaton") and views:
        if key=="nacrene":views.insert(0,[36,7,14,13,86,1.09])
        p.art["field_framing"]={"zoom":1.65 if key=="nacrene" else 1.8,"views":views}
