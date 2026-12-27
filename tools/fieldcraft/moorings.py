"""One vessel on four actually different shores. Signs follow the same dock as the exits."""
from PIL import Image, ImageDraw
import numpy as np
from .districts import district,notice,row,pads
from .native import street
from .bungalows import FOLDER
from .tiles import speckle,surface
from .east_unova import anchor_mark


def hull():
    """Draw on a north-south keel. The active gangways are separate from the ship."""
    im=Image.new("RGBA",(160,320))
    d=ImageDraw.Draw(im)
    metal="#8295b3"
    sky="#acc2cf"
    dark="#3f4f77"
    black="#26344e"
    cream="#ffebb5"
    red="#bb4d46"
    for cut,col in [(0,black),(2,"#2a4f80"),(6,"#4677a6"),(8,"#78afcb"),(10,black),
                    (12,sky),(15,metal),(17,black),(19,"#daaa72")]:
        pts=[(80,2+cut),(101,12+cut),(144-cut,64),(159-cut,99),(154-cut,265),
             (139-cut,311-cut//2),(116,319-cut),(43,319-cut),(20+cut,311-cut//2),
             (5+cut,265),(cut,99),(15+cut,64),(59,12+cut)]
        d.polygon(pts,fill=col)
    for l in range(28,134,5):
        y=40+max(0,(abs(80-l)-6)*5//4)
        d.line((l,y,l,284),fill="#b08861")
        d.line((l+1,y,l+1,284),fill="#f3c383")
    for k in (0,1):
        for i in range(13):
            v=88+i*14
            x=(8 if k==0 else 145)+(2 if v<100 else 0)
            d.rectangle((x,v,x+5,v+8),fill=sky,outline=black)
            d.line((x+1,v+1,x+3,v+1),fill="#eef7fa")
    for i in range(12):
        x=30+i*9
        d.rectangle((x,282,x+5,293),fill=dark,outline=black)
        d.line((x+1,283,x+4,283),fill=sky)
    # Raised bridge, sloping glass, flying deck, funnels and radar mast.
    def deck(l,t,r,b):
        d.rounded_rectangle((l+3,t+11,r+3,b+11),radius=5,fill="#826963")
        d.rounded_rectangle((l,t,r,b+7),radius=5,fill=dark,outline=black,width=2)
        for x in range(l+5,r-3,7):
            d.rectangle((x,b+1,x+2,b+3),fill="#9ed5df")
        d.rounded_rectangle((l,t-3,r,b),radius=5,fill=metal,outline=black,width=2)
        d.line((l+6,t,r-6,t),fill="#e3f0ee",width=2)
        d.rectangle((l+6,t+7,r-6,b-6),fill=sky,outline=dark)
        for v in range(t+14,b-10,8):d.line((l+7,v,r-7,v),fill="#98adbd")
    deck(43,203,116,262)
    deck(32,127,127,181)
    deck(20,91,139,129)
    for x in range(29,131,13):
        d.polygon([(x+2,100),(x+12,100),(x+10,117),(x,117)],fill="#446d94",outline=dark)
        d.line((x+3,107,x+7,102),fill="#a5e0de",width=2)
        d.line((x+2,115,x+9,115),fill="#39527b",width=2)
    for x in (60,100):
        d.rectangle((x-9,191,x+9,228),fill=metal,outline=black,width=2)
        d.rectangle((x-8,198,x+8,208),fill=red)
        d.rectangle((x-7,209,x-4,225),fill=sky)
        d.ellipse((x-10,185,x+10,197),fill=dark,outline=black,width=2)
        d.ellipse((x-6,188,x+6,194),fill=black)
    for x,y,r in [(80,64,13),(80,150,27),(80,238,14)]:
        d.ellipse((x-r,y-r+5,x+r,y+r+5),fill=dark,outline=black)
        d.ellipse((x-r,y-r,x+r,y+r),fill=sky,outline=black)
        d.ellipse((x-r+4,y-r+4,x+r-4,y+r-4),fill=metal,outline=dark)
        d.arc((x-r+2,y-r+2,x+r-2,y+r-2),190,318,fill=cream,width=2)
        d.ellipse((x-4,y-4,x+4,y+4),fill=dark,outline=black)
    d.rectangle((77,40,82,150),fill=metal,outline=black)
    d.line((79,42,79,149),fill=cream)
    d.rectangle((39,67,120,71),fill=metal,outline=black)
    for x in [43,114]:
        d.rectangle((x,60,x+2,74),fill=dark,outline=black)
        d.rectangle((x,60,x+1,62),fill=cream)
    d.polygon([(82,42),(118,49),(101,52),(116,59),(82,55)],fill=red,outline=black)
    d.line((83,44,111,49),fill="#ffb25c",width=2)
    d.line((40,67,79,41,120,67),fill=dark)
    return im


def create():
    hull().save(FOLDER/"town_launch.png")
    for span in (2,3):
        for open_ in (0,1):
            im=Image.new("RGBA",(span*16+18,26))
            d=ImageDraw.Draw(im)
            ink="#40455f"
            if open_:
                d.rectangle((4,4,im.width-1,24),fill="#ab7853",outline=ink)
                for j in range(6,im.width,5):d.line((j,5,j,21),fill="#e0b273")
                for y in (3,20):
                    d.rectangle((4,y,im.width-1,y+2),fill="#a7b1b4",outline=ink)
                lamp="#98ed96"
            else:lamp="#ea785f"
            for a,b in ((6,2),(6,19)):
                d.rectangle((a-3,b-2,a+2,b+4),fill="#5f687d",outline=ink)
                d.rectangle((a-2,b-2,a+1,b+1),fill=lamp)
            if open_:
                d.line(((6,9),(10,12),(6,15)),fill="#fff6d7",width=2)
            else:
                d.ellipse((0,6,13,18),fill="#a34c50",outline=ink)
                d.line((3,12,10,12),fill="#ffead6",width=2)
            im.save(FOLDER/("town_pier_%d_%d.png"%(span,open_)))


def vessel(p,phase,x,y,stops):
    # A hull cannot be walked through or surfed through. The live map
    # copy applies this mask only while the ship is present.
    assert all(spot in p.ports for spot in stops)
    alpha=np.asarray(hull())[:,:,3].reshape(20,16,10,16)
    exclude=[]
    for dy,dx in zip(*np.nonzero((alpha>128).sum((1,3))>48)):
        a=x+int(dx);b=y+int(dy)
        if p.inside((a,b)):
            if p.dry[b,a]:raise ValueError((p.id,"on foot under hull",a,b))
            if p.wet[b,a]:exclude.append([a,b])
    for a,b in stops:
        for j in range(a+1,x+1):
            if p.wet[b,j] and [j,b] not in exclude:exclude.append([j,b])
    p.data["unova_berth"]={"index":phase,"at":[x,y],"stops":stops,"blocked":exclude}
    p.data["unova_dynamic_exits"]=True
    if exclude:p.data["street_plan"]=1


@district("b2","21",base="sand",path="shell",yards=False)
def seaside(p):
    from .headwaters import shoals
    shoals(p)
    vessel(p,1,35,35,[(32,39),(32,49)])
    next(w for w in p.warps if w["at"]==[32,39])["to"]["at"]=[13,6]
    p.lane(3,(32,39),(32,49),(23,49))
    p.lane(2,(30,39),(30,43),(32,43))
    p.square("plank",(30,39,33,43),(31,44,33,45),(31,48,33,50))
    p.square("plank",(32,46,33,47))
    p.square("shell",(24,49,25,49))
    p.lane(2,(14,49),(14,47),(11,47),(11,45))
    p.linking([(24,49),(31,49),(32,47),(31,39)])
    p.linking([(14,49),(11,47)])
    p.depth.append(anchor_mark(31,44))
    notice(p,30,52,"海边码头  ·  沿木栈道往北是前甲板，南端通向后甲板。绿灯时才能登船。")
    def rails(pic):
        d=ImageDraw.Draw(pic)
        for x,y1,y2 in [(30,39,43),(33,40,48)]:
            v=y1*16
            b=y2*16+14
            u=16*x+(1 if x==30 else 14)
            d.line((u,v,u,b),fill="#644953",width=4)
            d.line((u-1,v,u-1,b),fill="#dbbb80",width=2)
            for h in range(v,b,22):
                d.rectangle((u-3,h,u+3,h+7),fill="#845b46",outline="#504050")
                d.line((u-2,h+1,u+2,h+1),fill="#fae4a0",width=2)
    p.depth.append(rails)


@district("b2","b2_zone_233",base="snow",path="snowpath",yards=False)
def crater(p):
    vessel(p,2,44,38,[(42,49)])
    # Remove a permanent ship image and the old plank. Keep the outer
    # rock formations, encounter patches, shortcuts and both cave doors.
    p.data["name"]="巨人洞窟·冰原"
    # Do not put a running player on the other end's own step warp.
    for w in p.warps:
        if w.get("source_warp")!="ice_stairs":continue
        east=w["at"]==[34,71]
        w["to"].update(at=[49 if east else 33,71],arrival_from=[48 if east else 34,71],
                       facing="right" if east else "left")
        w["settled"]=True
    p.lane(3,(26,78),(26,63),(29,61),(33,61),(33,40),(40,40),(40,49),(42,49))
    p.lane(3,(62,22),(62,29),(73,29),(73,32),(75,32),(75,55),(66,55),(66,45),(60,43),(60,63),(58,65),(54,65),(54,70),(48,70))
    p.lane(2,(49,70),(49,64))
    p.lane(3,(26,65),(31,66),(31,70),(34,70))
    p.lane(2,(48,71),(48,69))
    p.lane(2,(34,71),(33,70))
    p.lane(2,(67,46),(67,43),(60,43))
    p.existing((18,60,35,78),(73,29,78,56),(58,29,76,30),(60,21,63,29))
    p.linking([(26,78),(33,47),(41,49)])
    # A one-cell break in the eastern tree line leads round the end
    # of the ridge to the star piece, without removing a tree.
    from .districts import reopen
    reopen(p,(72,66,72,67))
    p.lane(2,(75,55),(75,60),(72,63),(73,64),(73,67),(72,67),(72,72))
    p.existing((72,56,76,72))
    p.linking([(62,22),(49,65),(48,70),(75,55),(72,72)])
    from .frostline import glacier
    glacier(p)


@district("b2","frigate_driftveil frigate_giant frigate_seaside frigate_p2",path="teak",yards=False)
def vessel_deck(p):
    cold=p.id.endswith("giant")
    if p.id.endswith("driftveil"):
        p.data["unova_staging"]={"u2_frigate_port":{"story":[11,31],"guest1":[10,32],"guest2":[13,30],
           "lines":{"guest1":"我和黑连把跳板守住了。","guest2":"谁允许你们登船的？"}}}
    shift=14 if cold else 0
    def course(*points):
        p.lane(3,*[(a+shift,b) for a,b in points])
    course((8,29),(12,29),(12,16),(24,16),(24,46),(12,46),(12,29))
    course((18,14),(18,17))
    course((18,49),(18,45))
    course((12,16),(12,7),(24,7),(24,16))
    stops=[(9,29),(18,15),(18,48)]
    if not cold:
        course((17,17),(17,15))
        course((17,44),(17,46))
        stops.extend([(17,17),(17,44)])
    if p.id.endswith("seaside"):
        p.lane(2,(13,6),(13,8))
        stops.append((13,6))
        next(w for w in p.warps if w["at"]==[8,29])["to"]["at"]=[31,49]
        next(w for w in p.warps if w["at"]==[14,6])["to"]["at"]=[31,39]
    p.linking([(x+shift,y) for x,y in stops])
    p.existing((0,0,p.w-1,p.h-1))
    def footlights(pic):
        d=ImageDraw.Draw(pic)
        foredeck(pic,p,shift)
        for u in (12+shift,24+shift):
            for v in (17,20,23,26,33,36,39,42,45):
                a=u*16+6
                b=v*16+5
                d.ellipse((a-2,b-2,a+4,b+4),fill="#765f54",outline="#524457")
                d.rectangle((a,b,a+2,b+2),fill="#fee58b")
        for x,y in p.ports:
            if y in (29,6):
                anchor_mark(x,y)(pic)
                continue
            u=x*16
            v=y*16
            if y in (14,43):v+=11
            for k in range(4):
                d.rectangle((u+4*k,v,u+4*k+3,v+4),fill="#fbcc55" if k%2 else "#3f485a")
    p.depth.append(footlights)


# Machinery is mounted along the service aisles. Previously the two
# side galleries looked open from above but were sealed on all sides.
DARK="#1e263c"
RIM="#435376"
STEEL="#889bb4"
LIGHT="#d5e4d8"
BRASS="#f6c55c"
SEA="#5dcac0"


def turbine(d,u,v,r,rotation):
    from math import pi,cos,sin
    for k,c in ((r+4,DARK),(r+3,STEEL),(r+2,RIM),(r,STEEL),(r-1,DARK)):
        d.ellipse((u-k,v-k,u+k,v+k),fill=c)
    for i in range(9):
        def pt(a,w):
            theta=pi*(i+a+rotation)*2/9
            return (u+round(w*cos(theta)),v+round(w*sin(theta)))
        d.polygon([pt(0,4),pt(.1,r-3),pt(.36,r-2),pt(.77,r-6),pt(.43,4)],fill=RIM)
        d.line((pt(.17,5),pt(.17,r-3),pt(.42,r-3)),fill=STEEL)
    d.ellipse((u-6,v-6,u+6,v+6),fill=STEEL,outline=DARK)
    d.ellipse((u-3,v-3,u+3,v+3),fill=RIM,outline=LIGHT)


def accumulator(d,x,y,tone):
    a=x*16;v=y*16
    d.rounded_rectangle((a-1,v-8,a+48,v+47),5,fill=DARK,outline=RIM)
    d.rounded_rectangle((a+1,v-9,a+46,v+41),4,fill=RIM,outline=STEEL,width=2)
    for u in (a+10,a+24,a+38):
        d.rounded_rectangle((u-6,v-3,u+5,v+34),4,fill="#295072",outline=DARK)
        d.rectangle((u-4,v,u+3,v+29),fill=tone)
        for j in (2,24):
            d.line((u-3,v+j,u+2,v+j),fill=LIGHT)
        d.line((u-3,v+3,u-3,v+24),fill=LIGHT,width=2)
        d.line((u+3,v+5,u-2,v+13),fill="#e3f6d0")
        for j in (v-5,v+32):d.rectangle((u-4,j,u+3,j+4),fill=STEEL,outline=DARK)
    for u in (a+4,a+20,a+36):
        d.line((u,v+43,u+6,v+43),fill=BRASS,width=2)


def engine_plate(d,x,y):
    u=x*16+8;v=y*16+8
    for r,c in [(19,DARK),(17,STEEL),(15,SEA),(13,RIM),(10,DARK),(7,SEA),(4,LIGHT)]:
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    for i in (-1,1):
        for j in (-1,1):
            a=u+i*12;b=v+j*12
            d.line((a,b,a+2*i,b+2*j),fill=BRASS,width=3)


@district("b2","b2_zone_561 b2_zone_564",base="slate",path="quay")
def engine(p):
    from .plan import cells
    from .habitation import init,exhibit
    alt=p.id.endswith("_564")
    p.data["name"]="等离子驱逐舰·动力舱"
    floor=cells(3,9,27,12)|cells(13,13,17,18)|cells(11,18,19,26)|cells(7,25,23,27)
    floor|=cells(7,27,9,38)|cells(21,27,23,38)|cells(14,36,16,38)|cells(2,39,28,61)
    floor|=cells(3,62,10,62)|cells(20,62,27,62)
    # Four cells in each bank. Retain the central and both lateral
    # service aisles even when an encounter is active on one side.
    units=[(x,y)for x in (4,10,18,24)for y in (43,50)]
    wall=set().union(*(cells(x,y,x+2,y+2)for x,y in units))
    wall|=cells(11,58,13,58)|cells(17,58,19,58)|{(13,37),(17,37)}
    allowed=init(p,(15,55) if alt else (15,22),(0,5,32,64),floor,wall=wall)
    p.art["field_framing"]={"zoom":1.59}
    if alt:
        # An isolated White 2 layout. No campaign warp, battle or item flags
        # are copied into the album. The floor and cast use their own grid.
        figures=[]
        for i,name,face,line in [
            (6,"检修队员","down","蓄能器是从右往左停的。你看，最西边一排的指针还没归零。"),
            (19,"船医","up","值班表上还有人没回来。我就在这里等到最后一班。"),
            (4,"等离子队员","left","最后一批冷藏箱卸下来了，轮到我们撤了。"),
            (2,"等离子队员","down","走左边的栈桥吧，我在上面挂了两盏灯。"),
            (0,"等离子队员","right","涡轮早就停了，可是脚下的铁板还在发烫。"),
            (9,"等离子队员","left","连到下层舱门的升降台已经封死。关掉它的时候，整艘船都安静了。"),
            (18,"等离子队员","down","以前绿灯亮起的时候，东边通实验室，西边通舰桥。")]:
            actor=p.data["unova_cast"][i]
            figures.append(dict(at=actor["at"],local_id=actor["local_id"],name=name,
                                facing=face,role="recollection",unova_gfx=actor["model"],lines=[line]))
        assert not p.warps
        p.data["facility_room"]=dict(title="驱逐舰 · 停机以后",kind="alternative",doors=[],cast=figures)
    for person in p.data["unova_cast"]:
        if tuple(person["at"]) not in allowed:raise ValueError(("engine",person))
    exhibit(p,13,58,"西侧检修道　在两排蓄能器之间横穿，可进入左右两侧的器材间。")
    exhibit(p,19,58,"动力舱　沿两侧的栈桥向北。三处绿灯地板连接上层各舱室。" if not alt else "动力舱　检修期间停用升降装置。")
    p.linking([(5,9),(4,11),(13,11),(26,11),(18,11),(15,17),(14,21),(8,28),
               (8,40),(15,37),(4,47),(26,48),(26,62),(4,62),(15,59),(22,39),(22,27),(16,21)])
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width-1,pic.height-1),fill=DARK)
        # A sunken machinery trench with two walkways and a central pod.
        for u in (26,68,188,301,423,465):
            for i,c in enumerate((RIM,STEEL,LIGHT,STEEL,RIM)):
                a=u+2*i
                d.line((a,171,a,659),fill=c,width=2)
            for j in range(193,636,32):
                d.rectangle((u-3,j,u+11,j+4),fill=STEEL,outline=DARK)
        for x,y,r in [(68,281,44),(412,281,44),(68,378,36),(412,378,36),
                      (52,494,37),(436,494,37),(247,496,63)]:
            turbine(d,x,y,r,y%5)
        for x,y in sorted(floor):
            a=x*16;b=y*16
            mat="quay" if y<28 or 13<=x<=17 or y in (40,41,47,48,55,56,60) else "basalt"
            pic.paste(surface(mat,speckle(x,y)%6),(a,b))
            for di in [-1,1]:
                if (x+di,y) not in floor:
                    u=a if di<0 else a+15
                    d.rectangle((min(u,u+di*5),b,max(u,u+di*5),b+15),fill=RIM,outline=DARK)
                    d.line((u+di,b,u+di,b+14),fill=LIGHT)
                    d.line((u+di*3,b+3,u+di*3,b+11),fill=BRASS)
                if (x,y+di) not in floor:
                    v=b if di<0 else b+15
                    d.rectangle((a,min(v,v+di*8),a+15,max(v,v+di*8)),fill=RIM,outline=DARK)
                    d.line((a,v+di,a+15,v+di),fill=LIGHT)
                    d.line((a+3,v+4*di,a+12,v+4*di),fill=SEA)
        for x,y in units:
            accumulator(d,x,y,"#7397c8" if y==50 else SEA)
        for x in (11,17):cabinet_row(d,x,58)
        for x,y in p.ports:engine_plate(d,x,y)
        if alt:
            for x,y in [(15,21),(4,10),(26,10)]:
                a=x*16+8;v=y*16+8
                for size,c in [(18,RIM),(15,STEEL),(12,DARK)]:
                    d.ellipse((a-size,v-size,a+size,v+size),fill=c)
                for i in (-1,1):d.line((a-7,v-7*i,a+7,v+7*i),fill=BRASS,width=3)
        for x in (10,20):
            for y in (30,36):
                u=x*16+(2 if x==10 else 13);v=y*16
                d.rectangle((u-4,v-10,u+5,v+2),fill=STEEL,outline=DARK)
                d.rectangle((u-2,v-7,u+3,v-3),fill=BRASS if alt and x==10 else RIM if alt else SEA)
        for x0,y0 in units:
            u=x0*16+3;v=y0*16+38
            d.rectangle((u,v,u+41,v+5),fill=DARK)
            for j in range(8):
                a=u+j*5+2
                d.line((a,v+2,a+2,v+2),fill=(BRASS if x0==4 and j<3 else RIM) if alt else SEA,width=2)
        for x in (7,21):
            for y in range(28,39):
                for j in (0,38):
                    a=x*16+j+5;v=y*16
                    d.line((a,v,a,v+15),fill=RIM,width=3)
                    d.line((a+1,v,a+1,v+15),fill=BRASS)
        for y in (40,47,55):
            v=y*16+12
            for u in (134,359):
                s=1 if u>180 else -1
                d.line((u-5*s,v-5,u+2*s,v,u-5*s,v+5),fill="#4d6992",width=4)
                d.line((u-5*s,v-5,u+2*s,v,u-5*s,v+5),fill="#f8eb9e",width=2)
        for x in (11,20):
            for y in (25,26,27):
                d.line((x*16+2,y*16+3,x*16+8,y*16+8,x*16+2,y*16+13),fill=RIM,width=2)
    p.depth.append(paint)


def cabinet_row(d,x,y):
    for j in range(3):
        u=(x+j)*16;v=y*16
        d.rectangle((u,v-8,u+15,v+15),fill=RIM,outline=DARK)
        d.rectangle((u+1,v-7,u+14,v+6),fill=STEEL,outline=LIGHT)
        d.rectangle((u+3,v-5,u+12,v+2),fill=DARK)
        d.line((u+4,v,u+7,v-2,u+11,v-1),fill=SEA)
        d.line((u+4,v+9,u+11,v+9),fill=BRASS)

def foredeck(pic,p,shift):
    """Capped bow and raised gunwales. The yellow landing and the
    centre walk remain fully clear of cables, rope coils and cleats."""
    d=ImageDraw.Draw(pic)
    def edge(u,v,w,h):
        d.rectangle((u,v,u+w-1,v+h-1),fill="#4d566b",outline=DARK)
        d.line((u+1,v+1,u+w-2,v+1),fill=LIGHT,width=2)
        d.line((u+1,v+h-3,u+w-2,v+h-3),fill="#2f3e5b",width=2)
        for a in range(u+4,u+w-1,11):
            d.rectangle((a-1,v+5,a+1,v+8),fill=STEEL)
            d.point((a,v+6),fill=LIGHT)
    for side in (-1,1):
        for x,y in [(7,6),(7,7),(8,8),(8,9)]:
            a=18+side*x+shift
            assert p.fixed[y,a]
            u=a*16;v=y*16
            l=u+3+(3 if side<0 else 0)
            d.rectangle((l-2,v,l+8,v+15),fill="#536378",outline=DARK)
            d.line((l,v,l,v+15),fill=LIGHT,width=2)
            d.line((l+5,v,l+5,v+15),fill=STEEL,width=2)
        for x,y in [(25,7),(26,9)]:
            a=(x if side==1 else 36-x)+shift
            u,v=a*16+8,y*16+8
            d.ellipse((u-5,v-5,u+5,v+5),fill=STEEL,outline=DARK)
            d.ellipse((u-3,v-5,u+3,v+1),fill=BRASS,outline=DARK)
    l=16*(shift+12)
    assert p.fixed[5,shift+12:shift+25].all()
    edge(l,5*16,13*16,16)
    for i in (0,3,9,12):
        u=l+8+i*16
        d.rounded_rectangle((u-6,72,u+6,90),3,fill="#445066",outline=DARK)
        d.rectangle((u-4,76,u+4,88),fill=SEA,outline=DARK)
        d.rectangle((u-6,73,u+6,78),fill=LIGHT,outline=DARK)
    for i in (1,10):
        u=l+16+i*16
        for j in range(4):
            d.ellipse((u-11+j,73+j,u+10-j,89-j),outline=["#704939","#e2a256","#ffd675","#936343"][j])
        d.line((u-5,87,u+3,89,u+9,93),fill=BRASS,width=2)
    a=16*(shift+18)+8
    d.rounded_rectangle((a-23,62,a+23,92),3,fill=STEEL,outline=DARK)
    for k in range(3):
        u=a-14+14*k
        d.rectangle((u-6,68,u+6,86),fill=BRASS if k==1 else LIGHT,outline=DARK)
        for j in range(3):
            d.line((u-4,72+j*5,u+4,72+j*5),fill=RIM,width=2)
