"""Trail through the caldera to the spring.

Use the two real rock-climb faces, not a hole in the forest. The copse
along the western hairpin is dotted with birches at the edge of the trail.
"""
from PIL import Image, ImageDraw
import numpy as np
from .tiles import sprite, surface, speckle
from .groves import SPECIES
from .boulevard import color_codes
from .volcanic_rim import plants
from .outcrops import EARTH, strata, clusters


def forest(p,im,mask,*,patches=False):
    patch=Image.new("RGBA",im.size)
    draw=ImageDraw.Draw(patch)
    for j,i in np.argwhere(mask):
        x,y=int(i),int(j)
        n=speckle(x,y,22)
        patch.paste(surface("pine" if n%4 else "fern",n%8),(x*16,y*16))
        if n%3==0:
            u,v=x*16+n%14,y*16+n//24%15
            draw.line((u,v,u-2,v-3,u+1,v-1,u+3,v-4),fill="#7dba61")
    if patches:
        patch=Image.new("RGBA",im.size)
    # A canopy can overhang a wall. It cannot obscure the path underneath
    # it, any of the exit pairs or the silhouette of a climber.
    clips=mask.repeat(16,0).repeat(16,1)
    tall=p.fixed&~p.step&~p.wet
    for y in range(0,p.h):
        x=0
        row=mask[y] if y%2 else mask[y]&~mask[y+1]
        while x<p.w:
            if not row[x]:
                x+=1
                continue
            start=x
            while x<p.w and row[x]:x+=1
            if start+1==x:continue
            for i in range(start,x-1,2):
                s=speckle(i,y,p.salt)
                k=speckle((i+y//5)//9,y//7,55)
                first=("beech","linden","cedar","alder","beech","cedar")[k%6]
                name=first if s%4 else ("linden","alder","beech")[s//5%3]
                tree=sprite(SPECIES[name])
                u=i*16+(s%7-3 if start<i<x-2 else 0)
                v=(y+1)*16-48-s//19%8
                if y>=2 and not tall[max(0,y-2):y+1,i:i+2].all():
                    tree=tree.resize((30,31),Image.Resampling.NEAREST)
                    u=i*16;v=(y+1)*16-31
                if y>=3 and tall[y-3:y+1,i:i+2].all():
                    clips[max(0,v):y*16,i*16:i*16+32]=True
                if patches:
                    d=ImageDraw.Draw(patch)
                    d.ellipse((u+2,v+36,u+30,v+47),fill=(67,93,46,156))
                patch.alpha_composite(tree,(u,v))
    patch.putalpha(Image.fromarray(np.where(clips,np.asarray(patch)[:,:,3],0).astype(np.uint8)))
    im.alpha_composite(patch)


def crater(p,im):
    raw=Image.new("RGBA",im.size)
    f,x,y=p.art["scene"]
    raw.alpha_composite(sprite(f),(x,y))
    rgb=color_codes(raw)
    forest_ink=np.isin(rgb,[0x3e572e,0x73ac39,0x393918,0x413931,0x676658,0x398b31,0x5dd02e])
    density=forest_ink.reshape(p.h,16,p.w,16).mean((1,3))
    yy,xx=np.indices((p.h,p.w))
    distant=(xx<2)|(xx>=62)|(yy<2)|(yy>=57)|((yy<4)&(xx>=56))
    # An overhanging crown and its trunk can occupy separate cells.
    # Replant the full footprint, all the way to the edge of the map.
    canopies=(density>.28)|distant|((yy>=46)&(xx!=32))
    forest(p,im,canopies&p.fixed&~p.wet&~p.step)
    # Flanks under the old white hatching are blocked ledges, not flowers.
    caps=np.isin(rgb,[0x73cda4,0x91e7b8,0xe8f7f5]).reshape(p.h,16,p.w,16).mean((1,3))
    for j,i in np.argwhere((caps>.28)&p.fixed&~canopies&~p.step&~p.wet):
        x,y=int(i),int(j)
        n=speckle(x,y,24)
        patch=surface("moss",n%8).convert("RGBA")
        pen=ImageDraw.Draw(patch)
        pen.line((0,15,15,15),fill="#694950",width=2)
        for u in range(0,16,3):
            v=7+speckle(u,n%21)%6
            pen.line((u,13,u,v,u+1,v-1),fill="#3e8047",width=2)
            pen.point((u+1,v-1),fill="#dce977")
        im.paste(patch,(x*16,y*16))
    plants(p,im,"fern","green")
    # Lichen on the high shore. Leave both rock climbs visible.
    d=ImageDraw.Draw(im)
    for j,i in np.argwhere(p.dry&~p.step):
        x,y=int(i),int(j)
        if y>=45:
            if p.road[y,x]=="":im.paste(surface("fern",x%6),(x*16,y*16))
            continue
        n=speckle(x,y,p.salt)
        if 31<=y<=33 and 29<=x<=30:continue
        if x in (29,30) and 34<=y<=36:
            im.paste(surface("dirt",n%8),(x*16,y*16))
            continue
        if (x,y)==(31,16):continue
        im.paste(surface("marl",n%8),(16*x,16*y))
        if n%6<=1:
            u,v=16*x+n%12+1,16*y+n//5%12+1
            d.line((u,v+1,u+4,v+1),fill="#987358")
            d.line((u,v,u+3,v),fill="#f1be91")
            if not p.road[y,x]:
                d.line((u+5,v,u+4,v-3,u+6,v-1,u+8,v-3),fill="#688247",width=2)
                d.point((u+5,v-3),fill="#cfdd6a")
    # Timber over the last two dry cells. The adjacent surf tile stays
    # open. Landing posts are on the cliff, never in the water.
    for y in (31,32):
        for x in (31,32):
            if not p.wet[y,x]:continue
            u=x*16;v=y*16
            d.rectangle((u,v,u+15,v+15),fill="#75c7d3" if y==32 else "#5eb1d6")
            d.line((u+4,v+9,u+9,v+9,u+11,v+7),fill="#b4f2f9")
    for y in (31,32,33):
        for x in (29,30):
            if p.dry[y,x]:im.paste(surface("plank",y%4),(x*16,y*16))
    for x in (464,494):
        d.line((x,496,x,543),fill="#764e3c",width=2)
        for y in (497,535):
            d.rectangle((x-2,y-5,x+2,y+4),fill="#a06946",outline="#604241")
            d.ellipse((x-2,y-6,x+2,y-3),fill="#ffe5a0",outline="#604241")


def pass_ridge(p,im):
    # The raised wood between the branches is a backdrop. Replace the
    # nested rectangular bands with two staggered spurs and a wooded saddle.
    yy,xx=np.indices((p.h,p.w))
    cap=(xx>=10)&(xx<44)&(yy>=10)&(yy<38)
    assert (p.fixed[cap]&~p.step[cap]).all()
    buf=Image.new("L",(p.w,p.h))
    d=ImageDraw.Draw(buf)
    for ring in [
        [(11,18),(14,18),(17,13),(27,13),(28,16),(34,16),(36,14),(39,14),(41,18),(41,26),
         (37,27),(36,33),(32,33),(31,35),(24,35),(23,33),(19,33),(17,30),(12,30),(12,24)],
        [(14,17),(17,17),(18,15),(24,15),(26,19),(36,19),(37,22),(37,25),(34,26),
         (33,30),(29,30),(28,32),(25,32),(24,30),(20,30),(16,27),(14,26)]]:
        d.polygon(ring,fill=1)
        ridge=np.asarray(buf,dtype=bool)
        y,x=np.nonzero(ridge.repeat(16,0).repeat(16,1))
        tone,h=strata(ridge,x,y,0,0,EARTH)
        out=np.asarray(im).copy()
        out[y,x,:3]=tone
        out[y,x,3]=255
        im.paste(Image.fromarray(out))
        inner=np.zeros_like(out[:,:,3],bool)
        inner[y,x]=h>22
        clusters(im,inner,EARTH,37)
        if ring[0]==(11,18):
            forest(p,im,cap&~ridge)
        d.rectangle((0,0,p.w-1,p.h-1),fill=0)
    # Scattered trees stick out from the asymmetric shoulders, rather
    # than forming a rectangle in the middle of the rise.
    add=ridge&((((xx-21)**2+(yy-15)**2)<16)|(((xx-37)**2+(yy-22)**2)<23)
               |(((xx-16)**2+(yy-27)**2)<18)|(((xx-26)**2+(yy-31)**2)<12))
    forest(p,im,add,patches=True)
    # A line of natural markers alongside the approach.
    from .borders import daisies
    for x,y in ((6,38),(6,39),(6,42),(11,45),(13,45),(16,48),(17,48),(20,44),(23,44),(25,41)):
        if p.fixed[y,x]:daisies(ImageDraw.Draw(im),x*16+9,y*16+11,x%3)
