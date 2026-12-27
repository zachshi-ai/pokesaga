"""Walking circuits in the valleys, lakes and mountain country.

The route width records foot traffic, not a change to a story trigger. Edges
of grass and one-way banks always come from the playable map's own physics.
"""
from PIL import ImageDraw
from .native import street
from .boulevard import finish,disc
from .tiles import speckle
from . import backcountry,marina,ridgeways


def way(names,base="lawn",path="trail",*,yards=True,snow=False,survey=None):
    def install(fn):
        @street("sinnoh",names,base,path,yards=yards,snow=snow,survey=survey)
        def draw(p):
            p.cross_grass=True
            p.rural=True
            fn(p)
            p.boundary()
        return fn
    return install


@way("201")
def verity_fork(p):
    # Long ledge by the lake. Coming back from Sandgem the north trail
    # feeds the drop. On the outward trip the first grass bank is mandatory.
    p.lane(3,(16,31),(16,24),(18,22),(37,22),(43,21),(49,21),(49,13),(63,13))
    p.lane(2,(0,22),(15,22))
    p.lane(2,(0,17),(6,17),(22,17),(31,17),(40,17),(43,14))
    p.lane(2,(32,16),(32,21))
    p.lane(2,(37,22),(46,23),(52,22),(55,20),(55,17))
    p.bed("mix",(3,17,6,18),(6,14,9,15),(14,16,18,16),(28,14,31,15),
          (37,16,40,16),(1,20,4,20),(10,24,12,25),(31,24,35,25),(54,10,57,11),(59,15,61,15))
    p.bed("iris",(10,20,12,21),(15,25,17,26),(45,20,47,20),(55,22,57,23),(24,16,25,16))
    p.linking([(16,30),(0,22),(32,17),(62,13)])


@way("202")
def trainer_turns(p):
    # Two continuous one-way banks. The southbound shortcuts still land
    # opposite the through path. Do not turn the old green squares into tiles.
    p.lane(3,(26,31),(26,27),(9,27),(4,25),(4,17),(10,17),(10,21),(25,21),(27,19),(27,6),(13,6),(13,0))
    p.lane(2,(10,17),(10,12),(12,12))
    p.lane(2,(11,6),(9,6),(9,9))
    p.lane(2,(10,16),(14,16),(14,20))
    p.bed("iris",(10,1,11,3),(16,3,17,5),(24,7,25,9),(8,14,9,15),(12,13,16,14),
          (8,28,10,29),(20,29,22,30),(28,25,29,27))
    p.bed("mix",(13,7,15,8),(11,18,12,19),(4,14,6,15),(17,19,19,19),(24,24,26,24))
    p.linking([(26,30),(11,27),(4,18),(10,13),(24,21),(27,8),(14,1)])


@way("203")
def coal_pass(p):
    marina.embankment(p,town=True)
    backcountry.extend(p)
    p.lane(3,(0,23),(14,23),(20,22),(35,22),(48,22),(53,21),(53,13),(54,13))
    p.lane(2,(11,22),(11,10),(16,10),(18,12),(18,16))
    p.lane(2,(5,21),(5,10),(9,10),(11,10))
    p.lane(2,(24,22),(24,16),(26,13),(28,13))
    p.lane(2,(41,15),(48,15),(50,13),(53,13))
    p.lane(2,(39,17),(47,17),(48,15))
    p.bed("mix",(5,19,7,20),(14,18,19,20),(14,8,17,9),(18,15,21,16),
          (25,12,27,12),(30,7,32,8),(43,20,46,20),(48,16,50,17),(50,10,54,11))
    p.linking([(0,23),(11,11),(26,14),(44,22),(54,14)])


@way("204")
def twin_ponds(p):
    p.lane(3,(14,31),(14,19),(10,19),(10,8),(11,1))
    p.lane(2,(22,31),(22,28),(18,28),(18,22),(22,22))
    p.lane(2,(18,22),(18,18),(15,17))
    # The fishing spur is one clear grass tile between three strips of
    # unbroken fence. Let the turf continue through the entire spur.
    p.grass_spur=(17,18,23,30)
    p.bed("iris",(9,3,10,5),(12,3,13,6),(7,20,9,20),(15,16,16,18),
          (12,24,12,28),(19,29,21,30),(27,15,29,15))
    p.linking([(14,30),(10,19),(11,2)])


@way("route_204_north")
def meadow_gardens(p):
    backcountry.extend(p)
    p.lane(2,(11,0),(11,6),(15,10),(20,10),(20,21),(11,21),(11,27),(20,27))
    p.lane(2,(11,10),(11,13),(19,13))
    p.lane(2,(11,21),(11,18),(12,18))
    p.existing((10,23,12,25),(4,2,9,7),(13,2,21,5),(4,9,9,12))
    p.bed("mix",(13,11,18,12),(19,6,21,8),(11,19,14,20),(15,22,18,23),(12,29,18,29))
    p.linking([(11,1),(20,12),(11,22),(20,27)])



LAWN="73cda4 a4c3c9 43a982 73c5a4 b4ff83 b6fb75 91e7b8 69c56c 89d57c"
OLD_PATH="fee6a7 e8d191 bda474 fade91 faeebf f0d17a daac75"
EARTH="958b67 676658 615949"
# The imported road can be outlined in green with a blue-grey core.
# Replace the edging with the same pass or it leaves a ring across the
# new surface. Only on the approaches, never over the hotel's mosaic.
CHALK="cdcfda b4c5d4 acbdc5 a9afc9 6ca797 18a46a"


def edgework(p,extra="",base=None):
    """Match ground by local colour, so wooden spans, ledges, borders and
    overhead machinery remain part of the supplied scene at exact scale."""
    p.yards=False
    palette=" ".join([LAWN,OLD_PATH,extra if extra!=EARTH else ""])
    if p.id[7:] in ("208","209","212","214","215","valor_lakefront","trophy_garden"):
        palette+=" "+CHALK
    # Exposed old edge colours occur *inside* some straight paths.
    # Apply the extra matches only on the route sheets that use them.
    name=p.id[7:]
    if name in ("205","route_205_north","210","214","221","225","226","229","230"):
        palette+=" 5dd02e 3a9744 80cd70 d5b46a dec56a bfaf49 b7e4a0 18a46a"
    materials={palette:base or p.base}
    if extra==EARTH:
        # The quarry floor and the lawn have distinct source materials.
        # Only round a footpath into grass where there really is turf.
        materials[EARTH]="marl"
    finish(p,materials,cover=palette+" "+extra)


@way("205")
def double_river(p):
    # Hikers' return over the west ridge, lower cut across the grass
    # and the direct route to the roadside rest house.
    p.lane(3,(0,85),(25,85),(31,86))
    p.lane(3,(25,85),(25,68),(26,49),(25,37),(23,24),(22,19))
    p.lane(2,(25,66),(15,66),(15,56),(16,45),(16,26),(14,26),(15,18),(15,5))
    p.lane(3,(15,39),(17,35),(17,27),(14,25),(14,19))
    p.lane(2,(14,8),(16,10),(22,9),(22,0))
    p.lane(2,(14,18),(20,18),(21,19),(23,19))
    p.lane(2,(16,62),(25,62))
    p.lane(2,(24,67),(15,67))
    p.lane(2,(15,40),(26,40))
    p.lane(2,(15,10),(9,12),(6,15),(2,15))
    p.doors((22,18))
    p.existing((21,74,29,82))
    p.bed("iris",(3,83,7,83),(20,86,23,87),(26,83,28,83),(23,71,26,72),
          (17,61,19,62),(23,44,26,46),(16,11,17,13),(22,8,22,10))
    p.bed("mix",(20,22,22,23),(24,27,26,28),(22,57,24,59),(20,65,23,66),(12,86,15,87))
    edgework(p,EARTH)
    p.linking([(0,85),(31,86),(25,72),(15,63),(22,19),(23,1),(15,6)])


@way("route_205_north")
def fishing_bridges(p):
    p.lane(2,(3,13),(4,13),(4,19),(16,19),(16,22),(27,22),(31,20))
    p.lane(2,(0,21),(4,21),(4,19))
    p.lane(2,(26,22),(26,17),(27,14))
    p.existing((9,16,24,24))
    p.bed("mix",(2,15,3,17),(5,20,8,21),(26,20,28,20))
    p.bed("iris",(23,8,26,9),(26,23,28,24),(4,11,6,12))
    edgework(p,EARTH)
    p.linking([(3,13),(0,21),(31,20)])


@way("forest",base="fern",path="dirt")
def old_growth(p):
    p.lane(2,(29,86),(26,82),(26,72),(38,72),(38,65),(42,65),(42,59),
           (50,59),(50,62),(53,62),(53,74),(55,75),(55,78),(64,78),
           (64,74),(75,74),(75,63),(81,63),(81,60),(84,60),(84,48),
           (76,48),(76,37),(86,37))
    p.lane(2,(76,38),(76,34),(75,34),(75,17),(74,16))
    p.lane(2,(26,78),(28,78),(31,74),(36,74),(37,72))
    p.lane(2,(54,64),(64,64),(64,69))
    p.lane(2,(68,73),(68,66),(76,66))
    p.lane(2,(81,59),(78,56),(71,56))
    p.lane(2,(71,37),(67,37),(67,33))
    p.lane(2,(75,34),(75,19))
    p.bed("iris",(21,75,25,77),(27,80,30,82),(38,67,40,69),(45,60,49,61),
          (56,67,58,69),(71,68,74,69),(81,36,84,36),(73,18,78,19))
    edgework(p,"5dd02e 3a9744 80cd70 d5b46a dec56a bfaf49 b7e4a0 fff6ee faf7d2 eeeed5 18a46a")
    p.linking([(29,85),(38,69),(53,66),(65,74),(84,51),(85,37),(75,18)])


@way("eterna_forest_outside",base="fern")
def forest_shoulder(p):
    p.lane(2,(63,21),(55,21),(55,31),(57,31),(57,35),(57,44),(52,44),(52,49),
           (29,49),(29,55),(23,55),(23,63))
    p.lane(2,(29,49),(30,44),(36,44),(40,49))
    p.bed("mix",(31,47,34,49),(44,47,47,48),(54,42,56,44),(23,57,26,58))
    edgework(p)
    p.linking([(23,62),(33,49),(57,42),(63,21)])


@way("windworks")
def wind(p):
    from . import turbines
    turbines.install(p)
    p.lane(2,(0,22),(18,22),(18,16),(20,16))
    p.square("quay",(17,15,21,16))
    p.lane(2,(18,21),(23,21))
    p.doormat(19,15,"slate")
    p.bed("mix",(1,24,4,25),(17,17,18,18),(21,18,22,19))
    edgework(p)
    p.linking([(0,22),(17,22),(18,15)])


@way("fuego_ironworks_outside",base="moss",path="dirt")
def ironworks(p):
    p.lane(2,(8,11),(9,13),(22,13),(24,13),(24,12),(28,12),(31,12))
    p.lane(2,(21,31),(21,29),(25,29))
    p.square("slate",(7,12,11,12))
    p.bed("iris",(12,14,16,14),(19,29,22,29))
    edgework(p,EARTH)
    from .sinnoh_gardens import foundry
    p.depth.append(lambda im:foundry(p,im))
    p.linking([(8,11),(21,13),(31,12)])


@way("206",yards=False)
def cycling(p):
    from . import switchback
    switchback.crossing(p)
    # A channel painted across the old lower field ended at the matrix
    # edge. Return its swimmers to the footpath, never to the cycle deck.
    p.data["street_beached"]=[[x,y,21 if x==20 else 22,y]
        for y in range(88,92) for x in (20,*range(23,32))]
    p.lane(2,(13,112),(13,117),(15,122),(16,127))
    p.lane(2,(15,120),(22,120),(22,75),(23,73),(23,40),(11,40),(11,35))
    p.lane(2,(17,78),(17,103),(13,103),(13,105))
    p.lane(3,(17,0),(17,105))
    p.lane(3,(20,40),(20,44),(22,45),(22,47),(23,49),(23,73))
    p.lane(2,(17,78),(17,41),(22,41),(23,39),(23,32),(22,31))
    p.lane(2,(17,41),(17,0))
    p.square("trail",(21,54,23,56))
    p.existing((9,0,20,111))
    p.bed("mix",(20,112,21,115),(17,119,20,119),(16,124,18,124),(23,38,25,39))
    p.linking([(13,113),(17,126),(22,103),(22,32),(11,36)])
    p.linking([(17,1),(17,41),(17,88),(13,104)])



@way("207")
def steep_crest(p):
    # Preserve the ascent along the west bank and the stair to the lookout.
    p.lane(3,(12,31),(12,20),(17,20),(17,0))
    p.lane(3,(17,8),(53,8))
    p.lane(2,(31,8),(31,13),(43,13),(44,16),(49,16))
    p.lane(2,(60,13),(57,13),(57,16))
    p.existing((15,16,19,23),(29,16,34,25))
    p.bed("mix",(13,7,15,10),(20,6,22,9),(25,9,28,11))
    edgework(p,EARTH)
    p.linking([(12,30),(17,1),(53,8)])


@way("208")
def berry_truss(p):
    # River gorge. Its existing timber spans and the island of rock
    # between the two falls stay visible through the walk layer.
    p.lane(2,(8,20),(25,19),(38,19),(38,11),(43,11),(43,15),(57,15),(57,23),(63,23))
    p.lane(2,(57,13),(57,15))
    p.lane(2,(44,15),(47,17),(47,21))
    p.existing((0,0,34,31))
    p.square("trail",(56,22,63,23))
    p.doormat(57,13)
    p.bed("mix",(56,19,60,20),(51,13,53,14),(60,24,63,25),(50,20,52,22))
    edgework(p,EARTH)
    p.linking([(8,20),(38,18),(57,13),(63,23)])


@way("209")
def anglers(p):
    bay(p)
    backcountry.extend(p)
    # Anglers use the branch past the tower, not the embarkation steps.
    p.lane(3,(0,55),(13,55),(13,51),(36,51),(36,43),(43,43),(50,41),
           (50,13),(50,1),(48,0))
    p.lane(2,(50,13),(56,13),(56,8))
    p.lane(2,(6,55),(7,46),(11,41),(17,41))
    p.lane(2,(43,42),(43,38),(43,36),(43,33))
    p.lane(2,(43,36),(49,36))
    p.lane(2,(43,38),(40,38),(39,35))
    p.lane(2,(44,20),(49,22))
    # The piers are protected by their own material in the scene.
    p.bed("mix",(10,53,12,54),(15,54,17,55),(40,44,43,45),(52,32,55,34),
          (53,15,56,16),(46,5,48,6))
    p.bed("iris",(45,27,48,29),(50,25,51,28),(42,39,46,41),(48,16,49,18))
    edgework(p)
    p.linking([(0,55),(12,54),(36,50),(43,35),(50,40),(56,9),(49,1)])


@way("210")
def cafe(p):
    # A short, broad junction feeds the café and route 215. The route to
    # the fog bank still narrows to the two occupied Psyduck cells.
    p.lane(3,(16,95),(18,89),(18,54),(31,54))
    p.lane(2,(18,54),(17,48),(22,48),(22,54))
    p.lane(2,(16,48),(16,38),(19,30),(17,22),(19,7),(19,0))
    p.lane(2,(18,66),(24,66),(27,70),(27,80),(22,82),(18,82))
    p.lane(2,(18,76),(13,76),(11,80))
    p.doormat(22,48,"rose")
    p.bed("iris",(16,92,17,93),(19,91,21,93),(12,88,15,89),
          (24,49,25,51),(25,55,28,56),(15,55,16,57))
    edgework(p)
    p.linking([(16,94),(22,48),(30,54),(17,44),(19,1)])


@way("route_210_north")
def fog(p):
    p.lane(2,(0,18),(21,18),(21,9),(58,9),(58,16),(63,16),(63,21),
           (68,21),(70,22),(80,23),(80,28),(84,28),(84,31))
    p.lane(2,(84,5),(84,9),(73,9),(73,13))
    p.lane(2,(68,21),(73,19),(80,19))
    p.doormat(84,5,"slate")
    p.existing((12,0,64,31))
    p.bed("iris",(6,19,9,21),(85,7,87,9),(72,19,74,20),(83,26,85,28))
    edgework(p,EARTH)
    p.linking([(0,18),(30,9),(58,15),(84,30)])
    p.linking([(84,5),(81,9)])


@way("211",base="marl",path="dirt",survey=ridgeways.landing)
def west_ravine(p):
    p.lane(2,(0,21),(9,21),(13,20),(28,20))
    p.lane(2,(24,20),(24,12),(28,12))
    p.existing((11,10,25,25))
    edgework(p,EARTH)
    p.linking([(0,21),(28,20)])


@way("route_211_east")
def east_ravine(p):
    p.lane(3,(3,15),(6,15),(9,18),(16,19),(19,19),(19,16),(31,16))
    p.lane(2,(11,18),(11,12),(18,12),(21,17))
    p.bed("mix",(5,14,7,15),(7,18,9,19),(24,18,26,19),(28,13,30,14))
    edgework(p)
    p.linking([(3,15),(19,18),(31,16)])


@way("212")
def country_estate(p):
    # Formal gardens stop at the gates. A rougher trail winds between
    # the western ponds without replacing the manor steps or water.
    p.lane(2,(11,0),(11,12),(13,12),(13,21),(12,24),(10,25),(6,25),(6,29),
           (3,29),(3,34),(7,34),(7,49),(10,49),(10,57),(8,59),(8,63),(12,63),(12,68))
    p.lane(3,(12,68),(22,68),(22,37),k="promenade")
    p.lane(2,(14,68),(14,89),(11,89),(11,95))
    p.lane(2,(15,42),(15,64),(28,64),(28,42),(15,42),k="promenade")
    p.lane(2,(15,53),(28,53),k="promenade")
    # The garden pavement runs from the southern gates to the steps.
    # Join all three walks through the borders and around the two founts.
    p.square("promenade",(16,43,28,44),(16,51,28,52),(16,60,28,61))
    p.square("trail",(10,0,11,10))
    p.doormat(22,37,"rose")
    p.bed("rose",(16,45,19,47),(24,45,27,47),(16,56,19,58),(24,56,27,58))
    p.bed("iris",(8,36,10,39),(8,64,10,66),(17,70,20,72),(12,83,16,84))
    edgework(p)
    p.linking([(11,1),(6,27),(7,43),(22,37),(11,94)])


@way("route_212_south",path="dirt")
def wetlands(p):
    # Keep the deep mud, blue marshes, boardwalk and elevated cycle rails.
    p.lane(2,(11,0),(12,11),(8,12),(9,17),(14,17),(14,16),(20,16),(20,15),(20,8),
           (36,8),(37,10),(37,19),(46,19),(46,23),(52,23),(52,20),
           (65,19),(69,17),(74,17),(74,20),(96,20),(96,24),(121,24),(121,16),(127,16))
    p.lane(2,(69,15),(69,17))
    p.doormat(69,15)
    p.existing((26,10,68,26))
    p.bed("iris",(9,9,11,10),(14,17,16,18),(67,15,68,17),(71,18,73,19),
          (92,21,95,22),(114,25,118,26),(122,14,126,15))
    edgework(p)
    p.linking([(11,1),(9,16),(21,8),(44,19),(69,15),(96,22),(126,16)])


def strand(key,doc):
    # The small beach on the west side of Route 222 lies BELOW the
    # hotel terrace. Its breakwater does not meet the sea at Sunyshore.
    ph=doc["physics"]
    left,y=(58,58) if key=="sinnoh_valor_lakefront" else (11,26)
    for x in (left,left+1):
        for j in (y-1,y,y+1):
            assert not ph["water"][j][x]
        assert not ph["collision"][y-1][x] and not ph["collision"][y+1][x]
        ph["collision"][y][x]=0
    if key=="sinnoh_222":
        # The short bank under the east trees is outside the reef.
        # Continue their raised ledge instead of opening a bypass around
        # the Sunyshore gatehouse. No arrival or item belongs here.
        doc["street_refuges"]=[[x,30,89,26] for x in range(92,96)]
        for x in range(92,96):
            assert not ph["water"][30][x] and ph["water"][31][x]
            assert all(row.get("at")!=[x,30] for k in ("objects","npcs","warps") for row in doc[k])
            ph["collision"][30][x]=1


def shore_itinerary(p,left,y):
    from .oreyard import stair
    p.square("promenade",(left,y,left+1,y))
    p.existing((left,y,left+1,y))
    p.depth.append(lambda im:stair(ImageDraw.Draw(im),left*16,16*y,(left+2)*16-1,(y+1)*16-1))
    if p.id=="sinnoh_222":
        p.lane(2,(11,22),(11,25),k="trail")
        p.square("sand",(0,27,21,27),(0,28,19,28))
        p.existing((0,27,21,27),(0,28,19,28))
        def sheltered(im):
            from .relief import ledge
            for x in range(92,96):ledge(ImageDraw.Draw(im),x*16,30*16+8,"bank",x%4)
        p.depth.append(sheltered)
        p.linking([(11,22),(11,26),(1,27),(13,28),(21,27),(12,25)])
    else:
        p.lane(2,(58,54),(58,57),k="promenade")
        p.square("sand",(56,59,63,60))
        p.existing((56,59,63,60))
        p.linking([(58,54),(59,58),(56,60),(62,60),(58,56)])


def cliff_lip(key,doc):
    # A climb command cannot land outside the current map. The cliff
    # between the suite and the hidden Sun Stone formerly straddled
    # row zero. Keep the climb, with one tile to turn on before the seam.
    coast=key=="sinnoh_213"
    if not coast:strand(key,doc)
    pos,direction,to,landing=([81,0],"up","sinnoh_valor_lakefront",[49,63]) if coast else (
                            [49,63],"down","sinnoh_213",[81,0])
    if coast:
        ph=doc["physics"]
        assert (ph["climb"][0][81],ph["climb"][1][81]) in ((75,0),(0,75))
        for y,mark in enumerate((0,75)):
            ph["climb"][y][81]=mark
            ph["collision"][y][81]=int(bool(mark))
    assert not doc["physics"]["collision"][pos[1]][pos[0]]
    edge={"at":pos,"trigger":direction,"to":{"region":"sinnoh","map":to,
          "at":landing,"platinum_native":True,"connection":True}}
    present=[w for w in doc["warps"] if w["at"]==pos]
    if present:assert present==[edge]
    else:doc["warps"].append(edge)


def spur(p,coast):
    # Matching stone cap on both screens. A foothold in this rock face
    # is not a staircase. Leave the horizontal climb to its west in place.
    x,y=(81,0) if coast else (49,63)
    p.square("promenade",(x,y,x,y))
    def draw(pic):
        from PIL import ImageDraw
        d=ImageDraw.Draw(pic)
        a,b=x*16,y*16
        ink="#62433b"
        fill="#aa7d64"
        pale="#f1c495"
        if coast:
            d.rectangle((a,16,a+15,31),fill="#805348")
            for i in range(3):
                v=16+i*5
                d.line((a,v,a+15,v),fill=ink)
                d.line((a,v+1,a+15,v+1),fill=fill)
                for u in (a+2+i%2*3,a+10-i%2):
                    d.rectangle((u,v,u+3,v+3),fill=ink)
                    d.line((u,v,u+2,v),fill=pale)
                    d.line((u,v+1,u+2,v+1),fill=fill)
            d.line((a,31,a+15,31),fill=ink)
        for ix in (a,a+14):
            d.line((ix,b,ix,b+15),fill="#8f785c")
            d.line((ix+1,b,ix+1,b+15),fill="#ffedc4")
    p.depth.append(draw)


@way("213",path="shell",survey=cliff_lip)
def beach_resort(p):
    # The hotel acts as the north-south connector. Each of its two doors
    # has its own street, with a rock wall left between them.
    p.lane(3,(6,13),(17,13),(30,14),(30,21),(27,21),(27,36),(23,36),k="trail")
    p.lane(2,(23,36),(39,36),(40,35),(40,32),(61,32),(61,25),(66,25),(66,19))
    p.lane(2,(66,13),(66,0),(55,0),k="promenade")
    p.lane(2,(66,9),(61,9),(61,6),k="promenade")
    p.lane(2,(66,12),(70,12),(70,11),k="promenade")
    # The upper suite has no approach from the south courtyard. Start
    # on the lakefront, descend the wall and follow the ridge across.
    p.lane(2,(72,6),(76,6),(76,3),(75,3),k="promenade")
    p.lane(2,(76,9),(76,13),k="promenade")
    p.lane(2,(75,3),(77,3),k="promenade")
    p.lane(2,(80,3),(82,3),k="promenade")
    p.lane(1,(81,2),(81,3),k="promenade")
    spur(p,True)
    p.lane(2,(65,0),(75,0),k="promenade")
    p.doors((23,34),(66,18),length=1,mat="slate")
    p.doors((61,5),(70,10),(72,5),length=1,material="promenade",mat="slate")
    p.bed("mix",(14,11,16,12),(11,14,14,15),(27,12,29,13),(30,17,32,18))
    p.yards=False
    finish(p,{LAWN+" "+OLD_PATH:"lawn","fff6ee faf7d2 eeeed5":"sand"},
        cover=LAWN+" "+OLD_PATH+" fff6ee faf7d2 eeeed5")
    p.linking([(6,13),(23,35),(66,19)])
    p.linking([(66,12),(61,6),(70,11),(65,1),(75,0)])
    p.linking([(75,3),(72,6),(76,6),(77,3)])
    p.linking([(76,9),(77,12)])


@way("valor_lakefront",survey=cliff_lip)
def lakefront(p):
    spur(p,False)
    shore_itinerary(p,58,58)
    p.square("promenade",(48,62,49,63),(48,59,48,60))
    p.lane(2,(34,55),(34,63),(22,63),(22,56),(18,56),k="promenade")
    p.lane(2,(34,62),(43,62),(43,63),k="promenade")
    p.lane(3,(34,55),(48,55),(63,54),k="promenade")
    p.lane(2,(46,55),(46,47),(43,47),(43,46),k="promenade")
    p.lane(2,(46,47),(50,47),(50,25),(45,25))
    p.lane(3,(50,25),(52,21),(53,11),(55,7),(57,0))
    p.doors((34,54),(43,45),(18,55),mat="slate",material="promenade")
    p.bed("mix",(51,19,53,22),(53,24,55,26),(52,42,55,43),(57,52,60,53))
    edgework(p)
    p.linking([(34,55),(18,56),(43,47),(62,54),(50,25),(57,1)])


@way("214")
def ruin_tunnel(p):
    p.lane(3,(15,5),(15,24),(22,24),(22,35),(23,45),(21,48),(22,50),
           (28,50),(28,55),(27,67),(31,67))
    p.lane(2,(15,24),(13,30),(9,30))
    p.lane(2,(28,67),(29,78),(26,78),(26,95))
    p.square("trail",(14,5,15,12))
    p.lane(2,(10,42),(11,49),(20,52))
    p.bed("iris",(16,12,18,15),(20,26,21,29),(24,42,26,44),(25,59,26,62),
          (27,72,28,74),(25,86,28,88))
    edgework(p)
    p.linking([(15,6),(9,30),(23,44),(31,67),(26,94)])


@way("215")
def rainwalk(p):
    # Crossing the bridges leaves a gap between the two broad walking
    # platforms. Follow the stairs, without drawing over a plank or a bank.
    p.lane(3,(0,22),(16,22),(16,16),(29,16),(29,23),(38,23),(38,13),
           (48,13),(48,7),(56,7),(56,10),(79,10),(79,16),(70,16),
           (70,22),(85,23),(95,23))
    p.lane(2,(15,16),(15,10),(12,10),(12,6),(15,6),(15,5))
    p.lane(2,(40,13),(43,12),(43,9))
    p.lane(2,(65,10),(65,7),(71,7))
    p.lane(2,(85,23),(85,15),(80,14))
    p.bed("iris",(4,18,8,20),(20,17,22,19),(35,21,36,24),(51,7,54,10),
          (61,6,64,8),(67,12,69,13),(74,18,76,19),(82,24,84,25),(89,21,91,22))
    edgework(p,EARTH)
    p.linking([(0,22),(16,16),(38,23),(48,8),(76,10),(70,21),(94,23)])


def snowfields(p,spurs=()):
    """Leave spans, cliff artwork and untouched grass distinguishable in snow.
    Use wind-carved patches rather than obstacles in the open ski fields.
    """
    import numpy as np
    from PIL import Image,ImageDraw
    from .tiles import sprite
    from .boulevard import color_codes, texture
    def freeze(plan,pic):
        full=Image.new("RGBA",pic.size)
        bg,x,y=plan.art["scene"]
        full.alpha_composite(sprite(bg),(x,y))
        codes=color_codes(full)
        grass=np.isin(codes,[int(k,16) for k in (LAWN+" a4d5c5 b6d0ca 398b31 5dd02e").split()])
        out=np.array(pic)
        # Substrate at the base of trees, even where there is no foot traffic.
        air=np.array(full)[:,:,3]==0
        legal=np.repeat(np.repeat(plan.dry&~plan.step,16,0),16,1)
        # Old mud under the snow has a grey-green hue. Keep the compacted
        # snow a few shades bluer than fresh powder, with faint pairs of prints.
        from .plan import pack
        settled=(grass|(air&legal)).reshape(plan.h,16,plan.w,16)[:,3:13,:,3:13].all((1,3))
        mask=settled&plan.dry&~plan.step&~plan.keep&~plan.expose
        plan.ski_field=True
        plan.art["snow_path"]=pack(np.packbits(mask,bitorder="little").tobytes())
        pressed=np.repeat(np.repeat(plan.road=="snowpath",16,0),16,1) & (out[:,:,3]>0)
        out[pressed,:3]=np.minimum(255,out[pressed,:3].astype(int)+[6,16,28])
        out[~(grass|(air&legal)),3]=0
        fringe=(grass& (out[:,:,3]==0)) & ~np.repeat(np.repeat(plan.encounters,16,0),16,1)
        out[fringe,:3]=texture("snow",*pic.size,plan.salt)[fringe]
        out[fringe,3]=255
        # Cool the exposed stone. Keep the three real height contours
        # and climbing notches visible, even in front of white snow.
        for colour,stone in ((0x8b605d,(126,144,164)),(0x59343e,(64,84,112)),
                             (0x615949,(99,113,135)),(0xcdcdc5,(194,209,220)),
                             (0xb08298,(151,165,190))):
            out[codes==colour]=(*stone,255)
        pic=Image.fromarray(out)
        blades=sprite("res://assets/galar/habitats/snow.png")
        from .tiles import surface
        for y,x in zip(*np.nonzero(plan.encounters&plan.dry)):
            x,y=int(x),int(y)
            pos=(x*16,y*16)
            pic.paste(surface("drift",speckle(x,y,5)%8),pos)
            pic.alpha_composite(blades,pos)
        draw=ImageDraw.Draw(pic)
        for y,x in zip(*np.nonzero(plan.road=="snowpath")):
            x,y=int(x),int(y)
            if (x,y) in plan.reserved or speckle(x,y,7)%9:continue
            u,v=x*16+8,y*16+8
            if not np.all(grass[v-5:v+6,u-5:u+6]):continue
            vertical=plan.is_lane((x,y+1)) and plan.is_lane((x,y-1))
            for dx,dy in ((-2,2),(2,-3)):
                i,j=(u+dx,v+dy) if vertical else (u+dy,v+dx)
                draw.rounded_rectangle((i-1,j-1,i+1+(not vertical),j+1+vertical),radius=1,fill="#9bb8c9")
                draw.line((i-1,j+2,i+1,j+2),fill="#ecf8fb")
        for x,y in spurs:
            u,v=x*16+8,y*16+8
            for j,c in [(1,"#90adc5"),(0,"#f9fdff")]:
                draw.line((u-11,v+j,u-4,v+j,u-1,v-2+j,u+6,v-2+j),fill=c)
                draw.line((u+5,v-5+j,u+11,v-5+j),fill=c)
        return pic
    p.substrate=freeze


def paired_tracks(key,doc):
    # Maylene comes up from behind only during the scene. Neither lane
    # needs the old fallback that moved the player one tile to the left.
    entry=next(w for w in doc["warps"] if w["at"]==[17,0] and w["trigger"]=="up")
    assert entry["to"]["map"]=="sinnoh_217" and entry["to"]["at"] in ([16,127],[17,127])
    entry["to"]["at"]=[17,127]
    # The two upper snowfields have their own pair of crossings.
    # Reach them from the Rock Climb landing only, never from the west
    # approach to the runner. The shortcut does not bypass Rock Climb.
    for x,y in [(38,6),(39,6),(30,3),(30,2)]:
        assert not doc["physics"]["climb"][y][x]
        doc["physics"]["collision"][y][x]=0


@way("216",base="snow",path="snowpath",snow=True,survey=paired_tracks)
def ice_bridges(p):
    p.lane(3,(87,19),(73,18),(62,19),(57,21),(53,19),(49,21),(43,20),
           (33,19),(15,19))
    p.lane(2,(15,19),(15,15),(9,15),(9,8),(13,7),(16,4),(16,0))
    p.lane(2,(43,19),(43,7),(47,7),(56,5),(66,6),(78,7),(83,10),(87,10))
    p.lane(2,(62,19),(62,7))
    p.lane(2,(75,19),(75,7))
    p.doormat(15,15,"snow")
    p.oval("drift",(23,17,29,19),(36,20,39,22),(56,4,63,8),(80,8,87,10))
    snowfields(p,[(28,17),(34,21),(59,6),(85,8)])
    p.linking([(87,19),(57,21),(33,19),(15,15),(9,10),(16,1)])
    p.lane(2,(45,7),(39,7),(39,4),(36,4),(33,2),(28,2),(28,0))
    p.lane(2,(35,9),(35,7),(39,7))
    p.square("snowpath",(38,5,39,6))
    p.lane(1,(31,0),(31,3))
    p.linking([(43,7),(35,9),(39,6),(31,2),(31,0),(28,0)])
    from .corners import overlook
    overlook(p,True)


def cornice(_key,doc):
    for j in (125,126):doc["physics"]["collision"][j][30]=0


@way("217",base="snow",path="snowpath",snow=True,survey=cornice)
def ski_country(p):
    # The southern switchback leads through two fields of slalom. The western
    # hut is the fork for the eastern shelter. Climb is found behind the hut.
    p.lane(2,(16,127),(16,123),(14,123),(14,118),(16,118),(16,113))
    p.lane(3,(16,113),(15,102),(14,95),(18,86),(14,78),(12,70),(13,62),
           (10,57),(12,52),(13,45),(9,41),(5,36),(2,30),(2,16))
    p.lane(2,(10,57),(5,57),(5,56))
    p.lane(2,(8,56),(8,50))
    p.lane(2,(11,53),(17,56),(24,53),(27,45),(26,39),(28,34),(28,30))
    p.lane(2,(28,34),(23,32),(20,28),(23,23),(25,20))
    p.lane(2,(2,16),(3,14),(8,14),(14,14),(16,12),(16,9),
           (18,8),(18,2),(20,1),(22,1),(22,0))
    p.doors((5,55),(28,29),length=2,mat="snow")
    p.oval("drift",(3,17,6,25),(17,33,26,37),(13,38,20,40),
           (2,43,7,49),(22,43,25,51),(15,47,20,50),(4,58,9,61),
           (0,68,8,72),(17,67,25,70),(8,72,11,81),(19,83,29,88),
           (1,88,12,91),(19,96,28,103),(11,103,17,108),(16,108,23,109))
    snowfields(p,[(5,19),(22,33),(14,38),(5,44),(23,48),(16,49),
                  (6,60),(6,69),(19,69),(9,77),(23,85),(5,89),(11,90),
                  (22,100),(13,104),(20,109)])
    p.linking([(16,126),(16,110),(13,69),(5,56),(8,50),(28,30),(25,20),(3,28),(22,0)])
    p.lane(2,(28,127),(28,124))
    p.square("snowpath",(28,125,31,126),(31,127,31,127))
    p.linking([(28,127),(28,124),(31,125),(31,127)])
    from .corners import overlook
    overlook(p,False)


@way("acuity_lakefront",base="snow",path="snowpath",snow=True)
def ice_lake(p):
    p.lane(2,(22,63),(22,50),(22,51),(30,51),(30,54),(37,54),(37,51),
           (44,51),(44,45),(52,45),(63,46))
    p.lane(2,(21,37),(21,42),(22,44),(22,45))
    p.lane(2,(18,43),(23,43),(25,40),(30,42),(35,42))
    p.lane(2,(45,45),(49,43),(49,40),(52,40))
    p.oval("drift",(16,51,21,55),(37,47,43,50),(51,44,56,47))
    snowfields(p)
    p.linking([(22,62),(22,50),(36,54),(51,45),(62,46)])
    p.linking([(21,37),(22,45)])


def bay(p,*,open_sea=False):
    """The coast is read from the Surf grid. Reefs retain their dark rim,
    but shallows and breaking waves run up to a usable beach."""
    import numpy as np
    from PIL import Image,ImageFilter
    from .tiles import sprite
    from .boulevard import color_codes
    from .estuaries import coastal
    if coastal(p):return  # colour these after the adjoining harbours
    def tide(pic):
        uri,x,y=p.art["scene"]
        raw=Image.new("RGBA",pic.size)
        raw.alpha_composite(sprite(uri),(x,y))
        source=color_codes(raw)
        sea=np.isin(source,[0x4a7bde,0x3e73b7,0x62acee,0x478cd6])
        # Preserve boats, pier boards and the entire height of every reef.
        def bank(tiles,radius=0):
            layer=Image.fromarray(np.uint8(tiles)*255).resize(pic.size,Image.Resampling.NEAREST)
            if radius:layer=layer.filter(ImageFilter.GaussianBlur(radius))
            return np.asarray(layer)
        shore=bank(p.dry,14)
        beach=bank(p.dry,4)
        wet=bank(p.wet)>0
        depth=bank(p.wet,20)
        from scipy import ndimage
        around=ndimage.binary_dilation(p.wet,iterations=2)
        area=sea&around.repeat(16,0).repeat(16,1)
        if not area.any():raise AssertionError(p.id+" missing shore")
        out=np.array(pic)
        y,x=np.ogrid[:pic.height,:pic.width]
        shift=(np.sin(x/6)+np.sin(x/15+.2)+np.cos(y/9))*8
        wave=y+np.round(shift*.24)
        swell=(wave%17==1)&((x+3*y)%37<16)
        # Only the cells where the player can sail get open water markings.
        light=((wave+5)%23==1)&((2*x+y*3)%49<17)
        out[area]=(65,130,194,255)
        if open_sea:out[area & (depth>=245)]=(54,108,176,255)
        out[area&light]=(75,149,208,255)
        out[area&(shore+shift*.55>=27)]=(75,161,196,255)
        out[area&(shore+shift>=67)]=(92,190,204,255)
        out[area&swell&wet]=(122,201,229,255)
        out[area&(beach+shift>64)]=(159,224,225,255)
        out[area&(beach+shift>88)]=(221,245,227,255)
        pic.paste(Image.fromarray(out))
    p.depth.append(tide)


@way("218",yards=False)
def dock_promenade(p):
    # Surf around the stone breakwater between the two separate checkpoints.
    p.lane(3,(6,19),(13,19),(13,10),(15,10))
    p.lane(2,(12,18),(23,18),(23,17),(26,17))
    p.lane(3,(40,11),(40,20),(51,20),(53,23),(57,23))
    p.lane(2,(49,21),(49,18),(52,18))
    p.existing((34,9,47,24))
    p.bed("iris",(11,13,12,15),(18,17,21,17),(53,18,55,19))
    edgework(p,"cdcfda b4c5d4 d5d3ae c4ae6d acbdc5 a9afc9 6ca797 18a46a")
    bay(p)
    p.linking([(6,19),(15,10),(24,18)])
    p.linking([(40,13),(49,20),(57,23)])
    p.sail((6,19),(15,10),(40,13),(57,23))


@way("219",base="sand",path="shell",yards=False)
def sand_bar(p):
    p.lane(3,(22,0),(22,4),(19,5),(16,6),(13,7),(12,10),(12,14))
    p.lane(2,(20,5),(20,10))
    p.lane(2,(13,22),(13,26),(15,26))
    finish(p,{"fff6ee faf7d2 eeeed5":"sand"},cover="fff6ee faf7d2 eeeed5")
    bay(p)
    p.linking([(22,0),(12,14)])
    p.sail((22,0),(12,14),(14,23),(15,31))


@way("220",base="sand",path="shell",yards=False)
def six_reefs(p):
    p.lane(2,(13,17),(13,20),(9,22),(9,25))
    p.lane(2,(28,25),(33,25))
    p.lane(2,(38,20),(38,22),(41,22),(41,26),(38,26))
    p.existing((38,20,44,27))
    finish(p,{"fff6ee faf7d2 eeeed5":"sand"},cover="fff6ee faf7d2 eeeed5")
    bay(p,open_sea=True)
    p.linking([(13,19),(10,25)])
    p.sail((15,0),(13,19),(32,25),(38,21),(63,17))


@way("221")
def pal_park(p):
    p.lane(2,(18,16),(83,16),(82,13))
    p.lane(2,(37,16),(37,13),(42,13),(42,7),(39,7),(37,5))
    p.lane(2,(36,16),(36,21),(41,22),(44,24),(70,24),(72,20),(72,17))
    p.lane(2,(51,24),(56,23))
    p.lane(2,(80,18),(81,24),(72,24))
    p.doormat(37,5)
    p.bed("mix",(27,16,29,17),(34,17,35,18),(41,4,44,5),(68,18,70,19),
          (61,25,63,26),(79,22,82,23),(31,20,33,21))
    edgework(p)
    bay(p)
    p.linking([(18,16),(37,5),(56,24),(83,13)])
    p.sail((0,17),(21,16))


@way("222",yards=False,survey=strand)
def coast_lodges(p):
    shore_itinerary(p,11,26)
    p.lane(3,(0,22),(11,22),(11,18),(21,18),(23,17),(33,18),(49,18),
           (57,18),(65,18),(82,18),(87,20),(87,23),(89,23))
    p.lane(2,(13,18),(13,12),(20,9),(35,9),(48,9),(48,6),(73,6),
           (78,8),(78,15),(81,18))
    p.lane(2,(25,18),(32,21),(48,21),(52,18),k="shell")
    p.lane(2,(71,18),(71,24),(76,24),k="shell")
    p.doors((59,16),(65,16),mat="slate")
    p.bed("mix",(9,15,12,16),(12,20,15,21),(18,22,21,24),(68,18,70,19),
          (86,17,88,18),(55,11,60,12))
    sand="fff6ee faf7d2 eeeed5"
    cover=LAWN+" "+OLD_PATH+" cdcfda b4c5d4 acbdc5 a9afc9 6ca797 18a46a dec56a"
    finish(p,{cover:"lawn",sand:"sand"},cover=cover+" "+sand)
    bay(p)
    p.linking([(0,22),(12,18),(59,17),(65,17),(89,23)])


@way("223",base="marl",path="dirt",yards=False)
def victory_channel(p):
    # A bend south of the inlet, then portage at the western landing.
    # The water to the southwest belongs to a different inlet.
    p.lane(2,(4,49),(4,40),(13,40))
    p.lane(2,(9,48),(19,48),(19,40),(17,40))
    p.existing((3,38,21,49))
    bay(p,open_sea=True)
    p.linking([(4,49),(10,40)])
    p.linking([(16,49),(19,42)])
    p.sail((24,127),(18,95),(16,49),(9,49),(4,49),(6,40),(15,0))


@way("225")
def frontier_crossings(p):
    # South to the rest house by the west switchback. The long garden
    # loop brings the player through two meadows and up to Survival Area.
    p.lane(2,(22,93),(22,80),(16,80),(15,82),(5,83),(5,78),(2,78),
           (2,58),(5,58),(9,57),(9,49))
    p.lane(3,(9,49),(7,49),(7,41),(16,41),(16,46),(23,46),(23,23),
           (18,23),(15,22),(12,20),(9,19),(9,16),(19,16),
           (20,14),(21,12),(31,11),(31,14))
    p.lane(2,(12,19),(6,19),(6,17),(4,16))
    p.lane(2,(23,73),(23,76),(22,80))
    p.lane(2,(15,83),(12,85),(12,88))
    p.lane(2,(15,16),(16,8))
    p.doormat(9,49)
    p.bed("iris",(19,84,20,88),(23,86,25,87),(10,50,13,51),(25,43,28,45),(24,14,26,16))
    edgework(p,"decd6d 5dd02e")
    p.linking([(22,93),(8,83),(2,63),(9,49),(23,43),(10,19),(31,13)])


@way("226")
def island_cliffs(p):
    # Climbing at 14, 18, 28 & 33 is mandatory. The berry terrace
    # and cliff descent to the western prize are separate excursions.
    p.lane(2,(0,18),(5,18),(5,22),(14,22))
    p.lane(2,(5,18),(6,12),(6,9))
    p.lane(2,(0,3),(6,3))
    p.lane(2,(14,16),(18,16),(20,16))
    p.lane(2,(17,9),(20,9))
    p.lane(2,(18,20),(28,20),(28,19))
    p.lane(1,(22,13),(28,13),(28,10))
    p.lane(2,(28,10),(37,10))
    p.lane(2,(28,24),(19,24))
    p.lane(2,(33,20),(33,22),(49,22),(49,18))
    p.lane(2,(37,18),(45,18))
    p.lane(2,(49,15),(51,12),(51,11))
    p.lane(2,(65,20),(71,20),(71,17))
    p.doormat(67,20)
    p.lane(2,(87,17),(87,13),(87,9),(92,9),(92,10),(95,10))
    p.lane(2,(87,9),(84,6),(84,1),(81,1),(81,0))
    p.lane(2,(85,9),(78,8),(78,5))
    p.bed("mix",(3,14,5,16),(2,19,3,20),(7,22,8,24),(90,14,91,15),
          (85,4,86,5),(91,7,93,8))
    edgework(p,"decd6d")
    bay(p)
    p.linking([(0,18),(14,22)])
    p.linking([(14,16),(18,16)])
    p.linking([(18,20),(28,19)])
    p.linking([(28,13),(33,11)])
    p.linking([(33,20),(50,21)])
    p.linking([(87,17),(95,11),(81,0)])
    p.sail((50,21),(67,20),(87,17))


def ramps(p,stops):
    # Points immediately before and beyond the actual, blocked jump pads.
    # The striped launch board is on the rock, never on a walkable tile.
    from PIL import ImageDraw
    p.data["platinum_ramps"]=[list(span) for span in stops]
    def ramp_art(pic):
        draw=ImageDraw.Draw(pic)
        for x,y,u,v in stops:
            if not (y==v and u==x-4 and p.paths[y,x] and p.paths[v,u] and p.fixed[y,x-1]):
                raise ValueError((p.id,"ramp",x,y,u,v))
            l,t=(x-1)*16,y*16
            draw.rectangle((l,t,l+15,t+15),fill="#ac613f",outline="#613e44")
            for i in (1,5,9,13):
                draw.line((l+i,t+1,l+i,t+14),fill="#eea64e",width=2)
            for a in (2,8):
                draw.line((l+a+4,t+3,l+a,t+7,l+a+4,t+11),fill="#fef6b9",width=2)
            draw.line((l+1,t+1,l+14,t+1),fill="#ffd68d")
            for i in (3,11):
                draw.line((u*16+i,t+4,u*16+i,t+12),fill="#b08854",width=2)
                draw.point((u*16+i,t+7),fill="#f0d597")
    p.depth.append(ramp_art)


def volcanic(p):
    # Keep the thin raised beams original, change the walkable volcanic
    # ash to a cool charcoal with lighter well-travelled paths.
    lawn=LAWN+" 5dd02e 3a9744"
    ridge="414139 413931 393939 525252"
    p.yards=False
    finish(p,{lawn:"lawn",ridge:"cave"},cover=lawn+" "+ridge)


@way("227",base="cave",path="ash")
def ride_the_gaps(p):
    marina.embankment(p)
    backcountry.extend(p)
    from .neighbours import station
    station(p,{"VENT_2":(17,41)})
    p.lane(2,(12,61),(19,61),k="trail")
    p.lane(3,(17,63),(20,61),(20,57),(26,57),(26,53),(30,53),(30,49),(25,49),k="trail")
    p.lane(2,(21,49),(19,49),(19,51),(18,53),k="trail")
    p.lane(2,(13,51),(13,53),(14,53),(14,55),k="trail")
    p.lane(2,(14,57),(14,59),(4,59),(3,55),(3,50),(4,50),(4,47),k="trail")
    p.lane(2,(4,48),(13,48),(13,43),(14,42),(17,42),(17,43),(22,43),k="trail")
    p.doormat(4,47)
    p.lane(1,(22,43),(22,20))
    p.lane(2,(22,21),(21,20),(21,14),(17,14),(17,10),(10,8),(6,8),(6,6))
    p.lane(2,(16,10),(16,6),(19,6),(19,2),(24,2),(24,4))
    p.lane(2,(24,6),(24,8))
    p.lane(2,(24,10),(29,11),(29,0))
    p.lane(2,(4,0),(4,3),(6,3),(6,4))
    p.lane(1,(22,32),(14,32),(14,17))
    p.lane(1,(14,32),(14,37),(11,37))
    p.lane(2,(13,24),(10,24),(10,23))
    p.existing((13,26,24,36),(14,20,14,23),(22,20,22,25))
    p.bed("mix",(6,47,8,48),(6,56,9,57),(0,52,2,54),(18,55,20,57))
    volcanic(p)
    from .volcanic_rim import plants
    p.depth.append(lambda im:plants(p,im,"shadow","shade"))
    ramps(p,[(25,49,21,49),(18,53,14,53)])
    p.linking([(17,63),(14,61),(26,55),(25,49)])
    p.linking([(21,49),(18,53)])
    p.linking([(14,53),(14,55)])
    p.linking([(14,57),(3,50),(4,47),(13,45),(22,37),(22,20)])
    p.linking([(21,18),(17,13),(6,6),(24,4)])
    p.linking([(24,6),(24,8)])
    p.linking([(24,10),(29,0)])
    p.linking([(6,4),(5,0)])


@way("stark",base="cave",path="ash")
def crater_rim(p):
    p.retire_sheet("c97e821d","00cebcb2")
    # Enter from the eastern neck. The western path back to the ledges
    # below requires Rock Climb. The two sides are not a single plateau.
    p.lane(2,(29,31),(27,30),(27,23),(25,17),(20,17),(20,13),(26,13),(26,11),(16,11))
    p.lane(1,(16,11),(16,20),(6,20),(6,8),(10,8),(10,10),(14,10),(14,7))
    p.lane(2,(14,10),(14,8),(12,8))
    p.lane(2,(26,13),(26,9))
    p.lane(2,(27,23),(24,25),(12,25))
    p.lane(2,(20,25),(20,20),(23,20))
    p.lane(2,(4,30),(12,30))
    p.existing((6,11,6,19),(16,12,16,19),(8,20,15,20))
    p.linking([(29,31),(27,23),(26,12),(16,11),(6,16)])
    p.linking([(12,30),(6,31)])
    volcanic(p)


@way("228",base="dust",path="trail")
def blowing_sand(p):
    p.lane(2,(6,10),(12,10),(12,21),(17,21),(17,20))
    p.lane(2,(17,21),(23,21),(23,18),(26,18),(26,27),(23,27),(23,30),(19,30),
           (19,37),(21,37),(23,43),(21,43),(21,50),(20,50),(19,55),(20,60),(21,70),(23,70),(23,76),(19,76),
           (19,91),(18,95))
    p.lane(2,(20,76),(20,73),(13,73),(13,70),(9,70),(9,67),(7,67))
    p.lane(2,(20,60),(14,58),(13,54))
    p.lane(2,(20,36),(15,36),(13,33))
    p.doors((21,36),(7,66),mat="cocoa")
    p.bed("iris",(5,69,7,70),(11,65,14,67),(19,81,21,84),(20,55,22,56))
    sands="949494 838383 91928c b4b4a4"
    p.yards=False
    finish(p,{sands:"dust",LAWN:"lawn"},cover=sands+" "+LAWN)
    p.linking([(6,10),(17,20),(21,37),(7,67),(18,94)])


@way("229")
def quiet_inlet(p):
    p.lane(2,(17,0),(19,2),(21,4),(23,5),(24,15),(25,19),(35,19),(35,31))
    p.lane(2,(25,19),(23,21),(0,21))
    p.lane(2,(35,19),(40,15),(40,11),(44,9),(55,9))
    p.lane(2,(40,15),(41,17),(45,17))
    p.bed("mix",(18,3,21,6),(16,18,19,20),(24,21,26,22),(28,18,30,19),
          (32,23,34,26),(37,28,39,30))
    edgework(p,"d4e0cc cdceb4")
    p.linking([(0,21),(17,1),(35,30)])


@way("230")
def island_meadow(p):
    p.lane(2,(0,17),(5,17),(5,15),(10,14))
    p.lane(2,(9,14),(9,12),(11,10),(11,5),(14,5))
    p.lane(2,(94,18),(94,23))
    p.lane(2,(46,23),(46,13),(44,12),(42,10))
    p.lane(2,(46,16),(51,16),(54,13))
    p.bed("iris",(2,16,4,17),(8,19,10,21),(10,6,11,8))
    edgework(p)
    bay(p,open_sea=True)
    p.linking([(0,18),(10,14),(12,5)])
    p.linking([(46,23),(46,14)])
    p.sail((0,18),(10,14),(46,23),(94,20),(95,21))
    from .volcanic_rim import plants
    p.depth.append(lambda im:plants(p,im,"moss","green"))


@way("iron_island",base="marl",path="dirt")
def mine_landing(p):
    p.lane(2,(4,21),(7,21),(7,24),(15,24),(15,20),(19,20),(20,18),(20,10),(21,9))
    p.lane(2,(18,22),(20,23),(20,25))
    p.doormat(15,20,"slate")
    # Walk-out only. Two benches down from the west shaft meet the
    # ferry trail. The two ledge faces remain one-way on the way up.
    p.lane(2,(6,9),(6,16))
    p.lane(1,(7,9),(7,21))
    p.existing((2,21,7,22),(18,9,22,19),(6,8,7,10),(6,12,7,14),(6,16,7,21))
    def west_gallery(pic):
        from PIL import ImageDraw
        from .karst import lip
        d=ImageDraw.Draw(pic)
        for y in (11,15):
            for x in (6,7):lip(d,x,y,"down")
    p.depth.append(west_gallery)
    p.linking([(7,9),(6,10)])
    p.linking([(6,12),(7,14)])
    p.linking([(7,16),(4,22)])
    p.yards=False
    finish(p,{EARTH:"marl"},cover=EARTH)
    p.linking([(4,21),(15,20),(20,11)])
