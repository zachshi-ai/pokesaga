"""Walkable league courts, four marked branches and two-way transfers."""
from PIL import Image,ImageDraw
from .districts import district,reopen,support,fixture,local,row,rail,notice,shop,plant,building,pads
from .east_unova import neighbors
from .east_coast import enclosing_wall
from .avenues import enter
from .quays import medallion
from .boulevard import disc
from .spokes import grove
from .tiles import surface,speckle
from .colonnade import HUES,INK,DEEP,MID,IVORY,GOLD,LIGHT,METAL,cornice,pillar,pennant

# Each return points to a landing on the correct side of the doorstep.
FORK={"shauntal":(19,42,20,42),"grimsley":(24,33,24,34),
      "caitlin":(38,33,38,34),"marshal":(43,42,42,42)}


def remove_port(p,at):
    p.ports.discard(at)
    p.targets.discard(at)
    p.reserved.discard(at)


def drop(p,cell,dest):
    """A parallel fallback transfer used to bypass the actual front doors."""
    for w in p.warps[:]:
        if tuple(w["at"])!=cell:continue
        assert w["source_warp"]=="scripted" and w["to"]["map"]=="unova_"+dest
        p.warps.remove(w)
        remove_port(p,cell)


def landing(p,dest,at,source=None):
    links=[w for w in p.warps if w["to"]["map"]=="unova_"+dest]
    if not links:raise ValueError((p.id,dest))
    for w in links:
        if source:
            assert len(links)==1
            remove_port(p,tuple(w["at"]))
            w["at"]=list(source)
            p.ports.add(source)
            p.targets.add(source)
            p.reserved.add(source)
        w["to"]["at"]=list(at)


@district("bw b2","league","pine","promenade")
def league(p):
    # A sightline to the summit building starts at the Victory Road gate.
    # The clinic and eastern overlook are on either side of the approach.
    stage=p.region+"_zone_137"
    drop(p,(21,49),stage)
    landing(p,stage,(30,49))
    landing(p,"victory",(47,7) if p.region=="bw" else (30,6))
    enter(p,[(18,47)])
    reopen(p,(28,45,34,48),(29,55,35,57),(19,47,21,48),(13,49,15,51),(36,46,40,47),
           (22,46,28,47),(43,43,51,45))
    p.art["camera_bounds"]=[0,480,1024,960]
    p.paving((0,0,63,63))
    p.box("chalk",(0,0,63,39),(0,56,27,63),(37,56,63,63),(30,58,36,63))
    p.box("lawn",(10,42,52,55))
    p.box("pavers",(14,47,25,51),(27,45,35,54),(42,43,52,51),(27,56,37,58))
    p.lane(3,(28,58),(31,55),(31,45))
    p.lane(3,(12,51),(31,51),(48,51),(48,45))
    p.lane(2,(18,47),(18,51))
    p.lane(2,(18,49),(26,49),(26,47),(31,47))
    p.lane(2,(31,47),(44,47),(48,47),(48,44))
    p.square("promenade",(28,45,34,48),(28,50,34,53),(43,45,49,48))
    p.lane(2,(31,51),(31,55),(21,55),(12,54),(12,51))
    p.lane(2,(48,51),(48,54),(32,54))
    shop(p,"summit",31,45,depth=5)
    shop(p,"clinic",18,47,mat="rose")
    row(p,"planter",(26,45),(36,45),(19,53),(41,53),(50,46))
    row(p,"lantern",(28,47),(34,47),(28,54),(36,55),(15,48),(21,48),
          (42,45),(51,44),(12,53),(51,53))
    row(p,"bench",(15,53),(45,49),(50,49),(8,54))
    row(p,"statue",(29,45),(33,45))
    fixture(p,"fountain",46,47,width=3,depth=2)
    grove(p,(10,51),(14,47),(22,45),(40,45),(43,42),
          (54,44),(53,52),(55,53),(11,48),(9,53))
    plant(p,(1,41,9,49),(10,40,16,44),(37,39,47,41),(52,38,62,43),
          (57,45,62,53),(50,39,51,42))
    rail(p,"white",(12,56,26,56),(38,56,55,56))
    p.bed("rose",(15,49,16,49),(21,50,23,50),(21,53,26,53),(36,49,40,49),(50,50,51,50))
    p.bed("iris",(42,49,43,49),(51,47,52,48),(23,48,24,48),(35,53,40,53))
    neighbors(p,{(23,47):("联盟接待员","往西是宝可梦中心，黑暗球和回复药都能在那边补给。"),
                 (29,48):("联盟接待员","向北进入圆厅。每赢下一场挑战，对应房间的灯就会亮起来。")})
    # The checker from each era has a clear approach from the south.
    p.data["unova_staging"]={"u1_league" if p.region=="bw" else "u2_league":{"story":[30,47]}}
    local(p,50,48,"挑战者","我喜欢在喷泉边安静一会儿，想想第一场让谁出战。",25,"left")
    local(p,13,52,"休息中的训练家","跨过山脊之后，终于能歇一歇了。",46,"right")
    disc(p,31,51,32)
    p.depth.append(approach)
    medallion(p,28,58,"down")
    enclosing_wall(p,{(x,y-1) for x,y in p.ports})
    p.linking([(28,57),(31,46),(18,48),(12,51),(31,55),(48,51),(48,45),(31,48)])
    p.data["street_plan"]=1
    p.data["street_relocations"]=[[[21,49],[21,50]]]


def disc_lift(p,x,y):
    def draw(pic):
        u,v=x*16+8,y*16+8
        d=ImageDraw.Draw(pic)
        for r,c in [(24,INK),(22,LIGHT),(20,METAL),(17,IVORY),(16,DEEP),(12,MID),(10,INK),(8,"#6ca5c5")]:
            d.ellipse((u-r,v-r,u+r,v+r),fill=c)
        d.polygon([(u-6,v),(u,v-7),(u+6,v),(u,v+7)],fill="#a5f6ee",outline=IVORY)
        for a,b in [(-16,0),(16,0),(0,-16),(0,16)]:
            d.polygon([(u+a-4,v+b),(u+a,v+b-4),(u+a+4,v+b),(u+a,v+b+4)],fill=LIGHT,outline=METAL)
    p.depth.append(draw)


def arcades(p):
    """Recessed arena behind the plinth, with carved stone sides."""
    def outline(pic):
        d=ImageDraw.Draw(pic)
        # Darken only the part outside circulation. Shells are drawn
        # behind stairs and inside walls, never over the marked routes.
        for x,y in sorted(p.hard):
            if not (0<=x<64 and 0<=y<64):continue
            a,b=16*x,16*y
            d.rectangle((a,b,a+15,b+15),fill=INK)
            if 30<=x<=32 and 42<=y<=44:continue
            if speckle(x,y,12)%3==1:
                d.line((a+3,b+1,a+4,b+3,a+3,b+4),fill="#4a4664")
            if y==30 and x in range(28,36):
                d.rectangle((a,b,a+15,b+15),fill=DEEP)
        vaulted_walls(p,pic)
        for x,y in ((16,42),(22,42),(40,42),(46,42),(21,33),(27,33),(35,33),(41,33)):
            u,v=16*x+8,16*y-6
            pillar(d,u,v-63,58)
            cornice(d,u-9,u+9,v-69)
            d.polygon([(u-8,v-70),(u,v-90),(u+8,v-70)],fill=GOLD,outline=INK)
        for i,theme in enumerate(HUES):
            if i==4:break
            pennant(d,16*(29+i)+8,31*16,38,theme)
        # Fluted base below the four emblems, directly above the lift.
        for u in (30,32):pillar(d,u*16+8,42*16+6,35,True)
        cornice(d,30*16,33*16-1,42*16)
        cornice(d,30*16,33*16-1,44*16+10)
    p.depth.append(outline)


def rings(p):
    p.data["name"]="合众联盟·四天王圆厅"
    drop(p,(34,45),"league")
    landing(p,p.region+"_zone_138",(30,80),(31,45))
    landing(p,"league",(31,46))
    for name,(x,y,_,_) in FORK.items():
        landing(p,"e4_"+name,(15,29))
    # The four old one-tile diagonals cut into wall corners. Two
    # continuous strips lead out to each landing and a ring around the lift.
    reopen(p,(19,42,23,43),(39,42,43,43),(22,43,25,48),(37,43,40,48),
           (24,33,26,39),(36,33,38,39),(29,48,33,50),(25,39,37,41),
           (26,37,36,39),(28,35,34,36))
    support(p,{(23,39),(39,39),(41,44)})
    p.art["camera_bounds"]=[216,387,790,875]
    p.paving((0,0,63,63))
    p.box("promenade",(22,33,40,50),(19,42,43,43))
    p.square("pavers",(29,48,33,50),(22,46,40,48),(25,39,37,41),
             (25,40,29,47),(33,40,37,47),(24,33,26,40),(36,33,38,40),
             (19,42,25,43),(37,42,43,43),(22,43,24,47),(38,43,40,47))
    p.lane(3,(31,50),(31,45),k="promenade")
    p.lane(3,(30,47),(26,47),(26,40),(36,40),(36,47),(32,47),k="promenade")
    p.lane(2,(31,40),(31,36))
    p.square("promenade",(27,42,35,47))
    p.lane(2,(24,33),(24,39),(26,39))
    p.lane(2,(38,33),(38,39),(36,39))
    p.lane(2,(19,42),(23,42),(23,47),(26,47))
    p.lane(2,(43,42),(39,42),(39,47),(36,47))
    p.square("promenade",(22,46,40,48),(22,42,25,45),(37,42,40,45),(24,39,38,41),(24,33,26,39),(36,33,38,39))
    arcades(p)
    for name,(x,y,_,_) in FORK.items():
        shop(p,"gate_"+name,x,y,width=5,depth=3)
    enclosing_wall(p,{(x,y-1) for x,y in p.ports})
    row(p,"lantern",(28,37),(34,37),(27,44),(35,44),(27,49),(35,49))
    notice(p,29,46,"西南是婉龙，西北是越橘，东北是嘉德丽雅，东南是连武。四盏灯亮起后，踏上蓝色圆台。")
    p.art["league_lamps"]={key:[x,y] for key,(x,y,*_) in FORK.items()}
    disc_lift(p,31,45)
    medallion(p,30,50,"down")
    p.linking([(30,49),(20,42),(24,34),(31,36),(38,34),(42,42),(31,46),(30,49)])
    p.data["street_plan"]=1
    p.data["street_relocations"]=[[[34,45],[32,46]],[[34,46],[31,46]]]


for era in ("bw","b2"):
    district(era,era+"_zone_137","basalt","promenade")(rings)

def approach(pic):
    # Visible stair down the slope. A connector continues offscreen,
    # preventing a cliff face or a green tile below a valid exit.
    d=ImageDraw.Draw(pic)
    for y in range(16*58,16*64,5):
        d.rectangle((16*27+6,y,16*30-7,y+4),fill="#9b7a6b")
        d.line((16*27+6,y,16*30-7,y),fill=IVORY)
        d.line((16*27+6,y+1,16*30-7,y+1),fill="#d6af89")
    for u in (16*27+3,16*30-4):
        d.rectangle((u-3,16*58,u+3,1023),fill=MID,outline=INK)
        d.line((u-1,16*58,u-1,1023),fill=IVORY)
    cornice(d,480,591,16*58)


def vaulted_walls(p,pic):
    from .colonnade import arch
    d=ImageDraw.Draw(pic)
    # Deep walls directly behind each pair of doorways. The parapet
    # runs below the upper wings so an opening never floats in space.
    for x,y,w in [(15,42,9),(21,33,21),(39,42,9)]:
        l,t=x*16,y*16
        r=l+w*16
        d.rectangle((l,t-89,r-1,t),fill="#484565",outline="#252540")
        for j in range(12):
            b=t-86+7*j
            d.line((l,b,r-2,b),fill="#353658")
            for u in range(l+7+6*(j%2),r-4,14):d.line((u,b+1,u,b+7),fill="#383657")
        for a in range(l+12,r-8,19):
            arch(d,a,t-10,12,46)
        for b in (t-89,t-74,t-5):cornice(d,l,r-1,b)
        for u in range(l+6,r-5,20):
            d.polygon([(u-3,t-89),(u,t-99),(u+3,t-89)],fill=MID,outline=METAL)
    for x,y in sorted(p.hard):
        if not (0<y and p.dry[y-1,x]) or 30<=x<=32 and 42<=y<=44:continue
        a,b=x*16,y*16
        for j in range(4):
            if not (p.inside((x,y+j)) and p.fixed[y+j,x]):break
            v=b+j*16
            d.rectangle((a,v,a+15,v+15),fill=["#67648b","#52527a","#3f4063","#343453"][j])
            for u in range(3,16,8):
                d.line((a+u,v,a+u,v+15),fill="#2d2d49")
                if j<2:d.line((a+u+1,v,a+u+1,v+15),fill=MID)
        d.line((a,b+6,a+15,b+6),fill="#c99c64")
        d.line((a,b+7,a+15,b+7),fill=METAL)
    # The central landing is a balcony with a sightline to all four flags.
    for x in range(28,35):
        cornice(d,16*x,16*x+15,35*16-7)
    # Matching guide strips from the edge of the dais to each arcade.
    for name,(x,y,dx,dy) in FORK.items():
        dark,mid,gem=HUES[name]
        if name in ("grimsley","caitlin"):
            path=[(x*16+8,y*16+1),(x*16+8,(y+6)*16+7)]
        else:
            s=1 if name=="shauntal" else -1
            path=[(x*16+8,y*16+1),(x*16+8,y*16+13),((x+s*4)*16+8,y*16+13),((x+s*4)*16+8,(y+5)*16+7)]
        for width,c in [(15,dark),(13,LIGHT),(11,mid)]:
            d.line(path,fill=c,width=width,joint="curve")
        u,v=path[-1]
        d.polygon([(u-6,v),(u,v-7),(u+6,v),(u,v+7)],fill=gem,outline=dark)


def stairs(p):
    p.data["name"]="合众联盟·冠军之阶"
    landing(p,p.region+"_zone_137",(31,46),(30,81))
    landing(p,"champion_room",(16,28 if p.region=="bw" else 60))
    reopen(p,(29,79,31,82),(29,3,33,6))
    p.data["street_plan"]=1
    p.data["street_relocations"]=[[[32,83],[30,80]]]
    p.art["camera_bounds"]=[0,0,1024,1536]
    if p.region=="bw":
        support(p,{(43,11),(43,12),(43,17),(44,34),(44,35)})
    terraces(p)
    for x in (12,49):
        for y in (73,84):
            support(p,{(i,j) for i in range(x,x+3) for j in range(y,y+4)})
        fixture(p,"bench",x+1,79)
        fixture(p,"lantern",x+1,71)
        fixture(p,"lantern",x+1,89)
    notice(p,28,90,"中央升降台通往联盟大厅。沿红毯登上长阶，就到了冠军的房间。")
    notice(p,35,90,"庭院里的四座圆台，分别纪念守护联盟的四位天王。")
    p.lane(2,(15,80),(49,80))
    p.lane(2,(18,80),(18,91),(45,91),(45,80))
    p.linking([(30,80),(16,80),(18,91),(28,91),(35,91),(45,91),(48,80)])
    p.lane(3,(31,2),(31,76),(30,80),(30,85))
    p.lane(2,(20,72),(44,72),(44,87),(20,87),(20,72))
    p.lane(2,(20,80),(44,80))
    p.existing((0,0,63,95))
    p.depth.append(staircase)
    disc_lift(p,30,81)
    medallion(p,31,2,"up")
    for x in (22,41):
        row(p,"statue",(x,74),(x,86))
    for (x,y),title in zip(((25,74),(38,74),(25,86),(38,86)),("幽灵","恶","超能力","格斗")):
        notice(p,x,y,"合众联盟　"+title+"属性的天王。")
    p.lane(2,(27,91),(30,93),(30,95))
    p.linking([(30,80),(18,91),(30,94),(35,91),(45,91),(45,80)])
    row(p,"lantern",(26,79),(35,79),(23,67),(40,67),(28,88),(33,88))
    p.linking([(30,80),(31,3),(31,71),(20,72),(20,87),(44,87),(44,72),(30,80)])
    p.linking([(30,84),(20,87),(20,80),(30,80)])


def staircase(pic):
    d=ImageDraw.Draw(pic)
    def band(y,x):
        # A new riser is interrupted at each of the two landing balconies.
        ink=INK if y%6==4 else "#793952"
        d.line((x-21,y,x+21,y),fill=ink)
        d.line((x-15,y,x+15,y),fill="#b75561" if y%6<4 else "#9a4859")
        for side in (-1,1):d.point((x+side*18,y),fill=LIGHT)
    for y in range(16*2,16*73):
        band(y,31*16+8)
    for y in range(16*73,16*80):
        band(y,31*16+8-(y-16*73)//7)
    for y in (16*26,16*53):
        for u in ((21,25,29,34,38,42) if y==16*26 else (25,29,34,38)):
            pillar(d,u*16+8,y-10,35,True)
        for j in (-1,1):
            x=31*16+8+j*34
            d.line((x,y-4,x,y+34),fill=METAL,width=2)
    # A lintel at the top of the final step frames the actual door.
    from .colonnade import arch
    d.rectangle((16*22,0,16*42-1,47),fill=DEEP)
    cornice(d,16*22,16*42-1,43)
    arch(d,31*16+8,45,36,44,entry=True)
    for x in (24,27,29,33,35,38):
        pillar(d,16*x+8,2,39)
    for x in (27,35):
        pennant(d,16*x+8,5,26,"league")
    # Recessed bays, one per challenge. Each is clear of the central route.
    for (x,y),theme in zip(((22,74),(41,74),(22,86),(41,86)),FORK):
        dark,mid,gem=HUES[theme]
        u,v=x*16+8,y*16+4
        for r,c in [(42,INK),(41,METAL),(39,LIGHT),(37,dark),(34,mid),(25,dark),(15,gem)]:
            d.ellipse((u-r,v-r,u+r,v+r),fill=c)
        for j in (-1,1):
            a=u+34*j
            d.polygon([(a-5,v),(a,v+7),(a+5,v),(a,v-7)],fill=gem,outline=INK)
        d.ellipse((u-16,v-8,u+16,v+11),fill=dark,outline=IVORY)
        d.ellipse((u-14,v-5,u+14,v+9),fill=mid,outline=gem)
        for j in (-1,1):
            d.line((u+j*18,v-4,u+j*18,v+5),fill=IVORY)
    u,v=30*16+8,81*16+8
    for r,c in [(80,INK),(78,METAL),(76,IVORY),(74,"#53688d"),(68,INK),(66,MID),(62,GOLD),(60,DEEP)]:
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    for j in range(12):
        from math import cos,sin,pi
        x=u+round(cos(pi*j/6)*49)
        y=v+round(sin(pi*j/6)*49)
        d.polygon([(x-4,y),(x,y+5),(x+4,y),(x,y-5)],fill=LIGHT,outline=METAL)
    for i in range(6):
        a=u-10
        b=v-33-i*7
        d.line((a,b,u,b-5,u+10,b),fill=IVORY,width=2)


for era in ("bw","b2"):
    district(era,era+"_zone_138","quay","promenade",yards=False)(stairs)


@district("bw b2"," ".join("e4_"+k for k in FORK),"basalt","promenade")
def elite(p):
    from .salons import hall
    name=p.id.split("_")[-1]
    era=p.region
    p.data["spawn"]=[15,28]
    p.spawn=(15,28)
    p.data["street_plan"]=1
    p.data["street_relocations"]=[[[15,16],[15,28]]] if era=="bw" else []
    p.art["camera_bounds"]=[56,0,448,512]
    # Fill the old holes in the middle of the stage and match the whole
    # surface of the paired lift pads, not just the central trigger.
    if era=="bw":
        p.data["street_disjoint"]=True
        reopen(p,(12,6,18,11),(13,5,17,5),(14,24,16,26))
        if name=="shauntal":support(p,{(15,16)})
        x,y=next(w["at"] for w in p.warps if w["source_warp"]=="elite_lift" and w["at"][1]!=25)
        reopen(p,(x-1,y-1,x+1,y+1))
    else:
        reopen(p,(12,5,18,10),(14,13,16,25),(12,26,18,28),(14,29,15,29))
    landing(p,era+"_zone_137",FORK[name][2:])
    p.paving((0,0,31,31))
    p.square("promenade",(0,0,31,31))
    p.depth.append(lambda pic:hall(p,pic,name))
    if era=="bw":
        # Two disconnected floors linked by a pair of visible platforms.
        for w in p.warps:
            if w["source_warp"]!="elite_lift":continue
            x,y=w["at"]
            if y==25:
                target=next(t["at"] for t in p.warps if t["source_warp"]=="elite_lift" and t["at"][1]!=25)
                w["to"]["at"]=[target[0]-1,target[1]+1]
            else:
                w["to"]["at"]=[15,26]
                p.linking([(x-1,y+1),{"shauntal":(15,9),"grimsley":(15,9),
                    "marshal":(15,11),"caitlin":(13,7)}[name]])
            disc_lift(p,x,y)
        p.linking([(15,29),(15,26)])
    else:
        p.linking([(15,29),(15,9)])
    medallion(p,15,30,"down")


@district("bw b2","champion_room","promenade","promenade",yards=False)
def champion(p):
    late=p.region=="b2"
    bottom=60 if late else 28
    p.lane(3,(16,bottom),(16,35 if late else 9))
    p.existing((0,0,p.w-1,p.h-1))
    p.linking([(16,bottom),(16,35 if late else 9)])
    # Keep the original hall and throne.
    if late:
        p.art["camera_bounds"]=[0,240,512,995]
        # The former one-cell line behind the throne ran through both
        # the carved wall and the sky. Enclose the dais at its top step.
        support(p,{(16,y)for y in range(20,30)})
        reopen(p,(12,30,19,40),(14,41,18,42))
        if not p.data.get("unova_encounter"):
            p.data["physics"].pop("grass",None)
            p.step[:,:]=False
            p.encounters[:,:]=False
        p.lane(3,(16,34),(16,41))
        p.lane(2,(13,35),(18,35))
    else:
        drop(p,(17,16),"ns_castle_entry")
        p.data["street_plan"]=1
        p.data["street_relocations"]=[[[17,16],[16,16]]]
        p.lane(2,(16,9),(16,2),(15,2))
        p.linking([(16,9),(15,2)])
    triumph(p)


@district("bw","bw_zone_139","basalt","quay",yards=False)
def causeway(p):
    p.data["name"]="合众联盟·空中阶梯"
    landing(p,"champion_room",(15,2))
    p.art["camera_bounds"]=[16*20,6*16,16*41,16*38]
    # Two stray collision patches from unused parts of the old sheet.
    support(p,{(x,y) for y in range(35) for x in range(61,64) if p.dry[y,x]})
    from .skyhall import overpass
    overpass(p)
    medallion(p,30,11,"up")
    medallion(p,30,33,"down")


@district("bw","ns_castle_entry","slate","quay",yards=False)
def castle(p):
    drop(p,(18,16),"champion_room")
    p.data["street_plan"]=1
    from .skyhall import hall
    hall(p)
    p.lane(3,(25,20),(25,16),(11,16),(11,5),(42,5),(42,4),(43,4))
    p.existing((0,0,63,31))
    medallion(p,25,20,"down")
    medallion(p,43,4,"right")
    p.linking([(25,19),(11,11),(42,4)])
    neighbors(p,{(14,11):("守卫","上层的门在东边，先从西侧的台阶上去。")})


def terraces(p):
    """Follow the cut stone at every edge of the ascent. Both flights
    share a marble centre strip with landings under the colonnades."""
    from .relief import ledge
    from .colonnade import SAND,SHADE,GRAY,WALL
    def paint(pic):
        d=ImageDraw.Draw(pic)
        heights=[]
        for y,bits in enumerate(p.dry):
            r=bits.nonzero()[0]
            if len(r)==0:heights.append((31,31));continue
            # Ignore sealed fragments outside the mouth of the stair.
            heights.append((int(r[0]),int(r[-1])))
        d.rectangle((0,0,pic.width-1,pic.height-1),fill="#6d5b70")
        for j in range(0,pic.height+32,16):
            for i in range(0,pic.width,31):
                var=speckle(i,j)
                ledge(d,i+var%5-3,j+var%8,"crag",var)
        for y,(first,last) in enumerate(heights):
            v=y*16
            if y<3:continue
            l,r=first*16,last*16+15
            for edge,dx in [(l,-1),(r,1)]:
                for j,c in enumerate((INK,METAL,GOLD,IVORY,SHADE,SHADE,METAL,DEEP,INK)):
                    u=edge+dx*(1+j)
                    d.line((u,v,u,v+15),fill=c)
                if y%2==0:
                    d.rectangle((edge-4+dx*5,v-4,edge+4+dx*5,v+4),fill=INK,outline=METAL)
                    d.rectangle((edge-2+dx*5,v-3,edge+2+dx*5,v+2),fill=GOLD,outline=IVORY)
            for x in range(first,last+1):
                mat="promenade" if y<70 else "basalt"
                if 69<=y<94 and (x in (17,18,45,46) or y in (70,71,90,91)) and 17<=x<=46:mat="quay"
                if (x in (30,31) and y>=87) or (y in (80,81) and 12<=x<=51):mat="quay"
                if y in (7,23,29,51,56,69):mat="sandstone"
                pic.paste(surface(mat,speckle(x,y)%7),(x*16,v))
            if (8<=y<23 or 30<=y<51 or 59<=y<69):
                for i in range(0,16,8):
                    for j,c in enumerate([IVORY,"#ecd29c","#eacd94","#e5c48f","#e5c48f","#d8b37d","#b78462",METAL]):
                        d.line((l,v+i+j,r,v+i+j),fill=c)
                    for x in range(0,r-l,32):
                        u=l+x+5+(i*2)
                        if u>=r-2:continue
                        d.line((u,v+i,u,v+i+5),fill="#cda778")
                        d.line((u+1,v+i,u+1,v+i+5),fill="#f2dbab")
                # Running bands and small metal studs put both halves in scale.
                for u in [409,599]+([280,728] if y>=59 else []):
                    for k,c in enumerate((METAL,LIGHT,SHADE,METAL,IVORY,GOLD,METAL)):
                        d.line((u+k,v,u+k,v+15),fill=c)
                    d.rectangle((u+2,v+6,u+4,v+8),fill=IVORY)
            if y==2:continue
            for ox,nx in zip(heights[y-1],(first,last)):
                if nx==ox:continue
                a,b=sorted([ox*16,nx*16])
                if nx>=31:a+=16;b+=16
                d.line((a,v,b,v),fill=INK,width=2)
                d.line((a,v+2,b,v+2),fill=GOLD)
        for x,y,theme in [(25,26,"shauntal"),(38,26,"grimsley"),(25,53,"caitlin"),(38,53,"marshal")]:
            u=x*16+8
            v=y*16
            d.ellipse((u-14,v+18,u+15,v+34),fill=SHADE)
            pennant(d,u+15 if x==25 else u-15, v-7,30,theme)
        for y in (14,40):
            for x in (24,39):
                u,v=x*16+8,y*16+8
                for radius,ink in [(17,METAL),(15,LIGHT),(14,SHADE),(13,DEEP)]:
                    d.polygon([(u-radius,v),(u,v-radius),(u+radius,v),(u,v+radius)],fill=ink)
                d.line((u-6,v+5,u,v-1,u+6,v+5),fill=IVORY,width=2)
                d.line((u-5,v,u,v-5,u+5,v),fill=LIGHT,width=2)
        # Mirror gardens and wall seats in the two recessed sides of the lower court.
        for x in (12,49):
            for t in (73,84):
                a=x*16-5; b=t*16-4
                d.rounded_rectangle((a-2,b-3,a+56,b+90),8,fill=DEEP,outline=INK)
                for u in (a+5,a+47):d.line((u,b,u,b+85),fill=MID)
                for v in (b+6,b+80):d.line((a+5,v,a+47,v),fill=MID)
                for j in range(4):
                    for i in range(3):
                        pos=((x+i)*16,(t+j)*16)
                        pic.paste(surface("garden",speckle(1+i,j)%7),pos)
                        left=pos[0];top=pos[1]
                        for n,m in ((2,4),(9,1),(6,9)):
                            if (i+j+n)%3==0:continue
                            px=left+n;py=top+m
                            d.ellipse((px,py+2,px+6,py+5),fill="#54866e")
                            d.ellipse((px+1,py,px+4,py+3),fill=IVORY)
                            d.point((px+2,py+2),fill=GOLD)
                for v in (b+2,b+67):cornice(d,a+2,a+51,v)
                for u in (a+2,a+50):
                    d.line((u,b+6,u,b+66),fill=METAL,width=2)
                    d.line((u+1,b+6,u+1,b+66),fill=IVORY)
        cornice(d,272,751,1530)
    p.depth.append(paint)


def triumph(p):
    """The side aisles were dead ends. Four inlaid windows now follow
    the current league round, separate from the permanent hall records."""
    from .mercantile import plaque
    late=p.region=="b2"
    p.art["field_framing"]={"zoom":1.62 if late else 1.58}
    s=58 if late else 25
    crest=tuple(FORK)
    cases=(7,11,21,25)
    lamps=[]
    for i,x in enumerate(cases):
        plaque(p,x,s,"合众联盟　四天王的印记")
        p.objects[-1]["unova_seal_index"]=i
        lamps.append([x*16+8,s*16-10])
    p.art["league_lamps"]={"gallery":lamps}
    plaque(p,4,s,"第一次战胜阿戴克的队伍。")
    p.objects[-1]["unova_record"]="bw"
    if late:
        plaque(p,28,s,"第一次战胜艾莉丝的队伍。")
        p.objects[-1]["unova_record"]="b2"
    else:
        plaque(p,28,s,"冠军之间　从中央的红毯登上决胜台。\n四座水晶只记这一轮的胜负。历届冠军名录在西侧。")
    p.lane(2,(4,s+1),(28,s+1))
    p.linking([(4,s+1),(7,s+1),(11,s+1),(16,s+1),(21,s+1),(25,s+1),(28,s+1)])
    def backdrop(pic):
        from math import sin,cos,pi
        from .mercantile import disk
        from .colonnade import arch
        d=ImageDraw.Draw(pic)
        a=264
        dark,cloth,gem=("#402d50","#564372","#83709c") if late else ("#672f40","#a43d47","#dd7552")
        # A continuous woven centre line. Each stair remains a separate
        # riser, with both outer stone rails clear of the walking strip.
        top=38*16 if late else 15*16
        bottom=(s+4 if not late else s+3)*16
        r=14 if late else 17
        for i,c in enumerate((METAL,LIGHT,IVORY,dark,cloth)):
            d.rectangle((a-r+i,top,a+r-i,bottom-1),fill=c)
        if late:
            for y in range(top+4,58*16,7):
                d.line((a-10,y,a+10,y),fill=dark,width=2)
                d.line((a-10,y+2,a+10,y+2),fill=gem)
                for u in (a-13,a+12):d.point((u,y+2),fill=IVORY)
        else:
            # Only the middle lane climbs the short flight.
            for x in (248,279):
                pillar(d,x,195,41)
            for y in range(195,240,7):
                d.rectangle((256,y,271,y+4),fill=cloth)
                d.line((256,y,271,y),fill=gem)
                d.line((256,y+5,271,y+5),fill=dark,width=2)
            for v in range(top+18,bottom-13,29):
                d.polygon([(a,v-10),(a+8,v),(a,v+10),(a-8,v)],outline=gem)
                d.polygon([(a,v-6),(a+4,v),(a,v+6),(a-4,v)],outline=dark)
            for u in (190,337):
                for j,theme in enumerate(crest[:2] if u<250 else crest[2:]):
                    x=u+int((264-u)*.04)
                    y=(16+j*5)*16
                    pennant(d,x,y,43,theme)
        # The three real return lanes read as a single broad doormat.
        d.rectangle((240,bottom,287,bottom+14),fill=dark,outline=INK)
        d.rectangle((242,bottom+1,285,bottom+13),fill=cloth,outline=LIGHT)
        for x in (248,264,280):
            d.line((x-4,bottom+6,x,bottom+10,x+4,bottom+6),fill=IVORY,width=2)
        # Shadow and top rail on the exact last blocked row of the wings.
        for l,r in ((50,238),(288,478)):
            d.line((l,bottom-1,r,bottom-1),fill=METAL,width=2)
            d.line((l,bottom-4,r,bottom-4),fill=IVORY)
            d.line((l,bottom-5,r,bottom-5),fill=LIGHT)
            for q in range(l+4,r-3,16):
                d.point((q,bottom-3),fill=INK)
        edge=s*16+15
        for l,r in ((50,207),(320,478)):
            cornice(d,l,r,edge-5)
            for x in range(l+10,r-5,16):
                d.line((x,edge-13,x,edge-6),fill=METAL,width=3)
                d.line((x,edge-13,x,edge-7),fill=LIGHT)
            d.line((l,edge-14,r,edge-14),fill=METAL,width=3)
            d.line((l,edge-15,r,edge-15),fill=IVORY)
        for i,x in enumerate(cases):
            cx=x*16+8
            lo,mid,hi=HUES[crest[i]]
            arch(d,cx,edge-2,34,51)
            for z in (cx-18,cx+18):pillar(d,z,edge-32,29,slim=True)
            disk(d,cx,edge-25,14,lo,INK)
            disk(d,cx,edge-25,12,mid,LIGHT)
            d.polygon([(cx,edge-36),(cx-9,edge-25),(cx,edge-14),(cx+9,edge-25)],fill=lo,outline=hi)
            d.rectangle((cx-9,edge-9,cx+9,edge-2),fill=lo,outline=INK)
            d.line((cx-5,edge-6,cx+5,edge-6),fill=IVORY,width=2)
        for x in (72,456):
            d.rectangle((x-16,edge-26,x+16,edge-1),fill=METAL,outline=INK)
            cornice(d,x-17,x+17,edge-5)
            for step in (-1,1):
                d.polygon([(x,edge-8),(x+step*14,edge-11),(x+step*13,edge-27),
                           (x,edge-23)],fill=IVORY,outline=INK)
                for j in range(3):
                    v=edge-20+j*3
                    d.line((x+step*3,v,x+step*10,v-2),fill=MID)
        # Low-contrast mosaic around the actual scripted battle marks.
        # A darker octagonal mat is separated from the dais by a gold rail.
        v=34*16+15 if late else 9*16
        rx,ry=(55,49) if late else (64,44)
        for inset,col in ((0,METAL),(2,IVORY),(4,LIGHT),(6,dark),(8,cloth)):
            x=rx-inset;y=ry-inset
            d.polygon([(a-x,v-y+14),(a-x+14,v-y),(a+x-14,v-y),(a+x,v-y+14),
                       (a+x,v+y-14),(a+x-14,v+y),(a-x+14,v+y),(a-x,v+y-14)],fill=col)
        disk(d,a,v,31,cloth,dark)
        disk(d,a,v,28,dark,gem)
        pts=[]
        for i in range(16):
            t=pi*i/8
            radius=15 if i%2 else 27
            pts.append((a+round(cos(t)*radius),v+round(sin(t)*radius)))
        d.polygon(pts,fill=cloth,outline=gem)
        disk(d,a,v,11,dark,gem)
        disk(d,a,v,8,cloth,LIGHT)
        for q in (-1,1):
            for z in (-1,1):
                u=a+(rx-22)*q;w=v+(ry-19)*z
                d.polygon([(u,w-6),(u-5,w),(u,w+6),(u+5,w)],fill=gem,outline=LIGHT)
        if not late:
            # The castle flight is at (15,1), not the blue disc printed
            # half a tile to its right. One blue inlay, one destination.
            for x in (230,297):pillar(d,x,4,36,slim=True)
            d.rectangle((236,0,291,42),fill=DEEP,outline=METAL)
            cornice(d,235,292,0)
            cornice(d,235,292,39)
            for x in (262,278):
                pennant(d,x+3,8,24,"league")
            disk(d,248,24,12,"#346280",LIGHT)
            disk(d,248,24,10,"#4b83bb",IVORY)
            for y in (18,23):
                d.line((243,y+4,248,y,253,y+4),fill=IVORY,width=2)
    p.depth.append(backdrop)
