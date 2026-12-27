"""The folded passage under the mountain.

The projections of a cliff and the flat walking surface can overlap. Give
every landing a floor, every outbound direction its own lip and every
crossing a way back. Plates which react to the player's direction stay
in the live visibility groups. No new story transfers are inferred.
"""
from functools import lru_cache
from math import sin,cos,pi,hypot
from random import Random

import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .native import street,coords
from .caverns import tracks
from .plan import FACES,VECTORS
from .tiles import speckle


FLOORS="1f b1f b2f b3f b4f b5f b6f b7f giratina_room turnback_cave_room".split()
SHELLS=" ".join("distortion_world_"+name for name in FLOORS)
LIFTS={
    "1f":(55,40),"b1f":(40,54),"b2f":(33,45),"b3f":(65,31),
    "b4f":(79,62),"b5f":(78,77),"b6f":(87,67),"b7f":(85,86),
    "giratina_room":(15,25),"turnback_cave_room":(116,75),
}
PITS={
    "b5f":[(86,57),(76,68),(97,67)],
    "b6f":[(85,60),(68,67),(96,68)],
}
BAIT=[(75,67),(79,67),(100,68),(105,68),(85,56),(85,57),(85,52),(85,53)]
LANES={
    "1f":[[(55,40),(52,44),(47,40)],[(40,52),(38,55),(42,56)]],
    "b1f":[[(40,53),(38,54)],[(11,48),(11,57)],[(31,47),(33,46)]],
    "b2f":[[(33,44),(33,36)],[(33,25),(31,23)],[(33,10),(35,8)],
           [(63,31),(65,30)],[(65,43),(63,45)]],
    "b3f":[[(65,32),(65,33)],[(65,41),(65,49),(57,49)],[(55,49),(55,60)],[(57,60),(60,67)],
           [(62,60),(71,62),(73,62)],[(79,61),(77,62)],[(95,69),(97,71)]],
    "b4f":[[(79,63),(77,61)],[(95,69),(97,70)],[(105,56),(105,57)],
           [(107,55),(109,58),(115,62)],[(106,62),(102,66),(102,70)]],
    "b5f":[[(96,42),(94,44)],[(86,55),(89,56),(89,61),(86,62)],
           [(81,67),(80,65),(75,68)],[(92,68),(93,65),(98,67),(101,67)]],
    "b6f":[[(86,52),(87,60),(87,62)],[(81,65),(81,69),(68,68)],
           [(92,65),(92,66),(96,67),(105,67)],[(86,73),(85,80),(85,81)]],
    "b7f":[[(85,84),(83,87)],[(85,81),(85,70),(89,63)],[(89,60),(89,57)]],
    "giratina_room":[[(15,25),(15,23)],[(15,14),(14,13)]],
    "turnback_cave_room":[[(116,75),(118,67)],[(119,66),(119,54)],[(118,55),(106,58)],
                          [(103,64),(103,73)],[(91,73),(82,73),(86,60)],[(86,57),(88,55),(86,52)]],
}


def survey(key,doc):
    floor=key.removeprefix("sinnoh_distortion_world_")
    doc["spawn"]=list(LIFTS[floor])
    doc["street_plan"]=1
    ph=doc["physics"]
    # The source flag here is a rotating wall, not a wild grass patch.
    ph.pop("grass",None)
    c=np.array(ph["collision"],bool)
    led=np.array(ph["ledge"],np.uint8)
    # Only the top half of each folded north/south corner should use
    # horizontal input. Otherwise walking down bounces straight back up.
    unfold={"b1f":(11,48,"right"),"b2f":(30,15,"right"),"b3f":(55,49,"right"),
            "turnback_cave_room":(119,54,"left")}.get(floor)
    if unfold:
        x,y,face=unfold
        for q in doc["warps"]:
            if q["at"]==[x,y] and q["mechanism"]=="floating_jump":q["trigger"]=face
    if floor=="b4f" and not any(q["at"]==[106,64] for q in doc["warps"]):
        after=next(q for q in doc["warps"] if q["at"]==[106,63])
        doc["warps"].append(dict(after,at=[106,64],to=dict(after["to"],at=[115,64])))
    # Behind the last seam both rooms contain a copy of the same six
    # landings. They are drawn and played once, beyond the seam.
    if floor=="b7f":
        doc["warps"]=[q for q in doc["warps"] if q["at"][1]>=57]
        led[:57]=0
        c[:57]=True
    if floor=="giratina_room":c[26:]=True
    if floor=="1f":c[:26]=True
    if floor=="b1f":c[56,31]=True
    if floor=="b3f":
        # Open the small inlet under the west shelf to the surface.
        c[63,63]=False
        ph["water"][63][63]=1
    if floor=="b5f":
        c[70,68]=False
        # Short lookout spurs. The guardians hover on the far side of
        # the hole and can be addressed without stepping into it.
        c[57:59,87]=False
        c[69,76:78]=False
        c[66,96:98]=False
    if floor=="b6f":
        c[64,83]=c[64,90]=True
        c[61,82]=False
        c[64:68,69]=False
        c[68:72,95]=False
    if floor=="turnback_cave_room":
        # This was an object with baked=True and no matching pixels.
        # Give it the same visible, one-use ball as the other pickups.
        for obj in list(doc["objects"]):
            if obj.get("kind")!="platinum_pickup":continue
            doc["objects"].remove(obj)
            doc["npcs"].append(dict(at=obj["at"],platinum_at=obj["platinum_at"],
                source_id="LOCALID_ITEM_GRISEOUS_ORB",local_id="LOCALID_ITEM_GRISEOUS_ORB",
                source_flag="0",platinum_gfx="OBJ_EVENT_GFX_POKEBALL",source_gfx="OBJ_EVENT_GFX_POKEBALL",
                source_script=obj["source_script"],facing="up",movement="MOVEMENT_TYPE_NONE",
                elevation=0,source_data=[],source_trainer={},trainer_type="TRAINER_TYPE_NONE"))
        # Distant fragments are scenery, not exits or valid save spawns.
        c[47:51,119:121]=True
        c[51:55,101:109]=True
        c[52:59,95]=True
        c[59:68,91:100]=True
    # The space under a jump isn't a floor or a second ledge. Only the
    # direction paired with the actual landing may launch the crossing.
    c[led!=0]=True
    # Some one-cell cracks on the folded walls only have a downhill
    # flag. Bind the actual target now. A person standing on it must
    # never cause a longer hop onto a different plate.
    marked={(tuple(q["at"]),q["trigger"]) for q in doc["warps"]}
    for y,x in np.argwhere(led):
        i=(1,4,2,8).index(led[y,x]);dx,dy=VECTORS[i]
        a,b=int(x)-dx,int(y)-dy
        if c[b,a] or ((a,b),FACES[i]) in marked:continue
        for j in range(2,6):
            if not c[b+j*dy,a+j*dx]:
                doc["warps"].append(dict(at=[a,b],trigger=FACES[i],mechanism="distortion_jump",
                      to=dict(region="sinnoh",map=key,at=[a+j*dx,b+j*dy],platinum_native=True)))
                break
    # All live jump events now have directions of their own.
    for x,y in PITS.get(floor,[]):
        if not c[y,x]:raise ValueError((floor,"open socket",x,y))
    for q in doc["warps"]:
        x,y=q["at"]
        if c[y,x]:raise ValueError((floor,"buried lip",x,y))
    ph["collision"]=c.astype(int).tolist()
    ph["ledge"]=np.zeros_like(led).tolist()


@street("sinnoh",SHELLS,survey=survey)
def rift(p):
    tracks(p)
    floor=p.id.removeprefix("sinnoh_distortion_world_")
    for path in LANES[floor]:p.linking(path)
    if floor in ("b4f","b5f"):
        p.sail((102,72),(104,76),(104,79))
    p.art["rift"]["folded"]=True
    p.depth.append(lambda pic:draw(pic,p,floor))


# Stacked bands of low saturation keep the void darker than the top
# of even a single stepping stone at the phone's internal resolution.
INK="#171731"
EDGES=("#241c36","#403451","#654965","#a87989","#ebc7ac")
STONE=("#714f68","#855f74","#976d7a","#b38389","#cb9392")
MINT=("#18334e","#366082","#65aaaa","#9edfc3","#fcffcb")
AMBER=("#472942","#905158","#d38552","#ffbc6e","#ffed9b")
IRIS=("#30264e","#594780","#9874b4","#c7aaed","#ffe6ed")
SKIES=("#161932","#1b2041","#21274e","#2a2d57","#34325f","#403563","#4b3a66")
GEMS=("#ffdd68","#f899bb","#82c6ff")


def diamond(d,x,y,r,color,border=None):
    d.polygon(((x,y-r),(x+r,y),(x,y+r),(x-r,y)),fill=color,outline=border)


def chip(d,x,y,pal,rx=6,ry=5,h=14):
    a,b,c,e,f=pal
    d.polygon([(x-rx,y),(x,y+h),(x+rx,y),(x,y-ry)],fill=a,outline=INK)
    d.polygon([(x-rx+1,y+1),(x-1,y+h-2),(x-1,y+2)],fill=b)
    d.line((x-rx+2,y,x-2,y+h-5),fill=c)
    d.polygon([(x-rx,y),(x,y+ry),(x+rx,y),(x,y-ry)],fill=c,outline=a)
    d.line((x-rx+2,y,x,y-ry+1,x+rx-2,y),fill=e)
    d.point([x-1,y-ry+2],fill=f)


def sky(pic,bounds,seed):
    rng=Random(seed)
    l,t,r,b=bounds
    # A drifting band of dust with abrupt 2px colour steps, no tiled seams.
    y,x=np.indices(((b-t)//2,(r-l)//2))
    offset=rng.random()*2*pi
    n=(3.3+1.2*np.sin(y/35+x/74+offset)+1.4*np.cos(y/86-x/39+offset)
       +0.4*np.sin(x/19+y/17)+0.21*np.cos(x/8-y/12))
    base=Image.fromarray(np.clip(n,0,6).astype("uint8"))
    from PIL import ImageColor
    base.putpalette(sum([list(ImageColor.getrgb(h))for h in SKIES],[]))
    pic.paste(base.convert("RGB").resize((r-l,b-t),Image.Resampling.NEAREST),(l,t))
    d=ImageDraw.Draw(pic)
    for i in range((r-l)*(b-t)//590):
        x=rng.randrange(l,r);y=rng.randrange(t,b)
        c=rng.choice(("#766396","#4d4981","#51538b","#484579","#9b82aa"))
        if i%23==0:
            d.line((x-1,y,x+1,y),fill=c)
            d.line((x,y-2,x,y+2),fill=c)
            d.point((x,y),fill="#dfc2d7")
        else:d.point((x,y),fill=c)
    # Distant, upside-down shards and a few broken bands give parallax
    # cues. None carry the light rim of a traversable plate.
    for _ in range((r-l)*(b-t)//11400):
        x=rng.randrange(l,r);y=rng.randrange(t,b)
        size=rng.choice([4,7,11,13,20,23,28]);h=size*rng.randint(2,4)
        sign=rng.choice((-1,1))
        pitch=size//2
        body=["#262143","#302c56","#3f3567","#524071"]
        for j in range(rng.randrange(2,5)):
            left=x+rng.randrange(-size,size)
            wide=rng.randrange(size//3+1,size+1)
            tail=sign*rng.randint(h//2,h)
            d.polygon([(left,y),(left+wide,y),(left+wide//2,y+tail)],fill=body[0])
            d.polygon([(left+wide//3,y),(left+wide,y),(left+wide//2,y+tail)],fill=body[1])
            d.line((left+wide-1,y,left+wide//2,y+tail),fill=body[2])
        d.polygon([(x-size,y),(x,y+pitch),(x+size,y),(x,y-pitch)],fill=body[1],outline=body[2])
        for z in range(rng.randrange(1,5)):
            a=x+rng.randint(-size,size);b1=y+sign*(h+rng.randrange(18))
            d.rectangle((a,b1,a+1,b1+1),fill=body[3])


def basalt(d,x,y,seed):
    """Irregular shelf with a dark undercut and a cold horizontal vein."""
    tail=8+seed%16
    u=x*16;v=y*16+16
    d.rectangle((u,v,u+15,v+6),fill=EDGES[1])
    for i in [0,5,11]:
        h=tail if i==5 else tail//2+((seed>>(i+1))%10)
        a=u+i
        d.polygon([(a-1,v),(a+6,v),(a+4,v+h//2),(a+2,v+h),(a-1,v+h//2)],
                  fill=EDGES[1],outline=INK)
        d.polygon([(a,v),(a+2,v),(a+2,v+h-3),(a,v+h//2)],fill=EDGES[2])
        d.line((a,v+3,a+3,v+3),fill=EDGES[3] if h%4==0 else "#77617b")
        if h>=21:
            d.line((a+2,v+h-6,a+2,v+h-1),fill="#83abc4")
            d.point((a+2,v+h),fill=MINT[3])
    d.line((u,v,u+15,v),fill=EDGES[0],width=2)
    d.line((u,v+2,u+15,v+2),fill=EDGES[3])


@lru_cache(maxsize=64)
def breccia(v):
    pic=Image.new("RGB",(16,16),STONE[2])
    d=ImageDraw.Draw(pic)
    rng=Random(v)
    for _ in range(6):
        x=rng.randint(0,15);y=rng.randint(0,14)
        span=rng.randrange(1,6)
        d.line((x,y,x+span,y),fill=STONE[1 if span%2==0 else 3])
        d.line((x-1,y+1,x+span-1,y+1),fill=STONE[1 if span%2==0 else 3])
    if v%6==1:
        d.line((1,2,5,2,7,4,7,6,9,8,14,8),fill=STONE[1])
        d.line((8,5,11,2,13,2),fill=STONE[1])
        d.line((2,3,5,3,6,4),fill=STONE[3])
    if v%5==3:
        d.line((3,12,5,12,6,11,6,10,3,10,2,11),fill=STONE[1])
        d.line((3,10,5,10),fill=STONE[4])
    return pic


def facet(d,x,y,side,colors):
    dx,dy=VECTORS[side]
    def pt(a,b):return 16*x+7+(dx+1)//2+dx*a-dy*b,16*y+7+(dy+1)//2+dy*a+dx*b
    for j,c in enumerate(colors):
        extra=int(side in (0,1))
        d.line((pt(7-j,-8+extra),pt(7-j,7+extra)),fill=c)


def land(pic,p,d,cell):
    x,y=cell
    z=speckle(x,y,p.salt)
    pic.paste(breccia(z%43),(x*16,y*16))
    for i,(dx,dy)in enumerate(VECTORS):
        if not p.dry[y+dy,x+dx]:
            facet(d,x,y,i,(EDGES[1],EDGES[4],STONE[3]) if i in (0,3) else (EDGES[0],EDGES[3],STONE[0]))
    for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        if p.dry[y+b,x] or p.dry[y,x+a]:continue
        u=x*16+15*(a>0);v=y*16+15*(b>0)
        d.polygon([(u,v),(u-3*a,v),(u,v-3*b)],fill=EDGES[1])
        d.line((u-4*a,v-b,u-a,v-4*b),fill=EDGES[4] if b<0 else EDGES[3])


def sea(pic,p,d,x,y,fall):
    z=speckle(x,y,p.salt)
    u=x*16;v=y*16
    wet=("#1e3358","#2e5373","#356387","#5093a3","#8dd8cd")
    d.rectangle((u,v,u+15,v+15),fill=wet[2])
    for i in range(3):
        a=u+(z>>(i*3+4))%8;b=v+2+5*i
        d.line((a,b,a+1,b,a+3,b-2,a+6,b-2),fill=wet[1])
        if (z>>(i+3))%4!=1:d.line((a+4,b-1,a+6,b-1),fill=wet[3])
    if z%8==4:
        d.line((u,v+7,u+3,v+7,u+6,v+4,u+12,v+4),fill=wet[3])
        d.line((u+5,v+6,u+10,v+6),fill=wet[4])
    if z%17==3:
        d.line((u+11,v+10,u+13,v+10),fill=wet[4])
        d.point((u+12,v+9),fill=wet[4])
    for i,(dx,dy)in enumerate(VECTORS):
        if p.wet[y+dy,x+dx] or (fall and x==104 and 76<=y<=79 and i==1):continue
        if p.dry[y+dy,x+dx]:
            facet(d,x,y,i,(wet[0],wet[1],wet[3]))
        else:facet(d,x,y,i,(wet[4],wet[3]))


def foam(d):
    """The waterfall folds east. A vertical white crest is its threshold."""
    top=76*16
    for i in range(64):
        x=104*16+13+round(1.4*sin(i*0.5))
        y=top+i
        d.line((x-2,y,x+3,y),fill=("#689fb8","#91c3ce","#7ecdd4")[i%3])
        d.line((x,y,x+1,y),fill=MINT[4])
        if i%4==1:
            d.line((x-17,y+3,x-10,y+3,x-7,y,x-3,y),fill=MINT[2+i%3])
            end=x+8+speckle(i,0)%14
            d.line((x+3,y,end,y),fill="#457493")
            d.point((end+2,y),fill=MINT[3])


def swirl(d,x,y,wide=True):
    u=16*x+8;v=16*y+6
    r=13 if wide else 7
    d.ellipse((u-r-1,v-r+4,u+r+1,v+r+3),fill=INK)
    d.ellipse((u-r,v-r,u+r,v+r),fill=IRIS[0],outline=IRIS[3])
    for j in range(3):
        line=[]
        for i in range(0,26):
            t=i/10+2*j*pi/3
            a=max(0,r-1-i*r/28)
            line.append((u+round(a*cos(t)),v+round(a*sin(t))))
        d.line(line,fill=IRIS[j+1],width=2)
    diamond(d,u,v,2,IRIS[4])



def lip(d,x,y,direction,palette,extra=False):
    dx,dy=VECTORS[FACES.index(direction)]
    u,v=x*16+8,y*16+8
    def chevron(i,offset):
        return [(u+dx*(i+n)-dy*m,v+dy*(i+n)+dx*m+offset) for n,m in ((0,-3),(2,0),(0,3))]
    for start in ([0,4] if extra else [3]):
        d.line(chevron(start,1),fill=palette[0],width=3)
        d.line(chevron(start,0),fill=palette[3],width=2)
        d.point(chevron(start,0)[1],fill=palette[4])


def lift(d,x,y,down):
    u,v=16*x+8,16*y+8
    colors=AMBER if down else MINT
    for j,r in enumerate((21,19,18,15,14,11)):
        a=r//2
        corners=[(-a,-r),(a,-r),(r,-a),(r,a),(a,r),(-a,r),(-r,a),(-r,-a)]
        d.polygon([(u+i,v+k) for i,k in corners],
                  fill=(EDGES[0],colors[2],EDGES[1],EDGES[3],EDGES[2],colors[0])[j])
    for dx,dy in VECTORS:
        diamond(d,u+17*dx,v+17*dy,3,colors[3],colors[0])
        d.point((u+17*dx,v+17*dy),fill=colors[4])
    a=1 if down else -1
    for j in (-5,0):
        d.line((u-6,v+j*a,u,v+(j+4)*a,u+6,v+j*a),fill=colors[3],width=3)
        d.line((u-5,v+j*a,u,v+(j+3)*a,u+5,v+j*a),fill=colors[4])


def socket(d,x,y,tint):
    u=16*x+8;v=16*y+8
    d.ellipse((u-8,v-7,u+7,v+7),fill=EDGES[0],outline=STONE[3])
    d.ellipse((u-6,v-5,u+5,v+6),fill=INK,outline=EDGES[2])
    if tint:
        for a,b in VECTORS:diamond(d,u+6*a,v+5*b,2,tint,EDGES[1])
        d.line((u-2,v+6,u+2,v+6),fill=tint)


def draw(pic,p,floor):
    fall=floor in ("b4f","b5f")
    ys,xs=np.where(~p.fixed)
    # Supply overscan on both axes; the last hall is only three cells wide.
    l,t,r,b=int(xs.min())-7,int(ys.min())-6,int(xs.max())+8,int(ys.max())+7
    l=min(l,(l+r)//2-18);r=max(r,l+36)
    t=min(t,(t+b)//2-13);b=max(b,t+26)
    bounds=(16*max(0,l),16*max(0,t),16*min(p.w,r),16*min(p.h,b))
    p.art["camera_bounds"]=list(bounds)
    pic.paste((0,0,0,0),(0,0,pic.width,pic.height))
    sky(pic,bounds,p.id)
    d=ImageDraw.Draw(pic)
    dry=sorted(coords(p.dry))
    for x,y in dry:
        if p.fixed[y+1,x]:basalt(d,x,y,speckle(x,y,p.salt))
        if p.fixed[y-1,x] and p.fixed[y-2,x] and speckle(x,y)%6==1:
            chip(d,16*x+9,16*y-9,IRIS,5,4,8)
    for x,y in sorted(coords(p.wet)):sea(pic,p,d,x,y,fall)
    if floor=="b3f":mirror_tide(pic,p)
    if fall:foam(d)
    for cell in dry:land(pic,p,d,cell)
    # In the folded view a long ride can cross another route on a
    # different plane. Light its wake over the void only.
    for w in p.warps:
        if w.get("mechanism")!="floating_ride":continue
        x,y=w["at"];tx,ty=w["to"]["at"]
        if (x,y)>(tx,ty):continue
        dx,dy=VECTORS[FACES.index(w["trigger"])]
        for j in range(1,abs(tx-x)+abs(ty-y)):
            a=x+j*dx;b=y+j*dy
            if not p.fixed[b,a]:continue
            diamond(d,16*a+8,16*b+8,2,MINT[2] if j%2 else MINT[3],MINT[1])
            d.point((16*a+8+dx*7,16*b+8+dy*7),fill=MINT[2])
    for w in p.warps:
        x,y=w["at"]
        mode=w["mechanism"]
        if mode=="distortion_lift":
            dest=w["to"]["map"].removeprefix("sinnoh_distortion_world_")
            lift(d,x,y,FLOORS.index(dest)>FLOORS.index(floor))
        elif mode=="giratina_passage":
            u=x*16+8;v=y*16+8
            for dx in (-14,14):
                chip(d,u+dx,v-2,IRIS,6,7,15)
            d.ellipse((u-8,v-8,u+7,v+7),fill=IRIS[0],outline=IRIS[3])
            lip(d,x,y,w["trigger"],IRIS,True)
        elif mode=="reversed_waterfall":
            lip(d,x,y,"right",MINT)
        else:
            pal={"distortion_jump":AMBER,"floating_jump":IRIS,"floating_ride":MINT}[mode]
            lip(d,x,y,w["trigger"],pal,mode=="floating_ride")
    if floor=="b6f":
        for x,y in BAIT:socket(d,x,y,None)
    for i,(x,y) in enumerate(PITS.get(floor,[])):socket(d,x,y,GEMS[i])
    if floor=="1f":swirl(d,55,39)
    if floor=="turnback_cave_room":swirl(d,116,74)

def mirror_tide(pic,p):
    """The broad stratum of suspended water reflects the sky in bands.
    Keep the landing lips and the rock silhouettes drawn by sea()."""
    im=np.asarray(pic)
    wet=p.wet.repeat(16,0).repeat(16,1)
    y,x=np.nonzero(wet)
    src=im[y,x,:3]
    rgb=src.copy()
    base=np.all(src==[53,99,135],axis=1)
    shade=np.all(src==[46,83,115],axis=1)
    a=x.astype("float32");b=y.astype("float32")
    # The surface cuts across the matrix, without repeating once per tile.
    swell=np.sin(a/49+b/61)+np.sin(b/84-a/123)+.38*np.sin(a/36-b/17)
    drift=np.sin(b*.021+a*.009+swell)+.62*np.cos(a*.013-b*.028+swell*.74)
    angle=np.sin(.088*a+.1*b)+np.cos(.12*b-.048*a)
    wave=drift+.25*swell+.08*angle
    level=ndimage.distance_transform_edt(p.wet)
    depth=np.asarray(Image.fromarray(level.astype("float32")).resize(pic.size,Image.Resampling.BILINEAR))[y,x]
    near=depth+.21*angle
    table=np.array([[45,66,116],[48,73,125],[48,82,132],[49,90,137],[53,99,145],
                    [56,109,150],[62,122,153],[72,137,164]],np.uint8)
    idx=np.digitize(wave+np.clip(1.95-near,-.64,1)*.72,[-1.45,-.9,-.47,-.04,.46,.92,1.48])
    rgb[base]=table[idx[base]]
    rgb[shade]=np.clip(table[idx[shade]]-[6,12,8],0,255)
    band=np.abs((wave+.66)%1.67-.64)
    rgb[(band<.03)&(angle>.5)&base]=[86,160,184]
    rgb[(near<.92)&(near>.62)&base]=[63,139,156]
    rgb[(near<.75)&(swell>.35)&base]=[86,161,171]
    # Pale starlight in the open stretches, outside any stepped tile.
    star=(b+np.rint(3*angle+.9*swell))%33
    rgb[(star==0)&((a+5*b)%61<8)&(near>2)]=[157,208,206]
    out=np.array(pic)
    out[y,x,:3]=rgb
    pic.paste(Image.fromarray(out))
    d=ImageDraw.Draw(pic)
    # A handful of trails fall off the suspended sea into the surrounding
    # void. Unlike the usable waterfall one floor down, none span a tile.
    for x,y in sorted(coords(p.wet)):
        if not p.fixed[y+1,x] or not p.fixed[y+2,x]:continue
        z=speckle(x,y,p.salt)
        u=x*16;v=y*16+16
        d.rectangle((u,v,u+15,v+2),fill="#314e7c")
        for i in range(0,16,2):
            h=(z>>i)%6+1
            d.line((u+i,v,u+i,v+h),fill="#4d91ae",width=2)
            if not (z+i)%5:d.point((u+i,v+h+4),fill=MINT[3])
        if z%3:continue
        for i in (2,6,13):
            h=7+(z>>i)%16
            d.line((u+i,v,u+i,v+h),fill="#397199")
            d.line((u+i,v,u+i,v+h//2),fill="#6cacca")
            d.point((u+i,v+h+2),fill=MINT[2])
