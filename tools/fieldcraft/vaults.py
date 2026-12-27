"""Short lateral stairs for the letter galleries, working face of the
evolving tunnel, and the sealed / excavated pairs of event halls."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw

from .native import street,coords,local
from .tiles import speckle
from .karst import snug,daylight,chamber,vein,tooth
from .caverns import tracks,exclude_void


INK="#282436"
DARK="#171a2b"
GOLD="#ce9046"
BRASS="#ebbf72"
BONE="#ffeca2"
AMBER="#9e5e3a"
WALLS={
    "olive":("#383741","#534540","#7a6246","#937751","#bea16a","#665b47","#87846c","#a3a17e","#82c5ac"),
    "rust":("#382939","#573543","#734943","#9f5f49","#bf8551","#6a4e4c","#825d55","#a47258","#ffb55c"),
    "rime":("#272f50","#374d70","#4b6f97","#6094b9","#a1d7ea","#585e83","#757ca6","#8e9cbb","#9bfcff"),
    "ore":("#282538","#37384e","#484963","#696780","#9b9caf","#555267","#747182","#8c8b94","#d0e3de"),
    "moss":("#263443","#353f42","#43554c","#596c56","#7f9d7b","#465659","#61726c","#78857c","#89deae"),
    "royal":("#282433","#473947","#694855","#875b5f","#bd8272","#544751","#75636b","#947a75","#ffce7d"),
}


@lru_cache(maxsize=256)
def slab(theme,z):
    *_,edge,base,glint,crystal=WALLS[theme]
    tile=Image.new("RGB",(16,16),base)
    d=ImageDraw.Draw(tile)
    d.line((0,15,0,0,15,0),fill=edge)
    d.line((1,15,1,1,13,1),fill=glint)
    d.point((0,0),fill=WALLS[theme][1])
    for i in range(1+z%3):
        x=3+(z*i+z)%9;y=4+(z+5*i)%10
        d.line((x,y,x+1,y),fill=glint if i==1 else edge)
    if z%8==1:d.line((0,4,4,4,5,6,7,6,8,7),fill=edge)
    return tile


def brickwork(d,box,colors):
    l,t,r,b=box
    d.rectangle(box,fill=colors[0])
    for yy in range(t,b,7):
        i=(yy-t)//7
        for xx in range(l-(7 if i%2 else 0),r,14):
            x=max(l,xx);end=min(r,xx+12)
            if end<=x:continue
            z=speckle(x,yy,238)
            d.rectangle((x,yy,end,min(b,yy+5)),fill=colors[2 if z%4 else 1])
            d.line((x,yy,end,yy),fill=colors[3])
            if z%3==1 and yy+3<b:d.point((min(x+3,end),yy+3),fill=colors[1])


def column(d,x,y,h,c):
    d.rectangle((x-6,y-h,x+6,y),fill=c[1],outline=INK)
    d.rectangle((x-4,y-h,x+3,y),fill=c[3])
    for a in (-3,0,3):d.line((x+a,y-h,x+a,y),fill=c[2])
    for i in (y-h,y-5):
        d.rectangle((x-7,i,x+7,i+5),fill=c[2],outline=INK)
        d.line((x-5,i+1,x+5,i+1),fill=c[4])
    d.rectangle((x-5,y-h+6,x+5,y-h+8),fill=AMBER,outline=INK)
    d.line((x-4,y-h+6,x+4,y-h+6),fill=BRASS)


def jewel(d,u,v,light):
    d.polygon([(u-4,v),(u,v-5),(u+4,v),(u,v+5)],fill=light,outline=INK)
    d.line((u-1,v-1,u,v-3,u+1,v-1),fill="#fff3cc")
    d.line((u-1,v+1,u,v+2,u+1,v+1),fill=AMBER)


def chamber_box(pic,p,theme,*,depth=1):
    """Lit stone between buttresses. Keep a full wall thickness beyond
    the walkable rectangle on all sides, including south exits."""
    c=WALLS[theme]
    pic.paste(DARK,(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic)
    ys,xs=np.nonzero(p.dry)
    a,b,f,g=map(int,(xs.min(),ys.min(),xs.max(),ys.max()))
    l=a*16;t=b*16;r=(f+1)*16-1;end=(g+1)*16-1
    d.rounded_rectangle((l-27,t-31,r+27,end+23),7,fill=c[0],outline=INK,width=2)
    d.rounded_rectangle((l-23,t-29,r+23,end+19),5,fill=c[2],outline=INK,width=2)
    for i in range(4,20,8):
        d.line((l-i,t-26,l-i,end+8,r+i,end+8,r+i,t-26),fill=c[3],width=3)
        d.line((l-18,end+i,r+18,end+i),fill=c[1],width=2)
    brickwork(d,(l-9,t-26,r+9,t-1),c)
    for j,col in enumerate([c[0],c[4],c[2],c[1],c[4],c[0]]):
        d.line((l-14,t-31+j,r+14,t-31+j),fill=col)
    for y in range(b,g+1):
        for x in range(a,f+1):
            pic.paste(slab(theme,speckle(x,y,depth*17)%32),(16*x,16*y))
    for u in (l-11,r+11):
        for j in range(t,end,16):
            d.rectangle((u-7,j,u+7,j+15),fill=c[2],outline=c[1])
            d.line((u-5,j+1,u+5,j+1),fill=c[3],width=2)
        column(d,u,t+4,32,c)
        column(d,u,end+9,22,c)
    for i,x in enumerate((l-1,r+1)):
        d.line((x,t,x,end),fill=c[0],width=2)
        d.line((x+(1 if i==0 else -1),t,x+(1 if i==0 else -1),end),fill=c[5])
    for j,col in enumerate([c[0],c[1],c[5]]):d.line((l,t+j,r,t+j),fill=col)
    d.line((l-13,end+1,r+13,end+1),fill=INK,width=2)
    d.line((l-6,end+3,r+6,end+3),fill=c[4],width=2)
    d.line((l-6,end+6,r+6,end+6),fill=c[2])
    return l,t,r,end


def side_arch(d,x,y,facing,theme,up,*,steps=4):
    c=WALLS[theme]
    sign=-1 if facing=="left" else 1
    u=x*16+(15 if sign==1 else 0)
    v=y*16+7
    def box(a,b,q,h,color,line=None):
        aa,qq=sorted([u+a*sign,u+q*sign])
        d.rectangle((aa,v+b,qq,v+h),fill=color,outline=line)
    box(-1,-16,23,12,c[2],INK)
    box(1,-12,22,8,DARK)
    for j in range(steps):
        w=(j if up else steps-j-1)
        h=5-w*2
        box(j*5+1,-7-w,j*5+5,h,c[2] if up else c[1],INK)
        box(j*5+1,-7-w,j*5+1,h,c[4] if up else c[3])
        box(j*5+2,-7-w,j*5+4,-7-w,c[3])
    for j in (-13,9):
        box(-2,j,21,j+3,AMBER,INK)
        box(-1,j+1,20,j+1,BRASS)
    for j in (-11,10):
        box(-2,j-3,2,j+1,c[4],INK)
    for i,col in ((1,c[0]),(0,BONE if up else "#92dbd9")):
        d.line([(u-10*sign,v-4+i),(u-6*sign,v+i),(u-10*sign,v+4+i)],fill=col,width=2)


def tablet(d,x,y,theme,count=3):
    c=WALLS[theme]
    d.rectangle((x-22,y-18,x+22,y+2),fill=c[0],outline=INK)
    d.rectangle((x-20,y-16,x+20,y),fill=c[4],outline=c[2],width=2)
    d.rectangle((x-17,y-14,x+17,y-2),fill=c[1])
    for i in range(count):
        u=x+round((i-(count-1)/2)*min(9,31/max(1,count-1)))
        d.line((u-2,y-12,u+2,y-12,u+2,y-10),fill=GOLD)
        d.line((u+1,y-9,u-1,y-9,u-1,y-5,u+1,y-5),fill=c[8],width=2)


def prepare(p):
    tracks(p)
    p.land.fill("cave")
    p.habitat={}
    p.indoor=True
    snug(p,pad=(2,2,2,2))


QUARTERS="ruins "+" ".join([
    f.stem[7:] for f in sorted(local("sinnoh","ruins").parent.glob("sinnoh_solaceon_ruins_*.json"))])


@street("sinnoh",QUARTERS,"cave","cave")
def gallery(p):
    prepare(p)
    scroll=bool(p.art["p"] or p.art.get("water_sources"))
    if scroll:p.retire_sheet("5ceeb82b")
    secret="tunnel_room" in p.id
    depth=8 if secret else int(p.id.split("_room_")[1][0]) if "_room_" in p.id else 1
    dead="dead" in p.id
    theme="olive" if not secret else "moss"
    def paint(pic):
        l,t,r,b=chamber_box(pic,p,theme,depth=depth)
        d=ImageDraw.Draw(pic)
        c=WALLS[theme]
        center=(l+r+1)//2
        if scroll:tablet(d,88,29,theme,2 if secret else 6)
        else:jewel(d,center,t-11,c[8])
        # Each descent adds one notch to both flanking columns. The
        # alcoves retain the same depth mark as their parent gallery.
        if not dead:
            if depth>=7:
                # A low stone inlay links the four offering squares.
                # No plinth above floor height on this walking surface.
                cx,cy=88,136
                for radius,line in ((33,c[5]),(31,c[7]),(27,c[5])):
                    d.polygon([(cx-radius,cy),(cx,cy-radius),(cx+radius,cy),(cx,cy+radius)],outline=line)
                for dx in (-16,16):
                    for dy in (-16,16):
                        x=cx+dx;y=cy+dy
                        d.rectangle((x-6,y-6,x+6,y+6),fill=c[6],outline=c[5])
                        d.rectangle((x-5,y-5,x+5,y+5),outline=c[7])
                        if secret:jewel(d,x,y,c[8])
                jewel(d,cx,cy,BRASS)
            for x in (l-11,r+11):
                y=(t+b)//2
                d.rectangle((x-5,y-17,x+5,y+17),fill=c[0],outline=c[4])
                for i in range(depth):
                    v=y+(i*4-(depth-1)*2)
                    d.line((x-2,v,x+2,v),fill=BRASS,width=2)
            for x in (l+4,r-4):
                d.line((x,t+5,x,b-4),fill=c[5],width=2)
                for v in range(t+8,b,16):d.line((x,v,x,v+5),fill=c[7])
        else:
            # Match the parent gallery's notch count. Light up a single
            # corner of the compass rosette for this particular branch.
            west="west" in p.id
            north="north" in p.id
            u=l+18 if west else r-18
            y=t-10
            for x in (l-11,r+11):
                d.rectangle((x-6,y-7,x+6,y+7),fill=c[0],outline=c[4])
                for i in range(depth):
                    v=y+2*i-depth+1
                    d.line((x-3,v,x+3,v),fill=BRASS)
            d.line((l+5,y+3,r-5,y+3),fill=c[1])
            d.line((l+5,y+4,r-5,y+4),fill=c[5])
            for dx in (-1,1):
                for dy in (-1,1):
                    lit=(dx<0)==west and (dy<0)==north
                    px,py=u+dx*4,y+dy*4
                    d.polygon([(px-3,py),(px,py-3),(px+3,py),(px,py+3)],outline=c[0],fill=BRASS if lit else c[4])
                    if lit:d.point((px,py-1),fill=BONE)
            for y in range(t//16,(b+1)//16):
                for x in range(l//16,(r+1)//16):
                    if p.fixed[y,x]:tooth(pic,p,"limestone",x,y,depth+37)
        for edge in p.warps:
            x,y=edge["at"];face=edge["trigger"]
            if face=="down":daylight(d,x,y)
            else:
                dest=edge["to"]["map"]
                up=dead or secret or (dest=="sinnoh_ruins" or ("_room_" in dest and "dead" not in dest and int(dest.split("_room_")[1][0])<depth))
                side_arch(d,x,y,face,theme,up)
    p.depth.append(paint)
    arrival=[tuple(e["at"]) for e in p.warps]
    if dead:
        x,y=arrival[0]
        p.linking([p.spawn,(x,3),(x,2),(int(np.flatnonzero(p.dry[2])[-1 if p.warps[0]["trigger"]=="left" else 0]),2)])
    elif secret or depth==7:
        p.linking([(5,2),(8,3),(7,7),(5,10),(3,7),(5,6)])
        if secret:p.linking([(5,11),(5,2)])
    else:p.linking(arrival+[(5,2),(5,11)])


def single(key,doc):
    exclude_void(doc,single=True)


@street("sinnoh","ruin_maniac_cave_short ruin_maniac_cave_long maniac_tunnel","cave","cave",survey=single)
def dig(p):
    tracks(p)
    x=p.warps[0]["at"][0]
    def lamps(pic):
        d=ImageDraw.Draw(pic)
        side_arch(d,x,7,"right","rust",True,steps=0)
        if x==92:side_arch(d,2,7,"left","olive",False)
        # Branching veins reach the active west face, and timber pit
        # props bracket the changing distance to the surface.
        for a in range(x-8,3,-11):
            for y in (5,9):
                u=a*16+8;v=y*16
                d.rectangle((u-5,v,u+5,v+15),fill=AMBER,outline=INK)
                for j in (-3,2):d.line((u+j,v+2,u+j,v+14),fill=GOLD)
                d.rectangle((u-8,v+3,u+8,v+7),fill=GOLD,outline=INK)
                d.line((u-6,v+4,u+6,v+4),fill=BRASS)
                if y==5:
                    d.rectangle((u-3,v+7,u+3,v+14),fill=GOLD,outline=INK)
                    d.line((u,v+9,u,v+12),fill=BONE,width=3)
        for a in range(5,x-5,14):
            if p.fixed[5,a]:vein(d,a,5,"copper")
    chamber(p,"copper",{},callback=lamps)
    p.linking([(x,7),(x,5),(x-2,5),(x-3,3),(x,7),(x,10)])
    if x>6:p.linking([(x,7),(4,7)] + ([(2,7)] if x==92 else []))


SANCTUARIES={
    "rock_peak_ruins":"rust","route_228_rock_peak_ruins":"rust",
    "iceberg_ruins":"rime","mt_coronet_iceberg_ruins":"rime",
    "iron_ruins":"ore","iron_island_iron_ruins":"ore",
}


@street("sinnoh"," ".join(SANCTUARIES),"cave","cave",survey=single)
def seals(p):
    prepare(p)
    kind=SANCTUARIES[p.id[7:]]
    c=WALLS[kind]
    dots=[a for a in p.data['coord_events'] if "_Dot" in a["source_script"]]
    if dots:
        p.retire_sheet("ee20c3fd")
        assert len(dots)==len({tuple(q["at"]) for q in dots})==7
        p.art["sanctum"]=c[8]
    def paint(pic):
        l,t,r,b=chamber_box(pic,p,kind)
        d=ImageDraw.Draw(pic)
        daylight(d,7,12)
        for x in [l-11,r+11]:
            for y in (72,120,168):
                column(d,x,y+12,29,c)
                jewel(d,x,y,c[8])
        # Reserve the centre for a single offering or the seven pressure plates.
        for n in range(5):
            a,b=l+6+n,r-6-n
            d.rectangle((a,41+n,b,193-n),outline=(c[5],c[7],c[6],c[6],c[5])[n])
        if not dots:
            d.polygon([(120,95),(145,120),(120,145),(95,120)],outline=c[5],width=3)
            d.polygon([(120,99),(141,120),(120,141),(99,120)],outline=c[7],width=2)
            for u,v in ((120,95),(145,120),(120,145),(95,120)):jewel(d,u,v,c[8])
            return
        for x in (88,152):
            column(d,x,32,28,c)
            jewel(d,x,17,c[8])
        for y1,y2,w,line,fill in [(0,30,25,INK,c[1]),(3,28,22,c[3],c[0]),(5,23,20,c[5],c[1])]:
            d.rounded_rectangle((120-w,y1,120+w,y2),2,outline=line,fill=fill)
        for i in range(7):
            u=99+i*7
            d.rectangle((u-2,15,u+2,19),fill=c[0],outline=c[2])
        d.line((103,10,137,10),fill=c[3])
        d.line((103,22,137,22),fill=c[3])
        for x,y in [q["at"] for q in dots]:
            u=x*16+8;v=y*16+8
            d.ellipse((u-7,v-6,u+7,v+7),fill=c[0],outline=c[7])
            d.ellipse((u-7,v-7,u+7,v+6),fill=c[5],outline=c[0])
            d.ellipse((u-5,v-5,u+5,v+4),fill=c[1],outline=c[4])
            d.ellipse((u-3,v-3,u+3,v+2),fill=c[7],outline=c[5])
            d.line((u-1,v-2,u+1,v-2),fill=BONE)
    p.depth.append(paint)
    if dots:p.linking([(7,12)]+[tuple(e["at"])for e in dots]+[(7,2)])
    else:
        x,y=p.objects[0]["at"]
        p.linking([(7,12),(7,8),(x,y+1),(7,2)])


TURN="turnback_cave_"
TURNBACK=[TURN+"entrance",TURN+"pillar_room",TURN+"giratina_room"]
TURNBACK.extend(TURN+"pillar_%d_room_%d"%(a,b)for a in (1,2,3)for b in range(1,7))


def lintel(d,x,y,up,c):
    u=16*x;v=16*y
    if not up:v+=8
    d.rounded_rectangle((u-6,v-11,u+21,v+15),radius=5,fill=c[1],outline=INK)
    d.rounded_rectangle((u-2,v-6,u+17,v+15),radius=4,fill=DARK,outline=INK)
    for i in range(3):
        a=v+4+4*i
        d.rectangle((u-i,a,u+15+i,a+2),fill=c[i+1])
        d.line((u-i,a,u+15+i,a),fill=c[i+2])
    for off in (-8,23):column(d,u+off,v+14,23,c)
    for off in (-5,20):
        d.rectangle((u+off-2,v-11,u+off+2,v-7),fill=c[8],outline=c[1])
    shift=-1 if up else 1
    for line,dy in [(INK,1),(BONE,0)]:
        d.line((u+3,v+7-3*shift+dy,u+7,v+7+shift+dy,u+11,v+7-3*shift+dy),fill=line,width=2)


def terrace(pic,p,theme):
    from scipy import ndimage
    c=WALLS[theme]
    d=ImageDraw.Draw(pic)
    # Low retaining walls form actual impassable rims on the three
    # types of upper platform. The openings deliberately stay open.
    for y in range(2,21):
        for x in range(2,21):
            u=x*16;v=y*16
            if p.dry[y,x]:
                if y in (4,18) and 4<=x<=18 and x not in (10,11,12):
                    d.line((u,v+8,u+15,v+8),fill=c[5])
                    d.line((u,v+9,u+15,v+9),fill=c[7])
                if x in (4,18) and 4<=y<=18 and y not in (10,11,12):
                    d.line((u+8,v,u+8,v+15),fill=c[5])
                    d.line((u+9,v,u+9,v+15),fill=c[7])
                continue
            d.rectangle((u,v,u+15,v+15),fill=c[1])
            brickwork(d,(u,v+4,u+15,v+15),c)
            d.rectangle((u,v,u+15,v+4),fill=c[2],outline=c[1])
            d.line((u+1,v+1,u+13,v+1),fill=c[4])
            if p.dry[y+1,x]:d.line((u,v+15,u+15,v+15),fill=INK,width=2)
    for i in (4,18):
        for j in (4,18):
            if p.dry[j,i]:jewel(d,i*16+8,j*16+8,c[7])
    # A lamp on each accessible side of a tall corner post.
    blockage=p.fixed.copy()
    blockage[:2,:]=blockage[:,21:]=blockage[21:,:]=blockage[:,:2]=False
    corners=blockage&(ndimage.convolve(blockage.astype(int),np.ones((3,3),int))==4)
    for x,y in sorted(coords(corners)):
        if p.dry[y+1,x]:
            column(d,x*16+8,y*16+14,24,c)
            jewel(d,x*16+8,y*16+4,c[8])


@street("sinnoh"," ".join(TURNBACK),"cave","cave",survey=single)
def catacomb(p):
    from .neighbours import station
    prepare(p)
    p.art["camera_bounds"]=[0,0,368,368]
    name=p.id.split(TURN)[1]
    styles={"pillar_room":"royal","entrance":"olive","giratina_room":"ore"}
    ranked=name not in styles
    grade=int(name[7]) if ranked else 0
    theme=("olive","moss","ore","royal")[grade] if ranked else styles[name]
    c=WALLS[theme]
    if not ranked:p.retire_sheet("5ceeb82b","11ef978b","cb5c304f")
    if name=="giratina_room":station(p,{"ITEM":(9,14)})
    def draw(pic):
        room=p.dry.copy()
        # The north arch projects a tile above the frieze.
        p.dry[1,11]=False
        chamber_box(pic,p,theme,depth=grade+1)
        p.dry[:]=room
        d=ImageDraw.Draw(pic)
        terrace(pic,p,theme)
        for x in (2,20):side_arch(d,x,11,"left" if x==2 else "right",theme,True,steps=0)
        lintel(d,11,1,True,c)
        lintel(d,11,20,False,c)
        if ranked:
            # Notches on side pillars repeat the number of the current
            # passage. Avoid covering the smashable stones on the floor.
            for x in (21,346):
                for y in (80,245):
                    column(d,x,y+25,32,c)
                    for j in range(grade):
                        d.line((x-3,y+5+j*4,x+3,y+5+j*4),fill=BRASS,width=2)
            for x,y in [(i,j) for i,j in ((11,8),(11,14),(8,11),(14,11)) if p.dry[j,i]]:
                for a in range(-1,2):
                    if x==11:
                        for b in range(3):
                            d.line(((x+a)*16,y*16+3+b*5,(x+a)*16+15,y*16+3+b*5),fill=c[5],width=2)
                            d.line(((x+a)*16,y*16+4+b*5,(x+a)*16+15,y*16+4+b*5),fill=c[7])
                    else:
                        for b in range(3):
                            d.line((x*16+3+b*5,(y+a)*16,x*16+3+b*5,(y+a)*16+15),fill=c[5],width=2)
                            d.line((x*16+4+b*5,(y+a)*16,x*16+4+b*5,(y+a)*16+15),fill=c[7])
        elif name=="entrance":
            daylight(d,11,16)
            tablet(d,184,235,theme)
        elif name=="pillar_room":
            d.rounded_rectangle((139,139,228,225),5,fill=c[1],outline=INK,width=2)
            d.rectangle((145,144,222,218),fill=c[3],outline=c[4])
            for n in range(3):
                u=184+(n-1)*23
                column(d,u,207,66 if n==1 else 43,c)
                jewel(d,u,170 if n==1 else 183,c[8])
            tablet(d,184,236,theme)
        else:
            d.rounded_rectangle((122,112,245,184),5,fill=c[1],outline=INK,width=2)
            for x in (141,159,209,227):column(d,x,179,49,c)
            jewel(d,184,151,"#c173a9")
            for i in range(3):
                d.ellipse((166+i*4,225+i*2,202-i*4,239-i*2),fill=("#3e293c","#b785c7","#642c67")[i])
            tablet(d,184,202,theme)
    p.depth.append(draw)
    p.linking([(11,1),(20,11),(11,20),(2,11),(11,1)])
    if not ranked:p.linking([(11,20),(11,15)]+([(11,16)] if name=="entrance" else []))


SNOW="temple "+" ".join("snowpoint_temple_b%df"%n for n in range(1,6))


def permafrost(pic,p):
    """An uninterrupted sheet with a bevel only at the outer rim.
    Chips in the ice must not look like a surface the party can stop on."""
    from scipy import ndimage
    sheet=np.asarray(p.data["physics"]["slide"])==255
    h,w=sheet.shape
    dry=np.repeat(np.repeat(sheet,16,axis=0),16,axis=1)
    rim=ndimage.distance_transform_cdt(dry)
    pixels=np.array(pic)
    yy,xx=np.indices(rim.shape)
    beam=((xx+yy*2)%69)
    pixels[dry]=(103,175,213,255)
    pixels[(beam<22)&dry]=(125,196,226,255)
    pixels[((beam==4)|(beam==6)|(beam==25))&dry]=(166,222,240,255)
    pixels[(beam>54)&dry]=(95,171,211,255)
    pixels[rim==3]=(152,218,237,255)
    pixels[rim==2]=(202,246,255,255)
    pixels[rim==1]=(58,101,159,255)
    pic.paste(Image.fromarray(pixels))
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(sheet)):
        u=x*16+7;v=y*16+8
        if speckle(x,y,318)%12==3:
            d.line((u,v-3,u,v+3),fill="#e4feff")
            d.line((u-2,v,u+2,v),fill="#ffffff")
        elif speckle(x,y,841)%7==2:
            d.line((u-3,v+2,u+2,v),fill="#b9e5f0")


def floes(pic,p):
    c=WALLS["rime"]
    l,t,r,b=chamber_box(pic,p,"rime")
    d=ImageDraw.Draw(pic)
    floor=p.dry
    for y in range(t//16,b//16+1):
        for x in range(l//16,r//16+1):
            if floor[y,x]:continue
            u=x*16;v=y*16
            if all(p.dry[j,i] for i,j in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))):
                tooth(pic,p,"glacier",x,y,speckle(x,y,196))
            else:
                d.rectangle((u,v,u+15,v+15),fill=c[1])
                brickwork(d,(u,v+3,u+15,v+15),c)
                d.line((u,v,u+15,v),fill=c[0],width=2)
                d.line((u+1,v+1,u+14,v+1),fill=c[4],width=2)
                if y>t//16 and floor[y-1,x]:
                    d.line((u+1,v+1,u+14,v+1),fill="#e7feff",width=2)
                if y<b//16 and floor[y+1,x]:
                    d.line((u,v+15,u+15,v+15),fill=INK)
    permafrost(pic,p)
    for x,y in p.monoliths:
        u=x*16+8;v=y*16+14
        column(d,u,v,36,c)
        jewel(d,u,v-14,c[8])
        d.line((u-6,v-36,u+6,v-36),fill="#ebfdff",width=2)
    for row in p.warps:
        x,y=row["at"];face=row["trigger"]
        if face=="down":daylight(d,x,y)
        else:side_arch(d,x,y,face,"rime",face=="right")
    if p.id=="sinnoh_temple":
        tablet(d,136,107,"rime")
        for x in (121,136,151):
            column(d,x,88,45,c)
            jewel(d,x,69,"#e2fcff")
    if p.id.endswith("_b4f"):
        # The end of this skid is in ordinary walking space. Leave the
        # square open for Strength, the ice in front of it remains visible.
        d.rectangle((113,257,126,270),outline=c[1])
        for x in (114,123):
            for y in (258,267):
                d.rectangle((x,y,x+2,y+2),fill=BRASS)
    if p.id.endswith("_b5f"):
        d.rectangle((162,194,205,220),outline=c[4])
        d.line((167,218,200,218),fill=BRASS,width=2)
        for x in (9,13):
            column(d,16*x+8,205,24,c)
            jewel(d,16*x+8,193,c[8])


@street("sinnoh",SNOW,"cave","cave",survey=single)
def temple(p):
    prepare(p)
    p.data["frozen_floor"]=True
    p.monoliths=[]
    if p.art["p"] or p.art.get("water_sources"):
        models=p.art["p"]+p.art.get("water_sources",[])
        p.monoliths=[(x,y)for name,x,y,*_ in models if "79d3b11a" in name]
        p.retire_sheet("ee20c3fd","79d3b11a")
    p.depth.append(lambda pic:floes(pic,p))
    circuits={
        "temple":[(8,13),(8,7),(14,3),(8,13)],
        "snowpoint_temple_b1f":[(4,3),(11,13),(14,3),(4,3)],
        "snowpoint_temple_b2f":[(6,3),(4,8),(9,13),(14,3),(6,3)],
        "snowpoint_temple_b3f":[(6,3),(10,9),(14,3),(6,3)],
        "snowpoint_temple_b4f":[(6,3),(5,18),(14,3),(6,3)],
        "snowpoint_temple_b5f":[(8,3),(11,13),(8,3)],
    }
    p.linking(circuits[p.id[7:]])
