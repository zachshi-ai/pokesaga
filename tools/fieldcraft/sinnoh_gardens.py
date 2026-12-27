"""Local planting and building approaches in the northern region."""
from PIL import Image,ImageDraw
import numpy as np

from .tiles import speckle,surface,sprite
from .groves import floret
from .boulevard import color_codes


def palms(p,pic):
    # Breakwater above and below the ferry yard. The old palms were a
    # rectangular pattern baked into the scene, including their shadows.
    assert p.fixed[:10,:16].all() and p.fixed[30:,6:21].all()
    from .bungalows import uri
    pen=ImageDraw.Draw(pic)
    for y in range(10):
        right=21 if y<6 else 16
        for x in range(right):
            if not p.fixed[y,x]:continue
            pic.paste(surface("fern",speckle(x,y,1)%7),(x*16,y*16))
    for j in range(30,32):
        for i in range(6,32):
            if p.fixed[j,i]:pic.paste(surface("fern",speckle(i,j,4)%7),(i*16,j*16))
    # East of the gate the grove slopes down two cells to the berry plot.
    for j in range(13):
        for i in range(26 if j<10 else 28,33):
            if p.fixed[j,i]:
                pic.paste(surface("fern",speckle(i,j,20)%7),(i*16,j*16))
    for j in (24,54,84,116,147,175):
        for i in range(432+(j%3)*9 if j<154 else 473,526,32):
            n=speckle(i,j,2)
            leaf=sprite(uri("grove_linden") if n%3==2 else
                        "res://assets/street_layers/furnishings/"+("breeze","nut")[n%2]+"/palm.png")
            pic.alpha_composite(leaf,(i-leaf.width//2,j-n%6-leaf.height))
    # Stone base above the water is immediately behind the riprap.
    for i in range(0,255,12):
        pen.rectangle((i,151,min(i+11,255),159),fill="#5c6364",outline="#37435b")
        pen.line((i+1,152,min(i+9,255),152),fill="#abac87",width=2)
        pen.line((i+2,155,min(i+10,255),155),fill="#8a8e74")
    for j in (29,63,92,123,148):
        left=-8+speckle(j,13,p.salt)%17
        while left<(299 if j<72 else 241):
            n=speckle(left,j,70)
            if j==148 and left<132:
                left+=23
                continue
            if j==123 and left<132 and n%3==1:
                left+=21
                continue
            if n%5<2:
                leaf=sprite(uri(("grove_beech","grove_alder")[n%2]))
            else:
                leaf=sprite("res://assets/street_layers/furnishings/"+
                            ("nut","new","wind","breeze")[n%4]+"/palm.png")
            u=left+2;v=j-n%7
            pic.alpha_composite(leaf,(int(u-leaf.width//2),int(v-leaf.height)))
            left+=26+n%13
    # Low salal on the far quay, below the public paving.
    for i in range(105,511,13):
        for y in (491,508):
            k=speckle(i,y,33)
            x=i+k%5
            pen.ellipse((x-10,y-8,x+10,y+5),fill="#365861",outline="#426758")
            for j in (-5,1,6):
                v=y-speckle(j,i,9)%4
                pen.ellipse((x+j-5,v-6,x+j+4,v+1),fill="#5b945c",outline="#3c7751")
                pen.line((x+j-3,v-5,x+j+1,v-5),fill="#a3c669")
                if k%4==1:pen.point((x+j,v-1),fill="#ffe79c")


def foundry(p,pic):
    """A recessed loading apron below the three door triggers, a short
    drain to the east and wheel tracks fading into the approach road."""
    pen=ImageDraw.Draw(pic)
    for y in range(11,14):
        for x in range(2,19):
            if y==11 and x not in (8,9,10):continue
            pic.paste(surface("quay" if y<13 else "pavers",speckle(x,y,24)%8),(x*16,y*16))
    for i in range(8,14):
        if not p.encounters[14,i]:pic.paste(surface("moss",speckle(i,14,9)%7),(i*16,224))
    for x in range(2,17):
        if 8<=x<=10:continue
        pic.paste(surface("quay",speckle(x,11,24)%8),(x*16,176))
    # Never build a raised flowerbed or rail across a loading bay.
    for x in (35,93,184,236):
        for offset in (-1,1):
            u=x+offset
            pen.line((u,178,u,199),fill="#77858b")
            pen.line((u,201,u,205),fill="#75838b")
        pen.line((x-5,203,x+5,203),fill="#ffedba",width=2)
    for x in (123,177):
        pen.rectangle((x,175,x+3,197),fill="#524859")
        for y in range(177,197,5):
            pen.line((x,y+3,x+3,y),fill="#f8c463",width=2)
    for y in (182,188):
        pen.line((147,y+3,152,y,157,y+3),fill="#4d5267",width=2)
        pen.line((147,y+1,152,y-2,157,y+1),fill="#fff2ce",width=2)
    pen.rectangle((36,172,120,176),fill="#646277",outline="#434457")
    pen.rectangle((180,172,269,176),fill="#646277",outline="#434457")
    for x in range(38,268,6):
        if 119<x<185:continue
        pen.line((x,173,x,175),fill="#a7a39e",width=2)
    for y in range(12,14):
        for x in range(19,26):
            if not p.dry[y,x]:continue
            pic.paste(surface("dirt",speckle(x,y,34)%8),(x*16,y*16))
    from .threshold_paving import worn
    worn(pic,18,12,2,2,"pavers","dirt",19)
    for y in (199,213):
        for x in range(313,408,4):
            if speckle(x,y,19)%4:
                pen.line((x,y,x+1,y),fill="#af905f")
    # Gravel loading space beside the furnace. Keep the small item spur
    # along the east wall and the entire approach walkable.
    for x in range(17,26):
        for y in range(8,12):
            if p.dry[y,x]:
                pic.paste(surface("moss",speckle(x,y,41)%8),(x*16,y*16))
    for x,y in ((18,9),(19,8),(22,9),(23,8),(24,10),(25,8)):
        if p.dry[y,x] and (x,y) not in p.reserved:pic.alpha_composite(floret(2,4),(16*x,16*y))
    for y in (206,215):
        for x in range(224,304,8):
            pen.line((x,y,x+5,y),fill="#9fa298")
    for x in range(267,289,5):
        pen.line((x,207,x+2,214),fill="#faf0be",width=2)


def honey_meadow(p,pic):
    """Keep the farmer's swept beds and the two separate trails. Vary
    flower maturity and leave channels of lawn between colour drifts."""
    uri,l,t=p.art["scene"]
    base=Image.new("RGBA",pic.size)
    base.alpha_composite(sprite(uri),(l,t))
    base.alpha_composite(pic)
    codes=color_codes(base)
    # A blue petal shares the colour of a pond in the source palette.
    flower=np.isin(codes,[0xd57362,0x9477c2,0xd8ae41,0x5998d2])
    petals=flower.reshape(p.h,16,p.w,16).sum((1,3))
    ground=np.isin(codes,[0xd57362,0x9477c2,0xd8ae41,0x5998d2,0xe7b2bc,0xb4acde,
         0x8bc0ea,0xdebc74,0x18a46a,0x41b483,0x73c5a4,0xa4d5c5,0x57bdae,
         0x73cda4,0xdab069,0xffffff,0xe5c784,0x4fa574,0xb0e39a])
    safe=ground.reshape(p.h,16,p.w,16).sum((1,3))
    for y,x in np.argwhere((petals>25)&(safe>=246)):
        x,y=int(x),int(y)
        q=speckle(x,y,9)
        a=np.sin(x/4+y/6)+np.cos(y/2-x/5)+np.sin(x/3-y/2)*.35
        if a<-.3 and q%4:continue
        if a<.9 and q%7<3:continue
        u,v=16*x,16*y
        patch=codes[v:v+16,u:u+16]
        tone=max(range(4),key=lambda k:np.sum(patch==(0xd57362,0x9477c2,0xd8ae41,0x5998d2)[k]))
        if q%14==0:tone=3
        stage=(4,0,1,3,4,2,5,3)[q%8] if a>.8 else (0,1,3,0,1,2,0)[q%7]
        pic.paste(surface("lawn",q%7),(u,v))
        pic.alpha_composite(floret(tone,stage),(u,v))
