"""A legible service aisle and a destination woven into each Kalos centre."""
from math import sin,cos,pi
from PIL import ImageDraw
from .habitation import PALETTES,PALE,GOLD


def rondel(d,u,v,n,theme,r=14):
    ink,light,tone=theme[1],theme[3],theme[2]
    def disc(x,y,r,body,edge=None):
        d.ellipse((u+x-r,v+y-r,u+x+r,v+y+r),body,edge)
    def line(points,c=PALE,w=1):
        d.line([(u+x,v+y) for x,y in points],fill=c,width=w)
    def kite(points,c=GOLD):
        d.polygon([(u+x,v+y) for x,y in points],c,PALE)
    for s,c in [(r,ink),(r-1,GOLD),(r-3,ink),(r-4,tone)]:disc(0,0,s,c)
    if n==13:
        for x in (-5,0,5):
            line([(x,5),(x,-4)],PALE,3)
            kite([(x-2,-3),(x,-7),(x+2,-3)])
        line([(-6,5),(6,5)],GOLD,2)
    elif n==24:
        for x,y in ((-5,1),(0,-6),(5,-2)):
            kite([(x-2,5),(x-1,y),(x,y-2),(x+2,y+1),(x+2,5)])
    elif n==33:
        for s in range(4):
            a=s*pi/2+.4
            kite([(round(k*cos(a+b)),round(k*sin(a+b))) for k,b in ((1,0),(8,0),(8,.41),(4,.61))])
        disc(0,0,2,ink,PALE)
    elif n==40:
        for x,y in [(-4,3),(-1,6),(2,2),(5,5)]:
            line([(x,-5),(x,y),(x+1,y-1)],PALE,2)
        line([(-7,-5),(6,-5)],GOLD,2)
    elif n==47:
        kite([(-8,0),(-4,-4),(2,-3),(5,0),(2,3),(-4,4)])
        kite([(5,0),(8,-3),(8,3)])
        disc(-4,-1,1,ink)
    elif n==54:
        d.rectangle((u-7,v-4,u+7,v+5),GOLD,PALE)
        line([(-5,-6),(-1,-6)],PALE,2)
        disc(1,0,4,tone,ink)
        disc(1,0,2,PALE)
    elif n==75:
        line([(-3,-7),(3,-7),(2,-7),(2,-2),(7,5),(5,6),(-6,6),(-7,5),(-2,-2),(-2,-7)],PALE,2)
        line([(-3,3),(3,3)],GOLD,3)
    elif n==76:
        kite([(-8,-2),(0,-7),(8,-2)])
        for x in (-5,0,5):line([(x,-1),(x,5)],PALE,2)
        line([(-7,5),(7,5)],GOLD,2)
    elif n==159:
        for x in (-5,5):disc(x,2,3,tone,PALE)
        line([(-5,2),(-2,-3),(1,2),(4,-3),(5,2),(3,-5),(6,-5)],GOLD,2)
        line([(-4,-4),(-1,-4)],PALE)
    elif n==174:
        kite([(-5,5),(-2,-6),(2,-6),(5,5)])
        for y in (-5,-1,4):line([(-4,y),(4,y)],PALE,2)
        line([(-7,7),(7,7)],light)
    elif n==190:
        line([(-7,-4),(6,-7)],PALE)
        line([(0,-5),(0,-2)],GOLD,2)
        d.rounded_rectangle((u-5,v-2,u+5,v+6),2,light,PALE)
        line([(-3,1),(3,1)],ink,2)
    elif n==202:
        for x,y in ((0,-5),(-5,-1),(5,-1),(-3,4),(3,4)):disc(x,y,3,light,PALE)
        disc(0,0,3,GOLD,ink)
    elif n in (214,225):
        for j in range(6):
            a=j*pi/3
            point=lambda l,t:(round(l*sin(a+t)),round(l*cos(a+t)))
            if n==225:line([point(7,.34),point(5,0),point(7,-.34)])
            line([(0,0),point(9,0)],PALE,2 if n==225 else 1)
        disc(0,0,5 if n==214 else 2,GOLD if n==214 else light,PALE)
    elif n==234:
        for x,y in [(-6,-2),(-2,-5),(2,-5),(6,-2)]:disc(x,y,2,GOLD)
        disc(0,3,4,GOLD,PALE)
    elif n==244:
        kite([(-8,-4),(-3,0),(0,-6),(3,0),(8,-4),(5,5),(-5,5)])
        line([(-5,3),(5,3)],ink)
    elif n==359:
        d.ellipse((u+2,v-2,u+7,v+2),outline=PALE,width=2)
        d.rectangle((u-6,v-2,u+3,v+3),PALE)
        for x in (-4,0):line([(x,-4),(x+1,-6),(x,-7)],light)
        line([(-7,5),(6,5)],GOLD,2)
    elif n==10:
        d.rectangle((u-3,v-7,u+3,v-3),PALE)
        d.rounded_rectangle((u-5,v-4,u+5,v+6),2,"#63bec0",PALE)
        d.rectangle((u-1,v-2,u+1,v+4),PALE)
        d.rectangle((u-3,v,u+3,v+2),PALE)
    elif n==11:
        disc(0,0,7,"#d85753",PALE)
        d.pieslice((u-6,v-6,u+6,v+6),0,180,fill=PALE)
        line([(-7,0),(7,0)],ink,2)
        disc(0,0,3,ink)
        disc(0,0,2,PALE)
    elif n==12:
        disc(0,0,7,light,PALE)
        line([(0,-5),(0,0),(4,2)],ink,2)
        disc(0,0,1,GOLD)
    elif n==14:
        d.pieslice((u-6,v-6,u+6,v+6),180,360,fill=GOLD,outline=PALE)
        line([(-7,1),(7,1)],PALE,2)
        line([(-2,-7),(2,-7)],PALE,2)
        line([(-5,4),(5,4)],GOLD)
    elif n==15:
        line([(-3,3),(-3,-5),(5,-7),(5,2)],PALE,2)
        for i,j in ((-5,4),(3,2)):disc(i,j,2,GOLD,PALE)
    elif n==16:
        for s in [-1,1]:
            line([(0,6),(7*s,4),(7*s,-5),(0,-3),(0,6)],PALE,2)
            line([(2*s,0),(5*s,-1)],GOLD)
    else:raise ValueError(n)


def clinic(p,x,theme):
    from .island_care import service_inlay
    def draw(pic):
        d=ImageDraw.Draw(pic)
        # The adjacent exhibit rises into row 12. Keep its top visible.
        a=(x-6)*16+8;b=12*16+8
        for j,color in enumerate((PALETTES[1][1],PALETTES[1][3],PALETTES[1][2])):
            d.rounded_rectangle((a-8+j,b-7+j,a+8-j,b+7-j),2,fill=color)
        d.rectangle((a-4,b-3,a+4,b+1),outline=PALE)
        d.line((a-3,b+3,a+3,b+3),GOLD)
        service_inlay(d,[(x,14,PALETTES[0],"heart")])
        a=(x+7)*16;b=13*16+8
        d.arc((a-2,b-4,a+2,b+1),180,360,fill=PALE)
        d.rectangle((a-4,b-1,a+4,b+3),fill=PALE)
        d.line((a-2,b+2,a+2,b+2),PALETTES[2][2])
        # Place it south of the direct travel point. The arriving character
        # at row 15 does not cover the symbol, nor does the appraiser.
        rondel(d,x*16+8,17*16,p.data["kalos_zone"],PALETTES[theme])
        for side in (-1,1):
            for a in (2,3,4):
                i=x*16+8+a*side*16;j=13*16+8
                d.polygon([(i-3,j),(i,j-3),(i+3,j),(i,j+3)],PALE,PALETTES[theme][1])
    p.depth.append(draw)


def visitors(p):
    """The receiving carpet sits above the floor but below counters."""
    key=p.id[6:]
    def draw(pic):
        d=ImageDraw.Draw(pic)
        if key=="ambrette_aquarium":
            for y in (20,22):
                u=19*16+8;v=y*16
                pts=[(u-19,v),(u-11,v-5),(u,v-5),(u+8,v),(u,v+5),(u-11,v+5)]
                d.polygon(pts,"#67b6ac",PALE)
                d.polygon([(u+8,v),(u+16,v-5),(u+16,v+5)],GOLD,PALE)
                d.ellipse((u-13,v-2,u-10,v+1),"#315268")
            for i in range(7):
                x=5*16+i*14
                d.line((x,194,x+7,187,x+14,194),"#9fdfd6",2)
        elif key=="ambrette_fossil_lab":
            # A single ammonite spiral indicates the restoration bay.
            u=15*16+6;v=13*16+1
            pts=[]
            for i in range(72):
                r=i*.26;t=i*pi/15
                a=u+round(r*cos(t));b=v+round(r*sin(t))
                if i>44 and i%3==0:
                    d.line((a,b,u+int((r+3)*cos(t+.07)),v+int((r+3)*sin(t+.07))),GOLD,2)
                pts.append((a,b))
            d.line(pts,PALE,2)
            for j in (20,22,24):
                a=10*16+8;b=j*16
                d.line((a-5,b+2,a,b-2,a+5,b+2),"#a0d4bb",2)
        elif key=="battle_chateau":
            u=13*16+8;v=10*16
            for s in (-1,1):
                for j in range(6):
                    x=u+(27+6*j)*s
                    d.line((x,v+5,x+6*s,v-1),GOLD,2)
                    d.line((x,v+5,x+5*s,v+10),GOLD,2)
            rondel(d,u,v,244,PALETTES[0],26)
            for x in (u-65,u+65):
                for y in (v-43,v+43):
                    d.polygon([(x-4,y),(x,y-5),(x+4,y),(x,y+5)],PALE,GOLD)
    p.depth.append(draw)


def reception_halls(p):
    from .maisons import INNS
    key=p.id[6:]
    room=p.data.get("kalos_zone")
    if room in (15,105,122,136,137,138,144,145,150):
        p.depth.append(lambda pic:details(ImageDraw.Draw(pic),room,p.palette))
    def apply(pic):
        d=ImageDraw.Draw(pic)
        def emblem(x,y,n,r=14,ink=None):
            rondel(d,round(x*16+8),round(y*16+8),n,p.palette if ink is None else PALETTES[ink],r)
        if room in INNS:
            emblem(14,11.4,{17:12,25:24,41:40,51:47,161:159,194:190}[room],16)
        elif key=="hotel":
            emblem(36,35,244,22)
            for x in (36*16-16,36*16+31):
                for j in range(3):
                    v=16*37+j*7
                    d.polygon([(x,v-3),(x+2,v),(x,v+3),(x-2,v)],GOLD,PALE)
        elif key=="shabboneau_castle":
            emblem(16.5,20.5,12,22,3)
            for x in (9,25):
                for j in range(3):
                    a=x*16+8;b=295-j*14
                    d.line((a-7,b+3,a,b-2,a+7,b+3),"#e2c189",2)
        elif key=="palace":
            for x,n in [(22,14),(32,15),(58,16),(68,76)]:
                emblem(x,12,n,15)
            emblem(45,12,244,26)
            for s in (-1,1):
                x=45*16+8+s*20
                for v in range(242,392,28):
                    d.line((x,v-3,x+s*4,v,x,v+3,x-s*4,v,x,v-3),GOLD)
        elif key in ("zone_9","zone_10","zone_11"):
            n=int(key[5:])
            emblem(7,8,n if n!=9 else 202,13)
            if n==9:return
            for i,c in enumerate(("#d8545e","#57a8be","#e8ab46")):
                x=16*10+7+i*9;v=7*16+5
                if n==10:
                    d.rectangle((x-2,v-6,x+2,v-4),"#ffeca2","#6b574d")
                    d.rectangle((x-3,v-4,x+3,v+2),c,"#424562")
                    d.line((x-1,v-3,x-1,v),PALE)
                else:
                    d.ellipse((x-4,v-5,x+4,v+3),PALE,"#69454d")
                    d.pieslice((x-3,v-4,x+3,v+2),180,360,fill=c)
                    d.line((x-3,v-1,x+3,v-1),"#455067")
                    d.point((x,v-1),PALE)
        elif key=="sycamore_lab_lobby":
            emblem(14,11,75,19)
        elif key=="sycamore_lab_2f":
            for n,x in enumerate((8,14,20)):
                emblem(x,7.5,(76,47,24)[n],12,(1,2,5)[n])
        elif key=="sycamore_lab":
            u=15*16+8;v=10*16
            for i in range(3):
                a=2*pi*i/3
                pts=[]
                for j in range(49):
                    t=j*pi/24
                    x=31*cos(t);y=10*sin(t)
                    pts.append((u+round(x*cos(a)-y*sin(a)),v+round(x*sin(a)+y*cos(a))))
                d.line(pts,("#b3e097","#ffb681","#89cbe8")[i],2)
                x,y=pts[2]
                d.ellipse((x-3,y-3,x+3,y+3),GOLD,PALE)
            d.ellipse((u-5,v-5,u+5,v+5),GOLD,PALE)
    if room in INNS or key in ("hotel","shabboneau_castle","palace","zone_9","zone_10","zone_11",
                                "sycamore_lab_lobby","sycamore_lab_2f","sycamore_lab"):
        p.depth.append(apply)


def details(d,n,theme):
    ink="#3e3b51"
    def star(x,y,c,r=3):
        d.ellipse((x-r,y-r,x+r,y+r),c,ink)
        d.line((x-1,y-1,x+1,y-1),PALE)
    def flower(x,y,c,size=3):
        for i in range(5):
            a=i*2*pi/5
            u=x+round(size*cos(a));v=y+round(size*sin(a))
            d.ellipse((u-size,v-size,u+size,v+size),c,theme[1])
        d.ellipse((x-size,y-size,x+size,y+size),GOLD,PALE)
    if n==15:
        rondel(d,152,208,12,theme,21)
        for side in (1,-1):
            u=152+side*27
            for v in (199,208,217):d.line((u,v,u+side*4,v-3),"#e6cd7e",2)
    elif n==105:
        # The alpine room is followed by the changing sky on the next floor.
        u=520;v=266
        d.ellipse((u+4,v-22,u+20,v-6),GOLD,PALE)
        for x,z,c in [(-23,14,"#a2c8b3"),(17,11,"#7da0b3"),(-4,21,"#9bb39f")]:
            y=v+12-z
            d.polygon([(u+x-z,v+12),(u+x,y),(u+x+z,v+12)],c,PALE)
            d.polygon([(u+x-7,y+7),(u+x,y),(u+x+8,y+8),(u+x+2,y+5),(u+x-2,y+8)],PALE)
        for y,w in [(16,21),(19,12)]:d.line((u-w,v+y,u+w,v+y),GOLD)
    elif n==122:
        for x,y,c in [(99,169,"#ff9766"),(113,170,"#bb88cb"),(105,165,"#f25f5c")]:
            star(x,y,c,6)
        d.polygon([(105,161),(109,156),(116,156),(114,160)],"#91cd76",PALE)
        for x in (74,154):
            for j in range(3):star(x+6*j,114,("#f0655d","#f3ad47","#7ab979")[j])
    elif 136<=n<=138:
        # Two stair approaches. The same number of gold stitches as
        # the floor number, plus each story's named flower.
        c=("#e86767","#7bc0e9","#ba8ed7")[n-136]
        for x in (337,415):
            for i in range(n-134):
                u=x+7*i-round(3.5*(n-135))
                d.polygon([(u,140),(u+2,144),(u,148),(u-2,144)],GOLD,PALE)
        for v in (201,260,448):
            if n==136:
                flower(376,v,c,6)
                d.arc((372,v-4,380,v+4),15,256,theme[1],2)
            if n==137:
                for x,y in [(0,-5),(-5,2),(5,2),(0,7)]:flower(376+x,v+y,c,3)
            if n==138:
                d.line((368,v-9,376,v-6,384,v-9),"#b9d572",2)
                for j in range(3):
                    for i in range(3-j):star(370+i*6+j*3,v+j*6-4,c)
    elif n==144:
        # Film feed, developer and newly printed strips.
        d.rectangle((100,136,139,147),"#84684f",ink)
        d.rectangle((102,137,137,143),"#544555",GOLD)
        for x in (107,116,125):d.rectangle((x,139,x+5,145),"#c0d8d7",ink)
        d.polygon([(109,144),(131,144),(128,150),(106,150)],PALE,ink)
        d.line((111,148,123,148),theme[1])
    elif n==145:
        # A rinsing tray, tower negative, red safelight and clips,
        # all within the counter's existing footprint.
        d.rectangle((114,83,157,101),"#653e4a",ink)
        d.rectangle((116,85,155,99),"#9c6257","#e9a672")
        d.rectangle((124,86,147,99),"#bec9c4","#e6dfbd")
        d.polygon([(130,97),(134,92),(135,87),(137,87),(138,92),(142,97)],ink)
        d.line((131,94,141,94),"#7d6171",2)
        for x in range(119,155,8):d.line((x,97,x+4,98),"#efc89e")
        d.line((84,101,110,99),ink)
        for x in (84,93,102):
            d.rectangle((x,101,x+6,109),ink,"#c6bea7")
            d.line((x+2,106,x+4,104),"#be8774")
            d.line((x+3,99,x+3,102),GOLD,2)
        x=168;y=158
        for r,c in ((7,ink),(6,"#ad3c42"),(4,"#ff5950"),(2,"#ffb555")):
            d.ellipse((x-r,y-r,x+r,y+r),c)
        d.line((x-7,y+7,x+7,y+7),ink,3)
    elif n==150:
        for i,(x,y) in enumerate([(3,5),(6,5),(9,5),(14,5),(3,8),(5,8),(12,7),(13,7),(4,10),(14,12),(5,12)]):
            flower(x*16+8,y*16-3,("#f47872","#79c7e0","#f7bd88","#ef90ba")[i%4])
        flower(136,136,"#f0828b",6)
