"""Course furniture is tied to the same gates and tracks the challenge scripts use."""
from PIL import ImageDraw
from .gym_fields import (base,canvas,gym,skin,CLUB,emblem,pennant,patch,stream,
                         ridge,lawn,aisle,bollard,bulb,EDGE,PALE,GOLD,INK)
from .habitation import leaf
from .turnstiles import gallery,metal,chevrons
from .country_rooms import hay
from .moonhouse import crate,keg
from .tiles import speckle,surface
from .towns import TOWNS


def chip(d,x,y,n,rx=13):
    rim,shade,c,thread,a=CLUB[n]
    u=x*16+8;v=y*16+8
    d.ellipse((u-rx,v-8,u+rx,v+8),rim,thread)
    d.ellipse((u-rx+3,v-6,u+rx-3,v+6),c,shade)
    d.line((u-rx+3,v,u+rx-3,v),thread,2)


def arrow(d,u,v,dx,dy,color=PALE):
    for o,k,w in [(1,EDGE,3),(0,color,2)]:
        d.line([(u+i*dx+j*dy,v+i*dy-j*dx+o) for i,j in ((-3,5),(1,0),(-3,-5))],k,w)


def portals(im,p,n):
    d=ImageDraw.Draw(im)
    rim,shade,c,thread,a=CLUB[n]
    for link in p.warps:
        x,y=link["at"]
        t=y*16;v=t+8;u=x*16+8;s=1 if y>9 else -1
        d.rectangle((0,t,im.width-1,t+15),EDGE)
        for l,r in [(0,u-12),(u+12,im.width-1)]:
            if n==1:corral(d,l,r,t)
            else:aisle(d,l,t+1,r,t+15,n)
        for i in (-1,1):
            bulb(d,x+2*i,y,n)
            if n!=1:bulb(d,x+7*i,y,n)
        d.rectangle((u-8,t,u+7,t+15),rim)
        d.line((u-6,t,u-6,t+15),c,2)
        d.line((u+6,t,u+6,t+15),c,2)
        for offset in (-3,3):arrow(d,u,v+offset,0,s,thread)
        if s<0 and t:
            for i in (-1,1):
                pennant(d,x+4*i,y,n)
                pennant(d,x+9*i,y,n)
            d.rectangle((u-11,0,u+11,t-1),EDGE)
            for i in (3,8,13):d.line((u-9,i,u+9,i),shade,2)


def rimwall(d,n):
    for l,r in [(0,31),(432,463)]:
        d.rectangle((l,24,r,678),EDGE)
        for y in range(2,42,2):
            v=y*16
            metal(d,l+1,v,r-1,v+30,CLUB[n][0])
            if (y//2)%3==0:emblem(d,l+16,v+15,n)
            else:
                for j in (6,12,18,24):d.line((l+6,v+j,r-6,v+j),CLUB[n][1],3)
        aisle(d,r-6 if l==0 else l,31,r if l==0 else l+6,672,n,1)


def corral(d,l,r,v):
    d.rectangle((l,v+11,r,v+15),"#578749")
    for i in (1,7):
        d.rectangle((l,v+i,r,v+i+5),"#dc9a5e","#784943")
        d.line((l,v+i+1,r,v+i+1),"#ffd188")
    for u in list(range(l+3,r-5,24))+[r-3]:
        d.rectangle((u-3,v-1,u+3,v+13),"#c0884b","#6a4344")
        d.rectangle((u-3,v-3,u+3,v+2),"#ffdf93","#915547")


def tuft(d,u,v,flower=False):
    d.line((u-3,v-2,u,v,u+2,v-3),"#378355",2)
    d.point((u,v-1),"#bfe178")
    if flower:
        d.line((u-2,v-3,u+2,v-3),"#fffeda",3)
        d.point((u,v-3),"#ffa252")


def herd(im,p,n):
    d=ImageDraw.Draw(im)
    lawn(d,22,0,383,958)
    for l,r in [(0,31),(368,399)]:
        for y in range(1,59):
            for x in range(l,r,16):
                im.paste(surface("pine",speckle(x,y,4)%8),(x,y*16))
            if y%3:
                u=l+11+speckle(4,y,7)%12;v=y*16+6
                for j in (-6,4):
                    d.ellipse((u+j-7,v-9,u+j+6,v+8),"#318458","#346957")
                    tuft(d,u+j,v,y%4==1)
        for x in (l+3,l+19):
            for y in range(22,945,12):tuft(d,x,y,True)
        a=r-4 if l==0 else l+4
        d.rectangle((a-2,15,a+2,944),"#dc9a5e","#74464c")
        for v in range(23,944,24):d.rectangle((a-3,v-3,a+3,v+4),"#ffdf93",INK)
    # Place the same count of bars as the pasture number on each collection mat.
    for i,pen in enumerate(p.data["galar_pens"]):
        x,y=pen["gate"];u=x*16+8;v=y*16
        for a,b in [(32,u-41),(u+40,367)]:corral(d,a,b,v)
        for s in (-1,1):
            pennant(d,x+3*s,y,1)
            for j in range(i+1):
                a=u+(26-j*6)*s
                d.rectangle((a-1,v+39,a+1,v+44),"#fff2a5")
        d.rounded_rectangle((u-40,v+1,u+39,v+46),4,"#44845d","#fff1a9",2)
        d.line((u-38,v+16,u+37,v+16),"#72b777",2)
        for dx in (-24,0,24):
            arrow(d,u+dx,v+28,0,-1,"#fffbd8")
            arrow(d,u+dx,v+35,0,-1,"#fffbd8")
        for j in range(i+1):d.line((u-3*i+j*6,v+40,u-3*i+j*6,v+43),"#ffce65",3)
        for x1,y1 in pen["flocks"]:
            d.ellipse((x1*16-6,y1*16+2,x1*16+21,y1*16+19),outline="#98c883",width=2)
        for x1,y1 in pen["dogs"]:
            a=x1*16-64+8 if x1>10 else x1*16+8
            for z in range(a,a+68,8):d.line((z,y1*16-4,z+4,y1*16-4),"#abce87")
    for x,y in [(20,50),(13,37),(7,24),(17,11)]:
        hay(d,x,y,2);hay(d,x,y+1,2)
        for j in range(9):tuft(d,x*16-9+j*6,y*16+33+speckle(j,y,2)%5,j%3==0)
    for x,y in [(5,55),(18,34),(11,22),(5,7),(19,8),(7,49),(17,27)]:
        for k in range(7):
            tuft(d,x*16+speckle(x,k,1)%21,y*16+speckle(y,k,2)%13,k%3==0)
    patch(d,11,3,1)


def divide(d,n,gate):
    x,y=gate["x"],gate["y"]
    u=x*16+8;v=y*16
    for l,r in [(32,u-25),(u+24,431)]:
        if abs(n)==6:ridge(d,l,v-3,r,v+15,n)
        else:aisle(d,l,v+1,r,v+15,n)
    for j in (-2,2):bulb(d,x+j,y,n)
    d.rectangle((u-23,v,u+23,v+15),CLUB[n][0])
    for i in (2,12):d.line((u-23,v+i,u+23,v+i),CLUB[n][2],2)
    for i in (-16,0,16):arrow(d,u+i,v+7,0,-1)


def channel(im,p,n):
    d=ImageDraw.Draw(im)
    m=p.data["galar_facility"]
    for j,(gate,valve) in enumerate(zip(m["gates"],m["valves"])):
        x,y=gate["x"],gate["y"]
        a=x*16+8;v=y*16
        k=1 if x<13 else -1
        l,r=(32,79) if k>0 else (384,431)
        stream(d,l,v+48,r,v+111,2)
        for i in (l+8,r-8):
            d.line((i,v+48,i,v+111),EDGE,3)
            d.line((i,v+49,i,v+110),"#e4f3f4")
        for i in ((12,21) if k>0 else (5,18)):
            u=i*16+8;b=v+42
            metal(d,u-8,b-16,u+7,b+5)
            d.rectangle((u-5,b-14,u+4,b-2),"#385379",EDGE)
            for v1 in (b-10,b-6):d.line((u-4,v1,u+3,v1),"#74ddef")
        divide(d,n,gate)
        # Feed the lower and upper red switches from the same side wall.
        color={"red":"#ed5656","blue":"#3368da","yellow":"#ffd554"}[gate["color"]]
        u=valve[0]*16+8;b=valve[1]*16+8
        for w,c in [(9,EDGE),(7,"#efefdc"),(5,color),(1,PALE)]:
            d.line((u,b,u,v+20,a,v+20,a,v+10),c,w)
        d.rounded_rectangle((u-13,b-12,u+13,b+12),4,CLUB[n][0],PALE)
        d.ellipse((u-10,b-9,u+10,b+9),color,EDGE)
        for q in (x-2,x+2):
            metal(d,q*16,v-5,q*16+15,v+14)
            d.rectangle((q*16+3,v-2,q*16+12,v+9),color,EDGE)
        for x1,y1 in ((x,y),(x+3*k,y-1)):
            b=y1*16+2;u=x1*16+8
            d.rectangle((u-7,b-2,u+7,b+13),EDGE)
            for z in range(-5,7,3):d.line((u+z,b+1,u+z,b+11),"#659cba")
        for u in range(min(14*16,a)+10,max(14*16,a),22):arrow(d,u,v+81,-k,0,"#cff4fa")
    patch(d,14,5,n)


def torch(d,x,y):
    u=x*16+8;v=y*16+13
    metal(d,u-5,v-11,u+5,v)
    d.polygon([(u-8,v-15),(u+8,v-15),(u+5,v-8),(u-5,v-8)],"#83544b",EDGE)
    d.line((u-7,v-13,u+7,v-13),GOLD,2)
    for k,c in ((7,"#c84438"),(5,"#fa8f32"),(2,"#ffe693")):
        d.polygon([(u-k,v-15),(u-k,v-18-k),(u-2,v-18),(u+2,v-17-k*2),(u+k,v-16-k),(u+k-2,v-15)],c)


def scramble(im,p,n):
    d=ImageDraw.Draw(im)
    m=p.data["galar_facility"]
    for l,r,t,b in [(2,3,4,12),(25,26,6,11),(2,3,18,23),(25,26,32,38)]:
        for i in range(t,b+1):
            for j in range(l,r+1):
                if not p.tiles[i,j] or i==8:continue
                metal(d,j*16,i*16,j*16+15,i*16+15,CLUB[n][0])
                if i%3==2:torch(d,j,i)
    divide(d,n,m["gates"][0])
    # An enamel track around each training patch leaves the full
    # centre path free for the moving trainers and the player's party.
    for x,y in m["pens"]:
        u=x*16+8;v=y*16+8
        for gap,c in ((11,"#a86648"),(8,"#ffe2a0")):
            d.rounded_rectangle((u-58-gap,v-42-gap,u+58+gap,v+42+gap),
                                12,outline=c,width=2)
        d.rounded_rectangle((u-58,v-42,u+58,v+42),10,"#aa6c4e","#ffe1a0",2)
        for j in range(-3,4):
            for t in range(-2,3):
                im.paste(surface("fern",speckle(j,t,y)%8),(u+16*j-8,v+16*t-8))
        for i in range(65):
            a=u+speckle(i,x,4)%102-51;b=v+speckle(i,y,1)%73-35
            tuft(d,a,b,i%13==0)
        d.ellipse((u-18,v-12,u+18,v+12),"#a6b459",PALE)
        d.line((u-16,v,u+16,v),PALE)
        hay(d,x-3,y-1,1)
        torch(d,x+3,y+1)
    for x,y in [(5,35),(23,32),(15,17)]:crate(d,x,y)
    # A marked auction circle between the three capture paddocks.
    for x,y in [(15,27),(13,20),(14,36),(14,5)]:
        patch(d,x,y,3)
        for i in (1,-1):
            d.line((x*16+8+22*i,y*16+8,x*16+8+34*i,y*16+8),"#ffde97",2)


def spinway(im,p,n):
    d=ImageDraw.Draw(im)
    m=p.data["galar_facility"]
    rim,shade,c,thread,a=CLUB[n]
    for gate in m["gates"]:divide(d,n,gate)
    for i,(carriage,back) in enumerate(zip(m["cups"],m["returns"])):
        x,y=carriage["at"]
        v=(y-3)*16
        u=back[0]*16+8
        for l,r in [(32,u-9),(u+8,431)]:
            metal(d,l,v,r,v+15,rim)
            chevrons(d,l+2,v+2,r-l-3,a)
        for l,r,t,b in [(32,63,v-96,v-33),(400,431,v-48,v+47)]:
            for yy in range(t,b,16):
                if p.road[yy//16,l//16] or yy==v:continue
                d.rectangle((l,yy,r,yy+15),rim,EDGE)
                d.line((l+1,yy+1,r-2,yy+1),thread)
                d.arc((l+6,yy+1,l+26,yy+20),185,355,c,3)
        d.rectangle((u-8,v-8,u+7,v+27),"#2e645e",EDGE)
        for dy in (0,9,18):arrow(d,u,v+dy,0,1,"#92f7bf")
        for x1 in (4,24):
            if not p.road[y-2,x1]:
                if (i==1)==(x1==4):keg(d,x1,y-2)
                else:bollard(d,x1,y-2,n)
        # Fixed rails and bumpers follow the path of the carriage animation.
        course=[(a1*16+8,b1*16+8) for a1,b1 in [carriage["at"],*carriage["track"]]]
        for w,k in ((13,EDGE),(11,thread),(9,shade),(5,rim),(1,c)):d.line(course,k,w,joint="curve")
        ax,ay=course[1];bx,by=course[2];dx=1 if bx>ax else -1
        for z in range(ax+dx*20,bx-dx*11,dx*23):arrow(d,z,ay,dx,0,a)
        for z in (by-15,by-30,by-46):arrow(d,bx,z,0,-1,thread)
        d.ellipse((bx-8,by-8,bx+8,by+8),"#cd4540",EDGE)
        d.line((bx-5,by+3,bx-3,by-4,bx,by+3,bx+3,by-4,bx+5,by+3),PALE,2)
        lx,ly=course[-1]
        d.ellipse((lx-9,ly-7,lx+9,ly+7),shade,thread,2)
        u,v=course[0]
        d.ellipse((u-13,v-11,u+13,v+11),rim,thread)
        for j in (-1,1):
            arrow(d,u+j*21,v,-j,0,thread)
            d.arc((u-18,v-16,u+18,v+16),95*j,95*j+53,c,2)
        arrow(d,u,v+17,0,-1,a)
        pennant(d,2 if dx>0 else 26,y-3,n)
    patch(d,14,4,n)


def footlights(d,l,t,r,b,n,trim):
    rim,shade,c,thread,a=CLUB[n]
    d.rectangle((l,t,r,b),rim,EDGE)
    for x in range(l+3,r-5,6):
        d.line((x,t+2,x,b-3),shade,4)
        d.line((x+1,t+2,x+1,b-3),c)
    d.line((l+1,b-4,r-1,b-4),trim,2)
    for x in range(l+5,r-3,12):
        d.ellipse((x-3,b-5,x+3,b+1),trim,EDGE)
        d.point((x,b-3),thread)


def pageant(im,p,n):
    d=ImageDraw.Draw(im)
    m=p.data["galar_facility"]
    rim,shade,c,thread,a=CLUB[n]
    track=[(232,671)]+[(x*16+8,y*16+8) for x,y in m["trainers"]]+[(232,25)]
    for i,(x,y) in enumerate(m["trainers"]):
        u=x*16+8;v=y*16+8
        # The velvet should always meet the opening, including offset stages.
        path=[track[i],(u,v),(u,v-39)]
        if i==0:path.insert(1,(232,642))
        else:path[0]=(path[0][0],path[0][1]-39)
        if i==2:path.extend([(232,76),track[-1]])
        for w,col in [(45,rim),(41,"#fce29d"),(37,shade),(29,"#c66088")]:
            d.line(path,col,w,joint="curve")
    for i,(x,y) in enumerate(m["trainers"]):
        u=x*16+8;v=y*16+8
        for s in (1,-1):
            for z in (16,32):
                d.line((u+31*s,v+z,u+38*s,v+z-5,u+46*s,v+z+3),thread,2)
        d.ellipse((u-39,v-22,u+39,v+27),rim,thread)
        d.ellipse((u-39,v-25,u+39,v+21),c,rim,2)
        d.ellipse((u-28,v-17,u+28,v+15),"#eca4ba",thread,2)
        for j in range(i+1):
            a1=u+8*j-4*i
            d.polygon([(a1-3,v+12),(a1,v+8),(a1+3,v+12),(a1,v+15)],thread)
    for x in (2,24):
        footlights(d,x*16,544,x*16+47,559,n,GOLD)
    for y in (4,15,26,35):
        for x in (2,24):
            gallery(d,(x,y,x+2,y+4),5,1)
            footlights(d,x*16,y*16,x*16+47,y*16+10,n,GOLD)
    for gate in m["gates"]:
        divide(d,n,gate)
        u=gate["x"]*16+8;v=gate["y"]*16
        for l,r in [(32,u-25),(u+24,431)]:
            footlights(d,l,v,r,v+14,n,GOLD)
        for x in (4,23):
            bulb(d,x,gate["y"]+1,n)
            leaf(d,x,gate["y"]+4,1)
    patch(d,14,5,n)


def probes(im,p,n):
    m=p.data["galar_facility"]
    d=ImageDraw.Draw(im)
    for l,r in [(0,31),(432,463)]:ridge(d,l,32,r,671,n)
    # Wear and scuff marks vary across the whole field independently of danger.
    alt="#fff9ce" if n==6 else "#def4ff"
    scuff="#bc995e" if n==6 else "#81b2ca"
    for i in range(345):
        u=37+speckle(i,27,3)%388;v=39+speckle(i,5,8)%626
        r=2+speckle(i,8,3)%4
        d.line((u-r,v,u,v-1,u+r,v-1),scuff)
        d.line((u,v,u+r,v),alt)
    for x in (0,27):
        for y in (4,14,23,35):
            metal(d,x*16+1,y*16,x*16+30,y*16+29,CLUB[n][0])
            emblem(d,x*16+16,y*16+14,n)
    for gate in m["gates"]:
        divide(d,n,gate)
        x=gate["x"];y=gate["y"]
        for xx in (x-2,x+2):pennant(d,xx,y,n)
        for xx,yy in ((3,y+3),(25,y+2)):
            ridge(d,xx*16,yy*16-6,xx*16+15,yy*16+15,n)
    for i,(x,y) in enumerate(m["checkpoints"]):
        u=x*16+8;v=y*16+8
        d.rounded_rectangle((u-21,v-7,u+21,v+7),4,CLUB[n][0],EDGE)
        for s in (-1,1):
            arrow(d,u+15*s,v,0,-1)
        for q in range(i+1):
            z=u+q*5-i*5//2
            d.line((z,v-3,z,v+3),GOLD,3)
    # Side lights count chambers from the entrance. Their locations
    # depend only on the safe checkpoint bands, never the hidden trap map.
    for stage,y in enumerate((39,27,16,5),1):
        for u in (15,448):
            v=y*16
            d.rounded_rectangle((u-11,v-12,u+11,v+12),4,CLUB[n][0],EDGE,2)
            for z in range(4):
                a=u-5+10*(z%2);b=v-5+10*(z//2)
                d.polygon([(a,b-4),(a+4,b),(a,b+4),(a-4,b)],
                          alt if z<stage else scuff,EDGE)
    # Only the safe strips between chambers carry colour. No tell marks at traps.
    for y in (40,28,17):
        for x in range(2,27):
            if any(abs(x-a)<2 and abs(y-b)<2 for a,b in m["checkpoints"]):continue
            for z in (1,9):
                u=x*16+z
                d.line((u,y*16+13,u+3,y*16+13),CLUB[n][0],2)
    patch(d,14,4,n)


def facade(d,x,y,i):
    u=x*16;v=y*16
    paint=("#9d5753","#40577d","#497173","#77536c","#866343","#574764")[i]
    neon=("#ff8073","#72d2ee","#a1e58c","#fc87dd","#ffda79","#cdadff")[i]
    d.rectangle((u,v,u+63,v+63),paint,EDGE)
    d.rectangle((u+3,v+15,u+60,v+56),EDGE)
    for x1 in (5,35):
        a=u+x1
        for t in range(v+18,v+54,4):
            d.line((a,t,a+23,t),"#55536b",3)
            d.line((a,t,a+23,t),"#777286")
        if (x1==5)==(i%2==1):
            d.rectangle((a,v+18,a+23,v+53),"#2d4558",EDGE)
            for s in (6,16):
                d.line((a+s,v+22,a+s-4,v+27),neon,2)
                d.line((a+s+4,v+22,a+s,v+27),neon)
            d.line((a,v+37,a+23,v+37),paint,3)
            d.line((a+12,v+18,a+12,v+54),paint,2)
    for j in range(8):
        a=u+j*8
        d.rectangle((a,v+9,a+7,v+15),neon if j%2 else paint)
    d.rounded_rectangle((u+9,v+2,u+54,v+18),3,EDGE,neon)
    for j in range(4):
        a=u+14+j*10
        d.line((a,v+12,a+4,v+6,a+7,v+12),neon,2)
        if (i+j)%2:d.point((a+4,v+12),PALE)
    d.line((u+1,v+58,u+62,v+58),EDGE,2)
    for a in (u+2,u+58):d.line((a,v+21,a,v+52),neon)


def nightlife(im,p,n):
    d=ImageDraw.Draw(im)
    for x in (6,22):skin(im,"basalt",(x,2,x,41))
    for y in range(3,42,3):
        for x in (110,353):d.line((x,y*16,x,y*16+23),"#dda967",2)
    for i,y in enumerate((3,10,17,24,31,37)):
        facade(d,2,y,i)
        facade(d,23,y,(9-i)%6)
        if i>0:
            k=y if i<5 else y+1
            for x in (3,24):bollard(d,x,k-2,n)
    for i,gate in enumerate(p.data["galar_facility"]["gates"]):
        divide(d,n,gate)
        u=gate["x"]*16+8;v=gate["y"]*16
        for l,r in [(32,u-25),(u+24,431)]:
            d.rectangle((l,v+1,r,v+14),"#434558",EDGE)
            for t in range(3,14,4):d.line((l+1,v+t,r-1,v+t),"#72798b",2)
            for a in range(l+12,r-8,41):
                d.line((a-3,v+4,a+2,v+11),CLUB[n][4],2)
                d.line((a-3,v+11,a+2,v+4),CLUB[n][4],2)
        for x in (-31,31):
            chevrons(d,u+x-7,v+5,16,CLUB[n][4])
        for j in (-24,-12,0,12,24):
            d.line((u+j,v+54,u+j,v+80),"#a5a9b1",6)
        for q in range(3):arrow(d,u+(-1)**i*(45+q*15),v+31,-(-1)**i,0,"#f5aaa8")
        if i!=0:crate(d,4 if i%2==0 else 23,gate["y"]+4)
        else:
            for x in (2,25,26):crate(d,x,36)
    patch(d,14,4,n)


def conditions(d,u,v,i):
    rim="#2a3552"
    color=("#69ccdf","#fac86a","#e2f9ff")[i]
    if i==0:
        d.ellipse((u-8,v-2,u+7,v+3),color,rim)
        d.ellipse((u-5,v-6,u+3,v),color)
        for j in (-5,0,5):d.line((u+j,v+4,u+j-2,v+7),color,2)
    elif i==1:
        d.ellipse((u-5,v-5,u+5,v+5),color,rim)
        for q in (1,-1):
            for z in (1,-1):d.line((u+q*5,v+z*5,u+q*7,v+z*7),color,2)
            d.line((u+q*6,v,u+q*8,v),color,2)
            d.line((u,v+q*6,u,v+q*8),color,2)
    else:
        d.line((u,v-8,u,v+8),color,2)
        for j in (-5,5):
            d.line((u-7,v+j,u+7,v-j),color,2)
            d.line((u-3,v+j,u,v+j*3//2,u+3,v+j),color)
            for x in (-5,5):d.ellipse((u+x-1,v+j-1,u+x+1,v+j+1),color)


def forecast(im,p,n):
    d=ImageDraw.Draw(im)
    for l in (2,25):
        for y in (4,15,26,36):
            b=y+3
            d.rectangle((l*16,y*16,l*16+31,b*16+15),CLUB[n][0],INK)
            for i in (4,26):d.line((l*16+i,y*16+3,l*16+i,b*16+11),GOLD,2)
            pennant(d,l+1,y+2,n)
    for i,gate in enumerate(p.data["galar_facility"]["gates"]):
        x,y=gate["x"],gate["y"]
        u=x*16+8;v=y*16
        rim,shade,c,thread,a=CLUB[n]
        tint=("#6ec4d1","#e9ae67","#b3dbf7")[i]
        d.rounded_rectangle((u-56,v+18,u+56,v+117),23,shade,rim,3)
        d.rounded_rectangle((u-51,v+23,u+51,v+112),20,outline=tint,width=2)
        for dx in (-1,1):
            for dz in (-1,1):
                a1=u+dx*25;b1=v+67+dz*26
                d.ellipse((a1-13,b1-8,a1+13,b1+8),c,tint,2)
        d.line((u-50,v+67,u+50,v+67),thread,2)
        d.ellipse((u-13,v+54,u+13,v+80),rim,thread,2)
        conditions(d,u,v+67,i)
        divide(d,n,gate)
        for xl in (7,21):
            a1=xl*16+8;b1=v+88
            metal(d,a1-7,b1-16,a1+7,b1+6)
            d.ellipse((a1-11,b1-28,a1+11,b1-6),rim,tint,2)
            conditions(d,a1,b1-17,i)
        for xl in (4,24):bollard(d,xl,y+1,8)
        for xl in (80,384):
            d.line((xl,v+53,xl,v+114),rim,5)
            d.line((xl,v+54,xl,v+112),GOLD,2)
            for j in range(67,113,17):
                d.polygon([(xl,v+j-5),(xl+5,v+j),(xl,v+j+5),(xl-5,v+j)],tint,rim)
    patch(d,14,5,n)


FLOORS={2:"quay",3:"sandstone",4:"plank",-4:"slate",5:"rose",6:"dunes",-6:"ice",7:"slate",8:"basalt"}


def paint(im,n,p):
    im.paste(EDGE,(0,0,*im.size))
    if n!=1:
        skin(im,FLOORS[n],(2,2,26,41))
        rimwall(ImageDraw.Draw(im),n)
    painter={1:herd,2:channel,3:scramble,4:spinway,5:pageant,
             6:probes,7:nightlife,8:forecast}[abs(n)]
    painter(im,p,n)
    portals(im,p,n)


def challenge(n,data):
    p=base(n,"mission",data)
    p.data["hoenn_art"]["field_framing"]={"zoom":1.62}
    for y,row in enumerate(data["tiles"]):
        for x,solid in enumerate(row):
            if not solid:p.road[y,x]=p.path
    p.exits[p.warps[0]["to"]["map"]]=(p.spawn,"up")
    p.exits[p.warps[1]["to"]["map"]]=((11,1) if n==1 else (14,2),"down")
    m=data.get("galar_facility",{})
    if n==1:
        for pen in data["galar_pens"]:
            if pen["trainer"]:p.actors.add(tuple(pen["trainer"]))
            p.actors.update(map(tuple,pen["flocks"]))
    for key in ("trainers","valves","pens"):
        p.actors.update(tuple(xy[:2]) for xy in m.get(key,[]))
    if n==4:
        for x,y in m.get("returns",[]):p.road[y,x]=""
        m["returns"]=[[18,34],[11,23],[16,12]]
        for x,y in m["returns"]:p.road[y,x]=p.path
        p.actors.update(tuple(car["at"]) for car in m["cups"])
    # Enclose the dead spaces behind the first stage lamps and shop grilles.
    if n in (5,7):
        y=34 if n==5 else 36
        p.road[y,2:5 if n==5 else 4]=""
        p.road[y,23 if n==5 else 24:27]=""
    if n==6:
        for key in ("traps","traps_shield"):
            m[key]=[[x,y] for x,y in m[key] if p.road[y,x] and (x,y) not in p.actors]
    canvas(p,n,lambda im,edition:paint(im,edition,p))
    return p


for i in range(1,9):
    TOWNS[gym(i,"mission")]=lambda data,n=i:challenge(n,data)
