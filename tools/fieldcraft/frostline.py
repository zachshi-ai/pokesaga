"""The frozen impact basin during the second Unova expedition.

The forest circuit goes clockwise across two one-way lips. The glacier
can also be crossed below the frozen lake, by the tunnel or along its
south rim. The ship, boarding requirements and thaw use the live flags.
"""
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw

from .districts import notice,reopen
from .karst import snug,daylight,lip,steps
from .native import coords
from .outcrops import strata,ICE,EARTH
from .porches import FIR
from .tiles import sprite,speckle,surface


def trail(p):
    # Cut entrances at the two sealed ends of the forest circuit. The
    # low eastern grove has its own through path, below the cave steps.
    reopen(p,(21,51,22,52),(59,28,60,29),(60,30,61,31),(71,36,72,37),
           (65,67,66,68),(66,62,66,65),(34,73,36,73),
           (47,73,50,74),(49,72,50,72))
    # A high approach, under the trees past the northwest clearing.
    p.lane(2,(26,62),(24,60),(21,60),(21,49),(21,48))
    p.lane(1,(19,70),(19,67),(24,67),(26,68))
    p.lane(1,(29,49),(29,50),(24,50),(24,48))
    p.lane(2,(22,46),(22,44),(20,44),(20,39),(21,39),(21,35),
           (26,35),(28,34),(32,34),(37,33),(37,31),(39,30),(40,28),(43,27),(47,27))
    p.lane(1,(32,34),(32,25),(34,25))
    p.lane(1,(32,26),(39,26),(39,25),(43,25),(43,28))
    p.square("trail",(21,48,24,48),(21,46,24,46),(46,26,47,28),(49,26,50,28))
    p.lane(1,(49,27),(51,27),(51,28),(60,28),(62,28))
    p.lane(2,(60,28),(60,33),(66,33),(67,36),(74,36))
    p.lane(1,(69,36),(69,46))
    p.lane(1,(60,54),(66,54),(66,59),(66,68),(64,68),(64,73),(58,73))
    p.lane(1,(32,71),(32,73),(38,73),(38,74),(49,74),(49,71))
    p.lane(1,(72,68),(69,68),(69,70),(67,70),(67,73),(64,73))
    p.linking([(26,78),(21,53),(21,48),(24,48),(29,49)])
    p.linking([(21,46),(20,44),(21,35),(32,34),(32,25),(43,25),(47,26),(47,28)])
    p.linking([(49,26),(49,28),(60,28),(60,33),(69,46),(74,36),(62,22)])
    p.linking([(33,71),(38,73),(49,71),(61,63),(66,54),(64,68),(58,73)])
    # A board in the lee of each bank, off both shortcuts.
    notice(p,24,73,"冰湖西岸\n登船走林子东边的雪道。向东穿过冰洞，或沿南边的山脚绕到对岸。")
    notice(p,31,60,"往北是西岸栈桥。西边的林道可以绕湖一圈，两处矮崖只能顺着箭头跳下。")
    notice(p,60,26,"巨人洞窟的深处就在台阶上方。下山请向东沿着山壁走。")
    snug(p,pad=(5,5,5,4))


def glacier(p):
    trail(p)
    from .relic import start
    start(p,(26,78))
    y,x=np.indices(p.dry.shape)
    r=np.hypot((x-48)/17,(y-49)/21)
    forest=r>1.25+.08*np.sin(x*.8+y*.35)
    core=(x>=43)&(x<=55)&(y>=36)&(y<=60)&p.fixed
    core&=(np.abs(x-49)+np.abs(y-48)<=16)
    core&=~(((x==43)|(x==55))&((y>=58)|(y<=38)))
    # The cut moss path gives way to snow around the impact; the whole
    # approach to the central mooring remains on the same icy ground.
    p.land[:]="snow"
    p.land[forest]="lawn"
    p.land[(r>1.08)&~forest]="drift"
    p.road[(p.road!="")&forest]="trail"
    p.road[(p.road!="")&~forest]="snowpath"
    p.road[(x>=37)&(x<=42)&(y==49)]="frost"
    p.art["field_framing"]={"zoom":1.75}
    # The icefield has an independent encounter table. Preserve every
    # blade on both levels, even if its path isn't the preferred route.
    dark=np.array(p.data["physics"]["dark_grass"],bool)
    p.habitat={(a,b):("shade" if dark[b,a] else "green" if forest[b,a] else "snow")
               for a,b in coords(p.encounters)}
    p.substrate=snowline
    p.depth.append(lambda pic:scenery(p,pic,core,forest))


def scenery(p,pic,core,forest):
    from .ascent import mouth
    from .crater import crystal
    # Frost spreads outwards along joints. The ring is drawn only on
    # real obstructions. A lit shelf around it is the foot of the wall.
    terrain=p.fixed&~core
    mask=terrain.repeat(16,0).repeat(16,1)
    out=np.array(pic)
    y,x=np.nonzero(mask)
    snow,rise=strata(terrain,x,y,0,0,ICE)
    mud,_=strata(terrain,x,y,0,0,EARTH)
    cold=np.clip(5.-np.hypot((x-780)/89,(y-780)/106)+.24*np.sin(x/47)+.21*np.sin(y/31),0,1)
    out[y,x,:3]=np.rint(snow*cold[:,None]+mud*(1-cold[:,None])).astype(np.uint8)
    # Moss grows at the edge of the wood, beyond the steep upper
    # face. The yellow base of the cliff remains visible from below.
    green=(cold<.5)&(rise>25)
    turf=np.asarray(surface("fern"))
    pick=turf[y[green]%16,x[green]%16]
    out[y[green],x[green],:3]=pick
    # The berth must be readable when the ship is gone as well.
    j,i=np.nonzero(core.repeat(16,0).repeat(16,1))
    shade=np.hypot((i-784)/108,(j-767)/226)
    pool=np.empty((len(j),3),dtype=np.uint8)
    pool[:]=(95,145,190)
    bank=shade+.02*np.sin(i/9)+.03*np.cos(j/17)
    for edge,col in [(.55,(104,164,201)),(.78,(144,197,221)),(.92,(178,224,232)),(1.,(205,232,242))]:
        pool[bank>edge]=col
    glint=(j+np.rint(np.sin(i/11+j*.02)*3))%23==2
    pool[glint&((i+3*j)%57<18)]=(225,254,255)
    out[j,i,:3]=pool
    pic.paste(Image.fromarray(out))
    # Trees and glints gather on the plateau. Leave the front edge of
    # cliffs, every lip, and the full width of the character clear.
    d=ImageDraw.Draw(pic)
    canopy=np.zeros_like(mask)
    canopy[y,x]=rise>8.
    for x,y in p.reserved|p.support:
        canopy[y*16:(y+1)*16,x*16:(x+1)*16]=False
    tree,fir=sprite("tree"),sprite(FIR)
    for v in range(327,1328,28):
        for u in range(236,1302,29):
            k=speckle(u,v,32)
            a,b=u+k%8,v+(k//11)%9
            x,y=a//16,b//16
            if not canopy[b,a]:continue
            wood=forest[y,x]
            art=tree if wood else fir
            if k%4 and (wood or k%5==1) and not (595<a<975 and 518<b<1030):
                l,t=a-art.width//2,b-art.height
                if canopy[t:b,l:l+art.width].all():
                    pic.alpha_composite(art,(l,t))
                    canopy[t:b,l:l+art.width]=False
                    continue
            if k%4 or not canopy[b-16:b+2,a-8:a+10].all():continue
            if not wood and k%5<2:crystal(d,a,b,13,k)
            else:
                for dx,dy in ((-3,-1),(1,-6),(5,-1)):
                    d.line((a+dx,b+dy,a+dx+3,b+dy),fill="#927360" if wood else "#849fbe",width=2)
                    d.line((a+dx+1,b+dy,a+dx+3,b+dy),fill="#fad197" if wood else "#ffffff")
            canopy[b-16:b+2,a-8:a+10]=False
    from .windbreaks import highland
    highland(p,pic,~p.fixed,False)
    for w in p.warps:
        if w.get("source_warp","").startswith("ledge_"):
            lip(d,*w["at"],w["trigger"])
    mouth(pic,62,21,hue="#cddff5")
    steps(d,61,24,63,26)
    steps(d,25,75,27,76)
    for i in range(40):
        x=16*(45+speckle(i,3,5)%9)
        y=16*(38+speckle(i,5,11)%20)
        n=speckle(i,11,65)%9+2
        d.line((x-n,y,x,y-n+1,x+n,y-n+2),fill="#d6f1ff" if i%2 else "#fdfdff")
    daylight(d,26,79)
    landing(d)
    gates(d)


def gates(d):
    """Twin stone collars at the two mouths of the tunnel."""
    for x,direction in ((34,1),(48,-1)):
        u=x*16+8+direction*16
        v=71*16+8
        # The arch itself is entirely in the solid bank. Its only
        # step in the lane is the marked mouth in front of the arch.
        d.rectangle((x*16,v-7,x*16+15,v+6),fill="#a9c4d7",outline="#556181")
        for i in range(-4,6,4):
            a=x*16+8+i
            d.line((a,v-6,a,v+5),fill="#f5fbfd")
        def box(a,b,c,e,shade,edge=None):
            l,r=sorted([u+a*direction,u+c*direction])
            d.rectangle((l,v+b,r,v+e),fill=shade,outline=edge)
        box(-7,-12,17,9,"#587498","#283954")
        box(-6,-9,11,6,"#26314a")
        for j in (-11,6):
            box(-9,j,16,j+4,"#88a6c4","#434569")
            box(-8,j,14,j+1,"#effdfe")
        for i in (-8,10):
            box(i,-19,i+5,-9,"#aacee4","#434569")
            box(i-1,-20,i+6,-18,"#effeff")
            box(i+1,-15,i+3,-11,"#fdb34b")
        box(-9,-26,17,-20,"#94bfd3","#465273")
        box(-8,-25,16,-24,"#fafdfd")
        for j in (-3,3):
            for offset,color,h in [(0,"#93f2ff",0),(-16,"#344667",1),(-16,"#fafef3",0)]:
                a=u+(j+offset)*direction
                d.line([(a,v-4+h),(a+3*direction,v-1+h),(a,v+2+h)],fill=color,width=2)


def snowline(p,pic):
    """Loose powder across the outer woodland trails, compacted blue
    tracks inside the ring. The edge runs through tiles in both axes."""
    im=np.array(pic)
    im[:,:,3]=255
    dry=p.dry&~(p.step|p.encounters)
    j,i=np.nonzero(dry.repeat(16,0).repeat(16,1))
    r=np.hypot((i-776)/272.,(j-792)/336.)
    r+=.047*np.sin(i/26+j/54)+.032*np.sin(j/13)+.01*np.cos(i/4+j/7)
    # Only blend where the trail crosses the snow line. Keep the
    # edges of the hand-laid tunnel stones for the late drawing pass.
    white=np.clip(6.5-r*4.7,0,1)
    mix=((j*11+i*3+j*i)%31)<4
    white=np.maximum(0,np.minimum(1,white+.11*(mix-.5)*((white>0)&(white<1))))[:,None]
    packed=(p.road!="")&dry
    contours=ndimage.gaussian_filter(packed.repeat(4,0).repeat(4,1).astype(np.float32),1.26)
    road=contours[j//4,i//4]>.425+.038*np.sin(i/6+j/4)+.025*np.sin(j/5)
    for use,warm,cold in ((road,"trail","snowpath"),(~road,"lawn","snow")):
        a,b=i[use],j[use]
        l=np.asarray(surface(warm))[b%16,a%16]
        h=np.asarray(surface(cold))[b%16,a%16]
        c=white[use]
        im[b,a,:3]=np.rint(l*(1-c)+h*c).astype(np.uint8)
    return Image.fromarray(im)


def landing(d):
    """Plank grain, bollards and the two guiding fins. Leave the
    threshold itself for the ship overlay and the active pier."""
    a,b,v=39*16,42*16-1,49*16
    d.rectangle((a,v-3,b,v+18),fill="#404057")
    for x in range(a+1,b-1,5):
        d.rectangle((x,v-2,x+3,v+17),fill="#a36b4c")
        d.line((x,v-2,x,v+17),fill="#f8c886")
        d.line((x+1,v+3,x+1,v+5+x%6),fill="#754b4f")
    for y in (v-4,v+18):
        d.line((a-3,y,b,y),fill="#504256",width=3)
        d.line((a-3,y-1,b,y-1),fill="#ffcf92")
        for x in (a+6,b-6):
            d.rectangle((x-2,y-6,x+2,y),fill="#866047",outline="#3e3a50")
            d.rectangle((x-3,y-8,x+3,y-5),fill="#ffd77e",outline="#514662")
            d.line((x-1,y-8,x+1,y-8),fill="#fffaca")
