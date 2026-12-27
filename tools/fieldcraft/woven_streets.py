"""Stone thresholds, racing asphalt and four planting schemes."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .tiles import speckle,surface
from math import sin,cos,pi


def asphalt(p,im):
    lane=(p.road=="slate")&p.dry
    d=ImageDraw.Draw(im)
    for y,x in zip(*lane.nonzero()):
        x=int(x);y=int(y)
        a=x*16;b=y*16
        k=speckle(x,y,p.salt)
        d.rectangle((a,b,a+15,b+15),"#6c7082")
        for i in range(16):
            u=a+speckle(x,i+y,k)%15;v=b+i
            d.line((u,v,u+1,v),fill=("#76798a" if i%3 else "#62687a"))


def joint(p,im):
    """Cut a continuous eased kerb where the ivory boulevard meets
    the grey footpath. These are two paving surfaces at the same height."""
    key=p.id[6:]
    if key=="cyllage":asphalt(p,im)
    if key in ("zone_323","zone_325","zone_327","victory"):broken_stones(p,im)
    if not key.startswith("lumiose") and key not in (
            "zone_153","zone_154","zone_155","anistar","santalune","kiloude","league","camphrier","coumarine","coumarine_hill",
            "geosenge","dendemille","couriway","laverre","aquacorde","vaniville","cyllage","shalour"):return
    ground=np.where(p.road=="",p.land,p.road)
    ivory=(ground=="promenade")
    gray=(ground=="pavers")
    kerb(p,im,ivory,gray)


def kerb(p,im,ivory,gray,bright="promenade",edge="pavers"):
    shared=ndimage.binary_dilation(gray)&ivory
    if not shared.any():return
    # Compute a low-resolution rounded field once, then sample only
    # the narrow seam on each side. Keep the other materials untouched.
    def weights(x):
        return ndimage.gaussian_filter(x.repeat(4,0).repeat(4,1).astype(np.float32),1.85)
    mask=weights(gray)/np.maximum(.001,weights(gray|ivory))
    lin=gray.repeat(4,0).repeat(4,1).astype(np.float32)
    mask=.88*mask+.12*ndimage.gaussian_filter(lin,.88)
    zone=ndimage.binary_dilation(shared,iterations=2)&(gray|ivory)
    yy,xx=np.mgrid[0:16,0:16]
    for j,i in zip(*np.nonzero(zone)):
        x=int(i);y=int(j)
        a=x*16;b=y*16
        g=ndimage.map_coordinates(mask,[(b+yy-1.5)/4,(a+xx-1.5)/4],order=1,mode="nearest")
        if g.max()<.36 or g.min()>.64:continue
        tile=np.array(im.crop((a,b,a+16,b+16)))
        src=surface(bright if gray[j,i] else edge,speckle(x,y,p.salt)%8)
        swap=g<.5 if gray[j,i] else g>.5
        tile[swap,:3]=np.asarray(src)[swap,:3]
        for width,c in ((.146,(167,137,112)),(.099,(251,230,186)),(.055,(207,161,118))):
            tile[abs(g-.5)<width,:3]=c
        im.paste(Image.fromarray(tile),(a,b))
    return zone


def knot_garden(p):
    # No standing decorations inside the scripted chase. Low planting
    # stays between the walks and the inside face of the box hedges.
    left=p.cover|p.reserved|p.ports|p.guests|p.arrivals|p.support|p.fences.keys()
    def grow(x,y,kind):
        if (x,y) in left or p.road[y,x] or not p.dry[y,x]:return
        if (x,y) not in p.accents:p.bed(kind,(x,y,x,y))
    for x in range(22,99):
        for y in range(26,104):
            # North-west, rose borders and corner crests.
            if 24<x<56 and 27<y<60:
                if (x in (25,55) or y in (28,59)) and ((x+y)%9 in (1,2,3,4,5)):
                    grow(x,y,"rose")
                if abs(x-41) in (10,11) and y in (30,32,56,58):grow(x,y,"mix")
            # North-east, two reflected floral sprays around the path.
            if 64<x<96 and 27<y<60:
                u=abs(x-79)
                if u in (12,13) and y in (39,40,41,44,45,50,51,55,56):grow(x,y,"iris")
                if (u-7)**2+(y-48)**2<6:grow(x,y,"mix")
                if u in (3,4,5,6,7,8,9) and y in (58,59):grow(x,y,"iris")
                if abs(x-79)+abs(y-31)<=2:grow(x,y,"rose")
            # South-west, a broken spiral of blue flowers.
            if 24<x<56 and 70<y<102:
                if (x==54 and 74<y<99 or y==100 and 40<x<54 or
                    x==25 and 83<y<97 or y==72 and 26<x<39):
                    grow(x,y,"mix" if (x+y)%8==0 else "iris")
                if (x-38)**2+(y-80)**2<6 or (x-47)**2+(y-88)**2<5:grow(x,y,"rose")
            # South-east, the pairs frame the outlook from the benches.
            if 64<x<96 and 70<y<102:
                if any(abs(x-v)+abs(y-t)<=2 for v in (69,91) for t in (72,82,93)):
                    grow(x,y,"mix")
                if (y in (99,100) and 72<=x<=88) or x in (66,94) and 75<=y<=89 and y%6<4:
                    grow(x,y,"rose")
            if x in (57,63) and 29<=y<=93 and y%10 in range(2,7):
                grow(x,y,"iris" if y>64 else "rose")
    def sleeve(pic):
        d=ImageDraw.Draw(pic)
        # Centre the fountain in a four-lobed stone flower, leaving
        # its existing basin and the surrounding walking squares intact.
        for rad,color in ((82,"#957e71"),(80,"#fff2cd"),(76,"#bba073"),(43,"#fff0bd"),(40,"#937e66")):
            d.ellipse((968-rad,1048-rad,968+rad,1048+rad),outline=color,width=2)
        for i in range(16):
            a=i*pi/8
            points=[(968+round(r*cos(a+t)),1048+round(r*sin(a+t))) for r,t in [(48,0),(61,-.13),(71,0),(61,.13)]]
            d.polygon(points,("#6c9883","#e6cca5","#c8826f","#e6cca5")[i%4],"#fff3cd",width=2)
    def hedge_trim(pic):
        d=ImageDraw.Draw(pic)
        for (x,y),style in p.fences.items():
            if style!="hedge":continue
            a=x*16;b=y*16;k=speckle(x,y,p.salt)
            if p.fences.get((x,y+1))!="hedge":
                d.line((a,b+15,a+15,b+15),"#416748",2)
            for v in (4,10):
                u=5+(k//v)%8
                d.line((a+u-4,b+v+1,a+u-2,b+v-1,a+u,b+v,a+u+2,b+v-2),"#46794a",2)
                d.line((a+u-3,b+v-1,a+u,b+v-1),"#b9de73")
                if k%8==0:d.line((a+u,b+v,a+u+2,b+v),"#f9edb4",2)
    p.custom.insert(0,sleeve)
    p.depth.append(hedge_trim)


def crossroads(p):
    spots={
        "lumiose":((127,126,8,"#bc7755","#f1b372"),),
        "lumiose_central":((61,31,4,"#826269","#9ea4af"),),
        "lumiose_north":((76,44,6,"#547288","#99b6bc"),(43,82,6,"#547288","#99b6bc")),
        "lumiose_north_east":((91,87,12,"#9d654d","#97a1ae"),),
        "lumiose_plazas_south":((146,48,5,"#835964","#d99f93"),)
    }.get(p.id[6:],())
    for x,y,num,ink,light in spots:
        if not np.all(p.road[y-1:y+2,x-1:x+2]=="promenade"):raise ValueError((p.id,x,y))
        def inset(pic,x=x,y=y,num=num,ink=ink,light=light):
            d=ImageDraw.Draw(pic)
            u=x*16+8;v=y*16+8
            def pt(a,t,r):
                return (u+round(r*cos(a+t)),v+round(r*sin(a+t)))
            cream="#fff0ca"
            for r,c in ((41,cream),(39,ink),(35,cream),(12,ink),(10,cream)):
                d.ellipse((u-r,v-r,u+r,v+r),outline=c,width=2)
            for i in range(num):
                a=i*2*pi/num-pi/2
                pts=[pt(a,t,r) for r,t in ((13,0),(22,-1.6/num),(32,0),(22,1.6/num))]
                d.polygon(pts,light,ink)
                d.line([pts[0],pts[1],pts[2]],cream,width=2)
            if num==12:
                d.line([(u-4,v-4),(u,v),(u+6,v-4)],ink,width=3)
            else:
                d.ellipse((u-5,v-5,u+5,v+5),light,ink)
                d.line((u-3,v-2,u,v-4),cream,2)
        p.custom.insert(0,inset)


def broken_stones(p,im):
    """Weather the old masonry down to individual pavers at the end of
    the ruined city walks. Never put loose stones on a gym or stair tile."""
    from .tiles import BOND
    road=np.where(p.road=="",p.land,p.road)
    solid=np.isin(road,("sandstone","pavers","quay","brick"))
    earth=np.isin(road,("trail","dirt"))&p.dry&~p.fixed&~p.step
    d=ImageDraw.Draw(im)
    for j,i in zip(*np.nonzero(ndimage.binary_dilation(earth)&solid&p.dry&~p.fixed&~p.step)):
        x=int(i);y=int(j)
        edge,base,top,shadow=BOND[road[y,x]]
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            a=x+dx;b=y+dy
            if not p.inside((a,b)) or not earth[b,a] or (a,b) in p.reserved:continue
            for n in range(3):
                u=16*x+(15 if dx==1 else 0)
                v=16*y+(15 if dy==1 else 0)
                k=speckle(x+n*13,y+dx*47,p.salt)
                width=2+k%3
                dist=1+k//3%4+(4 if n==1 else 0)
                along=2+n*5
                j=u+dx*dist+abs(dy)*along
                i=v+dy*dist+abs(dx)*along
                w=width;h=1+width//2
                d.rounded_rectangle((j-w,i-h,j+w,i+h),1,shadow if k%2 else base,edge)
                d.line((j-w+1,i-h+1,j+w-1,i-h+1),top)
                d.point((j+dx*5,i+dy*5),edge)
    # Tightly-set foundations remain in the stone squares. A loose
    # tessera and a darkened join give the long floor some scale.
    clear=solid&p.dry&~p.step&~p.fixed
    for y,x in zip(*np.nonzero(ndimage.binary_erosion(clear))):
        x=int(x);y=int(y)
        k=speckle(x,y,p.salt)
        if k%9:continue
        u=x*16+2;v=y*16+7
        edge,base,top,shadow=BOND[road[y,x]]
        d.line((u,v-3,u+3,v-1,u+2,v+3,u+7,v+6),edge)
        d.line((u+5,v+3,u+8,v+3),top)
