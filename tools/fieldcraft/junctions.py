"""One centreline for the two maps meeting at a road.

A 32-cell offset in the two address systems is common. Adjacent cells
may be ridges, ledges, or two separate openings through the same wall.
Keep those separate even when the destination map is the same.
"""
from PIL import ImageDraw
from .plan import FACES,VECTORS

# West or north edge, this map, landing map, offset between the origins,
# inclusive span(s) of the walking lanes. Flanking walkable verge is kept.
# Water and ski slaloms have their own approaches.
LINKS=(
 ("left","201","verity_lakefront",-32,((14,15),(18,18),(21,23))),
 ("up","202","jubilife",-32,((12,14),)),
 ("left","203","jubilife",0,((22,24),)),
 ("up","205","eterna_forest_outside",0,((22,23),)),
 ("left","205","fuego_ironworks_outside",0,((11,12),(16,16))),
 ("left","205","floaroma",32,((83,86),)),
 ("up","207","206",0,((16,18),)),
 ("up","209","solaceon",32,((47,49),)),
 ("up","210","route_210_north",-64,((19,21),)),
 ("left","211","eterna",0,((20,22),)),
 ("up","213","valor_lakefront",32,((54,55),(66,67),(73,75),(81,81))),
 ("left","215","210",-32,((21,23),)),
 ("up","216","217",0,((16,17),)),
 ("up","217","acuity_lakefront",0,((22,23),)),
 ("up","219","sandgem",0,((21,23),)),
 ("left","222","valor_lakefront",-32,((21,23),)),
 ("left","226","survival",0,((3,4),(17,19))),
 ("up","226","227",64,((80,83),)),
 ("up","227","stark",0,((4,5),(29,30))),
 ("up","229","228",0,((17,19),)),
 ("left","229","230",0,((20,21),)),
 ("left","230","fight",0,((17,19),)),
 ("left","celestic","route_211_east",0,((15,17),)),
 ("left","eterna","route_205_north",0,((20,22),)),
 ("up","floaroma","fuego_ironworks_outside",0,((20,22),)),
 ("up","great_marsh_3","great_marsh_1",0,((24,25),)),
 ("up","great_marsh_4","great_marsh_2",0,((16,17),)),
 ("up","great_marsh_6","great_marsh_4",0,((16,17),)),
 ("left","great_marsh_6","marsh",0,((20,21),)),
 ("up","jubilife","204",32,((45,47),(54,55))),
 ("up","marsh","great_marsh_3",0,((16,17),)),
 ("up","oreburgh","207",32,((43,45),)),
 ("left","pastoria","route_212_south",32,((46,49),)),
 ("up","resort","229",-32,((2,4),)),
 ("up","route_204_north","floaroma",0,((10,12),)),
 ("left","route_205_north","eterna_forest_outside",0,((20,21),)),
 ("left","route_210_north","celestic",0,((17,19),)),
 ("up","route_212_south","212",0,((11,12),)),
 ("up","sandgem","202",0,((25,27),)),
 ("left","sandgem","201",0,((12,14),)),
 ("left","snowpoint","acuity_lakefront",0,((46,46),)),
 ("up","solaceon","210",0,((15,17),)),
 ("left","spring_path","214",-32,((34,35),)),
 ("left","survival","225",0,((14,16),)),
 ("up","twinleaf","201",0,((15,17),)),
 ("up","valor_lakefront","214",32,((57,59),)),
 ("left","windworks","205",-64,((22,23),)),
)


def curb(p,face,a,b):
    """A stone apron belongs on the paved side, never across the grass."""
    idx=FACES.index(face)
    dx,dy=VECTORS[idx]
    def draw(pic):
        d=ImageDraw.Draw(pic)
        u,v=(0 if dx<=0 else p.w*16-1),(0 if dy<=0 else p.h*16-1)
        def line(start,end,offset,c):
            t=abs(dy);s=abs(dx)
            d.line((u+start*t-offset*dx,v+start*s-offset*dy,
                    u+end*t-offset*dx,v+end*s-offset*dy),fill=c)
        for i,c in enumerate(("#786152","#a78565","#f3d29d","#fdeabe","#95785f")):
            line(a*16,(b+1)*16-1,i,c)
        for i in range(a*16,(b+1)*16,8):
            for j in range(1,4):line(i,i,j,"#937862")
    p.depth.append(draw)


def apron(p):
    name=p.id[7:].removesuffix("_open")
    # Guide each side into the shared width. Keep the last curve a few
    # steps back, so a change of map never feels like a lateral jump.
    if name=="201":
        p.square("trail",(0,14,2,15),(2,15,3,17),(0,21,5,22))
    elif name=="verity_lakefront":
        p.square("trail",(61,46,63,47),(62,48,63,50),(61,54,63,55))
    elif name=="205":
        p.square("trail",(0,11,3,12),(2,12,3,15),(0,16,2,16))
    elif name=="fuego_ironworks_outside":
        p.square("dirt",(28,11,31,12),(29,12,30,16),(29,16,31,16),(20,29,22,31))
    elif name=="209":
        # Formerly two detached oblongs, offset by three cells.
        p.road[:2,50:52]=""
        p.lane(3,(48,0),(48,1),(50,3),(50,6))
    elif name=="solaceon":
        p.square("trail",(15,0,17,1),(15,30,17,31))
    elif name=="211":
        p.square("dirt",(0,20,1,21))
    elif name=="222":
        promenade_end(p,4,21,23)
    elif name=="226":
        p.square("dirt",(0,3,7,4),(0,17,5,19),(5,15,6,22),(6,22,7,23))
    elif name=="230":
        p.square("trail",(0,17,4,19))
        promenade_end(p,2,17,19)
    elif name=="pastoria":
        p.square("trail",(0,48,1,49))
    elif name=="route_212_south":
        p.square("dirt",(125,14,127,15))
    elif name=="valor_lakefront":
        p.square("trail",(56,0,59,1))
    elif name=="214":
        p.square("trail",(25,94,27,95))
    elif name=="225":
        p.square("trail",(30,14,31,16))
    elif name=="route_205_north":
        p.square("trail",(0,20,3,21))
    elif name=="210":
        p.square("trail",(19,0,21,2))
    elif name=="great_marsh_3":
        p.square("plank",(15,31,17,31))
    for face,k,v,diff,spans in LINKS:
        if name not in (k,v):continue
        outgoing=name==k
        idx=(FACES.index(face)+(0 if outgoing else 2))%4
        face=FACES[idx]
        dx,dy=VECTORS[idx]
        far="sinnoh_"+(v if outgoing else k)
        shift=0 if outgoing else -diff
        def here(i):
            return (p.w-1 if dx==1 else 0,i+shift) if dx else (i+shift,p.h-1 if dy==1 else 0)
        def keep(j):
            x,y,d=j
            return d!=idx or not any(r.get("trigger")==face and r["at"]==[x,y]
                     and r["to"]["map"].removesuffix("_open")==far for r in p.warps)
        p.arrows=[j for j in p.arrows if keep(j)]
        for a,b in spans:
            for i in range(a,b+1):
                x,y=here(i)
                match=[r for r in p.warps if r["at"]==[x,y] and r["trigger"]==face
                       and r["to"]["map"].removesuffix("_open")==far]
                assert match and all(t["to"]["at"][1 if dx else 0]==i+( -diff if outgoing else 0)
                                     for t in match),(name,face,x,y,far)
                # There is a distinct path on top of the actual encounter
                # table in the wetlands. Never convert the belt to pavement.
                if not p.step[y,x] and not p.expose[y,x] and not p.keep[y,x] and not p.road[y,x]:
                    p.road[y,x]=p.path
            if p.path in ("pavers","promenade") and name not in ("213","valor_lakefront","fight"):
                curb(p,face,a+shift,b+shift)
            # Keep the icons off occupied cells. Avoid arrows in a
            # continuous piece of lawn with no connected path behind it.
            if b-a==0 and len(spans)>1:continue
            options=sorted(range(a,b+1),key=lambda t:abs(t-(b+a)/2))
            for i in options:
                x,y=here(i)
                if (x,y) in p.guests or (x,y) in p.cover:continue
                if p.step[y,x] or p.expose[y,x]:continue
                p.arrow(x,y,face)
                break


def garden_exit(im):
    """A view of the back of the manor just beyond the garden gate.
    Frame the two reserved tiles in the trellis and continue the border
    past the wall. The bottom strip belongs to the manor's roof."""
    from .bungalows import hip,ROOFS,EDGE,IVORY,brickwork
    from .civic import glass
    d=ImageDraw.Draw(im)
    x,y=240,26*16
    brickwork(im,(x-68,y+16,x+67,y+58),"#edd1a8")
    for i in (-43,42):
        glass(d,x+i-11,y+26,22,19)
    for i in (-1,1):
        a=x+20*i
        d.rectangle((a-3,y-9,a+3,y+47),fill="#bb8461",outline=EDGE)
        d.line((a-2,y-8,a-2,y+44),fill=IVORY)
        d.rectangle((a-5,y-12,a+5,y-5),fill="#bd9558",outline=EDGE)
        d.line((a-4,y-11,a+4,y-11),fill=IVORY)
        for j in range(4):
            v=y-3+j*6
            d.line((x-15,v,x+15,v),fill="#716359",width=5)
            d.line((x-15,v-1,x+15,v-1),fill=IVORY,width=2)
    d.rectangle((x-14,y+20,x+14,y+46),fill="#372b3f",outline=EDGE)
    hip(im,x-85,y+40,x+84,y+76,ROOFS["rust"],metal=False)
    for a in (x-45,x+45):
        d.rounded_rectangle((a-15,y+45,a+15,y+61),4,fill=IVORY,outline=EDGE)
        glass(d,a-12,y+47,25,12)
        d.line((a-16,y+47,a,y+37,a+16,y+47),fill=EDGE,width=3)
        d.line((a-15,y+47,a,y+38,a+15,y+47),fill="#ffd577")

def sight(p):
    """Pairs of outdoor fields with the very same local grid on either side.

    Calculate the translation from the real exits. A lobby, a cave warp
    or an unmatched/scripted crossing must not be drawn as continuous.
    Check every lane separately, including water at the sides.
    """
    from collections import defaultdict
    from .plan import read
    def shore(doc):
        # The empty square at the north tip carries a temporary cutscene
        # marker. No stationary actor occupies it once the flowers appear.
        if doc["id"]=="sinnoh_seabreak_path" and doc.get("platinum_flower")=="open":
            for row in doc["warps"]:
                if row["at"]==[15,255] and row["to"]["map"]=="sinnoh_224":
                    assert row["to"]["at"] in ([47,0],[47,1])
                    row["to"]["at"]=[47,0]
        return doc
    shore(p.data)
    others=defaultdict(list)
    w,h=p.w,p.h
    for row in p.warps:
        target=row["to"]
        if not target.get("connection") or target.get("region")!="sinnoh":continue
        d=row["trigger"]
        if d not in FACES:continue
        idx=FACES.index(d)
        x,y=row["at"];i,j=target["at"]
        dx,dy=VECTORS[idx]
        if not (y==0,x==w-1,y==h-1,x==0)[idx]:continue
        others[target["map"]].append((x,y,i,j,idx,x+dx-i,y+dy-j))
    joins=[]
    for dest,ports in sorted(others.items()):
        m=read("platinum_native/maps/"+dest)
        # Also prepare the opposite bank when building the two halves in
        # the same pass. The read cache may predate this new pair of exits.
        if {p.id,dest}=={"sinnoh_213","sinnoh_valor_lakefront"}:
            from .sinnoh_paths import cliff_lip
            cliff_lip(dest,m)
        if p.data.get("platinum_flower")=="open" and m.get("platinum_flower")=="closed":
            m=shore(read("platinum_native/flower/"+dest))
        if m.get("map_type") not in ("MAP_TYPE_OUTDOORS","MAP_TYPE_TOWN_CITY") or not m.get("hoenn_art"):continue
        nx,ny=m["size"]
        by_side=defaultdict(list)
        for x,y,i,j,d,ox,oy in ports:
            if not (j==ny-1,i==0,j==0,i==nx-1)[d]:continue
            if not any(r["at"]==[i,j] and r.get("trigger")==FACES[(d+2)%4]
                       and r["to"]["map"]==p.data["id"] and r["to"]["at"]==[x,y] for r in m["warps"]):continue
            by_side[d,ox,oy].append(x if d%2==0 else y)
        for (d,ox,oy),cells in sorted(by_side.items()):
            l,r=(max(0,ox),min(w,ox+nx)) if not d%2 else (max(0,oy),min(h,oy+ny))
            assert r-l>=22,(p.id,dest,l,r)
            bands=[]
            for n in sorted(set(cells)):
                if not bands or bands[-1][1]+5<n:bands.append([n,n])
                else:bands[-1][1]=n
            if (p.id.startswith("sinnoh_great_marsh_") or p.id=="sinnoh_marsh") and d%2:
                # The platforms face across a common rail bed. Keep the
                # carriage and both station edges visible between crossings.
                bands=[[l,r-1]]
            from .corners import support
            joins.append([dest,d,ox,oy,l,r,bands]+support(p.id[7:],dest[7:],ox,oy))
            # Opposing chevrons adjacent to one another read like a
            # barrier once both sides are visible. Keep signs on doors.
            def marked(t):
                x,y,f=t
                return d==f and any(a==x and b==y and c==f for a,b,_,_,c,_,_ in ports)
            p.arrows=[j for j in p.arrows if not marked(j)]
    if joins:p.art["neighbours"]=joins
    else:p.art.pop("neighbours",None)


def promenade_end(p,length,top,last):
    """Finish paving beyond the field boundary, with a cut stone drain
    where the path narrows from town flags to the coastal footpath."""
    from .tiles import speckle
    p.square("promenade",(0,top,length-1,last))
    def finish(im):
        d=ImageDraw.Draw(im)
        x,a,b=length*16,top*16+2,last*16+13
        for i,c in enumerate(("#997d68","#faedc1","#d0b28f","#97705d","#6d5b57","#efd2a4","#b49372")):
            d.line((x+i-6,a,x+i-6,b),fill=c)
        for y in range(a,b,7):
            d.line((x-5,y,x-4,y),fill="#9e8066")
            d.point((x-1,y),fill="#936750")
        for i in range(34):
            k=speckle(x,i,p.salt)
            u=x+1+k%17
            v=a+2+k//23%(b-a-4)
            if u>x+9 and i%3:continue
            d.line((u,v,u+1+k%2,v),fill=("#cda671","#ffecaa","#dfbf81")[i%3])
    p.depth.append(finish)
