"""Worn interior of the barricaded house in Po. Nothing obscures a pickup."""
from PIL import ImageDraw
from .plan import cells
from .habitation import INK,WOOD,PALE,GOLD,PALETTES,wood,bed,cabinet
from .tiles import speckle


def fixture(p,kind,*points):
    def lot(x,y):
        if kind=="desk":return x-2,y-1,x+1,y
        if kind=="bed":return x,y-1,x+1,y
        return x-1,y-1,x,y
    for x,y in points:
        a,b,c,d=lot(x,y)
        p.cover.update(cells(a,b,c,d))
        p.hard.update(cells(a,b if kind=="bed" else d,c,d))
    def draw(im):
        d=ImageDraw.Draw(im)
        for x,y in points:
            a,b,c,e=lot(x,y)
            if kind=="bed":
                bed(d,a,b,PALETTES[3 if x<9 else 6])
            elif kind=="shelf":
                cabinet(d,a,e,2,speckle(a,b,p.salt))
                if x%3:
                    u=a*16+3;v=e*16+2
                    d.polygon([(u,v+5),(u+24,v-10),(u+25,v-5),(u+1,v+10)],fill="#956955",outline=WOOD)
                    d.point((u+3,v+5),PALE)
                    d.point((u+22,v-6),PALE)
            else:
                u,v=a*16+1,y*16+14
                wood(d,u,v-20,u+61,v)
                d.rectangle((u+3,v-7,u+58,v-3),fill="#684b49",outline=INK)
                for i in (u+10,u+44):d.line((i,v-6,i+4,v-6),GOLD)
                d.rectangle((u+4,v-18,u+57,v-9),fill="#5c625f",outline=INK)
                d.rectangle((u+12,v-21,u+30,v-10),fill="#ebc98f",outline=WOOD)
                d.line((u+15,v-13,u+23,v-19,u+26,v-13),fill="#628a9b",width=2)
                d.ellipse((u+20,v-18,u+23,v-15),fill="#a13846")
                for i,c0 in ((38,"#5b4174"),(46,"#b14439")):
                    d.rectangle((u+i,v-23,u+i+5,v-13),fill=c0,outline=INK)
                    d.line((u+i+1,v-17,u+i+4,v-17),fill=PALE,width=2)
    p.feature(draw)


def worn(p):
    def marks(im):
        d=ImageDraw.Draw(im,"RGBA")
        for y in range(4,p.h-2):
            for x in range(2,p.w-2):
                a,b=x*16,y*16+6
                s=speckle(x,y,p.salt)
                if s%101==3:
                    d.ellipse((a-20,b-7,a+24,b+4),fill="#450e2819")
                    d.ellipse((a-18,b-9,a+9,b+5),fill="#34142523")
                if s%17==5:
                    d.line((a,b,a+3,b-4,a+10,b-4,a+18,b+1,a+23,b),fill="#35263598")
                    d.line((a+6,b-6,a+9,b-6,a+14,b-3),fill="#f1bf9674")
                if s%71==1:
                    d.polygon([(a,b-5),(a+11,b-3),(a+9,b+6),(a-3,b+3)],fill="#dbb285",outline=WOOD)
                    d.line((a+2,b-2,a+7,b),fill="#b07455")
        for a in range(43,p.w*16-32,76):
            v=45
            for j in range(3):
                d.line((a+3*j,v,a+3*j,v+9-j*3),fill="#44223758",width=2)
    p.feature(marks)


def pennant(p,x,style=0):
    def logo(im):
        d=ImageDraw.Draw(im)
        a=x*16+8;t=6
        ground="#793551" if style else "#3e495e"
        d.polygon([(a-13,t),(a+13,t),(a+13,t+35),(a+7,t+30),(a,t+37),
                   (a-3,t+31),(a-8,t+36),(a-13,t+33)],fill=ground,outline=INK)
        d.rectangle((a-16,t,a+16,t+4),GOLD,INK)
        d.line((a-9,t+13,a,t+24,a+9,t+13),fill=PALE,width=3)
        d.line((a-2,t+10,a+2,t+15,a-2,t+18),fill=GOLD,width=2)
    p.feature(logo)


def briefing(p):
    """A broken floor compass, fading aisle borders and rolling windows."""
    for x in (11,21,28,35,45):pennant(p,x,x==28)
    def draw(im):
        d=ImageDraw.Draw(im)
        for x in (15,42):
            a=x*16;b=15*16
            for r,c in [(57,"#795046"),(55,"#e0ad76"),(52,"#78504b")]:
                d.arc((a-r,b-r,a+r,b+r),39 if x==15 else 214,358 if x==15 else 170,fill=c,width=2)
            for i in (-1,1):
                d.line((a+i*35,b-20,a,b+24,a-i*35,b-20),fill="#754548",width=8)
                d.line((a+i*35,b-20,a,b+24,a-i*35,b-20),fill="#dfac76",width=3)
            for v in range(b-18,b+1,12):
                d.line((a-9,v,a,v+6,a+9,v),fill="#7e4643",width=4)
        for a in (22*16+8,34*16+8):
            for y in range(27,38):
                b=y*16
                d.rectangle((a-5,b,a+5,b+15),fill="#754c48",outline=INK)
                d.line((a-3,b+6,a,b+3,a+3,b+6),fill=GOLD,width=2)
        for x in (5,44):
            a=x*16;v=27
            d.rectangle((a,v-13,a+122,v+12),fill="#292e44",outline=INK)
            for i in range(6):
                u=a+3+i*20
                d.rectangle((u,v-10,u+16,v+9),fill="#424061",outline="#977969")
                d.polygon([(u+2,v-8),(u+11,v-8),(u+2,v-1)],fill="#686587")
            for i in (0,52):
                u=a+i
                d.polygon([(u,v+9),(u+58,v-9),(u+59,v-4),(u+1,v+14)],fill="#976959",outline=INK)
    p.feature(draw)
