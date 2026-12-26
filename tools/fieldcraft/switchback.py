"""206. The same position may be a cycling battle or the roof of a cave.

The bridge has its own surface. Don't bake it into the trail or turn its
traffic islands into obstacles below. The two switch points on the south
station are six rows apart and face in opposite directions.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from .tiles import speckle,sprite
from .boulevard import texture
from .bungalows import hip,brickwork,gable,uri,EDGE,IVORY,GOLD,ROOFS
from .civic import glass,sliding

STEEL=("#354159","#47627a","#648293","#8eb7bd","#dbedde")
MINT="#9ddec1"
AMBER="#ef9654"


def emblem(d,x,y,pen):
    """Side view of a road bike, on the station and the two painted lanes."""
    for i in (-8,8):
        d.ellipse((x+i-5,y-5,x+i+5,y+5),outline=pen,width=2)
    d.line((x-8,y,x-4,y-7,x+5,y-7,x+1,y,x-8,y),fill=pen,width=2)
    d.line((x-5,y-9,x+1,y,x+5,y-7,x+9,y),fill=pen,width=2)
    d.line((x-8,y-10,x-3,y-10),fill=pen,width=2)
    d.line((x+8,y,x+4,y-10,x+8,y-10),fill=pen,width=2)


def plate(d,x,y,end,colors=STEEL):
    ink,shade,body,light,rim=colors
    d.rectangle((x,y,end,y+9),fill=body,outline=ink)
    for v,c in ((1,rim),(2,light),(6,shade),(8,shade)):
        d.line((x+1,y+v,end-1,y+v),fill=c)
    for u in range(x+4,end-2,9):
        d.rectangle((u,y+4,u+1,y+5),fill=shade)
        d.point((u,y+4),fill=rim)


def station(im):
    d=ImageDraw.Draw(im)
    x,y=240,112*16
    # Rear. A second pair of brickwork cheeks and a short descent,
    # visible when cycling towards the entrance.
    d.rectangle((x-70,y-92,x+69,y-4),fill="#40525e",outline=EDGE)
    for i in (-60,60):
        d.rectangle((x+i-8,y-100,x+i+7,y-12),fill="#b18c67",outline=EDGE)
        for j in range(-99,-68,4):
            d.line((x+i-7,y+j,x+i+6,y+j),fill="#eac392")
    for i in range(7):
        v=y-96+4*i
        d.rectangle((x-48,v,x+47,v+3),fill="#899398")
        d.line((x-48,v,x+47,v),fill=IVORY)
        d.line((x-48,v+3,x+47,v+3),fill=STEEL[0])
    for i in (-54,53):
        plate(d,x+i-5,y-98,x+i+5)
        d.rectangle((x+i-3,y-97,x+i+3,y-93),fill=MINT,outline=EDGE)
    # Front. Both sets of sliding panels lead inside, including the outer tiles.
    d.rounded_rectangle((x-75,y-12,x+74,y+4),5,fill="#718575")
    brickwork(im,(x-68,y-46,x+67,y-2),"#edd1a8")
    glass(d,x-62,y-24,21,16)
    glass(d,x+41,y-24,21,16,True)
    for i in (-38,37):
        d.rectangle((x+i-3,y-32,x+i+3,y-2),fill="#c28658",outline="#714955")
        d.line((x+i-2,y-32,x+i-2,y-4),fill="#fdd288",width=2)
        d.rectangle((x+i-2,y-19,x+i+2,y-12),fill="#ffef98",outline="#844954")
    for k in (-32,0):
        im.alpha_composite(sliding(32,30),(x+k,y-30))
    hip(im,x-74,y-76,x+73,y-41,ROOFS["teal"],metal=True)
    gable(im,x,y-36,39,ROOFS["teal"],"#efd79b",height=27)
    d.rounded_rectangle((x-20,y-55,x+19,y-35),6,fill="#395073",outline=IVORY)
    emblem(d,x,y-43,GOLD)
    plate(d,x-39,y-37,x+38)
    for j in range(2):
        v=y+j*4
        d.rectangle((x-32-j,v,x+31+j,v+3),fill="#b1aaa1",outline="#736c6c")
        d.line((x-31-j,v+1,x+30+j,v+1),fill=IVORY)


def support(d,x,y):
    d.ellipse((x-18,y-7,x+20,y+1),fill="#4f635f")
    for size,offset,height,metal in ((14,-11,10,1),(10,-39,28,0),(13,-44,7,1)):
        v=y+offset
        d.rectangle((x-size,v,x+size,v+height),fill=STEEL[2],outline=EDGE)
        for i,k in ((-size+1,3),(-size+3,4),(-size+5,3),(size-4,1),(size-2,1)):
            d.line((x+i,v+1,x+i,v+height-1),fill=STEEL[k],width=2)
        if metal:d.line((x-size+1,v+1,x+size-1,v+1),fill=STEEL[4])
    d.rectangle((x-10,y-22,x+10,y-16),fill="#544958",outline=EDGE)
    for i in (-8,-1,6):d.line((x+i-1,y-17,x+i+2,y-21),fill=GOLD,width=3)
    for a in (-1,1):
        d.line((x+a*6,y-27,x+a*26,y-47),fill=EDGE,width=7)
        d.line((x+a*6,y-29,x+a*26,y-49),fill=STEEL[3],width=4)


def span(im,row,near,sides):
    """The crossbeam sits on the last solid bank before the crossing."""
    d=ImageDraw.Draw(im)
    v=row*16-1
    for x in sides:support(d,x,v)
    a,b=sides[0]-16,sides[-1]+16
    d.rectangle((a,v-47,b,v-44),fill=STEEL[0])
    for y in (v-64,v-52):plate(d,a,y,b)
    for x in range(a+6,b-6,16):
        d.rectangle((x,v-63,x+7,v-43),fill=STEEL[1],outline=STEEL[0])
        d.line((x+1,v-62,x+1,v-44),fill=STEEL[3])
        for i in (-60,-47):d.point((x+4,v+i),fill=STEEL[4])
    for i in (a+15,b-14):
        d.rectangle((i-4,v-46,i+4,v-39),fill=STEEL[1],outline=EDGE)
        d.rectangle((i-3,v-43,i+3,v-40),fill="#fff3a7",outline="#bf8057")
    # The far abutments are inset behind the opposite lip. Keep the
    # foreground girder off the player and off the entrance to the west.
    t=near*16+4
    for x in (167,279):
        d.rectangle((x-13,t,x+13,t+15),fill=STEEL[1],outline=EDGE)
        plate(d,x-15,t,x+15)
        d.line((x-10,t+10,x-10,t+14),fill=STEEL[4],width=2)
        d.line((x+7,t+10,x+7,t+14),fill=STEEL[3],width=4)


def escarpment(p,low):
    """Break the wooded embankment exactly at the cell where a step fails.
    A narrow lip separates the walking surface from the higher pine belt."""
    blocked=low.copy()
    for x,y in [(5,51),(6,51),(7,115),(8,115)]:blocked[y,x]=False
    seed=p.salt
    sz=p.w*16,p.h*16
    field=texture("lawn",*sz,seed)
    pine=texture("fern",*sz,seed)
    dist=ndimage.distance_transform_edt(blocked)
    m=np.repeat(np.repeat(blocked,16,0),16,1)
    edge=ndimage.distance_transform_edt(m)
    # Small erosions only at the scree line, never shifting a ledge by
    # more than a quarter tile or rounding off a whole tile at a bend.
    yy,xx=np.indices(m.shape,dtype=np.int32)
    flake=np.asarray([speckle(i,j,seed)%13 for j in range(p.h*4) for i in range(p.w*4)],np.int8)
    wear=flake.reshape(p.h*4,p.w*4)[yy//4,xx//4]
    edge+=np.clip(edge/5,0,1)*((wear-6)*.3)
    field[m]=pine[m]
    mask=~m & (ndimage.distance_transform_edt(~m)<=3)
    field[mask]=(field[mask].astype(int)*9//10).astype(np.uint8)
    for r,col in ((17,(84,130,93)),(14,(75,71,65)),(12,(193,159,116)),(10,(171,124,94)),(8,(144,103,85)),(4,(118,82,74)),(2,(78,64,67))):
        field[m&(edge<=r)]=col
    chips=(edge>5)&(edge<11)&(((xx+yy//3+wear//4)%13)<2)
    field[chips]=(108,79,74)
    # A ribbon of sand worn into the southeast approach and berry spur.
    tread=Image.new("L",sz)
    d=ImageDraw.Draw(tread)
    for path,width in [([(17,128),(17,125),(15,123),(15,111)],49),
                       ([(8,116),(8,120),(22,120),(22,112),(22,97)],17),
                       ([(22,107),(24,104),(25,103)],11),
                       ([(22,93),(21,87),(23,82),(23,76),(20,75),(8,75)],12),
                       ([(4,67),(5,63),(7,59),(13,58),(18,58),(21,59),(25,60)],13),
                       ([(6,44),(10,43),(15,42),(18,42),(20,43),(22,40),(22,31)],15)]:
        d.line([(x*16+8,y*16+8) for x,y in path],fill=255,width=width,joint="curve")
    tread=(np.array(tread)>0)&~m
    # Allow the turf to reclaim the edges of the hiking trail.
    soft=tread&~ndimage.binary_erosion(tread,iterations=3)&(yy<1792)
    tread[soft&(wear<=3)]=False
    sandy=texture("trail",*sz,seed)
    field[tread]=sandy[tread]
    lip=tread&~ndimage.binary_erosion(tread)
    field[lip]=[184,166,107]
    field[lip&(yy<1792)]=[175,192,125]
    im=Image.fromarray(field).convert("RGBA")
    d=ImageDraw.Draw(im)
    # North of the caves the grade is too steep to walk. A ravine
    # glimpsed through the rails tapers into two stone spurs below.
    for k in (0,1):
        a=(4 if k==0 else 29)*16
        sign=1 if k==0 else -1
        pts=[(a+(j//5+j%5//2)*16*sign,j*16) for j in range(-4,30,2)]
        for dy,width,c in ((3,14,"#36575b"),(1,12,"#60796b"),(0,10,"#79605c"),(-3,7,"#b28b68"),(-6,3,"#e0ba83")):
            d.line([(x,y+dy) for x,y in pts],fill=c,width=width,joint="curve")
    bank=sprite("res://assets/platinum_native/tiles.png")
    for y,x in zip(*np.nonzero(p.encounters)):
        i=int(p.original[y,x])
        a,b=i%16*16,i//16*16
        im.alpha_composite(bank.crop((a,b,a+16,b+16)),(int(x*16),int(y*16)))
    for a,b in ((5,51),(7,115)):
        x,y=a*16,b*16
        d.rounded_rectangle((x,y,x+31,y+15),radius=3,fill="#915d46",outline="#5a5145")
        for j in range(2,15,4):d.line((x+2,y+j,x+29,y+j),fill="#c48c5b",width=2)
    # All tree masks and individual canopies here are confined to the bank,
    # including the cell above. Existing walkable berry plants stay separate.
    for y in range(0,p.h,2):
        for x in range((y//2)%2,32,2):
            r=speckle(x,y,seed)
            if dist[y,x]<2.7 or any(abs(y-j)<=2 and abs(x-i)<=2 for i,j in p.cover):continue
            if y<31 and (x<=4+y//5+1 and x>=4+y//5-2 or abs(x-29+y//5)<=1):continue
            if r%12==0 or 9<=x<=20 and 32<=y<=112 or 9<=x<=21 and 105<=y<=112:continue
            im.alpha_composite(sprite(uri("yard_maple"+str((r//8)%3))),(x*16-10+r%4,y*16-17+r%3))
    for y,x in zip(*np.nonzero((dist>1)&(dist<=2.6))):
        x=int(x);y=int(y)
        r=speckle(x,y,seed)
        if r%4 or (x,y) in p.cover:continue
        u,v=x*16+9,y*16+7
        for l,t in ((-4,1),(0,-1),(3,3)):
            d.ellipse((u+l-3,v+t-4,u+l+3,v+t+2),fill="#427955",outline="#306257")
            d.arc((u+l-2,v+t-3,u+l+3,v+t+2),190,300,fill="#bbd662",width=2)
    return im


def underneath(p,low):
    im=escarpment(p,low)
    # These girders only cross patches of solid ground. The first one
    # leaves the west fork in deep shade, all the way to the hidden door.
    d=ImageDraw.Draw(im)
    for a,b in [(1,34),(46,56),(61,72),(79,106)]:
        for x in (188,287):
            if a==61 and x==287:x=271
            d.rectangle((x-7,a*16,x+7,b*16-20),fill=STEEL[0])
            for dx,c in [(-6,2),(-5,3),(-1,1),(5,2)]:
                d.line((x+dx,a*16,x+dx,b*16-20),fill=STEEL[c],width=2)
            for y in range(a*16+3,b*16-21,14):
                d.line((x-5,y,x+5,y+10),fill=STEEL[2],width=3)
    # Ivy and expansion brackets give the inspection bay some depth,
    # especially along the long return from the third crossing.
    for i,j in [(52,56),(67,72),(81,106)]:
        for y in range(i*16,j*16-26,23):
            for x,sign in ((198,1),(257 if i==67 else 277,-1)):
                r=speckle(x,y,p.salt)
                if r%7==0:continue
                for a in range(2+r%5):
                    u=x+a*3*sign
                    v=y+(a*5+r)%12
                    d.line((x,y,u,v),fill="#38544b",width=2)
                    d.ellipse((u-4,v-3,u+4,v+3),fill="#507955",outline="#325341")
                    d.arc((u-3,v-2,u+3,v+4),196,293,fill="#96bd59",width=2)
    for j in (7,15,23,31,88,96,104):
        for x in (188,287):support(d,x,j*16)
        plate(d,160,j*16-50,319)
    span(im,40,46,[226,302])
    span(im,56,61,[180,296])
    span(im,72,79,[180,288])
    # Graded side shadows. Above, the bank remains lighter than the
    # way underneath. Crossing a stripe never changes the terrain type.
    colors=np.asarray(im)[:,:,:3].astype(np.int32)
    u=np.arange(im.width)[None,:,None]
    v=np.arange(im.height)[:,None,None]
    band=np.clip(np.minimum(u-142,333-u),0,22)
    band=np.minimum(band,np.clip(112*16-v,0,22))
    colors=colors*(1000-band*[14,11,7])//1000+band*[0,0,1]
    im=Image.fromarray(colors.astype(np.uint8)).convert("RGBA")
    station(im)
    return im


def lamp(d,x,y):
    d.ellipse((x-6,y-3,x+6,y+4),fill=STEEL[0])
    d.rectangle((x-2,y-20,x+2,y+1),fill=STEEL[1],outline=STEEL[0])
    d.line((x-1,y-20,x-1,y-1),fill=STEEL[3])
    d.rounded_rectangle((x-5,y-27,x+5,y-17),3,fill="#d68e53",outline=STEEL[0])
    d.rectangle((x-4,y-24,x+4,y-20),fill=GOLD)
    d.rectangle((x-3,y-24,x+1,y-21),fill="#fffce2")
    d.line((x-3,y-26,x+3,y-26),fill=STEEL[4])


def barrier(d,x,y,b):
    ink,shade,body,light,rim=STEEL
    d.rectangle((x-8,y,x+7,b),fill=ink)
    for dx,c,pen in [(-7,shade,3),(-4,light,2),(-2,body,4),(1,rim,1),(3,light,2),(6,body,1)]:
        d.line((x+dx,y,x+dx,b),fill=c,width=pen)
    for v in range(y,b-8,16):
        d.rectangle((x-7,v,x+6,v+6),fill=body,outline=ink)
        d.line((x-6,v+1,x+5,v+1),fill=rim)
        d.line((x-5,v+3,x+4,v+3),fill=AMBER if v%64<16 else shade,width=2)
        d.line((x-3,v+10,x-3,v+14),fill=rim)


def saddle(d,u,v,sign):
    emblem(d,u,v,"#f4dcc1")
    for j in (19,26):
        d.line((u-8,v+sign*j,u,v+sign*(j+5),u+8,v+sign*j),fill="#ffe5bc",width=3)


def viaduct(p,deck):
    # Build to the measured outline, including both pieces of the slow
    # chicane. The short north landing widens out by two complete verges.
    im=Image.new("RGBA",(p.w*16,106*16))
    d=ImageDraw.Draw(im)
    ink,shade,body,light,rim=STEEL
    for y,line in enumerate(deck[:106]):
        x=np.flatnonzero(~line)
        a,b=int(x[0])*16,int(x[-1])*16+15
        t=y*16
        d.rectangle((a-14,t,b+14,t+15),fill=shade)
        d.rectangle((a,t,b,t+15),fill="#c07267")
        if y<7:d.rectangle((a,t,b,t+15),fill="#db9d73")
        for i in range(0,20):
            r=speckle(i,y,p.salt)
            d.line((a+r%(b-a-2),t+r//29%16,a+r%(b-a-2)+1,t+r//29%16),fill="#e19a7c" if r%3 else "#b16b65")
        if y>=7:
            d.line((a+4,t,a+4,t+15),fill="#f8c590",width=2)
            d.line((b-4,t,b-4,t+15),fill="#f8c590",width=2)
            if not (67<=y<=87):
                d.rectangle((239,t+1,240,t+10),fill="#ffe0a8")
    # Northern gate sill is above the top edge, not on top of the sign.
    for x in (216,328):barrier(d,x,16,47)
    plate(d,208,5,253)
    plate(d,290,5,335)
    for j in (0,4,8,12):
        d.line((254,j,289,j),fill=IVORY,width=2)
        d.line((254,j+2,289,j+2),fill="#938782",width=2)
    plate(d,151,38,207)
    for x in (151,327):barrier(d,x,48,111)
    for x in (168,311):barrier(d,x,112,1695)
    plate(d,143,105,174)
    plate(d,305,105,334)
    for y in range(8,106,8):
        for x in (168,311):
            lamp(d,x,16*y+9)
        a,b=y*16,y*16+2
        parts=[(176,207),(272,303)] if 69<=y<=85 else [(176,303)]
        for l,r in parts:
            d.rectangle((l,a,r,b),fill="#91595c")
            d.line((l,b,r,b),fill="#e68e7b")
            for i in range(l+9,r-3,12):d.point((i,a+1),fill="#d59480")
    # Different traffic directions and a shallow planted island. No tall
    # shrubs at either tip to obscure a rider turning into the passing lane.
    for row in (14,34,57,94):
        saddle(d,209,row*16,1)
        saddle(d,270,row*16,-1)
    top,bottom=69*16,86*16-1
    d.rounded_rectangle((208,top,271,bottom),6,fill=ink)
    d.rounded_rectangle((210,top+2,269,bottom-2),5,fill=light,outline=rim)
    d.rounded_rectangle((215,top+5,264,bottom-5),5,fill="#558163",outline=shade)
    for i in range(top+14,bottom-10,13):
        for x in range(223,263,11):
            h=speckle(x,i,p.salt)
            for dx,dy in ((0,-3),(-4,0),(3,2)):
                d.ellipse((x+dx-4,i+dy-3,x+dx+4,i+dy+3),fill="#709857",outline="#446648")
                d.arc((x+dx-3,i+dy-2,x+dx+4,i+dy+4),187,315,fill="#b7da72",width=2)
            if h%4:
                d.ellipse((x-2,i-4,x+3,i+1),fill=("#f2936c",IVORY,GOLD)[(i//39)%3],outline="#915257")
                d.point((x,i-2),fill="#ffffec")
    for y,dy in [(top,-1),(bottom,1)]:
        for i in (-1,1):
            d.line((240+i*26,y,240,y+dy*24),fill="#ffd495",width=2)
    for x in (208,258):
        d.rectangle((x,top,x+13,top+6),fill=AMBER,outline=ink)
        d.rectangle((x,bottom-6,x+13,bottom),fill=AMBER,outline=ink)
    for y in (49,86,1631,1654):
        a,b=(165,314) if y<100 else (177,302)
        for u in range(a+1,b-4,10):
            d.rectangle((u,y,u+6,y+3),fill="#ffe8bd")
    plate(d,160,1686,191)
    plate(d,288,1686,319)
    for i in (210,240,269):
        d.line((i-6,1683,i,1687,i+6,1683),fill=IVORY,width=2)
    return im.crop((143,0,336,1696))


def crossing(p):
    p.retire_sheet("home_gre")
    mask=p.data["platinum_cycling"]
    upper,lower=(np.asarray(mask[k],bool) for k in ("deck","ground"))
    assert upper.shape==lower.shape==(128,32)
    # Old water flags on rows 88..91 point into trees and bridge
    # supports on both levels. They must not offer fishing from the trail.
    assert not (p.wet & (~upper | ~lower)).any()
    p.data["physics"]["water"]=np.zeros_like(lower,dtype=int).tolist()
    p.wet[:]=False
    assert np.sum(~upper&~lower)==123 and not np.any(p.encounters&lower)
    for y in range(106):
        a,b=[(16,18),(14,20),(14,20)][y] if y<3 else (10,20) if y<7 else (11,19)
        trace=np.ones(32,bool)
        trace[a:b]=False
        if 69<=y<=85:trace[13:17]=True
        assert np.array_equal(trace,upper[y])
    assert np.all(upper[106:])
    tag="sinnoh_206-deck.png"
    p.art["cycleway"]=["res://assets/street_layers/"+tag,143,0]
    p.room_layers={tag:viaduct(p,upper)}
    p.depth.append(lambda im: im.paste(underneath(p,lower),(0,0)))

def north(im):
    """Rear approach to the northern station, above the standing line."""
    d=ImageDraw.Draw(im)
    x,y=272,im.height
    for u in (x-55,x+55):
        barrier(d,u,0,y-1)
    brickwork(im,(x-47,-4,x+47,y-1),"#edd1a8")
    for i in (-39,23):
        glass(d,x+i,y-31,16,18)
    im.alpha_composite(sliding(32,30),(x-16,y-30))
    hip(im,x-60,y-71,x+59,y-41,ROOFS["teal"],metal=True)
    plate(d,x-28,y-37,x+27)
    d.rounded_rectangle((x-18,y-53,x+18,y-34),6,fill="#395073",outline=IVORY)
    emblem(d,x,y-42,GOLD)
    for i in (-20,20):lamp(d,x+i,y-2)
