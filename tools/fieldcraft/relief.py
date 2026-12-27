"""Finer terrain at the edge of a route. Only the surface is decorated.
No placement here can change the collision or add an interactive object.
"""
from PIL import ImageDraw,Image
import numpy as np
from .shore import ocean
from .tiles import STONE,WET,LOOSE,GRASS,sprite,speckle,surface


def path_corner(p,im,x,y):
    if p.terrain((x,y)) not in GRASS|{"drift","snow","sand","marl","meadow","limestone","dust","cave"}:
        return
    for dx,dy in ((1,1),(-1,1),(-1,-1),(1,-1)):
        k=p.road[y,x+dx]
        if k not in LOOSE or p.road[y+dy,x]!=k or p.road[y+dy,x+dx]!=k:continue
        # Round the inside of a bend in the same local material as both roads.
        tile=surface(k)
        for j,width in enumerate((6,4,2,2,1,1)):
            u,v=0 if dx<0 else 16-width,j if dy<0 else 15-j
            im.paste(tile.crop((u,v,u+width,v+1)),(x*16+u,y*16+v))


def ledge(draw,x,y,tone,variant):
    """Draw a second escarpment on wide cliff tops; vary the ridge silhouette."""
    base,shadow,face,light,cap=STONE[tone]
    width=26+variant%18
    h=12+variant%10
    def poly(coords,color):
        draw.polygon([(x+u,y+v) for u,v in coords],fill=color)
    def line(coords,color):
        draw.line([(x+u,y+v) for u,v in coords],fill=color)
    w=width//2
    poly([(0,1),(5,-6),(13,-9),(w,-h),(w+6,-h+2),(width-7,-6),(width,-2),(width-2,2),(w,4)],shadow)
    poly([(2,0),(7,-5),(w,-h+1),(w+3,-h+3),(width-11,-6),(width-8,0),(w+2,-3),(w,1),(12,-2)],face)
    poly([(2,-3),(7,-9),(13,-11),(w-1,-h-2),(w+5,-h+1),(width-5,-8),(width,-4),
          (width-7,-5),(w+5,-7),(w+7,-4),(w-1,-7),(9,-4)],light)
    if tone in ("snowbank","icewall"):
        poly([(4,-6),(11,-11),(15,-12),(w-1,-h-3),(w+10,-11),(width-6,-9),
            (width,-5),(width-8,-7),(w+7,-8),(w+9,-5),(w,-10),(w-4,-7),(11,-6)],"#fbfdff")
    else:
        line([(7,-8),(12,-9),(w,-h-1),(w+9,-9)],cap)
    line([(5,1),(13,3),(20,3)],face)
    line([(width-10,1),(width-7,1),(width-5,0)],base)


def copse(p,im,blocked):
    """Close canopy over a raised, impassable bank, staggered by row.
    Leave the full cliff rim exposed at path level and gaps for the view."""
    from .wayside import woodland
    for y in range(0,p.h-3,2):
        start=((y//2)+p.salt)%2
        for x in range(start,p.w-1,2):
            if p.terrain((x,y))!="bank":continue
            if any(p.terrain((u,v))!="bank" or (u,v) in blocked
                   for u in (x,x+1) for v in (y,y+1,y+2,y+3)):continue
            v=speckle(x//6,y//5,p.salt)
            if v%5==0 and speckle(x,y,p.salt)%3:continue
            species=woodland(p,"tree",x+1,y+2)
            art=sprite(species)
            dy=speckle(x,y,p.salt)%11 if species!="tree" else 0
            im.paste(art,(x*16,y*16+dy),art)


def footfall(p,im):
    """A side track meets a sandy trunk in the same local soil.
    Interpolate only the ochre tint. Never smooth outlines, rock, turf
    or bridge pixels. Evaluate weights *inside* the connected paths,
    ignoring trails on the far side of banks and retaining walls.
    """
    dark=p.road=="dirt"
    bright=p.road=="trail"
    if not dark.any() or not bright.any():return
    walk=dark|bright
    cross=(dark[1:]&bright[:-1])|(bright[1:]&dark[:-1])
    vertical=(dark[:,1:]&bright[:,:-1])|(bright[:,1:]&dark[:,:-1])
    if not cross.any() and not vertical.any():return
    # Diffuse pigment on a quarter-tile grid, reflecting at the shoulder.
    ys,xs=np.where(walk)
    l,t,r,b=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    def expand(q):return np.repeat(np.repeat(q[t:b,l:r],4,axis=0),4,axis=1)
    weight=np.pad(expand(dark).astype(np.float32),1)
    land=np.pad(expand(walk),1)
    east=land[:,1:]&land[:,:-1]
    south=land[1:]&land[:-1]
    for _ in range(12):
        ex=np.diff(weight,axis=1)*east*.22
        sy=np.diff(weight,axis=0)*south*.22
        weight[:,1:]-=ex
        weight[:,:-1]+=ex
        weight[1:]-=sy
        weight[:-1]+=sy
    mix=weight[1:-1,1:-1].reshape(b-t,4,r-l,4).transpose(0,2,1,3)
    y,x=np.mgrid[:16,:16]
    edge=np.asarray(surface("trail"),dtype=np.int16)-np.asarray(surface("dirt"),dtype=np.int16)
    # Discrete swatches with short, non-repeating pairs of dust specks.
    for j,i in zip(*np.where((mix.min((2,3))<.982)&(mix.max((2,3))>.018))):
        a=(i+l)*16;c=(j+t)*16
        tile=np.asarray(im.crop((a,c,a+16,c+16)),dtype=np.int16)
        mask=(tile[:,:,0]>tile[:,:,1])&(tile[:,:,1]>tile[:,:,2]+8)
        q=mix[j,i]
        dust=(((x//2+7*i)*713+(y//2+19*j)*347+(x*y+i*j)*13)%97-48)/575
        tone=np.clip(np.rint(6*(q[y//4,x//4]+dust)),0,6)/6
        delta=np.rint((dark[t+j,l+i]-tone)[:,:,None]*edge).astype(np.int16)
        tile[mask]+=delta[mask]
        im.paste(Image.fromarray(np.clip(tile,0,255).astype(np.uint8)),(a,c))


def finish(p,im):
    softened=None
    if not p.indoor:
        from .shoulders import rolling
        softened=rolling(p,im)
        if hasattr(p,"kerb"):
            from .woven_streets import kerb
            a,b=p.kerb
            ground=np.where(p.road=="",p.land,p.road)
            eligible=p.dry&~p.encounters
            zone=kerb(p,im,(ground==a)&eligible,(ground==b)&eligible,a,b)
            if zone is not None:softened=zone if softened is None else softened|zone
        footfall(p,im)
        if hasattr(p,'strata'):
            from .seams import rock_faces
            rock_faces(p,im,p.strata)
        ocean(p,im)
        from . import parapets
        parapets.render(p,im)
    draw=ImageDraw.Draw(im,"RGBA")
    fixed=p.cover|p.reserved|p.habitat.keys()
    planted=set()
    for y in range(1,p.h-1):
        for x in range(1,p.w-1):
            k=p.terrain((x,y))
            v=speckle(x,y,p.salt)
            u,z=x*16,y*16
            if not p.is_lane((x,y)) and (softened is None or not softened[y,x]):
                path_corner(p,im,x,y)
            if (x,y) in fixed or (hasattr(p,"strata") and k in ("crag","icewall","bluff")):continue
            if k=="snowpath":
                # Slender alternating prints on the travelled centre, not a tile pattern.
                vertical=p.road[y,x-1]==k==p.road[y,x+1] and p.road[y-1,x]==p.road[y+1,x]==k
                if vertical and v%5==1:
                    for j in range(3):
                        a=u+(6 if j%2==0 else 10)
                        b=z+1+j*6
                        draw.line((a,b-1,a,b+1),fill="#91adb8",width=2)
                        draw.line((a,b+2,a+1,b+2),fill="#cedee6")
                continue
            if k in ("snow","drift","ice") and v%5==0:
                anchor=z+6+(v//64)%6
                draw.line((u+2,anchor,u+8,anchor,u+11,anchor-2,u+14,anchor-2),fill=(110,148,180,77))
                draw.line((u+3,anchor-1,u+7,anchor-2,u+11,anchor-3),fill=(255,255,255,223))
                continue
            if k not in ("bank","snowbank","bluff","crag","chalk","icewall") or x+2>=p.w:continue
            if p.terrain((x,y+1))!=k:
                if p.terrain((x,y+1)) not in WET|STONE.keys():
                    draw.rectangle((u,z+16,u+15,z+18),fill=(43,48,63,43))
                    draw.line((u,z+19,u+15,z+19),fill=(43,48,63,25))
                continue
            if k=="bank" or (x,y) in planted or v%11>=3:continue
            forest=k=="snowbank" and (v//11)%9<4 and p.id!="crown_ice_temple"
            span=2 if forest else 3
            room={(xx,yy) for xx in range(x,x+span) for yy in range(y-1,y+2)}
            if any(p.terrain(cell)!=k or cell in fixed or cell in planted for cell in room):continue
            if forest:
                from .street_details import sheet
                from . import wayside_plants
                art=sheet("snowtree","frost" if v%3 else "twilight")
                im.paste(art,(u-1,z-13),art)
                planted.update(room)
            else:
                ledge(draw,u+2,z+7+(v//64)%6,k,v//33)
                planted.update(room)

    if not p.indoor:
        undergrowth(p,im)
        copse(p,im,fixed|p.accents.keys())
        cast_shadows(p,im)

def undergrowth(p,im):
    """Low relief along the edge of each path, outside the walk line.
    These marks must never resemble encounter grass or an interactive item.
    """
    draw=ImageDraw.Draw(im,"RGBA")
    skip=p.cover|p.reserved|p.hard|p.habitat.keys()|p.accents.keys()
    for y in range(1,p.h-1):
        for x in range(1,p.w-1):
            if (x,y) in skip or p.is_lane((x,y)):continue
            k=p.terrain((x,y))
            if k not in GRASS|{"dust","sand","marl","quartz","limestone","cave"}:continue
            n=speckle(x,y,p.salt)
            # Bands of low flowers and scattered shell chips. Skip patches with
            # a busy foreground. Clusters vary in length, colour and density.
            edges=[(dx,dy) for dx,dy in ((0,-1),(1,0),(0,1),(-1,0)) if p.is_lane((x+dx,y+dy))]
            cluster=speckle(x//4,y//3,p.salt+4)
            if (not edges and cluster%7>1) or n%11>=(5 if edges else 3):continue
            dx,dy=edges[n%len(edges)] if edges else (0,0)
            u=x*16+6+n//8%5+dx*3
            v=y*16+7+n//64%4+dy*3
            if k in GRASS:
                dark=k in ("pine","shadow","fern")
                stem="#39634c" if dark else "#459876"
                leaf="#82b86d" if dark else "#99d78d"
                bud=("#f7c16d","#f8e8ba","#f4a2a4","#fff1be")[cluster//17%4]
                for i in range(2+int(n%8==0)):
                    a=u-2+3*i
                    b=v+(n//8**(i+1))%3
                    draw.line((a-1,b-1,a,b+1,a+1,b-1),fill=stem)
                    draw.point((a-1,b-2),fill=leaf)
                    if n%4==2 and i==1:
                        draw.rectangle((a-1,b-3,a+1,b-2),fill=bud)
                        draw.point((a,b-4),fill="#fffae6")
            elif k in ("sand","dust"):
                draw.line((u-3,v+2,u+1,v+2),fill=(155,100,68,115))
                draw.line((u-2,v+1,u,v+1),fill="#fff3c8")
                draw.point((u-1,v),fill="#fff7e0")
                draw.point((u+3,v-2),fill="#cd9453")
            else:
                for i,j in ((0,0),(4,-2),(-2,2)):
                    draw.rectangle((u+i-1,v+j,u+i+1,v+j+1),fill=(58,45,53,112))
                    draw.line((u+i-1,v+j-1,u+i,v+j-1),fill=(255,236,199,139))


def cast_shadows(p,im):
    """Short ground shadows, with the same light direction as the facade feet."""
    draw=ImageDraw.Draw(im,"RGBA")
    for key,x,y,(ax,ay) in p.props:
        name=key.split("/")[-1].split(".")[0]
        if not name.startswith("grove_") and name not in ("tree","palm","snowtree","mushwood","berry","streetlamp","bench",
                "crate","boulder","sign","stone_arch","cairn","barrier","bamboo","cactus",
                "tent","sunflower","camp","beach_umbrella","standing","driftwood"):continue
        art=getattr(p,"sheets",{}).get(key) or sprite(key)
        l,t,r,b=art.getbbox()
        u=x*16+8-ax+(l+r)//2
        v=y*16+16-ay+b
        width=r-l
        extent=max(1,min(12,(b-t)//5))
        radius=max(3,width//3)
        draw.ellipse((u-radius+extent,v-extent//2,u+radius+extent,v+extent//2),fill=(45,49,68,55))
        draw.ellipse((u-radius//2,v-3,u+radius//2+3,v+1),fill=(45,49,68,74))
