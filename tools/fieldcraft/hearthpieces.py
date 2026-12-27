"""Small, readable props tied to the local notes in Unova."""
from .habitation import INK,PALE,GOLD,WOOD,PALETTES
from .hallmarks import rondel


def papers(d,u,v,tag="#cd6853",broad=False):
    w=8 if broad else 5
    d.rectangle((u-w,v-5,u+w,v+4),fill="#fce5b1",outline=WOOD)
    d.line((u,v-4,u,v+3),fill="#dba873")
    for s in (1,-1):
        for i in (-3,0,2):
            d.line((u+s*2,v+i,u+s*(w-2),v+i),fill="#b89367")
    d.rectangle((u+1,v-4,u+2,v),fill=tag)


def hearth(d,x):
    u=x*16;v=32
    d.rectangle((u,v-9,u+31,v+14),fill="#966052",outline=INK)
    for i in (1,25):
        for j in (-6,0,6):
            d.rectangle((u+i,v+j,u+i+5,v+j+5),fill="#ba7352",outline=WOOD)
    d.rectangle((u,v-12,u+31,v-7),fill="#edab65",outline=INK)
    d.rectangle((u+7,v-6,u+24,v+11),fill="#44323d",outline=WOOD)
    for j,h in ((10,6),(16,14),(21,9)):
        d.polygon([(u+j-3,40),(u+j-1,40-h),(u+j+3,40),(u+j,42)],"#e36143")
        d.line((u+j,40,u+j,39-h//2),fill=GOLD,width=2)
    for j in (5,11):
        d.rectangle((u+j,18,u+j+4,23),fill="#95737d",outline=INK)
        d.line((u+j,17,u+j+3,17),fill=PALE)
    # Boots on the edge of the hearth, never a false obstacle on the rug.
    for j in (18,24):
        d.rectangle((u+j,v+4,u+j+4,v+12),fill="#88564a",outline=INK)
        d.rectangle((u+j-2,v+9,u+j+4,v+12),fill="#ae7252",outline=INK)
        d.line((u+j,v+4,u+j+4,v+4),fill=PALE,width=2)


def plane(d,u,v,color,wing):
    d.polygon([(u-9,v-4),(u-6,v-4),(u-3,v-1),(u+7,v-1),
               (u+10,v+1),(u+8,v+2),(u-6,v+2)],fill=color)
    d.polygon([(u-1,v+1),(u-4,v+6),(u-1,v+6),(u+4,v+1)],fill=wing)
    d.line((u-3,v-2,u-5,v-5,u-3,v-5,u+1,v-2),fill=wing)
    d.point((u+6,v),fill="#3a6484")


def special(d,n,late):
    if 256<=n<=262 or n in (322,323,327,328,336):
        from .workbench import cottage
        cottage(d,n,late)
        return
    if n==100 and not late:papers(d,116,34,broad=True)
    elif n==101 and not late:
        for i in range(8):
            d.point((44+i*4,27+int(3*(i%3)/2)),fill=GOLD)
        d.ellipse((70,23,75,28),fill="#bc4a48",outline=PALE)
    elif n==102 and not late:
        from .courts import emblem
        d.rectangle((67,20,108,34),fill="#345a56",outline=WOOD)
        for j in range(3):emblem(d,74+14*j,27,j)
    elif n==103 and not late:
        d.ellipse((80,25,99,36),fill="#5c5b66",outline=INK)
        d.ellipse((80,22,99,31),fill="#d97b42",outline=INK)
        d.line((85,26,90,25,95,27),fill=GOLD,width=2)
        for x in (84,90,94):d.line((x,22,x-1,20,x+1,17),fill=PALE)
    elif n==106 and not late:
        d.line((37,29,47,24,58,29,69,24,74,26),fill="#fff0b5",width=2)
        d.line((43,24,43,32),fill="#d9766a")
    elif n==110:
        d.rectangle((84,21,123,33),fill="#77aabe")
        d.line((85,32,122,32),fill="#598959",width=3)
        for x in range(86,122,4):d.point((x,31+x%3),fill=GOLD)
        plane(d,103,26,PALE,"#e38b62")
    elif n==112:
        for x in (79,98):papers(d,x,27,"#c96151" if x>80 else "#609755")
        if late:
            d.rectangle((82,22,95,32),fill=PALE,outline=WOOD)
            d.line((85,25,92,25),fill="#c85445",width=2)
            for v in (28,30):d.line((85,v,91,v),fill=WOOD)
    elif n in (116,117):hearth(d,8 if n==116 else 5)
    elif n==118:
        for i,c in enumerate(("#d18ea0","#639c59","#c68a4c","#d9eff5")):
            u=68+i*10
            d.rectangle((u,21,u+9,33),fill=INK)
            d.rectangle((u+1,21,u+8,32),fill="#99c4cf")
            d.rectangle((u+1,28,u+8,32),fill=c)
            d.line((u+4,26,u+4,29),fill=WOOD,width=2)
            d.ellipse((u+2,22,u+7,27),fill=c)
            d.line((u+7,29,u+4,32),fill=PALE)
    elif n==119:
        papers(d,111,35,"#5a9f9b",True)
        for u,v in ((67,105),(76,100),(84,104)):
            d.ellipse((u-2,v,u+2,v+3),fill="#85bfac")
            for i in (-3,0,3):d.point((u+i,v-2+abs(i)//3),fill="#b3d7b8")
    elif n==11:
        papers(d,195,34,broad=True)
        for u in (66,76):
            d.ellipse((u-4,96,u+4,102),fill=PALE,outline=WOOD)
            d.line((u-2,99,u,98,u+1,100),fill="#779745" if u==66 else "#d57043",width=2)
    elif n==12:
        d.rectangle((118,79,169,86),fill="#b6805b")
        for i,u in enumerate((127,143,159)):
            d.ellipse((u-6,79,u+6,86),fill=PALE,outline=WOOD)
            d.rectangle((u-3,77,u+3,83),fill=("#569590","#c96f56","#5e81a3")[i],outline=INK)
            d.line((u-2,78,u+2,78),fill=PALE)
    elif n==13:
        d.rectangle((180,21,219,33),fill="#639dc1",outline="#86c7da")
        d.polygon([(180,32),(180,26),(187,23),(199,24),(211,29),(219,31),(219,33)],fill="#7db265")
        d.line((192,32,196,23,204,23,208,32),fill="#377b9d",width=2)
        d.line((190,29,194,25,206,25,210,29),fill=WOOD,width=4)
        d.line((190,28,194,24,206,24,210,28),fill=GOLD,width=2)
        papers(d,176,133,"#718b91")
    elif n==14:
        papers(d,143,81,"#769957",True)
        for u,v in ((139,82),(144,79),(148,81)):
            d.ellipse((u,v,u+1,v+1),fill="#78684f")
    elif n in (390,391,392,428):
        if n in (390,391,428):
            # The television shows a landscape on the first journey,
            # floodlights over an old match on the return visit.
            u={390:96,391:64,428:176}[n]
            d.rectangle((u+5,22,u+26,32),fill="#64aab9")
            d.polygon([(u+5,29),(u+10,25),(u+16,29),(u+21,26),(u+26,29),(u+26,32),(u+5,32)],fill="#5e8d51")
            if late:
                d.rectangle((u+5,22,u+26,27),fill="#475886")
                d.ellipse((u+9,27,u+22,32),outline=PALE)
                for j in (7,21):d.line((u+j,23,u+j+3,23),fill=GOLD,width=2)
        if n==391:papers(d,31,75,"#4e7b98")
        if n==392:
            for i in (0,1,2):
                u=38+6*i
                d.rectangle((u,29,u+2,33),fill=("#864a53","#c87e52","#557794")[i])
                d.rectangle((u,27,u+2,29),fill=PALE)
        if n==428:
            for q in (-1,1):
                for i in range(3):
                    u=95+q*(25-5*i);v=81+i*6
                    d.polygon([(u,v),(u+6*q,v-2),(u+3*q,v+4),(u,v+6)],fill="#98ba66")
                    d.point((u+q*3,v+1),fill=PALE)
            d.line((95,82,95,101),fill="#abc77b",width=2)
            for v in (82,98):
                d.polygon([(95,v-4),(99,v),(95,v+4),(91,v)],fill=GOLD)



# A framed travel patch is woven into the familiar red aisle. The
# relief at the nurse's station is kept intact in both time periods.
STAMPS={
    1:(24,6),8:(359,0),20:(76,5),41:(13,2),65:(214,3),99:(174,1),
    109:(33,2),115:(225,2),122:(15,3),146:(244,0),398:(15,1),407:(12,3),
    413:(47,2),425:(202,4),435:(16,1),443:(234,4),454:(15,6),460:(24,5),
    472:(47,1),602:(244,2)
}


def welcome(d,zone):
    shape,hue=STAMPS[zone]
    theme=PALETTES[hue]
    for x in (104,136):
        for y in (209,220,273,284,295):
            d.polygon([(x,y-4),(x-2,y),(x,y+4),(x+2,y)],fill="#ffb777")
    rondel(d,120,247,shape,theme,17)
    if zone==109:
        d.ellipse((108,235,132,259),fill=theme[2])
        plane(d,120,247,PALE,GOLD)
    # A low-contrast computer key at the foot of the terminal, and a
    # woven bag at the west side of the shop, both underneath visitors.
    d.rounded_rectangle((45,180,66,195),3,fill=theme[1],outline="#af865f")
    d.rectangle((49,183,62,190),fill=theme[2],outline=theme[3])
    d.line((53,192,59,192),fill=PALE,width=2)
    d.line((52,188,55,185),fill=PALE,width=2)
    d.rounded_rectangle((150,242,170,261),4,fill=theme[1],outline="#bd9459")
    d.ellipse((157,246,163,255),outline=PALE,width=2)
    d.rectangle((154,250,166,257),fill=theme[3],outline=PALE)
    d.line((158,254,162,254),fill=theme[1])


def harbor(pic,draw,i,theme):
    # The same pennant reappears beside the lift on each guest floor.
    # Guests get a map, a pink shard, ore, or a case at the front desk.
    from PIL import Image,ImageDraw
    layer=Image.new("RGBA",(128,128))
    d=ImageDraw.Draw(layer)
    d.rounded_rectangle((82,84,125,123),4,fill=theme[2],outline=theme[3])
    for u in range(86,124,6):d.point((u,86),fill=theme[3]);d.point((u,121),fill=theme[3])
    if i==0:
        for j,(u,v) in enumerate([(98,103),(107,101),(113,110)]):
            d.polygon([(u-6,v),(u,v-7),(u+5,v-4),(u+4,v+3),(u-3,v+7)],
                      fill=("#cf4a49","#ff8a68","#f1b568")[j],outline=INK)
            d.line((u-3,v,u,v-5,u+3,v-3),fill=PALE)
    elif i==1:
        for u in (94,113):d.line((u,94,u,110),fill=PALE,width=2)
        d.arc((93,86,114,104),0,180,fill=GOLD,width=2)
        d.line((89,107,119,107),fill=PALE,width=2)
        for u in (90,99,108):d.line((u,114,u+4,112,u+8,114),fill=theme[3])
    elif i==2:
        for u,v in ((98,110),(110,108)):
            d.polygon([(u-5,v),(u-4,v-9),(u+1,v-16),(u+5,v-8),(u+4,v+2),(u,v+6)],
                      fill="#639f98",outline=PALE)
            d.line((u+1,v-16,u,v-8,u,v+4),fill="#a4dcb5")
            d.line((u-4,v-9,u,v-6,u+4,v-8),fill=GOLD)
    elif i==3:
        d.rounded_rectangle((98,93,109,102),3,outline=PALE,width=2)
        d.rounded_rectangle((92,97,115,112),2,fill=WOOD,outline=GOLD)
        d.line((98,98,98,111),fill=PALE,width=2)
        d.line((109,98,109,111),fill=PALE,width=2)
    pic.alpha_composite(layer,(16,0))
    draw.line((116,71,124,71),fill=INK,width=2)
    draw.pieslice((116,65,124,73),180,360,fill=GOLD,outline=WOOD)
    draw.point((120,64),fill=PALE)



def route_tag(d,u,v,n,theme,axis):
    """The double chevrons still point outwards on both sides of the
    room. A single small brass arrow points to the numbered road."""
    from .railway import number
    dx,dy=axis
    d.ellipse((u-14,v-14,u+14,v+14),fill=theme[1],outline=theme[3])
    if n:
        if n<10:number(d,u,v,n)
        else:
            number(d,u-4,v,n//10)
            number(d,u+4,v,n%10)
    elif dx or dy:rondel(d,u,v,13 if dy<0 else 214,theme,12)
    else:rondel(d,u,v,24,theme,12)
    if dx or dy:
        def pt(l,w):return u+dx*l+dy*w,v+dy*l+dx*w
        d.polygon([pt(12,-5),pt(18,0),pt(12,5)],fill=GOLD,outline=theme[1])
    for s in (-1,1):
        if dx:d.line((u-7,v+s*8,u+7,v+s*8),fill=theme[3])
        else:d.line((u+s*10,v-5,u+s*10,v+5),fill=theme[3])


def parlor(d,n,up,theme):
    if up:
        if n==124:
            papers(d,145,164,"#a9444e",True)
            for u in (137,143,149,155,161,167):
                d.line((u,172,u+4,172),fill=WOOD,width=2)
                d.point((u+1,171),fill=GOLD)
        elif n==126:
            # Two sides of the eastern terrace overlook the route.
            d.rectangle((139,162,164,173),fill="#8bc293",outline=WOOD)
            d.line((141,168,148,169,154,165,162,167),fill=PALE,width=2)
            d.line((157,163,155,172),fill="#417b9d",width=2)
            d.point((145,169),fill="#ca6752")
        elif n==128:
            for i,c in enumerate(("#e3bb70","#5c899f","#c98178")):
                u=141+i*9
                d.rectangle((u,163,u+7,170),fill=c,outline=INK)
                for j in range(i+1):d.point((u+2+j*2,166),fill=PALE)
        elif n==130:
            for u in (140,151,162):
                d.ellipse((u-5,163,u+5,171),fill=PALE,outline=WOOD)
                d.ellipse((u-3,164,u+3,168),fill="#cf8354")
                d.point((u,165),fill=GOLD)
        else:
            papers(d,147,164,broad=True)
            papers(d,162,170,"#628582")
        return
    if n==124:
        papers(d,219,178,"#e06d4c",True)
        for u in (131,175):
            d.line((u-5,117,u+5,117),fill=GOLD)
            d.polygon([(u-5,118),(u+5,118),(u+5,128),(u,132),(u-5,128)],
                      outline=WOOD,fill=INK if u==131 else PALE)
            d.line((u-2,124,u,121,u+2,124,u,127,u-2,124),fill=GOLD)
        return
    if n==128:
        # Reading circle. Cushions are a flat design in the rug, not
        # raised seats competing with the three listeners.
        for u,v in ((132,136),(172,136),(132,182),(172,182)):
            d.rounded_rectangle((u-7,v-5,u+7,v+5),3,fill="#3c527d",outline=theme[3])
            d.line((u-4,v+3,u+4,v+3),fill="#627fa8")
    if n==135:
        for u in (127,175):
            for v in (136,152,168,184):
                d.polygon([(u,v-4),(u+3,v),(u,v+4),(u-3,v)],fill=theme[3])
    else:rondel(d,151,159,{126:47,128:16,130:159}[n],theme,16)
