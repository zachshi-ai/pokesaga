"""The tournament grounds. Keep the counter apron, challenge staff and
boarding ramp intact. The centre of the sliding doors is cell (37,17)."""
from math import cos,sin,pi
from PIL import ImageDraw
from .civic import glass,sliding
from .frontage import lamp
from .studio import star
from .streetside import inlay,fill
from .windbreaks import shape

INK="#303951"
BLUE="#385487"
NAVY="#29375d"
MINT="#a3d6d3"
GOLD="#edb356"
MILK="#fff4c9"


def band(d,u,v,w,b,fill,shine=MILK):
    d.rectangle((u-w,v,u+w,b),fill=fill,outline=INK)
    d.line((u-w+1,v+1,u+w-1,v+1),fill=shine)


def cup(d,u,v):
    for j in (-1,1):
        x=u+j*11
        for i,c in ((6,INK),(5,GOLD),(3,NAVY)):
            d.ellipse((x-i,v-i-4,x+i,v+i-3),fill=c)
    band(d,u,v+1,2,v+11,GOLD)
    d.polygon([(u-11,v-10),(u-7,v+2),(u,v+7),(u+7,v+2),(u+11,v-10)],fill=GOLD,outline=INK)
    d.line((u-8,v-9,u-5,v+1,u,v+5),fill=MILK,width=2)
    band(d,u,v-12,12,v-8,GOLD)
    band(d,u,v+9,8,v+13,GOLD)
    band(d,u,v+13,11,v+17,"#ba6444")
    star(d,u+1,v-2,4,MILK,"#b56039")


def pavilion(pic):
    fill(pic,"quay",31,3,43,17)
    d=ImageDraw.Draw(pic)
    # A continuous two-colour walk, framed by a narrow brass fillet.
    # Offsetting courses stop at the stair nose and resume below it.
    fill(pic,"quay",18,9,19,19)
    fill(pic,"pavers",15,9,17,22)
    fill(pic,"quay",20,19,35,19)
    fill(pic,"quay",39,19,57,19)
    fill(pic,"quay",57,20,57,22)
    fill(pic,"quay",35,18,35,19)
    fill(pic,"quay",39,18,39,19)
    for x in (35,39):fill(pic,"quay",x,23,x,25)
    fill(pic,"pavers",36,27,38,28)
    for v in (427,433):
        d.arc((566,v-6,632,v+2),0,180,fill=GOLD,width=2)
    for x,y in ((18,11),(18,17),(23,19),(31,19),(44,19),(52,19)):
        for i in range(2):
            u=x*16+8+i*14;v=y*16+8
            d.rounded_rectangle((u-7,v-5,u+9,v+6),2,fill="#965949",outline=INK)
            d.line((u-6,v+3,u+7,v+3),fill="#eaaf79")
            for j in range(4):
                a=u-5+4*j;b=v-5+(i+j)%2*2
                d.ellipse((a-3,b-4,a+4,b+2),fill="#458059",outline="#35585a")
                d.ellipse((a-1,b-5,a+2,b-2),fill=GOLD if j%2 else MILK)
    fill(pic,"pavers",15,20,56,22)
    fill(pic,"pavers",36,18,38,26)
    for x in (239,287,575,623):
        if x<=287:
            runs=[(141,367 if x==239 else 317)]
        else:runs=[(291,317),(367,422)]
        for y,v in runs:
            d.line((x,y,x,v),fill=BLUE,width=6)
            d.line((x,y,x,v),fill="#78afba",width=4)
            d.line((x-1,y,x-1,v),fill=MILK)
    for y in (319,367):
        edge=288 if y==319 else 240
        for a,b in ((edge,575),(623,910)):
            d.line((a,y,b,y),fill=BLUE,width=6)
            d.line((a,y,b,y),fill="#78afba",width=4)
            d.line((a,y-1,b,y-1),fill=MILK)
            for x in range(a+30,b-5,48):inlay(d,x,y,5,GOLD)
    for j in range(3):
        inlay(d,264,205+42*j,6,"#657eb2")
    for u,v in ((264,344),(600,344)):
        for r,c in ((21,BLUE),(19,GOLD),(17,MILK),(15,"#7bb3bd")):
            d.ellipse((u-r,v-r,u+r,v+r),fill=c)
        star(d,u,v,13,MILK,BLUE)
    # Foundation corners pressed against the older stone square.
    for x in (496,673):
        for y in range(87,164,21):
            pic.alpha_composite(shape("alder" if y%2 else "beech",y%2,29,35),(x,y-16))
    u=600
    d.rounded_rectangle((496,147,703,283),12,fill="#58617a")
    for dx in (-65,65):
        x=u+dx
        d.rounded_rectangle((x-37,150,x+37,277),13,fill="#dab78a",outline=INK,width=2)
        band(d,x,246,34,274,"#ac8b74")
        for v in (208,248):
            glass(d,x-27,v,54,18)
            band(d,x,v+19,29,v+23,"#887676")
        for i in (-32,32):
            band(d,x+i,190,3,271,"#ffe8ab")
        for v in (190,233):
            band(d,x,v,36,v+7,BLUE,MINT)
        for i in (-13,13):lamp(d,x+i,234)
    # Corseted ring around a blue dome. Shade the roof toward the east
    # and let the seams follow the curve, including the lower eave.
    for v,r,c in ((155,66,INK),(151,66,"#485675"),(146,66,GOLD),(143,66,INK),
                  (141,66,"#2c4976"),(138,66,"#4a70a0"),(134,64,"#5695b9"),
                  (132,60,"#69b6cc"),(129,55,"#518bb3"),(126,49,"#547bad")):
        d.ellipse((497,v-r,703,v+r),fill=c,outline=INK)
    y0=133
    d.pieslice((501,76,699,177),205,301,fill="#719ac4")
    d.pieslice((501,78,699,174),317,410,fill="#405b8b")
    for cut in range(6):
        a0=-pi*.5+cut*pi/3
        for i in range(3):
            pts=[]
            for radius in range(24,99):
                a=a0+radius*.002+(i-1)*.024
                pts.append((round(u+radius*cos(a)),round(y0+.63*radius*sin(a))))
            d.line(pts,fill=(BLUE,"#dbe6ce","#315e8e")[i],width=2)
    for rx,ry,y,c in [(55,34,132,INK),(51,32,131,GOLD),(47,29,129,MILK),
                      (43,27,128,NAVY),(39,24,129,"#315e91")]:
        d.ellipse((u-rx,y-ry,u+rx,y+ry),fill=c)
    for x in (-31,31):star(d,u+x,129,5,MILK,GOLD)
    cup(d,u,127)
    for dx in (-88,88):
        x=u+dx
        d.line((x,133,x,74),fill=INK,width=4)
        d.line((x,133,x,74),fill="#ced9c6",width=2)
        d.ellipse((x-3,71,x+3,77),fill=GOLD,outline=INK)
        j=1 if dx<0 else -1
        d.polygon([(x,76),(x+j*26,78),(x+j*19,86),(x+j*26,94),(x,91)],
                  fill="#d7654e" if j==1 else "#5375b9",outline=INK)
        star(d,x+j*10,84,6,MILK,GOLD)
    # Dark passage under the canopy. A warm lintel and the stair treads
    # point to the one actual warp, never to the neighbouring windows.
    d.rounded_rectangle((u-42,211,u+42,281),6,fill=BLUE,outline=INK,width=2)
    band(d,u,240,30,279,NAVY)
    glass(d,u-29,243,12,31)
    glass(d,u+18,243,12,31)
    pic.alpha_composite(sliding(29,35),(u-14,244))
    for i in (-1,1):
        x=u+i*36
        band(d,x,219,5,276,"#ecbd75")
        for v in (239,266):band(d,x,v,6,v+5,"#995945")
        lamp(d,x,254)
    for j in range(4):
        band(d,u,276+j*4,19+j*4,280+j*4,"#a1a7ac","#e4dfbf")
    for y,r,c in [(233,47,INK),(230,47,GOLD),(227,47,BLUE),(223,45,"#528cb4"),(220,40,MINT)]:
        d.ellipse((u-r,y-16,u+r,y+10),fill=c,outline=INK)
    for i in (-1,0,1):star(d,u+i*22,220,11 if i==0 else 7,GOLD if i==0 else MILK,BLUE)
    for x in (550,650):
        band(d,x,235,6,269,"#ad473d" if x<u else "#21798e")
        star(d,x,246,5,MILK,GOLD)
        d.line((x-4,260,x,266,x+4,260),fill=MILK,width=2)
    # Trim the practice counter, leaving a visible person behind it.
    x=25*16+8
    for i in (-1,1):
        band(d,x+i*26,237,2,282,"#7a5749")
    band(d,x,269,27,282,"#916251",GOLD)
    for k in range(-3,4):
        a=x+k*8
        band(d,a,244,4,255,"#58b39c" if k%2 else "#fff5ba")
    band(d,x,238,30,245,"#368d8d")
    d.line((x-25,277,x+25,277),fill="#e3955e")
    star(d,x,275,6,MILK,GOLD)
