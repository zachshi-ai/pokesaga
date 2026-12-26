"""Tread, riser and short abutments in the material of their surrounding path."""
from PIL import Image,ImageDraw
from .tiles import WET,GRASS,STONE,speckle

STONEWORK={
    "ledge":("#59423e","#865844","#ae7450","#d39d67","#f0c58a","#ffdc9e"),
    "sand":("#754f45","#a36850","#c38659","#e8b870","#f7d59a","#ffe6ad"),
    "garden":("#484443","#6f5a4e","#946e53","#bd9060","#e7bc81","#f6d899"),
    "cave":("#412e3b","#5c4149","#815855","#a67660","#d49a72","#ebbb87"),
    "slate":("#454452","#626074","#888593","#aba5a4","#cdc7bc","#f4eddb"),
    "light":("#624e4f","#896761","#b08e7a","#c7a890","#e5caab","#ffebc3"),
    "ice":("#455272","#677894","#8da4bb","#b8cbd8","#d1e3ea","#effcfc"),
    "timber":("#482f37","#6c4840","#995b40","#c68151","#e6a162","#f8d188")
}


def style(p):
    if p.path=="snowpath" or p.base in ["snow","drift","snowbank"]:return "ice"
    if getattr(p,"strata","")=="sea":return "slate"
    if hasattr(p,"strata") or p.path=="mist":return "cave"
    if p.path in ["quay","basalt","pavers","slate","frost"]:return "slate"
    if p.path in ["sandstone","limestone","promenade","brick"]:return "light"
    if p.path in ["shell","dunes","dust"]:return "sand"
    if p.path in ["plank","teak","ash"] or p.id in ["alola_brooklet","alola_mahalo_bridge"]:return "timber"
    return "garden" if p.base in GRASS|{"bank"} else "ledge"


def flight(p,im,l,t,r,b,across):
    # Draw front-to-back, then transpose. The inner width of every file
    # stays clear. Corners and side supports stay inside the stairs.
    if (l,t,r,b,int(across)) not in p.flights:return
    key=style(p)
    low,ink,mid,stone,lit,high=STONEWORK[key]
    w=(b-t+1 if across else r-l+1)*16
    h=(r-l+1 if across else b-t+1)*16
    pic=Image.new("RGB",(w,h),low)
    pen=ImageDraw.Draw(pic)
    count=max(3,round(h/(7 if key=="timber" else 6)))
    for i in range(count):
        y=i*h//count
        z=(i+1)*h//count-1
        pen.rectangle((2,y,w-3,z),fill=stone)
        pen.line((3,y,w-4,y),fill=high)
        pen.line((3,y+1,w-4,y+1),fill=lit)
        pen.line((2,z-1,w-3,z-1),fill=mid)
        pen.line((2,z,w-3,z),fill=ink)
        for a in range(3,w-5,7):
            seed=speckle(a+l,i+t,p.salt)
            if seed%3:pen.line((a,y+2,min(a+seed%4,w-4),y+2),fill=lit)
            if seed%11==0 and key!="timber":
                pen.line((a,y,a,z-1),fill=mid)
                pen.line((a+1,y,a+2,y),fill=stone)
        if key=="timber":
            for x in (7,w-8):pen.point((x,y+2),fill=low)
    for s in (0,w-5):
        pen.rectangle((s,0,s+4,h-1),fill=ink,outline=low)
        pen.rectangle((s+1,1,s+3,h-3),fill=mid)
        pen.line((s+2,2,s+2,h-4),fill=lit)
        for j in (0,h-6):
            a=0 if not s else w-6
            pen.rectangle((a,j,a+5,j+5),fill=ink,outline=low)
            pen.rectangle((a+1,j+1,a+4,j+3),fill=lit)
            pen.line((a+1,j+1,a+3,j+1),fill=high)
        if key=="ice":
            for j in range(3,h-4,9):
                pen.line((s+1,j,s+2,j+2,s+4,j+3),fill=high,width=2)
    if across:pic=pic.transpose(Image.Transpose.TRANSPOSE)
    im.paste(pic,(l*16,t*16))

    d=ImageDraw.Draw(im,"RGBA")
    # Each flight rests on a stone footing. Its sides meet the true bank
    # geometry prepared below. The short side shadows stay on dry tiles.
    for side in (-1,1):
        for j in range(h):
            for i in range(1,5):
                u=(0 if side<0 else w-1)+i*side
                a,bx=(l*16+j,t*16+u) if across else (l*16+u,t*16+j)
                pt=(a//16,bx//16)
                if p.inside(pt) and p.terrain(pt) not in WET and pt not in p.interactions:
                    d.point((a,bx),fill=(45,31,38,(6-i)*14))

    # A shaded toe gives an exposed step depth even between two doors.
    bx=(r+1)*16 if across else l*16
    by=t*16 if across else (b+1)*16
    for i in range(4):
        for j in range(1,w-1):
            x=bx+(i if across else j)
            y=by+(j if across else i)
            if x>=im.width or y>=im.height:continue
            if p.terrain((x//16,y//16)) in WET:continue
            d.point((x,y),fill=(50,34,33,83-i*20))


def build(p):
    """Connect the ends of each retaining course to a bank if there is
    room for it. A flat intersection stays at grade. No usable destination
    may be severed, even with the entire cast present or on a roads-only walk.
    """
    if p.indoor or not p.flights:return
    from .plan import adjacent
    import numpy as np
    from scipy import ndimage
    def xy(points):
        return tuple(zip(*[(y,x) for x,y in points]))
    safe=(p.reserved|p.landings|p.seat_access|p.cover|p.habitat.keys()|p.accents.keys()|p.deck)
    for x,y in (p.run_up|p.doorsteps|p.interactions|p.cast|p.warpcells|p.seat_access):
        safe.update(adjacent((x,y)))
    # Do not change a road leading to a hidden trigger, bridge or shop.
    for x,y,last,v,mat in p.spans:
        for n in (y if v else x,last):
            for dx in range(-2,3):
                for dy in range(-2,3):safe.add(((x if v else n)+dx,(n if v else y)+dy))
    walkable=(p.tiles==0)|(p.tiles==11)
    for x,y in p.warpcells|p.cast:walkable[y,x]=False
    def same(mask,cut):
        touched={q for pt in cut for q in adjacent(pt) if p.inside(q) and q not in cut and mask[q[1],q[0]]}
        if len(touched)<2:return True
        local=mask.copy()
        local[xy(cut)]=False
        # A disconnected approach to a one-way gate should never be
        # merged into this calculation by a future change to that gate.
        group=ndimage.label(local)[0][xy(touched)]
        return group.min()==group.max()

    def safe_cut(cut):
        if cut & safe:return False
        return same(walkable,cut) and same(walkable&(p.road!=""),cut)
    saved=[]
    disabled=[]
    key=style(p)
    material={"ice":"snowbank","cave":"crag","sand":"chalk","ledge":"bluff",
              "garden":"bank","timber":"bank","slate":"crag","light":"chalk"}[key]
    settlement=key in {"light","slate"} and p.buildings
    for flight in p.flights:
        l,t,r,b,across=flight
        size=(r-l+1 if across else b-t+1)
        def extension(n,s,d):
            if across:return l+n,(t-d if s<0 else b+d)
            return (l-d if s<0 else r+d),t+n
        existing=0
        for side in (-1,1):
            existing+=int(any(p.inside(q) and p.tiles[q[1],q[0]] in (1,2)
                             for q in [extension(j,side,1) for j in range(size)]))
        if existing==2:
            saved.append(flight);continue
        arms=[]
        if not settlement:
            for row in sorted(range(size),key=lambda n:abs(n-(size-1)/2)):
                ends=0;cut=set()
                for side in (-1,1):
                    along=[]
                    for d in range(1,6):
                        q=extension(row,side,d)
                        if not p.inside(q) or p.tiles[q[1],q[0]] in (1,2):
                            ends+=1
                            break
                        if q in safe or p.tiles[q[1],q[0]]!=0:
                            if q in p.habitat or q in p.accents or q in p.cover:ends+=1
                            break
                        along.append(q)
                    if len(along)>=2 or (len(along)==1 and existing):cut.update(along[:4])
                if cut and ends and safe_cut(cut):
                    arms.append((ends,len(cut),cut))
        if arms:
            _,_,cut=max(arms,key=lambda e:e[:2])
            for x,y in cut:
                p.land[y,x]=material
                p.road[y,x]=""
                p.tiles[y,x]=1
                walkable[y,x]=False
                p.hard.add((x,y))
            saved.append(flight)
        elif existing or settlement or p.path in ("promenade","quay","sandstone","slate"):
            saved.append(flight)
        else:
            # No elevation change across intersecting trails.
            disabled.append(flight)
            p.road[t:b+1,l:r+1]=p.path
    p.flights=saved
    p.level_crossings=disabled
    if saved:p.data["stairways"]=saved
    else:p.data.pop("stairways",None)
