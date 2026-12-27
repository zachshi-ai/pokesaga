"""Inside the old crater rims. Terrain profiles use movement coordinates,
not the rectangular bounding boxes of the perspective effects."""
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage

from .tiles import sprite,speckle,surface
from .boulevard import color_codes


def pool(p,pic,box,seed):
    l,t,r,b=box
    assert p.fixed[t//16:b//16+1,l//16:r//16+1].all(),(p.id,box)
    h,w=b-t+1,r-l+1
    y,x=np.indices((h,w),np.float32)
    u,v=x+seed,y+seed*3
    vein=np.sin(u*.22+v*.11)+np.cos(v*.32-u*.1)+.4*np.cos(v*.7+u*.2)
    island=np.sin(u*.14+np.cos(v*.1))+np.cos(v*.19+np.sin(u*.15))+.65*np.sin((v-u)*.33)
    depth=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    depth+=1.1*vein
    corners=np.minimum(x,w-1-x)+np.minimum(y,h-1-y)
    depth=np.minimum(depth,corners-6)
    swatch=np.uint8([[54,42,57],[88,53,51],[141,60,47],[194,64,38],
                    [222,86,38],[240,125,43],[255,162,53],[255,213,77]])
    # Ribbons of molten material between rafts of darker cooled crust.
    slot=np.digitize(island+.24*vein,[-2.1,-1.5,-.9,-.2,.6,1.3,1.44])+1
    slot=np.clip(slot,1,7)
    slot[island>1.66]=4
    slot[island>1.78]=3
    slot[depth<5]=3
    slot[depth<3]=2
    slot[depth<1]=1
    slot[depth<0]=0
    slot[(depth>2)&(depth<3)&(vein>.5)]=6
    rgb=swatch[slot]
    z=Image.fromarray(rgb).convert("RGBA")
    d=ImageDraw.Draw(z)
    for i in range(2,w-1,4):
        j=speckle(i,seed)%5
        d.line((i,1+j,i+2,j),fill="#79413d")
        d.line((i,h-1-j,i+2,h-2-j),fill="#9c4e39")
    for i in range(12,w-9,9):
        j=10+speckle(i,seed,11)%(h-21)
        d.arc((i-3,j,i+3,j+4),180,355,fill="#ffce5e")
        d.line((i-2,j+5,i+2,j+5),fill="#8c3d36")
        if i%3==0:d.point((i-2,j-2),fill="#fff89a")
    pic.paste(z,(l,t))


def plume(pic):
    # A low, narrow vent widens towards the top. Keep it off the cave
    # entrance and off the walk behind the south lip.
    smoke=Image.new("RGBA",pic.size)
    d=ImageDraw.Draw(smoke)
    # Draw the distant curls first. The overlapping shaded edges of the
    # nearer curls should not turn into a stack of concentric bands.
    for j,(u,v,r) in enumerate(((365,21,21),(347,38,19),(374,51,14),(349,58,22),(334,77,15),
                                 (352,80,13),(341,95,11),(329,97,9),(331,111,12),(323,122,7),
                                 (329,127,5),(326,135,4))):
        alpha=min(215,48+21*j)
        drift=(190,147,105,alpha) if v>110 else (139,137,143,alpha)
        lit=(253,231,187,alpha) if v>110 else (215,209,191,alpha)
        d.ellipse((u-r,v-r,u+r,v+r),fill=drift)
        d.ellipse((u-r,v-r,u+r-2,v+r//2),fill=lit)
        if r>5:
            d.arc((u-r+3,v-r+2,u+r-2,v+r-2),169,261,fill=(255,249,222,alpha),width=2)
            d.arc((u-r+4,v-r+4,u+r-5,v+r-3),9,103,fill=(193,181,168,alpha),width=3)
    pic.alpha_composite(smoke)


def plants(p,pic,base,kind):
    # Retain recognizable tall grass blades but break up the rectangular
    # pattern with small contiguous changes of shade and density.
    if p.id=="sinnoh_230":
        raw=Image.new("RGBA",pic.size)
        n,x,y=p.art["scene"]
        raw.alpha_composite(sprite(n),(x,y))
        raw.alpha_composite(pic)
        codes=color_codes(raw)
        nearby=ndimage.binary_dilation(p.encounters,iterations=2).repeat(16,0).repeat(16,1)
        bits=np.asarray(pic).copy()
        for c,tone in [(0x5dd02e,[98,157,83]),(0x398b31,[67,134,85]),(0x3a9744,[82,139,69])]:
            bits[nearby&(codes==c)]=[*tone,255]
        pic.paste(Image.fromarray(bits))
    tuft=sprite("res://assets/galar/habitats/"+kind+".png")
    clear=tuft.copy()
    clear.putalpha(tuft.getchannel("A").point(lambda v:int(v*.66)))
    for j,i in np.argwhere(p.encounters&p.dry):
        x,y=int(i),int(j)
        r=speckle(x,y,p.salt)
        tile=surface(base,r%8).convert("RGBA")
        sunlight=np.sin((x+.2*y)*1.17)+np.cos(y*.96+x*.48)
        blades=clear if sunlight<.14 or r%7==0 else tuft
        if r%3:blades=blades.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        tile.alpha_composite(blades,(r%5-2, (r//11)%4 - 1))
        if sunlight>1:
            for u,v in ((4,5),(11,13),(9,8)):
                tile.putpixel((u+r%3,v-r%3),(168,207,92,255))
        if r%4<2:
            d=ImageDraw.Draw(tile)
            u=2+r%11
            d.line((u,10,u+3,6),fill="#78b86b")
            d.point((u+3,6),fill="#cfe27a")
        pic.paste(tile,(16*x,16*y))


def crater(p,pic):
    # Two open vents, separated from the switchbacks and the stairs.
    pool(p,pic,(136,194,231,303),8)
    pool(p,pic,(296,109,359,159),14)
    plume(pic)
    plants(p,pic,"shadow","shade")
    # The lower loop used to read as a dark seam in the cliff itself.
    pen=ImageDraw.Draw(pic)
    for y in range(11,21):
        for x in ([6,16] if y!=20 else range(6,17)):
            if p.fixed[y,x] or p.step[y,x]:continue
            pic.paste(surface("ash",speckle(x,y,32)%8),(x*16,y*16))
            for j in (5,9):
                a=x*16+(x*j+y*3)%12
                pen.line((a,y*16+j,a+2,y*16+j-1),fill="#987557")


def hills(p,pic):
    # Recolour only the surface of the upper terrace. Give inaccessible
    # shoulders their own broken stone edge above the main road.
    rgb=color_codes(pic)
    where=(rgb==0x63a477)|(rgb==0x7bac87)|(rgb==0x4a9c66)
    y,x=np.nonzero(where)
    a=np.asarray(pic).copy()
    z=np.sin(x/20)+np.cos(y/18+x/12)
    shades=np.uint8([[83,148,104],[91,155,107],[94,161,109],[103,163,111]])
    a[where,:3]=shades[np.digitize(z,[-1,0,1])]
    pic.paste(Image.fromarray(a))
    # Low, irregular rock shelves, placed only where the cell is already
    # impassable. No hedges across the lower jumps or their destinations.
    shoulder=p.fixed&~p.step&(p.land=="bank")
    for x,y in p.fences:shoulder[y,x]=False
    for x,y in p.reserved:
        if 0<=x<p.w and 0<=y<p.h:shoulder[y,x]=False
    border=shoulder&ndimage.binary_dilation(p.dry&(p.land!="bank"))
    ledges=Image.new("RGBA",pic.size)
    mark=ImageDraw.Draw(ledges)
    for j,i in np.argwhere(border):
        x,y=int(i),int(j)
        if 10<=x<=25 and 14<=y<=19 or 12<=x<=19 and 25<=y<=28:continue
        if 5<=x<=16 and y in (22,25):continue
        for dx,dy in [(0,1),(1,0),(0,-1),(-1,0)]:
            xx,yy=x+dx,y+dy
            if not(0<=xx<p.w and 0<=yy<p.h) or p.land[yy,xx]=="bank" or not p.dry[yy,xx]:continue
            # Clover and a stepped shaded lip at the grass boundary.
            u=16*x+15*int(dx>0)
            v=16*y+15*int(dy>0)
            for t in range(16):
                seed=speckle(u+t//3,v+t//3,19)
                a,b=u+abs(dy)*t,v+abs(dx)*t
                depth=(7 if dy>0 else 4)+seed%3
                for z in range(depth):
                    ink=("#486f55" if z==0 else "#638755" if z<depth-3 else
                         "#417d50" if z<depth-2 else "#94bf68" if z==depth-1 else "#77b25d")
                    mark.point((a-dx*z,b-dy*z),fill=ink)
                if t%4==0:
                    leaf=(a-dx*depth,b-dy*depth)
                    mark.line((leaf[0]-1,leaf[1],leaf[0],leaf[1]-2), fill="#9fcb71")
    # The jumping ledges, cut stone, existing trees and rocks keep their
    # original silhouette. Only touch the previously flat bank colours.
    valid=ndimage.binary_dilation(where,iterations=1)
    ledges.putalpha(Image.fromarray(np.where(valid,np.asarray(ledges)[:,:,3],0).astype(np.uint8)))
    pic.alpha_composite(ledges)
    from .sidewalks import round_tree
    from .borders import daisies
    pen=ImageDraw.Draw(pic)
    for x,y in ((4,3),(6,6),(9,6),(2,21),(4,23),(6,28),(9,31),(13,31),
                (26,8),(29,13),(30,15),(22,26),(28,25),(18,25),(29,28)):
        if not p.fixed[y-1:y+1,x:x+2].all():continue
        u=x*16+13;v=y*16+9
        round_tree(pen,u,v,"beech" if x%3 else "juniper",1)
        daisies(pen,u+9,v+1,3)
    for j,i in np.argwhere(p.fixed&ndimage.binary_dilation(p.dry)):
        x,y=int(i),int(j)
        if y<3 or (x,y) in p.reserved or (x,y) in p.fences:continue
        if 10<=x<=25 and 14<=y<=19 or 12<=x<=19 and y>=25:continue
        for k in range(3):
            q=speckle(x,y,k)
            u,v=x*16+2+q%12,y*16+5+(q//11)%9
            if not where[v,u]:continue
            pen.line((u-1,v-1,u,v+1,u+2,v-3), fill="#358164",width=2)
            pen.point((u+1,v-2),fill="#aae47f")
