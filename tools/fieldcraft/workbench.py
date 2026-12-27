"""Small working objects fitted to the actual tables in the warehouse district."""
from PIL import ImageDraw
from .habitation import INK,WOOD,PALE,GOLD,PALETTES
from .family import dress

COPPER="#c96946"
JADE="#398387"
LIGHT="#e5af78"
DARK="#5e3e46"


def pot(d,u,v,tone,height=10,*,wide=False):
    w=6 if wide else 4
    top=v-height
    d.ellipse((u-w-1,v-2,u+w+1,v+1),fill="#67464b")
    d.polygon([(u-w+2,v),(u-w,v-5),(u-2,top+2),(u-3,top),(u+3,top),(u+2,top+2),
               (u+w,v-5),(u+w-2,v)],fill=tone,outline=INK)
    d.line((u-3,top+1,u+3,top+1),fill=GOLD)
    d.line((u-w+1,v-5,u+w-1,v-5),fill=PALE)
    d.point((u-w+2,v-4),fill=PALE)
    d.point((u-1,top+3),fill=PALE)


def lamp(d,u,v,shade=GOLD):
    d.ellipse((u-6,v-2,u+6,v+2),fill=DARK)
    d.rounded_rectangle((u-3,v-12,u+3,v),2,fill=shade,outline=INK)
    d.line((u-1,v-9,u-1,v-5),fill=PALE,width=2)
    d.polygon([(u-5,v-11),(u,v-16),(u+5,v-11)],fill=COPPER,outline=INK)
    d.line((u-5,v-2,u+5,v-2),fill=INK,width=2)
    d.line((u-5,v-2,u,v-2),fill=LIGHT)


def mugs(d,u,v):
    d.ellipse((u-5,v-1,u+5,v+2),fill=LIGHT,outline=WOOD)
    d.ellipse((u,v-5,u+5,v-1),outline=PALE)
    d.rectangle((u-3,v-5,u+2,v-1),fill=PALE,outline=INK)
    d.line((u-2,v-5,u+1,v-5),fill=DARK)
    d.line((u-1,v-7,u,v-9,u-1,v-11),fill="#f6ddbf")


def easel(d,u,v):
    for x in (-9,9):d.line((u,v-28,u+x,v),fill=INK,width=3)
    d.rectangle((u-11,v-24,u+11,v-7),fill=PALE,outline=DARK)
    d.rectangle((u-9,v-22,u+9,v-14),fill="#80c2c9")
    d.rectangle((u-9,v-15,u+9,v-9),fill="#6aa06b")
    d.ellipse((u-6,v-21,u-2,v-17),fill=GOLD)
    for x in (u-6,u+5):d.line((x,v-9,u,v-16),fill=DARK)
    d.line((u-4,v-11,u+3,v-11),fill=LIGHT)
    d.line((u-12,v-6,u+12,v-6),fill=DARK,width=3)
    d.line((u-11,v-7,u+11,v-7),fill=LIGHT)


def warehouse(pic,n):
    d=ImageDraw.Draw(pic)
    if n==21:
        easel(d,151,59)
        d.line((167,52,166,42),fill=DARK,width=2)
        d.rectangle((163,51,170,57),fill=JADE,outline=INK)
        d.ellipse((85,111,103,122),fill="#ffe2ac",outline=DARK)
        for j,c in enumerate((COPPER,GOLD,JADE,"#7755b5")):
            u=89+j*3
            d.rectangle((u,114+j%2,u+2,116+j%2),fill=c)
        d.line((99,120,105,109),fill=INK,width=2)
        d.point((105,109),fill=PALE)
    elif n==22:
        # Indigo hanging from a roller. The three lengths dry on one side.
        for i,c in enumerate(("#8ebfd9","#766db2","#8d5486")):
            u=85+i*13
            d.rectangle((u-1,77,u+10,91),fill=c,outline=INK)
            d.line((u,78,u+9,78),fill=PALE)
            d.line((u,89,u+9,89),fill=LIGHT,width=2)
            d.line((u,87,u+3,83,u+5,85,u+8,82),fill=PALE)
            d.line((u,80,u,88),fill=WOOD)
        for u,c in ((25,"#557bba"),(39,"#7364b1")):pot(d,u,91,c,12,wide=True)
    elif n==23:
        for i,c in enumerate((JADE,COPPER,"#d58650")):pot(d,103+i*14,41,c,9+i*2,wide=i==1)
        for u,v in ((47,101),(143,85)):
            d.ellipse((u-11,v-4,u+11,v+6),fill="#ad6643",outline=INK)
            d.ellipse((u-10,v-6,u+10,v+3),fill="#fbbe76",outline=DARK)
            d.ellipse((u-7,v-5,u+7,v+2),outline=WOOD)
            pot(d,u,v,JADE if u>100 else "#d37b53",12 if u>100 else 10,wide=u>100)
    elif n==24:
        for i,c in enumerate(("#ae5455","#428990","#e2ba5a","#5f964b")):
            x=21+i*11
            d.rectangle((x-3,30,x+4,37),fill=DARK,outline=INK)
            d.polygon([(x-2,34),(x,31),(x+3,33),(x+1,36)],fill=c,outline=PALE)
        for u in (120,133,144):d.rectangle((u,95,u+6,100),fill=LIGHT,outline=WOOD)
    elif n==25:
        # Small woven steam engine beside the table. Vertical markings
        # would look too much like a usable ladder.
        d.line((99,116,134,116),fill=GOLD,width=2)
        d.rectangle((102,90,115,109),fill=INK,outline=PALE)
        d.rectangle((105,93,112,99),fill=GOLD)
        d.line((100,88,116,88),fill=PALE,width=2)
        d.rounded_rectangle((114,97,130,109),2,fill=INK,outline=PALE)
        d.rectangle((123,91,127,97),fill=GOLD)
        d.line((121,90,129,90),fill=PALE,width=2)
        for x in (108,118,127):d.ellipse((x-4,106,x+4,114),fill=INK,outline=PALE)
        for x,v in ((124,85),(120,82),(114,80)):d.ellipse((x-2,v-2,x+2,v+2),fill="#98c0d9")
    else:
        for u,v in ((103,88),(117,88),(103,152),(117,152),(56,184)):mugs(d,u,v)
        for x in (87,103):
            d.line((x-4,41,x+5,41),fill=DARK,width=3)
            d.rectangle((x-3,30,x+3,39),fill="#99bec2",outline=INK)
            d.line((x-1,31,x-1,35),fill=PALE)
            d.line((x-4,30,x+4,30),fill=INK)
            d.ellipse((x+1,31,x+6,37),outline=INK)


def apartment(p,n):
    late=p.region=="b2"
    hue={2:1 if late else 2,3:5,4:6}[n]
    furniture=[("leaf",1,4),("books",2,4,3),("work",9,4,3),("leaf",13,4)]
    if n==2:
        furniture.extend([("sofa",2,10,3),("tea",3,8,2),("tank" if late else "tv",11,8,3),("leaf",13,11)])
    elif n==3:
        furniture.extend([("tea",3,7,2),("sofa",1,9,4),("stove",11,7,3),("drawers",11,11,3)])
    else:
        furniture.extend([("tv",2,7,3),("sofa",2,10,3),("tea",8,8,2),("books",11,10,3),("leaf",1,11)])
    def fittings(pic,d,theme):
        if n==2:
            from .mercantile import dial
            dial(d,166,60,10)
            d.ellipse((108,126,145,161),fill=theme[2],outline=theme[3])
            d.ellipse((113,130,141,158),outline=GOLD)
            d.line((127,134,127,144,134,147),fill=PALE,width=2)
            d.point((127,144),fill=INK)
            lamp(d,183,73)
        if n==3:
            for u,v in ((121,139),(135,139),(128,151)):
                d.polygon([(u,v-6),(u+6,v),(u,v+6),(u-6,v)],outline=PALE)
                d.line((u,v-2,u,v+2),fill=GOLD)
            d.line((143,45,190,45),fill=WOOD,width=3)
            for i,u in enumerate((151,166,182)):
                b=63+i%2*6
                d.line((u,45,u,b-4),fill=INK)
                d.polygon([(u-6,b+2),(u-3,b-8),(u+3,b-8),(u+6,b+2)],fill=GOLD,outline=INK)
                d.line((u-4,b,u+4,b),fill=COPPER,width=2)
                d.line((u-2,b-6,u-2,b-2),fill=PALE)
                d.line((u,b+3,u,b+5),fill=INK,width=2)
        if n==4:
            for u in (151,183):
                d.rectangle((u-5,49,u+5,72),fill="#41405c",outline=INK)
                for v in (55,66):d.ellipse((u-4,v-4,u+4,v+4),fill=INK,outline=LIGHT)
            d.ellipse((156,52,177,72),fill="#262641",outline=INK)
            d.ellipse((159,55,174,69),outline="#736586")
            d.ellipse((164,59,169,64),fill=GOLD)
            d.line((177,54,172,62),fill=PALE,width=2)
    dress(p,p.data["name"],(1,4,13,11),hue,[(2,6,5,10),(6,7,9,11)],furniture,
          subjects=[((10,4),{2:"座钟的摆锤和外面的大钟走得一样快。",3:"三只铜铃的内壁分别刻着春、夏、秋。",4:"唱针已经抬起，封套上印着黑色市的夜景。"}[n])],
          spawn=(7,11),details=fittings,zoom=1.62)



def tackle(d,u,v):
    d.rectangle((u-13,v-6,u+13,v),fill=LIGHT,outline=INK)
    for i in (-1,0,1):
        x=u+i*8
        y=v-25-(1+i)*3
        d.line((x,v-3,x+1,y,x+6,y+1),fill=INK,width=2)
        d.line((x,v-3,x,v-15),fill=GOLD)
        d.line((x+6,y+1,x+6,v-11),fill="#f1e7ca")
        d.rectangle((x+5,v-12,x+7,v-8),fill=COPPER if i else JADE,outline=WOOD)
        d.point((x+6,v-11),fill=PALE)
        d.ellipse((x-2,v-10,x+2,v-6),fill="#477792",outline=INK)
        d.point((x,v-8),fill=PALE)


def river(d,u,v,w):
    d.rectangle((u,v,u+w,v+12),fill="#65bac1")
    for x in range(2,w-4,8):
        d.line((u+x,v+11,u+x+3,v+11),fill="#c8f7e9")
    for x in (u+1,u+w-7):
        d.ellipse((x,v+2,x+7,v+7),fill="#5b9259")
    d.line((u,v+4,u+w,v+4),fill=WOOD,width=3)
    d.line((u,v+3,u+w,v+3),fill=GOLD)
    for i in range(4):
        x=u+round(w*i/4)
        d.arc((x,v+5,x+w//4,v+14),180,360,fill=WOOD,width=2)


def blueprint(d,u,v):
    d.rectangle((u-13,v-5,u+13,v+5),fill="#5f8aab",outline=INK)
    d.line((u-11,v+2,u-5,v+2,u-5,v-2,u+1,v-2,u+1,v,u+9,v),fill=PALE)
    for x in (u-8,u+8):d.rectangle((x-1,v+1,x+1,v+3),fill=GOLD)
    d.line((u+4,v+4,u+9,v-5),fill=WOOD,width=3)
    d.line((u+3,v+4,u+8,v-5),fill=LIGHT)
    d.rectangle((u-14,v-6,u-11,v+6),fill=PALE,outline=DARK)


def samples(d,u,v,pitch):
    for j,c in enumerate(("#79b157","#41865d","#cd853f","#986548")):
        a=u+j*pitch
        d.rectangle((a-4,v-6,a+4,v+6),fill="#fbdfb4",outline=WOOD)
        d.polygon([(a-2,v+2),(a-2,v-2),(a+2,v-4),(a+2,v+1)],fill=c)
        d.line((a-2,v+4,a+1,v-1),fill="#845337")


def seasonal(d):
    samples(d,25,30,10)
    for u,k in ((159,0),(173,2)):
        d.rectangle((u-2,20,u+2,35),fill=PALE,outline=INK)
        d.line((u,32,u,26-k),fill="#cb5853")
        d.ellipse((u-2,31,u+2,35),fill="#d35a40",outline=INK)
    for i,color in enumerate(("#e07a70","#61a7a1")):
        u=134+i*17
        d.ellipse((u-6,83,u+6,88),fill="#693f43")
        d.ellipse((u-5,75,u+5,86),fill="#d0e6db",outline=INK)
        d.ellipse((u-3,80,u+3,85),fill=color)
        d.rectangle((u-2,72,u+2,78),fill=PALE,outline=INK)
        d.line((u-3,72,u+3,72),fill=WOOD,width=2)


def juice(d,cafe):
    from .hearthpieces import papers
    if not cafe:
        papers(d,32,26,JADE,True)
        lamp(d,128,28)
        return
    d.rectangle((21,17,58,35),fill="#325455",outline=INK,width=2)
    for j,c in enumerate(("#ffbc51","#db6876","#78b65c")):
        u=27+12*j
        d.ellipse((u-4,23,u+4,31),fill=c,outline=INK)
        d.line((u,24,u+3,20),fill="#98d356",width=2)
        d.point((u-2,26),fill=PALE)
    for j,c in enumerate(("#e77741","#95b656","#bb586b")):
        u=104+j*15
        d.rounded_rectangle((u-4,16,u+4,35),2,fill="#d1f4dc",outline=INK)
        d.rectangle((u-3,21,u+3,32),fill=c)
        d.rectangle((u-2,24,u+2,27),fill=PALE)
        d.rectangle((u-2,13,u+2,17),fill=LIGHT,outline=INK)


def cottage(d,n,late):
    from .hearthpieces import papers
    if n==256:
        river(d,132,21,39)
        mugs(d,56,105)
    elif n==257:
        for u in (37,53):
            d.ellipse((u-7,23,u+7,36),fill=INK)
            d.ellipse((u-6,21,u+6,31),fill="#cd7c44",outline=INK)
            d.arc((u-6,20,u+6,30),40,160,fill=GOLD,width=2)
            d.line((u-2,25,u-4,20,u,16,u-1,12),fill=PALE)
        papers(d,102,32,broad=False)
        mugs(d,120,85)
    elif n==258:
        tackle(d,44,38)
        papers(d,48,101,JADE,True)
        for x in (126,133):
            d.polygon([(x-3,27),(x,25),(x+4,27),(x,29)],fill=GOLD)
            d.line((x-4,25,x-4,29),fill=COPPER)
    elif n==259:
        river(d,36,21,23)
        lamp(d,181,105)
        d.line((167,8,188,8),fill=WOOD,width=3)
        for u in (170,178,185):
            d.line((u,9,u,19),fill=INK,width=2)
            d.ellipse((u-3,9,u+3,14),fill=GOLD,outline=INK)
            d.line((u,18,u+3,18),fill=GOLD)
    elif n==260:
        river(d,22,6,34)
        d.line((39,5,39,20),fill=INK,width=2)
        river(d,69,21,21)
    elif n==261:
        papers(d,48,99,JADE,True)
        for u in (42,51):
            d.rectangle((u,96,u+3,99),fill="#7eb9b3")
            d.point((u+1,98),fill=GOLD)
        lamp(d,99,19)
    elif n==262:tackle(d,103,38)
    elif n==322:
        # Watercolour tray and an unfinished drawing on the low tables.
        d.rectangle((35,93,55,104),fill=PALE,outline=WOOD)
        d.line((37,99,42,95,48,99,51,96),fill="#629651",width=2)
        for j,c in enumerate((JADE,COPPER,GOLD,"#8e56ae")):
            d.line((60+j*4,101,61+j*4,94),fill=c,width=2)
            x=136+j*6
            d.rectangle((x-3,95+j%2*3,x+3,102+j%2*3),fill=c,outline=INK)
            d.line((x-2,96+j%2*3,x+2,96+j%2*3),fill=PALE)
        for j in range(4):
            x=55+10*j
            d.ellipse((x-2,24,x+2,28),fill=INK)
            d.line((x,29,x,33),fill=JADE if j%2 else COPPER,width=3)
            d.line((x-5,29,x+4,29),fill=WOOD)
    elif n==323:
        d.rounded_rectangle((149,91,187,101),2,fill="#b36c40",outline=INK)
        for u,v in ((156,94),(168,95),(180,94)):
            d.ellipse((u-5,v-9,u+5,v+2),fill="#fff5c9",outline=INK)
            d.polygon([(u-3,v-4),(u-1,v-7),(u+3,v-3),(u+1,v)],fill="#6ba255")
        d.line((150,96,186,96),fill=GOLD,width=2)
        papers(d,39,92,broad=True)
    elif n==327:
        if late:
            blueprint(d,86,101)
            blueprint(d,181,28)
        else:tackle(d,30,37)
    elif n==328:
        blueprint(d,54,29)
        lamp(d,41,103)
    elif n==336:samples(d,116,26,8)
