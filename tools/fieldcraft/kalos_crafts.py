"""Occupational and travel details for existing Kalos rooms.

Each table item sits inside a furniture footprint. Floor emblems draw
below the visitors, without adding a new collision or script trigger.
"""
from math import sin,cos,pi
from PIL import ImageDraw
from .habitation import INK,PALE,GOLD,PALETTES
from .hallmarks import rondel


DIGITS=((7,5,5,5,7),(2,6,2,2,7),(7,1,7,4,7),(7,1,7,1,7),(5,5,7,1,1),
        (7,4,7,1,7),(7,4,7,5,7),(7,1,1,1,1),(7,5,7,5,7),(7,5,7,1,7))


def number(d,u,v,n,fill=PALE):
    for j,i in enumerate(str(n)):
        l=u-4*len(str(n))+1+j*8
        for r,bits in enumerate(DIGITS[int(i)]):
            for k in range(3):
                if bits&(4>>k):
                    a=l+k*2;b=v+r*2-5
                    d.rectangle((a,b,a+1,b+1),fill)


def route_badge(d,horizontal,a,b,theme,yoffset=0):
    """The arrow follows the *outgoing warp* to the named route."""
    if not (a.isdecimal() ^ b.isdecimal()):raise ValueError((a,b))
    side=-1 if a.isdecimal() else 1
    x,y=(10.5+3*side,7) if horizontal else (7,11.5+3*side)
    dx,dy=(side,0) if horizontal else (0,side)
    u=round(x*16)+8;v=round(y*16)+8+yoffset
    d.rounded_rectangle((u-13,v-10,u+13,v+10),5,fill=theme[1],outline=GOLD,width=2)
    number(d,u,v,a if a.isdecimal() else b)
    for offset in (18,25):
        arrow=[(u+dx*(offset+s)-dy*t,v+dy*(offset+s)+dx*t) for s,t in ((0,-5),(4,0),(0,5))]
        d.line(arrow,GOLD,2)


def printing(d,u,v):
    d.rectangle((u-12,v-6,u+12,v+5),PALE,INK)
    d.line((u-9,v-3,u+10,v-3),fill="#a47a62")
    for i in (0,3,6):
        d.line((u-8,v-1+i//2,u+5-i,v-1+i//2),fill="#907677")
    d.rectangle((u+8,v-5,u+10,v-2),fill="#be6757")


def lens(d,x,y):
    d.rectangle((x-9,y-5,x+9,y+5),fill="#617585",outline=INK)
    d.rectangle((x-7,y-7,x-3,y-5),fill="#dea465",outline=INK)
    d.ellipse((x-3,y-5,x+6,y+4),fill=INK,outline=GOLD)
    d.ellipse((x-2,y-4,x+4,y+2),fill="#4098b0")
    d.line((x,y-3,x+2,y-3),PALE,2)
    d.line((x-6,y-1,x-5,y-1),PALE)


def hue(d,x,y,c):
    d.ellipse((x-3,y-3,x+3,y+3),fill=c,outline=INK)
    d.line((x-1,y-2,x+1,y-2),fill=PALE)


def domestic(d,n,u,y,kind,theme):
    from .craft_tables import sewing,cutwood,sailboat,photo_finish
    a=u*16+8;b=y*16
    if n==61:sewing(d,a,b)
    elif n==228:cutwood(d,a,b)
    elif n==179:sailboat(d,a,b)
    elif kind=="letters":
        printing(d,a-63,b+5)
        if n in (19,199,221):
            for dx,c in ((8,"#d3c7a5"),(3,PALE)):
                d.rectangle((a+dx-5,b+48,a+dx+6,b+55),fill=c,outline=INK)
                d.line((a+dx-4,b+49,a+dx,b+52,a+dx+4,b+49),fill="#976e6c")
        if n in (60,177,239):
            for dx,c in [(-6,"#4f8ac6"),(9,"#c57b56")]:
                d.rectangle((a+dx-5,b+49,a+dx+5,b+56),fill=c,outline=INK)
                d.line((a+dx-2,b+51,a+dx+3,b+51),PALE)
    elif kind in ("chart","camera","fish","fossil"):
        x=(u+3)*16;v=b+68
        if kind=="camera" and n in (198,237):
            # A sheet on the artist's desk with two open paint pots.
            printing(d,a-48,b+53)
            for dx,c in ((-38,"#f09d50"),(-34,"#6dc3c6")):hue(d,a+dx,b+49,c)
        elif kind=="camera":
            lens(d,x,v)
            if n==170:photo_finish(d,a,b)
        elif kind=="chart":
            d.line((x-9,v+1,x-3,v-3,x+4,v+2,x+9,v-4),fill="#71a7aa",width=2)
            for dx in (-10,10):d.line((x+dx,v-3,x+dx,v+2),PALE,2)
            if n!=180:
                d.line((x+2,v-2,x+2,v+2),fill="#bf6046",width=2)
        elif kind=="fish":
            d.rectangle((x-12,v-7,x+12,v+4),fill="#bc7852",outline=INK)
            for i in range(3):
                t=x-8+8*i
                d.line((t+2,v-7,t+2,v-1,t,v+1,t-2,v,t-2,v-2),fill=PALE,width=2)
                d.line((t,v-6,t+3,v-6),fill=GOLD)
        else:
            d.ellipse((x-8,v-6,x+8,v+4),fill="#a08261",outline=INK)
            d.line([(x+round(i*.17*cos(i*.36)),v+round(i*.123*sin(i*.36)))for i in range(35)],PALE,2)
    elif kind=="greenhouse":
        # Leave a clear face to the glass case and grow different specimens.
        x=a+48
        d.rectangle((x-19,b+24,x+18,b+36),fill="#427074",outline=INK)
        d.line((x-17,b+25,x+15,b+25),fill="#a6e2df",width=2)
        for j in range(3):
            c=(("#fff08c","#f5784d","#ee956f") if n==208 else ("#e9878c","#998ae3","#f3a753"))[j]
            xx=x+j*11-11
            d.line((xx,b+29,xx,b+35),PALE if n==208 else "#7ad85b",2)
            if n==208:d.pieslice((xx-4,b+27,xx+4,b+33),180,360,fill=c,outline=INK)
            else:hue(d,xx,b+29,c)
            hue(d,a-80,b+j*32-3,c)
    elif kind=="shed":
        x=a+54;v=b-3
        # A workshop tool board and an identifiable workpiece.
        d.rectangle((x-26,v-8,x+26,v+6),fill="#544d56",outline=INK)
        for t in (-22,21):
            d.line((x+t,v-5,x+t,v+4),fill="#abb5b4",width=2)
            d.line((x+t-2,v-5,x+t+2,v-5),fill=GOLD,width=2)
        if n==169:
            for off in (-9,10):
                d.ellipse((x+off-6,v-7,x+off+6,v+5),fill=INK,outline=PALE)
                for s in (-1,1):d.line((x+off-3,v-1+s*3,x+off+3,v-1-s*3),"#9ec4cb")
                d.line((x+off-4,v-1,x+off+4,v-1),GOLD)
        elif n==37:
            for s in [0,1,2,3]:
                ang=s*pi/2+.39
                d.polygon([(x+round(r*cos(ang+t)),v+round(r*sin(ang+t))) for r,t in [(0,0),(9,0),(8,.45),(4,.64)]],GOLD,PALE)
            hue(d,x,v,"#9890ac")
        else:
            for xx in (x-11,x,x+11):hue(d,xx,v,"#96c6c5")
            d.line((x-14,v+4,x+14,v+4),GOLD,2)
        v=b+46
        d.line((a-56,v+3,a-43,v-3),fill=INK,width=5)
        d.line((a-56,v+2,a-43,v-4),fill="#bcd0ca",width=3)
        d.arc((a-47,v-8,a-39,v),-15,268,fill=PALE,width=2)
    elif kind in ("loom","dojo"):
        x=a;v=b+64
        if kind=="dojo":
            for r,co in [(21,GOLD),(18,PALE),(5,GOLD)]:d.ellipse((x-r,v-r+4 if r>5 else v-r,x+r,v+r-4 if r>5 else v+r),outline=co,width=2)
            for s in (-1,1):d.line((x+s*25,v-4,x+s*25,v+4),PALE,2)
        else:
            for i in range(-2,3):
                for j in (-1,1):
                    t=x+i*14
                    d.line((t-7,v+j*8,t,v+j*15,t+7,v+j*8),fill=GOLD,width=2)
                d.polygon([(t-5,v),(t,v-5),(t+5,v),(t,v+5)],"#82bdcb" if n==229 else "#e89dae",PALE)
    elif n==220:
        pts=[(a+x,b+72+t)for x,t in ((-13,-5),(1,6),(10,1),(15,-14))]
        d.line(pts,fill=PALE)
        for x,y in pts:hue(d,x,y,"#697ab7")
    elif n==167:
        # Finish pennant next to the television, above the side of the bed.
        x=a+16
        for j in range(3):
            for i in range(3):
                d.rectangle((x+i*4,b-15+j*4,x+i*4+3,b-12+j*4),PALE if (i+j)%2 else INK)
        d.line((x-1,b-15,x-1,b+6),INK,2)
    elif n in (36,59,209,230,176):
        x=u*16+12;v=b+52
        if n==36:
            d.ellipse((x-7,v-4,x+8,v+2),fill="#bd7838",outline=INK)
            for i in range(3):d.line((x-4+i*4,v-2,x-2+i*4,v+1),fill="#ffcc66",width=2)
        elif n==230:
            d.pieslice((x-7,v-5,x+7,v+3),0,180,fill="#96bfc7",outline=INK)
            d.ellipse((x-6,v-4,x+6,v),fill="#e3924e",outline=INK)
        elif n in (59,209):
            for dx,c in ((-6,"#f68380"),(1,"#76caa9"),(7,"#e7ab43")):hue(d,x+dx,v,c)
        if n in (230,176):
            for t in (-3,3):d.line((x+t,v-5,x+t-1,v-8,x+t,v-11),fill=PALE)


def workshops(p):
    n=p.data["kalos_zone"]
    if n not in (6,7,34,46,57,86,87,92,97,98,163,164,166,183,184,185,204,205,206,216,217,218,227,
                 289,290,291,292,293,294,295,297,298,299,331,332,333,342):return
    def setout(pic):
        d=ImageDraw.Draw(pic)
        def mark(x,y,key,rad=14,tone=None):
            rondel(d,round(x*16+8),round(y*16+8),key,p.palette if tone is None else PALETTES[tone],rad)
        if n in (57,166,206,218,227):
            mark(11,11,{57:54,166:159,206:202,218:214,227:225}[n])
        elif n==46:route_badge(d,True,"ambrette","9",p.palette,-8)
        elif n==6:
            mark(8.5,8.5,54,19)
        elif n==7:
            for t in range(3):
                x=196+t*19
                d.rectangle((x,39,x+16,52),fill="#826463",outline=INK)
                d.rectangle((x+2,42,x+14,49),fill=("#967c6a","#a4b2af","#85b8c9")[t],outline=GOLD)
                d.line((x+4,48,x+8,44,x+12,47),fill=INK,width=2)
            d.line((130,35,173,35),INK,2)
            for x in (131,146,161):
                d.rectangle((x,37,x+9,48),fill=PALE,outline=INK)
                d.rectangle((x+2,39,x+7,44),fill="#945651")
                d.line((x+4,34,x+4,38),GOLD,2)
            hue(d,191,112,"#f04e4f")
        elif n==34:
            for x,s in ((96,-1),(208,1)):
                d.arc((x-9,135,x+9,152),225 if s==-1 else 45,495 if s==-1 else 315,PALE,2)
                d.polygon([(x+5*s,136),(x+10*s,134),(x+10*s,140)],GOLD)
        elif n in (86,87):
            for x,t in ([(255,162),(271,162)] if n==86 else [(128,130),(208,130)]):
                early=x<260 if n==86 else x<160
                d.ellipse((x-7,t-7,x+7,t+7),fill=PALE,outline=INK)
                d.pieslice((x-6,t-6,x+6,t+6),180,360,fill="#65aacc" if early else "#d05855")
                d.line((x-5,t-5,x,t,x+5,t-5),GOLD if early else INK,2)
                d.line((x-6,t,x+6,t),INK,2)
                d.ellipse((x-2,t-2,x+2,t+2),PALE,INK)
        elif n in (163,164,204,205,216,217):
            top=n in (164,205,217)
            local={163:159,204:202,216:214}[n-int(top)]
            if top:
                for x in (11,18):mark(x,6.5,local,12)
                printing(d,232,68)
            else:mark(11,12,local)
        elif n in (183,185):
            mark(8,9.5,174 if n==183 else 214,19)
        elif n==289:
            # The server and the note both refer to pie at the long table.
            for y in (119,151):
                for x in (105,137,169):
                    d.ellipse((x-6,y-4,x+6,y+4),fill=PALE,outline=INK)
                    d.ellipse((x-4,y-2,x+4,y+2),fill="#df9357")
                    d.line((x+9,y-3,x+9,y+3),fill=GOLD,width=2)
            d.ellipse((128,125,155,141),fill="#b9554e",outline=INK)
            for j in range(4):
                d.line((133+j*4,128,137+j*4,138),fill=GOLD,width=2)
            for x in (112,169):hue(d,x,133,"#7fb16f")
        elif n==290:mark(8.5,8,15,14)
        elif n in (291,297,332):
            x,y={291:(152,133),297:(194,181),332:(152,149)}[n]
            printing(d,x,y)
        elif n==292:
            for x in (96,192):
                d.polygon([(x-7,109),(x+7,109),(x+3,116),(x-3,116)],PALE,INK)
                d.line((x-4,118,x+4,118),GOLD,2)
                if x==96:d.line((x-5,111,x+5,111),GOLD)
            d.line((135,166,153,162),fill=INK,width=3)
            for x in (140,144,148):d.point((x,164),GOLD)
        elif n==293:
            mark(16,13,12);mark(25,13,202)
        elif n==295:
            mark(11,13,16);mark(20,13,47)
        elif n==294:
            for x in (31,34,37,40):
                u=x*16+8
                for y in (275,280):
                    d.line((u-5,y,u,y-4,u+5,y),GOLD,2)
        elif n==298:
            for j,tone in enumerate(("#d96668","#8f80c8","#73b08e")):
                u=128+j*14
                d.rectangle((u-3,111,u+3,115),GOLD,INK)
                d.rounded_rectangle((u-5,115,u+5,123),2,fill=tone,outline=INK)
                d.line((u-2,117,u-2,121),PALE,2)
        elif n==299:
            for t in (112,144):
                d.rectangle((116,t-1,187,t+8),fill="#5d758c" if t==112 else "#477055",outline=GOLD)
                for x in (119,184):d.line((x,t,x,t+7),fill=PALE)
            # Suspension cables above the stream, then the clipped garden hedges.
            d.line((121,117,132,112,145,115,159,115,173,112,182,117),fill=GOLD)
            for x in range(130,176,4):d.line((x,115,x,118),fill=GOLD)
            d.line((121,118,182,118),fill=PALE)
            hue(d,151,115,"#866286")
            for x in (132,144,160,172):
                d.polygon([(x-4,148),(x,145),(x+4,148),(x,151)],fill="#f48185",outline=GOLD)
                d.point((x,148),PALE)
            d.line((122,147,126,147,126,150,179,150,179,146,182,146),fill=GOLD)
            for dx,color in ((0,"#d28285"),(8,"#648ab6"),(16,"#e6bf69")):
                u=196+dx
                d.rectangle((u,175,u+5,181),fill=color,outline=INK)
                d.line((u-1,175,u+6,175),PALE)
                d.line((u-1,181,u+6,181),PALE)
        elif n==331:
            for x in (5,13):
                for i,y in enumerate((6,8,10,12)):
                    for dx,dy in ((-4,0),(2,-4),(4,1)):
                        hue(d,16*x+8+dx,16*y+dy,("#fd966b","#d694bf","#fae590","#92c9e8")[i])
            d.rounded_rectangle((147,159,156,166),2,fill="#6ca7b9",outline=INK)
            d.line((151,160,151,153),fill="#52806b",width=2)
            d.line((148,161,155,161),fill=GOLD,width=2)
            for x,v,c in ((147,154,"#df7676"),(155,155,"#f0b274"),(152,150,"#fcdfad")):
                hue(d,x,v,c)
            d.line((147,53,152,48,157,53),PALE,2)
        elif n==333:
            for x in (11,25):mark(x,12,244,15,4)
            mark(18,6.5,202,17,4)
        elif n==342:
            for v in (16*6,16*6+9):
                d.line((82,v+3,88,v-1,94,v+3),GOLD,2)
            for u in (49,128):
                for off,c in ((-6,"#e17a62"),(0,"#fff4a1"),(6,"#8ee1a2")):
                    hue(d,u+off,94,c)
        elif n==97:
            for x in (84,110):printing(d,x,148)
        elif n==98:
            d.line((107,230,125,230,125,212,137,212),fill="#644f65",width=4)
            d.line((107,230,125,230,125,212,137,212),fill="#c37a58",width=2)
            for x,v in ((107,230),(125,212)):hue(d,x,v,"#edb572")
        elif n==184:printing(d,127,164)
        elif n==92:
            from .craft_tables import drafting
            drafting(d)
    p.depth.append(setout)
