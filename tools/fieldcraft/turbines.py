"""Wind farm. Feet follow the concrete pads on either side of the road."""
from math import sin,cos,pi
from PIL import Image,ImageDraw
from .bungalows import FOLDER,uri

TONES=("#35435b","#5b7594","#82a7bb","#b8d4d5","#e3efdf","#fff8da")
FRAMES=12
# Centre column, bottom row of the pad, first frame, size.
TOWERS=((10,11,1,0),(5,17,6,0),(20,22,3,0),
        (27,13,8,1),(27,21,0,1),(27,28,4,1),
        (5,30,1,1),(13,28,8,1),(20,29,6,1))


def rotor(frame,rear):
    im=Image.new("RGBA",(68,112))
    d=ImageDraw.Draw(im)
    x=34
    ink,low,mid,pale,high,glint=TONES
    y=50 if rear else 39
    radius=24 if rear else 29
    # Four low concrete faces enclose the non-walkable grid. The cable
    # cabinet and two yellow corners indicate which side is the front.
    d.ellipse((11,89,57,111),fill=(43,53,74,70))
    for z,color in ((5,ink),(3,low),(0,ink),(-1,mid)):
        d.polygon([(13,82+z),(55,82+z),(57,87+z),(57,104+z),
                   (55,106+z),(13,106+z),(11,104+z),(11,86+z)],fill=color)
    d.rectangle((13,83,55,103),fill=pale)
    d.line((13,104,55,104),fill=high)
    for a in (15,48):
        d.rectangle((a,100,a+5,102),fill=low)
        for i in (1,4):d.line((a+i,100,a+i-1,102),fill="#f7b34f")
    d.ellipse((23,87,45,100),fill=low,outline=ink)
    d.ellipse((23,85,45,96),fill=mid,outline=ink)
    d.arc((24,86,44,95),0,180,fill=high,width=2)
    d.polygon([(30,y),(38,y),(41,91),(39,93),(29,93),(27,91)],fill=low,outline=ink)
    d.polygon([(31,y),(36,y),(38,90),(30,91)],fill=high)
    d.line((36,y+3,38,91),fill=mid,width=2)
    d.line((31,y+4,30,90),fill=glint)
    for j in (78,83):
        d.line((29,j,39,j),fill="#3978a1",width=2)
        d.point((31,j),fill="#89cee1")
    d.rectangle((31,y-6,44,y+4),fill=mid,outline=ink)
    d.line((32,y-5,43,y-5),fill=high)
    d.rectangle((39,y-9,41,y-7),fill=ink)
    d.point((40,y-9),fill="#f78042")
    for index in range(3):
        angle=(frame/FRAMES+index)*2*pi/3
        def point(r,v):
            return x+round(r*sin(angle)+v*cos(angle)),y+round(-r*cos(angle)+v*sin(angle))
        d.polygon([point(r,v)for r,v in ((1,-2),(11,-4),(radius,-1),(radius,1),(13,2),(2,2))],fill=pale,outline=ink)
        d.polygon([point(r,v)for r,v in ((4,0),(11,-3),(radius-2,0),(12,0),(5,1))],fill=glint)
        d.line([point(6,1),point(14,1),point(radius-4,0)],fill=mid)
        d.line((point(radius-4,-1),point(radius-4,1)),fill="#bf6942",width=2)
    for a,col in ((5,ink),(4,pale),(3,high),(2,low),(1,"#e39c45")):
        d.ellipse((x-a,y-a,x+a,y+a),fill=col)
    d.point((x-1,y-1),fill=glint)
    return im


def key(i,rear):
    return "rotor_%d_%02d"%(rear,i%FRAMES)


def create():
    for rear in (0,1):
        for i in range(FRAMES):
            rotor(i,rear).save(FOLDER/(key(i,rear)+".png"),optimize=True)


def install(p):
    p.retire_sheet("09bb37d1","fa48e789","3bb18705")
    cycles={}
    for x,y,first,rear in TOWERS:
        assert p.fixed[y-2:y+1,x-1:x+2].all(),(x,y)
        frames=[uri(key(first+i,rear))for i in range(FRAMES)]
        row=[frames[0],x,y,[34,112]]
        p.additions.append(row)
        p.props.append(row)
        cycles[frames[0]]=frames
    p.art["prop_cycles"]=cycles
