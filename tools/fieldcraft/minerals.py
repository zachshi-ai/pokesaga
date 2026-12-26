"""Stone types below the snowline, veins in mine walls and thermal ice."""
from .street_details import catalog,board,REED,BRASS,SEAL,IRON,LIGHT,FLINT,SEA,SHADOW,SHADE
from .wayside_plants import RIME,MIST,WIND,ORCHID,GROVE
from .tiles import STONE

METAL=("#563c51","#a35344","#de8548","#ffba55","#ffe797")
JADE=("#244355","#266975","#49a996","#7dddb5","#edffce")
AZURE=("#304860","#407a9d","#68b3c9","#ace6ea","#f8ffff")
GEM=("#3b3657","#605491","#8a68bb","#c78ad4","#f8d3ec")
ROSE_QUARTZ=("#53394c","#995665","#e47a83","#ffb59b","#ffe7ce")
LIGHTS={"garnet":ROSE_QUARTZ,"quartz":AZURE,"ore":METAL,"turquoise":JADE,"amethyst":GEM}
ROCKS={"tuff":STONE["chalk"],"char":STONE["crag"],"shale":FLINT,"ridge":RIME,
       "iron":("#403243","#603c44","#93584b","#ba8370","#dfb59a"),
       "moss":("#363f43","#4b5543","#7c844d","#aeae69","#e2cc89")}


def cliff(d,x,b,w,h,p,side=0,ice=False):
    def line(points,col,t=1):
        d.line([(x+round(i*w/16),b-round(j*h/16)) for i,j in points],fill=col,width=t)
    def patch(points,col,edge=None):
        d.polygon([(x+round(i*w/16),b-round(j*h/16)) for i,j in points],fill=col,outline=edge)
    crown=6+side*3
    patch([(0,4),(2,11),(crown,16),(11,15),(15,11),(16,4),(13,1),(5,0),(1,2)],p[1],p[0])
    patch([(1,5),(3,10),(crown,15),(11,14),(13,12),(10,8),(11,5),(7,2),(4,2)],p[2])
    patch([(2,7),(4,12),(crown,15),(10,14),(11,12),(8,10),(7,8)],p[3])
    line([(3,10),(crown,14),(9,14)],p[4])
    line([(9,2),(12,7),(10,9),(12,11)],p[0])
    line([(10,3),(13,6)],p[3])
    if h>11:
        line([(4,4),(3,6),(4,7)],p[3])
        line([(5,6),(6,7)],p[1])
        line([(13,8),(14,7)],p[2])
    if ice:
        patch([(1,8),(2,13),(crown,16),(11,15),(15,11),(16,7),(13,9),(11,7),
               (8,11),(6,8),(4,10),(1,6)],RIME[3])
        patch([(1,9),(2,13),(crown,16),(10,15),(14,12),(11,10),(8,12),(6,9),(4,11)],RIME[4])
        line([(4,8),(6,7)],RIME[2])


@catalog("rock","boulder","standing","cairn")
def pebble(name,style,f):
    p=ROCKS[style[:-1]]
    alt=int(style[-1])
    cold=p==RIME
    if name in ("rock","boulder"):
        im,d=board(16,16)
        d.ellipse((0,10,15,15),fill=SHADE)
        cliff(d,0 if alt else 1,14,14,14 if name=="boulder" else 11,p,alt,cold)
        if alt:d.line((1,14,3,14),fill=p[1])
    else:
        im,d=board(24,28)
        d.ellipse((1,21,23,27),fill=SHADE)
        if name=="standing":
            cliff(d,4,25,15,24,p,alt,cold)
            cliff(d,1,25,10,8,p,1)
            d.line((11,18,9,15,11,13,13,15,11,18),fill=p[0])
            d.point((11,15),fill=p[4])
        else:
            cliff(d,2,26,19,10,p,1,cold)
            cliff(d,5,19,14,9,p,alt,cold)
            cliff(d,7,12,10,8,p,1,cold)
            d.line((4,21,15,21),fill=p[0])
            d.line((8,14,15,14),fill=p[0])
    return im


@catalog("quarry","stones")
def outcrop(name,style,f):
    im,d=board(49,39)
    p=ROCKS[style[:-1]]
    alt=int(style[-1])
    d.ellipse((1,29,47,38),fill=SHADE)
    for i,(u,v,w,h) in enumerate([(11,30,25,28),(27,33,19,20),(1,34,19,17),(18,36,13,12),(36,35,10,9)]):
        cliff(d,u,v,w,h,p,(i+alt)%2,p==RIME)
    for u,v in [(6,36),(32,35),(15,35),(39,29)]:
        d.line((u-1,v,u+2,v),fill=p[1])
        d.line((u,v-1,u+1,v-1),fill=p[3])
    return im


def prism(d,x,y,w,h,p,tilt):
    u=x+tilt
    b=y-h
    t=b+h//4
    d.polygon([(x-w,y-2),(u-w,t),(u,b),(u+w,t+1),(x+w-1,y),(x-2,y+2)],fill=p[1],outline=p[0])
    d.polygon([(x-w+1,y-3),(u-w+1,t),(u-1,b+2),(u+1,t+3),(x-1,y)],fill=p[3])
    d.polygon([(u,b+2),(u+w-1,t),(u+1,t+3)],fill=p[2])
    d.line((u-w+1,t,u,b+1,u+1,t+2,x,y),fill=p[4])
    d.line((u+2,t+2,u+w-1,t+1),fill=p[3])
    d.line((x+2,y-3,u+w-2,t+4),fill=p[2])
    d.line((x-w+2,y-4,x-1,y),fill=p[2])
    if h>=20:
        c=u-w//2
        d.line((c-1,t+9,c+1,t+5),fill=p[4])
        d.line((c,t+12,c+2,t+9),fill=p[4])
        d.point((u+w-2,t+6),fill=p[3])


@catalog("ice_shard","amethyst","crystals","crystal","ore")
def mineral(name,style,f):
    large=name in ("ice_shard","amethyst","crystals")
    p=LIGHTS[style]
    w,h=(49,46) if large else (32,32)
    im,d=board(w,h)
    ice=name=="ice_shard" and style=="quartz"
    ground=RIME if ice else ROCKS["char"]
    d.ellipse((0,h-10,w-1,h-1),fill=SHADE)
    if large:
        cliff(d,3,41,41,19,ground)
        prism(d,36,36,8,24,p,2)
        prism(d,14,35,8,31,p,-4)
        prism(d,25,40,10,39,p,2)
        prism(d,8,39,5,16,p,-3)
        prism(d,35,41,5,18,p,4)
        for i,r in [(1,12),(11,9),(39,8)]:cliff(d,i,43,r,7,ground,1,ice)
    else:
        cliff(d,3,29,27,19,ground,1)
        prism(d,12,25,7,23,p,-2)
        prism(d,22,27,6,16,p,2)
        prism(d,7,28,4,12,p,-3)
        cliff(d,12,30,12,7,ground,0)
    return im


@catalog("floe")
def ice_disk(name,style,f):
    im,d=board(33,21)
    d.ellipse((0,9,32,20),fill="#417da9")
    d.arc((0,7,32,20),28,162,fill=AZURE[3])
    d.polygon([(2,9),(12,6),(27,7),(30,11),(24,17),(9,16),(2,13)],fill=AZURE[2],outline=AZURE[1])
    d.polygon([(1,10),(7,5),(16,3),(24,4),(31,9),(25,13),(11,14)],fill=RIME[3],outline=RIME[1])
    d.line((3,10,8,6,19,4,23,5),fill=RIME[4],width=2)
    d.line((14,12,18,9,15,8),fill=RIME[2])
    d.line((7,10,11,8),fill=RIME[4])
    return im


@catalog("fossil")
def ribs(name,style,f):
    im,d=board(51,29)
    d.ellipse((0,19,50,28),fill=SHADE)
    p=ROCKS["iron"]
    cliff(d,0,25,22,14,p,1)
    cliff(d,24,25,26,16,p,0)
    for w,c in [(5,REED[0]),(3,BRASS[4])]:
        d.line((4,13,21,10,32,12,48,18),fill=c,width=w)
    for i in range(6):
        u=6+i*6;b=12+int(abs(i-2)*1.5)
        d.arc((u,b-4,u+8,b+10),76,228,fill=REED[0],width=4)
        d.arc((u+1,b-4,u+8,b+9),82,230,fill=LIGHT,width=2)
        d.rectangle((u,b-5,u+3,b-2),fill=BRASS[4],outline=REED[0])
    return im


def vein(p,name,x,y,v):
    if name in ("boulder","rock","quarry","stones","standing","cairn"):
        k=p.terrain((x,y))
        if p.base in ("snow","drift") or k in ("snow","snowbank","drift","ice","snowpath"):style="ridge"
        elif p.base in ("cave","limestone") or k in ("cave","crag","ash","basalt","slate"):style="char"
        elif k in ("bluff","sand","dust","trail","shell","dunes"):style="tuff"
        elif k in ("clay","claypath","marl") or "mine" in p.id:style="iron"
        elif k in ("fern","shadow","moss","lawn","meadow","pine"):style="moss"
        else:style="shale"
        return style+str(v%2)
    if name=="ice_shard" and p.id=="alola_life":return "garnet"
    if name=="ice_shard" and p.id=="alola_hope":return "amethyst"
    return {"ice_shard":"quartz","amethyst":"amethyst","ore":"ore","crystals":"turquoise",
            "crystal":"quartz" if v%3 else "turquoise"}.get(name)
