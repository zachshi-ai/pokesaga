"""Follow the two routes to the summit from their real arrival squares.
The basalt gap can only be jumped towards the splintered end of the bridge.
"""
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .tiles import speckle
from .relic import start
from .habitation import INK, GOLD, PALE
from .ascent import cairn
from .karst import lip

# map number, threshold, field zoom and overlooks
STOPS={
    573:((79,57),1.6,[[79,56,10,9,44],[43,19,8,6,39],[31,25,9,10,32,1.38],
                         [56,49,20,8,0,1.36]]),
    587:((50,60),1.62,[[50,59,8,8,32],[27,39,9,9,13,1.41]]),
    588:((17,23),1.61,[[19,23,11,8,35],[12,6,9,7,17]]),
    589:((81,26),1.52,[[35,16,12,11,49,1.12],[81,25,9,8,33]]),
    590:((30,26),1.63,[[29,26,10,6,23],[30,9,10,9,7,1.36]]),
    591:((13,29),1.56,[[13,28,9,8,35],[21,21,7,7,12,1.34]]),
    592:((29,22),1.49,[[30,31,13,10,20,1.25],[33,8,10,8,30],[29,23,7,5,17]]),
    593:((28,11),1.67,[[16,16,9,8,9,1.45]]),
    594:((50,60),1.62,[[50,59,8,8,32],[27,39,9,9,13,1.41]]),
    595:((7,27),1.52,[[35,16,12,11,49,1.12],[7,26,9,8,33]]),
    596:((4,22),1.66,[[4,21,9,8,32],[18,7,12,7,13,1.4]])}


def prepare(p):
    n=p.data.get("unova_zone_id")
    if p.region!="b2" or n not in STOPS:return
    pos,zoom,views=STOPS[n]
    start(p,pos)
    p.art["field_framing"]={"zoom":zoom,"views":views}
    if n in (589,595,592):
        border=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
        ignore=p.fences.keys()|p.reserved|p.arrivals|p.ports
        picks=[]
        for j,i in zip(*((border>=3)&(border<=4)).nonzero()):
            x,y=int(i),int(j)
            if y<=3 or y>=p.h-3 or x<=2 or x>=p.w-3:continue
            if speckle(x,y,339)%6 or (x,y) in ignore:continue
            if any(abs(a-x)+abs(b-y)<6 for a,b in picks):continue
            picks.append((x,y))
        p.depth.append(lambda pic:scrub(pic,p,picks))
    if n in (587,589,594,595):
        p.depth.append(lambda pic:abutments(pic,p,n))
    elif n==593:p.depth.append(lambda pic:broken(pic,p))
    elif n==590:p.depth.append(lambda pic:pilots(pic,p))
    elif n==596:p.depth.append(lambda pic:carpet(pic,p))
    elif n==573:p.depth.append(lambda pic:approach(pic,p))
    elif n==588:p.depth.append(lambda pic:twoways(pic,p))


def scrub(pic,p,picks):
    from .groves import foliage
    d=ImageDraw.Draw(pic)
    for x,y in picks:
        n=speckle(x,y,700)
        u=x*16+8;v=y*16+10
        if n%4==0:
            cairn(d,u,v)
        elif n%4==1:
            for i in (2,4,11,17):
                k=u-9+i;z=v+i%4
                d.line((k-5,z,k-2,z-4,k+2,z-1,k+4,z-7),fill="#955c47",width=2)
                d.line((k-5,z-2,k-2,z-6,k+2,z-3,k+4,z-9),fill="#e9ad67",width=2)
        else:
            # Keep shrubs on the shelf behind the lips of the cliffs.
            im=foliage("cedar" if n%3 else "beech")
            pic.alpha_composite(im,(u-im.width//2,v-im.height+3))


def abutments(pic,p,n):
    # The upper and lower decks retain separate masks. All metalwork
    # goes on the ends so there is no apparent barrier across the water.
    if n in (587,594):
        from .underfoot import tracks,field
        # Darken the actual damp strips and lighten the worn stones around bends.
        a=np.array(pic)
        delta=ndimage.distance_transform_edt(p.dry.repeat(4,0).repeat(4,1))
        ink=np.clip(1.-delta/7,0,1)*(-23)+tracks(p)/15.
        shade=np.rint(field(ink,p.w*16,p.h*16)).astype("int16")
        which=p.dry.repeat(16,0).repeat(16,1)
        a[which,:3]=np.clip(a[which,:3]+shade[which,None],0,255)
        pic.paste(Image.fromarray(a))
    d=ImageDraw.Draw(pic)
    light=n in (594,595)
    shade,edge=("#39799d","#a1ebff") if light else ("#9a4f48","#ffce89")
    for l,r,t,b,vertical in p.art["overpass"]["arches"]:
        if vertical:
            caps=[(x*16+i,y*16+8)for x,i in ((l,3),(r,12))for y in (t-1,b+1)]
        else:
            caps=[(x*16+8,y*16+i)for x in (l-1,r+1)for y,i in ((t,3),(b,12))]
        for x,y in caps:
            d.rectangle((x-4,y-7,x+4,y+3),fill=shade,outline=INK)
            d.rectangle((x-5,y-8,x+5,y-3),fill=edge,outline=INK)
            d.line((x-3,y-6,x+3,y-6),fill=PALE)
            d.line((x-2,y-1,x+2,y-1),fill=GOLD)


def broken(pic,p):
    d=ImageDraw.Draw(pic)
    # No bridge tile is walkable over the missing span. Show the full
    # four-cell gap and keep the game's left-only jump glyph.
    a=15*16;b=14*16
    assert p.fixed[14:18,15].all()
    for x in (14,16):
        assert p.dry[14:18,x].all()
    d.rectangle((a,b-8,a+15,b+72),fill="#191a30",outline=INK)
    for i in (2,9,18,32,39,52):
        d.line((a+6,b+i,a+8,b+i+1),fill="#37405a")
    for j in range(8):
        v=b+8*j
        splinter=2+speckle(j,8)%6
        for x,s in ((a-15,1),(a+30,-1)):
            q=x+s*16
            board="#94624b" if s>0 else "#b37b52"
            d.polygon([(x,v),(q,v),(q+s*splinter,v+3),(q-2*s,v+4),(q+s,v+7),(x,v+7)],
                      fill=board,outline=INK)
            d.line((x+2*s,v+1,q-2*s,v+1),fill="#f3c779")
            d.point((x+4*s,v+4),fill=INK)
    for x in (a-13,a+28):
        for v in (b-3,b+67):
            d.rectangle((x-3,v-10,x+3,v+1),fill="#906244",outline=INK)
            d.ellipse((x-4,v-12,x+4,v-7),fill="#f5c471",outline=INK)
    for j in range(14,18):lip(d,16,j,"left")


def pilots(pic,p):
    from .twins import RISERS
    d=ImageDraw.Draw(pic)
    # Dashes count the west, middle and east pairs of stairways.
    for index,(west,east,_,_) in enumerate(RISERS):
        for x,c in ((west,"#f4c081"),(east,"#9ae5fa")):
            for i in range(index+1):
                u=16*x+8+4*i-index*2
                d.rectangle((u-1,26*16+10,u+2,26*16+14),fill=INK)
                d.rectangle((u,26*16+11,u+1,26*16+13),fill=c)
    for a,b in [(10,20),(15,20),(44,20),(53,20),(9,4),(15,4),(44,5),(52,5)]:
        if not p.fixed[b-1,a] or not p.dry[b,a]:continue
        u=a*16+8;v=b*16-8
        d.rectangle((u-4,v-7,u+4,v+6),fill="#693e3c",outline=INK)
        d.rectangle((u-2,v-5,u+2,v+2),fill="#f0a859")
        d.line((u,v-4,u,v),fill=PALE)


def carpet(pic,p):
    d=ImageDraw.Draw(pic)
    # A staggered apron opens onto the corridor. The two edges end
    # together in a forked carpet in front of the stairs, clear of the exit.
    for j in range(6,9):
        for i in range(8+j%2,11):
            if not p.dry[j,i]:continue
            x=i*16;y=j*16
            d.rectangle((x,y,x+15,y+15),fill="#82747f",outline="#584f62")
            d.line((x+1,y+1,x+13,y+1),fill="#aea1a0")
    for y in (103,133):
        d.line((179,y,452,y),fill=INK,width=4)
        d.line((179,y,452,y),fill=GOLD,width=2)
    d.polygon([(180,105),(451,105),(443,118),(451,131),(180,131),(188,118)],fill="#78507d",outline=INK)
    for u in range(210,448,48):d.line((u-5,117,u,113,u+5,117,u,121,u-5,117),fill="#dfa495",width=2)


def twoways(pic,p):
    d=ImageDraw.Draw(pic)
    for x,y,bright in [(10,4,False),(14,4,True),(17,23,False),(21,23,True)]:
        u=x*16+8;v=y*16+9
        hue="#91eafa" if bright else "#ffd18a"
        d.ellipse((u-6,v-5,u+6,v+4),fill="#54445c",outline="#8a6e55")
        if bright:d.polygon([(u-4,v),(u,v-4),(u+4,v),(u,v+3)],fill=hue)
        else:
            d.ellipse((u-4,v-3,u+3,v+2),fill=hue)
            d.ellipse((u-1,v-4,u+3,v),fill="#54445c")


def approach(pic,p):
    d=ImageDraw.Draw(pic)
    for x in range(36,74):
        for row in (48,50):
            z=row*16+(13 if row==50 else 2)
            u=x*16
            d.line((u,z,u+15,z),fill="#c09979",width=2)
            d.line((u,z-1,u+15,z-1),fill="#f2d296")
        if x%5==3:
            u=x*16+8;v=49*16+8
            d.polygon([(u-10,v),(u,v-7),(u+10,v),(u,v+7)],fill="#c29470",outline="#816459")
            d.line((u-6,v,u,v-4,u+6,v,u,v+4,u-6,v),fill="#fbe3a6")
    # Make the change from plaza masonry to loose sand visible at both ends.
    for x in (46,47):
        for j in range(18,20):
            if not p.dry[j,x] or (x,j) in p.reserved:continue
            for i in range(10):
                k=speckle(i,j,x)
                u=x*16+13+k%7;v=j*16+2+k//23%12
                d.line((u,v,u+2,v),fill=("#fae2a8","#c29867","#f4d587")[i%3])
