"""Track the galleries through each bend, including the isolated drifts.
Survey lamps are wall fixtures. They leave all movement and drops alone.
"""
from collections import deque
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .plan import adjacent
from .tiles import speckle,surface
from .native import coords
from .underfoot import gallery
from . import estuaries


def trace(p,ground):
    f=ground.copy()
    for x,y in p.ports:
        if p.inside((x,y)):f[y,x]=False
    pts=coords(f)
    for line in p.road_requests:
        trail=[]
        for q in line:
            q=tuple(q)
            if q not in pts:continue
            if not trail:trail.append(q);continue
            previous={trail[-1]:None}
            todo=deque([trail[-1]])
            while todo and q not in previous:
                turn=todo.popleft()
                for step in adjacent(turn):
                    if step in pts and step not in previous:
                        previous[step]=turn
                        todo.append(step)
            if q not in previous:
                if len(trail)>1:yield trail
                trail=[q];continue
            branch=[]
            while previous[q] is not None:
                branch.append(q)
                q=previous[q]
            trail.extend(branch[::-1])
        if len(trail)>1:yield trail


def moisture(p):
    wet=p.wet.repeat(4,0).repeat(4,1)
    depth=ndimage.distance_transform_edt(~wet)
    y,x=np.indices(depth.shape)
    edge=depth+.36*np.sin(.91*x+.48*y)+.57*np.sin(.4*y-.31*x)
    strength=(np.clip(1.-edge/6,0,1)*205).astype("uint8")
    return Image.fromarray(strength).resize((p.w*16,p.h*16),Image.Resampling.BILINEAR)


def pools(p,pic,theme):
    if not p.wet.any():return
    wet=p.wet
    tile=surface("canal" if theme in ("slate","glacier") else "pool",0)
    samples=set(tuple(pixel[:3]) for pixel in tile.getdata())
    a=np.asarray(pic)[:,:,:3]
    area=np.zeros(pic.size[::-1],bool)
    for c in samples:area|=(a==c).all(axis=2)
    area&=wet.repeat(16,0).repeat(16,1)
    if not area.any():return
    levels=estuaries.soundings(p,np.pad(wet,estuaries.PAD,mode="edge"))
    tinted=pic.copy()
    estuaries.paint(tinted,area,levels,0,0,river=True)
    # Some light from the entrance reaches the damp edges.
    mat=np.array(tinted)
    shift=np.clip(1.-levels[area]/4,0.,1.)[:,None]
    mat[area,:3]=np.clip(mat[area,:3]+shift*[2,9,8]-[14,32,21],0,255)
    pic.paste(Image.fromarray(mat))


def mining_light(d,u,v,ink,ore,plate,count):
    if plate:
        d.rectangle((u-10,v-8,u+10,v+6),fill="#4f3845",outline=ink)
        d.line((u-8,v-6,u+8,v-6),fill="#996950",width=2)
        d.line((u-8,v+4,u+8,v+4),fill="#996950",width=2)
        for j in range(count):
            a=u-(count-1)*3+6*j
            d.line((a-2,v-3,a-2,v+2),fill=ore,width=3)
            d.point((a-1,v-3),fill="#fff4cb")
    else:
        d.rectangle((u-3,v-8,u+3,v+7),fill="#504554",outline=ink)
        d.rectangle((u-5,v-6,u+5,v+2),fill="#846364",outline=ink)
        d.rectangle((u-3,v-5,u+3,v),fill=ore,outline=ink)
        d.line((u-2,v-4,u+1,v-4),fill="#e7f9ff")
        d.line((u-1,v+4,u+1,v+4),fill="#ceb480")


def finish(pic,p,theme,field):
    z=int(p.data.get("unova_zone_id",-1))
    electric=z in (195,196,197)
    cut=z in (200,201,202)
    track=215<=z<=228
    cavern=z in (324,325,333,334,335,352,353,354)
    reversal=531<=z<=542
    shrine=z in (604,565,587,590,591,593,594,596) or 609<=z<=613
    lagoon=z in (234,515)
    gallery_mine=506<=z<=508
    relic=503<=z<=505 or z==516
    sinnoh=p.region=="sinnoh" and (p.id in ("sinnoh_gate","sinnoh_oreburgh_gate_b1f","sinnoh_ravaged_path",
        "sinnoh_coronet","sinnoh_mine","sinnoh_oreburgh_mine_b2f") or p.id.startswith(("sinnoh_victory",
        "sinnoh_iron_island_","sinnoh_wayward_cave_","sinnoh_stark_mountain_room_","sinnoh_mt_coronet_")))
    if not (sinnoh or shrine or reversal or electric or cut or track or cavern or relic or gallery_mine or lagoon or z in (203,231,509)):return
    if not hasattr(p,"substrate_floor"):p.substrate_floor=field&~p.wet
    p.treads=list(trace(p,field&~p.wet))
    gallery(pic,p,theme)
    pools(p,pic,theme)
    if sinnoh:
        if p.wet.any():rock_pool(p,pic,theme)
        return
    if lagoon:return
    if z in (203,509,516) or gallery_mine or reversal or shrine:return
    excluded=p.reserved|p.ports|p.arrivals|p.guests|p.interactions
    for w in p.warps:
        x,y=w["at"]
        excluded=excluded|{(x+i,y+j) for j in range(-2,3) for i in range(-2,3)}
    d=ImageDraw.Draw(pic)
    shade="#262339"
    if cut:
        from .quarry import COLORS
        glow=COLORS[z]
    else:glow="#79e8ff" if electric else "#e3ab62" if track else "#9dc8da"
    # Select quiet sections of actual wall, first near the longer walk.
    side=(~field)&np.roll(field,-1,axis=0)
    side[:,0]=side[:,-1]=side[-1,:]=False
    side&=(np.roll(~field,-1,1)&np.roll(~field,1,1))
    trail={q for row in p.treads for q in row}
    candidates=sorted(coords(side)-excluded,key=lambda q:(
        (q[0],q[1]+2) not in trail,speckle(*q,z),q))
    lit=[]
    for x,y in candidates:
        u=x*16+8;v=y*16+7
        if any(abs(x-a)+abs(y-b)<(9 if cut else 13) for a,b in lit):continue
        phase=speckle(x,y,z)
        if cut:
            mining_light(d,u,v,shade,glow,len(lit)%2==0,z-199)
        elif relic:
            mining_light(d,u,v,shade,("#ffc670","#80daf5","#8ff2b8")[z-503],len(lit)%2==1,z-502)
        elif cavern:
            # The old push blocks stay unlit. Coloured glass is mounted on the wall.
            glass={324:"#ffd495",325:"#80dae4",333:"#fde2a7",334:"#ffb466",335:"#96edc9",
                   352:"#e2d8fa",353:"#db9faf",354:"#7ec6eb"}[z]
            mining_light(d,u,v,shade,glass,False,0)
        elif electric:
            # Blue facets grow along veins on the face of solid rock.
            for off,h in ((-6,6),(0,11),(7,8)):
                a=u+off;w=v+phase%3+5
                d.polygon([(a-3,w),(a-2,w-h+2),(a,w-h),(a+3,w-h+3),(a+2,w)],
                          fill="#4675b3",outline=shade)
                d.line((a-1,w-2,a-1,w-h+3,a,w-h+1),fill=glow,width=2)
                d.point((a,w-h+1),fill="#fffddf")
        elif track and z!=228:
            # Survey pennants pick out the two sides of the ascent.
            c="#558299" if z in (219,221,225,227) else "#c26c49"
            d.rectangle((u-8,v-6,u+8,v-2),fill="#7b5144",outline=shade)
            d.polygon([(u-5,v-5),(u+5,v-5),(u+5,v+2),(u,v+7),(u-5,v+2)],fill=c,outline=shade)
            d.line((u-3,v+1,u,v-2,u+3,v+1),fill="#fff1c4",width=2)
        else:
            from .karst import vein
            vein(d,x,y,theme,3)
        lit.append((x,y))


def rock_pool(p,pic,theme):
    """Rippled lap at the foot of a wall, shallower gravel at a landing.
    The foam line, including every little eddy, stays inside a surf tile."""
    from .karst import BEDROCK
    pal=BEDROCK[theme]
    im=np.array(pic)
    mask=np.repeat(np.repeat(p.wet,16,0),16,1)
    wall=np.repeat(np.repeat(p.fixed & ~p.wet,16,0),16,1)
    yy,xx=np.nonzero(mask)
    depth=ndimage.distance_transform_edt(mask)[mask]
    shade=wall[(yy-9).clip(min=0),xx]
    phase=.76*np.sin(.13*xx+.05*yy)+.94*np.sin(.42*xx-.28*yy)+.36*np.cos(.37*xx+.54*yy)
    d=depth+phase
    # Short blue-green shadow of the overhang. Avoid touching the shore
    # or drawing water over the landings of the mountain waterfalls.
    rgb=im[yy,xx,:3].astype(int)
    near=d<8
    rgb[near&(d>=5)] += [3,13,11]
    rgb[shade&(d<9)] = [44,83,108]
    rgb[shade&(d<4)] = [40,65,83]
    rgb[(d<6)&~shade] = [100,171,170]
    rgb[(d<3)&~shade] = [70,116,130]
    edge=((d>=3)&(d<4.3)&~shade)|((d>=7.)&(d<8)&shade)
    rgb[edge&(np.sin(.19*xx-.14*yy)>-.65)] = [156,220,208]
    rgb[depth<=1.0] = [46,62,82]
    im[yy,xx,:3]=np.clip(rgb,0,255)
    pic.paste(Image.fromarray(im))
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(p.wet)):
        if not 0<x<p.w-1 or not 0<y<p.h-1:continue
        z=speckle(x,y,p.salt)
        if z%4:continue
        for i,j in ((0,-1),(-1,0),(1,0),(0,1)):
            if not p.dry[y+j,x+i]:continue
            # Two half-submerged stones on the gravel side of the pool.
            for n,sz in [(0,2),(4,1)]:
                a=x*16+7+i*5+j*(n-1); b=y*16+7+j*5-i*(n-1)
                d.ellipse((a-sz,b-1,a+sz,b+sz),fill=pal[3],outline=pal[2])
                d.line((a-sz+1,b-1,a+1,b-1),fill=pal[5])
                d.line((a-sz,b+sz,a+sz,b+sz),fill="#9cd6c6")
            break
