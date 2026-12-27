"""Three bands of receding mountains behind the League's high stair."""
from math import sin
from PIL import ImageDraw
from .tiles import speckle


def twilight(d,left,right,t,b,c1,c2):
    # Steps of a few pixels keep the field on the same palette as the roofs.
    a=bytes.fromhex(c1);z=bytes.fromhex(c2)
    for y in range(t,b,5):
        c=tuple(int(n+(m-n)*(y-t)/(b-t)) for n,m in zip(a,z))
        d.rectangle((left,y,right,min(y+4,b)),fill=c)


def parapets(p,pic):
    """Distant windows below the stage. Clip the entire silhouette
    against the four coloured platforms, including the lift."""
    from PIL import Image
    import numpy as np
    void=Image.new("RGBA",pic.size)
    d=ImageDraw.Draw(void)
    twilight(d,0,pic.width,0,470,"232942","464564")
    twilight(d,0,pic.width,470,pic.height,"464564","24243e")
    for x in range(-20,pic.width+20,34):
        n=speckle(x,5)
        y=388+n%165
        r=13+n%8
        d.rectangle((x-r,y,x+r,pic.height),fill="#323550")
        d.polygon([(x-r-3,y),(x,y-20-n%17),(x+r+3,y)],fill="#323550")
        d.line((x-r-3,y,x,y-20-n%17),fill="#585876")
        for j in range(y+5,min(y+189,790),24):
            for u in range(x-r+4,x+r-2,6):
                d.line((u,j,u,j+5),fill="#7c7b91" if speckle(u,j)%5==0 else "#494963",width=2)
    for n in range(262):
        x=speckle(n,15)%pic.width;y=speckle(n,85)%420
        d.point((x,y),fill="#82839d")
        if n%15==0:
            d.line((x-1,y,x+1,y),fill="#aeabd1")
            d.line((x,y-1,x,y+1),fill="#efe1c5")
    mask=Image.fromarray((np.array(p.fixed)*255).astype("uint8")).resize(pic.size,Image.Resampling.NEAREST)
    pic.paste(void,(0,0),Image.composite(void.getchannel("A"),Image.new("L",pic.size),mask))


def ranges(pic):
    d=ImageDraw.Draw(pic)
    w,h=pic.size
    twilight(d,0,w,0,343,"584c6c","d59983")
    for layer,cols in enumerate((("#7d6578","#a17978","#655a77"),("#58516c","#856978","#4c4964"),
                                 ("#484661","#625974","#373953"))):
        y0=331+layer*141
        d.rectangle((0,y0,w,h),fill=cols[0])
        for x in range(-90,w+160,85):
            n=speckle(x,layer,101)
            l=x+n%39;a=l+40+n%43;r=a+80
            k=y0-71-(n//7)%113
            pts=[(l-62,y0+7),(l,k+51),(a-13,k+9),(a,k),(a+17,k+13),(r,y0+20)]
            d.polygon(pts,fill=cols[0])
            d.polygon([(a,k),(a-25,k+55),(a-22,k+31),(l,k+66),(a-13,k+9)],fill=cols[1])
            d.polygon([(a+17,k+13),(r,y0+20),(a-6,y0+16),(a+25,k+53)],fill=cols[2])
            d.line((a-22,k+25,a-12,k+11,a,k),fill=cols[1],width=3)
    # Nearer banks are oriented along the walls, stepping down from
    # the two landings. Sky and ridges have no misleading floor edge.
    for side in (-1,1):
        for i,colors in enumerate((("#484058","#6b5871","#544860"),
                                   ("#564454","#856775","#674e5e"),
                                   ("#5d4759","#9b766e","#765769"))):
            start=167+i*106
            for y in range(204+i*96,h+130,47):
                n=speckle(i+57,y,side+7)
                a=start+int(67*sin(y/85)+35*sin(y/47))+n%37
                b=n%51;u=w//2-side*a
                def pt(x,v):return u+x*side,y+v
                d.polygon([pt(-214,69),pt(-135,23),pt(-60,5),pt(-9,-b),pt(47,13),
                           pt(89,78),pt(18,109),pt(-118,83)],fill=colors[0])
                d.polygon([pt(-88,19),pt(-14,-b),pt(25,0),pt(-9,4),pt(-42,18)],fill=colors[1])
                d.polygon([pt(-96,20),pt(-29,13),pt(-61,60),pt(-103,65)],fill=colors[2])
                d.polygon([pt(-9,4),pt(24,1),pt(9,47),pt(-38,48)],fill=colors[2])
                d.line([pt(-61,2),pt(-9,-b),pt(28,0)],fill=colors[1],width=2)
                for j in range(4):
                    k=speckle(y,j,i)
                    m=-60+(k%133)
                    d.line([pt(m,24+j*4),pt(m+18+k%17,24+j*4)],fill=colors[0],width=2)
                for j in (0,1,2):
                    k=speckle(y,j,i)
                    off=(k%15)-10
                    d.line([pt(-55+off,5+j*2),pt(-31+off,4+j*2-b//3),
                            pt(-8+off,1+j*2-b//2)],fill=colors[2])
                    d.line([pt(13-off,13+j*2),pt(25-off,10+j*2)],fill=colors[0])
                if (n>>3)%4==0:
                    # A narrow clump of firs on some ledges, rooted
                    # within their silhouettes and wholly behind the steps.
                    for j in range(n%4+2):
                        ox=j*8-97;oy=7-j*2
                        r=14+speckle(ox,y)%14
                        a,v=pt(ox,oy)
                        dark=("#343652","#403b53","#38344a")[i]
                        lit=("#484a61","#534961","#584d59")[i]
                        d.line((a,v-r//2,a,v+2),fill=dark,width=2)
                        for k in range(3):
                            c=v-r+k*r//4
                            d.polygon([(a-4-k,c+r//3),(a,c),(a+4+k,c+r//3)],fill=dark)
                            d.line((a-3-k,c+r//3-2,a,c),fill=lit)
    for i in range(110):
        n=speckle(i,74)
        y=311+n%890
        x=speckle(i,31)%w
        for j in range(3):
            u=x-4+j*12;v=y+j*3
            d.line((u,v,u+39+n%36,v),fill="#897381" if j!=1 else "#aa8d92",width=1)
