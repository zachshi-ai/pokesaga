"""Foundations for curved roofs, freestanding exhibits and open arcades.
Trim unused rear corners where the sloping roof clears the player's head.
Keep all front walls, entrances, story anchors and background banks.
"""
import numpy as np
from PIL import ImageDraw
from .tiles import sprite
from .plan import adjacent

STONE=("#484b62","#777e91","#afaeb4","#f6e8cb")
OCHRE=("#674b46","#96634a","#cf9670","#ffdc91")
INDIGO=("#423b5d","#525779","#848caa","#cbd4dc")
BRASS=("#543840","#9c6941","#db984f","#ffe78a")


def joints(d,l,t,r,b,palette):
    ink,low,mid,hi=palette
    d.rectangle((l,t,r,b),fill=ink)
    for j,v in enumerate(range(t+1,b,6)):
        d.line((l+1,v,r-1,v),fill=hi)
        d.rectangle((l+1,v+1,r-1,min(b-1,v+4)),fill=mid)
        for u in range(l+6+j%2*7,r-1,14):
            d.line((u,v,u,min(b-1,v+4)),fill=low)
            if u+1<r:d.line((u+1,v,u+1,min(v+3,b-1)),fill=hi)


def duct(d,l,t,palette):
    ink,low,mid,hi=palette
    d.rectangle((l,t+5,l+11,t+17),fill=low,outline=ink)
    d.line((l+2,t+5,l+2,t+15),fill=mid,width=2)
    d.rectangle((l-1,t+1,l+12,t+7),fill=mid,outline=ink)
    d.line((l,t+2,l+11,t+2),fill=hi)
    for j in (4,7):d.line((l+j,t+4,l+j,t+6),fill=low)


def setbacks(p):
    """Only release support on the original walking surface, reached
    directly from the open edge. Avoid underpasses, turns under tall
    eaves or shaving enough off a building to skip a story barrier."""
    if not p.door_art:return
    stamp=p.data["street_blocked"]
    supports=set(map(tuple,stamp))
    pockets=set()
    for x,y,l,t,r,key in p.door_art:
        kind=key.split("/")[-1].removesuffix(".png")
        if kind not in ("town_clinic","town_forest","k_mart","town_station_modern",
                        "k_palace","k_jouste","k_coronation"):continue
        anchor=next(a for n,i,j,a in p.props if (n,i,j)==(key,x,y))
        dx=x*16+8-anchor[0]
        dy=y*16+16-anchor[1]
        alpha=np.asarray(sprite(key).convert("RGBA"))[:,:,3]
        for j in range(t,y-1):
            for i in range(l,r+1):
                q=(i,j)
                if q not in supports:continue
                u=16*i-dx
                v=16*j-dy
                tile=alpha[max(v,0):max(v+16,0),max(u,0):max(u+16,0)]
                head=alpha[max(v-5,0):max(v+11,0),max(u+2,0):max(u+14,0)]
                if (tile>=128).sum()>(128 if kind=="town_clinic" else 113) or (head>=128).sum()>49:continue
                if q in p.reserved or p.wet[j,i] or p.step[j,i]:raise ValueError((p.id,q))
                pockets.add(q)
    # A second corner sometimes becomes accessible only via the first.
    # Sealed alleys belonging to another elevation stay sealed.
    remove=set()
    while True:
        fringe={pt for pt in pockets-remove if any(p.inside(a) and
                (p.dry[a[1],a[0]] or a in remove) for a in adjacent(pt))}
        if not fringe:break
        remove.update(fringe)
    for i,j in remove:
        p.support.remove((i,j))
        p.fixed[j,i]=False
        p.dry[j,i]=True
        p.hard.discard((i,j))
    stamp[:]=[q for q in stamp if tuple(q) not in remove]


def court(d,l,t,r,b,color):
    # Recess a service court behind the two towers.
    from .borders import daisies
    d.rounded_rectangle((l,t+1,r,b),6,fill="#508945",outline="#395c41")
    for x in range(l+8,r-3,14):
        for v in range(t+9,b-3,15):daisies(d,x,v,color)
    for j in range(t+3,b-1,5):
        d.point((l+2,j),fill="#94c76b")
        d.point((r-2,j),fill="#94c76b")


def foundations(p,im):
    d=ImageDraw.Draw(im)
    for _,y,x0,y0,x1,resource in p.door_art:
        style=resource.split("/")[-1].removesuffix(".png")
        assert p.fixed[y,x0:x1+1].all() and not p.wet[y0:y+1,x0:x1+1].any()
        l,t,r,b=x0*16,y0*16,x1*16+15,y*16+15
        if style=="town_salon":
            for a in (l,r-10):
                joints(d,a,t+4,a+10,b-1,OCHRE)
                for v in (t+1,t+26,b-12):d.rounded_rectangle((a+1,v,a+9,v+9),3,fill="#66884c",outline="#465b41")
        elif style=="k_mill":
            # Braced outer buttresses support the wide gallery.
            for a,f in ((l+8,1),(r-8,-1)):
                d.line((a,t+4,a+f*7,t+29,a,b-5),fill=OCHRE[0],width=11)
                d.line((a-1,t+4,a+f*7-1,t+29,a-1,b-5),fill=OCHRE[2],width=7)
                d.line((a-3,t+4,a+f*7-3,t+29,a-3,b-5),fill=OCHRE[3])
                joints(d,a-7,b-14,a+7,b-1,STONE)
                duct(d,a-5,t,OCHRE)
        elif style=="k_belfry":
            court(d,l,t,r,b,0)
            for u in range(l+10,r-6,20):
                d.ellipse((u-7,b-16,u+7,b-3),fill="#9c6d48",outline="#774a46")
                d.ellipse((u-5,b-15,u+5,b-7),fill="#e6a457")
        elif style in ("k_coronation","k_palace"):
            joints(d,l+1,b-23,r-1,b-1,STONE)
        elif style=="k_keep":
            joints(d,l+1,b-22,r-1,b-1,OCHRE)


def support_console(im,key,x,y):
    # The screen and crystal have broad tops over a thin pedestal. Give
    # all three occupied cells a base without covering the display.
    d=ImageDraw.Draw(im)
    u=x*16+8
    v=y*16+15
    crystal=key=="xy_powercore"
    garland=key=="kalos_rosette"
    ink,low,mid,hi=BRASS if garland else INDIGO
    d.rounded_rectangle((u-23,v-13,u+22,v),4,fill=low,outline=ink)
    d.rounded_rectangle((u-22,v-15,u+21,v-4),3,fill=mid,outline=ink)
    d.line((u-20,v-14,u+19,v-14),fill=hi)
    for i in (-1,1):
        a=u+16*i
        d.rectangle((a-4,v-11,a+3,v-6),fill=low,outline=ink)
        if garland:
            d.line((a-2,v-8,a,v-10,a+1,v-8),fill=hi)
        else:
            d.line((a-2,v-9,a+1,v-9),fill="#68edce" if crystal else "#ff9278")
