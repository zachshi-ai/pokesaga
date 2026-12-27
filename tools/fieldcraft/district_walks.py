"""A lane through the trees and its opposite across the two gates."""
from math import cos,sin
from PIL import ImageDraw
import numpy as np
from scipy import ndimage
from .groves import SPECIES,floret
from .streetside import inlay,curb,fill,soften
from .windbreaks import scatter,shape
from .tiles import speckle,surface


def prepare(p):
    late=p.region=="b2"
    if p.id.endswith("white_forest"):
        p.art["field_framing"]={"zoom":1.49,"views":[
            [45 if late else 43,38,12,10,35,1.31],
            [18,47,14,10,45,1.23],[51,10,11,8,39,1.2]]}
        if late:
            p.art["field_framing"]["views"].append([28,21,14,14,99,1.05])
            # Alternate the two small routes in and out at the bases of
            # the trees. All turns and NPC interaction tiles stay clear.
            for box in [(8,26,8,28),(14,32,14,33),(15,25,15,25),(34,34,34,35),
                        (35,41,35,42),(51,13,51,17),(53,23,53,25),(51,30,51,33),
                        (11,39,13,39),(20,38,21,38),
                        (27,24,27,26),(29,32,29,34),(33,40,33,43),(27,43,27,44)]:
                p.verge("meadow",box)
                p.bed("mix",box)
        # Only the tree key changes. The two solid cells on each side of
        # the trunk, Z sort, bench and inn clearance all stay registered.
        for obj in p.additions:
            if obj[0]!="tree":continue
            x,y=obj[1:3]
            i=int((x+1.8*sin(y/5)+1.5*cos(y/4+x/5))/9)
            j=int((y+2.2*cos(x/5)+1.5*sin(x/3+y/6))/8)
            n=speckle(i,j,921)
            mix=["beech","alder","cedar","linden","beech"]
            obj[0]=SPECIES[mix[(n+(speckle(x,y,147)%4==0))%5]]
        p.depth.append(lambda pic:shade(p,pic,late))
    else:
        p.art["field_framing"]={"zoom":1.5,"views":[
            [42,38,13,10,40,1.28],[27,43 if late else 39,12,11,51,1.15],
            [50,10,9,9,51,1.22],[42 if late else 35,47,11,9,41,1.28],
            [27,18,15,14,127,1.0] if late else [19,46,14,10,46,1.22]]}
        if late:
            p.square("quay",(38,38,45,40),(24,21,30,22),(25,29,29,31))
            p.verge("lawn",(21,22,22,22),(32,22,33,22),(21,30,22,30),(32,30,33,30))
            p.bed("mix",(21,22,22,22),(32,22,33,22),(21,30,22,30),(32,30,33,30))
            p.verge("lawn",(19,52,21,53),(17,52,18,53),(22,52,23,53),(33,52,39,53))
            for x in (21,33):
                p.bed("iris",(x,45,x+1,46))
            p.bed("rose",(18,53,22,53),(34,53,38,53))
        p.depth.append(lambda pic:streets(pic,late))


def shade(p,pic,late):
    # Areas previously filled by a single tree stamp or a bare collision
    # edge, including the long strip behind the tree house in this era.
    occupied=np.zeros_like(p.fixed)
    for x,y in p.support:occupied[y,x]=True
    patch=p.fixed&~occupied
    patch[:12,42:]=False
    patch[45:55,:10]=False
    if late:
        # Keep the ladder and bottom branches of the oak readable.
        patch[15:22,26:31]=False
    else:
        patch[:12,54:]=p.fixed[:12,54:]&~occupied[:12,54:]
        patch[53:58,:9]=False
    for obj in p.additions:
        if obj[0] not in SPECIES.values():continue
        x,y=obj[1:3]
        for j in (y-1,y):
            for i in (x-1,x):
                if not p.fixed[j,i]:continue
                pic.paste(surface("fern",speckle(i,j,63)%8),(i*16,j*16))
    if late:
        scatter(p,pic,patch,baked=True)
    else:
        # The outer arch and trees below the ledge are separate props.
        patch[44:53,:9]=False
        for y in (41,43):
            for x in (21,22):
                if p.fixed[y,x]:
                    fill(pic,"fern",x,y-1,x,y)
                    pic.alpha_composite(shape("beech",x%2,16,31),(x*16,y*16-15))
        core=ndimage.binary_erosion(patch,iterations=1)
        scatter(p,pic,patch & ndimage.binary_dilation(core,iterations=2),baked=True)
    soften(pic,.84 if late else .66)
    # Tufts, sparse lilac flowers and fungi in the transition to shade.
    d=ImageDraw.Draw(pic)
    belt=ndimage.binary_dilation(p.fixed)&p.dry&(p.road=="")&~p.step
    for j,i in zip(*belt.nonzero()):
        x,y=int(i),int(j)
        if (x,y) in p.guests|p.reserved|p.cover or (x,y) in p.accents:continue
        n=speckle(x,y,15)
        u=16*x+6;v=16*y+7
        if n%8 in (0,1):
            pic.alpha_composite(floret(n%4,n%5),(x*16,y*16))
        elif n%16==3:
            for a,b in [(0,0),(7,4)]:
                d.rectangle((u+a,v+b-3,u+a+2,v+b+1),fill="#fcdb95",outline="#914337")
                d.ellipse((u+a-2,v+b-6,u+a+4,v+b-2),fill="#cf6250",outline="#824742")
                d.point((u+a,v+b-5),fill="#ffe8bb")
        elif n%3:
            for dx in (-4,0,2,5):d.line((u+dx,v+2,u+dx-1,v-n%4),fill="#5caa60")
    if late:
        for y in (21,27,33,43):
            u=456;v=y*16+7
            for offset in (-9,9):
                d.ellipse((u+offset-4,v-2,u+offset+3,v+2),fill="#e4d5a3",outline="#bfa263")
        for i in (35,45):
            for k in range(3):
                pic.alpha_composite(floret(1 if k%2 else 3,k),(16*(i+k),16*50))


def streets(pic,late):
    # Flush crossing treads. No painted lanes imply a passage through a
    # building, and the tower's three lanes stay open even on event days.
    d=ImageDraw.Draw(pic)
    if late:
        # The skyline is behind the clock, without another row of lit
        # windows shining through the clock's stepped roof.
        mask=pic.crop((287,0,594,146))
        cover=mask.convert("RGB").point(lambda i:(i*53+39*47)//100)
        pic.paste(cover,(287,0))
        for x in (12,18,36,41,48):
            for y in (22,30):
                if x==36 and y==30:continue
                u=x*16+8;v=y*16+8
                for i in (-1,1):
                    d.line((u-6,v+i*5,u+6,v+i*5),fill="#8b94a5",width=2)
        for x in (26,28):
            for y in (25,27):
                inlay(d,x*16+8,y*16+8,5,"#587993")
        for y in (24,28,31):
            for u in (26*16,29*16-2):
                d.rectangle((u,y*16,u+2,y*16+11),fill="#efd698")
        for y in (350,470,735):
            for i in range(5):
                u=412+13*i
                d.line((u,y,u+5,y),fill="#ebe3bc",width=2)
        curb(d,38,45,649,[(41,43)],"#bc9b6e")
        for x,y in ((16,38),(36,38),(24,47),(40,47),(52,28),(52,40),(17,47)):
            for i in range(5):
                u=x*16+5+i*7;v=y*16+6
                d.rectangle((u-2,v-5,u+1,v+7),fill="#dbd4bd",outline="#ac9e83")
        for x,y in ((22,45),(23,45),(31,45),(32,45),(18,50),(19,50),(36,50),(37,50)):
            pic.alpha_composite(floret(1+x%2,x%3),(x*16,y*16))
        for x in (16,37):
            for y in (34,36,42,44):
                d.line((16*x+8,16*y+1,16*x+8,16*y+13),fill="#d0ac6b",width=2)
        for x in (25,29):inlay(d,16*x+8,16*22+8,7,"#37979a")
    else:
        for y in (45,47):
            curb(d,25,30,y*16,[(27,28)],"#b79467")
        for x in (25,29):
            inlay(d,16*x+8,16*40+8,6,"#837ec4")
