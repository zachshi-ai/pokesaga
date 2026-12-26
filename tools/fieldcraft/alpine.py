"""Two adjoining snowfields. One projection overlaps the other by
several rows. Each surveyed item has one reachable face, never two."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .tiles import speckle
from .native import coords
from .karst import snug,block,tooth
from .summits import escarpment
from .vaults import side_arch,lintel,WALLS
from .relief import ledge


def saddle(key,doc):
    north=key.endswith("_north")
    ground=doc["physics"]
    labels,n=ndimage.label(~np.asarray(ground["collision"],bool))
    # Each reference lies on a real landing at the top or foot of a climb.
    anchors=[(39,22),(45,22)] if north else [(31,13),(31,19),(31,23)]
    keep=set(labels[y,x] for x,y in anchors)
    assert len(keep)==len(anchors) and 0 not in keep
    playable=np.isin(labels,list(keep))
    ground["collision"]=(~playable).astype(int).tolist()
    ground["grass"]=(playable&np.array(ground["grass"],bool)).astype(int).tolist()
    if north:
        # The south side owns the second cache and the top of this wall.
        for y in (51,52):ground["climb"][y][31]=0
    else:
        # These were five copies of the northern rocks and a phantom
        # at the crop edge. None leads into the southern clearing.
        doc["npcs"]=[a for a in doc["npcs"] if a["at"][1]>=9]
    orphan=[44,47] if north else [41,7]
    doc["objects"]=[a for a in doc["objects"] if a["at"]!=orphan]


def spruce(pic,x,y,k):
    """A small fir on a rock shelf. All boughs and shadows stay
    within the two by three block on which it is planted."""
    u=16*x+16;v=16*y+46
    d=ImageDraw.Draw(pic)
    d.ellipse((u-14,v-5,u+14,v+1),fill="#92afc6")
    d.rectangle((u-3,v-11,u+3,v-3),fill="#825957",outline="#3c4156")
    d.line((u-1,v-8,u-1,v-4),fill="#ce9672")
    for j in range(3):
        h=v-11-j*9
        w=14-3*j
        for dy,c in ((3,"#354b66"),(1,"#3e6f7a"),(-1,"#69a39e"),(-4,"#8eb5d0"),(-6,"#dfedf8"),(-8,"#fdffff")):
            a=w if dy>=0 else round(w*(1+dy/23))
            pts=[(u,h-11+dy)]
            for i in range(a,-a-1,-1):
                pts.append((u+i,h+dy-round(abs(i)*.24)+int((i+j*3+k)%6 in (2,3))))
            d.polygon(pts,fill=c)
        d.line((u-w+4,h-3,u-4,h-7),fill="#b9d3ec")
        d.line((u+1,h-1,u+4,h-1),fill="#a7c6da")


def sleet(p,bands,flights):
    p.land[p.fixed]="snowbank"
    p.land[p.encounters]="drift"
    p.visit=p.dry.copy()
    p.data["street_disjoint"]=True
    snug(p,pad=(4,6,4,4))
    def carve(plan,pic):
        pic.putalpha(255)
        d=ImageDraw.Draw(pic)
        reserved=set(p.ports)|{tuple(q["at"])for q in p.objects+p.npcs}
        climbs=set(coords(np.array(p.data["physics"]["climb"])!=0))
        taken=reserved|climbs|{(x+i,y+j)for x,y in p.ports for i in range(-2,3) for j in (-1,0,1)}
        snowcaps(p,pic,taken)
        for left,top,right,bottom in bands:
            for y in range(top,bottom,3):
                for x in range(left+((y//2)%2),right,2):
                    k=speckle(x,y,p.salt)
                    cells={(x+i,y+j)for i in (0,1) for j in range(3)}
                    if k%5==0 or cells&taken:continue
                    if any(not p.inside(q) or not p.fixed[q[1],q[0]] for q in cells):continue
                    spruce(pic,x,y,k)
                    taken.update(cells)
        grass(p,pic)
        for r in p.objects:
            x,y=r["at"]
            if p.fixed[y,x]:tooth(pic,p,"glacier",x,y,20+y)
        from .karst import steps
        for flight in flights:
            x,y,r,b=flight
            assert p.dry[y:b+1,x:r+1].all(),flight
            steps(d,*flight)
        for x,y in sorted(p.ports):
            a=next(w for w in p.warps if w["at"]==[x,y])
            facing=a["trigger"]
            if facing=="up":lintel(d,x,y,True,WALLS["rime"])
            else:side_arch(d,x,y,facing,"rime",True,steps=3)
        escarpment(d,p,"glacier")
        return pic
    p.substrate=carve



def snowcaps(p,pic,taken):
    depth=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    d=ImageDraw.Draw(pic)
    # Far slopes have long, sloping snowdrifts. Avoid drawn walkways
    # inside the bank: only the foothold column permits an ascent.
    a=np.array(pic)
    yy,xx=np.indices((p.h*4,p.w*4))
    snow=(np.sin(xx/9+yy/7)+np.sin((xx-yy*.6)/14)+.44*np.cos((xx+yy*2)/8))
    snow+=.29*np.sin((yy-xx*.4)/3)+.17*np.sin(xx/1.7+yy*1.4)
    table=np.array([(125,151,182),(149,177,203),(168,196,217),(188,210,228),(208,227,244)],np.uint8)
    pigment=table[np.searchsorted([-1.8,-.8,.6,1.6],snow)]
    hard=np.repeat(np.repeat(p.fixed,16,0),16,1)
    a[hard,:3]=np.repeat(np.repeat(pigment,4,0),4,1)[hard]
    pic.paste(Image.fromarray(a))
    for x,y in sorted(coords(p.fixed)):
        u=x*16;v=y*16;k=speckle(x,y,p.salt)
        west=x and p.dry[y,x-1];east=x+1<p.w and p.dry[y,x+1]
        front=y+1<p.h and p.dry[y+1,x];back=y and p.dry[y-1,x]
        if depth[y,x]>=2:
            if k%9==0:
                d.line((u+2,v+10,u+7,v+10,u+10,v+8,u+14,v+8),fill="#d9edfa")
                d.line((u+5,v+12,u+9,v+12),fill="#95adc8")
            continue
        if west and east and not (front or back):
            # A continuous spine beside parallel paths, not a series of
            # steps suggesting that one side can cross over to the other.
            d.rectangle((u,v,u+15,v+15),fill="#7796b5")
            d.rectangle((u+3,v,u+12,v+15),fill="#c6daee")
            for i in (0,15):d.line((u+i,v,u+i,v+15),fill="#486183",width=2)
            d.line((u+5,v,u+6,v+6,u+5,v+15),fill="#f0faff",width=3)
            d.line((u+12,v,u+11,v+10,u+12,v+15),fill="#9fb9dc",width=2)
        elif front or back:
            soil=block("glacier",k%23,bool(front),1)
            tile=Image.blend(soil,Image.new("RGB",(16,16),"#b3c6da"),.21)
            pic.paste(tile,(u,v))
            h=2 if front else 6
            d.polygon([(u,v),(u+15,v),(u+15,v+h),(u+9,v+h+k%3),(u+5,v+h),(u,v+h+1)],fill="#d7eafa")
            d.line((u,v,u+15,v),fill="#ffffff",width=2)
            if front:
                d.line((u,v+16,u+15,v+16),fill="#8facce",width=2)
                if k%7==1:
                    for a in [4,7]:
                        d.line((u+a,v+3,u+a,v+4+a//2),fill="#e6faff",width=2)
        elif west or east:
            def pt(i,j):return (u+(i if west else 15-i),v+j)
            d.polygon([pt(0,0),pt(6,0),pt(9,5),pt(7,12),pt(6,15),pt(0,15)],fill="#627b9d")
            d.line([pt(0,0),pt(0,15)],fill="#374d70",width=2)
            d.line([pt(2,0),pt(4,5),pt(2,7),pt(3,15)],fill="#496485",width=2)
            d.line([pt(6,0),pt(8,6),pt(6,9),pt(6,15)],fill="#effaff",width=3)
    # Small chains of bare outcrops. Clusters form along the shoulders of
    # the mountain rather than once per cell in empty space.
    for x,y in sorted(coords((depth==2)|(depth==3)),key=lambda q:q[::-1]):
        k=speckle(x,y,35)
        if k%6 or (x//7+y//4)%3==0 or x+3>=p.w or y<1 or y+1>=p.h:continue
        cells={(i,j)for i in range(x,x+3)for j in range(y-1,y+1)}
        if any(not p.fixed[j,i] or (i,j)in taken for i,j in cells):continue
        ledge(d,x*16+2,y*16+11,"snowbank",k)
        taken.update(cells)


def grass(p,pic):
    # A bank of bent, frosted tips leaves compacted snow visible between
    # the clumps. Deep grass still uses the same encounter cells.
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(p.encounters),key=lambda q:q[::-1]):
        u=16*x;v=16*y
        for i,j in ((4,6),(11,7),(6,14),(14,15)):
            seed=speckle(u+i,v+j,p.salt)
            a=u+i-1;b=v+j
            d.line((a-3,b,a+2,b),fill="#93b5cf",width=2)
            for n in range(3):
                h=3+(seed//(n+1))%3
                z=a+n-1;t=z+(n-1)*2
                d.line((z,b,t,b-h),fill="#45647b",width=2)
                d.line((z,b-2,t,b-h),fill="#658f99",width=2)
                d.point((t,b-h-1),fill="#f8fdff")
