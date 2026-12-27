"""Small place-specific details painted into walkable ground in Galar."""
import math

from PIL import ImageDraw
from .tiles import speckle


def dial(p,x,y,ruin=False):
    """Sight stones in a half-buried ring with three lines to the northern gaps."""
    def render(im):
        d=ImageDraw.Draw(im,"RGBA")
        u=x*16+8;v=y*16+8
        deep=(88,74,74,215);clay=(177,145,104,255);light=(247,219,160,251)
        for i in range(32):
            if ruin and i in (4,5,11,23):continue
            z=speckle(i,x,y)
            angle=i*math.pi/16
            def point(r,t=0):
                return (u+round(r*math.sin(angle+t)),v-round(.78*r*math.cos(angle+t)))
            dist=(34 if ruin else 55)-z%3
            d.polygon([point(dist+a,s) for a,s in [(0,-.09),(0,.08),(7,.09),(7,-.088)]],clay,deep)
            d.line((point(dist+5,-.064),point(dist+5,.06)),light)
            if z%4==1:
                b,c=point(dist+9)
                d.line((b-3,c,b,c-2,b+4,c),(70,113,80,240),2)
            if not ruin and i in (0,5,27):
                d.line((point(15),point(52)),deep,3)
                d.line((point(15),point(50)),light)
                d.polygon([point(49),point(37,-.115),point(39),point(37,.115)],light,deep)
        if ruin:
            for s in (-1,1):
                d.line((u+s*20,v+6,u+s*13,v-8,u+s*9,v-8,u+s*9,v+6),deep,4)
            d.polygon([(u-9,v-13),(u+9,v-13),(u+8,v-8),(u-8,v-8)],clay,deep)
            d.rectangle((u-6,v-8,u+6,v+8),deep,light)
            d.line((u-19,v+10,u+19,v+10),deep,2)
            d.rectangle((u-2,v-4,u+2,v+1),light)
        else:
            d.ellipse((u-17,v-14,u+17,v+13),clay,deep,2)
            d.ellipse((u-12,v-9,u+12,v+9),deep,light)
            d.ellipse((u-5,v-4,u+5,v+4),light)
    p.feature(render)


def spores(p):
    """Glow along the east fork and the dark trail around the small pool."""
    def render(im):
        d=ImageDraw.Draw(im,"RGBA")
        for x in range(1,p.w-1):
            for y in range(1,p.h-1):
                if p.terrain((x,y))!="mist":continue
                z=speckle(x,y,73)
                a=x*16;b=y*16
                d.rectangle((a,b,a+15,b+15),(68,52,113,60))
                for dx,dy in ((0,1),(1,0),(-1,0),(0,-1)):
                    if p.terrain((x+dx,y+dy)) not in ("shadow","pine","fern"):continue
                    for i in range(4):
                        u=a+8+6*dx+(4*i-7)*abs(dy)
                        v=b+8+6*dy+(4*i-7)*abs(dx)
                        c=z//(4*i+1)
                        d.ellipse((u-3,v-2,u+2,v+2),(51,82,94,172))
                        if c%3:continue
                        d.line((u,v,u-2,v-3),(69,126,124,241),2)
                        d.point((u-2,v-3),(161,237,203,236))
                if z%7==4 and (x,y) not in p.reserved:
                    u=a+z//3%8+4;v=b+z//57%10+3
                    d.line((u-2,v,u+2,v),(246,208,244,174))
                    d.line((u,v-2,u,v+2),(247,219,244,214))
                    d.point((u+4,v+2),(155,233,227,220))
        for key,x,y,_ in p.props:
            if not key.endswith("/bulb.png"):continue
            for r in (20,15,11):
                a=16*x+8;b=16*y+3
                d.ellipse((a-r,b-r,a+r,b+r),(169,228,233,36))
    p.feature(render)


def threads(d,u,v,subject):
    """Textiles stay flush with the floor so the entire story cast can move here."""
    edge,thread,gold="#583f62","#edc391","#fff0bb"
    if subject=="key":
        for i in (-1,1):
            for j in (-1,1):
                a=u+45*i;b=v+13*j
                d.line((a-12*i,b,a,b,a,b-j*7),thread,2)
                d.polygon([(a-8*i,b-j*5),(a-5*i,b-j*8),(a-8*i,b-j*11),(a-11*i,b-j*8)],thread)
        for w,c in ((7,edge),(4,thread)):
            d.ellipse((u-29,v-11,u-7,v+11),outline=c,width=w)
            d.line((u-10,v,u+31,v),c,w)
            for a in (u+18,u+27):d.line((a,v,a,v+8),c,w)
        d.line((u-9,v-1,u+29,v-1),gold)
    elif subject=="survey":
        ink="#28536b";bright="#b3e5de"
        for j in (-1,1):
            a=u+26*j
            d.line((a,v-13,a+11*j,v-13,a+11*j,v-5),bright,2)
            d.line((a,v+13,a+11*j,v+13,a+11*j,v+5),bright,2)
        d.line((u+8,v+7,u+18,v+17),ink,8)
        d.line((u+8,v+7,u+18,v+17),thread,4)
        d.ellipse((u-19,v-18,u+11,v+12),ink,bright,2)
        d.polygon([(u-9,v+4),(u-13,v-2),(u-7,v-8),(u+4,v-10),(u+3,v-1),(u-3,v+4)],"#8ec575",gold)
        d.line((u-10,v+4,u+2,v-7),bright)
        d.line((u-3,v-2,u-3,v-6),bright)
    elif subject=="scroll":
        for j in (-1,1):
            d.line((u+11*j,v-8,u+22*j,v-8,u+22*j,v,u+29*j,v),edge,3)
            d.line((u+11*j,v-8,u+22*j,v-8,u+22*j,v,u+29*j,v),gold)
        d.line((u-11,v-8,u+9,v-8,u+9,v+8,u-7,v+8,u-7,v-3,u+4,v-3,u+4,v+3,u-2,v+3),edge,4)
        d.line((u-11,v-8,u+9,v-8,u+9,v+8,u-7,v+8,u-7,v-3,u+4,v-3,u+4,v+3,u-2,v+3),gold,2)
