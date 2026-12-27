"""Cliff shelves, numbered passages and one-way scree runs."""
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .native import coords
from .districts import district,local,fixture,notice,rail,retire
from .habitation import each,exhibit
from .pastures import patch,contour
from .riverways import mark
from .karst import chamber,daylight
from .pinnacle import landing
from .east_unova import neighbors
from .tiles import surface,speckle,sprite
from .promenades import stairs,opaque
from .plan import cells
from .colonnade import arch,pillar,cornice,IVORY,GOLD,LIGHT,INK,DEEP

# Keep the dungeon name in the HUD, but give each return a location
# meaningful to somebody approaching it for the first time.
NAMES=["山脚湖","西坡石室","西坡梯井","石桥西口","东坡石室","双湖洞","东坡梯井",
       "西侧回廊","断层下层","断层上层","红岩平台","试炼岔口","东侧回廊","峰顶隧道","试炼之间"]
# Centre, top step and first level tile of the lower landing.
SLOPES=[(49,9,17),(36,17,23),(54,20,26),(45,30,37),
        (19,47,52),(50,45,52),(64,53,60)]


def prepare_run(p,land,x,y,foot):
    if foot-y<3:raise ValueError((p.id,"short slide",x,y,foot))
    mark(land,True,(x-1,y-1,x+1,y),(x-1,foot,x+1,foot+1))
    mark(land,False,(x-1,y+1,x+1,foot-1))
    # The centre is the only trigger. Railings stop one tile short of
    # it, leaving a straight, clearly signposted approach.
    here=(x,y)
    if not any(tuple(w["at"])==here and w.get("source_warp")=="ledge_scree" for w in p.warps):
        assert here not in p.ports and (x,foot) not in p.ports
        p.warps.append({"at":[x,y],"trigger":"down","source_warp":"ledge_scree",
            "to":{"region":"unova","map":p.data["id"],"at":[x,foot],"unova_native":True}})
    p.ports.add(here)
    p.reserved.add(here)
    p.lane(1,(x,y),(x,y-1))
    p.lane(1,(x,foot),(x,foot+1))


def sand_run(pic,x,y,foot):
    d=ImageDraw.Draw(pic)
    u=x*16+8;v=(y+1)*16;b=foot*16
    for j in range(v,b):
        z=speckle(x,j,31)%3
        r=abs(j-(v+b)//2)*6//(b-v)
        a=u-12-r-z
        end=u+12+r+z
        d.line((a-3,j,end+3,j),fill="#8c5140")
        d.line((a,j,end,j),fill="#c17a48")
        d.line((a+2,j,end-2,j),fill="#da9756")
        d.line((a+4,j,end-5,j),fill="#dfae69")
        if j%7==3:
            a=u+speckle(x,j,19)%17-9
            d.point((a,j),fill="#ffd698")
            d.point((a,j+1),fill="#a47750")
    for dx in (-10,-6,5,9):
        for j in range(v+6,b-11,17):
            d.line((u+dx,j,u+dx,j+speckle(dx,j)%5+5),fill="#f7c67c" if dx>-9 else "#bf8154")
    for dx in (-17,17):
        a=u+dx
        d.rectangle((a-4,v-18,a+4,v+1),fill="#a4754a",outline="#593e42")
        d.rectangle((a-4,v-17,a+4,v-10),fill=LIGHT,outline=INK)
        d.line((a-2,v-7,a-2,v-2),fill=IVORY)
        d.line((a-2,v-14,a+2,v-14),fill=IVORY)
    for j in [v-5,v+2]:
        d.line((u-5,j-4,u,j,u+5,j-4),fill=INK,width=4)
        d.line((u-5,j-4,u,j,u+5,j-4),fill="#fff3ac",width=2)
    for i in range(19):
        a=u-17+speckle(x,i,y)%35
        j=b+speckle(y,i,x)%9
        d.line((a,j,a+1,j),fill="#c6985e")


def mouth(pic,x,y,span=1,hue="#d8b27d"):
    """The last visible step coincides with the trigger, not the
    beginning of the overhang. Show the full width of double portals."""
    d=ImageDraw.Draw(pic)
    a=x*16;u=a+span*8;v=y*16+12
    half=span*8+4
    for size,c in [(half+8,"#703e39"),(half+6,"#97553d"),(half+3,hue),(half,"#503c38"),(half-2,"#241f2b")]:
        d.ellipse((u-size,v-14-2*size,u+size-1,v-14),fill=c)
        d.rectangle((u-size,v-14-size,u+size-1,v-2),fill=c)
    for side in (-1,1):
        x1=u+side*(half+3)
        for i in range(3):
            h=v-9-i*8
            d.rectangle((x1-3,h,x1+3,h+6),fill=hue,outline="#704942")
            d.line((x1-2,h+1,x1+2,h+1),fill="#f8dab1")
        d.rectangle((x1-4,v-4,x1+4,v+2),fill="#a27156",outline=INK)
    for i in range(2):
        v1=v-4+i*4
        d.rectangle((a-i,v1,a+span*16-1+i,v1+3),fill="#947561",outline="#5a4847")
        d.line((a-i,v1,a+span*16-1+i,v1),fill="#ead39e")
    y0=v-18-2*half
    d.polygon([(u-5,y0-3),(u+5,y0-3),(u+3,y0+5),(u-3,y0+5)],fill="#f6d2a0",outline="#74453d")


def summit_arch(pic,x,y):
    d=ImageDraw.Draw(pic)
    u=x*16+8;v=y*16+8
    for i in (-19,19):pillar(d,u+i,v-45,46)
    arch(d,u,v+5,28,47,entry=True)
    cornice(d,u-27,u+27,v-50)
    d.polygon([(u-25,v-50),(u,v-68),(u+25,v-50)],fill=DEEP,outline=INK)
    d.polygon([(u-9,v-59),(u,v-66),(u+9,v-59),(u,v-51)],fill=GOLD,outline=INK)
    d.line((u-6,v-59,u,v-63,u+6,v-59),fill=IVORY,width=2)


def mountainside(p):
    def frame(pic):
        d=ImageDraw.Draw(pic)
        faces={(int(w["at"][0]),int(w["at"][1])) for w in p.warps if w["trigger"]=="step"}
        for x,y in sorted(faces,key=lambda pt:(pt[1],pt[0])):
            if (x,y)==(48,66) or (x-1,y) in faces:continue
            if (x,y)==(47,5):
                summit_arch(pic,x,y)
                continue
            span=2 if (x+1,y) in faces else 1
            rock="#d46c52" if (x,y)==(68,25) else "#71a8ad" if (x,y) in [(48,61),(73,56)] else "#d8b27d"
            mouth(pic,x,y,span,rock)
        for x,y,foot in SLOPES:sand_run(pic,x,y,foot)
    p.depth.append(frame)


def rock_floor(p,solid,catches,kind="dust",wall="bluff"):
    """Walking ground, dark encounter patches and fixed rock on one grid."""
    for x,y in p.reserved|p.arrivals:
        if solid[y,x]:raise ValueError((p.id,"closed shelf",x,y))
    p.data["street_plan"]=1
    p.fixed=solid
    p.dry=~solid
    p.hard=coords(solid)
    p.encounters=p.step=catches&~solid
    p.habitat={}
    v=p.data["physics"]
    v["collision"]=solid.astype(int).tolist()
    v["grass"]=p.step.astype(int).tolist()
    v["phenomena"]=["".join(r)for r in np.where(p.step,"2","0")]
    p.land.fill(kind)
    p.land[p.fixed]=wall
    p.land[p.step]="marl"
    p.underlay[:,:]=True
    p.substrate=lambda _,pic:opaque(pic)
    def patches(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(p.encounters)):
            for i in range(3):
                u=16*x+3+speckle(x,y,i*11)%10
                v=16*y+4+speckle(y,x,i*13)%11
                d.line((u-2,v,u,v-2,u+2,v),fill="#906042")
                d.line((u-1,v,u+2,v),fill="#dba466")
                d.point((u,v+1),fill="#906042")
    p.depth.append(patches)


@district("bw","victory",base="dust",path="trail")
def terraces(p):
    # All six major shelves retain independent entrances. Two strips on
    # the west used to be unreachable. Join each to its own height only.
    # Pair the two western doors along one wall (the left foot is the
    # returning landing). Neither door can retrigger on a arrival.
    for w in p.warps:
        if tuple(w["at"])==(45,16):
            p.ports.remove((45,16))
            p.reserved.discard((45,16))
            p.ports.add((45,15));p.reserved.add((45,15))
            w["at"]=[45,15]
    land=p.dry.copy()
    mark(land,False,(46,0,52,5),(54,4,57,4),(43,13,46,14))
    mark(land,True,(47,5,47,5),(46,6,49,8),(43,6,56,8),
        (35,14,38,16),(37,16,44,17),(43,16,45,18),(45,15,45,15),(42,17,59,18),
        (51,17,54,18),(56,16,60,17),(57,13,63,16),(35,25,43,26),
        (42,27,55,29),(44,27,50,30),(55,27,58,28),(28,21,31,23),
        (28,37,31,42),(30,38,34,43),(19,43,28,44),(12,40,15,42),
        (17,44,21,46),(29,36,29,38),(32,38,37,39),(34,35,39,37),
        (38,37,59,38),(55,36,61,38),(61,31,65,37),(64,30,76,38),
        (67,26,72,31),(70,25,73,29),(62,36,66,41),(53,42,63,43),
        (38,42,55,43),(30,43,32,46),(37,41,42,42),(57,41,65,42),
        (46,52,53,54),(55,51,64,54),(67,49,72,50),(76,46,80,47),
        (40,62,54,64),(64,60,70,62),(73,57,79,58),(30,60,37,61),
        (12,53,19,55),(21,49,26,52),(9,50,12,52),(86,50,90,52))
    for x,y,foot in SLOPES:prepare_run(p,land,x,y,foot)
    # No one can step between adjacent elevations. The launch and the
    # runout have clear ground to turn, even when the slope is declined.
    for w in p.warps:
        if w["trigger"]!="step":continue
        x,y=w["at"]
        if y!=66:mark(land,False,(x,y-1,x,y-1))
        land[y,x]=True
    rock_floor(p,~land,p.encounters)
    mounts=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    p.land[mounts>4]="crag"
    p.land[mounts>9]="shadow"
    p.land[mounts>11]="pine"
    p.rural=True
    # Climb the interior via the southwestern cave. The eastern spur
    # loops back through the two pools and rejoins at the lower shelf.
    p.lane(3,(48,65),(48,63),(35,63),(29,60),(20,58),(16,55),(11,52),(8,49))
    p.lane(2,(48,65),(48,61))
    p.lane(2,(48,63),(59,63),(65,61),(70,60),(73,58),(73,56))
    p.lane(2,(73,58),(80,56),(86,52),(91,48))
    p.lane(2,(29,60),(29,53),(24,50),(22,48),(22,47))
    p.lane(2,(19,55),(19,52),(23,52),(27,54))
    stairs(p,47,49,64,65)
    p.arrow(48,66,"down")
    p.lane(2,(48,51),(48,53),(59,53),(61,52),(68,50),(72,48),(79,45),(84,42))
    p.lane(2,(59,50),(59,53))
    p.lane(2,(63,52),(64,53))
    p.lane(2,(82,42),(81,43))
    # The double bend on the middle floor joins all seven portals.
    p.lane(2,(13,41),(15,42),(19,44),(26,44),(29,42),(32,40),(32,37))
    p.lane(1,(19,43),(19,47))
    p.lane(2,(29,42),(27,42),(29,45),(31,46))
    p.lane(2,(32,40),(38,42),(46,42),(50,43),(55,42),(62,42),(64,40),
           (66,35),(71,30),(72,26),(68,26))
    p.lane(2,(48,41),(48,43),(50,44),(50,45))
    p.lane(2,(57,40),(57,42))
    p.lane(2,(39,40),(39,42))
    p.lane(2,(66,35),(65,32),(69,29),(68,25))
    p.lane(2,(65,36),(57,37),(47,37),(39,37),(35,36),(29,33),(23,30))
    p.lane(2,(65,36),(62,37),(58,37),(58,36))
    p.lane(2,(56,35),(56,37))
    p.lane(2,(48,36),(48,37))
    p.lane(2,(68,29),(72,29),(76,34),(75,36),(66,36))
    p.lane(2,(32,39),(30,38),(28,41))
    p.lane(1,(33,38),(35,37))
    # Upper galleries and the crest.
    p.lane(2,(30,21),(36,24),(39,26),(44,28),(53,28),(58,27))
    p.lane(2,(48,26),(48,28))
    p.lane(2,(54,26),(54,28))
    p.lane(1,(45,28),(45,30))
    p.lane(2,(39,26),(41,27))
    p.lane(2,(35,14),(37,16),(44,16),(47,18),(57,18),(60,15),(62,13))
    p.lane(2,(44,15),(44,17))
    p.lane(2,(52,16),(52,18))
    p.lane(2,(54,18),(54,20))
    p.lane(2,(41,7),(55,7))
    p.lane(2,(47,5),(47,7),(49,8),(49,9))
    p.lane(2,(53,5),(53,7))
    p.linking([(48,65),(48,62),(22,47),(19,52),(8,49),(64,60),(73,57),(91,48)])
    p.linking([(48,52),(59,51),(81,43),(64,53),(50,52)])
    p.linking([(32,38),(19,47),(28,42),(39,41),(48,42),(50,45),(57,41),(68,26),
               (56,36),(58,36),(48,37),(45,37),(23,30)])
    p.linking([(48,27),(41,27),(30,21),(36,23),(54,26),(45,30)])
    p.linking([(44,16),(45,18),(53,17),(36,17),(49,17),(54,20),(62,13)])
    p.linking([(47,7),(53,6),(49,9)])
    mountainside(p)
    # A single map can have many independent galleries. Never allow a
    # scenery change to connect two elevations or cut off a side spur.
    areas,n=ndimage.label(p.dry)
    assert n==6 and len({areas[y,x] for x,y in ((47,7),(44,16),(48,27),(48,42),(59,51),(48,62))})==6
    for x,y,foot in SLOPES:
        assert 0<areas[y,x]<areas[foot,x] and p.fixed[y+1:foot,x].all(),(x,y,foot)
    p.spawn=(48,65)
    p.data["spawn"]=list(p.spawn)
    neighbors(p,{(52,45):("向导","看见黄桩之间的双箭头了吗？对准它往下走，就能滑到下层。想上山得走洞里。"),
        (42,8):("登山客","金色山门后就是联盟。我每次走到这里，都会回头看看来时的路。")})
    notice(p,51,62,"冠军之路　↑ 山脚湖　→ 双湖洞　↓ 徽章检查关。浅色路面可以歇脚，深色碎石里常有动静。")
    notice(p,55,41,"东面靠山的一条路通往东侧回廊。拐进红色石拱下，沿梯井往上就能到峰顶。")
    notice(p,45,27,"西侧是观景台。两根黄桩之间是单向滑坡，回程请走石阶。")
    # Low, segmented guardrails frame the shelves. Keep the lips themselves
    # free, with a full cell for the optional descent or a change of mind.
    rail(p,"fence",(40,9,45,9),(52,9,56,9),(37,18,40,18),
         (56,20,59,20),(36,28,39,28),(47,31,52,31),
         (14,45,16,45),(22,46,24,46),(54,45,59,45),(34,44,37,44),
         (47,55,52,55),(60,55,62,55),(67,53,69,53),(40,66,44,66),(52,66,56,66))
    # The mountain is above the tree line. Forest only at its foot,
    # with dwarf shrubs and red stone cairns marking the lookouts.
    from .sanctuary import grove_edge
    ys,xs=np.indices(p.fixed.shape)
    grove_edge(p,(mounts>10)|((ys>=65)&(mounts>4)&((xs<39)|(xs>58)))|
        ((mounts>6)&(ys>=48)&((xs<22)|(xs>71))))
    def markers(pic):
        outcrops(pic,p,areas)
        d=ImageDraw.Draw(pic)
        for x,y in ((7,48),(10,46),(15,38),(18,41),(26,22),(27,20),(34,12),
                    (40,5),(57,6),(83,39),(87,43),(89,46),(35,58),(33,59),
                    (36,60),(38,61),(62,59),(62,58),(9,55),(27,66)):
            if not p.fixed[y,x]:continue
            shrub(d,x,y)
        for x,y in ((25,29),(29,19),(34,14),(58,26),(76,30),(82,40),
                    (45,61),(51,60),(70,56),(20,44),(26,54),(86,48),(7,46)):
            if p.fixed[y,x]:cairn(d,x*16+8,y*16+14)
    p.depth.insert(-1,markers)
    from .alpenglow import trails
    trails(p)


def outcrops(pic,p,areas,substrate=None):
    """Bands of rock rise above the traversable edge. Do not draw across
    the shelf above, the foot of a prop or any of the descent lanes."""
    d=ImageDraw.Draw(pic)
    for y in range(1,p.h):
        for x in range(p.w):
            above=0
            for j in range(y-1,max(-1,y-5),-1):
                if not p.fixed[j,x] or (x,j) in p.fences or (substrate is not None and not substrate[j,x]):break
                above+=1
            if not areas[y,x] or not above:continue
            z=speckle(x,y,493)
            v=y*16-1
            u=x*16
            # An offset seam every other course breaks up the square grid.
            h=min(above*16,19+z%9+(7 if y>52 else 13))
            for i in range(3):
                size=min(h,12)
                if size<5:break
                top=v-size
                hi=("#d49264","#e6a877","#eab784")[i]
                edge=("#78413b","#95533e","#985441")[i]
                mid=("#a15f48","#b77555","#bd7e56")[i]
                d.rectangle((u,top+1,u+15,v),fill=mid)
                a=u+z%11+2
                d.line((u,v,u+15,v),fill=edge)
                d.line((u,top+1,u+15,top+1),fill=hi,width=2)
                d.line((a,top+2,a-2,top+5,a-1,v),fill=edge)
                d.line((a+1,top+2,a-1,top+5),fill=hi)
                if z%5:d.line((u+4,v-2,u+8,v-2,u+11,v-4),fill=edge)
                v=top;h-=size;z=z//7+53


def cairn(d,u,v):
    for i,w in enumerate([8,6,5,3]):
        a=u+(i%2)
        d.ellipse((a-w,v-6,a+w,v),fill="#ac6749" if i<3 else "#d54632",outline="#744438")
        d.line((a-w+2,v-4,a-1,v-5,a+w-2,v-5),fill="#ffd699")
        v-=5


def shrub(d,x,y):
    u=x*16+6;v=y*16+14
    for a,b in [(u-2,v-4),(u+3,v-7),(u+7,v-3)]:
        d.ellipse((a-5,b-5,a+5,b+3),fill="#678250",outline="#4a5d43")
        d.line((a-3,b-2,a-1,b-4,a+2,b-4),fill="#c7cb69",width=2)
    if speckle(x,y,45)%3:
        for a,b in [(u+2,v-10),(u-2,v-6),(u+7,v-4)]:
            d.ellipse((a-2,b-2,a+2,b+2),fill="#ee7c54")
            d.point((a,b),fill="#fff799")


# Story entrances on the outside and internal stairwells share a precise
# footprint. A shallow gold stair goes up, a dark blue one leads down.
UP={215:[216],216:[217],217:[218],219:[221],220:[219],222:[223],
    223:[224],224:[225],225:[226],226:[228],227:[228]}
RANGE={
    215:("copper",[(11,34,12,35)],[(15,19),(8,24),(8,33),(5,2)]),
    216:("limestone",[],[(7,12),(12,8),(17,9)]),
    217:("limestone",[],[(6,10),(8,8),(5,7)]),
    218:("iron",[],[(6,9),(6,2)]),
    219:("slate",[(4,11,6,11)],[(7,8),(7,9)]),
    220:("copper",[],[(6,12),(14,12),(9,21),(12,6)]),
    221:("slate",[],[(4,7),(8,4)]),
    222:("shale",[(7,7,9,8),(7,11,9,11),(7,13,9,14)],[(11,9),(16,11),(25,11),(26,17)]),
    223:("shale",[],[(9,6),(7,13),(12,16)]),
    224:("iron",[(5,13,7,13)],[(7,10),(9,8),(6,9)]),
    225:("iron",[(8,8,8,9)],[(7,7),(4,12),(7,16)]),
    226:("iron",[],[(14,12),(5,10),(17,10),(20,15)]),
    227:("iron",[(10,35,12,36),(18,29,20,30),(14,22,15,23),(14,16,15,17)],
         [(13,29),(16,24),(13,18),(12,17),(16,14)]),
    228:("limestone",[],[(4,5),(15,5)]),
    229:("shale",[],[(3,2),(7,2)]),
}


def branching(pic,idx):
    d=ImageDraw.Draw(pic)
    if idx==226:
        # The route to the secluded room follows a narrow fissure.
        mouth(pic,5,11,1,"#a67675")
    elif idx==229:
        daylight(d,5,9)
        # Concentric rings on the platform, kept behind the encounter.
        for r,c in [(42,"#805362"),(40,"#efca8a"),(37,"#915e54"),(35,"#bc8363"),
                    (21,"#915e54"),(19,"#eac78d"),(15,"#945d51")]:
            d.ellipse((88-r,75-2*r//3,88+r,75+2*r//3),fill=c)
        for a in (58,118):cairn(d,a,66)
        d.polygon([(88,63),(96,77),(88,74),(80,77)],fill="#e5b765",outline="#74423d")


@each(range(215,230),[])
def galleries(p):
    idx=p.data["unova_zone_id"]
    p.data["name"]=("冠军之路·" if idx!=229 else "")+NAMES[idx-215]
    if idx==226:
        # An isolated floor dot embedded in the wall. Never reachable
        # from an entrance, never a socket, landing or actor location.
        assert (20,15) not in p.reserved|p.arrivals
        p.fixed[15,20]=True
        p.dry[15,20]=p.encounters[15,20]=p.step[15,20]=False
        p.hard.add((20,15))
        ph=p.data["physics"]
        ph["collision"][15][20]=1
        ph["grass"][15][20]=0
        if "phenomena" in ph:
            line=ph["phenomena"][15]
            ph["phenomena"][15]=line[:20]+"0"+line[21:]
    if idx==228:landing(p,"victory",(53,6))
    if idx==229:
        p.data["spawn"]=[5,8]
        p.spawn=(5,8)
    theme,flights,glints=RANGE[idx]
    stairs_into={}
    for w in p.warps:
        dest=w["to"]["map"]
        if w["trigger"]!="step" or dest=="unova_victory":continue
        goal=int(dest.rsplit("_",1)[-1])
        if 229 in (idx,goal):continue
        assert (goal in UP.get(idx,()))!=(idx in UP.get(goal,()))
        stairs_into[tuple(w["at"])]=goal in UP.get(idx,())
    chamber(p,theme,stairs_into,flights=flights,glints=glints,callback=lambda pic:branching(pic,idx))

    def way(*pts,w=3):
        p.lane(w,*pts)
        p.linking(list(pts))

    if idx==215:
        way((12,39),(12,32),(14,31),(14,24),(15,24))
        way((5,6),(4,4))
        p.sail((13,25),(12,25),(11,20),(12,16),(11,9),(6,5),(5,5))
    if idx==216:
        # The boulder at the top is a shortcut opened from the reverse side.
        way((5,17),(6,14),(13,13),(13,10),(14,9))
        way((14,4),(17,5),(17,8))
        p.lane(3,(14,4),(14,10))
    if idx==217:
        way((12,9),(7,9),(4,8),(4,12),(6,13),(6,15))
        p.lane(2,(4,9),(4,4),(5,4))
        p.linking([(4,9),(5,4)])
        p.lane(1,(6,9),(6,11))
    if idx==218:way((6,4),(7,6),(8,8),(9,11))
    if idx==219:
        way((5,15),(5,14),(10,14),(9,9),(8,4))
        p.lane(2,(5,14),(4,9))
        p.linking([(5,14),(4,9)])
    if idx==220:
        way((5,24),(10,22),(11,20),(14,19),(15,15),(15,11),(4,11),(4,16))
        way((12,5),(10,4),(7,5))
        p.sail((5,16),(7,16),(10,14),(13,15),(15,15))
        p.sail((9,10),(9,9),(9,6),(9,5))
    if idx==221:way((8,9),(9,8),(7,7),(6,4))
    if idx==222:
        way((18,20),(9,19),(8,15),(8,12),(8,6),(9,3),(10,3))
        p.lane(1,(8,12),(24,12),(25,12),(25,17))
        p.linking([(8,12),(18,12),(25,17)])
        p.lane(1,(8,10),(12,10))
        p.lane(2,(24,12),(24,10),(17,10))
        p.linking([(25,12),(17,10)])
    if idx==223:
        way((14,20),(13,19),(8,19),(7,16),(6,14),(6,10),(9,11),(10,13))
        way((6,4),(6,7),(4,7))
        p.lane(2,(3,8),(9,8))
    if idx==224:
        way((15,19),(15,17),(16,18))
        p.lane(1,(14,17),(14,19))
        way((9,18),(11,18),(11,14),(7,14),(5,11),(2,11),(2,6),(4,6),(4,2),
            (10,2),(10,5),(12,6),(11,9))
        p.lane(3,(11,9),(11,14))
        p.lane(2,(7,9),(7,6),(11,6))
    if idx==225:way((4,17),(4,15),(6,12),(8,10),(8,4))
    if idx==226:
        way((13,21),(14,19),(17,18),(17,16),(17,19),(23,19),(23,21))
        way((20,5),(15,5),(15,8),(15,11))
        way((5,12),(6,13),(14,13))
        p.lane(2,(15,10),(15,15),(16,18))
    if idx==227:
        way((11,40),(11,33),(18,33),(19,28),(15,27),(14,20),(13,12))
        p.lane(2,(15,25),(20,26),(21,27),(18,28))
    if idx==228:
        way((9,9),(9,6),(6,5),(6,4),(8,5),(12,5),(12,4))
    if idx==229:way((5,8),(5,5))
