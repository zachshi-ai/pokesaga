"""Mountain passes: floors shared by ordinary road traffic and later
expeditions. The summit and the northern pass have different gates."""
import numpy as np
from PIL import ImageDraw

from .native import street,coords
from .tiles import speckle
from .karst import chamber,daylight,steps,vein,tooth,BEDROCK
from .vaults import side_arch,lintel,WALLS
from .caverns import tracks,exclude_void,drops
from .summits import escarpment,crags
from .passes import suspended,trestles


def survey(k,doc):
    level=k.split("mt_coronet_")[-1]
    ph=doc["physics"]
    if level=="1f_tunnel_room":
        # A suspended path, accessible only by climbing, loops around
        # both sides. It is not empty padding. Keep both upper ledges.
        exclude_void(doc,exclude=[(14,46)])
    elif level=="2f":
        doc["spawn"]=[28,48]
        # Keep the two isolated landing steps under the ledges.
    else:
        exclude_void(doc,single=True)
    if level=="b1f":
        doc["weather"]="fog"
        water=np.array(ph["water"],bool)
        assert int(water.sum())==528
        # The base of each mid-lake rock is one tile south of the
        # projected summit. Clear only duplicate masks over water.
        for x,y in sorted(coords(water)):
            ph["collision"][y][x]=0
    elif level=="4f_rooms_1_and_2":
        assert len(doc["warps"])>=5


def crystal(pic,p,theme,pts):
    d=ImageDraw.Draw(pic)
    for x,y in pts:
        if p.fixed[y,x] and not p.wet[y,x]:vein(d,x,y,theme,3)


def pass_floor(p,theme,*,flights=(),gems=(),awnings=(),short=False):
    tracks(p)
    hue={"slate":"ore","sea":"ore","limestone":"olive","shale":"royal","glacier":"rime"}[theme]
    chamber(p,theme,{},flights=flights)
    def paint(pic):
        d=ImageDraw.Draw(pic)
        crags(p,pic,theme)
        crystal(pic,p,theme,gems)
        drops(d,p)
        escarpment(d,p,theme)
        made=set()
        for w in p.warps:
            x,y=w["at"]
            if (x,y)in made:continue
            made.add((x,y))
            if w["trigger"]=="down":
                if p.id.endswith("_2f"):lintel(d,x,y,False,WALLS[hue])
                else:daylight(d,x,y)
            elif w["trigger"]=="up":lintel(d,x,y,True,WALLS[hue])
            elif w["trigger"] in ("left","right"):
                up=(x,y) in awnings
                side_arch(d,x,y,w["trigger"],hue,up,steps=3 if short else 4)
        for obj in p.objects:
            x,y=obj["at"]
            if p.fixed[y,x] and not p.wet[y,x]:
                tooth(pic,p,theme,x,y,x+17*y)
            elif p.dry[y,x]:
                for i,j in ((4,11),(6,5),(12,10)):
                    d.line((x*16+i,y*16+j,x*16+i+1,y*16+j),fill=BEDROCK[theme][4])
                    d.point((x*16+i,y*16+j-1),fill=BEDROCK[theme][5])
    p.depth.append(paint)


@street("sinnoh","coronet","cave","cave",survey=survey)
def south(p):
    pass_floor(p,"slate",flights=[(14,21,15,22)],awnings=[(25,3)],
        gems=[(6,3),(10,21),(12,13),(15,11),(24,8),(10,24),(19,24),(22,25)])
    p.linking([(4,8),(5,6),(6,27),(11,23),(14,23),(14,19),(12,18),(15,19)])
    p.linking([(27,20),(27,13),(23,15),(20,16),(16,19)])
    p.linking([(27,7),(25,7),(25,3)])
    p.sail((4,8),(8,5),(16,5),(18,8),(14,9),(22,4),(23,10),(27,10))
    p.sail((14,23),(16,27),(23,27),(27,28))
    p.sail((26,20),(24,17),(25,16),(26,14))


@street("sinnoh","mt_coronet_2f","cave","cave",survey=survey)
def fresco(p):
    # At the large bridge the underneath path is broad enough for a
    # turnout. Coming from below, neither side rail can be used to climb.
    suspended(p,((7,8,36,38,False),(15,23,28,30,False)))
    pass_floor(p,"slate",flights=[(10,31,11,31),(7,34,8,35),(26,32,27,32),
        (18,39,19,39),(11,46,12,47),(24,8,25,9),(7,8,8,9)],
        gems=[(4,27),(25,27),(20,32),(10,41),(24,39),(4,53)],
        awnings=[(11,4),(21,4)])
    def bridge(pic):
        trestles(pic,p,[(5,36,10,38),(13,28,25,30)],"slate")
    p.depth.append(bridge)
    for link in (
        [(27,48),(28,42),(28,40),(17,40),(19,37),(15,35),(24,37),(14,44)],
        [(14,46),(14,54),(12,59),(9,53),(9,47),(6,55),(2,59)],
        [(11,46),(12,36),(3,37),(3,42),(7,41),(7,32),(4,31)],
        [(10,32),(10,28),(26,30),(28,34),(22,33),(15,31),(18,27),(11,25),(7,24)],
        [(7,12),(10,5),(11,4)],[(21,4),(26,3),(24,11),(26,12)]):
        p.linking(link)


@street("sinnoh","mt_coronet_1f_north_room_1","cave","cave",survey=survey)
def north(p):
    pass_floor(p,"slate",flights=[(27,19,28,20)],awnings=[(2,41),(29,35)],
        gems=[(7,30),(14,25),(17,9),(23,28),(4,36),(9,38),(19,37),(11,56)])
    def rails(pic):
        # Broken skid marks stop alongside each passing bay, where a
        # walker can step aside. Leave all other junctions unmarked.
        d=ImageDraw.Draw(pic)
        for u,v,x,y in [(29,31,29,28),(29,28,28,28),(28,30,28,31),
                        (13,39,20,39),(19,39,19,40)]:
            a,b=u*16+8,v*16+8
            dx=(x>u)-(x<u);dy=(y>v)-(y<v)
            for i in range(16*(abs(x-u)+abs(y-v))+1):
                for j in (-4,4):
                    if (i+j)%11 in (2,5,6):continue
                    s,t=a+i*dx+j*dy,b+i*dy+j*dx
                    d.point((s,t),fill="#80706b")
                    d.point((s+dy,t+dx),fill="#c0a28a")
    p.depth.append(rails)
    for link in (
        [(2,41),(6,37),(9,36)],[(11,36),(12,36),(15,35),(16,39),(17,39)],
        [(15,33),(15,31),(6,31),(3,31)],[(19,39),(20,41),(18,42),(23,42),(27,42)],
        [(29,35),(28,36),(24,36),(24,35),(29,31)],
        [(28,26),(27,23),(28,13),(22,10),(15,10)],[(13,10),(12,10),(11,10)],
        [(23,26),(23,27)],[(15,26),(21,26)],
        [(18,44),(18,51),(13,51),(13,60),(21,61)]):
        p.linking(link)


@street("sinnoh","mt_coronet_1f_north_room_2","cave","cave",survey=survey)
def snowfield(p):
    pass_floor(p,"glacier",awnings=[(2,18)],gems=[(6,16),(14,22),(8,25)])
    p.linking([(10,27),(14,26),(15,20),(2,18),(15,17),(15,16)])



@street("sinnoh","mt_coronet_b1f","cave","cave",survey=survey)
def fishery(p):
    pass_floor(p,"sea",flights=[(9,15,11,16),(2,7,4,8),(2,53,4,54)],awnings=[(8,3),(8,60)],
        gems=[(16,16),(21,15),(15,21),(6,41),(28,28),(27,42),(20,34),(22,41),(12,46)])
    def rims(pic):
        d=ImageDraw.Draw(pic)
        # Break up the large lake with reflections of the actual
        # headlands. A school can appear anywhere in the open water.
        for x,y in sorted(coords(p.wet)):
            if p.wet[y-1,x]:continue
            a=x*16;b=y*16
            if not p.fixed[y-1,x]:continue
            for j in range(0,16,3):
                r=speckle(x,j,y)%3
                d.line((a+j,b+2,a+j,b+5+r),fill="#3a7398",width=3)
                d.line((a+j,b+6+r,a+j+2,b+6+r),fill="#76cbce")
        # The flooded teeth are one cell each. Their reflection is
        # purely cosmetic and does not reserve a second tile in water.
        for x,y in ((24,20),(12,21),(15,27),(19,44),(11,49)):
            assert p.fixed[y,x] and not p.wet[y,x]
            tooth(pic,p,"sea",x,y,x+y)
    p.depth.append(rims)
    p.linking([(8,60),(6,59),(3,54),(4,49),(8,49),(8,30)])
    p.linking([(2,57),(3,42),(3,13),(10,13),(16,14),(17,13),(23,13)])
    p.linking([(3,14),(3,4),(6,4),(8,3)])
    p.linking([(10,17),(12,14),(23,14),(27,13)])
    p.linking([(6,17),(5,21),(7,22)])
    p.linking([(29,16),(29,29)])
    p.sail((8,49),(11,50),(18,50),(25,48),(23,38),(21,36),(25,19),(18,17))
    p.sail((11,17),(10,32),(14,34),(8,36))


@street("sinnoh","mt_coronet_1f_tunnel_room","cave","cave",survey=survey)
def tunnel(p):
    pass_floor(p,"slate",awnings=[(2,58)],gems=[(5,47),(12,10),(16,21),(22,47),(16,56)])
    for link in (
        [(2,58),(2,47),(3,52)],
        [(8,52),(11,51),(25,52),(24,38),(24,7),(7,7),(7,22)],
        [(9,59),(19,58),(8,56),(24,54)],[(11,47),(11,38),(13,39)],
        [(11,29),(11,33),(16,29),(16,19),(16,15)],
        [(11,26),(11,12),(7,12)],[(16,44),(19,47),(19,42)]):
        p.linking(link)


@street("sinnoh","mt_coronet_3f mt_coronet_4f_room_3 mt_coronet_5f mt_coronet_6f","cave","cave",survey=survey)
def ridge(p):
    if p.id.endswith("_3f"):
        pass_floor(p,"slate",flights=[(15,18,17,19)],gems=[(4,12),(6,18),(14,17)])
        p.linking([(14,26),(18,26),(16,17),(14,14),(4,15),(3,24),(3,29)])
    elif p.id.endswith("_3"):
        pass_floor(p,"limestone",awnings=[(18,8)],gems=[(6,6),(12,10)])
        p.linking([(2,3),(4,7),(10,8),(12,8),(18,8)])
    elif p.id.endswith("_5f"):
        pass_floor(p,"limestone",flights=[(23,11,25,12),(23,18,25,19)],awnings=[(13,24)],
            gems=[(21,12),(17,22),(26,10)])
        p.linking([(21,7),(24,9),(24,15),(27,15),(23,23),(26,23),(13,24)])
    else:
        pass_floor(p,"limestone",flights=[(6,11,8,12),(6,18,8,19)],gems=[(5,5),(9,12),(9,20)])
        p.linking([(10,24),(8,22),(7,16),(7,7),(7,5)])


@street("sinnoh","mt_coronet_4f_rooms_1_and_2","cave","cave",survey=survey)
def split(p):
    p.retire_sheet("7df2945e")
    pass_floor(p,"limestone",flights=[(33,16,34,18)],awnings=[(40,10)],
        gems=[(12,6),(17,5),(25,7),(37,12),(20,24),(12,22),(58,1),(60,1)])
    p.linking([(7,25),(7,17)])
    p.linking([(7,12),(7,7),(10,6),(9,4),(22,4),(24,6),(26,9),(37,11),(40,10)])
    p.linking([(35,24),(35,15),(37,14),(25,21),(24,19)])
    p.linking([(17,8),(17,6)])
    p.linking([(59,6),(58,3),(60,2),(60,4)])
    p.sail((25,21),(18,23),(13,20),(17,16))
    p.sail((17,8),(15,10),(19,14))
