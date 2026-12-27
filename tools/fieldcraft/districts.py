"""Fitting streets around entrances, with explicit clearances for actors and arrivals."""
import numpy as np
from collections import defaultdict
from functools import lru_cache
import json
from PIL import Image,ImageDraw
from .native import street
from .plan import cells,raw_prop,footprint,adjacent
from .bungalows import uri
from .tiles import sprite
from .boulevard import finish,disc


def building(name):
    if name.startswith("@"):return "res://assets/unova/facades/"+name[1:]+".png"
    return uri("town_"+name)


def reset(key,doc):
    from . import berths
    berths.reset(doc)
    doc.pop("street_visits",None)
    for x,y in doc.pop("street_reopened",[]):
        doc["physics"]["collision"][y][x]=1
    for x,y in doc.pop("street_blocked",[]):
        doc["physics"]["collision"][y][x]=0
    doc["npcs"]=[r for r in doc["npcs"] if not r.get("street_resident")]
    doc["objects"]=[r for r in doc["objects"] if not r.get("street_notice")]


DOORSTEPS={"375":(5,13),"379":(14,5),"2":(7,11),"3":(7,11),"4":(7,11),"5":(13,23),
           "426":(6,8),"478":(7,13),"479":(7,13)}


@lru_cache(None)
def arrivals(region):
    from .native import local
    targets=defaultdict(set)
    for f in sorted(local(region,"").parent.glob("*.json")):
        doc=json.loads(f.read_bytes())
        for w in doc.get("warps",[]):
            t=w["to"]
            if len(t.get("at",[]))==2:targets[t["map"]].add(tuple(t["at"]))
    return targets


def key_stub(p):return p.id.split("_",1)[1]


def district(era,keys,base="lawn",path="trail",yards=True):
    def register(fn):
        @street(era,keys,base,path,yards=yards,survey=reset)
        def install(p):
            p.reserved.update(tuple(r["at"]) for r in p.data.get("unova_cast",[]) if len(r.get("at",()))==2)
            p.arrivals=arrivals(p.region).get(p.data["id"],set())
            p.support=set()
            p.reserved.update(pickups(doc=p.data))
            p.cross_grass=True
            fn(p)
            from .verandas import install as restore_edges
            restore_edges(p)
            from .berths import apply
            apply(p)
            from .voices import greeting
            greeting(p)
            from .housemates import fill
            fill(p)
            if key_stub(p)=="black_city":
                for w in p.warps:
                    tag=w["to"]["map"].split("_")[-1]
                    if tag in DOORSTEPS:w["to"]["at"]=list(DOORSTEPS[tag])
            if key_stub(p)=="white_forest":
                for w in p.warps:
                    tag=w["to"]["map"].split("_")[-1]
                    if tag in ("426","478"):w["to"]["at"]=list(DOORSTEPS[tag])
            # A fresh visit uses the same exact coordinates as before. Only
            # a previous save inside a new footprint should need relocation.
            if p.data.get("street_blocked"):
                p.data["street_plan"]=1
                p.data["street_actors"]=sorted(p.guests)
            p.boundary()
        return fn
    return register


def reopen(p,*rects):
    """Invisible bases left by retired scenery, in surveyed level courtyards only."""
    for rect in rects:
        for x,y in sorted(cells(*rect)):
            if not p.fixed[y,x]:continue
            if p.wet[y,x] or p.step[y,x] or (x,y) in p.support:
                raise ValueError((p.id,"protected ground",x,y))
            p.data.setdefault("street_reopened",[]).append([x,y])
            p.data["physics"]["collision"][y][x]=0
            p.fixed[y,x]=False
            p.dry[y,x]=True
            p.hard.discard((x,y))


def support(p,feet):
    added=feet-p.hard
    if any(not p.inside(q) or p.wet[q[1],q[0]] or p.step[q[1],q[0]] for q in feet):
        raise ValueError((p.id,"unclear ground",sorted(feet)[:8]))
    if added&p.arrivals:raise ValueError((p.id,"landing",sorted(added&p.arrivals)))
    if feet&p.reserved:raise ValueError((p.id,"reserved",sorted(feet&p.reserved)))
    if p.support&feet:raise ValueError((p.id,"overlap",sorted(p.support&feet)))
    if added:
        p.data.setdefault("street_blocked",[]).extend(sorted(added))
        for x,y in added:
            p.data["physics"]["collision"][y][x]=1
            p.fixed[y,x]=True
            p.dry[y,x]=False
            p.hard.add((x,y))
    p.support.update(feet)


def fixture(p,key,x,y,*,anchor=None,depth=1,width=None):
    row=raw_prop(key,x,y,anchor)
    if p.region=="kalos" and width==2 and anchor is None:
        p.paired_props.append(row)
    l,t,r,b=footprint(row)
    if width is not None:l,r=x-width//2,x+(width-1)//2
    band=cells(l,b-depth+1,r,b)
    support(p,band)
    p.additions.append(row)
    p.props.append(row)
    p.cover.update(cells(l,t,r,b))
    return row


def row(p,key,*where,**opts):
    for x,y in where:fixture(p,key,x,y,**opts)


def rail(p,kind,*rects):
    for rect in rects:
        support(p,cells(*rect))
        p.hedge(kind,rect)


def retire(p,*short):
    def keep(r):return not any(r[0].split("/")[-1].startswith(n) for n in short)
    retired=[r for r in p.art["p"] if not keep(r)]
    if retired:
        p.art.setdefault("street_replaced",[]).extend(retired)
        p.art["p"]=[r for r in p.art["p"] if keep(r)]
        p.props=[r for r in p.props if keep(r)]


def shop(p,key,x,y,depth=2,mat="slate",**opts):
    """The trigger is the floor square immediately south of the wall."""
    assert (x,y) in p.ports,(p.id,key,x,y)
    fixture(p,building(key),x,y-1,depth=depth,**opts)
    p.doormat(x,y,mat)
    p.lane(2,(x,y),(x,y+1))


def local(p,x,y,name,line,gfx=20,facing="down"):
    if not p.inside((x,y)) or not p.dry[y,x] or (x,y) in p.reserved or (x,y) in p.arrivals:
        raise ValueError((p.id,"no place for",name,x,y))
    p.guests.add((x,y))
    p.reserved.add((x,y))
    p.npcs.append({"at":[x,y],"name":name,"local_id":"district_%d_%d"%(x,y),
        "unova_gfx":gfx,"facing":facing,"lines":[line],"street_resident":True})


def guests(p,after,before,rows):
    """Street scenes never claim the doorway, spawn, or a future return tile."""
    scheduled=p.data.setdefault("street_visits",[])
    for x,y,model,face,name,speech in rows:
        pos=(x,y)
        if pos in p.arrivals or pos in p.ports or pos in p.guests or pos==p.spawn or not p.dry[y,x]:
            raise ValueError((p.id,"visitor",pos,name))
        token="%s_%d_%d"%(after,x,y)
        if any(r["person"]["local_id"]==token for r in scheduled):
            raise ValueError((p.id,"visitor collision",token))
        actor={"name":name,"at":[x,y],"facing":face,"unova_gfx":model,"lines":[speech],"local_id":token}
        scheduled.append({"after":after,"before":before,"person":actor})
        p.reserved.add(pos)


def notice(p,x,y,line):
    fixture(p,"sign",x,y,width=1)
    p.reserved.add((x,y))
    p.objects.append({"at":[x,y],"kind":"sign","text":line,"street_notice":True})


def pads(p,*coords,mat="slate",length=2):
    for x,y in coords:
        if (x,y) not in p.ports:raise ValueError((p.id,x,y))
        p.lane(2,(x,y),(x,y+length))
        p.doormat(x,y,mat)


@district("bw","black_city",base="pavers",path="slate")
def city(p):
    # Central exchange and three distinct apartment houses sit on four
    # real room triggers. The warehouse backs have no false entries.
    retire(p,"08f7813")
    # Leave all six cutscene slots on the open side of the clock.
    p.data["unova_anchors"]={"story":[27,39],"guest1":[25,39],"guest2":[29,39],
        "side1":[24,41],"side2":[30,41],"side3":[27,41]}
    p.reserved={tuple(at) for at in p.data["unova_anchors"].values()}|p.ports|{p.spawn}
    p.guests={tuple(at) for at in p.data["unova_anchors"].values()}
    shop(p,"neighborhood",43,36)
    shop(p,"coal",11,37,depth=3)
    shop(p,"brass",19,45,depth=3)
    shop(p,"vinyl",35,45,depth=3)
    shop(p,"exchange",27,38,depth=4)
    shop(p,"watchhouse",50,9,depth=1)
    # The facade west of the turnstile has no public side entrance.
    support(p,{(47,9),(48,9),(49,9)})
    p.lane(3,(9,50),(12,50),(12,47),(27,47),(27,40),(43,40),(43,38),(50,38),(50,9))
    p.lane(3,(11,37),(11,40),(27,40),(27,38))
    p.lane(3,(19,45),(19,47),(35,47),(35,45))
    p.lane(2,(43,36),(43,47),(35,47))
    p.lane(2,(12,47),(11,40))
    p.lane(3,(11,33),(8,33),(8,29),(49,29))
    p.lane(2,(7,39),(7,32),(8,32))
    p.lane(2,(16,40),(16,29))
    p.lane(2,(36,40),(36,28))
    p.lane(2,(50,15),(35,15),(35,29))
    p.lane(3,(9,17),(29,17),(29,24),(36,24))
    p.lane(2,(12,17),(12,29))
    p.lane(2,(22,17),(22,29))
    p.square("quay",(24,38,30,39),(40,36,46,38))
    p.substrate=terraces
    west_entry(p,9,50,False)
    p.square("quay",(25,23,33,27))
    p.box("lawn",(6,8,47,13),(14,19,20,26),(40,20,47,26),
          (16,32,20,34),(32,32,36,34),(17,49,40,54))
    for key,x,y in [
        ("river_tower",10,13),("factory",17,13),("rooftops",25,13),
        ("skyline",32,13),("westwing",39,13),("rowan",45,13),
        ("rooftops",8,25),("factory",26,22),("rowan",39,25),
        ("river_tower",45,24),("westwing",52,48)]:
        fixture(p,building(key),x,y,depth=3)
    row(p,"canvas",(18,35),(34,35),depth=2)
    row(p,"lantern",(9,37),(13,37),(22,39),(32,39),(40,38),(46,38),
          (24,45),(30,45),(48,12),(52,12),(24,24),(34,24),(10,48))
    row(p,"planter",(18,36),(34,36),(15,44),(39,44),(17,20),(17,25),
          (39,18),(45,18),(29,51))
    row(p,"bench",(17,22),(39,21),(24,51),(34,51))
    rail(p,"iron",(15,27,20,27),(39,27,46,27),(14,49,20,49),(37,49,42,49))
    p.bed("rose",(14,20,15,26),(19,20,20,26),(39,25,40,26),(43,25,47,26),(23,50,25,50),(33,50,35,50))
    p.bed("iris",(19,50,20,51),(38,50,40,51),(14,14,16,14))
    # Leave the market cutscene free at x=24..30. Short tree groups
    # screen the service streets and shade the two south-facing benches.
    from .groves import SPECIES
    for i,(x,y) in enumerate([(21,52),(27,53),(32,53),(38,53),(42,20)]):
        fixture(p,SPECIES[("beech","linden","alder")[i%3]],x,y,anchor=[24,48],depth=2,width=2)
    p.bed("iris",(26,50,28,50),(31,50,32,50),(43,14,45,14))
    disc(p,29,25,27,("#4a5461","#89a1ae","#e9bd7a","#43587c"))
    local(p,22,37,"送货员","钟楼下是交易大厅。我每天沿这条路，给南边两栋公寓送货。",24,"right")
    local(p,39,40,"上班族","宝可梦中心就在北边。再往东拐，一直沿路灯走就是１４号道路的关口。",20,"up")
    local(p,18,37,"摊主","去白色森林？过西南边那道关口，转身沿绿色地砖走就到了。",14)
    local(p,28,27,"看钟人","再过两年，这条街的天际线又会变个样了。",61,"left")
    local(p,35,50,"居民","从这里往西，越过关口就是１５号道路。",20,"left")
    p.linking([(10,50),(11,38),(19,46),(27,39),(35,46),(43,37),(50,10),(29,25)])


def terraces(p,pic):
    """Draw the backs of the tenements along the edge of the open rectangle.
    Roofs inside the field are actual props. The outside roofline lives below
    the actors, so it never hides a resident or the end of a street."""
    from .tiles import surface,speckle
    from .urban import block
    from .boulevard import texture
    w,h=pic.size
    bg=Image.fromarray(texture("slate",w,h,7)).convert("RGBA")
    # Narrow setback street wrapping around the field. Offset parapets
    # across junctions so that the blocks don't join into a single wall.
    for x in range(-64,1024,96):
        r=speckle(x,0,7)
        bg.alpha_composite(block(96,124,["grey","teal","indigo"][r%3],shop=False),(x,1-int(r%22)))
        bg.alpha_composite(block(96,155,["indigo","grey","red"][(r//3)%3],shop=False),(x+12,878+int(r%18)))
    for t in range(120,824,92):
        for x in (-19,884):
            r=speckle(x,t,66)
            bg.alpha_composite(block(104,95,["grey","indigo","teal","red"][r%4],shop=False),(x,t))
    for y in range(8,54):
        for x in range(6,55):
            if p.dry[y,x] or (x<10 and y>49):continue
            bg.paste(surface(p.land[y,x],speckle(x,y,p.salt)%8),(16*x,16*y))
    bg.alpha_composite(pic)
    from .boulevard import street
    paving=(p.road=="slate") & p.dry
    arr=np.array(bg)
    street(arr,paving.repeat(16,0).repeat(16,1),base=(80,86,107))
    bg=Image.fromarray(arr)
    d=ImageDraw.Draw(bg)
    # Inset covers and narrow expansion joints give the asphalt scale.
    for x,y in sorted(p.network):
        if not paving[y,x]:continue
        u=x*16;v=y*16
        if not x%3 and paving[y,x-1]:d.line((u,v+1,u,v+14),fill="#4b5068")
        if not y%2 and paving[y-1,x]:d.line((u+1,v,u+14,v),fill="#4a5264")
        rim=[j for j in (-1,1) if not paving[y+j,x]]
        for j in rim:
            a=v+8+5*j
            d.line((u,a,u+15,a),fill="#61697c")
            if (x+3*y)%7==0:
                d.rectangle((u+3,a-2,u+12,a+1),fill="#333a50")
                for t in (4,7,10):d.line((u+t,a-1,u+t,a+1),fill="#89929a")
    for x,y in [(23,29),(32,47),(13,17),(46,40),(50,25)]:
        a=x*16+7;b=y*16+7
        d.ellipse((a-5,b-5,a+5,b+5),fill="#444d61",outline="#72798a")
        for j in (-2,1):d.line((a-3,b+j,a+3,b+j),fill="#626c80")
    # A continuous dropped kerb, interrupted at crossings and mats.
    for x,y in sorted(p.network):
        if p.road[y,x]!="slate":continue
        u,v=x*16,y*16
        for dx,dy in ((1,0),(0,1),(-1,0),(0,-1)):
            q=x+dx,y+dy
            if not p.inside(q) or p.is_lane(q) or q in p.ports:continue
            if dx:
                a=u+15 if dx>0 else u
                d.line((a,v,a,v+15),fill="#424759")
                d.line((a-dx,v,a-dx,v+15),fill="#b7bbba")
            else:
                b=v+15 if dy>0 else v
                d.line((u,b,u+15,b),fill="#424759")
                d.line((u,b-dy,u+15,b-dy),fill="#b7bbba")
    # Short bars are flush street crossings, not interior doors.
    for x,y in [(16,28),(36,28),(43,39),(19,46),(35,46),(11,39)]:
        u,v=x*16,y*16
        for off in range(3,44,7):
            d.line((u-7,v+off,u+20,v+off),fill="#55536a",width=4)
            d.line((u-7,v+off,u+20,v+off),fill="#c0b9a2",width=2)
    return bg


def west_entry(p,x,y,forest):
    # A side-facing foot tunnel rather than a painted exit in a wall.
    assert (x,y) in p.ports
    def porch(pic):
        d=ImageDraw.Draw(pic)
        u=16*x
        v=16*y
        ink,dark,mid,lit=("#365449","#56794e","#95bb6d","#c4df8a") if forest else ("#343950","#556079","#8294a8","#b1ced1")
        d.rectangle((u-42,v-33,u+1,v+16),fill=dark,outline=ink)
        for j in range(3):
            l=v-29+15*j
            d.line((u-40,l,u-4,l),fill=mid)
            d.line((u-23,l,u-23,l+12),fill=ink)
        d.rectangle((u-9,v-11,u+5,v+17),fill=ink)
        for j in range(5):
            d.line((u-8+2*j,v+4-j,u-8+2*j,v+13-j),fill=dark)
        d.rectangle((u+6,v,u+17,v+15),fill=mid)
        for j in range(4):
            d.line((u+5+3*j,v,u+5+3*j,v+15),fill=ink)
        d.polygon([(u-46,v-15),(u-40,v-42),(u-3,v-42),(u+7,v-15)],fill=dark,outline=ink)
        d.line((u-39,v-40,u-4,v-40),fill=lit,width=2)
        for j in range(3):
            d.line((u-41-j,v-35+j*6,u-2+j*2,v-35+j*6),fill=mid)
        d.rectangle((u-46,v-17,u+7,v-12),fill=mid,outline=ink)
        d.line((u-44,v-16,u+6,v-16),fill=lit)
        d.rectangle((u-15,v-7,u-11,v+14),fill=mid,outline=ink)
        d.line((u+14,v+3,u+10,v+7,u+14,v+11),fill=IVORY,width=2)
    from .bungalows import IVORY
    p.depth.append(porch)


def plant(p,*plots):
    # Manual clusters, with a 2x2 footprint per tree. One pitch is a
    # complete pair of trunks. The branches can overlap the path by a few pixels.
    for l,t,r,b in plots:
        for y in range(t+1,b+1,2):
            for x in range(l+1,r+1,2):
                feet=cells(x-1,y-1,x,y)
                if (p.reserved|p.support)&feet or any(p.is_lane(pt) for pt in feet):continue
                fixture(p,"tree",x,y,anchor=[24,48],depth=2,width=2)


def open_forest(p):
    p.data["unova_technical"]=False
    p.data["unova_technical_reason"]=""
    for w in p.warps:
        if w["to"]["map"].endswith("_zone_375"):w["to"]["at"]=[6,13]
        if w["to"]["map"].endswith("_zone_379"):w["to"]["at"]=[14,6]


@district("bw","white_forest")
def woodland(p):
    # A walking loop through the old clearing. Groves frame each turn
    # and the rest stop, with space off the trail for villagers.
    open_forest(p)
    shop(p,"neighborhood",43,36)
    shop(p,"forest",19,46,mat="cocoa")
    p.substrate=reclaimed
    shop(p,"@station_64",50,9,depth=1)
    west_entry(p,8,50,True)
    p.lane(3,(8,50),(17,50),(24,49),(26,46),(26,40),(31,36),(41,36),(43,38))
    p.lane(2,(19,46),(19,50))
    p.lane(3,(43,36),(46,39),(50,37),(50,25),(46,21),(46,14),(50,13),(50,9))
    p.lane(2,(49,33),(42,29),(32,29),(27,27),(24,24),(16,24),(16,31),(12,35),(12,41),(14,46),(17,49))
    p.lane(2,(31,37),(32,29))
    p.lane(2,(17,24),(17,18),(24,16),(31,16),(38,12),(46,14))
    p.lane(2,(37,29),(39,23),(39,17),(38,12))
    p.lane(2,(16,25),(8,25))
    p.lane(2,(26,47),(38,47),(46,45),(49,39))
    p.lane(2,(21,28),(21,35),(26,40))
    p.lane(2,(12,37),(21,35))
    p.lane(2,(32,16),(31,22),(27,27))
    p.oval("meadow",(25,27,38,38),(12,15,28,21),(33,40,45,50))
    plant(p,(16,10,26,13),(28,8,35,13),(41,8,46,11),(8,15,13,23),(6,28,11,33),
          (17,20,25,23),(20,29,27,31),(21,32,27,34),(15,38,18,41),(22,42,25,45),
          (24,18,29,21),(35,19,38,25),(32,23,34,26),(41,17,44,21),(46,24,48,28),
          (36,30,39,33),(31,39,36,44),(23,51,34,54),(39,49,46,52),(54,14,57,29),
          (6,35,9,42),(50,42,53,47),(24,36,27,37),(42,41,45,44))
    rail(p,"fence",(16,48,17,48),(21,48,23,48),(39,39,41,39),(46,35,48,35))
    row(p,"bench",(28,32),(36,34),(44,27),(15,28))
    row(p,"lantern",(23,47),(39,36),(47,37),(49,11))
    row(p,"stump",(33,18),(28,44),(13,29),(41,15),(34,49))
    p.bed("iris",(14,21,15,24),(16,30,19,33),(26,13,29,14),(29,37,33,38),
          (37,25,38,27),(47,32,48,35),(24,41,24,43),(21,46,24,47),(30,45,34,46),(43,12,44,13))
    p.bed("mix",(38,38,41,38),(37,39,38,42),(35,32,37,33),(26,29,30,31),(33,29,34,31),
          (12,44,15,45),(22,50,25,51),(21,17,23,19),(34,17,36,20),(39,46,41,48),(9,23,11,23))
    p.bed("rose",(15,46,17,47),(23,32,23,34),(36,12,37,14),(47,23,49,25),(41,28,44,28))
    local(p,26,26,"护林员","沿林间小径往南走，过了长椅，东边的红屋顶就是宝可梦中心。",24)
    local(p,42,37,"巡林员","去１４号道路要沿东边的小径向北。往西南走，穿过树林就是１５号道路的关口。",20,"left")
    local(p,17,47,"山屋主人","到屋里歇歇吧。抄近路回北边的话，从我家门前绕到东边那条小路就行。",14)
    p.linking([(9,50),(19,47),(26,40),(43,37),(50,10),(38,14),(16,25),(8,25),(31,36)])


def reclaimed(p,pic):
    # Clear the old white footprint markers and tile edges on the site
    # of each new tree or building, including ground below the wall.
    from .tiles import surface,speckle
    for x,y in p.support|cells(16,40,22,45)|cells(40,31,46,35)|cells(7,51,8,53):
        if not p.fixed[y,x]:continue
        pic.paste(surface(p.land[y,x],speckle(x,y,p.salt)%8),(x*16,y*16))
    return pic


def leaf_or_tower(d,x,y,forest):
    if forest:
        d.polygon([(x-4,y+3),(x-4,y-2),(x-1,y-4),(x+5,y-5),(x+4,y+1),(x+2,y+3)],
            fill="#c1ec8f",outline="#274e41")
        d.line((x-5,y+5,x+2,y-2),fill="#245645")
    else:
        d.rectangle((x-4,y-3,x+4,y+4),fill="#a7c7d7",outline="#36425c")
        d.line((x,y-6,x,y-3),fill="#fff5c9")
        for a in (x-2,x+1):
            for b in (y-1,y+1):d.line((a,b,a+1,b),fill="#394a6a")
        d.line((x-1,y+4,x-1,y+2),fill="#394a6a",width=2)


def branch(p):
    north=p.id.endswith("_375")
    early=p.region=="bw"
    # Keep the middle two original approaches available for Black City.
    # Reuse the outer tile as a signed destination without adding a dead end.
    far=(6,14) if north else (15,6)
    forest=[50 if early else 52,10] if north else [9,50 if early else 49]
    w=next(r for r in p.warps if tuple(r["at"])==far)
    assert w["to"]["map"] in ("unova_black_city","unova_white_forest")
    w["to"]["map"]="unova_white_forest"
    w["to"]["at"]=forest
    w["to"]["unova_requires"]=["u1_ghetsis" if early else "u2_champion"]
    w["to"]["unova_denied"]="合众的联盟之旅结束后，白色森林才会对外开放。"
    from .habitation import init,post,trim_room,PALETTES,wood,leaf,carpet
    if not north:
        post(p,("十五号道路","黑色市与白色森林",2))
        # The eastern orientation has the same clerk's counter as the
        # standard gates. Keep the door guide to the left of the clerk.
        for person in p.npcs:
            if person["at"]==[13,1]:
                person.update(name="关口值班员",lines=["东边三条通道都能走。蓝色高楼是黑色市，绿叶是白色森林。"])
            elif person["at"] in [[3,3],[4,4]]:
                person.update(name="旅人",lines=["从左边出去是十五号道路。再往西走，就能看到桥上的列车。"])
            else:person.update(name="行人",lines=["我到右边去。两座城市外的风景还真不一样。"])
        notice(p,12,3,"东出口  ·  蓝色高楼通往黑色市，绿色叶子通往白色森林。")
        p.linking([(2,5),(11,3),(13,3),(14,5),(14,6)])
    else:
        room=cells(1,2,9,13)|cells(4,1,6,1)|cells(4,14,6,14)
        fixed=cells(8,10,8,12)|{(7,10),(1,2),(9,2),(1,13)}|cells(1,8,2,8)
        init(p,(5,4),(0,0,11,16),room,wall=fixed,
             anchors=[(5,7),(3,7),(7,7),(2,9),(8,9),(5,10)])
        for person in p.npcs:
            if person["at"]==[9,11]:
                person.update(name="关口值班员",lines=["蓝色的地毯通往黑色市，最右边的绿毯通往白色森林。","要去十四号道路，请走北门。"])
            else:person.update(name="旅人",lines=["从十四号道路的瀑布一路走来，总算能坐下休息了。"])
        def interior(pic):
            colors=PALETTES[2]
            d=trim_room(pic,1,2,9,13,colors,floor="promenade",windows=[(1,2),(7,2)])
            carpet(d,(4,1,6,12),colors,1)
            from .hearthpieces import route_tag
            route_tag(d,88,117,14,colors,(0,-1))
            wood(d,128,153,143,207)
            d.rectangle((129,160,141,170),fill="#435769",outline="#302435")
            d.rectangle((131,162,139,167),fill="#7ae0de")
            d.rectangle((131,191,140,198),fill="#ffefc7")
            from .habitation import sofa
            sofa(d,1,8,2,colors)
            for x,y in [(1,2),(9,2),(1,13)]:leaf(d,x,y)
            for x in (4,5,6):
                for y in (25,31):
                    u=x*16+8
                    d.line((u-4,y,u,y-4,u+4,y),fill="#fff5ce",width=2)
        p.depth.append(interior)
        notice(p,7,10,"南出口  ·  蓝色高楼通往黑色市，绿色叶子通往白色森林。")
        p.linking([(5,2),(7,11),(5,13),(6,13)])
    x,y=(8,11) if north else (13,2)
    p.data["physics"].setdefault("counter",[[0]*p.w for _ in range(p.h)])[y][x]=1
    p.art["field_framing"]={"zoom":1.52}
    p.data["name"]="１４号道路南关口" if north else "１５号道路东关口"
    def arrows(pic):
        d=ImageDraw.Draw(pic)
        for i in range(3):
            forest=i==2
            dark="#285843" if forest else "#354362"
            mid="#54a068" if forest else "#627899"
            light="#d2ef9f" if forest else "#c2dfeb"
            for n in range(4):
                u,v=((4+i)*16,(11+n)*16) if north else ((12+n)*16,(4+i)*16)
                d.rectangle((u,v,u+15,v+15),fill=mid)
                if north:
                    d.rectangle((u,v,u+1,v+15),fill=dark)
                    d.line((u+2,v,u+2,v+15),fill=light)
                    d.line((u+15,v,u+15,v+15),fill=dark)
                else:
                    d.rectangle((u,v,u+15,v+1),fill=dark)
                    d.line((u,v+2,u+15,v+2),fill=light)
                    d.line((u,v+15,u+15,v+15),fill=dark)
                if n in [0,2]:leaf_or_tower(d,u+8,v+8,forest)
                else:
                    arrow=[(u+5,v+6),(u+8,v+9),(u+11,v+6)] if north else [(u+6,v+5),(u+9,v+8),(u+6,v+11)]
                    d.line(arrow,fill=light,width=2)
    p.depth.append(arrows)


district("bw","bw_zone_375 bw_zone_379",yards=False)(branch)
district("b2","b2_zone_375 b2_zone_379",yards=False)(branch)


def raised_beds(p,pic,forest):
    """Raised beds follow block depth. Their edge is the real collision
    line, even along the one-cell walk behind the shop row."""
    from .tiles import surface,speckle
    from .boulevard import texture
    from .urban import block
    from scipy import ndimage
    out=Image.fromarray(texture("pine" if forest else "slate",*pic.size,p.salt)).convert("RGBA")
    if forest:
        out.paste(Image.fromarray(texture("fern",448,330,63)),(236,0))
        # A forest behind the oak, with no rectangular cleared 'label' behind it.
        from .windbreaks import tree
        for j in range(18,370,32):
            for i in range(235,652,32):
                x=i//16;y=j//16
                if p.fixed[y,x] and p.fixed[min(63,y+1),x]:
                    out.alpha_composite(tree(p,x,y,False),(i-11,j-31))
    else:
        a=np.array(out)
        a[:,:,:3]=np.array(a[:,:,:3],float)*[.68,.67,.73]
        out=Image.fromarray(a)
        for x in range(-26,1024,94):
            r=speckle(x,0,7)
            for v in [6-int(r%13),875+int(r%18)]:
                out.alpha_composite(block(92,135,["grey","teal","indigo"][(r+v)%3],shop=False),(x,v))
    out.alpha_composite(pic)
    d=ImageDraw.Draw(out)
    edge=p.fixed & ndimage.binary_dilation(~p.fixed)
    for v,u in zip(*np.nonzero(edge)):
        y,x=int(v),int(u)
        adj=[p.inside((cx,cy)) and p.dry[cy,cx] for cx,cy in [(x,y-1),(x+1,y),(x,y+1),(x-1,y)]]
        u=x*16
        v=y*16
        if forest:
            if (x,y) in p.support:continue
            # Grow one unbroken hedge around the whole island of roots.
            # The shadow follows the edge. Tufts sit on top of a shared body.
            d.rectangle((u,v,u+15,v+15),fill="#437a4a")
            for dx,dy,idx in [(0,0,0),(15,0,1),(0,14,2),(0,0,3)]:
                if adj[idx]:
                    end=(15,0) if idx%2==0 else (0,15)
                    d.line((u+dx,v+dy,u+dx+end[0],v+dy+end[1]),fill="#325245",width=2)
            for i,j in [(2,3),(8,2),(12,5),(5,9),(11,10)]:
                r=speckle(u+i,v+j,53)
                d.rectangle((u+i-1,v+j,u+i+2,v+j+2),fill="#63a34e")
                d.line((u+i,v+j,u+i+1,v+j-1),fill="#afcf6e")
                if r%21==6:d.rectangle((u+i,v+j,u+i+1,v+j+1),fill="#ffe177")
            continue
        if adj[2]:
            d.rectangle((u,v+5,u+15,v+15),fill="#383b4c")
            d.rectangle((u,v+8,u+14,v+14),fill="#61697d")
            d.line((u,v+6,u+15,v+6),fill="#b3c2c9")
            for j in range(3):d.line((u+3+j*4,v+10,u+3+j*4,v+12),fill="#34384d",width=2)
        if adj[0]:d.line((u,v,u+15,v),fill="#a9b3af",width=2)
        if adj[1]:
            d.line((u+14,v,u+14,v+15),fill="#36364b",width=3)
            d.line((u+13,v,u+13,v+15),fill="#96a0b0")
        if adj[3]:
            d.line((u+1,v,u+1,v+15),fill="#3a3d51",width=3)
            d.line((u+2,v,u+2,v+15),fill="#919dab")
    return out


@district("b2","black_city","pavers","slate")
def tower(p):
    # After the time skip the facility stands at the north end of a
    # raised axis. Its two side alleys remain independent narrow routes.
    retire(p,"08f7813","ce6ed16","74b874a")
    shop(p,"neighborhood",42,37,depth=2)
    shop(p,"brass",42,46,depth=3)
    shop(p,"exchange",27,42,depth=3)
    shop(p,"beacon_tower",27,17,depth=5)
    shop(p,"watchhouse",50,9,depth=1)
    # The facade west of the turnstile has no public side entrance.
    support(p,{(47,9),(48,9),(49,9)})
    west_entry(p,9,50,False)
    p.lane(3,(50,9),(50,13),(52,16),(52,38),(42,38),(36,38),(36,33),(27,33),(27,17))
    p.lane(2,(46,38),(46,47),(42,47),(27,47),(27,42))
    p.lane(2,(9,50),(12,50),(12,47),(27,47))
    p.lane(3,(17,47),(17,33),(27,33))
    p.lane(2,(36,37),(36,47))
    p.lane(2,(52,38),(52,51),(12,51))
    p.lane(1,(5,46),(5,14),(14,14),(14,32))
    p.lane(1,(40,14),(40,30),(52,30))
    p.lane(1,(40,14),(49,14))
    p.lane(1,(5,22),(20,22))
    p.lane(1,(34,22),(51,22))
    p.lane(1,(5,30),(20,30))
    p.square("quay",(25,19,29,22),(24,43,30,44),(39,38,44,39),(40,46,43,47))
    p.box("lawn",(22,45,23,46),(31,45,32,46),(17,50,23,53),(33,50,39,53))
    p.substrate=lambda q,im:raised_beds(q,im,False)
    for x,y,key in [
        (9,13,"rowan"),(9,21,"westwing"),(9,29,"rooftops"),(9,37,"skyline"),
        (9,45,"factory"),(19,21,"factory"),(19,29,"skyline"),
        (35,21,"westwing"),(35,29,"rooftops"),(44,29,"river_tower"),
        (44,21,"rowan"),(44,13,"westwing")]:
        fixture(p,building(key),x,y,depth=3)
    for x in [1,58]:
        for j in range(13,54,9):
            fixture(p,building("westwing" if j%2 else "rowan"),x if x!=1 else 2,j,depth=2)
    row(p,"lantern",(25,21),(29,21),(25,28),(29,28),(22,43),(32,43),
        (20,49),(34,49),(49,49),(48,12),(50,35))
    row(p,"planter",(20,52),(35,52))
    p.bed("iris",(17,52,18,53),(22,52,23,53),(33,52,34,53),(37,52,38,53))
    disc(p,27,33,22,("#403d52","#687698","#e5cb92","#b0ced5"))
    p.linking([(10,50),(27,43),(42,47),(42,38),(50,10),(27,33),(27,18)])


@district("b2","white_forest")
def hollow(p):
    # The grove has grown into rows of trees, with a continuous central
    # approach and two smaller walks between the trunks.
    open_forest(p)
    shop(p,"neighborhood",45,36)
    shop(p,"forest",18,46,mat="cocoa")
    shop(p,"oak",28,19,depth=7,mat="cocoa")
    shop(p,"@station_64",52,9,depth=1)
    west_entry(p,8,49,True)
    p.lane(3,(8,49),(18,48),(28,48),(28,19))
    p.lane(2,(18,46),(18,49))
    p.lane(3,(52,9),(52,37),(45,37),(37,39),(28,39),(8,38),(8,22))
    p.lane(2,(8,22),(14,22),(14,38))
    p.lane(2,(14,29),(22,29),(22,40))
    p.lane(2,(41,19),(41,37))
    p.lane(2,(34,29),(42,29),(51,29))
    p.lane(2,(42,22),(52,22))
    p.lane(2,(34,29),(34,47),(47,47),(52,42),(52,34))
    p.lane(2,(50,43),(39,43))
    p.oval("meadow",(36,42,51,49),(46,15,57,30),(11,48,39,57))
    p.substrate=lambda q,im:raised_beds(q,im,True)
    # Fill the exterior rather than painting a bright empty square outside the gate.
    border=[]
    for y in range(1,64,2):
        for x in range(1,64,2):
            if 16<=x<=40 and 3<=y<=21:continue
            if x<6 or x>=58 or y<11 or y>=54:border.append((x,y))
    for x,y in border:
        area=cells(x-1,y-1,x,y)
        if area<=p.hard and not (p.support|p.reserved)&area:
            fixture(p,"tree",x,y,anchor=[24,48],depth=2,width=2)
    for x in (10,12,18,20,36,38,44,46):
        for y in (16,18,20,26,28,34,36,43,45):
            area=cells(x-1,y-1,x,y)
            if 40<=x<=47 and 31<=y<=36:continue
            if area<=p.hard and not (p.support|p.reserved)&area:
                fixture(p,"tree",x,y,anchor=[24,48],depth=2,width=2)
    plant(p,(53,23,56,26),(44,44,47,45),(12,52,15,55),(28,52,33,55),(22,50,24,53))
    row(p,"lantern",(26,23),(30,23),(26,33),(30,33),(39,36),(49,36),(20,46))
    row(p,"bench",(47,41),(11,51),(35,51))
    p.bed("mix",(52,27,54,28),(51,32,51,34),(21,46,22,47),(13,46,15,47),(41,40,44,41),
          (11,50,13,50),(18,51,20,52),(33,50,36,50),(38,43,41,44))
    p.bed("iris",(50,17,51,24),(54,17,56,18),(43,46,44,49),(24,50,27,51),(15,51,16,53))
    p.linking([(9,49),(18,47),(28,48),(28,20),(45,37),(52,10),(14,23)])



@lru_cache(None)
def item_table():
    from .plan import ROOT
    return json.loads((ROOT/"content/unova_side_items.json").read_bytes())["pickups"]


def pickups(doc):
    """Optional and hidden item coordinates live outside the map's objects."""
    era=doc.get("unova_era")
    key=doc.get("unova_zone") if era=="b2" else str(doc.get("unova_event_bank"))
    x,y=doc.get("unova_origin",[0,0])
    return {(i-x,j-y) for i,j,*_ in item_table().get(era,{}).get(key,[])
            if 0<=i-x<doc["size"][0] and 0<=j-y<doc["size"][1]}
