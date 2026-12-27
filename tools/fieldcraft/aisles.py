"""Scuffed tiles and remnants of three uses of the old shop."""
from math import sin,cos,tau
from PIL import ImageDraw
from .tiles import speckle


def abandoned_floor(p,area):
    def draw(im):
        d=ImageDraw.Draw(im,"RGBA")
        def stripe(x,y,u,v,col):
            d.line((x,y+1,u,v+1),fill="#413849",width=5)
            d.line((x,y,u,v),fill=col,width=3)
            d.line((x,y-1,u,v-1),fill="#efe1cc88")
        def lane(x,y,u,v,col):
            # Chipped paint, missing dashes on the worn side of an aisle.
            for i in range(x,u+1,17):
                if speckle(i,y,p.salt)%9:
                    stripe(i,y,min(i+11,u),y,col)
                    stripe(i,v,min(i+11,u),v,col)
        if area=="register":
            for y in (134,307,468):
                lane(85,y,488,y+46,"#ba9469")
            for x in (261,331):
                for y in range(65,535,22):
                    if speckle(x,y,p.salt)%6:
                        stripe(x,y,x,y+15,"#789b9a")
            # Two formerly brightly coloured floor decals at the checkouts.
            for x,y in [(151,461),(301,514)]:
                d.rounded_rectangle((x-32,y-15,x+32,y+15),3,fill="#694b5c",outline="#42374f")
                d.rectangle((x-29,y-12,x+29,y+12),outline="#bc9978")
                for a in (-13,0,13):
                    d.line((x+a-4,y-2,x+a,y+2,x+a+4,y-2),fill="#bfac8c",width=2)
            for a,b in ((59,135),(450,83),(204,368),(331,448),(75,459)):
                d.ellipse((a-36,b-11,a+33,b+11),fill="#281c361c")
                d.ellipse((a-20,b-13,a+10,b+14),fill="#281c3623")
        elif area=="supply":
            for y in (138,198):
                stripe(32,y,462,y,"#a39163")
                for x in range(53,442,12):
                    d.line((x,y-3,x+4,y+3),fill="#55536c",width=3)
            for x in (75,175,321,421):
                d.line((x-7,162,x,168,x-7,174),fill="#bdafb4",width=3)
            for a,b,n in ((60,76,98),(188,76,105),(347,76,104),(56,226,135),(263,226,185)):
                d.rectangle((a,b,a+n,b+54),outline="#403944",width=2)
                d.rectangle((a+3,b+3,a+n-3,b+51),outline="#a79680")
        else:
            # The shot is composed around the camera trial in the empty
            # store. The corners are printed flush, never solid barriers.
            x,y=296,306
            for n in (104,99):
                for i in range(16):
                    a=speckle(i,n,p.salt)
                    d.arc((x-n,y-n,x+n,y+n),i*22.5,i*22.5+12+a%11,
                          fill="#91859f" if n>100 else "#4f475f",width=2)
            for i in range(4):
                co,si=cos(tau*i/4),sin(tau*i/4)
                dx=x+int(94*co);dy=y+int(94*si)
                d.polygon([(dx+8,dy),(dx,dy+8),(dx-8,dy),(dx,dy-8)],fill="#726584",outline="#423a50")
                d.ellipse((dx-3,dy-3,dx+3,dy+3),fill="#c3b595")
            for i,j in ((-1,-1),(-1,1),(1,-1),(1,1)):
                u=x+88*i;v=y+88*j
                d.line((u-25*i,v,u,v,u,v-25*j),fill="#ab9897",width=4)
                d.line((u-25*i,v+1,u,v+1,u,v-25*j),fill="#524768")
        for j in range(5,p.h-2):
            for i in range(2,p.w-2):
                n=speckle(i,j,p.salt)
                a=i*16;b=j*16+5
                if n%59==18:
                    d.rectangle((a+3,b-4,a+13,b+3),fill="#b9b0a2",outline="#534955")
                    d.line((a+5,b-2,a+9,b-2),fill="#956663")
                    d.line((a+6,b,a+11,b),fill="#776575")
                    d.line((a+11,b+3,a+13,b+1),fill="#4c455b")
                if n%7:continue
                d.line((a-2,b,a+6,b-2,a+11,b-2),fill="#28263965")
                d.line((a+3,b+3,a+8,b+2),fill="#c4bab861")
                if n%3==0:
                    d.polygon([(a+3,b+7),(a+8,b+3),(a+10,b+6)],fill="#87a8ac",outline="#4e5363")
    p.feature(draw)
