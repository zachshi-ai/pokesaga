"""Hearthome. An uninterrupted stone ribbon connects the five city gates.
The smaller western and eastern fountain gardens are reached from below;
only the central avenue actually opens into the contest square."""
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion
import numpy as np
import math

from . import marina,metropolis
from .bungalows import FOLDER,uri
from .tiles import speckle
from .plan import cells
from .boulevard import disc,texture
from .porches import topiary

FOUNTAINS=(21,29,49)
FRAMES=8
CREAM="#fff1c5"
PINK="#df806f"
RIBBON="#b15861"
RED="#894652"
LEAD="#5b5863"
RUBY="#bd6668"
LEAF="#327553"


def jet(frame):
    """The bowl fits the four-cell island. The water is above the statue."""
    im=Image.new("RGBA",(64,85))
    d=ImageDraw.Draw(im)
    u,v=32,51
    d.ellipse((1,29,63,83),fill=(53,72,79,83))
    marina.fountain(d,u,v)
    for i in range(14):
        a=i*math.pi/7
        x,y=round(u+28*math.cos(a)),round(v+24*math.sin(a))
        d.ellipse((x-2,y-1,x+2,y+2),fill="#fbdec0",outline="#aa8367")
    for s in (-1,1):
        for i,j in enumerate((8,17,21)):
            phase=(frame+2*i+3*s)%FRAMES/FRAMES
            x=round(u+s*(3+(j-3)*phase))
            y=round(v-25+(17+6*i)*phase-(26-i*3)*math.sin(math.pi*phase))
            d.ellipse((x-1,y-2,x+1,y+1),fill="#d4f6fb",outline="#6aadcb")
            d.point((x,y-1),fill="#ffffff")
        x=u+s*11
        r=(frame+3*s)%6
        d.arc((x-r,v+4-r//2,x+r,v+5+r//2),35,178,fill="#edfffe")
    d.line((u+1,v-23-frame*2,u+1,v-26-frame*2),fill="#ffffff",width=2)
    return im


def create():
    for frame in range(FRAMES):
        jet(frame).save(FOLDER/("court_jet%d.png"%frame),optimize=True)
    im=Image.new("RGBA",(36,54))
    d=ImageDraw.Draw(im)
    metropolis.corner(d,18,52)
    d.line((14,20,22,20),fill=CREAM)
    d.polygon([(9,21),(16,23),(16,35),(9,31)],fill=RUBY,outline=RED)
    d.polygon([(20,23),(27,21),(27,31),(20,35)],fill=RUBY,outline=RED)
    for x in (13,23):d.line((x-1,26,x+1,26),fill=CREAM,width=2)
    im.save(FOLDER/"court_standard.png",optimize=True)


def dais(p):
    p.retire_sheet("63c8bb2d","8b551d35","2f525f0a")
    p.art["prop_cycles"]={}
    def add(name,x,y,a,b):
        row=[uri(name),x,y,[a,b]]
        if not p.fixed[y,x] or (x,y) in p.reserved:raise ValueError(("displaced",row))
        p.additions.append(row)
        p.props.append(row)
    alljets=[uri("court_jet%d"%j) for j in range(FRAMES)]
    for i,x in enumerate(FOUNTAINS):
        assert np.all(p.fixed[46:50,x-2:x+2])
        j=i*3
        add("court_jet%d"%j,x,49,40,85)
        p.art["prop_cycles"][alljets[j]]=alljets[j:]+alljets[:j]
    for x,y in [(8,20),(47,20),(8,30),(55,30),(23,56),(41,56),(36,45),(42,45),
                (33,46),(45,46),(14,17),(48,17),(23,17),(39,17)]:
        add("court_standard",x,y,18,54)


def ribbon(im,rects,large=False):
    """Edge the union of the town's diamonds, including concave returns."""
    width,height=im.size
    floor=Image.new("1",im.size)
    g=ImageDraw.Draw(floor)
    for l,t,r,b in rects:
        g.rounded_rectangle((l*16,t*16,(r+1)*16-1,(b+1)*16-1),radius=10 if large else 6,fill=1)
    area=np.asarray(floor)
    result=np.array(im)
    swatch=Image.new("RGB",(32,32),"#f0d095")
    d=ImageDraw.Draw(swatch)
    for j in (-16,0,16,32):
        for i in (-16,0,16,32):
            a=i+(8 if j%32 else 0)
            for u,v in ((a,j),(a+8,j+8)):
                d.polygon([(u-8,v),(u,v-8),(u+8,v),(u,v+8)],fill="#ecc78f" if (u+v)%32==0 else "#efd09b")
    for j in range(-32,65,16):
        d.line((0,j,32,j+32),fill="#e4ba83")
        d.line((0,j+1,32,j+33),fill="#f6dca5")
        d.line((0,j,32,j-32),fill="#e4ba83")
        d.line((0,j+1,32,j-31),fill="#f6dca5")
    apron=np.tile(np.asarray(swatch),(height//32,width//32,1))
    result[area,:3]=apron[area]
    for color in [(171,123,93),(255,232,184),(215,148,111),(200,131,105),(255,222,172),(199,141,110)]:
        inner=binary_erosion(area)
        result[area&~inner,:3]=color
        area=inner
    im.paste(Image.fromarray(result))


COURT=[(9,26,54,29),(17,27,20,42),(9,40,53,43),(50,25,53,41),(29,20,33,29),
       (9,10,12,28),(51,10,54,19),(44,18,53,19),(43,18,45,28),
       (11,37,13,42),(27,25,35,31),(37,41,41,54),
       (4,53,59,55),(9,54,12,59),(36,52,42,55)]
# Baseboards under footprints continue until the edge of the approach.
STONE=[(8,18,55,44),(24,10,38,21),(8,10,13,18),(49,10,55,19),
       (42,16,54,19),(18,46,51,54),(35,44,43,55),(6,52,57,57),
       (10,57,11,59),(4,54,59,55)]
GRASS=[(14,22,14,25),(20,22,20,25),(25,22,25,25),(35,22,35,25),
       (41,22,41,25),(47,22,47,23),(55,22,55,25),(8,32,8,38),(16,32,16,38),
       (22,35,22,38),(27,35,27,38),(32,34,37,38),(43,34,43,38),(49,34,49,38),
       (32,46,35,49),(43,46,46,49),(14,17,23,17),(39,17,48,17)]


def garden_ground(p,pic):
    lawn=Image.fromarray(texture("lawn",pic.width,pic.height,p.salt)).convert("RGBA")
    stone=Image.fromarray(texture("promenade",pic.width,pic.height,232)).convert("RGBA")
    stone=Image.blend(stone,Image.new("RGBA",pic.size,"#f0d7be"),.34)
    old=lawn.copy()
    for records,source in [(STONE,stone),(GRASS,old)]:
        for l,t,r,b in records:
            a=(l*16,t*16,(r+1)*16,(b+1)*16)
            lawn.paste(source.crop(a),a)
    ribbon(lawn,COURT,True)
    under=ImageDraw.Draw(lawn)
    # Line the curved garden walks with a leaf border. Passers-by and
    # the five west approach lanes remain on level stone.
    for i in (9,51):
        for y in range(5):
            for x in (i,i+3):
                roses(under,x*16+8,16*y+5,"#ffd3b2")
    for i in (8,13,50,55):
        for y in (12,13,14,15,16):
            if (i,y) not in p.reserved:roses(under,16*i+7,16*y+6)
    for i in (18,23,26,31,47,51):
        for j in (46,47,48,49):
            if (i,j) in p.reserved or not p.dry[j,i]:continue
            x,y=i*16,j*16
            # Only the low border touches these tiles. The outer stone
            # courses are still wide enough to walk beside the fountain.
            x+=3 if i in (18,23,47) else 13
            for v in (y+4,y+11):
                under.line((x-1,v,x+1,v+1),fill="#d2958a")
                under.point((x-1,v+1),fill="#efb2a3")
    for i in range(18,52):
        if i in (35,36,37,38,39,40,41,42,43):continue
        u=i*16
        under.line((u,805,u+15,805),fill="#c5a789")
        under.line((u,806,u+15,806),fill="#fff0c6")
    # Keep a copy of the continuous sidewalk for the widths of the sills.
    p.forecourt=lawn.copy()
    return lawn


def rail(d,l,y,r):
    a,b=l*16,(r+1)*16-1
    v=y*16+12
    for dy,c in enumerate(("#c4d2a1","#5f834e","#85a349","#82b246","#6b9c50","#41794a","#558944","#305841")):
        d.line((a,v-8+dy,b,v-8+dy),fill=c)
    for i in range(a+3,b-1,5):
        d.line((i-1,v-4,i+1,v-6),fill="#cbdf7a")
    for i in range(a+4,b,8):
        d.line((i,v-12,i,v-2),fill=LEAD,width=2)
        d.line((i,v-11,i,v-4),fill="#f4e6c9")
        d.point((i,v-12),fill="#8c6955")
    d.rectangle((a+1,v-10,b-1,v-7),fill="#e7c9aa",outline="#956e58")
    d.line((a+1,v-9,b-1,v-9),fill="#fff5d8")
    for i in range(a+7,b,32):
        d.rectangle((i-3,v-14,i+3,v),fill="#b9a090",outline=LEAD)
        d.line((i-1,v-13,i-1,v-2),fill="#ffebbb",width=2)
        d.rectangle((i-4,v-15,i+4,v-12),fill="#fff0c9",outline="#8d6956")
        d.line((i-3,v-14,i+3,v-14),fill=CREAM)


def roses(d,u,v,c="#ed7980"):
    for dx,dy in ((-3,-2),(2,-1),(0,3),(3,-4)):
        a,b=u+dx,v+dy
        d.line((a-2,b,a+2,b,a,b+2,a-2,b),fill=LEAF)
        d.line((a-1,b,a+1,b-1),fill="#d8e57c")
    d.ellipse((u-4,v-5,u+4,v+1),fill=RED)
    for dx,dy in [(-2,-2),(1,-3),(2,0),(-2,0)]:
        d.ellipse((u+dx-2,v+dy-2,u+dx+2,v+dy+1),fill=c)
        d.line((u+dx-1,v+dy-2,u+dx,v+dy-2),fill="#fff1d5")
    d.line((u-1,v-1,u+1,v-1),fill="#ffdd56")


def planter(d,l,t,r,b):
    x1,y1,x2,y2=l*16+1,t*16+2,(r+1)*16-2,(b+1)*16-1
    d.rounded_rectangle((x1,y1+5,x2,y2),5,fill="#a06b52",outline=LEAD)
    d.rounded_rectangle((x1,y1,x2,y2-4),5,fill="#ffe9b1",outline="#815741")
    d.rounded_rectangle((x1+2,y1+2,x2-2,y2-6),4,fill="#589745",outline=LEAF)
    for y in range(y1+3,y2-6,10):
        for x in range(x1+6,x2-3,11):
            c=("#d55e69","#f6908c","#f3755e","#f5ab95")[speckle(x,y,123)%4]
            roses(d,x,y,c)


def bases(p,im):
    d=ImageDraw.Draw(im)
    shrub=topiary(True)
    for x,y,_ in p.mats:
        u=x*16+8
        v=p.jamb(x,y)
        box=(u-9,v,u+9,16*y+10)
        im.paste(p.forecourt.crop(box),box)
        start=v
        for dy,tint in enumerate(("#8b6753","#f6deb4","#cda283","#9a6d5c")):
            d.line((u-10,v+dy,u+10,v+dy),fill=tint)
        d.rectangle((u-7,start+3,u+7,start+8),fill="#ce7864",outline="#935a4b")
        d.line((u-6,start+4,u+6,start+4),fill="#f1ba83")
    # A rose mosaic the artist is sketching. Only the flower boxes
    # around the dais are obstacles.
    for x,y in ((532,557),(568,554),(597,553),(537,582),(589,585),(550,596),(578,598)):
        roses(d,x,y,"#feacb1")
    d.ellipse((544,539,590,565),fill="#81be70",outline="#75b682")
    for i in range(9):
        a=math.tau*i/9
        for r in (6,13):
            roses(d,567+round(math.cos(a)*r),552+round(math.sin(a)*r*.66),
                  "#f89c96" if r==6 else "#eb7371")
    d.ellipse((563,548,571,554),fill="#ffdf5b",outline="#db8444")
    # Three sides of the concert hall's rear enclosure were lawn or
    # identical paving despite being the end of the walk.
    for l,t,r,b in ((23,10,39,10),(23,11,23,15),(39,11,39,15)):
        assert p.fixed[t:b+1,l:r+1].all()
        planter(d,l,t,r,b)
    # Keep the alley behind the west garden fence (x22) open. A buried
    # mushroom is reachable at its north end, one space before the wood.
    for l,j,r in ((14,17,23),(39,17,48),(8,45,36),(42,45,55)):
        assert p.fixed[j,l:r+1].all()
        rail(d,l,j,r)
    for x in (7,56):
        for j in range(18,46):
            assert p.fixed[j,x]
            im.alpha_composite(shrub,(16*x,16*j-9))
    for x,j,b in ((14,22,25),(20,22,25),(25,22,25),(35,22,25),(41,22,25),
                  (47,22,23),(55,22,25),(8,32,38),(16,32,38),(22,35,38),
                  (27,35,38),(43,34,38),(49,34,38),(33,47,49),(45,47,49),
                  (35,46,49),(43,46,49)):
        assert p.fixed[j:b+1,x].all(),(x,j,b)
        for y in range(j,b+1):
            im.alpha_composite(shrub,(x*16,16*y-9))
            if (y+x)%2:roses(d,x*16+7,y*16-1)
    for l,t,r,b in [(32,38,37,38),(32,35,32,37),(15,17,20,17),(41,17,42,17)]:
        assert p.fixed[t:b+1,l:r+1].all()
        planter(d,l,t,r,b)
    for x in (9,13,18,22,26,30,44,48,53):
        roses(d,x*16,45*16+8,"#ee7390")
        roses(d,x*16+6,45*16+9,"#ffd4ba")
    for l in (9,23,34,40,47):
        for i in range(3):
            for dy in (0,1):
                u=(l+i)*16+7
                v=44*16+4+dy*6
                d.line((u,v,u+3,v+1),fill="#df9f87")
                d.point((u+1,v-1),fill="#fae7c9")
    for x in (10,52):
        for y in (12,13):
            for i in (x-1,x+2):
                d.line((i*16+6,y*16,i*16+6,y*16+9),fill="#f4d9a5",width=2)
    for x,y,w in [(10,11,2),(52,11,2),(12,37,1),(10,58,2)]:
        l,r=x*16-1,(x+w)*16
        v=y*16+10
        for dy,c in enumerate(("#925552","#f4c391","#cf7168","#db7a6d","#f8d5aa","#7c5653")):
            d.line((l,v+dy,r,v+dy),fill=c)
    # The two side gates have a horizontal turn, not a front door.
    for i,dx in ((6,1),(57,-1)):
        for row in (54,55):
            for j in range(3):
                u=(i+j*dx)*16
                v=row*16
                d.line((u,v+2,u+15,v+2),fill=CREAM)
                d.line((u,v+3,u+15,v+3),fill="#ca956d")
    for x,y in ((6,54),(57,54),(10,57),(11,57)):
        assert (x,y) in p.ports
    for x,y in [(18,15),(22,12),(40,14),(45,16),(13,18),(24,52),(28,52),(47,52)]:
        if not p.fixed[y,x] and (x,y) not in p.reserved:
            for i in range(5):
                z=speckle(i,x,y)
                u=x*16+z%15
                v=y*16+(z//16)%15
                d.line((u,v,u+1,v+1),fill="#e19585")
                d.point((u+1,v),fill="#f9d5b8")


def city(p):
    dais(p)
    p.substrate=garden_ground
    p.depth.append(lambda im:bases(p,im))
    disc(p,31,28,33,("#90653e","#e1b666","#f3e2ae","#b26752"))
    disc(p,39,53,16)
    for l,t,r,b in [(9,0,12,5),(51,0,54,5),(6,18,6,45),(57,18,57,45)]:
        for i,j in cells(l,t,r,b):
            assert (i,j) not in p.reserved
            p.data["physics"]["collision"][j][i]=1
            p.fixed[j,i]=True
            p.dry[j,i]=False
            p.hard.add((i,j))
    # Follow the five west entry rows all the way to the scripted stop.
    p.square("promenade",(7,53,14,57))
    p.lane(2,(11,12),(11,16),(21,16),(22,16))
    p.lane(1,(22,16),(22,10))
    p.lane(2,(16,19),(28,19),(31,20))
    p.lane(2,(44,19),(40,19),(40,18),(36,18))
    p.lane(2,(31,28),(31,33),(19,33))
    p.lane(2,(31,33),(35,33),(35,36))
    p.lane(2,(39,51),(19,51),(19,54))
    p.lane(2,(39,51),(50,51),(50,54))
    p.linking([(22,10),(11,16),(10,11),(19,33),(36,36),(24,48),(47,51),(50,55),(52,11)])
