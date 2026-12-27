"""Unova's fields are made from whole 32 tile sectors. A neighbour may
sit in a notch inside the surrounding field's rectangular canvas. Fit
each individual lane to its reverse, retaining the real target and gates.
"""
from collections import defaultdict
import json

from .native import local
from .plan import FACES,VECTORS


def west_pier(doc,era):
    """Two channels beside the three plank lanes. Both require Surf
    and the same badge as travelling west across the pier on foot."""
    if era!="b2" or doc["id"] not in {"unova_22","unova_humilau"}:return
    west=doc["id"]=="unova_22"
    source,target=(63,0) if west else (0,63)
    dest="unova_humilau" if west else "unova_22"
    face="right" if west else "left"
    rows=doc["warps"]
    rows[:]=[w for w in rows if not w.get("west_pier")]
    ph=doc["physics"]
    for y in (*range(5,12),*range(15,25)):
        assert ph["water"][y][source] and not ph["collision"][y][source]
        assert not any(r["at"]==[source,y] and r["trigger"]==face for r in rows)
        rows.append({"at":[source,y],"trigger":face,"source_warp":"matrix","west_pier":True,
                     "to":{"region":"unova","map":dest,"at":[target,y],"unova_native":True,
                           "surf_arrival":True}})


def align(p):
    if p.region not in {"bw","b2"}:return
    west_pier(p.data,p.region)
    active=defaultdict(list)
    dests={}
    covered=set()
    p.art.pop("neighbours",None)
    for r in p.warps:
        if r.get("source_warp")!="matrix":continue
        x,y=r["at"]
        t=r["to"]
        dest=t["map"]
        if dest not in dests:
            m=json.loads(local(p.region,dest.removeprefix("unova_")).read_bytes())
            west_pier(m,p.region)
            dests[dest]=m
        m=dests[dest]
        d=FACES.index(r["trigger"])
        dx,dy=VECTORS[d]
        u,v=t["at"]
        ox,oy=x+dx-u,y+dy-v
        assert not(ox%32 or oy%32), (p.id,dest,x,y)
        reverse=[w for w in m["warps"] if w.get("source_warp")=="matrix" and
                 w["at"]==[u,v] and w["trigger"]==FACES[(d+2)%4] and
                 w["to"]["map"]==p.data["id"] and w["to"]["at"]==[x,y]]
        assert len(reverse)==1,(p.id,x,y,dest,u,v)
        wet=bool(p.wet[y,x])
        assert bool(reverse[0]["to"].get("surf_arrival"))==bool(t.get("surf_arrival"))==wet
        assert not p.fixed[y,x] and not m["physics"]["collision"][v][u]
        t["connection"]=True
        if wet:t["sea_connection"]=True
        else:t.pop("sea_connection",None)
        covered.add((x,y,d))
        active[dest,d,ox,oy,x if dx else y].append(y if dx else x)
    if not active:return
    joins=[]
    for (dest,d,ox,oy,line),cells in sorted(active.items()):
        w,h=dests[dest]["size"]
        l,r=(max(0,ox),min(p.w,w+ox)) if d%2==0 else (max(0,oy),min(p.h,h+oy))
        assert r-l>=32 and l<=min(cells)<=max(cells)<r,(p.id,dest)
        bands=[]
        for v in sorted(set(cells)):
            if not bands or v>bands[-1][1]+3:bands.append([v,v])
            else:bands[-1][1]=v
        # P2 fills Route 17's northeast quadrant. Both arms see the
        # same two fields, including the inside corner of the current.
        elbow=p.id.endswith("_zone_238") or dest.endswith("_zone_238")
        if elbow:
            l,r=(min(0,ox),max(p.w,w+ox)) if d%2==0 else (min(0,oy),max(p.h,h+oy))
        opposite=(h+oy-1,ox,oy,w+ox-1)[d]
        behind=line+VECTORS[d][1-d%2]!=opposite
        if not behind:
            for key,a,b,_ in p.props:
                assert not (ox<=a<ox+w and oy<=b<oy+h),(p.id,"fixture inside adjacent field",dest,key,a,b)
        joins.append([dest,d,ox,oy,l,r,bands,{"line":line,"behind":behind}])
    p.art["neighbours"]=joins
    p.arrows=[a for a in p.arrows if a not in covered]


# A view along a real link uses the other side of the road. At closed
# edges keep enough space for a complete 32px player sprite and the roofs.
NORTH={"nacrene","nuvema","7","16","20","23","floccesy","humilau","village","22","virbank","driftveil"}


def north(p):
    name=p.data["id"][6:]
    if name not in NORTH:return []
    from PIL import Image,ImageDraw
    from .tiles import sprite,surface,speckle
    from .outlook import woodland
    from .ascent import shrub
    width=p.w*16
    height=112 if name=="nacrene" else 48
    left,_,right,bottom=p.art.get("camera_bounds",[0,0,width,p.h*16])
    p.art["camera_bounds"]=[left,-height,right,bottom]
    rim=Image.new("RGBA",(width,height),"#417456")
    d=ImageDraw.Draw(rim)
    for y in range(height//16):
        for x in range(p.w):
            rim.paste(surface("fern",speckle(x,y,8)%8),(16*x,y*16))
    for row in range(-2,height//16-1,2):
        for x in range(-1+(row%4==2),p.w+1,2):
            if name=="village" and 33<x<60:continue
            if name=="16" and x in (35,36) and row==0:continue
            woodland(rim,x,row,speckle(x,row,p.salt),False)
    if name=="driftveil":port_rim(p,rim)
    if name=="virbank":studio_door(rim,height)
    if name=="16":
        # The left cell enters Lostlorn Forest. Its neighbouring cell
        # carries the sign. The open trunk is directly over the threshold.
        u=35*16+8
        for w,c in ((23,"#423442"),(21,"#704632"),(17,"#a56238"),(15,"#d59656"),
                    (12,"#372435"),(10,"#153632"),(7,"#112328")):
            d.ellipse((u-w,34-w,u+w,34+w),fill=c)
            d.rectangle((u-w,33,u+w,47),fill=c)
        for side in (-1,1):
            for j in range(4):
                a=u+side*(13+2*j)
                d.line((a,47,a-side,39,a+side,31),fill=("#674135","#e19751","#673e37","#9b6240")[j])
        for i in range(10):
            x=u-33+i*7
            y=11+speckle(i,3,24)%6
            d.ellipse((x-7,y-5,x+7,y+5),fill="#42834d",outline="#235f49")
            d.line((x-5,y-1,x-1,y-3,x+3,y-2),fill="#98cd57",width=2)
        for j in range(5):
            d.line((u-3-j,42+j,u+3+j,42+j),fill=("#654638","#805635","#995d3f","#be7d4c","#e7b972")[j])
    if name=="23":
        for x in range(9,69):
            shrub(d,x,2)
    if name in ("village","humilau"):
        lo,hi=(34,59) if name=="village" else (0,p.w)
        for x in range(lo,hi):
            for y in range(3):rim.paste(surface("canal",speckle(x,y,3)%8),(x*16,y*16))
        if name=="humilau":
            # Beyond the last pontoon a line of offshore breakers
            # marks the turn back, rather than an apparent open exit.
            from .tideways import outer_sea
            outer_sea(rim,p)
        else:
            for i in (34,58):
                for dy in range(3):shrub(d,i,dy)
            for x in range(35,58):
                a=16*x
                for j in range(3):
                    v=15+4*j+speckle(x,j,5)%3
                    d.line((a,v,a+6,v-1,a+11,v+1,a+15,v),fill=["#305677","#72afbd","#bcf5dc"][j],width=2)
                    d.line((a+3,5,a+3,13),fill="#a5dee6")
            for x in range(34,59,2):woodland(rim,x,-2,x,False)
    file=p.id+"-rim-north.png"
    return [(file,rim,["res://assets/street_layers/"+file,0,-height])]


def studio_door(pic,origin):
    """The film-studio turnstile straddles the top of the port map."""
    from PIL import ImageDraw
    from .studio import star,EDGE,GOLD,IVORY
    d=ImageDraw.Draw(pic)
    x=24*16+8
    y=origin
    def panel(a,b,r,s,c,outline=EDGE):
        d.rectangle((x+a,y+b,x+r,y+s),fill=c,outline=outline)
    panel(-42,-32,42,13,"#708298")
    panel(-41,-31,41,-12,"#7c4854")
    for h in (-29,-25,-21,-17):
        panel(-40,h,40,h+2,"#af5452","#d57856")
    for j in (-39,-24,17,32):
        panel(j,-26,j+7,12,"#ad765b")
        panel(j+1,-24,j+5,9,"#eac785",None)
        panel(j+2,-24,j+3,8,IVORY,None)
        panel(j-1,7,j+8,11,"#b88459")
        panel(j,8,j+7,9,GOLD,None)
    for j in (-31,25):
        panel(j,-9,j+6,6,"#304e66")
        panel(j+1,-7,j+4,2,"#85c8d3","#dfebb8")
    panel(-16,-14,16,13,"#e7d7ab")
    panel(-12,-9,12,12,"#442f42")
    panel(-8,-7,8,12,"#191c30")
    for i,c in enumerate(["#744751","#9e5455","#cd5a4b","#ee8962"]):
        panel(-7-i,12+i,7+i,12+i,c,None)
    panel(-45,-17,45,-8,"#b1765a")
    panel(-43,-16,43,-11,"#e55d47","#f3c578")
    for j in range(-40,41,5):
        panel(j,-14,j+1,-13,IVORY,None)
    d.ellipse((x-14,y-39,x+14,y-11),fill="#304266",outline=EDGE)
    d.ellipse((x-12,y-37,x+12,y-13),outline=GOLD,width=2)
    star(d,x,y-25,9,GOLD,IVORY)
    for side in (-1,1):
        for j in (21,31):star(d,x+j*side,y-24,4,GOLD,IVORY)

def port_rim(p,rim):
    from PIL import Image,ImageDraw
    from .tiles import sprite
    key,ox,oy=p.art["scene"]
    water=Image.new("RGBA",rim.size,"#32649d")
    # Continue the registered backing in avenues.sea_gaps. The raw
    # tile index under the transparent port quadrant is bare ground.
    art=sprite(key)
    strip=art.crop((68*16,33*16,72*16,36*16))
    assert strip.getchannel("A").getextrema()==(255,255)
    for u in range(60*16,rim.width,64):
        water.paste(strip,(u,0))
    water.alpha_composite(art,(ox,oy))
    # Last open channel lies between the foot of the cliff and the
    # buoy line. Continue the same rock face to a short breakwater.
    x=61*16
    rim.paste(water.crop((x,0,rim.width,48)),(x,0))
    assert rim.getchannel("A").getextrema()[0]==255
    d=ImageDraw.Draw(rim)
    for i in range(63,69):
        u=i*16
        v=28
        d.ellipse((u,v,u+15,v+7),fill="#477ab6",outline="#b5ecea")
        d.polygon([(u+1,v+2),(u+3,v-3),(u+9,v-5),(u+13,v-1),(u+14,v+3),(u+7,v+5)],
                  fill="#637484",outline="#344766")
        d.line((u+3,v,u+5,v-2,u+9,v-3),fill="#b7c1ba",width=2)
