"""Pedestrian paving from the station lobby to the footbridge, both eras."""
from PIL import Image,ImageDraw
import numpy as np
from .boulevard import color_codes,texture
from .tiles import sprite,speckle
from .streetside import inlay,curb,fill
from .groves import floret


def prepare(p):
    key=p.id[3:]
    # depots.fit remeasures the master facades on each pass.
    views=p.art.get("field_framing",{}).get("views",[]) if key!="lacunosa" else []
    if key=="driftveil":
        p.art["field_framing"]={"zoom":1.51,"views":views+[
            [27,30,12,10,43,1.23],[14,42,14,10,53,1.14],[21,37,12,14,15,1.28],
            [52,18,13,10,74,1.11],[36,12,13,8,36,1.21],[72,48,14,10,5,1.23]]}
        p.depth.append(lambda pic:market(p,pic))
    if key=="nimbasa":
        # Keep the zoom at the lobby matched to subway boarding.
        p.art["field_framing"]={"zoom":1.32,"views":views+[
            [22,52,11,9,46],[27,41,11,10,29],[9,19,18,10,89,1.17],
            [27,19,18,9,92,1.14],[49,19,18,9,92,1.14]]}
        p.depth.append(lambda pic:depot(p,pic))
    if key=="opelucid":
        p.art["field_framing"]={"zoom":1.51,"views":views+[
            [21,18,14,10,91,1.1],[34,33,14,9,42,1.18],[41,46,12,9,38,1.24],
            [13,36,12,9,41,1.22],[41,28,10,9,42,1.28],[20,46,14,9,15,1.21]]}
        p.depth.append(lambda pic:meridian(p,pic))
    if key=="lacunosa":
        p.art["field_framing"]={"zoom":1.52,"views":[
            [20,26,14,10,46,1.21],[8,25,12,9,44,1.24],[14,19,13,11,12,1.2],
            [14,11,14,10,46,1.25],[27,7,10,10,36,1.27]]}
        p.depth.append(lambda pic:ramp(p,pic))


def ground(p,pic):
    u,x,y=p.art["scene"]
    merged=Image.new("RGBA",pic.size)
    merged.alpha_composite(sprite(u),(x,y))
    merged.alpha_composite(pic)
    return color_codes(merged)


def replace(p,pic,ids,boxes,palette,kind):
    # Only the native colours in selected blocks. All kerbs, wires and
    # bridge levels survive. Indices specify inclusive cells.
    zone=np.zeros_like(p.fixed)
    for x,y,r,b in boxes:zone[y:b+1,x:r+1]=True
    ink=np.isin(ids,[int(s,16)for s in palette.split()])&np.repeat(np.repeat(zone,16,0),16,1)
    mask=Image.fromarray(ink)
    if mask.getbbox():
        pic.paste(Image.fromarray(texture(kind,*pic.size,p.salt)),(0,0),mask)


def crossing(d,x,y,vertical=True,n=5):
    u,v=x*16+8,y*16+8
    for a in range(n):
        step=7*a-7*(n//2)
        s,t=(step,0) if vertical else (0,step)
        h,k=(2,8) if vertical else (8,2)
        d.rectangle((u+s-h,v+t-k,u+s+h,v+t+k),fill="#e7d7ab",outline="#999080")
        d.line((u+s-h+1,v+t-k+1,u+s+h-1,v+t-k+1),fill="#ffefca")


def market(p,pic):
    ids=ground(p,pic)
    late=p.region=="b2"
    d=ImageDraw.Draw(pic)
    if late:
        # The straw rectangles in the new town are much stronger than
        # the building shadows. Separate service paving from the cargo way.
        replace(p,pic,ids,[(6,23,19,58),(24,23,43,45)],
                "daac75 e8d191 bda474 cdc58b c4ae6d","promenade")
        replace(p,pic,ids,[(20,23,24,48),(23,31,42,34),(16,46,39,49),(14,48,17,58)],
                "b1ae8f b4b4a4 b49c83 bdb4a4 bdbda4 a49c83 958b67 7a7b5e b1a48b","pavers")
        # Stop the channel on the side of the loading ramps. Do not pave
        # the crane or the staircase of the northern pit.
        fill(pic,"pavers",21,23,23,47)
        fill(pic,"pavers",24,31,41,33)
        fill(pic,"pavers",15,47,38,48)
        fill(pic,"pavers",15,49,17,57)
        fill(pic,"pavers",42,31,43,33)
        for y in (54,56,57):inlay(d,264,16*y+6,6,"#486b88")
        for x,y,up in [(22,25,False),(22,30,False),(22,37,False),
                       (22,43,False),(28,32,True),(39,32,True),(29,47,True)]:
            crossing(d,x,y,up)
        curb(d,24,41,495,[(27,29),(39,41)],"#ad785b")
        curb(d,24,41,544,[(28,30),(37,39)],"#ad785b")
        for u in (21*16,24*16-1):
            for j in range(24,47):
                if j in (25,29,30,31,32,33,36,37,38,42,43,44):continue
                v=j*16
                d.rectangle((u-1,v,u+1,v+15),fill="#ac7e5c")
                d.line((u,v,u,v+13),fill="#f7dda2")
        for x,y in [(15,30),(28,30),(41,30),(29,45),(11,55)]:
            inlay(d,x*16+8,y*16+6,6,"#af6641")
    else:
        for x,y,up in [(22,30,False),(22,37,False),(22,44,False),(29,48,True)]:
            crossing(d,x,y,up)
        curb(d,24,31,478,[(26,28)],"#ba7658")
        for x,y in [(13,29),(27,29),(27,37),(34,37),(27,46),(35,46)]:
            inlay(d,x*16+8,y*16+10,6,"#ac6346")
    for i in (0,1,2):
        u=955+i*46
        for v in (47*16-7,47*16+24):
            d.line((u,v-3,u+4,v,u,v+3),fill="#85837e",width=2)
            d.line((u-1,v-3,u+3,v,u-1,v+3),fill="#fff6d1")
    for x,y in [(74,45),(82,45),(73,51),(82,51)]:
        if p.fixed[y,x]:
            pic.alpha_composite(floret(3,x%2),(x*16,y*16))


def depot(p,pic):
    ids=ground(p,pic)
    # The herringbone bands once cut diagonally over both bridge mouths.
    # Follow the long axis of the lanes between the station and both bridges.
    pale="abacac acbdc5 96a4b4 bec0cb a9afc9"
    replace(p,pic,ids,[(26,31,28,54),(48,31,50,54),(12,40,26,42),
                        (12,52,27,54),(26,48,50,51),(36,47,40,49),(43,50,47,57),
                        (6,21,57,23)],pale,"quay")
    d=ImageDraw.Draw(pic)
    curb(d,27,49,784,[(27,29),(36,40),(47,49)],"#b69869")
    curb(d,27,49,829,[(27,29),(42,47)],"#b69869")
    for x,y,direction in [(38,50,True),(27,41,False),(27,50,False),(49,45,False),(22,53,True),
                          (27,22,True),(49,22,True)]:
        crossing(d,x,y,direction)
    for x,y in [(32,50),(41,50),(27,36),(49,36),(27,46),(18,53),(18,41),(14,22),(38,22)]:
        inlay(d,16*x+8,16*y+8,7,"#446b89")
    for u in (437,789):
        for v in (540,556,604,620):
            d.rectangle((u-3,v-2,u+1,v+8),fill="#d4b179")
            d.line((u-1,v,u-1,v+7),fill="#f4deb6")


def meridian(p,pic):
    d=ImageDraw.Draw(pic)
    # Show where the north walk crosses the dark east-west street.
    for x,y,direction in [(34,47,True),(21,35,False),(47,35,False),(21,24,False)]:
        crossing(d,x,y,direction)
    curb(d,26,32,735,[(29,30)],"#8b7971")
    curb(d,36,45,784,[(40,42)],"#8b7971")
    for v in (603,642,681,720):
        for u in (529,575):
            d.line((u,v,u,v+17),fill="#668999",width=3)
            d.line((u-1,v,u-1,v+16),fill="#dce2bf")
    for y in (39,43):
        inlay(d,552,16*y+8,10,"#568fa3")
    for x in (26,42):
        inlay(d,16*x+8,568,8,"#6c8296")
    # Side yards have real fences and benches. Do not cover the actors
    # at the concert or the road across the temporary frozen square.
    for x,y in ((28,40),(22,41),(38,40),(44,40),(42,39),(21,41),(37,53),(38,53),(42,53)):
        if p.fixed[y,x] and (x,y) not in p.support|p.cover:
            pic.alpha_composite(floret(x%3,speckle(x,y)%4),(16*x,16*y))


def ramp(p,pic):
    ids=ground(p,pic)
    # Old round cobbles fill almost a whole walking cell. Warm grey
    # courses start flush at the city wall, clear of the arch and steps.
    pale="96a4b4 83838b 90989f acbdc5 abacac a9afc9"
    replace(p,pic,ids,[(0,25,31,28),(12,10,16,15),(12,19,16,25),(20,11,31,13),
                        (27,13,31,26)],pale,"quay")
    # Dark dots in the centre of a stone, with the same palette entry
    # as the arch outline. Only pick them up inside a replaced surface.
    a=color_codes(pic)
    from scipy import ndimage
    dark=ids==0x949494
    flag=np.isin(a,[0xabbcc1,0x80939f,0xcadae0,0xa4b4ba])
    over=dark&ndimage.binary_closing(flag,iterations=2)
    pic.paste(Image.fromarray(texture("quay",*pic.size,p.salt)),(0,0),Image.fromarray(over))
    d=ImageDraw.Draw(pic)
    for y in (399,450):
        curb(d,2,27,y,[(7,9),(12,16),(19,21),(24,26)],"#bd926c")
    # Paired approaches follow the curve of the arch on the upper walk.
    for x in (8,20,25):
        inlay(d,x*16+8,419,7,"#81799b")
    for u in (122,348):
        for j in range(3):
            x=u+j*4
            d.line((x,284,x,289),fill="#b99667",width=2)
    for x in (2,5,9,18,26,28):
        if (x,30) not in p.support and p.fixed[30,x]:
            pic.alpha_composite(floret(3 if x%2 else 1,x%4),(16*x,480))

    # The moving reveal samples a foreground copy of the deck. Composite
    # its two short approaches too, or the stones jump as the actor passes.
    key=p.id+"-arch.png"
    x,y,w,h=p.art["overpass"]["deck"]
    name,l,t=p.art["scene"]
    deck=sprite(name).crop((x-l,y-t,x-l+w,y-t+h)).convert("RGBA")
    deck.alpha_composite(pic.crop((x,y,x+w,y+h)))
    p.room_layers[key]=deck
    p.art["overpass"]["deck_texture"]="res://assets/street_layers/"+key
