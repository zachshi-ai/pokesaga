"""Continuous curbs and planting beds for the five harbour streets.

The sides of the buildings, planting beds, navigable pavement, and
the secondary entrances are four distinct, disjoint areas. Cut the
gardens to the actual setbacks, including 1-cell side vestibules.
"""
from PIL import Image,ImageDraw
from .tiles import speckle,surface
from .districts import support,reopen
from .nursery import FOLIAGE
from .plan import cells


def setbacks(p,number):
    p.rear_court=set()
    if number==31:
        # A disconnected fragment of a different courtyard remained
        # behind the east building. This is not a second walkable yard.
        holes={(x,y) for x,y in cells(24,59,31,62) if p.dry[y,x]}
        assert len(holes)==30
        support(p,holes)
        p.rear_court=holes
        p.data["street_refuges"]=[[x,y,22,y] for x,y in sorted(holes)]
        # Clear the spur above the two paths around the east garden.
        reopen(p,(23,39,23,39),(24,39,24,39),(25,43,25,43))
    elif number==32:
        p.spawn=(13,17)
        p.data["spawn"]=list(p.spawn)
    elif number==34:
        # The bench is approached from the path by the flower beds.
        reopen(p,(23,25,23,25),(24,27,24,27),(24,43,24,43),(23,50,23,51),(24,53,24,53))
    elif number==35:
        # The alley's open turn could not be seen behind an iron post.
        reopen(p,(18,45,18,45))


def blossom(d,x,y,c):
    shade,main=blossoms[c]
    d.ellipse((x-2,y-1,x+2,y+2),fill=shade)
    d.line((x-2,y,x+2,y),fill=main,width=2)
    d.line((x,y-2,x,y+2),fill=main,width=2)
    d.point((x,y),fill="#ffce48")
    d.point((x-1,y-1),fill="#fff8cf")


blossoms=(("#963553","#ff6b7f"),("#73657a","#fff5b5"),("#664b98","#ab93f0"),
          ("#943f61","#fa9aca"),("#ad5743","#ffa24c"))
stone=("#4e5863","#858278","#c1b59c","#ffefcb")
slate=("#434b61","#636579","#93959c","#d5cabe")


def curb(d,spots,x,y,colors):
    """An uninterrupted raised stone edge; no grid lines between bushes."""
    u,v=x*16,y*16
    dark,mid,cap,light=colors
    left=(x-1,y) not in spots;right=(x+1,y) not in spots
    up=(x,y-1) not in spots;down=(x,y+1) not in spots
    for yes,a,t,b,z,dx,dy in [(left,u,v,u,v+15,1,0),(right,u+15,v,u+15,v+15,-1,0),
                        (up,u,v,u+15,v,0,1),(down,u,v+15,u+15,v+15,0,-1)]:
        if not yes:continue
        layers=(dark,mid,cap,light,dark) if dy==-1 else (dark,light,cap,dark)
        for i,c in enumerate(layers):
            d.line((a+dx*i,t+dy*i,b+dx*i,z+dy*i),fill=c)
        if dx:d.line((a+dx,t+9,a+dx*2,t+9),fill=mid)
        if dy:d.line((a+9,t+dy,a+9,t+dy*(len(layers)-2)),fill=mid)
    for sx in (-1,1):
        for sy in (-1,1):
            if (x+sx,y+sy) in spots:continue
            a=u+(15 if sx>0 else 0);b=v+(15 if sy>0 else 0)
            if (x+sx,y) not in spots or (x,y+sy) not in spots:continue
            d.rectangle((a-3*(sx>0),b-3*(sy>0),a+3*(sx<0),b+3*(sy<0)),fill=cap,outline=dark)


def round_tree(d,x,y,kind,berry):
    tones=["#"+ink for ink in FOLIAGE[kind]]
    d.ellipse((x-12,y+8,x+12,y+15),fill="#355036")
    d.rectangle((x-3,y,x+3,y+13),fill="#9e6b45",outline="#473745")
    d.line((x-2,y,x-2,y+12),fill="#efb466")
    d.ellipse((x-13,y-14,x+13,y+7),fill=tones[1],outline=tones[0])
    for i,(u,v,r) in enumerate([(0,0,8),(-9,0,5),(8,-1,6),(-3,-5,7),(9,-8,5),(-8,-8,6),(3,-10,7),(-2,-13,5)]):
        a=x+u;b=y+v
        d.ellipse((a-r,b-r,a+r,b+r),fill=tones[1],outline=tones[0])
        d.ellipse((a-r+1,b-r+1,a+r-1,b+1),fill=tones[2])
        d.line((a-2,b-r+1,a+1,b-r+1),fill=tones[3])
        if berry and i in (2,4,5,7):blossom(d,a-1,b-1,berry)


def planters(pic,p,west,east,top,n):
    d=ImageDraw.Draw(pic)
    garden={(x,y) for y in range(top+1,63) for x in range(west+1,east)
            if p.fixed[y,x] and (x,y) not in p.support and (x,y) not in p.reserved}
    garden.update((x,y) for x,y in p.rear_court if x<east)
    # Shade along the wall and brighten the sidewalk across the street.
    if n==35:
        alley(pic,garden)
        return
    tree_kind,leaf,hue={31:("juniper","bay",4),32:("spruce","juniper",1),
                        33:("bay","juniper",3),34:("beech","juniper",2)}[n]
    dark,body,light,tip=["#"+ink for ink in FOLIAGE[leaf]]
    for x,y in sorted(garden):
        u=x*16;v=y*16
        d.rectangle((u,v,u+15,v+15),fill=dark)
        seed=speckle(x,y,n)
        for j in range(4):
            a=u+4+(j%2)*7+seed%3;b=v+4+(j//2)*6+speckle(j,x,y)%3
            d.ellipse((a-5,b-4,a+4,b+4),fill=body)
            d.line((a-3,b-1,a-1,b-3,a+2,b-2),fill=light,width=2)
            d.line((a-3,b-2,a-2,b-2),fill=tip)
        if (x*3+y//2+n)%7 in (2,3):
            for dx,dy in [(6,5),(11,9),(6,12)]:blossom(d,u+dx,v+dy,hue if seed%4 else (hue+1)%5)
    for x,y in sorted(garden):
        curb(d,garden,x,y,slate if n in (32,34) else stone)
    for side in (-1,1):
        span=(west+1,west+2) if side==-1 else (east-2,east-1)
        for y in range(top+2+(side>0)*2,62,5 if n!=33 else 6):
            if not cells(span[0],y-1,span[1],y+1)<=garden:continue
            round_tree(d,span[1]*16,y*16+8,tree_kind,hue if n==33 else None)


def alley(pic,area):
    """Service alleys have eaves, storm drains and pipes, not green borders."""
    d=ImageDraw.Draw(pic)
    for x,y in sorted(area):
        u=x*16;v=y*16
        d.rectangle((u,v,u+15,v+15),fill="#454254")
        for i,ink in enumerate(["#292a41","#514757","#655162","#866a6b"]):
            d.line((u,v+i*4,u+15,v+i*4),fill=ink)
        d.line((u+(8 if y%2 else 4),v,u+(8 if y%2 else 4),v+3),fill="#312f45")
        outside=1 if x<16 else -1
        if (x+outside,y) not in area:
            a=u+8
            d.rectangle((a-4,v,a+4,v+15),fill="#49465a")
            d.rectangle((a-2,v,a+2,v+15),fill="#8c8590")
            d.line((a-1,v,a-1,v+15),fill="#beb7ae")
            if y%3==1 or (x,y+1) not in area or (x,y-1) not in area:
                d.rectangle((a-5,v+4,a+5,v+9),fill="#827586",outline="#302c40")
                d.line((a-3,v+5,a+3,v+5),fill="#b3a6a6")
                for j in (-3,3):d.point((a+j,v+7),fill="#463249")
        if (x,y+1) not in area:
            d.rectangle((u,v+12,u+15,v+15),fill="#968589",outline="#413844")
        if (x,y-1) not in area:d.line((u,v+1,u+15,v+1),fill="#b2a7a7",width=2)

def weave(d,spots,threads):
    dark,mid,pale=threads
    for x,y in sorted(spots):
        u=x*16;v=y*16
        for dx,dy in ((-1,0),(1,0),(0,1),(0,-1)):
            if (x+dx,y+dy) in spots:continue
            a,b=u+15*(dx==1),v+15*(dy==1)
            for i,c in enumerate((dark,pale,mid,dark)):
                l=a-i*dx;t=b-i*dy
                d.line((l,t,l+abs(dy)*15,t+abs(dx)*15),fill=c)
            if dy and x%2==0:
                d.line((a+7,b-dy,a+7,b-2*dy),fill=dark)
            if dx and y%2==0:
                d.line((a-dx,b+7,a-2*dx,b+7),fill=dark)


def walkway(pic,p,west,east,top,n,entrances):
    """Inlays break only at side streets. Each chamber of a promenade
    runs as a continuous ribbon from one compass rose to the next.
    """
    d=ImageDraw.Draw(pic)
    area=cells(west+1,top+1,east-1,62)
    plaza=set();stripes=set()
    accents={31:("quay","promenade"),32:("promenade","quay"),33:("promenade","rose"),
             34:("quay","promenade"),35:("brick","pavers")}
    route,court=accents[n]
    if n in (31,34):
        stripes=cells(13,18,18,61)|cells(9,17,18,19)|cells(9,60,18,62)
        for x,y,sign,_ in entrances:
            plaza|=cells(12,y-3,19,y+2)
            stripes|=cells(min(16,x),y-1,max(16,x),y+1)
    elif n in (32,33):
        stripes=cells(14,top+1,17,62)|cells(13 if n==32 else 12,17,17,19)|cells(12,60,17,62)
        if n==32:plaza=cells(12,34,19,38)|cells(12,41,19,45)
        else:plaza=cells(12,37,19,43)
        for x,y,sign,_ in entrances:plaza|=cells(min(x,16),y,max(x,16),y)
    else:
        stripes=cells(15,30,17,62)|cells(13,60,16,62)|cells(17,46,20,46)
    # No bright stone under shrubs; courtyard and side paving run under
    # furniture until the outer curb. Leave flower pixels and lawn intact.
    keep=stripes|plaza
    for x,y in sorted(area):
        if p.land[y,x]=="lawn" and (x,y) not in keep:continue
        k=court if (x,y) in plaza else route if (x,y) in stripes else "pavers"
        pic.paste(surface(k,speckle(x,y,n)%6),(x*16,y*16))
    if n!=35:
        weave(d,stripes|plaza,("#88796a","#d9b578","#fff4c7") if n in (32,33)
             else ("#6d7f89","#9babae","#eff2cf"))
        for x,y,side,color in entrances:
            a=x-side
            u,v=a*16,y*16
            d.rectangle((u,v,u+15,v+15),fill=color,outline="#6b5550")
            d.line((u+1,v+2,u+14,v+2),fill="#fdd890")
            d.line((u+1,v+13,u+14,v+13),fill="#fdd890")
        if n==32:
            # Compass points for the two opposite shop windows.
            for y in (36,43):disc_inset(d,16*16,y*16+8,14 if y==36 else 19)
        if n==33:
            for y in (22,27,32,48,53,58):
                u=16*16;v=y*16+8
                for r,ink in [(9,"#915a59"),(8,"#eead8b"),(5,"#fff1c2"),(3,"#ae5966")]:
                    d.polygon([(u-r,v),(u,v-r),(u+r,v),(u,v+r)],fill=ink)
    else:
        weave(d,stripes,("#815d4e","#ba7b5c","#f6be93"))
    from .rotary import avenue
    avenue(pic,p,n)
    planters(pic,p,west,east,top,n)


def disc_inset(d,x,y,r):
    for j,ink in enumerate(("#606378","#f4dea4","#97725e","#94b7bc")):
        a=r-j
        d.ellipse((x-a,y-a,x+a,y+a),fill=ink)
    for i in range(4):
        for j in range(2):
            a,b=[(1,0),(0,1),(-1,0),(0,-1)][i]
            s=-1 if j==0 else 1
            d.polygon(((x,y),(x+a*(r-2),y+b*(r-2)),(x+b*s*4,y+a*s*4)),
                     fill="#ffebaf" if (i+j)%2 else "#55758e",outline="#646679")
    d.ellipse((x-2,y-2,x+2,y+2),fill="#fbea9c",outline="#7a6351")
