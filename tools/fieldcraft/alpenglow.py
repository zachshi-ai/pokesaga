"""Daybreak over the summit. Sky, distant crags and the near pine line
are on the sealed side of the gate. No floor or exit implied by the vista."""
from math import sin,cos
from PIL import ImageDraw
from .scarp import twilight
from .tiles import speckle
from .relic import start

def skyline(pic):
    d=ImageDraw.Draw(pic)
    width=pic.width
    twilight(d,0,width,0,368,"273556","7d8ea9")
    twilight(d,0,width,368,546,"7d8ea9","ffdba8")
    d.rectangle((0,546,width,639),fill="#ffdeb2")
    for j in range(215):
        x=speckle(j,56)%width;y=speckle(j,78)%302
        d.point((x,y),fill="#b4cbe6" if j%3 else "#ebe7c3")
        if not j%21:
            d.line((x-1,y,x+1,y),fill="#b4cbe6")
            d.line((x,y-2,x,y+2),fill="#fceec9")
    for i in range(20):
        u=speckle(i,55)%width;v=338+speckle(i,134)%161
        color=("#dbbabe" if v<420 else "#ffe0c3")
        for j in range(4):
            r=speckle(i,j,58)
            x=u+r%88-48;y=v+j*3
            d.rectangle((x,y,x+r%91+13,y+1),fill=color)
    for layer,(base,cap,light,shadow) in enumerate([
        (574,"#bd9197","#ffcca4","#af8898"),(604,"#8e7c92","#e2a38d","#81728c"),
        (628,"#605f7c","#b6827d","#525876")]):
        d.rectangle((0,base,width,639),fill=cap)
        for x in range(-120,width+96,84):
            n=speckle(x,layer,365)
            u=x+n%50
            v=base-44-(n>>3)%70
            k=(n>>9)%17
            d.polygon([(u-171,base+2),(u-45,v+32),(u-36,v+31),(u-15,v+8),(u,v),
                (u+16,v+15),(u+25,v+17),(u+63,v+54),(u+124,base+2)],fill=cap)
            d.polygon([(u-101,base),(u-45,v+32),(u-36,v+31),(u-15,v+8),(u,v),
                       (u-17,v+26),(u-13,v+25),(u-34,v+42),(u-35,v+37)],fill=light)
            d.polygon([(u,v),(u+15,v+15),(u+25,v+17),(u+63,v+54),(u+124,base),
                       (u+56,base),(u+8,v+28+k),(u+19,v+30)],fill=shadow)
            d.line((u-30,v+47,u-21,v+39,u-8,v+28),fill=light,width=2)
            d.line((u+4,v+21,u+24,v+46,u+25,v+56),fill=shadow,width=3)
    for i,color in enumerate(("#4d6178","#3d5362","#2c4852")):
        for x in range(-12,width+8,5+i*3):
            n=speckle(x,655,i)
            y=590+i*10+round(sin(x/55)*12)+n%12
            r=5+i*2
            for j in range(3):
                v=y+7*j
                d.polygon([(x-r-j,v+16),(x,v),(x+r+j,v+16)],fill=color)
            d.rectangle((x-r-1,min(639,y+30),x+r+1,639),fill=color)


def apron(pic):
    # The earthen wall runs down behind the continuation of the stairs.
    d=ImageDraw.Draw(pic)
    for y in range(905,1024,11):
        for x in range(-24,pic.width+25,27):
            n=speckle(x,y,837)
            u=x+(n%7)+((y%2)*11)
            if y<938 and 394<u<616:continue
            d.rectangle((u-4,y,u+27,y+10),fill="#986152" if y<938 else "#785460")
            d.line((u-4,y,u+22,y),fill="#cf926c" if y<938 else "#af7860",width=2)
            d.line((u,y+1,u-2,y+8,u+1,y+10),fill="#614253")
            d.line((u+2,y+1,u,y+6),fill="#e3ad76")
            d.line((u+1,y+10,u+24,y+10),fill="#744754")
            if n%3:d.line((u+11,y+7,u+18,y+7,u+22,y+4),fill="#875456")
    for x in (398,610):
        edge=432 if x<432 else 601
        l=min(edge,x-18);r=max(edge,x+18)
        d.rectangle((l,904,r,938),fill="#996055")
        for y in (904,914,925,936):
            d.line((l,y,r,y),fill="#c68769",width=2)
            d.line((l,y+2,r,y+2),fill="#6e4750")
    for x in (425,599):
        d.rectangle((x-6,901,x+6,944),fill="#b49281",outline="#674b4e")
        d.line((x-3,904,x-3,938),fill="#edc891",width=2)
        for y in (899,938):d.rectangle((x-8,y,x+8,y+5),fill="#ecd2aa",outline="#806047")
    d.rectangle((432,904,591,927),fill="#c7bb9a")
    for y in (904,912,920):
        d.line((432,y,591,y),fill="#f3e1bc")
        for u in range(432+y%16,592,16):d.line((u,y+1,u,y+7),fill="#ab977d")


def gate(p):
    # The route from the mountain still enters at 28,57. Only a direct
    # flight starts north of the compass, with both branches in sight.
    start(p,(31,48))
    p.art["field_framing"]={"zoom":1.47,"views":[[31,47,17,15,98,1.],
        [29,56,14,8,51,1.16],[18,49,10,12,42,1.32],[46,48,11,11,36,1.26]]}
    p.depth.extend([skyline,apron])


def seat(p,name):
    p.art["field_framing"]={"zoom":1.61,"views":[[15,28,12,13,40,1.29],[15,18,10,13,30,1.24],
                   [15,9,10,12,12,1.4]]}
    if p.region!="bw":return
    top=next(o["at"]for o in p.warps if o["source_warp"]=="elite_lift" and o["at"][1]!=25)
    def sparks(pic):
        d=ImageDraw.Draw(pic)
        tint={"caitlin":"#a4fcfe","shauntal":"#edbaff","marshal":"#ffbf6e","grimsley":"#ff9192"}[name]
        # A thread of light rises from the crystal. No planks across air.
        for i in range(1,44):
            s=i/46
            x=248+round(16*(top[0]-15)*s+sin(s*12)*12)
            y=385-round(16*(23-top[1])*s)
            if p.fixed[y//16,x//16] and not p.dry[(y-6)//16,x//16]:
                if i%4:
                    d.point((x,y),fill=tint)
                else:
                    d.line((x-2,y,x+2,y),fill=tint)
                    d.line((x,y-3,x,y+3),fill=tint)
                    d.point((x,y),fill="#fffad8")
    p.depth.append(sparks)


def champion(p,late):
    p.art["camera_bounds"][3]=1024 if late else 511
    p.art["field_framing"]={"zoom":1.48,"views":([[16,60,15,12,62,1.1],
        [16,39,15,18,66,1.13],[16,32,13,10,48,1.21]] if late else
        [[16,28,15,11,56,1.08],[16,15,14,11,46,1.19],[16,8,13,10,17,1.22]])}


def view_ledge(p):
    start(p,(33,8))
    p.art["field_framing"]={"zoom":1.35}
    p.depth.insert(0,terrace)


def terrace(pic):
    # In the sequel the summit is a small promontory. Keep the rails,
    # pillars, doors and the entire dry polygon from the surveyed ledge.
    d=ImageDraw.Draw(pic)
    for x in range(346,738,7):
        n=speckle(x,73)
        for y in [4,16,232]:
            d.line((x,y+n%6,x+4,y+n%6),fill="#ae775b")
    for x in (24,25,41,42,43):
        for y in range(3,12,3):
            if (x+y)%4==2:continue
            from .ascent import shrub
            shrub(d,x,y)
    for x in (29,35,38):
        u=16*x+7
        d.line((u-3,133,u+5,133),fill="#f6d794",width=2)
    for x in (30,36):
        u=x*16+8
        for y in (108,114):
            d.line((u-6,y,u,y-4,u+6,y),fill="#b0815c",width=3)
            d.line((u-6,y,u,y-4,u+6,y),fill="#fff0b5")


def trails(p):
    p.art["field_framing"]={"zoom":1.44,"views":[[48,64,18,9,36,1.21],
        [48,7,17,9,25,1.23],[48,16,14,7,24,1.31],[70,28,15,12,22,1.31],
        [46,42,17,8,21,1.22],[30,42,15,10,8,1.27],[56,52,20,8,22,1.27]]}
    def gravel(pic):
        # A warm gravel bed with chipped edges, still clearly different
        # from the ochre sand. All small rock marks stay in encounter cells.
        d=ImageDraw.Draw(pic)
        for y,x in zip(*p.encounters.nonzero()):
            x=int(x);y=int(y)
            u=x*16;v=y*16
            d.rectangle((u,v,u+15,v+15),fill="#cb9460")
            for i in range(18):
                n=speckle(x,y,i*73)
                a=u+2+n%12;b=v+2+(n>>7)%12
                if i%5:
                    d.line((a,b,a+1,b),fill="#b77b52" if n%3 else "#e9b377")
                else:
                    d.polygon([(a-2,b),(a,b-2),(a+2,b),(a+1,b+1),(a-2,b+1)],fill="#a57051")
                    d.line((a-2,b,a,b-2,a+2,b),fill="#f6c885")
            for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
                if p.encounters[y+dy,x+dx] or not p.dry[y+dy,x+dx]:continue
                for i in range(16):
                    k=speckle(x,y,i+146)%4
                    a=u+(i if dy else (15 if dx>0 else 0))
                    b=v+(i if dx else (15 if dy>0 else 0))
                    d.line((a,b,a-k*dx,b-k*dy),fill="#e4b670")
                    d.point((a-k*dx,b-k*dy),fill="#f5d393")
        for w in p.warps:
            if w["trigger"]!="step":continue
            x,y=w["at"]
            if y==66 or (x-1,y) in p.ports:continue
            u=x*16+8;v=(y+1)*16
            for j in (7,12):
                d.line((u-5,v+j,u,v+j-3,u+5,v+j),fill="#a37650",width=3)
                d.line((u-5,v+j-1,u,v+j-4,u+5,v+j-1),fill="#f8e89f")
    p.depth.insert(0,gravel)



def doorframe(d,top,late):
    """Close the front wall below the three working door tiles."""
    tint="#413651" if late else "#612c42"
    velvet="#634c76" if late else "#943e4e"
    d.rectangle((0,top,527,top+48),fill="#806446")
    for x in range(7,521,26):
        d.rectangle((x-11,top+3,x+9,top+47),fill="#a68b57",outline="#735b44")
        d.line((x-8,top+1,x-8,top+47),fill="#dac387",width=2)
        d.rectangle((x-4,top+5,x+4,top+40),fill="#937449",outline="#ffe198")
    for y in (top,top+18,top+34):
        d.line((0,y,527,y),fill="#f0d58f",width=4)
        d.line((0,y+2,527,y+2),fill="#5c5053",width=2)
    d.rectangle((235,top,292,top+50),fill=tint)
    for x in (232,295):
        d.rectangle((x-4,top-1,x+4,top+49),fill="#c39764",outline="#674453")
        d.line((x-1,top,x-1,top+49),fill="#fce49e",width=2)
    for y in range(top+16,top+48,6):
        d.rectangle((241,y,286,y+3),fill=velvet)
        d.line((241,y,286,y),fill="#8b7381" if late else "#cd8266")
