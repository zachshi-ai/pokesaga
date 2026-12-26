"""The warehouse, service tunnels, office floors, auditorium and clean rooms.

Landing addresses survive scene changes. Give a pair of linked platforms
the same coloured ring and number of lamps at *both* ends. The stairs point
in their actual direction. A door and a cargo crate never share a tile.
"""
from PIL import Image,ImageDraw
from .native import coords
from .plan import ROOT,cells,adjacent
from .interiors import hall,indoor
from .caverns import exclude_void
from .domestic import basin,monitor,leaf,pins,book,ICE,PALE,GOLD
from .gatehouses import bore


HQ="galactic_hq_"
ET="team_galactic_eterna_building_"
WH="veilstone_city_galactic_warehouse"
DARK="#18233b";OUT="#273352";DEEP="#354669";INK="#44547a"
GRAPHITE="#566b89";STEEL="#7993ac";ICEBLUE="#99bbcc";SUN="#d2e7df"
AZURE="#54cedc";ICEGLASS="#abffec";ROSE="#ed6667";CORN="#ffd36c"
INDUSTRY=(DEEP,GRAPHITE,STEEL,ICEBLUE,AZURE)
ADMIN=("#4b4866","#8585a6","#999dba","#b0bcd1",CORN)
PLANT=("#354760","#637c90","#819bad","#a6c2c4","#6ee9b7")
CLEAN=("#3f617d","#749bab","#98bfca","#bddadd",ICEGLASS)
DECK=("#443658","#73617c","#937c91","#b39398","#ff9564")
HALL=("#444473","#606a9e","#7787b5","#9caed0",CORN)
GROUPS=["1f","2f","3f","4f","b1f","b2f","control_room","hall","laboratory"]
FACILITIES=[HQ+k for k in GROUPS]+[ET+str(k)+"f"for k in range(1,5)]+[WH]
# Two blocks of standing places with a cross aisle for Looker. Centre rear
# stays clear for late arrivals. Every occupied place is on an aisle.
STATIONS=[(x,y)for y in (9,10,11,14,15,16) for x in (9,10,12,13,15,16)
          if y!=16 or x not in (12,13)]


def assign(key,m):
    name=key[7:]
    ph=m["physics"]
    ph["authored_counters"]=True
    if name==ET+"1f":
        for w in m["warps"]:
            if w["to"]["map"]=="sinnoh_rotoms_room":w["to"]["at"]=[7,11]
    if name==HQ+"hall":
        # The old group models were several grunts wide. Each local ID
        # now has a single sprite. Keep the two ways onto the podium.
        layout=iter(STATIONS)
        for n in m["npcs"]:
            if n["local_id"]=="LOCALID_CYRUS":
                n["at"]=[13,5]
                n["facing"]="down"
            elif n["local_id"]=="LOCALID_LOOKER":n["facing"]="up"
            else:
                n["at"]=list(next(layout))
                if "GROUP" in n["source_gfx"]:
                    n["platinum_gfx"]="OBJ_EVENT_GFX_GRUNT_"+("F"if "_OF_3" in n["source_gfx"] else "M")
                n["facing"]="up"
                n["name"]="银河队队员"
        if next(layout,None) is not None:raise ValueError("missed a place in the auditorium")
        for x,y in cells(8,3,18,6)|cells(8,8,18,17)|{(8,7),(17,7),(18,7)}:
            ph["collision"][y][x]=0
        for x in range(9,17):ph["collision"][7][x]=1
        ph.pop("counter",None)
    if name==HQ+"2f":
        for x,y in cells(30,9,31,9)|cells(34,9,35,9):
            ph["collision"][y][x]=1
        # The plush is under a pillow. Investigate that side for the
        # pickup first; the bedside along the foot remains usable for rest.
        for x in (40,44):ph["collision"][4][x]=1
    if name==HQ+"4f":
        for n in m["npcs"]:
            if n.get("platinum_gfx")=="OBJ_EVENT_GFX_BOLLARD":
                n["source_script"]="GalacticHQ4F_SafetyRail"
                n["name"]="安全栅"
    exclude_void(m,single=True)


def suites(p,*,omit=(),include=()):
    """Take a separate walk from every landing, even when a floor
    contains multiple disconnected wings or an occupied key shutter."""
    floor=coords(p.dry)
    pads={tuple(w["at"])for w in p.warps if w["trigger"]=="step"}
    available=floor-p.guests-pads-set(omit)
    visit=p.guests|p.ports|{tuple(n["at"])for n in p.objects}|set(include)
    while available:
        start=min(available,key=lambda u:(u not in p.ports,u!=p.spawn,u[1],u[0]))
        group=[start];available.remove(start)
        for at in group:
            for nxt in adjacent(at):
                if nxt in available:available.remove(nxt);group.append(nxt)
        if len(group)==1:continue
        stops={pt for pt in group if pt in p.ports or pt==p.spawn}
        for at in sorted(visit):
            for near in adjacent(at):
                if near in group:stops.add(near);break
        for x,y in ((1,1),(1,-1),(-1,-1),(-1,1)):
            stops.add(max(group,key=lambda pt:pt[0]*x+pt[1]*y))
        stops.discard(start)
        walk=[start]
        while stops:
            a,b=walk[-1]
            nxt=min(stops,key=lambda pt:(abs(a-pt[0])+abs(b-pt[1]),pt))
            walk.append(nxt)
            stops.remove(nxt)
        if len(walk)>1:p.linking(walk+[start])


def create():
    # Door leaves are individual runtime objects. Closing a door covers
    # both pads; progressing the scene removes the two leaves together.
    folder=ROOT/"assets/emerald/field"
    pic=Image.new("RGBA",(32,32))
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((0,0,31,31),2,fill=STEEL,outline=DARK)
    for u in (1,16):
        d.rectangle((u,2,u+14,30),fill=DEEP,outline=OUT)
        d.rectangle((u+2,6,u+12,26),fill=GRAPHITE,outline=DARK)
        d.rectangle((u+3,7,u+11,12),fill="#26628a",outline=OUT)
        d.line((u+4,8,u+10,8),fill=AZURE)
        d.line((u+2,4,u+12,4),fill=ICEBLUE)
        d.line((u+3,24,u+10,24),fill=STEEL)
        for j in (0,5):d.line((u+2+j,29,u+5+j,26),fill=CORN,width=2)
    d.line((15,2,15,30),fill=DARK)
    d.rounded_rectangle((10,13,21,22),2,fill=DARK,outline=SUN)
    d.rectangle((12,15,19,20),fill=ROSE)
    d.line((13,17,18,17),fill=PALE,width=2)
    for i,key in enumerate(("shutter_w","shutter_e")):
        pic.crop((i*16,0,i*16+16,32)).save(folder/(key+".png"))


def corners(p):
    points=coords(p.dry)
    l=min(x for x,y in points);r=max(x for x,y in points)
    t=min(y for x,y in points);b=max(y for x,y in points)
    return max(0,l*16-11),max(0,t*16-33),min(p.w*16,r*16+27),min(p.h*16,b*16+28)


def bulkhead(d,l,b,w,h,col):
    dark,shade,floor,glint,light=col
    r=l+w-1;t=b-h+1
    d.rectangle((l,t,r,b),fill=shade,outline=DARK)
    if h>=18:
        d.rectangle((l+1,t+4,r-1,b-7),fill=dark,outline=OUT)
        for u in range(l+3,r-3,32):
            z=min(u+27,r-2)
            if z-u<3:break
            d.rectangle((u,t+6,z,b-8),fill=shade,outline=OUT)
            d.line((u+1,t+7,z-1,t+7),fill=floor)
            if z-u>13 and h>=25:
                d.line((u+4,t+11,z-3,t+11),fill=dark,width=3)
                d.line((u+5,t+10,z-4,t+10),fill=light)
                d.line((u+7,t+10,z-6,t+10),fill=PALE)
    d.line((l+1,t+1,r-1,t+1),fill=glint)
    d.line((l+1,t+3,r-1,t+3),fill=floor)
    d.line((l,b-5,r,b-5),fill=OUT,width=2)
    d.line((l+1,b-5,r-1,b-5),fill=light)
    d.line((l+1,b-2,r-1,b-2),fill=dark)
    for u in (l+1,r-3):
        d.rectangle((u,t+1,u+2,b-2),fill=floor,outline=dark)
        d.point((u+1,t+3),fill=SUN)


def hull(pic,p,col,change=None):
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width,pic.height),fill=DARK)
    points=coords(p.dry)
    # Behind a walkable lip only the upright face of the wall is shown.
    # Never project a 2-tile face over a parallel path to the north.
    for x,y in sorted(points):
        u=x*16;v=y*16
        if (x,y-1) not in points:
            deep=2 if (x,y-2) not in points and y>=2 else 1
            if (x-1,y) not in points or (x-1,y-1) in points or ((x-1,y-2) in points)!=((x,y-2) in points):
                end=x+1
                while (end,y) in points and (end,y-1) not in points and ((end,y-2) in points)==((x,y-2) in points):
                    end+=1
                bulkhead(d,u,v-1,(end-x)*16,deep*16,col)
        if (x,y+1) not in points:
            d.rectangle((u,v+16,u+15,v+20),fill=DEEP)
            d.line((u,v+16,u+15,v+16),fill=OUT)
            d.line((u,v+17,u+15,v+17),fill=STEEL)
            d.line((u,v+18,u+15,v+18),fill=GRAPHITE)
        for s in (-1,1):
            if (x+s,y)in points or (x+s,y+1)in points or (x+s,y+2)in points:continue
            a=u+(16 if s>0 else -5)
            d.rectangle((a,v,a+4,v+15),fill=DEEP)
            d.line((a+2,v,a+2,v+15),fill=STEEL)
            if (x+s,y-1)not in points:d.line((a+2,v+6,a+2,v+8),fill=col[4])
    # Two-by-two panels. The unobtrusive joins run through the entire
    # chamber. Reserved stop lines and lights are added once per entrance.
    for x,y in sorted(points):
        u=x*16;v=y*16
        dark,low,base,high,signal=change(x,y) if change else col
        d.rectangle((u,v,u+15,v+15),fill=base)
        if x%2==0 or (x-1,y)not in points:
            d.line((u,v,u,v+15),fill=low)
            d.line((u+1,v+1,u+1,v+15),fill=high)
        if y%2==0:
            d.line((u,v,u+15,v),fill=low)
            d.line((u+1,v+1,u+15,v+1),fill=high)
        if y%2==0 and x%2==0:
            d.line((u+3,v+4,u+4,v+3),fill=high)
            d.point((u+3,v+3),fill=low)
        if (x,y-1)not in points:
            d.rectangle((u,v,u+15,v+3),fill=low)
            d.line((u,v,u+15,v),fill=dark)
        if (x+1,y)not in points:
            d.line((u+15,v,u+15,v+15),fill=dark)
            d.line((u+14,v,u+14,v+15),fill=low)
        if (x-1,y)not in points:d.line((u,v,u,v+15),fill=dark)
        if (x,y+1)not in points:
            d.line((u,v+15,u+15,v+15),fill=dark)
            d.line((u+1,v+14,u+14,v+14),fill=high)
    return d


def counts(d,u,v,n,c):
    for j in range(n):
        a=u-(n*4)//2+j*4
        d.rectangle((a,v,a+2,v+2),fill=c)
        d.line((a,v,a+1,v),fill=PALE)


def portal(d,x,y,badge,shade):
    u=x*16;v=y*16
    d.rounded_rectangle((u-1,v-2,u+16,v+15),3,fill=DEEP,outline=DARK)
    d.rounded_rectangle((u,v-1,u+15,v+13),2,fill=shade,outline=SUN)
    d.ellipse((u+1,v,u+14,v+11),fill=OUT,outline=INK)
    d.ellipse((u+3,v+2,u+12,v+9),fill=shade,outline=PALE)
    d.ellipse((u+5,v+3,u+10,v+7),fill=OUT)
    d.line((u+4,v+3,u+6,v+3),fill=PALE)
    d.line((u+1,v+12,u+14,v+12),fill=DARK,width=3)
    counts(d,u+8,v+11,badge,shade)


def staircase(d,x,y,sgn,up,level):
    u=x*16;v=y*16
    a=u+(16 if sgn==1 else -1)
    c=CORN if up else AZURE
    i,j=sorted((a,a+sgn*15))
    d.rectangle((i,v-14,j,v+15),fill=OUT,outline=DARK)
    for z in range(4):
        l,r=sorted((a+sgn*z*4,a+sgn*(z*4+3)))
        t=v-(z+1)*3
        d.rectangle((l,t,r,t+12),fill=STEEL,outline=OUT)
        d.line((l+1,t,r,t),fill=SUN)
    for h in (0,13):
        line=a,v+h,a+15*sgn,v+h-12
        d.line(line,fill=OUT,width=4)
        d.line(line,fill=c,width=2)
    d.rectangle((u,v,u+15,v+15),fill=DEEP,outline=DARK)
    d.line((u+1,v+1,u+14,v+1),fill=c)
    for j in (-4,1):
        i=u+8+sgn*j
        d.line((i,v+4,i+sgn*3,v+7,i,v+10),fill=PALE,width=2)
    counts(d,u+8,v+12,min(4,level),c)


def threshold(d,x,y,down,c=CORN):
    u=x*16;v=y*16
    if not down:bore(d,x,y,1,ICE)
    d.rectangle((u-2,v,u+17,v+15),fill=DEEP,outline=DARK)
    for z in (u,u+14):d.line((z,v+1,z,v+14),fill=c,width=2)
    s=1 if down else -1
    for h in (4,10):
        d.line((u+4,v+h,u+8,v+h+3*s,u+12,v+h),fill=PALE,width=2)


def pair(d,p):
    for w in p.warps:
        x,y=w["at"]
        mode=w["trigger"]
        name=w["to"]["map"]
        if mode=="step":
            # Each pair has a distinct code on the same floor. Assign it
            # by address, so return pads never drift if a map is rebuilt.
            tar=tuple(w["to"]["at"])
            here=p.id.removeprefix("sinnoh_"+HQ)
            there=name.removeprefix("sinnoh_"+HQ)
            a,b=sorted(((here,x,y),(there,*tar)))
            tags={("1f",41,3):(1,AZURE),("1f",32,3):(2,AZURE),("1f",1,8):(3,AZURE),
                  ("1f",41,14):(3,"#a1df83"),("2f",1,3):(2,CORN),
                  ("2f",1,14):(3,CORN),("2f",45,12):(3,CORN),
                  ("2f",18,20):(1,ROSE),("2f",1,22):(2,ROSE),
                  ("2f",52,6):(1,"#a1df83"),("2f",29,13):(2,"#a1df83"),
                  ("3f",6,14):(1,"#ec9bdf"),("3f",17,11):(2,"#ec9bdf"),
                  ("3f",19,11):(3,"#ec9bdf"),("4f",22,3):(1,ROSE),
                  ("4f",8,3):(2,AZURE)}
            portal(d,x,y,*tags[a])
        if mode in ("left","right"):
            # Cabin levels are negative in the tunnel, zero at the shed.
            def level(k):
                if k.endswith(WH):return -3
                return (-1 if k[-3]=="b" else 1)*int(k[-2])
            staircase(d,x,y,1 if mode=="right"else -1,level(p.id)<level(name),abs(level(name)))
        if mode in ("up","down"):threshold(d,x,y,mode=="down")


def locker(d,x,y,n=1,colour=ICEBLUE):
    for z in range(x,x+n):
        a=z*16;t=y*16-9
        d.rectangle((a,t,a+15,t+24),fill=GRAPHITE,outline=OUT)
        d.rectangle((a+1,t+1,a+14,t+4),fill=SUN,outline=STEEL)
        d.rectangle((a+1,t+5,a+14,t+21),fill=colour,outline=DEEP)
        d.line((a+2,t+6,a+2,t+19),fill=SUN)
        for k in (8,10):d.line((a+4,t+k,a+11,t+k),fill=GRAPHITE)
        d.rectangle((a+3,t+13,a+5,t+16),fill=DEEP)
        d.point((a+4,t+14),fill=CORN)


def cargo(d,x,y,n=1,h=1,c=CORN):
    for z in range(y,y+h):
        for w in range(x,x+n):
            a=w*16;v=z*16
            d.rectangle((a,v-6,a+15,v+15),fill=DEEP,outline=DARK)
            d.rectangle((a+1,v-5,a+14,v+1),fill="#ae866a",outline="#694853")
            d.rectangle((a+1,v+2,a+14,v+14),fill="#c39068",outline="#684855")
            d.rectangle((a+3,v+4,a+12,v+12),fill="#a67059",outline="#79534d")
            for i in (2,12):d.line((a+i,v-5,a+i,v+13),fill="#eac180",width=2)
            d.line((a+4,v+5,a+11,v+11),fill="#cb9467",width=2)
            d.line((a+4,v+11,a+11,v+5),fill="#ebb374",width=2)
            d.rectangle((a+6,v-4,a+9,v+3),fill=OUT)
            d.rectangle((a+7,v-4,a+8,v+3),fill=c)


def terminals(d,x,y,n,with_pc=()):
    l=x*16;r=l+n*16-1;t=y*16
    d.rectangle((l,t-2,r,t+15),fill=DEEP,outline=OUT)
    d.rectangle((l+1,t-4,r-1,t+8),fill=ICEBLUE,outline=OUT)
    d.line((l+2,t-3,r-2,t-3),fill=SUN)
    d.line((l+1,t+10,r-1,t+10),fill=STEEL)
    d.line((l+1,t+11,r-1,t+11),fill=AZURE)
    for i in with_pc:monitor(d,x+i,y)
    for u in range(l+3,r-4,16):d.line((u,t+13,u+6,t+13),fill=GRAPHITE)


def recessed(d,rect,colour=AZURE):
    l,t,r,b=rect;l*=16;t*=16;r=r*16+15;b=b*16+15
    d.rounded_rectangle((l+1,t+2,r-2,b-1),5,outline=DEEP,width=3)
    d.rounded_rectangle((l+2,t+3,r-3,b-2),4,outline=colour)
    for i in (l+6,r-12):
        for j in (t+2,b-3):d.line((i,j,i+5,j),fill=PALE,width=2)


def dais(d,x,y,r=16,c=CORN):
    u=x*16+8;v=y*16+8;h=r*2//3
    for a in range(0,5,2):
        d.ellipse((u-r+a,v-h+a,u+r-a,v+h-a),outline=c if a==2 else INK)
    d.polygon([(u-r+4,v),(u-3,v-3),(u,v-h-2),(u+3,v-3),
               (u+r-4,v),(u+3,v+3),(u,v+h+2),(u-3,v+3)],fill=c,outline=DEEP)
    d.ellipse((u-2,v-2,u+2,v+2),fill=PALE,outline=DEEP)


def capsule(d,x,y,w,tone,specimen=False):
    l=16*x;v=16*y+15;r=l+16*w-1;t=v-35
    d.rounded_rectangle((l,t,r,v),6,fill=DEEP,outline=OUT)
    d.rectangle((l+2,t+6,r-2,v-7),fill="#245776",outline=OUT)
    d.rectangle((l+4,t+7,r-4,v-9),fill="#3b97a6")
    for a in (l+5,r-6):d.line((a,t+9,a,v-10),fill="#5cd5c5")
    for a,b in ((l+7,t+10),(r-8,t+15),(l+9,t+21),(r-11,t+12)):
        d.rectangle((a,b,a+1,b+1),fill=ICEGLASS)
    for a in (v-7,t+1):
        d.rounded_rectangle((l,a,r,a+6),2,fill=STEEL,outline=OUT)
        d.line((l+3,a+1,r-3,a+1),fill=SUN)
        for u in (l+3,r-5):d.rectangle((u,a+2,u+2,a+4),fill=DEEP)
        d.line((l+7,a+3,r-7,a+3),fill=tone,width=2)
    if not specimen:
        d.rectangle((l+7,t+13,r-7,t+17),fill=DEEP,outline=OUT)
        d.line((l+10,t+15,r-10,t+15),fill=tone)


def bunk(d,x):
    a=x*16;v=64
    d.rounded_rectangle((a,v-3,a+15,v+31),2,fill=STEEL,outline=OUT)
    d.rectangle((a+1,v,a+14,v+27),fill="#dbedda",outline=DEEP)
    d.rounded_rectangle((a+2,v+1,a+13,v+7),2,fill="#fffbce",outline=ICEBLUE)
    d.rectangle((a+2,v+10,a+13,v+26),fill="#439096",outline="#284967")
    d.rectangle((a+2,v+8,a+13,v+11),fill="#88d2c5",outline="#397477")
    d.line((a+3,v+13,a+3,v+24),fill="#66b6b7")
    d.line((a+3,v+22,a+12,v+22),fill=SUN)
    d.line((a+1,v+29,a+14,v+29),fill=SUN)


def plaque(d,x,y,c=CORN):
    a=x*16;b=y*16
    d.rounded_rectangle((a,b,a+15,b+13),2,fill=DEEP,outline=DARK)
    d.rectangle((a+2,b+2,a+13,b+10),fill=SUN,outline=STEEL)
    d.line((a+3,b+3,a+12,b+3),fill=c,width=2)
    for h in (6,8):d.line((a+4,b+h,a+10,b+h),fill=GRAPHITE)


def gangway(d,x,y,r,b,c=AZURE):
    l=x*16;t=y*16;r=r*16+15;b=b*16+15
    if r-l>=b-t:
        for h in (t+2,b-2):
            d.line((l,h,r,h),fill=INK,width=3)
            d.line((l,h,r,h),fill=c)
            for a in range(l+3,r-6,48):d.line((a,h,a+5,h),fill=PALE)
    else:
        for a in (l+2,r-2):
            d.line((a,t,a,b),fill=INK,width=3)
            d.line((a,t,a,b),fill=c)
            for h in range(t+3,b-6,48):d.line((a,h,a,h+5),fill=PALE)


def starboard(d,p,name):
    def display(f,x,y,n=1,h=1,*args):
        if not cells(x,y,x+n-1,y+h-1)<=p.hard:raise ValueError((name,f.__name__,x,y,"overlaps floor"))
        if f is cargo:f(d,x,y,n,h,*args)
        elif f is terminals:f(d,x,y,n,*args)
        else:f(d,x,y,n)
    def trim(x,y,r,b,c):
        if not cells(x,y,r,b)<=coords(p.dry):raise ValueError((name,x,y,"line across gap"))
        gangway(d,x,y,r,b,c)
    def screen(x,y,n,*slots):display(terminals,x,y,n,1,slots)
    def store(x,y,n=1,h=1,c=CORN):display(cargo,x,y,n,h,c)
    def robes(x,y,n):display(locker,x,y,n)
    for n in p.objects:
        if "BgSign" in n.get("source_script",""):plaque(d,*n["at"])
    for n in p.npcs:
        if n.get("local_id")=="LOCALID_GALACTIC_HQ_DOOR_WEST":
            x,y=n["at"];recessed(d,(x,y,x+1,y),CORN)
            for a in (x*16-2,x*16+31):
                d.rectangle((a,y*16,a+2,y*16+15),fill=DEEP,outline=OUT)
                d.line((a+1,y*16+3,a+1,y*16+9),fill=CORN)
    if name==ET+"1f":
        # Reception looks into the lobby. Records and a keyed service
        # entrance are tucked into the west wing.
        for x in (8,11):screen(x,10,1);screen(x,11,1)
        screen(8,12,4,0)
        robes(3,9,2)
        screen(17,7,2,1)
        robes(2,6,4)
        projection(d,12,7,2)
        trim(11,13,14,14,CORN)
        store(3,14,2)
    elif name==ET+"2f":
        store(4,7,3)
        robes(1,11,2)
        screen(6,8,3,0,2)
        screen(11,6,2,0)
        screen(16,9,3,1)
        trim(10,12,13,12,AZURE)
        robes(16,10,2)
    elif name==ET+"3f":
        screen(4,7,3,1)
        robes(10,4,3)
        store(3,10,2)
        screen(16,7,3,1)
        store(11,9,1,2)
        robes(16,10,2)
        trim(8,11,13,12,AZURE)
    elif name==ET+"4f":
        store(4,7,3)
        screen(8,8,3,0,2)
        robes(6,10,4)
        store(12,5,1,2)
        screen(13,4,2,0)
        screen(18,8,4,0,2)
        recessed(d,(13,6,15,10),CORN)
        trim(11,11,14,12,CORN)
    elif name==WH:
        store(1,5,3,1)
        store(5,6,2,2)
        store(10,6,3,2,AZURE)
        store(14,8,2,2)
        store(1,9,3)
        trim(8,8,9,10,CORN)
        trim(8,5,9,6,CORN)
        for i in (8,9):
            d.line((i*16,45,i*16+15,45),fill=GOLD)
    elif name==HQ+"1f":
        for y in range(14,16):screen(32,y,1)
        screen(28,16,5,3)
        robes(6,18,3)
        screen(15,17,4,1)
        projection(d,5,13,5)
        projection(d,20,13,4)
        recessed(d,(2,19,6,21),AZURE)
        fret(d,25,5,3)
        screen(15,8,3,1)
        store(47,7,2,1,AZURE)
        store(45,20,2)
        store(45,21,2)
        trim(8,19,9,22,CORN)
        trim(22,16,23,17,CORN)
        trim(28,17,29,22,CORN)
        trim(41,19,42,22,AZURE)
        trim(12,19,18,20,AZURE)
        dais(d,22,20,23,CORN)
        for pnt in [(1,15),(12,15),(26,16),(37,20),(46,15)]:
            if pnt in p.hard and pnt[0]!=37:
                a=pnt[0]*16;b=pnt[1]*16
                d.rectangle((a,b,a+15,b+15),fill=STEEL,outline=DEEP)
                d.line((a+1,b+13,a+14,b+13),fill=SUN)
                leaf(d,*pnt)
    elif name==HQ+"2f":
        for x in (40,44):bunk(d,x)
        projection(d,30,2,6)
        for x in (30,34):bench(d,x,9)
        dais(d,33,6,17,AZURE)
        screen(1,12,1,0)
        d.rectangle((624,211,639,239),fill=SUN,outline=OUT)
        d.rectangle((625,212,638,220),fill=ICEBLUE,outline=INK)
        d.rectangle((625,220,638,238),fill=ICEBLUE,outline=INK)
        d.line((627,224,627,231),fill=DEEP,width=2)
        basin(d,41,12,2)
        screen(41,17,2)
        screen(23,12,3,0,2)
        screen(30,18,1,0)
        robes(40,11,3)
        robes(12,19,4)
        store(1,11,2)
        store(46,18,2,1,AZURE)
        recessed(d,(30,5,36,12),AZURE)
        trim(30,19,38,20,AZURE)
        trim(17,5,24,6,CORN)
        trim(1,20,18,21,ROSE)
    elif name==HQ+"3f":
        store(4,11,2,3)
        robes(10,18,4)
        robes(15,18,3)
        screen(24,14,3,1,2)
        screen(32,9,3,1)
        screen(37,6,3,1)
        store(46,15,1,2,AZURE)
        store(33,19,2)
        for x in (7,20):fret(d,x,20,2)
        pipe(d,33,6,4)
        trim(5,20,26,21,CORN)
        trim(20,3,21,10,AZURE)
        trim(25,3,40,4,AZURE)
        trim(41,13,42,21,ROSE)
        trim(27,13,28,18,CORN)
    elif name==HQ+"4f":
        screen(1,6,1)
        book(d,19,93,"#8c4c83")
        # The tall apparatus stands behind the director, leaving his
        # receiving line and two scripted approach tiles unobstructed.
        screen(6,7,5,0,4)
        dais(d,8,5,22,CORN)
        recessed(d,(4,8,13,11),CORN)
        projection(d,10,2,3)
        for x in (6,11):fret(d,x,16,2)
        robes(15,4,2)
        robes(15,11,2)
        trim(8,15,9,18,CORN)
        trim(18,11,19,13,AZURE)
    elif name==HQ+"b1f":
        robes(12,4,2)
        projection(d,6,2,3)
        fret(d,8,5,3)
        store(1,7,2,2)
        trim(5,3,10,4,AZURE)
    elif name==HQ+"b2f":
        store(1,15,4)
        store(17,14,3,2)
        store(27,15,2)
        store(10,7,3,3)
        robes(19,2,3)
        store(24,4,2,2,ROSE)
        store(32,8,2)
        store(42,9,5,1,AZURE)
        store(51,8,2,2)
        store(63,5,2,2,AZURE)
        store(76,9,3)
        store(68,10,2)
        pipe(d,11,15,5)
        pipe(d,22,15,4)
        pipe(d,43,9,4)
        for u in (11,22,32,37):fret(d,u,17,2)
        for u in (41,49,62,70):fret(d,u,11,2)
        trim(6,17,38,18,AZURE)
        trim(6,5,9,15,CORN)
        trim(35,11,74,12,AZURE)
        trim(55,6,56,9,AZURE)
        trim(29,3,49,4,CORN)
        trim(14,4,15,7,CORN)
        trim(14,9,15,11,CORN)
        recessed(d,(19,4,22,6),CORN)
    elif name==HQ+"laboratory":
        projection(d,34,2,2)
        for x in (10,17,21,25,29):capsule(d,x,9,2,ICEGLASS)
        for x in (13,17,21,25,29):
            screen(x,12,2,0)
            robes(x,14,2)
        trim(1,10,34,11,ICEGLASS)
        trim(35,3,37,12,ICEGLASS)
        screen(2,7,4,0,1)
        screen(31,7,2,0)
    elif name==HQ+"control_room":
        for x,y,c in ((2,4,"#ff9bc3"),(14,4,"#88d4ff"),(8,10,"#ffe474")):
            capsule(d,x-1,y,3,c,True)
        screen(7,5,3,0,2)
        d.ellipse((129,78,142,87),fill=ROSE,outline=DARK)
        d.line((132,80,137,80),fill="#ffd1ad",width=2)
        for x in (2,14):
            for y in (7,10):fret(d,x,y,1)
        trim(4,6,5,11,ICEGLASS)
        trim(11,6,12,11,ICEGLASS)
        trim(6,11,10,12,ICEGLASS)
    elif name==HQ+"hall":
        # Upper stage with two side stairs; do not squeeze the entry
        # rows or the east passage where the speech trigger is placed.
        for a in (8,17,18):
            for j in range(4):
                d.line((a*16,112+j*4,a*16+15,112+j*4),fill=DEEP,width=2)
                d.line((a*16,113+j*4,a*16+15,113+j*4),fill=SUN)
        d.rectangle((144,112,271,127),fill=OUT,outline=DARK)
        d.line((144,112,271,112),fill=GOLD,width=2)
        d.line((144,124,271,124),fill=AZURE)
        for a in (9,10,15,16):
            d.rectangle((a*16+2,114,a*16+13,122),fill=DARK,outline=INK)
            for j in (117,119):d.line((a*16+4,j,a*16+11,j),fill=GRAPHITE)
        for a in (9,16):
            d.rectangle((a*16,20,a*16+15,47),fill=DEEP,outline=DARK)
            d.line((a*16+2,22,a*16+13,22),fill=ROSE,width=2)
            for i in (25,36):d.ellipse((a*16+3,i,a*16+12,i+9),fill=DARK,outline=STEEL)
        d.rounded_rectangle((175,17,252,47),2,fill=DARK,outline=INK,width=2)
        d.rectangle((179,21,248,42),fill="#295a80",outline=AZURE)
        for j in range(26,39,5):d.line((181,j,246,j),fill="#3c7994")
        dais(d,13,1,18,CORN)
        recessed(d,(11,3,15,6),CORN)
        for u in (9,12,15):
            for y in (9,14):recessed(d,(u,y,u+1,y+2),AZURE)
        trim(2,12,24,13,CORN)
        trim(24,7,25,11,CORN)


@hall(" ".join(FACILITIES),survey=assign)
def plant(p):
    name=p.id[7:]
    indoor(p,box=corners(p),disjoint=True)
    suites(p)
    def paint(pic):
        col=INDUSTRY
        change=None
        if name.startswith(ET):
            col=ADMIN
            if name==ET+"4f":change=lambda x,y:DECK if x>=13 and y<=10 else ADMIN
        if name==WH or name.startswith(HQ+"b"):col=PLANT
        if name in (HQ+"laboratory",HQ+"control_room"):col=CLEAN
        if name==HQ+"hall":
            col=HALL
            change=lambda x,y:DECK if y<=7 and x<20 else HALL
        if name==HQ+"1f":change=lambda x,y:ADMIN if y>=14 and x<38 else INDUSTRY
        if name==HQ+"2f":change=lambda x,y:CLEAN if x>=39 and y<=7 else INDUSTRY
        if name==HQ+"4f":change=lambda x,y:DECK if x<15 and y<=11 else INDUSTRY
        d=hull(pic,p,col,change)
        starboard(d,p,name)
        pair(d,p)
    p.depth.append(paint)


def bench(d,x,y):
    l=x*16;t=y*16
    d.rounded_rectangle((l,t-6,l+31,t+14),3,fill=OUT,outline=DARK)
    for i in (l+2,l+16):
        d.rounded_rectangle((i,t-5,i+13,t+5),2,fill="#497b95",outline=OUT)
        d.line((i+2,t-4,i+11,t-4),fill="#85c6d2")
        d.rectangle((i,t+6,i+13,t+12),fill="#6ba6b6",outline=DEEP)
        d.line((i+1,t+7,i+12,t+7),fill="#94d6c9")
        d.line((i+7,t-2,i+7,t+1),fill="#416b87")


def projection(d,x,y,w):
    l=16*x;t=16*y-13;r=l+w*16-1
    d.rounded_rectangle((l,t,r,t+27),2,fill=GRAPHITE,outline=OUT)
    d.rectangle((l+2,t+2,r-2,t+22),fill="#224068",outline=DARK)
    d.rectangle((l+4,t+4,r-4,t+20),fill="#236786",outline="#539ac3")
    for u in range(l+8,r-5,7):d.line((u,t+5,u,t+19),fill="#287598")
    for v in range(t+8,t+20,4):d.line((l+5,v,r-5,v),fill="#287598")
    for i in range(3):
        a=l+6+i*4
        d.line((a,t+24,a+1,t+24),fill=SUN if i else CORN)
    if w>2:
        a=l+9;v=t+12
        d.ellipse((a-4,v-5,a+6,v+5),outline=AZURE)
        d.polygon([(a,v-3),(a+4,v),(a,v+3)],fill=PALE)
        d.line((a+12,v+4,a+12,v-2,r-15,v-2,r-15,v+4),fill=AZURE)
        for u in (a+12,r-15):d.rectangle((u-1,v+3,u+1,v+5),fill=CORN)
        d.line((a+16,v-4,r-18,v-4),fill=SUN)
    else:d.line((l+6,t+12,l+10,t+12,l+14,t+7,l+18,t+16,r-9,t+12,r-5,t+12),fill=ICEGLASS)


def pipe(d,x,y,w):
    l=x*16;r=l+w*16-1;t=y*16
    for v in (t+2,t+10):
        d.rectangle((l,v-2,r,v+5),fill=DEEP,outline=OUT)
        d.line((l+1,v,r-1,v),fill=STEEL,width=3)
        d.line((l+1,v-1,r-1,v-1),fill=ICEBLUE)
        for u in range(l+2,r-3,15):
            d.rectangle((u,v-2,u+3,v+4),fill=GRAPHITE,outline=DARK)
            d.line((u+1,v-1,u+2,v-1),fill=CORN)
    a=l+20
    d.ellipse((a,t+3,a+10,t+13),fill=DEEP,outline=OUT)
    d.ellipse((a+1,t+4,a+9,t+12),outline=ROSE)
    d.line((a+2,t+6,a+8,t+10),fill=ROSE,width=2)
    d.point((a+5,t+8),fill=GOLD)


def fret(d,x,y,h):
    a=x*16+3;t=y*16+4;b=t+h*16-9
    d.rectangle((a,t,a+9,b),fill=STEEL,outline=INK)
    for v in range(t+2,b-1,3):
        d.line((a+2,v,a+7,v),fill=INK)
        d.line((a+2,v+1,a+7,v+1),fill=ICEBLUE)
