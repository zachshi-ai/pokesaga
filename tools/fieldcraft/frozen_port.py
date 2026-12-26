"""A staggered trail through the firs and the frozen freight pier."""
from PIL import ImageDraw, Image
import numpy as np
from scipy.ndimage import distance_transform_edt
from .tiles import speckle, surface
from . import marina

SHADOW="#7088a6"
ICE="#b2d5e3"
RIM="#deedf1"
FRESH="#f7fcfb"
INK="#405673"


def coldstore(pic):
    """Two insulated bales in a sling. Each occupies two by three cells."""
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((1,15,31,59),radius=3,fill="#5f7884")
    for y in (18,37):
        d.rectangle((1,y,30,y+18),fill="#527596",outline=INK)
        d.rectangle((2,y+2,29,y+7),fill="#80aabe",outline=INK)
        d.line((4,y+3,27,y+3),fill="#bcd7dd")
        for i in (6,23):
            d.line((i,y,i,y+16),fill=INK,width=3)
            d.line((i,y+1,i,y+15),fill="#90c3ca")
        d.rectangle((11,y+10,18,y+14),fill="#efefda",outline=INK)
        d.line((13,y+12,16,y+12),fill="#b17049")
        d.line((2,y+17,29,y+17),fill="#93aaba")
    d.rounded_rectangle((1,4,30,23),radius=4,fill=ICE,outline=SHADOW)
    d.rounded_rectangle((2,4,29,19),radius=4,fill=FRESH)
    for i in (8,24):
        d.line((i,4,i,19),fill="#9fb7cc",width=2)
        d.line((i,4,i,10),fill="#e0f5fb")
    d.line((11,21,12,26,13,20),fill=RIM,width=2)


def snow_tracks(p,im):
    # The two-cell ploughed routes are continuously worn, with pale powder
    # deposited at the sides. The sprite soles and posts remain unobscured.
    source=np.array(im)
    mask=np.zeros(source.shape[:2],bool)
    for _,c in surface("snowpath",4).getcolors():
        mask |= np.all(source[:,:,:3]==c,axis=-1)
    mask &= (source[:,:,3]==255)
    from scipy.ndimage import binary_fill_holes
    mask=binary_fill_holes(mask)&np.repeat(np.repeat(p.road=="snowpath",16,0),16,1)
    for x,y,_ in p.mats:mask[16*y:16*y+6,16*x:16*x+16]=False
    mask[16*46:16*47,:16]=False
    # Angle marks at the upper entrance stay legible.
    mask[5*16:6*16,15*16:16*16]=False
    width=distance_transform_edt(mask)
    y,x=np.indices(width.shape)
    undulation=.9*np.sin((x+y)/6)+.45*np.sin((x-y)/3)+.6*np.sin((x+2*y)/17)
    depth=width+undulation
    for limit,tint in [(90,(183,203,217)),(7,(187,207,221)),(5,(195,215,227)),
                       (3,(210,228,235)),(1,(219,236,240))]:
        source[mask&(depth<limit),:3]=tint
    im.paste(Image.fromarray(source))
    d=ImageDraw.Draw(im)
    for j,i in zip(*np.nonzero(p.road=="snowpath")):
        i,j=int(i),int(j)
        seed=speckle(i,j,p.salt)
        for k in range(2):
            u=i*16+seed%12+2
            v=j*16+(seed//12)%11+3
            if width[v,u]>5:
                d.line((u,v,u+1+k%2,v),fill=("#98afcd","#d6e8ed","#afcadd")[k])
                if not k:d.point((u+1,v+1),fill=RIM)
            seed=speckle(i+101*k,j+12,seed%300)
    # Impressions fade as they approach the shrine. Avoid ceremonial stone.
    for i,j,n,dx,dy in [(15,9,11,0,1),(15,17,8,0,1),(10,25,9,0,1),
                        (2,43,6,1,0),(21,29,8,0,-1),(6,19,6,-1,0),
                        (27,19,6,-1,0),(6,50,8,1,0),(15,39,9,0,1)]:
        for a in range(n):
            side=2 if a%2 else -2
            u=i*16+dx*8*a+dy*side
            v=j*16+dy*8*a-dx*side
            if width[v,u]<5:continue
            for z in (-2,-1,0,2):
                b=u+dx*z
                c=v+dy*z
                d.line((b-dy,c+dx,b+dy,c-dx),fill="#86a6bc" if z else "#9eb9d0")
            d.line((u-2*dx-dy,v-2*dy+dx,u-2*dx+dy,v-2*dy-dx),fill=RIM)
    # The straight run between the pines is a sled lane.
    for i in (15*16-8,15*16+7):
        for v in range(35*16+7,49*16-5):
            if width[v,i]<4 or v%41 in (0,1):continue
            d.point((i,v),fill="#95b2c6")
            d.point((i+1,v),fill="#d9ebf2")


def floe(d,x,y,w):
    # Flat shards in the swell, without a dark outline suggesting a ledge.
    points=[(0,2),(4,0),(w-3,0),(w,3),(w-7,5),(3,5)]
    d.line((x-3,y+6,x+w-4,y+6,x+w,y+4,x+w+4,y+4),fill="#679dcc")
    for dy,c in ((1,"#6796b9"),(0,"#a5d1e4")):
        d.polygon([(x+i,y+j+dy) for i,j in points],fill=c)
    d.line((x+2,y+2,x+5,y+1,x+w-5,y+1),fill="#d4f2f3")
    d.line((x+6,y+4,x+w-8,y+4),fill="#83b5d6")


def pier(p,im):
    d=ImageDraw.Draw(im)
    for j in (53,54):
        for i in range(1,22):
            if p.wet[j,i]:raise ValueError("dock extends into the water")
            im.paste(surface("quay",speckle(i,j,103)%5),(i*16,j*16))
    d.line((16,847,176,847),fill="#b4c7cf")
    d.line((208,847,335,847),fill="#b4c7cf")
    for l,r in ((17,60),(84,244),(276,334)):
        for v,c in enumerate((SHADOW,FRESH,ICE,SHADOW)):
            d.line((l,877+v,r,877+v),fill=c)
    for i in (1,7,16):
        if not p.fixed[54,i]:raise ValueError(("floating mooring",i))
        u=i*16+8
        d.ellipse((u-7,870,u+7,875),fill="#7995ad")
    # Track leading to the passenger ship. The sailor stands on 4,55.
    d.rectangle((62,873,82,895),fill="#98a5ad",outline=INK)
    for v in range(874,895,4):
        d.line((63,v,81,v),fill="#e0edf0")
        for i in (64,79):d.line((i,v,i+1,v),fill=INK)
    for i in (54,90):
        d.polygon([(i-3,880),(i,884),(i+3,880)],fill=FRESH)
        d.line((i-3,883,i,886,i+3,883),fill="#986543")
    for i,j,w in ((13,61,13),(15,60,19),(26,57,17),(28,57,12),
                  (4,62,12),(22,63,23),(9,59,16),(29,61,20),(11,62,22)):
        if not p.wet[j,i] or not p.wet[j,i+1]:raise ValueError(("drift",i,j))
        floe(d,i*16,j*16+speckle(i,j,1)%10,w)


def winter(p):
    # The raised yellow loading jib used a small walk-mask fragment at
    # its base. It has no connection to the playable wharf.
    for j in (47,48):
        for i in (22,23):
            if (i,j) in p.reserved or p.wet[j,i]:raise ValueError("occupied crane")
            p.data["physics"]["collision"][j][i]=1
            p.fixed[j,i]=True
            p.dry[j,i]=False
            p.hard.add((i,j))
    p.depth.append(lambda im:snow_tracks(p,im))
    p.depth.append(lambda im:pier(p,im))
    crossroads(p)


def lantern(d,u,v):
    """Stone base and ochre lamp; collides only at its base."""
    d.ellipse((u-7,v-5,u+7,v),fill="#95b5c8")
    d.rectangle((u-5,v-6,u+5,v-2),fill="#75859e",outline=INK)
    d.rectangle((u-3,v-16,u+3,v-5),fill=SHADOW,outline=INK)
    d.line((u-2,v-14,u-2,v-6),fill=RIM)
    d.rectangle((u-5,v-21,u+5,v-12),fill="#b77c53",outline=INK)
    d.rectangle((u-3,v-20,u+3,v-14),fill="#f5bf65",outline="#d49354")
    d.rectangle((u-1,v-19,u+1,v-15),fill="#fff9b5")
    d.polygon([(u-7,v-20),(u-4,v-25),(u+4,v-25),(u+7,v-20)],fill=ICE,outline=INK)
    d.line((u-5,v-22,u-4,v-24,u+4,v-24,u+5,v-22),fill=FRESH)


def marker(pic,left):
    d=ImageDraw.Draw(pic)
    d.ellipse((0,14,31,30),fill=SHADOW)
    d.ellipse((0,11,31,28),fill=ICE,outline="#89a6c5")
    d.ellipse((1,10,30,25),fill=RIM)
    if not left:
        marina.route_marker(d,16,28)
        d.line((8,4,23,4),fill=FRESH,width=2)
        d.line((10,3,16,3),fill=FRESH)
        d.line((6,7,27,7),fill=RIM)
        return
    for a in (-1,1):
        d.line((16,22,16+13*a,14),fill="#88644b",width=2)
        d.line((16+11*a,15,16+11*a,12),fill="#5b493c")
    for x,y,r in ((16,20,9),(17,9,7)):
        d.ellipse((x-r,y-r,x+r,y+r-1),fill=ICE,outline=SHADOW)
        d.ellipse((x-r+1,y-r+1,x+r-2,y+r-4),fill=FRESH)
    d.line((12,16,11,23),fill="#ae3f53",width=3)
    d.line((9,14,14,16,21,16,24,14),fill="#983b4a",width=3)
    d.line((10,14,15,15,20,15,23,14),fill="#ea5d57")
    for i in (15,21):
        d.line((i,8,i,9),fill=INK,width=2)
    for j in (20,24):
        d.rectangle((16,j,17,j+1),fill=INK)
    d.polygon([(18,10),(25,10),(18,12)],fill="#e28031")
    d.rectangle((9,5,23,6),fill=INK)
    d.polygon([(12,5),(13,0),(20,0),(21,5)],fill=INK)
    d.line((13,4,20,4),fill="#679ab4")


def crossroads(p):
    from .bungalows import uri
    # Keep all four outer faces of each island solid, including the two
    # cells hidden by the former firs. No prop sticks into a walking lane.
    for x,style in ((13,"snowman"),(17,"sign")):
        q=uri("quay_"+style)
        assert p.fixed[36:38,x-1:x+1].all()
        for rows in (p.art["p"],p.props):
            found=False
            for r in rows:
                if r[1:3]!=[x,37]:continue
                if r[0]!=q and not r[0].endswith(("/snow_fir.png","/snowtree.png")):
                    raise ValueError(("bad island",r))
                r[0]=q
                r[3]=[24,32]
                found=True
            if not found:raise ValueError("missing marker")
    marina.board(p,{(16,36),(16,37),(17,36),(17,37)},
        "往北穿过道馆旁的松林，尽头是雪峰神殿。\n沿雪橇印往南，码头西边有开往对战区的船。")
    def lights(im):
        d=ImageDraw.Draw(im)
        for i in (13,16):
            assert p.fixed[6,i] and (i,6) not in p.reserved
            lantern(d,16*i+8,111)
    p.depth.append(lights)
