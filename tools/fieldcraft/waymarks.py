"""Stone chapter markers, ceremonial fittings and survey instruments.
A marker with no doorway has a relief, plinth or grille at foot level.
"""
from math import cos,sin,tau
from .street_details import (board,catalog,FLINT,BRASS,IRON,SEA,REED,BERRY,SHADOW,SHADE,
                              LIGHT,STRIPE,SPRING,post,plinth,box,pansy)
from .tiles import speckle

STONE=("#383245","#64515b","#956b5f","#cb9673","#f4ce95")
SAND=("#514049","#885549","#b47c5c","#deae74","#ffe4a6")
NIGHT=("#252342","#423e6c","#6667a3","#baa7ce","#e6ecff")
VERDIGRIS=("#30333e","#3b5360","#648685","#9db79b","#d0deb6")
ICE=("#303455","#4c5c80","#718aaa","#afcfe4","#f5fffd")
IRONWORK=("#313345","#51536b","#757e85","#abbaae","#e2d2a2")
MARKS={"snow":ICE,"sand":SAND,"heath":VERDIGRIS,"clay":STONE,"spire":NIGHT,
       "stone":FLINT,"steel":IRONWORK}


def climate(p,name,x,y,v):
    if name in ("ruin_idol","gatepier","column","shrine_column","statue","ruin","memorial","altar"):
        if p.id.endswith("iron_temple"):return "steel"
        if p.id.endswith("rock_temple"):return "clay"
        if p.id=="alola_moone":return "spire"
        if p.id.startswith("crown_") or p.base=="snow":return "snow"
        if p.id.startswith("alola_") or p.base in ("marl","dust","sand"):return "sand"
        if p.base in ("lawn","meadow","moss","shadow","pine"):return "heath"
        return "stone"
    if name=="broken_sign":return "salt" if v%2 else "nail"
    if name=="tent" and p.id.startswith("alola_"):return "aid"
    if name=="tent" and p.base=="snow":return "snow"
    if name in ("tent","camp"):return ("ridge","sun","plain","tide")[v%4]


def band(d,l,t,r,b,c=FLINT):
    d.rectangle((l,t,r,b),fill=c[1],outline=c[0])
    d.rectangle((l+1,t+1,r-3,b-1),fill=c[2])
    d.line((l+2,b-1,l+2,t+1,r-2,t+1),fill=c[3])
    if r-l>=9:d.line((l+2,t+1,l+5,t+1),fill=c[4])


def loop(d,x,y,r,c):
    for i,t in ((0,c[0]),(1,c[2]),(3,c[0]),(4,c[1])):
        h=r-i
        d.ellipse((x-h,y-h,x+h,y+h),fill=t)
    d.arc((x-r+1,y-r+1,x+r-1,y+r-1),190,286,fill=c[4],width=2)


def glint(d,x,y,c=BRASS):
    d.polygon([(x,y-5),(x+4,y),(x,y+5),(x-4,y)],fill=c[2],outline=c[0])
    d.line((x-2,y,x,y-3,x+1,y),fill=c[4])
    d.line((x,y+1,x,y+3),fill=c[1])


@catalog("column","gatepier","shrine_column")
def shaft(name,style,f):
    c=MARKS[style]
    h=32 if name=="column" else 39
    im,d=board(22,h)
    d.ellipse((0,h-6,21,h-1),fill=SHADE)
    band(d,2,h-9,19,h-3,c)
    band(d,3,h-12,18,h-8,c)
    band(d,5,8,16,h-11,c)
    for x in range(7,16,4):
        d.line((x,10,x,h-13),fill=c[1])
        d.line((x+1,11,x+1,h-14),fill=c[3])
    if name=="column":
        band(d,3,6,18,10,c)
        d.polygon([(2,8),(2,5),(7,3),(10,5),(16,1),(19,4),(19,8)],fill=c[2],outline=c[0])
        d.line((3,5,7,4,10,6,16,2),fill=c[4])
        d.line((10,6,9,11,11,12,9,18),fill=c[0])
        if style!="snow":
            for u,v in ((3,8),(4,10),(11,19),(16,6),(15,8)):
                d.rectangle((u-1,v-1,u+1,v+1),fill=SPRING[1])
                d.point((u-1,v-1),fill=SPRING[3])
    elif name=="gatepier":
        band(d,2,6,19,11,c)
        for l in (3,10,15):band(d,l,2,l+4,7,c)
        d.polygon([(6,12),(15,12),(15,19),(10,23),(6,19)],fill=BERRY[1],outline=BRASS[3])
        d.line((8,16,10,14,13,16,10,19,8,16),fill=BRASS[4])
    else:
        band(d,3,8,18,12,c)
        band(d,2,4,19,8,c)
        d.polygon([(4,4),(11,1),(18,4)],fill=c[3],outline=c[1])
        glint(d,10,19,BRASS if style in ("steel","sand","clay") else SEA)
    if style=="snow":
        d.line((2,4,8,3,12,4,16,3,19,4),fill=ICE[4],width=3)
        d.line((6,5,6,9),fill=ICE[3])
        d.line((1,h-5,5,h-6,8,h-6),fill=ICE[4],width=2)
    return im


@catalog("ruin_idol")
def idol(name,style,f):
    im,d=board(40,57)
    c=MARKS[style]
    d.ellipse((0,48,39,56),fill=SHADE)
    for i in range(2):
        band(d,1+3*i,48-5*i,38-3*i,54-5*i,c)
    band(d,8,31,31,44,c)
    for x in (8,25):
        band(d,x,32,x+6,42,c)
        for y in (35,39):d.line((x+1,y,x+5,y),fill=c[1])
    d.polygon([(5,11),(9,4),(29,4),(34,10),(32,26),(27,35),(22,38),(12,36),(6,29)],
              fill=c[1],outline=c[0])
    d.polygon([(7,11),(10,6),(28,6),(29,21),(24,33),(13,34),(8,29)],fill=c[2])
    d.polygon([(7,11),(11,7),(16,11),(10,17),(10,27),(8,25)],fill=c[3])
    for x in (3,31):
        band(d,x,15,x+5,28,c)
        d.line((x+2,19,x+2,25),fill=BRASS[3])
    for x in (12,26):
        loop(d,x,18,6,c)
        d.line((x-1,18,x+1,18),fill=SEA[3] if style!="spire" else NIGHT[4],width=2)
        d.line((x-5,13,x,12,x+4,13),fill=c[4])
    d.polygon([(17,14),(20,14),(22,26),(16,26)],fill=c[3],outline=c[0])
    d.line((18,16,17,23),fill=c[4])
    band(d,12,28,26,32,c)
    d.line((14,31,24,31),fill=c[0])
    for x in (6,14,22,30):band(d,x-2,3,x+5,9,c)
    band(d,3,7,36,11,c)
    glint(d,19,7,SEA if style!="snow" else BRASS)
    glint(d,19,40,BRASS)
    if style=="snow":d.line((3,4,11,2,16,3,26,2,35,4),fill=ICE[4],width=3)
    return im


@catalog("memorial","statue","altar","ruin")
def relic(name,style,f):
    c=MARKS[style]
    if name=="statue":
        im,d=board(22,34)
        plinth(d,10,33,10,c)
        post(d,10,19,31,c)
        # Weathered sword and shield behind the dais.
        d.polygon([(8,21),(8,4),(10,0),(13,5),(13,21)],fill=ICE[2],outline=IRON)
        d.line((10,4,10,20),fill=ICE[4])
        d.line((4,18,17,18),fill=BRASS[0],width=4)
        d.line((5,17,16,17),fill=BRASS[3],width=2)
        d.polygon([(3,19),(17,19),(16,25),(10,30),(4,25)],fill=SEA[1],outline=BRASS[3])
        glint(d,10,24,BRASS)
        return im
    im,d=board(46,36)
    d.ellipse((0,27,45,35),fill=SHADE)
    band(d,2,26,43,33,c)
    band(d,5,22,40,28,c)
    if name=="memorial":
        d.rounded_rectangle((11,1,34,25),radius=6,fill=c[2],outline=c[0])
        d.rounded_rectangle((12,2,31,24),radius=5,fill=c[2],outline=c[4])
        d.rectangle((15,8,29,21),fill=c[1],outline=c[0])
        for y in range(10,21,3):d.line((17,y,26-y%4,y),fill=c[3])
        for x in (7,34):
            for i in (-3,0,3):pansy(d,x+i,24+abs(i),BERRY if i else BRASS)
    elif name=="ruin":
        for l in (5,28):
            band(d,l,6,l+11,25,c)
            for j in (13,19):d.line((l,j,l+10,j),fill=c[0])
        band(d,2,5,43,11,c)
        band(d,5,2,40,6,c)
        d.polygon([(8,25),(18,15),(25,22),(30,18),(38,25)],fill=c[2],outline=c[0])
        d.line((10,24,18,16,23,21),fill=c[4])
        glint(d,22,6,BRASS)
    else:
        band(d,9,12,36,24,c)
        band(d,5,9,40,14,c)
        for u in (9,35):
            d.ellipse((u-4,5,u+4,9),fill=BRASS[1],outline=IRON)
            d.ellipse((u-2,2,u+2,7),fill=BRASS[4],outline=BRASS[2])
        glint(d,22,17,BRASS if style=="clay" else ICE if style=="snow" else BERRY)
    return im


@catalog("bell","gongs")
def chime(name,style,f):
    im,d=board(52,48)
    d.ellipse((0,40,51,47),fill=SHADOW)
    for x in (6,45):
        post(d,x,5,43,REED)
        band(d,x-5,40,x+5,45,FLINT)
        for y in (10,33):
            d.line((x-2,y,x+2,y),fill=BRASS[4])
    band(d,2,5,49,10,BERRY)
    d.polygon([(0,5),(2,2),(6,4),(26,0),(45,4),(49,2),(51,5),(47,7),(4,7)],
              fill=SEA[1],outline=SEA[0])
    d.line((4,5,25,2,46,5),fill=SEA[3])
    for x in (18,33):d.line((x,10,x,18),fill=REED[1],width=2)
    if name=="gongs":
        loop(d,25,26,15,BRASS)
        for r,k in ((10,2),(8,3),(7,2),(6,1),(4,3)):
            d.ellipse((25-r,26-r,25+r,26+r),fill=BRASS[k])
        d.arc((21,22,29,30),182,324,fill=BRASS[4])
        for v in (0,1,2,3):
            x,y=25+round(9*cos(v*tau/4)),26+round(9*sin(v*tau/4))
            d.point((x,y),fill=BRASS[4])
        d.line((39,39,32,31),fill=IRON,width=2)
        d.ellipse((29,28,35,34),fill=BERRY[2],outline=IRON)
    else:
        d.ellipse((23,10,28,18),fill=BRASS[1],outline=IRON)
        d.rounded_rectangle((14,14,37,34),10,fill=VERDIGRIS[2],outline=IRON)
        d.polygon([(15,22),(13,32),(10,35),(41,35),(38,32),(36,22)],fill=VERDIGRIS[2],outline=IRON)
        d.rectangle((16,20,35,28),fill=VERDIGRIS[2])
        d.line((17,30,18,20,22,16),fill=VERDIGRIS[4],width=2)
        d.line((31,17,33,22,34,32),fill=VERDIGRIS[1],width=3)
        for y in (21,29,32):d.line((15,y,36,y),fill=VERDIGRIS[1])
        d.ellipse((11,32,40,38),fill=IRON,outline=BRASS[3])
        glint(d,25,25,BRASS)
        d.ellipse((23,34,28,39),fill=BRASS[2],outline=IRON)
        d.line((25,38,25,44),fill=BERRY[3],width=3)
    return im


@catalog("clockface")
@catalog("sun_disc","moon_disc","vortex",frames=12)
def dial(name,style,f):
    im,d=board(46,56)
    moon=name=="moon_disc"
    sun=name=="sun_disc"
    clock=name=="clockface"
    tone=SAND if sun else ICE if moon else SEA if clock else NIGHT
    k=BRASS if sun or clock else ICE if moon else NIGHT
    d.ellipse((0,48,45,55),fill=SHADE)
    band(d,3,48,42,53,tone)
    band(d,7,45,38,49,tone)
    for s in (-1,1):
        x=22+s*10
        post(d,x,25,46,tone)
        d.line((x-3,41,x+3,41),fill=k[4])
    band(d,15,31,30,45,tone)
    glint(d,22,40,k)
    x,y=22,19
    def dot(a,r):return x+round(cos(a)*r),y+round(sin(a)*r)
    loop(d,x,y,19,tone)
    loop(d,x,y,16,k)
    for i in range(12):
        a=tau*i/12
        d.line((*dot(a,13),*dot(a,15)),fill=k[4] if f==i else k[0],width=2)
    if clock:
        d.ellipse((10,7,34,31),fill=STRIPE[4],outline=IRON)
        for i in range(12):d.point(dot(tau*i/12,10),fill=IRON)
        # Clock hands are drawn by the game from the same time as encounters.
    elif sun:
        for i in range(8):
            a=tau*i/8+tau*f/96
            d.polygon((dot(a,12),dot(a+.31,6),dot(a-.31,6)),fill=k[3])
        d.ellipse((16,13,28,25),fill=BRASS[3],outline=BRASS[4])
        d.arc((18,15,26,23),130,295,fill=BRASS[4],width=2)
    elif moon:
        d.ellipse((10,7,34,31),fill=NIGHT[0])
        d.ellipse((12,9,30,28),fill=ICE[3])
        d.ellipse((13,10,28,26),fill=ICE[4])
        d.ellipse((18,8,33,24),fill=NIGHT[0])
        for i,u,v in ((0,24,15),(3,30,19),(7,28,11)):
            r=1 if (i+f)%12<=2 else 0
            d.rectangle((u-r,v,u+r,v),fill=BRASS[4])
            d.line((u,v-r,u,v+r),fill=BRASS[3])
    else:
        d.ellipse((10,7,34,31),fill=NIGHT[0])
        for i in range(4):
            d.line([dot(tau*(i+f/12)/4+r/6,r) for r in range(1,13)],fill=(NIGHT[3],SEA[3],NIGHT[4],BERRY[3])[i],width=2)
    return im


@catalog("telescope","camera")
def lens(name,style,f):
    big=name=="telescope"
    w,h=(49,58) if big else (37,42)
    im,d=board(w,h)
    d.ellipse((0,h-9,w-1,h-1),fill=SHADOW)
    x=w//2
    y=h-24
    for i in (0,-1,1):
        u=x+int(w*.38)*i
        b=h-6 if i==0 else h-3
        d.line((x,y,u,b),fill=IRON,width=5)
        d.line((x,y,u,b-2),fill=BRASS[2],width=3)
        d.line((x-1,y,u-1,b-3),fill=BRASS[4])
    band(d,x-9,y-6,x+9,y+2,FLINT)
    if big:
        post(d,x,18,y-4,BRASS)
        d.polygon([(2,14),(8,2),(45,21),(40,31)],fill=SEA[2],outline=IRON)
        d.line((10,6,42,22),fill=SEA[4],width=3)
        d.line((7,15,40,30),fill=SEA[1],width=2)
        for i in (0,9,28,35):
            a,b=9+i,2+i//2
            d.line((a,b,a-6,b+13),fill=IRON,width=5)
            d.line((a,b+1,a-6,b+12),fill=BRASS[3],width=3)
        d.ellipse((1,2,10,15),fill=SEA[1],outline=IRON)
        d.arc((3,4,8,13),109,261,fill=SEA[4],width=2)
    else:
        band(d,4,4,32,19,FLINT)
        d.rectangle((5,9,31,16),fill=FLINT[1])
        band(d,6,2,13,6,BERRY)
        d.rectangle((8,3,11,4),fill=LIGHT)
        loop(d,21,11,8,FLINT)
        d.ellipse((16,6,26,16),fill=SEA[0],outline=IRON)
        d.ellipse((18,8,21,11),fill=SEA[3])
        d.point((19,9),fill=LIGHT)
        d.line((26,5,30,5),fill=LIGHT)
        d.line((6,12,9,12),fill=BERRY[3])
    return im


@catalog("lighthouse",frames=16)
def coast_light(name,style,f):
    """The island beacon stands on the lookout, not over a real doorway."""
    im,d=board(55,88)
    d.ellipse((1,73,54,87),fill=SHADOW)
    plinth(d,27,85,25,FLINT)
    plinth(d,27,82,23,FLINT)
    for y in range(29,78):
        w=11+(y-28)//7
        p=BERRY if 37<=y<=47 or 61<=y<=71 else STRIPE
        for k,l,r in ((0,-w,w),(1,-w+1,w-1),(2,-w+1,w-4),(3,-w+3,w-10),(4,-w+4,-w+7)):
            d.line((27+l,y,27+r,y),fill=p[k])
    for x,y in ((23,41),(30,56),(22,69)):
        loop(d,x,y,5,FLINT)
        d.line((x-2,y+1,x+1,y-2),fill=SEA[4],width=2)
    band(d,7,29,47,34,SEA)
    band(d,14,12,40,29,FLINT)
    d.rectangle((16,16,38,28),fill=SEA[1],outline=IRON)
    for x in (18,26,34):d.line((x,20,x+3,17),fill=SEA[3])
    if f<=5 or f>=11:
        x=27+round(8*sin(tau*f/16))
        for r,c in ((5,BRASS[2]),(4,"#ffc65e"),(2,LIGHT)):
            d.ellipse((max(16,x-r),22-r,min(x+r,38),22+r),fill=c)
    for x in (15,23,31,39):d.line((x,15,x,29),fill=IRON,width=2)
    for x in range(8,48,5):d.line((x,24,x,30),fill=SEA[0],width=2)
    d.line((7,24,47,24),fill=BRASS[4])
    d.polygon([(11,14),(27,5),(43,14)],fill=BERRY[2],outline=IRON)
    d.line((15,13,27,7,29,8),fill=BERRY[3],width=2)
    d.line((27,1,27,7),fill=IRON,width=2)
    d.ellipse((25,1,29,5),fill=BRASS[3],outline=BRASS[0])
    return im


@catalog("windmill",frames=16)
def farm_mill(name,style,f):
    im,d=board(49,72)
    d.ellipse((1,63,47,71),fill=SHADOW)
    d.polygon([(8,63),(16,25),(33,25),(40,63)],fill=STRIPE[3],outline=IRON)
    d.polygon([(29,26),(33,26),(39,62),(32,62)],fill=STRIPE[1])
    for v in range(36,61,5):d.line((15,v,31,v),fill=STRIPE[2])
    for a,b in ((14,9),(33,39)):d.line((a,36,b,63),fill=REED[1],width=2)
    band(d,6,62,42,68,STONE)
    band(d,16,50,32,64,REED)
    for x in range(18,32,3):d.line((x,53,x,61),fill=REED[0])
    d.line((19,54,29,60,29,54,19,60),fill=REED[4])
    for u in (19,30):d.rectangle((u-2,39,u+2,45),fill=SEA[2],outline=IRON)
    d.polygon([(9,28),(24,12),(39,28)],fill=BERRY[2],outline=IRON)
    d.line((10,28,37,28),fill=REED[1],width=3)
    d.line((14,25,24,16),fill=BERRY[3],width=2)
    for i in range(4):
        t=tau*(i+f/16)/4
        def at(a,b):return 24+round(a*cos(t)-b*sin(t)),24+round(a*sin(t)+b*cos(t))
        d.polygon([at(7,0),at(22,-1),at(22,6),at(7,3)],fill=STRIPE[4],outline=IRON)
        for r in range(10,22,4):d.line([at(r,0),at(r,r//5)],fill=STRIPE[1])
        d.line([at(20,0),at(20,5)],fill=BERRY[2],width=2)
        d.line([at(2,0),at(23,0)],fill=IRON,width=3)
        d.line([at(0,0),at(22,0)],fill=BRASS[3])
    d.ellipse((20,20,28,28),fill=BRASS[2],outline=IRON)
    d.ellipse((22,22,26,26),fill=BRASS[4],outline=BRASS[1])
    return im


# Native postcard crops come from the compiled scene. They therefore move
# with the actual town, without baking a roster or the player's own sprite.
COMPOSITIONS={
    "alola_konikoni":[("cape",24,15),("lantern",30,56)],
    "alola_heahea":[("arcade",46,28)],
}


def backdrops(p,base,root):
    from .tiles import sprite
    if p.id not in COMPOSITIONS:return
    folder=root/"assets/street_layers/album"
    folder.mkdir(parents=True,exist_ok=True)
    for name,x,y in COMPOSITIONS[p.id]:
        left,top=x*16+8-160,(y+1)*16-184
        im=base.crop((left,top,left+320,top+184)).convert("RGBA")
        for key,u,v,(du,dv) in sorted(p.props,key=lambda r:(r[2],r[1])):
            a,b=u*16+8-du-left,(v+1)*16-dv-top
            if a>=320 or b>=184:continue
            obj=p.sheets.get(key) or sprite(key)
            if a+obj.width>0 and b+obj.height>0:
                im.alpha_composite(obj,(a,b))
                if key.endswith("/clockface.png"):
                    # Printed souvenir, ten past ten. The in-game hands
                    # use the current island time, including reversed worlds.
                    from PIL import ImageDraw
                    d=ImageDraw.Draw(im)
                    d.line((a+17,b+16,a+22,b+19,a+29,b+14),fill=IRON,width=2)
                    d.point((a+22,b+19),fill=BERRY[3])
        from .plan import write_image
        write_image(folder/(name+".png"),im.convert("RGB"))


@catalog("tent","camp","campbig")
def shelter(name,style,f):
    big=name=="campbig"
    rescue=style=="aid"
    flag={"sun":BERRY,"plain":SPRING,"ridge":BRASS,"tide":SEA,"aid":SEA,"snow":BERRY}.get(style,BRASS)
    w,h=(66,43) if big else (47,29)
    im,d=board(w,h)
    d.ellipse((1,h-9,w-2,h-1),fill=SHADOW)
    x,y=(25,12) if big else (23,7)
    a,b=(21 if big else 19),h-3
    d.polygon([(x,y),(w-15,y-5),(w-3,b-6),(x+a,b)],fill=flag[1],outline=IRON)
    if big:
        d.polygon([(x+2,y),(w-16,y-4),(w-5,b-6),(x+a-1,b-4)],fill=flag[2])
        for i in range(2):
            u,v=x+7+12*i,y-1-2*i
            d.line((u,v,u+17,b-4-3*i),fill=flag[4])
    for s in (-1,1):
        u=x+s*a
        d.line((x,y+1,u,b-3),fill=IRON,width=4)
        d.line((x,y+1,u,b-3),fill=STRIPE[4])
        d.line((u,b-6,u+s*3,b),fill=REED[0])
        d.line((u+s*3,b-4,u+s*3,b),fill=IRON,width=2)
    d.polygon([(x,y-2),(x-a,b),(x+a,b)],fill=flag[2],outline=IRON)
    d.polygon([(x,y+1),(x-a+4,b-4),(x-2,b-6)],fill=flag[3])
    d.polygon([(x,y+4),(x-10,b),(x+10,b)],fill=IRON,outline=STRIPE[4])
    d.polygon([(x-6,b-2),(x,b-5),(x+6,b-2)],fill=REED[2])
    for s in (-1,1):
        u=x+12*s
        d.line((x+3*s,y+7,u,b-6,x+10*s,b-1),fill=STRIPE[4],width=2)
        d.line((u-1,b-6,u+1,b-6),fill=flag[0],width=2)
    d.line((x-a,b-1,x-9,b-1),fill=flag[0],width=2)
    d.line((x+9,b-1,x+a,b-1),fill=flag[0],width=2)
    if rescue:
        d.rounded_rectangle((x-5,y-3,x+5,y+6),radius=3,fill=STRIPE[4],outline=SEA[0])
        d.ellipse((x-3,y-1,x,y+2),fill=BERRY[2])
        d.ellipse((x,y-1,x+3,y+2),fill=BERRY[2])
        d.polygon([(x-3,y+1),(x+3,y+1),(x,y+5)],fill=BERRY[2])
    else:
        d.line((x,0,x,y),fill=IRON,width=2)
        d.polygon([(x,0),(x+8,1),(x,5)],fill=BERRY[3] if flag!=BERRY else BRASS[3],outline=IRON)
        if style=="snow":
            for u in (-1,1):d.line((x,y,x+16*u,b-5),fill=ICE[4],width=3)
    if big:
        box(d,w-15,b-12,w-2,b)
        for r,c in ((5,IRON),(4,BRASS[2]),(2,LIGHT)):
            d.ellipse((w-8-r,b-16-r,w-8+r,b-16+r),fill=c)
    return im


@catalog("easel","broken_sign")
def chalkboard(name,style,f):
    if name=="easel":
        im,d=board(37,44)
        d.ellipse((0,37,36,43),fill=SHADOW)
        post(d,18,0,39,REED)
        for x in (4,32):
            d.line((18,5,x,42),fill=IRON,width=5)
            d.line((18,5,x,41),fill=REED[2],width=3)
        band(d,3,7,33,31,REED)
        d.rectangle((5,9,31,28),fill=STRIPE[4])
        d.rectangle((6,10,30,19),fill="#9bdfed")
        d.rectangle((6,18,30,24),fill="#459adb")
        d.ellipse((22,11,28,17),fill=BRASS[4])
        d.line((22,20,26,20),fill=LIGHT)
        d.polygon([(6,21),(17,14),(21,20),(25,21)],fill=SEA[2])
        d.polygon([(6,22),(12,21),(28,27),(6,27)],fill=STRIPE[3])
        d.line((8,24,10,20,9,15),fill=REED[1],width=2)
        d.line((6,16,9,14,15,16),fill=SPRING[2],width=2)
        d.line((9,15,11,12,14,12),fill=SPRING[1])
        band(d,1,31,35,34,REED)
        return im
    im,d=board(46,40)
    d.ellipse((4,32,42,39),fill=SHADOW)
    for i,c in ((7,IRON),(5,REED[1]),(2,REED[3])):
        d.line((27,36,19,6),fill=c,width=i)
    d.polygon([(2,11),(16,8),(20,11),(22,6),(39,1),(44,15),(25,20),(21,17),(18,22),(6,26)],
              fill=REED[2],outline=IRON)
    d.line((4,12,15,9,19,12),fill=STRIPE[3])
    d.line((24,8,38,3),fill=STRIPE[3])
    for i in (7,11):d.line((5,10+i,18,7+i),fill=REED[1])
    d.line((22,12,35,8,31,7,37,8,33,13),fill=STRIPE[4],width=2)
    for x,y in ((7,14),(16,11),(40,12),(24,17)):d.point((x,y),fill=IRON)
    if style=="nail":
        for i in (0,1,2):d.line((19+i*3,32+i,17+i*3,28),fill=SPRING[1])
    return im


def rug(x,y,beach):
    def paint(im):
        from PIL import ImageDraw
        c=SEA if beach else BERRY
        d=ImageDraw.Draw(im)
        u,v=x*16+8,(y+1)*16
        d.rectangle((u-8,v-2,u+7,v+7),fill=STRIPE[3],outline=c[0])
        d.rectangle((u-7,v-1,u+6,v+6),outline=c[1])
        d.line((u-5,v+4,u+4,v+4),fill=c[3])
        for j in range(-6,7,3):d.line((u+j,v+7,u+j,v+8),fill=STRIPE[4])
    return paint
