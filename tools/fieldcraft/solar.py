"""Sunyshore's coastal terraces, photovoltaic viaduct and the three subways."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .tiles import sprite,surface,speckle
from .bungalows import EDGE,IVORY,POST,SILL,GOLD,ROOFS
from .passes import suspended
from .boulevard import color_codes,texture
from .hillsides import staircase
from .marina import embankment,riprap
from .porches import stones

# Coordinates are taken at the walking level. The two square arms at a
# T share a single surface. There is no kerb through the middle of a joint.
PANELS=((16,14,44,15),(43,11,44,35),(37,14,38,21),
        (27,35,49,36),(27,35,28,40),(11,39,28,40),(11,40,12,42),
        (19,39,20,56),(39,36,40,56),(19,55,45,56))
OPENINGS=((21,24,14,15,False),(23,24,39,40,False),(19,20,49,52,True))
STAIRS=((11,43),(37,22),(51,37))
# Pairs of blocked cells. Original perspective rocks drifted into the
# navigable water by up to a cell on the eastern side of the bay.
REEFS=((16,0),(18,0),(30,0),(11,1),(18,2),(30,2),(30,4),(32,4),(30,6),
       (36,6),(26,8),(28,8),(32,8),(34,8),(36,8),(1,9),(32,10),
       (54,16),(56,18),(58,18),(60,20),(58,22),(56,24),(58,26),
       (34,31),(35,40),(33,42),(25,57),(43,43),(34,47),(19,59),(27,59),(31,59),
       (35,59),(37,59),(39,59),(17,61),(29,61),(33,61),(23,62))
DEEP="#324357"
RAIL="#5b7181"
STEEL="#8eabb1"
GREEN="#397871"


def underpass(p):
    suspended(p,OPENINGS)
    levels=p.art["overpass"]
    # In the oblique view the far parapet covers 28 px of the approach.
    # Extend the underlay *and* its reveal rectangle, not the physics deck.
    ox,oy,w,h=levels["deck"]
    ox-=16;oy-=16;w+=32;h+=32
    levels["deck"]=[ox,oy,w,h]
    levels["aprons"]=[]
    under=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(under)
    for l,r,t,b,across in OPENINGS:
        if not across:
            for col in range(l,r+1):
                assert p.dry[t-2,col]
                p.data["physics"]["elevation"][t-2][col]=2
        left,top,right,bottom=(16,4,16,4) if across else (4,28,4,4)
        levels["aprons"].append([left,top,right,bottom])
        for j in range(t-(0 if across else 2),b+(1 if across else 2)):
            for i in range(l-int(across),r+1+int(across)):
                under.paste(surface("promenade",speckle(i,j,p.salt)%8),(i*16-ox,j*16-oy))
        x,y,end,bot=l*16-ox,t*16-oy,(r+1)*16-ox-1,(b+1)*16-oy-1
        if across:
            x-=left;end+=right
        else:
            y-=top;bot+=bottom
        def pt(i,j):return (i,j) if across else (j,i)
        if not across:x,y,end,bot=y,x,bot,end
        for v in (y,bot):
            d.rectangle([pt(x,v-4),pt(end,v+4)],fill=RAIL,outline=DEEP)
            for a,k in ((-2,STEEL),(1,DEEP),(2,STEEL)):
                d.line([pt(x+1,v+a),pt(end-1,v+a)],fill=k)
            for a in (x+3,end-3):
                d.rectangle([pt(a-3,v-3),pt(a+3,v+3)],fill=SILL,outline=DEEP)
                d.rectangle([pt(a-1,v-2),pt(a+1,v)],fill=IVORY)
    p.gallery_floor=under


def deck(pic):
    """Cut one continuous network out of nested walks. The old blue border
    sits 12 px up the screen, so the rear and front edges differ in depth."""
    masks=[]
    for width,up in ((16,12),(13,11),(9,9),(5,7),(2,5),(0,4)):
        m=Image.new("L",pic.size)
        d=ImageDraw.Draw(m)
        for l,t,r,b in PANELS:
            d.rectangle((l*16-width,t*16-width-up,(r+1)*16+width-1,(b+1)*16+width-up-1),fill=255)
        masks.append(np.asarray(m)>0)
    shell=np.zeros_like(masks[0],dtype=np.uint8)
    for i,m in enumerate(masks):shell[m]=i+1
    codes=np.asarray(pic).copy()
    y,x=np.indices(shell.shape)
    def rgb(c):return tuple(bytes.fromhex(c[1:]))+(255,)
    for i,color in enumerate((DEEP,RAIL,STEEL,DEEP,GREEN,"#437995"),1):
        codes[shell==i]=rgb(color)
    # A narrow cream band on either side and a recessed channel of blue
    # glass. The alternating celadon pattern is a reflection in the glass.
    access=shell==6
    for test,c in (((x+2*y)%99<23,"#508eaa"),((x+2*y)%99<3,"#68a5b8"),
                   ((x%8==1)|((y+4)%8==1),"#598fa5"),
                   ((x%16==0)|((y+4)%16==0),"#365878")):
        codes[access&test]=rgb(c)
    for i,c in ((3,"#c9dbd5"),(4,"#5f8888"),(5,"#d6be84")):
        edge=masks[i-1]&~ndimage.binary_erosion(masks[i-1])
        codes[edge]=rgb(c)
    # Cover the old rail pixels at the six landings. Nothing on the
    # stair nose or apartment terrace is flagged as a through passage.
    pic.paste(Image.fromarray(codes))
    d=ImageDraw.Draw(pic)
    for x,y,west_east in ((16,14,True),(50,35,True),(46,55,True),(43,11,False),
                          (37,22,False),(11,43,False)):
        u=x*16
        v=y*16-4
        if west_east:
            d.rectangle((u-16,v-23,u+15,v+35),fill=RAIL,outline=DEEP)
            d.rectangle((u-16,v-1,u+15,v+32),fill="#b6ada0",outline=DEEP)
            for j in range(u-14,u+13,6):
                d.line((j,v+1,j,v+30),fill=SILL)
                d.line((j+1,v+1,j+1,v+30),fill=IVORY)
            for j in (v-18,v+33):
                d.rectangle((u-13,j-2,u+12,j+2),fill=STEEL,outline=DEEP)
        else:
            d.rectangle((u-15,v-19,u+46,v+9),fill=RAIL,outline=DEEP)
            d.rectangle((u-1,v-19,u+32,v+9),fill="#b6ada0",outline=DEEP)
            for j in range(v-17,v+9,6):
                d.line((u+1,j,u+30,j),fill=SILL)
                d.line((u+1,j+1,u+30,j+1),fill=IVORY)
            for j in (u-10,u+41):
                d.rectangle((j-2,v-17,j+2,v+6),fill=STEEL,outline=DEEP)
    # Use the shoulders of the bridge and never a free pavement cell.
    for j,i in zip(*np.nonzero((shell==3)&((y+15)%32==0)&(x%32==7))):
        d.point((int(i),int(j)),fill=IVORY)
    for x,y,along in ((306,205,1),(408,205,1),(536,205,1),(704,585,1),
                      (350,649,1),(482,862,1),(550,862,1),(718,862,1),
                      (729,298,0),(729,410,0),(663,735,0),(298,728,0)):
        # Small navigation lamps outside the glass.
        if not along:y+=3
        d.rectangle((x-3,y-4,x+3,y+5),fill=STEEL,outline=DEEP)
        d.rectangle((x-3,y-9,x+3,y-2),fill=GOLD,outline=DEEP)
        d.line((x-1,y-7,x-1,y-4),fill=IVORY,width=2)
        d.line((x-2,y-10,x+2,y-10),fill=DEEP)


def sunshade(d,u,v,shade):
    d.ellipse((u-11,v-4,u+10,v+2),fill="#938475")
    d.rectangle((u-1,v-19,u+2,v),fill=SILL,outline=POST)
    d.ellipse((u-15,v-27,u+15,v-8),fill=shade,outline=EDGE)
    for x in (u-10,u+10):
        d.polygon([(u,v-24),(x-4,v-12),(x,v-11),(x+3,v-12)],fill=IVORY)
    d.ellipse((u-2,v-28,u+2,v-24),fill=GOLD,outline=POST)


def dais(d,x,y):
    for i in range(3):
        a=x+3*i
        b=y-i
        d.line((a,b,a+2,b-3),fill="#bd8335")
        d.line((a+1,b-1,a+2,b),fill=IVORY)
    d.line((x+2,y+1,x+8,y-1),fill="#efa866")


def shelf(p,pic):
    # Source art contains composite stairs, lifebuoys and exposed cliffs.
    # Repaint the sampled ground, preserving the cliff rim and climb cells.
    scene=p.art["scene"][0]
    rgb=color_codes(sprite(scene))
    def matches(colors):
        return np.isin(rgb,[int(c,16)for c in colors.split()])
    fill=matches("958b67 8b605d 676658 bdbda4 cdceb4 b1ae8f c0c2a6 73cda4 a4c3c9 43a982")
    # Four of these palette entries are also highlights in the rocks.
    # Select continuous land surfaces only, then restore the narrow joints.
    mask,_=ndimage.label(fill)
    fill&=np.bincount(mask.ravel())[mask]>1100
    near=ndimage.binary_dilation(fill,iterations=2)
    fill|=near&matches("bc948b 958b67 8b605d acaca4 bdbda4 cdceb4 b1ae8f c0c2a6 e2e0cd")
    sand=matches("fff6ee faf7d2 eeeed5")
    out=np.zeros((pic.height,pic.width,4),dtype=np.uint8)
    # The seafront path changes into sand at the surf landing.
    painting=np.asarray(pic)
    paint=fill & (painting[:,:,3]>0)
    out[paint]=painting[paint]
    for terrain,area in (("sand",sand),("lawn",fill&~paint)):
        out[area,:3]=texture(terrain,pic.width,pic.height,p.salt)[area]
        out[area,3]=255
    # Recolour the decorative sea behind the unwalkable parts of the piers.
    sea=matches("3e73b7 4a7bde 62acee 478cd6")
    opening=np.zeros_like(p.dry)
    opening[0:10,20:30]=True
    dry=np.repeat(np.repeat(opening&p.dry,16,0),16,1)
    strand=dry&(sea|sand|matches('9cd5ff b0d2f0 e2e0cd 43a982')|ndimage.binary_dilation(sand,iterations=3))
    out[strand,:3]=texture("sand",pic.width,pic.height,p.salt)[strand]
    out[strand,3]=255
    sea&=~strand
    out[sea,:3]=texture("sea",pic.width,pic.height,32)[sea]
    out[sea,3]=255
    result=Image.fromarray(out)
    return result


def town(p):
    underpass(p)
    p.lane(2,(0,54),(10,54),(12,51),(12,39),(27,39),(27,35),(52,35))
    p.lane(2,(19,39),(19,55),(54,55))
    p.lane(2,(39,55),(39,35))
    p.lane(2,(43,35),(43,10),(51,10),(51,8))
    p.lane(2,(13,14),(43,14))
    p.lane(2,(37,14),(37,27),(22,27),(22,0))
    p.lane(2,(21,27),(18,27),(18,34))
    p.lane(2,(13,33),(13,34),(23,34),(23,39))
    p.lane(2,(23,38),(23,50),(28,50))
    p.lane(2,(52,35),(52,42),(58,42),(58,40))
    p.lane(2,(55,36),(58,36))
    p.lane(2,(12,51),(24,50))
    p.lane(2,(43,8),(43,10))
    p.square("promenade",(16,27,19,28),(17,26,18,28),(15,27,22,28),(17,29,19,33),
             (11,39,12,51),(23,34,24,51),(19,49,20,52),(22,12,23,26),
             (10,50,22,51),(27,49,28,50),(54,54,54,55),(0,54,10,55))
    for l,t,r,b in PANELS:p.square("promenade",(l,t,r,b))
    p.doors((51,7),(13,32),(43,7),(21,32),(56,35),(28,48),(13,11),mat="slate")
    p.bed("mix",(10,14,11,15),(44,9,46,9),(52,9,53,9),(24,24,25,26),
        (27,25,30,25),(12,50,12,51),(46,57,47,58),(14,53,16,54))
    p.bed("iris",(10,48,11,49),(27,51,29,52),(46,11,50,11),(54,57,54,57))
    p.boundary()
    p.substrate=shelf
    embankment(p,[(x,y,x+1,y+1)for x,y in REEFS]+[(48,22,53,27),(41,30,41,31),(58,28,59,28)])
    def detail(im):
        d=ImageDraw.Draw(im)
        for x,y in REEFS:riprap(d,x*16+16,y*16+14)
        for x,y,a,b in ((41,30,14,26),(58,28,28,14)):
            u=x*16+1
            v=y*16
            d.ellipse((u,v,u+a,v+b),fill=RAIL,outline=DEEP)
            d.ellipse((u+3,v+1,u+a-3,v+b-4),fill="#999a88")
            d.line((u+4,v+5,u+8,v+3),fill=IVORY)
        deck(im)
        for x,y in STAIRS:
            staircase(d,x*16-9,y*16,(x+2)*16+8,(y+5)*16-1)
        for u,v in ((369,93),(416,61),(352,121),(447,87),(446,47)):
            dais(d,u,v)
        for i in (0,1):
            d.rectangle((275+i*16,416,287+i*16,419),fill=POST)
            d.line((276+i*16,417,286+i*16,417),fill=SILL)
        stones(d,370,166,4,(0,9))
        # A lookout between the market and the sea stairs. The canopy
        # feet, board and flowers sit against the already solid seawall.
        for x,shade in ((28,"#c06c5b"),(30,"#5b989a")):
            sunshade(d,x*16+8,22*16+14,shade)
        stones(d,922,590,2,(8,0))
        stones(d,911,673,3,(8,0))
    p.depth.append(detail)
    p.linking([(0,54),(28,49),(13,33),(21,33),(17,26),(18,26),(23,1),(14,13),
               (43,8),(51,8),(54,55),(58,40)])
    p.linking([(56,36),(58,36)])
