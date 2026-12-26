"""The two reliefs on the processional way and the meridian of the water garden."""
import math
from PIL import ImageDraw

from .plan import cells


def polar(x,y,a,r):
    return x+round(math.cos(a)*r),y+round(math.sin(a)*r)


def disk(d,x,y,r,paint):
    d.ellipse((x-r,y-r,x+r,y+r),fill=paint)


def constellations(d,x,y,theme,sign,r):
    ink,mid,trim,light,floor=theme
    for s,c in ((r,ink),(r-1,trim),(r-3,mid),(r-5,ink)):
        disk(d,x,y,s,c)
    for u,v in [(-10,-10),(-12,2),(-10,9),(6,9),(11,-4),(2,-10)]:
        d.point((x+u,y+v),fill=trim)
    if sign:
        for a in range(8):
            base=math.pi*a/4
            d.polygon([polar(x,y,base+t,k) for t,k in [(-.24,8),(0,r-6),(.24,8)]],fill=trim)
        disk(d,x,y,7,trim)
        disk(d,x,y,5,light)
    else:
        disk(d,x,y,11,light)
        disk(d,x+5,y-3,10,ink)
        d.line((x+4,y-7,x+4,y+1),fill=light)
        d.line((x+2,y-3,x+6,y-3),fill=light)


def relief(d,mid,base,theme,sun):
    ink,body,trim,light,tint=theme
    def bar(l,t,r,b,c,e=None):
        d.rectangle((mid+l,base+t,mid+r,base+b),fill=c,outline=e)
    def step(width,v,h):
        bar(-width,v,width,v+h,body,ink)
        bar(-width+1,v+1,width-1,v+1,light)
        bar(-width+1,v+2,width-1,v+3,trim)
        for i in range(4,width*2-4,16):
            bar(i-width,v+2,i-width,v+h,body)
    step(87,-6,6)
    step(83,-12,6)
    bar(-76,-51,76,-12,tint,ink)
    bar(-74,-46,74,-15,body)
    bar(-71,-43,71,-21,ink)
    for s in (-1,1):
        pts=[(mid+s*u,base+v) for u,v in [(25,-37),(35,-31),(46,-39),(54,-29),(68,-34)]]
        d.line(pts,fill=trim)
        for j,(x,y) in enumerate(pts):
            disk(d,x,y,2,trim)
            if j%2:d.line((x-4,y,x+4,y),fill=light)
            d.point((x,y),fill=light)
        for i in range(24,72,8):
            bar(s*i-1,-18,s*i+2,-17,trim)
    step(84,-53,8)
    step(69,-57,5)
    step(32,-61,5)
    for x in [-76,76]:
        bar(x-5,-49,x+5,-10,body,ink)
        bar(x-3,-48,x,-11,trim)
        bar(x-3,-48,x-3,-11,light)
        for y in (-51,-26,-17):
            bar(x-7,y,x+7,y+6,trim,ink)
            bar(x-6,y+1,x+6,y+1,light)
    constellations(d,mid,base-33,theme,sun,23)
    # The readable panel faces the path, with four tiny lines of incised text.
    bar(-14,-14,14,-2,body,ink)
    for row in range(3):
        for i in range(4):
            a=-9+i*5
            bar(a,-11+3*row,a+(row+i)%3+1,-11+3*row,light)


def markers(p,theme,sun):
    for x,line in [
        (37,"西廊　沿石灯向北，尽头的紫色光门通往究极空间。向东过拱门直达祭台。"),
        (93,"东廊　北边的光门通往究极之洞。去究极大都会，沿东侧石桥向右走。")
    ]:
        p.notice(x,56,line)
        p.objects[-1]["reading"]=True
        p.cover.update(cells(x-5,53,x+5,56))
        p.hard.update(cells(x-5,54,x+5,56))
        p.rail("iron",(x-6,62),(x-2,62))
        p.rail("iron",(x+2,62),(x+6,62))
        p.rail("iron",(x-5,53),(x+5,53))
        p.bed("iris" if not sun else "rose",(x-3,62,x+3,62))

    def paint(im):
        d=ImageDraw.Draw(im)
        ink,body,trim,light,tint=theme
        for x in (37,93):
            u=x*16+8
            relief(d,u,56*16+14,theme,sun if x==37 else not sun)
            for s in (-1,1):
                y=59*16+8+32*s
                d.line((u-120,y,u+120,y),fill=body,width=3)
                d.line((u-120,y,u+120,y),fill=light)
                for i in range(-112,113,32):
                    a=u+i
                    d.polygon([(a-5,y),(a,y-3),(a+5,y),(a,y+3)],fill=trim,outline=ink)
        # Rings graduated like a sky chart. The pale centre is kept
        # clear for the player and the group present during the story.
        for cy,r in [(73,146),(51,82),(24,82)]:
            x,y=65*16+8,cy*16+8
            for radius in (r-18,r-33):
                d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=body,width=2)
                radius-=2
                d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=trim)
            for i in range(48):
                a=i*math.pi/24
                major=i%4==0
                d.line([polar(x,y,a,r-22),polar(x,y,a,r-(31 if major else 26))],fill=light if major else trim,width=2)
                if cy==73 and major:
                    u,v=polar(x,y,a,90)
                    disk(d,u,v,9,ink)
                    disk(d,u,v,8,trim)
                    disk(d,u,v,6,body)
                    # An illuminated crescent changes side after a full moon.
                    for h in range(-6,7):
                        span=math.sqrt(36-h*h)
                        lim=span*math.cos(a)
                        if lim>=span-.001:continue
                        left,right=(lim,span) if a<math.pi else (-span,-lim)
                        d.line((u+round(left),v+h,u+round(right),v+h),fill=light)
                if cy==73 and i%6==0:
                    d.polygon([polar(x,y,a+t,b) for t,b in ((-.09,45),(0,76),(.09,45),(0,39))],
                              fill=trim,outline=ink)
                    d.line([polar(x,y,a,44),polar(x,y,a,66)],fill=light)
    p.feature(paint)
