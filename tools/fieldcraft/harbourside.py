"""Five usable piers, all with the same harbour wall and depth convention.

The outside rails end at the actual landing or ferry. Blocking furniture
occupies non-walkable cells, including the isolated seats on pier one.
"""
from PIL import Image,ImageDraw,ImageFilter,ImageChops

from .tiles import speckle
from .shipyard import lifering
from .sidewalks import blossom
from .relic import start
from .boulevard import texture

NAVY="#2c425e"
INK="#364463"
SHADE="#52758b"
BLUE="#4f8cac"
GLASS="#70c3cd"
GOLD="#ffcd65"
CREAM="#fff0be"
FOAM="#e8ffef"
WOOD="#926052"
ROPE="#deab6b"
PALE="#d6e2dd"
METAL="#8199ac"
LANE={36:("#ab693d","#d69241","#ffc95d"),37:("#364c80","#4882b0","#76b9dc"),
      38:("#2a574f","#3f907d","#95c9a5"),39:("#a06c48","#d7973b","#fad56e"),
      40:("#7b414c","#bf544e","#f8805e")}


def water(pic,n):
    d=ImageDraw.Draw(pic)
    w,h=pic.size
    d.rectangle((0,0,w,h),fill="#3777a4")
    for y in range(-16,h,16):
        for x in range(-62,w,48):
            k=speckle(x,y,n)
            a=x+k%47;b=y+(k>>8)%13
            l=12+(k>>4)%31
            d.line((a,b,a+5,b-2,a+l,b-2,a+l+4,b),width=4,fill="#4387b2")
            d.line((a+5,b-3,a+11,b-3),fill="#68acbf",width=2)
            d.line((a+l+2,b+2,a+15+l,b+2),fill="#316fa0",width=2)
            if k%13==1:
                d.line((a+5,b-5,a+5,b-1),fill=FOAM)
                d.line((a+3,b-3,a+7,b-3),fill=FOAM)
    # The town embankment rises two stone courses above the landing.
    if n in (37,38,39):
        west=n==39
        for x in range(w):
            t=22 if n==38 else 51
            q=((x if west else w-x)-190)
            if n==38:q=min(x,w-x)-115
            y=t+round(.0014*min(q,0)**2)
            for i,c in ((15,"#459abe"),(10,"#75c5d6"),(7,FOAM),(4,NAVY),(2,SHADE),
                        (-4,METAL),(-5,NAVY),(-13,PALE),(-15,METAL),(-20,"#696d7d")):
                d.line((x,0,x,y+i),fill=c)
            if x%20==0:d.line((x,y-12,x,y-6),fill=SHADE)
    if n==40:
        for x,c in ((25,"#7bc6d1"),(20,FOAM),(18,INK),(14,SHADE),(11,PALE),(7,METAL),(3,"#696d7d")):
            d.rectangle((0,0,x,h),fill=c)
        for y in range(0,h,16):d.line((7,y,17,y),fill=SHADE)
    if n==36:
        rim=[(347,0),(386,31),(446,51),(460,85),(530,97),(564,127),(593,248),(656,299)]
        for width,c in ((36,GLASS),(32,FOAM),(29,NAVY),(26,SHADE),(21,PALE),(17,METAL),(9,"#757985")):
            d.line(rim,fill=c,width=width,joint="curve")
            d.polygon([*rim,(659,0)],fill=c)
        for u in range(414,605,29):d.line((u,32,u+13,36),fill="#efcb76",width=3)
        for x in range(451,585,17):
            d.rectangle((x,44,x+16,58),fill=SHADE,outline=NAVY)
            d.line((x+1,45,x+15,45),fill=PALE,width=2)


def lifeboat(d,x,y,c):
    d.rounded_rectangle((x-6,y-16,x+6,y+16),5,fill=c,outline=NAVY,width=2)
    d.rounded_rectangle((x-3,y-10,x+3,y+11),3,fill=CREAM,outline=WOOD)
    for v in (-6,0,6):d.line((x-4,y+v,x+4,y+v),fill=NAVY,width=2)


def vessel(n,late):
    """Paint from the keel out so the same ship can face a sloping berth."""
    r,h={36:(36,157),37:(37,174),38:(35,180),39:(77,528),40:(32,166)}[n]
    ink,body,tint=LANE[n]
    if n==38 and not late:ink,body,tint="#33364e","#565767","#929698"
    out=Image.new("RGBA",(2*r+28,h+32))
    d=ImageDraw.Draw(out);u=r+14
    def outline(k):
        t=12+k;b=h+12-k;w=r-k
        return [(u-w+8,t),(u+w-8,t),(u+w,t+8),(u+w,b-r-9),(u+w-3,b-r//2-9),
                (u+w-12,b-r//3-3),(u+3,b),(u-3,b),(u-w+12,b-r//3-3),
                (u-w+3,b-r//2-9),(u-w,b-r-9),(u-w,t+8)]
    for k,tone in [(-8,"#4d97b5"),(-5,"#7fcad7"),(-3,FOAM),(-1,NAVY),(1,ink),
                   (4,body),(6,PALE),(8,NAVY),(9,tint)]:
        d.polygon(outline(k),fill=tone)
    for x in (-r+6,r-6):
        for y in range(29,h-r-2,22):d.line((u+x-2,y,u+x+1,y),fill=INK,width=2)
    for i in range(-r+13,r-12,6):
        d.line((u+i,25,u+i,h-27),fill=body)
    for x in (u-r+16,u+r-16):
        d.ellipse((x-4,27,x+4,35),fill=NAVY,outline=PALE)
        d.line((x-2,29,x+2,29),fill=METAL)
    def salon(v,z,w):
        d.rounded_rectangle((u-w-2,v,u+w+2,z+8),7,fill=ink,outline=INK)
        d.rounded_rectangle((u-w,v,u+w,z+4),6,fill=PALE,outline=INK)
        for a in range(u-w+3,u+w-6,7):
            d.rectangle((a,z-8,a+5,z),fill=INK)
            d.rectangle((a+1,z-6,a+4,z-2),fill=GLASS)
            d.line((a+1,z-4,a+3,z-6),fill=FOAM)
        d.rounded_rectangle((u-w,v-8,u+w,z-11),5,fill="#f1ecce",outline=INK)
        d.line((u-w+3,v-6,u+w-4,v-6),fill=FOAM,width=2)
        d.line((u-w+2,z-13,u+w-3,z-13),fill=body,width=3)
    def stack(v,r):
        d.rounded_rectangle((u-r,v-r+5,u+r,v+r+6),5,fill=ink,outline=INK)
        d.rounded_rectangle((u-r,v-r,u+r,v+r),6,fill=body,outline=INK,width=2)
        d.rounded_rectangle((u-r+4,v-r+3,u+r-4,v+r-3),5,fill="#343647",outline=GOLD)
        for j in range(u-r+9,u+r-5,5):d.line((j,v-r+6,j,v+r-6),fill="#696e77",width=2)
    if n==39:
        salon(48,446,47)
        for side in (-1,1):
            x=u+side*57
            for j in (102,147,192,237,282,327,372):
                lifeboat(d,x,j,"#dd7949")
                d.line((x-7,j+20,x+7,j+20),fill=FOAM)
            for y in range(63,417,13):
                d.ellipse((u+side*41-3,y,u+side*41+3,y+6),fill=BLUE,outline=INK)
        d.rounded_rectangle((u-34,71,u+34,409),12,fill=tint,outline=INK)
        for j in (117,335):
            d.rounded_rectangle((u-25,j-34,u+25,j+34),6,fill=METAL,outline=NAVY)
            for z in range(j-30,j+28,11):
                d.rectangle((u-20,z,u+20,z+7),fill=GLASS,outline=SHADE)
                d.line((u-19,z+1,u+19,z+1),fill=FOAM)
        for v in (183,255):
            d.rounded_rectangle((u-25,v-24,u+25,v+29),8,fill=FOAM,outline=SHADE)
            stack(v,19)
        salon(394,432,38)
        for x in (-26,-13,0,13,26):d.ellipse((u+x-3,458,u+x+3,464),fill=SHADE)
        for v in (49,406):lifering(d,u,v)
    else:
        salon(49,h-42,r-14)
        if n==36:
            stack(67,10)
            for x in (-13,13):lifering(d,u+x,93)
        if n==37:
            d.rounded_rectangle((u-17,47,u+17,111),4,fill=body,outline=INK)
            for y in range(52,109,10):
                for a in (-14,1):
                    d.rectangle((u+a,y,u+a+13,y+6),fill=GLASS,outline=INK)
                    d.line((u+a+2,y+3,u+a+7,y+1),fill=FOAM)
        if n==38:
            for sx in (-1,1):
                for v in (70,112):lifeboat(d,u+sx*12,v,tint)
            stack(89,7)
        if n==40:
            for j in range(5):
                d.rectangle((u-12,50+6*j,u+12,54+6*j),fill=METAL,outline=NAVY)
            lifering(d,u,97)
        # A mast and a small signal pennant.
        d.line((u,h-16,u,h-41),fill=INK,width=3)
        d.line((u,h-17,u,h-40),fill=PALE)
        d.polygon([(u+1,h-40),(u+13,h-36),(u+1,h-31)],fill="#ef6c53",outline=INK)
    return out


def moored(pic,n,late):
    u,v,angle={36:(257,170,151),37:(147,189,0),38:(119,161,0),39:(432,238,0),
               40:(213,401 if late else 376,90)}[n]
    boat=vessel(n,late)
    if angle:boat=boat.rotate(angle,resample=Image.Resampling.NEAREST,expand=True)
    pic.alpha_composite(boat,(u-boat.width//2,v-boat.height//2))


def post(d,u,v):
    d.ellipse((u-5,v-1,u+6,v+3),fill=SHADE)
    d.rectangle((u-4,v-10,u+4,v+1),fill=METAL,outline=INK)
    d.line((u-2,v-8,u-2,v-1),fill=PALE,width=2)
    d.ellipse((u-5,v-12,u+5,v-7),fill=PALE,outline=INK)


def lamp(d,u,v):
    post(d,u,v)
    d.line((u,v-8,u,v-35),fill=INK,width=5)
    d.line((u-1,v-11,u-1,v-34),fill=GLASS)
    d.line((u-13,v-34,u+13,v-34),fill=INK,width=3)
    for i in (-1,1):
        x=u+10*i
        d.rectangle((x-4,v-33,x+4,v-22),fill=GOLD,outline=INK,width=2)
        d.line((x-1,v-31,x-1,v-25),fill=FOAM,width=2)
        d.polygon([(x-5,v-32),(x,v-37),(x+5,v-32)],fill=SHADE,outline=NAVY)


def planter(d,u,v,tone):
    d.rounded_rectangle((u-7,v-7,u+7,v+4),2,fill=WOOD,outline=INK)
    d.line((u-6,v,u+6,v),fill=ROPE,width=2)
    for i in range(-1,2):
        x=u+i*4
        d.ellipse((x-3,v-12,x+4,v-5),fill="#408768",outline="#355861")
        blossom(d,x,v-10+abs(i),tone)


def crossing(d,x1,x2,v):
    d.rectangle((x1,v-10,x2,v+10),fill=WOOD,outline=INK)
    for x in range(x1+1,x2-2,4):
        d.line((x,v-9,x,v+9),fill=ROPE,width=3)
        d.line((x+1,v-9,x+1,v+9),fill=CREAM)
    for j in (-10,10):
        d.line((x1,v+j,x2,v+j),fill=NAVY,width=3)
        d.line((x1,v+j-1,x2,v+j-1),fill=PALE)
        for x in range(x1,x2,13):d.line((x,v+j,x,v+j-5),fill=INK,width=2)


def rope(d,x,y,b,k):
    centers=list(range(y,b-7,44))+[b]
    for a,z in zip(centers,centers[1:]):
        if a+6<k<z+6:continue
        for offset,c in ((1,NAVY),(0,CREAM)):
            d.line((x,a-6+offset,x+1,(a+z)//2-2+offset,x,z-6+offset),fill=c,width=2)
    for i,v in enumerate(centers):
        if abs(v-k)<13:continue
        post(d,x,v)
        if i%3==1:lifering(d,x,v-5)



def walk(pic,p,n,late):
    # Ordinary landings follow the ambient passengers and shops, with
    # separately blocked seats, flower boxes and lamps.
    l,t,r,b={37:(13,4,22,23),38:(11,2,20,26),39:(9,4,18,25)}[n]
    a,h,z,end=l*16,t*16,(r+1)*16-1,(b+1)*16-1
    c=(a+z)//2
    color,mid,accent=LANE[n]
    d=ImageDraw.Draw(pic)
    for offset,v,ink in ((13,28,"#2d658d"),(10,24,"#79beca"),(8,21,FOAM),(7,18,NAVY),
                         (5,16,SHADE),(4,9,METAL),(1,3,NAVY)):
        d.rounded_rectangle((a-offset,h-15,z+offset,end+v),9,fill=ink)
    for u in range(a+5,z,35):
        d.line((u,end+10,u,end+25),fill=INK,width=7)
        d.line((u-2,end+11,u-2,end+24),fill=METAL,width=2)
    deck=Image.fromarray(texture("pavers",z-a+1,end-h+1,n))
    pic.paste(deck,(a,h))
    # Alternate plain paving and inset timber. Lines never cut across
    # the landing to the ship or across a seat.
    k=c-33
    path=Image.fromarray(texture("teak" if n==37 else "promenade" if n==38 else "quay",68,end-h,n))
    pic.paste(path,(k,h))
    for i in (-1,1):
        for j,tone in ((33,NAVY),(34,mid),(36,CREAM),(37,SHADE)):
            u=c+j*i
            d.line((u,h,u,end),fill=tone,width=2)
        for v in range(h+10,end-25,24):
            u=c+35*i
            d.rectangle((u-2,v,u+2,v+3),fill=GOLD,outline=INK)
    for v in (h+58,end-50):
        d.polygon([(c,v-21),(c+21,v),(c,v+21),(c-21,v)],fill=mid,outline=INK)
        for radius,tone in ((13,CREAM),(11,color),(9,accent)):
            d.ellipse((c-radius,v-radius,c+radius,v+radius),fill=tone)
        d.polygon([(c-3,v+2),(c,v-9),(c+4,v-1),(c,v+9)],fill=FOAM,outline=NAVY)
    for v in range(h-16,h,4):
        d.line((a,v,z,v),fill=NAVY,width=4)
        d.line((a,v-1,z,v-1),fill=PALE,width=2)
    # Truthful gaps: only the two designated steps lead back to town.
    for i in range(l,r+1):
        u=i*16
        if (i,t-1) in p.ports:continue
        d.rectangle((u,h-13,u+15,h-1),fill=SHADE,outline=INK)
        d.line((u+1,h-10,u+14,h-10),fill=PALE,width=2)
    for v,tone in ((end+2,NAVY),(end+4,PALE),(end+14,NAVY)):
        d.line((a,v,z,v),fill=tone,width=2)
    for u in (a+4,c-32,c+32,z-4):post(d,u,end+7)
    ropes={37:(165,-1),38:(-1,-1),39:(-1,264)}
    rope(d,a-2,h+4,end+1,ropes[n][0])
    rope(d,z+2,h+4,end+1,ropes[n][1])
    # Two or more consecutive blocked cells form a true wooden bench.
    seats={37:[(21,8,10),(21,16,18)],38:[(19,9,13),(12,19,23),(19,19,23)],39:[(10,10,12),(10,18,20)]}[n]
    used=set()
    for x,y,last in seats:
        u=x*16+8
        lo=y*16;hi=last*16+15
        d.rounded_rectangle((u-6,lo,u+7,hi),3,fill=WOOD,outline=NAVY)
        for i in (-4,0,4):
            d.line((u+i,lo+2,u+i,hi-4),fill=ROPE,width=3)
            d.line((u+i,lo+2,u+i,hi-4),fill=CREAM)
        for v in (lo+3,hi-5):d.line((u-6,v,u+7,v),fill=INK,width=3)
        used.update((x,j) for j in range(y,last+1))
    for j in range(t,b+1):
        for i in range(l,r+1):
            if p.dry[j,i] or (i,j) in used:continue
            u=i*16+8;v=j*16+10
            if i in (l,r) and (j-t)%9==2:lamp(d,u,v)
            elif n==38 and 14<=i<=17 and j==25:
                d.rectangle((u-8,v-9,u+7,v+4),fill=WOOD,outline=NAVY)
                for off in (-7,-3,1):d.line((u-7,v+off,u+7,v+off),fill=ROPE,width=2)
            else:planter(d,u,v,(n+(j//7))%5)
    if n==37:
        d.rectangle((a-19,157,a+1,181),fill=METAL,outline=NAVY)
        post(d,a-15,149)
        d.line((a-14,145,a-42,116),fill=CREAM,width=2)
        d.line((a-1,222,a-50,240),fill=CREAM,width=2)
    if n==38:
        for v in (98,211):d.line((a-3,v,a-34,v+22),fill=CREAM,width=2)
    if n==39:
        crossing(d,z-3,371,264)
        for u in (z+5,z+27):
            d.rectangle((u-4,235,u+4,253),fill=INK)
            d.rectangle((u-3,236,u+3,244),fill=GOLD)
            d.line((u-3,238,u+3,238),fill=FOAM)
        for v in (127,343):
            d.line((z-1,v,367,v-28),fill=NAVY,width=4)
            d.line((z-1,v,367,v-28),fill=CREAM,width=2)


def slant(pic,p):
    """A sloping quay with no invisible square wall at the river edge.
    Keep the centre of each actual step pixel aligned with the stairs."""
    mask=Image.fromarray(p.dry.astype("uint8")*255).resize(pic.size,Image.Resampling.NEAREST)
    cut=mask.filter(ImageFilter.GaussianBlur(7)).point(lambda a:255 if a>=105 else 0)
    lift=ImageChops.lighter(mask.filter(ImageFilter.MinFilter(9)),cut)
    for width,dy,c in ((25,21,GLASS),(23,17,FOAM),(21,15,NAVY),(17,12,SHADE),
                       (17,5,METAL),(15,2,NAVY),(11,1,PALE),(7,0,METAL)):
        pic.paste(c,(0,dy,pic.width,pic.height+dy),lift.filter(ImageFilter.MaxFilter(width)))
    base=Image.fromarray(texture("pavers",pic.width,pic.height,35))
    d=ImageDraw.Draw(base)
    for size,c in ((90,SHADE),(87,CREAM),(82,WOOD),(76,"#8c7670"),(74,"#b7825f")):
        d.line((503,76,312,387),fill=c,width=size)
    for k in range(-5,37):
        u=round(503-k*6.8);v=round(76+k*11.1)
        d.line((u-31,v-19,u+31,v+19),fill=WOOD,width=2)
        d.line((u-31,v-18,u+31,v+20),fill=ROPE,width=1)
        for s in (-1,1):
            d.rectangle((u+s*27-1,v+s*16-1,u+s*27+1,v+s*16+1),fill=CREAM,outline=WOOD)
    pic.paste(base,(0,0),lift)
    d=ImageDraw.Draw(pic)
    # Actual approach to town comes from above the right-hand tip.
    for x,y in ((431,56),(564,97)):
        post(d,x,y)
        d.line((x+1,y-11,x+6,y-11),fill=GOLD)
    d.polygon([(420,59),(457,59),(484,89),(447,89)],fill=SHADE,outline=NAVY)
    d.line((421,61,464,61,486,88),fill=PALE,width=2)
    d.rectangle((469,58,532,99),fill=SHADE,outline=NAVY)
    for i in range(8):
        v=67+i*4
        d.line((482,v,522,v),fill=INK,width=4)
        d.line((482,v-1,523,v-1),fill=PALE,width=2)
    for x in (477,527):
        d.line((x,67,x,100),fill=NAVY,width=5)
        d.line((x-1,68,x-1,99),fill=PALE)
        lamp(d,x,102)
    post(d,414,78)
    for a,b in [((402,65),(346,170)),((316,215),(263,312)),((518,164),(363,399)),
                ((270,342),(355,395))]:
        count=1+round(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/43)
        points=[(round(a[0]+(b[0]-a[0])*k/count),round(a[1]+(b[1]-a[1])*k/count)) for k in range(count+1)]
        d.line(points,fill=NAVY,width=4)
        d.line([(x,y-1) for x,y in points],fill=PALE,width=2)
        for j,(u,v) in enumerate(points):
            post(d,u,v+7)
            if j==1:lifering(d,u,v+3)
    crossing(d,263,320,200)
    for q in ((359,132,312,123),(303,237,245,221)):
        d.line(q,fill=NAVY,width=4)
        d.line(q,fill=ROPE,width=2)


def service(pic,p,late):
    d=ImageDraw.Draw(pic)
    for k,v,c in ((4,14,"#74c7ce"),(2,11,FOAM),(0,10,NAVY),(2,7,METAL),(-1,1,INK)):
        d.rounded_rectangle((14,126-k,272+k,320+v),4,fill=c)
    if late:
        d.rectangle((144,253,321,370),fill=SHADE,outline=NAVY,width=3)
        for v in (256,352):
            d.line((264 if v==256 else 144,v,316,v),fill=GOLD,width=3)
            d.line((265 if v==256 else 144,v+4,317,v+4),fill=INK,width=2)
        pic.paste(Image.fromarray(texture("slate",176,96,113)),(144,256))
        d.rectangle((268,247,295,327),fill=NAVY,outline=GOLD,width=2)
        for j in range(250,325,7):d.line((272,j,290,j),fill=SHADE,width=2)
        d.rounded_rectangle((282,268,304,291),6,fill=INK,outline=PALE)
        for x in (286,302):d.rectangle((x,268,x+2,289),fill=ROPE)
        d.line((316,256,316,351),fill=PALE,width=3)
        for i in range(6):
            d.line((145,319+3*i,192,319+3*i),fill=NAVY,width=3)
            d.line((145,318+3*i,192,318+3*i),fill=PALE)
        d.line((194,318,267,318),fill=NAVY,width=4)
        d.line((194,316,267,316),fill=GOLD,width=2)
    pic.paste(Image.fromarray(texture("pavers",240,192,100)),(32,128))
    pic.paste(Image.fromarray(texture("slate",240,104,223)),(32,172))
    for v in (137,295):
        for x,z in ((35,266),) if v==137 or not late else ((35,136),(197,260)):
            for i in range(x,z-7,12):
                d.line((i,v,i+8,v),fill=INK,width=7)
                d.line((i,v+3,i+6,v-3),fill=GOLD,width=3)
    for v in (174,273):
        d.line((32,v,268,v),fill=CREAM,width=2)
    for u in range(48,265,26):d.line((u,222,u+10,222),fill=GOLD,width=3)
    for j in range(129,319,4):
        d.line((14,j,31,j),fill=NAVY,width=4)
        d.line((14,j,31,j),fill=PALE,width=2)
    for i in range(8,20):
        if (1,i) in p.ports:continue
        d.line((29,i*16,29,i*16+15),fill=INK,width=5)
    for x in (2,4,16):
        if not p.dry[8,x]:lamp(d,x*16+8,141)
    for x in (4,16):
        if not p.dry[19,x]:post(d,x*16+8,314)
    for x,a in ((127,155),(231,248)):
        y=351 if late and x>=150 else 319
        v=378 if late else 353
        d.line((x,y,a,v),fill=NAVY,width=4)
        d.line((x,y-1,a,v-1),fill=ROPE,width=2)
        post(d,x,y)
    freight(d,late)


def make(p):
    n=p.data["unova_zone_id"]
    late=p.region=="b2"
    spawn={36:(22,12),37:(15,9),38:(16,9),39:(16,13),40:(11,17) if late else (11,12)}
    start(p,spawn[n])
    p.art["field_framing"]={"zoom":1.39 if n!=40 else 1.29}
    def paint(pic):
        water(pic,n)
        moored(pic,n,late)
        if n==36:slant(pic,p)
        elif n==40:service(pic,p,late)
        else:walk(pic,p,n,late)
    p.depth.append(paint)



def freight(d,late):
    from .galactic import cargo
    # The freight apron is beyond the existing safety stripe. Crates
    # never occupy a passable tile or the later stair to the channel.
    d.rounded_rectangle((77,75,229,135),4,fill=INK)
    d.rectangle((79,78,227,126),fill=METAL,outline=PALE)
    for i in range(82,224,8):
        d.line((i,80,i,126),fill=SHADE)
        d.line((i+1,79,i+1,126),fill=PALE)
    for u in (82,173,205):post(d,u,85)
    cargo(d,6,6,3 if late else 2,c=GOLD)
    cargo(d,6,7,3,c="#bce9c2")
    cargo(d,9,7,1,c=GOLD)
    # A service crane faces the water above the unbroken crash barrier.
    for x in (181,209):
        d.rectangle((x-6,87,x+6,125),fill=INK)
        d.line((x,90,x,122),fill=GOLD,width=6)
        d.rectangle((x-8,118,x+8,126),fill=SHADE,outline=INK)
    d.line((184,112,209,93),fill=INK,width=8)
    d.line((184,112,209,93),fill=ROPE,width=4)
    d.rectangle((170,77,227,91),fill=ROPE,outline=INK,width=2)
    d.polygon([(197,77),(201,12),(216,12),(219,77)],fill=GOLD,outline=INK)
    for v in (21,38,55):
        d.line((201,v,215,v+12),fill=WOOD,width=3)
        d.line((214,v,201,v+12),fill=WOOD,width=2)
    for tip,c in ((0,INK),(1,PALE)):
        d.line((206+tip,14,305,49+tip),fill=c,width=2)
    d.rectangle((168,46,318,60),fill=GOLD,outline=INK,width=2)
    for x in range(172,305,12):
        d.polygon([(x,49),(x+10,49),(x+5,57)],fill=INK)
    d.rectangle((166,58,197,80),fill=GOLD,outline=NAVY,width=2)
    for x in (170,182):
        d.rectangle((x,61,x+10,72),fill=BLUE,outline=INK)
        d.line((x+3,69,x+7,63),fill=GLASS,width=2)
    for x in (299,309):
        d.line((x,60,x,98),fill=NAVY,width=2)
    d.rectangle((295,88,312,98),fill=ROPE,outline=INK)
    d.arc((298,95,311,109),-38,216,fill=INK,width=3)
