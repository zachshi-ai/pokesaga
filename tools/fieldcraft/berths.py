"""Registered hulls in Unova's bays, distinct from the story frigate.

Each row is an occupied stretch of the old navigable water, inclusive.
An old surfing save moves only within its original pool, through cells
of that same object, never through the causeway or across a closed gate.
"""
from collections import deque
import numpy as np
from scipy import ndimage
from .plan import VECTORS


def berths(key):
    if key=="b2_pwt":
        # The white harbour launch has a raked bow. The channel between
        # hull and jetty remains navigable, including the very narrow bend.
        for y in range(33,38):
            yield y,(19 if 34<=y<=36 else 20),31
    if key=="b2_humilau":
        for x,y in [(9,18),(18,16),(4,37),(22,34)]:
            yield y-1,x-1,x+1
        # The upper halves of the stilt houses have pilings just behind
        # the decks. Leave the entire northern and western surf lanes open.
        for x,y,w,h in [(3,1,3,2),(28,1,3,2),(10,7,3,1),(8,21,3,2),(22,14,3,1),(2,17,2,2)]:
            for j in range(y,y+h):yield j,x,x+w-1


def hulls(key):
    return {(i,y) for y,l,r in berths(key) for i in range(l,r+1)}


def reset(doc):
    for a,b,_,_,flag,spot in doc.pop("unova_moorings",[]):
        g=doc["physics"]
        g["collision"][b][a]=0
        g["water"][b][a]=1
        if "grass" in g:g["grass"][b][a]=flag
        if "phenomena" in g:
            row=g["phenomena"][b]
            g["phenomena"][b]=row[:a]+spot+row[a+1:]


def apply(p):
    hull=hulls(p.id)
    if not hull:return
    old=p.wet.copy()
    pieces,n=ndimage.label(old)
    forbidden=p.reserved|p.arrivals
    ph=p.data["physics"]
    migration=[]
    for x,y in sorted(hull):
        assert old[y,x] and not p.fixed[y,x] and (x,y) not in forbidden,(p.id,x,y)
        p.fixed[y,x]=True
        p.wet[y,x]=False
        p.encounters[y,x]=False
        p.hard.add((x,y))
    # Closing a gap is only allowed along one edge of a pool. It must
    # never split a channel in two or strand a swimmer outside the boat.
    _,after=ndimage.label(p.wet)
    assert n==after and set(np.unique(pieces[p.wet]))==set(range(1,n+1)),p.id
    def landing(start):
        seen={start}
        pending=deque([start])
        while pending:
            x,y=pending.popleft()
            for dx,dy in VECTORS:
                u,v=x+dx,y+dy
                if not p.inside((u,v)) or (u,v) in seen:continue
                if (u,v) in hull:
                    seen.add((u,v))
                    pending.append((u,v))
                elif (u,v) not in forbidden and p.wet[v,u] and not p.fixed[v,u]:
                    return u,v
        raise ValueError((p.id,start))
    for x,y in sorted(hull):
        u,v=landing((x,y))
        ph["collision"][y][x]=1
        ph["water"][y][x]=0
        grass=0
        spot="0"
        if "grass" in ph:
            grass=ph["grass"][y][x]
            ph["grass"][y][x]=0
        if "phenomena" in ph:
            row=ph["phenomena"][y]
            spot=row[x]
            ph["phenomena"][y]=row[:x]+"0"+row[x+1:]
        migration.append([x,y,u,v,grass,spot])
    p.data["unova_moorings"]=migration


def edge_water(name,era,ink):
    """Overhanging sea walls extended a row into usable water. Restrict
    changes to occupied Surf tiles via the live mask in tideways."""
    if era!="b2":return
    if name=="pwt":
        ink[30*16:31*16+7,:35*16]=True
        ink[30*16:31*16+7,40*16:59*16]=True
        ink[38*16+9:39*16,17*16:34*16]=True
    if name=="driftveil":
        ink[43*16:45*16,42*16:64*16]=True
        ink[41*16:43*16,42*16:43*16]=True
        ink[51*16:53*16,42*16:64*16]=True
        ink[52*16:53*16,66*16:67*16]=True


def outset(p,im,d):
    abutments(p,d)
    if p.id=="b2_pwt":
        for l,r in ((1,35),(40,59)):
            u=l*16;v=30*16
            d.rectangle((u,v-5,r*16-1,v-1),fill="#626679")
            d.line((u,v-3,r*16-1,v-3),fill="#bcbbbd")
            d.line((u,v,r*16-1,v),fill="#d2e8de",width=2)
            for i in range(u+3,r*16-9,17):
                d.line((i,v+3,i+3,v+4,i+9,v+3),fill="#a7dfe9")
        for i in range(20*16,31*16,13):
            j=38*16+9+i%4
            d.line((i,j,i+6,j+1,i+11,j),fill="#afe4e6")
    if p.id=="b2_driftveil":
        # The actual northern rail is row 45. Keep all buttresses
        # within that footprint, even directly behind a lamp.
        v=45*16
        for yy,col in enumerate(("#4c4852","#837e77","#d4d1c0","#f9f2da","#bcbab4",
                                 "#9e9c96","#72706e","#625d5e")):
            d.line((42*16,v+yy,64*16-1,v+yy),fill=col)
        for x in (44,54,63):
            u=x*16
            d.rectangle((u,v-2,u+14,v+12),fill="#989494",outline="#545061")
            d.rectangle((u,v-2,u+14,v+6),fill="#c6c9d2",outline="#f6efd8")
            d.line((u+1,v+9,u+13,v+9),fill="#e0d8c4")
        for i in range(42*16+3,64*16-9,23):
            d.line((i,v-5,i+5,v-4,i+8,v-5),fill="#b7ecea")
    if p.id=="b2_humilau":
        for j,l,r in berths(p.id):
            if j in (15,33,36) or (j==17 and l==8):continue
            # Two feet are visible outside the silhouette, even as
            # a nearby building fades when an actor walks behind it.
            for x in (l*16+4,r*16+12):
                a=j*16
                d.rectangle((x-3,a+1,x+3,a+14),fill="#905534",outline="#4e3b38")
                d.rectangle((x-4,a-2,x+4,a+4),fill="#ebb96f",outline="#664137")
                d.line((x-2,a,x+2,a),fill="#fff0b2")



def abutments(p,d):
    """One stone collar around the tournament bridge. Its foot is a
    tile wider than the deck, on both sides of the river."""
    if p.id not in ("b2_pwt","b2_driftveil"):return
    y=0 if p.id=="b2_pwt" else 64*16
    for left in (True,False):
        # Rounded piers entirely behind the old water line. Its
        # narrowest point is the first row under the town.
        a=13*16 if left else 21*16
        for i,j in enumerate(range(-12,26)):
            cut=4 if j in (-12,25) else 2 if j in (-11,24) else 0
            v=y+j
            # In the northern sector the outer column belongs to
            # the open channel. Its entire width must remain visible.
            x=a+(16 if left else -16) if j<0 else a
            r=x+15
            c=("#4e4952" if i in (0,5,6,31,36,37) else
               "#ffedc0" if i in (1,2,32) else
               "#cfa966" if i<6 or i>31 else "#a7a19a")
            d.line((x+cut,v,r-cut,v),fill=c)
            d.point((x+cut,v),fill="#5e5963")
            d.point((r-cut,v),fill="#47414b")
            if 6<i<31:
                d.line((x+2,v,x+4,v),fill="#dbd6ba")
                d.line((r-3,v,r-1,v),fill="#766c67")
                if i in (14,23):d.line((x+1,v,r-2,v),fill="#726251")
        # Arch keystones tie the two projections back to the bridge.
        if not y:
            x=a+16 if left else a-7
            d.rectangle((x,0,x+6,29),fill="#927a5b",outline="#55474a")
            d.line((x+1,2,x+1,26),fill="#ffe5a8",width=2)
            d.line((a+3,26,a+13,26),fill="#f0ebc9")
            d.line((a,28,a+12,28),fill="#694f44")

    if not y:
        # A raised cross-rib occupies the join between the two glass
        # roofs. Do not let the raw green top edge of the roof read
        # as another band of sea inside the viaduct.
        for u in range(224,336):
            a=abs(u-280)
            height=7+(a*a)//307
            for v in range(height):
                c=("#514957","#b7985d","#f9db91","#fff2c2","#ecc679","#ac783c",
                   "#62494a")[min(v*7//height,6)]
                d.point((u,v),fill=c)
        for u in (226,244,278,314,331):
            v=3+(u-280)**2//615
            d.ellipse((u-3,v-3,u+3,v+3),fill="#784942",outline="#463d49")
            d.point((u-1,v-1),fill="#ffec96")
