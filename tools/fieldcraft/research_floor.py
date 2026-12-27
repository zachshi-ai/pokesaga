"""Small-scale fittings and floor paint for the island research stations."""
from PIL import ImageDraw

CYAN="#98fbec"
GOLD="#ffe59a"
BLUE="#9ddffc"
ROSE="#ffbdcf"


def wayfinding(p,*marks):
    """Arrows embedded in an existing guide stripe, pointing towards the door."""
    def draw(im):
        d=ImageDraw.Draw(im)
        for x,y,face,color in marks:
            dx,dy={"N":(0,-1),"S":(0,1),"W":(-1,0),"E":(1,0)}[face]
            for along in (-2,4):
                a=x*16+8+along*dx
                b=y*16+8+along*dy
                for width,ink in [(5,"#355674"),(3,color)]:
                    d.line([(a-4*dx-5*dy,b-4*dy+5*dx),(a,b),
                            (a-4*dx+5*dy,b-4*dy-5*dx)],fill=ink,width=width,joint="curve")
    p.feature(draw)


def zone(p,area,ink="#6696ad",tint=(78,146,175,38)):
    """Paint a work area, not a wall. Leave a gap in the middle of each side."""
    l,t,r,b=area
    def draw(im):
        d=ImageDraw.Draw(im,"RGBA")
        u=l*16+2;v=t*16+2;w=r*16+13;h=b*16+13
        d.rounded_rectangle((u,v,w,h),radius=7,fill=tint)
        for x,s in [(u,1),(w,-1)]:
            for y,k in [(v,1),(h,-1)]:
                d.line((x+16*s,y,x+4*s,y,x,y+4*k,x,y+15*k),fill=ink,width=2)
                d.line((x+16*s,y+k*2,x+5*s,y+k*2,x+s*2,y+k*5,x+s*2,y+15*k),fill="#f0fff6")
    p.feature(draw)


def samples(d,x,y,side):
    # A rack of stoppered vials next to a tray, or a bench microscope.
    u=x*16+6;v=y*16
    ink="#34465d"
    d.rectangle((u,v-4,u+25,v+8),"#596875",ink)
    d.rectangle((u+1,v-3,u+24,v+5),"#bfdcdd")
    if side==0:
        for i,liquid in enumerate(("#6e95db","#65c78f","#e59e73")):
            a=u+4+i*7
            d.rectangle((a-2,v-14,a+2,v+3),"#c9f6fd",ink)
            d.rectangle((a-1,v-6-i,a+1,v+2),liquid)
            d.rectangle((a-2,v-14,a+2,v-12),"#c3584a",ink)
            d.point((a-1,v-9),"#ffffff")
        d.line((u+1,v,u+24,v),fill="#507084",width=2)
    else:
        d.rounded_rectangle((u+9,v-14,u+21,v+3),4,outline=ink,width=4)
        d.line((u+14,v-12,u+18,v-10,u+18,v+1),fill="#7790a3",width=2)
        d.line((u+15,v-18,u+7,v-7),fill=ink,width=6)
        d.line((u+15,v-17,u+8,v-9),fill="#a2baca",width=3)
        d.line((u+3,v-3,u+15,v-3),fill=ink,width=3)
        d.line((u+8,v+1,u+20,v+1),fill="#e5ffff",width=2)


def album(d,x,y):
    a=x*16+1;b=y*16+2
    d.rectangle((a,b-4,a+24,b+9),"#975449","#693e41")
    for offset in (2,13):
        u=a+offset
        d.rectangle((u,b-5,u+9,b+6),"#fff3cc","#8e7360")
        d.rectangle((u+2,b-3,u+7,b+1),"#8dc5ce")
        d.rectangle((u+2,b,u+7,b+1),"#497f63" if offset==2 else "#be7961")
        d.point((u+4,b-2),"#ffffdf")
        d.line((u+2,b+3,u+6,b+3),fill="#8a7159")


def wakes(p,*sites):
    """Ripples around water roots; applied below the mangrove sprite."""
    def draw(im):
        d=ImageDraw.Draw(im)
        for x,y in sites:
            u=x*16+8;v=y*16+11
            for h,k in [(7,"#487cb5"),(6,"#8fdbdf"),(3,"#77c5db")]:
                d.arc((u-15-h,v-h,u+15+h,v+h),9,151,fill=k)
            d.line((u-24,v+2,u-20,v+4),fill="#c1edf1")
            d.line((u+22,v+3,u+25,v+2),fill="#cdfdf7")
    p.feature(draw)
