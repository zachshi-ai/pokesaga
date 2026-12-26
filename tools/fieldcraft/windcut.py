"""Wind-sculpted sandstone for the two arid roads. All work is inside
the original banks, away from the timber bridge decks and their railings."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .tiles import speckle
from .underfoot import field


def ledges(d,p):
    """The deepest facet sits above an actual collision edge. Horizontal
    beds continue across the block seam, leaving shadowed notches between
    buttresses. South, east and west faces get different depths."""
    loose=p.land=="bluff"
    floor=p.dry & ~p.step | p.encounters
    shelf=loose & np.roll(floor,-1,axis=0)
    for x,y in p.cover|p.support|p.reserved:
        loose[y,x]=False
    for j,i in np.argwhere(shelf & loose):
        i,j=int(i),int(j)
        u=i*16
        v=(j+1)*16-1
        # Stop a cap before it can overwrite a higher trail or rail.
        maxh=29 if loose[j-1,i] else 14
        for start in (0,8):
            a=u+start
            n=speckle(a//8,j,611)
            high=min(maxh,18+int(4*np.sin(a*.022+j))+int(n%6))
            t=v-high
            edge="#7e4c44" if start or loose[j,i-1] else "#673f42"
            lit="#ecab76" if n%3 else "#d99465"
            d.polygon([(a,t+2),(a+2,t),(a+6,t),(a+7,t+2),(a+7,v-2),
                       (a+5,v),(a,v-1)],fill="#995d50",outline=edge)
            d.polygon([(a+1,t+3),(a+5,t+2),(a+6,t+4),(a+5,v-4),(a+1,v-2)],
                      fill="#c67e5b" if n%4 else "#b26e56")
            d.line((a,t+3,a+2,t+1,a+6,t+1,a+7,t+2),fill="#f0b883",width=2)
            d.line((a+1,t+4,a+5,t+3,a+6,t+5),fill=lit)
            d.line((a+1,t+5,a+2,v-6),fill="#dfa474")
            if n%5<3:d.line((a+4,t+6,a+3,t+8,a+5,t+11),fill="#995d50")
            for depth in (6,14):
                seam=v-depth+int(np.sin(a*.046)*1.8)
                if seam<t+6:continue
                d.line((a,seam,a+5,seam+1,a+7,seam),fill="#915346")
                d.line((a+1,seam+1,a+4,seam+2),fill=lit)
            if n%7<2:
                d.polygon([(a-1,v-1),(a+1,v-4),(a+4,v-4),(a+6,v)],fill="#b67658",outline=edge)
                d.line((a+1,v-3,a+3,v-4),fill="#f2b16e")
    for shift in (-1,1):
        bank=loose&np.roll(floor,shift,axis=1)&~shelf
        for j,i in np.argwhere(bank):
            i,j=int(i),int(j)
            u=i*16+(15 if shift<0 else 0)
            v=j*16
            for k,c in enumerate(("#734540","#a2614d","#be7555","#e49f6c","#edb780")):
                a=u+shift*k
                d.line((a,v,a,v+15),fill=c)
            for off in (4,12):
                d.line((u,v+off,u+shift*4,v+off-1),fill="#a06453")


def bands(im,p):
    # Warm exposed sand on the mount stops and deeper compacted clay
    # on the ordinary foot trails. Tint carries across gravel boundaries.
    dust=p.dry&np.isin(p.land,("sand","dust","dunes"))
    dry=dust&np.isin(p.road,("trail","dirt",""))
    yy,xx=np.nonzero(dry)
    l=max(0,int(xx.min())-2)
    r=min(p.w,int(xx.max())+3)
    t=max(0,int(yy.min())-2)
    b=min(p.h,int(yy.max())+3)
    zone=np.s_[t:b,l:r]
    w,h=16*(r-l),16*(b-t)
    # Only work with local ground pixels. The door, steps, machine pads
    # and their painted shadows are separate layers.
    def up(mask):
        return field(ndimage.gaussian_filter(mask[zone].astype("float32"),.49),w,h)
    view=im.crop((l*16,t*16,r*16,b*16))
    arr=np.array(view)
    y,x=np.nonzero(np.repeat(np.repeat(dry[zone],16,0),16,1))
    road=up(p.road=="dirt")[y,x]
    plain=up(p.road=="")[y,x]
    curl=np.sin(x*.055+y*.11)+.7*np.sin(y*.036-x*.042)
    wind=np.cos(y*.29+.9*curl+x*.035)+np.sin(y*.069+x*.038)
    pigment=np.where(wind>1.49,4,np.where(wind< -1.41,-4,0))
    pigment-=np.rint(8*road).astype(int)
    if p.id=="kalos_9":
        # Abrupt square corners in the saddle stops used to resemble
        # a paving change. Feather light sand out into the verge.
        sun=up(p.land=="sand")[y,x]
        hard=(p.land[zone][y//16,x//16]=="sand").astype(int)
        pigment+=np.rint((sun-hard)*17*plain).astype(int)
    tone=np.array([1.,.85,.6])
    before=arr[y,x,:3].astype("int16")
    arr[y,x,:3]=np.clip(before+np.rint(tone*pigment[:,None]),0,255)
    im.paste(Image.fromarray(arr),(16*l,16*t))


def flats(p):
    def paint(im):
        bands(im,p)
        d=ImageDraw.Draw(im)
        ledges(d,p)
        # A few clumps of dry grass and wind streaks cluster on the
        # upwind side of rock. None double as encounter cells.
        shoulder=p.dry & ~p.encounters & ~p.step & (p.road=="")
        clear=ndimage.distance_transform_edt(shoulder)
        for j,i in np.argwhere(shoulder):
            i,j=int(i),int(j)
            if (i,j) in p.reserved or (i,j) in p.cover:continue
            n=speckle(i,j,p.salt)
            u=i*16+7
            v=j*16+8
            if clear[j,i]<=1.1 and n%16==4:
                d.ellipse((u-5,v,u+7,v+4),fill="#c08b55")
                for dx,tall in ((-6,5),(-3,8),(0,6),(3,9),(6,4)):
                    a=u+dx//2
                    d.line((a,v+2,u+dx-1,v-tall+2),fill="#876443",width=2)
                    d.line((a,v,u+dx-1,v-tall),fill="#ae974b",width=2)
                    d.line((u+dx-1,v-tall,u+dx,v-tall+2),fill="#ffdf7d")
            elif clear[j,i]>=1.5 and n%8==0:
                for dx,dy in ((-3,-4),(2,1),(-2,5)):
                    a=u+dx
                    b=v+dy
                    for off,c in ((0,"#c99657"),(1,"#f2cd87")):
                        d.line((a-5,b+off,a,b+1+off,a+4,b+off),fill=c)
    p.feature(paint)
